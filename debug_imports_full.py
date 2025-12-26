print("Importing os...")
import os
print("Importing PyPDFLoader...")
from langchain_community.document_loaders import PyPDFLoader
print("Importing RecursiveCharacterTextSplitter...")
from langchain_text_splitters import RecursiveCharacterTextSplitter
print("Importing GoogleGenerativeAIEmbeddings...")
from langchain_google_genai import GoogleGenerativeAIEmbeddings
print("Importing ChatGroq...")
from langchain_groq import ChatGroq
print("Importing FAISS...")
from langchain_community.vectorstores import FAISS
print("Importing RetrievalQA...")
from langchain.chains import RetrievalQA
print("Importing PromptTemplate...")
from langchain.prompts import PromptTemplate
print("Importing HuggingFaceEmbeddings...")
from langchain_huggingface import HuggingFaceEmbeddings

print("All imports successful!")
