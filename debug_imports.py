import sys
try:
    import langchain
    print(f"LangChain version: {langchain.__version__}")
    print(f"LangChain path: {langchain.__file__}")
except ImportError as e:
    print(f"Error importing langchain: {e}")

try:
    import langchain.chains
    print("Imported langchain.chains")
except ImportError as e:
    print(f"Error importing langchain.chains: {e}")

try:
    from langchain.chains import RetrievalQA
    print("Imported RetrievalQA from langchain.chains")
except ImportError as e:
    print(f"Error importing RetrievalQA from langchain.chains: {e}")

print("Sys path:", sys.path)
