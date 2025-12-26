from backend.rag import RAGService
import os

try:
    print("Initializing RAGService...")
    service = RAGService()
    
    print("Processing file test_doc.pdf...")
    if not os.path.exists("test_doc.pdf"):
        print("Error: test_doc.pdf not found.")
    else:
        success, message = service.process_file("test_doc.pdf")
        if success:
            print("Success!")
        else:
            print(f"Failed: {message}")
            
except Exception as e:
    print(f"Exception: {e}")
    import traceback
    traceback.print_exc()
