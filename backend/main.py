import os
import shutil
from typing import List, Optional
from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from backend.rag import rag_service

app = FastAPI(title="Knowledge Assistant API")

# Allow CORS for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # For development convenience
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class QueryRequest(BaseModel):
    question: str

@app.get("/")
def read_root():
    return {"message": "Knowledge Assistant API is running."}

@app.get("/kb_status")
def kb_status():
    return {
        "ready": rag_service.vector_store is not None,
        "stats": getattr(rag_service, "stats", None),
    }

@app.post("/upload")
async def upload_files(
    files: Optional[List[UploadFile]] = File(None),
    file: Optional[UploadFile] = File(None),
):
    """
    Endpoint to upload multiple PDF files and process them collectively.
    """
    try:
        merged_files: List[UploadFile] = []
        if files:
            merged_files.extend(files)
        if file:
            merged_files.append(file)

        if not merged_files:
            raise HTTPException(status_code=422, detail="No files provided. Use 'files' for multiple or 'file' for a single upload.")

        temp_dir = "temp"
        os.makedirs(temp_dir, exist_ok=True)
        
        saved_file_paths = []
        for upload in merged_files:
            file_path = os.path.join(temp_dir, upload.filename)
            with open(file_path, "wb") as buffer:
                shutil.copyfileobj(upload.file, buffer)
            saved_file_paths.append(file_path)
        
        # Process files collectively
        success, message = rag_service.process_files(saved_file_paths)
        
        if success:
            return {"message": message}
        else:
            raise HTTPException(status_code=500, detail=f"Error processing files: {message}")
            
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/query")
async def query_knowledge_base(request: QueryRequest):
    """
    Endpoint to ask a question to the processed knowledge base.
    """
    answer = rag_service.query(request.question)
    return {"answer": answer}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)
