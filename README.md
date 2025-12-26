# Knowledge Assistant (RAG over PDFs)

A simple **Retrieval-Augmented Generation (RAG)** project that lets you upload one or more PDF documents and chat with them.

- **Backend:** FastAPI + LangChain loaders/splitters + FAISS vector store + HuggingFace embeddings
- **LLM:** Groq (Llama 3.1)
- **Frontend:** Streamlit chat UI

## 1) Project Overview

This project builds a searchable knowledge base from PDF files:

1. You upload one or more PDFs.
2. The backend extracts text, splits it into chunks, creates embeddings, and stores them in a FAISS vector index.
3. When you ask a question:
   - The system retrieves the most relevant chunks.
   - The LLM answers **only using the retrieved context** (or replies with *"I don't know based on the uploaded documents."*).

It also supports **summary/topic** questions like:

- `what is this pdf about?`
- `summarize this document`

by summarizing representative chunks from the uploaded document(s).

## 2) Folder Structure

```text
Personal AI Knowledge Assistant/
  backend/
    main.py            # FastAPI app (upload/query endpoints)
    rag.py             # RAG pipeline (PDF loading, chunking, FAISS, Groq answering)

  frontend/
    app.py             # Streamlit UI (upload + chat)

  temp/                # Uploaded PDFs saved temporarily (gitignored)

  test_api.py           # Simple API smoke test (upload + query)
  requirements.txt      # Python dependencies
  .env                  # Secrets (GROQ_API_KEY) - do NOT commit
  .gitignore
```

## 3) How can it help you? (Use Cases)

- **Study/learning:** Ask questions from tutorials, lecture notes, research papers.
- **Productivity:** Extract key points, summaries, and explanations from long PDFs.
- **Document Q&A:** Quickly locate facts, definitions, steps, and examples from your files.
- **Multi-document reasoning:** Upload multiple PDFs and ask questions across them.

## 4) How to use (Installation → Running → Using)

### 4.1 Prerequisites

- Python 3.9+ recommended
- A Groq API key

### 4.2 Create `.env`

Create a file named `.env` in the project root:

```env
GROQ_API_KEY=your_groq_api_key_here
```

Important:
- **Never commit `.env`** (already included in `.gitignore`).

### 4.3 Install dependencies

From the project root:

```bash
python -m pip install -r requirements.txt
```

### 4.4 Run the backend (FastAPI)

```bash
python -m uvicorn backend.main:app --host 127.0.0.1 --port 8001 --reload
```

Backend URLs:
- Root health check: `http://127.0.0.1:8001/`
- Knowledge base status: `http://127.0.0.1:8001/kb_status`

### 4.5 Run the frontend (Streamlit)

In a new terminal:

```bash
python -m streamlit run frontend/app.py
```

Open:
- `http://localhost:8501`

### 4.6 Using the UI

1. Upload **one or more** PDFs in the sidebar.
2. Click **Initialize Knowledge Base**.
   - The sidebar shows stats like `Chunks` and `Chars`.
3. Ask questions in the chat.

### 4.7 Using the API directly

#### Upload PDFs

- Endpoint: `POST /upload`
- Multipart:
  - `files` (recommended, multiple)
  - `file` (single, backward compatible)

Example using `curl`:

```bash
curl -X POST "http://127.0.0.1:8001/upload" \
  -F "files=@/path/to/doc1.pdf" \
  -F "files=@/path/to/doc2.pdf"
```

#### Query

- Endpoint: `POST /query`
- JSON body:

```json
{ "question": "What is the main idea of the document?" }
```

Example:

```bash
curl -X POST "http://127.0.0.1:8001/query" \
  -H "Content-Type: application/json" \
  -d "{\"question\": \"Summarize the document\"}"
```

### 4.8 Run the included smoke test

```bash
python test_api.py
```

## 5) Troubleshooting

### 5.1 "I don't know based on the uploaded documents."

This usually means the answer was not found in the extracted PDF text.

Try:
- Ask a **more specific** question.
- Try a **summary** prompt: `summarize this pdf`
- Ensure you clicked **Initialize Knowledge Base** successfully.

### 5.2 "No extractable text found..." (scanned PDFs)

If your PDF is scanned/image-only, `PyPDFLoader` may not extract text.

Fix:
- Run OCR (e.g., using Adobe OCR, Google Drive OCR, or other tools) and upload the OCR’d PDF.

### 5.3 Missing/invalid Groq key

If Groq is not configured, the backend will respond that `GROQ_API_KEY` is missing.

## Security Notes (Important)

- Do not commit `.env` to GitHub.
- If you ever accidentally exposed an API key, **rotate the key immediately**.

## References

- FastAPI: https://fastapi.tiangolo.com/
- Streamlit: https://streamlit.io/
- LangChain: https://python.langchain.com/
- FAISS: https://github.com/facebookresearch/faiss
- HuggingFace Sentence Transformers: https://www.sbert.net/
- Groq API: https://console.groq.com/
