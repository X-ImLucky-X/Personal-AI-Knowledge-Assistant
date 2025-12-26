try:
    from langchain_huggingface import HuggingFaceEmbeddings
    print("Successfully imported HuggingFaceEmbeddings")
    
    emb = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
    print("Successfully initialized embeddings")
except Exception as e:
    print(f"Error: {e}")
    import traceback
    traceback.print_exc()
