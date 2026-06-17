import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    # LLM (Groq — free)
    GROQ_API_KEY: str   = os.getenv("GROQ_API_KEY", "")
    LLM_MODEL: str      = os.getenv("LLM_MODEL", "llama3-70b-8192")

    # Database
    DATABASE_URL: str   = os.getenv(
        "DATABASE_URL",
        "postgresql://postgres:password@localhost:5432/insurance_bot"
    )

    # Local HuggingFace models (downloaded on first run, cached)
    EMBEDDING_MODEL: str  = os.getenv("EMBEDDING_MODEL", "all-MiniLM-L6-v2")
    RERANKER_MODEL: str   = os.getenv("RERANKER_MODEL",
                                       "cross-encoder/ms-marco-MiniLM-L-6-v2")
    NLI_MODEL: str        = os.getenv("NLI_MODEL",
                                       "cross-encoder/nli-deberta-v3-small")

    # Retrieval
    FAISS_INDEX_PATH: str = os.getenv("FAISS_INDEX_PATH", "./data/faiss_index")
    BM25_CORPUS_PATH: str = os.getenv("BM25_CORPUS_PATH", "./data/bm25_corpus.pkl")
    TOP_K_RETRIEVAL: int  = int(os.getenv("TOP_K_RETRIEVAL", "10"))
    TOP_K_RERANK: int     = int(os.getenv("TOP_K_RERANK", "3"))

    # Hallucination gate
    HALLUCINATION_THRESHOLD: float = float(os.getenv("HALLUCINATION_THRESHOLD", "0.5"))

    # Server
    APP_HOST: str = os.getenv("APP_HOST", "0.0.0.0")
    APP_PORT: int = int(os.getenv("APP_PORT", "8000"))

config = Config()