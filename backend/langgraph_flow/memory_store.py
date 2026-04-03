from langchain_community.vectorstores import Chroma
from langchain_community.embeddings import HuggingFaceEmbeddings
from dotenv import load_dotenv

load_dotenv()

embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")

vector_store = Chroma(
    collection_name="agent_memory",
    embedding_function=embeddings,
    persist_directory="./chroma_db"
)

def save_memory(user_id: str, text: str):
    if not text.strip():
        return
    
    vector_store.add_texts(
        texts=[text],
        metadatas=[{"user_id": user_id}]
    )

def get_memory(user_id: str, query: str):
    docs = vector_store.similarity_search(
        query,
        k=3,
        filter={"user_id": user_id}
    )
    return [d.page_content for d in docs]