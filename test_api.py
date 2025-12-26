import requests
import time
import os

def test_api():
    base_url = "http://127.0.0.1:8001"
    
    # 1. Test Root
    try:
        r = requests.get(f"{base_url}/")
        print(f"Root: {r.status_code}, {r.json()}")
    except Exception as e:
        print(f"Failed to connect to root: {e}")
        return

    # 2. Upload File
    print("\nUploading file(s)...")
    try:
        candidate_paths = [
            "test_doc.pdf",
            os.path.join("temp", "1103_QUES1.pdf"),
        ]
        file_paths = [p for p in candidate_paths if os.path.exists(p)]
        if not file_paths:
            print("No test PDFs found. Expected 'test_doc.pdf' and/or 'temp/1103_QUES1.pdf'.")
            return

        opened = []
        multipart = []
        try:
            for path in file_paths:
                fh = open(path, "rb")
                opened.append(fh)
                multipart.append(("files", (os.path.basename(path), fh, "application/pdf")))

            r = requests.post(f"{base_url}/upload", files=multipart)
            print(f"Upload: {r.status_code}, {r.json()}")
        finally:
            for fh in opened:
                fh.close()
    except Exception as e:
        print(f"Upload failed: {e}")
        return

    # 3. Query
    print("\nQuerying: 'What is the capital of France?'")
    try:
        r = requests.post(f"{base_url}/query", json={"question": "What is the capital of France?"})
        print(f"Query 1: {r.status_code}, {r.json()}")
    except Exception as e:
        print(f"Query failed: {e}")

    print("\nQuerying: 'What is fascinating?'")
    try:
        r = requests.post(f"{base_url}/query", json={"question": "What is fascinating?"})
        print(f"Query 2: {r.status_code}, {r.json()}")
    except Exception as e:
        print(f"Query failed: {e}")

if __name__ == "__main__":
    # Wait for server to start
    time.sleep(5) 
    test_api()
