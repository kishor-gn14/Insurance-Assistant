# Insurance Assistant — Agentic AI Chatbot

Full-stack AI-powered insurance assistant with RAG pipeline, LangGraph agents,
hybrid BM25 + FAISS retrieval, hallucination detection, and a React frontend.

## Tech Stack

**Backend**
- FastAPI + LangGraph + LangChain
- Groq LLM (llama-3.3-70b-versatile) — free tier
- FAISS + BM25 hybrid retrieval with cross-encoder reranker
- NLI-based hallucination detection
- PostgreSQL + asyncpg / psycopg2
- Sentence Transformers (all-MiniLM-L6-v2) — local, no API key

**Frontend**
- React 18 + Vite
- React Router DOM
- Persistent chat widget on every page

## Project Structure