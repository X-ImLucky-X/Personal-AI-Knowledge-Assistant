import os
import re
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import FAISS
from langchain_huggingface import HuggingFaceEmbeddings
from groq import Groq
from dotenv import load_dotenv

load_dotenv()

class RAGService:
    def __init__(self):
        self.vector_store = None
        self.texts = None
        self.stats = None
        self.client = None
        
        self.groq_key = os.getenv("GROQ_API_KEY")
        if not self.groq_key:
            print("Warning: GROQ_API_KEY not found.")
        else:
            self.client = Groq(api_key=self.groq_key)

    def process_files(self, file_paths):
        """
        Loads multiple PDF files, splits them into chunks, creates embeddings, 
        and stores them in a collective FAISS vector store.
        """
        try:
            all_documents = []
            for file_path in file_paths:
                # 1. Load the document
                loader = PyPDFLoader(file_path)
                all_documents.extend(loader.load())

            if not all_documents:
                return False, "No content found in the uploaded files."

            # 2. Split the text into chunks
            text_splitter = RecursiveCharacterTextSplitter(
                chunk_size=1000,
                chunk_overlap=200
            )
            texts = text_splitter.split_documents(all_documents)

            total_chars = sum(len((d.page_content or "").strip()) for d in texts)
            if total_chars < 200:
                self.vector_store = None
                self.texts = None
                self.stats = {
                    "files": len(file_paths),
                    "chunks": 0,
                    "total_chars": total_chars,
                }
                return (
                    False,
                    "No extractable text found in the uploaded PDF(s). If your PDF is scanned/image-only, run OCR and upload again."
                )

            self.texts = texts
            self.stats = {
                "files": len(file_paths),
                "chunks": len(texts),
                "total_chars": total_chars,
            }

            # 3. Create Embeddings
            embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")

            # 4. Create Vector Store (Combined Knowledge Base)
            self.vector_store = FAISS.from_documents(texts, embeddings)
            
            return True, f"Knowledge base created from {len(file_paths)} files."
        except Exception as e:
            return False, str(e)

    def query(self, question):
        """
        Queries the RAG system with a question.
        """
        if not self.vector_store:
            return "Please upload and initialize files first."

        if not self.client:
            return "LLM is not configured. Please set GROQ_API_KEY in .env and restart the server."
        
        try:
            k = 5
            docs = []

            q = (question or "").lower().strip()
            q_norm = re.sub(r"[^a-z0-9]+", " ", q).strip()
            is_summary_request = any(
                phrase in q_norm
                for phrase in [
                    "summarize",
                    "summary",
                    "overview",
                    "what is this pdf about",
                    "what is this document about",
                    "whats this pdf about",
                    "whats this document about",
                    "what s this pdf about",
                    "what s this document about",
                    "topic",
                    "explain the topic",
                ]
            )

            if ("pdf about" in q_norm) or ("document about" in q_norm):
                is_summary_request = True

            if ("pdf" in q_norm) and ("about" in q_norm) and q_norm.startswith("what"):
                is_summary_request = True

            if is_summary_request:
                if not self.texts:
                    return "Please upload and initialize files first."

                docs = [d for d in self.texts if (d.page_content or "").strip()][:10]
                if not docs:
                    return "I don't know based on the uploaded documents."

                context = "\n\n".join([doc.page_content for doc in docs])

                system_prompt = (
                    "You are a helpful assistant summarizing uploaded PDF documents. "
                    "Use ONLY the provided context. "
                    "Do not say you don't know if there is any context; instead summarize what is present. "
                    "Only if the context is empty, reply exactly: "
                    "I don't know based on the uploaded documents."
                )

                user_prompt = f"""Context:
{context}

Task: Provide a short structured overview of what the document(s) are about. Use bullet points.
"""

                chat_completion = self.client.chat.completions.create(
                    messages=[
                        {
                            "role": "system",
                            "content": system_prompt,
                        },
                        {
                            "role": "user",
                            "content": user_prompt,
                        },
                    ],
                    model="llama-3.1-8b-instant",
                    temperature=0,
                    top_p=1,
                )

                return chat_completion.choices[0].message.content

            docs_and_scores = None
            if hasattr(self.vector_store, "similarity_search_with_score"):
                docs_and_scores = self.vector_store.similarity_search_with_score(question, k=k)
                filtered = []
                for doc, dist in docs_and_scores:
                    if dist is None:
                        continue
                    relevance = 1.0 / (1.0 + float(dist))
                    if relevance >= 0.25:
                        filtered.append(doc)
                docs = filtered if filtered else [doc for doc, _dist in docs_and_scores]
            elif hasattr(self.vector_store, "similarity_search_with_relevance_scores"):
                docs_and_scores = self.vector_store.similarity_search_with_relevance_scores(question, k=k)
                filtered = [doc for doc, score in docs_and_scores if score is not None and score >= 0.25]
                docs = filtered if filtered else [doc for doc, _score in docs_and_scores]
            else:
                retriever = self.vector_store.as_retriever(search_kwargs={"k": k})
                docs = retriever.invoke(question)

            if not docs:
                return "I don't know based on the uploaded documents."

            context = "\n\n".join([doc.page_content for doc in docs])

            system_prompt = (
                "You are a retrieval-augmented QA assistant. "
                "Answer using ONLY the provided context. "
                "If the context does not contain the answer, reply exactly: "
                "I don't know based on the uploaded documents."
            )

            user_prompt = f"""Context:
{context}

Question: {question}
Answer:"""

            # 3. Call Groq API
            chat_completion = self.client.chat.completions.create(
                messages=[
                    {
                        "role": "system",
                        "content": system_prompt,
                    },
                    {
                        "role": "user",
                        "content": user_prompt,
                    }
                ],
                model="llama-3.1-8b-instant",
                temperature=0,
                top_p=1,
            )

            return chat_completion.choices[0].message.content
        except Exception as e:
            return f"Error processing query: {str(e)}"

# Singleton instance for simplicity in this demo
rag_service = RAGService()
