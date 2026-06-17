"""
Standalone index builder — run after seeding or after adding new policy documents.
Usage: python scripts/build_index.py
"""
import asyncio, sys, os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app.retrieval.retrieval_engine import retrieval_engine

async def main():
    print("Building FAISS + BM25 index ...")
    await retrieval_engine.build_index()
    print(f"Done — {len(retrieval_engine.corpus)} chunks indexed.")

if __name__ == "__main__":
    asyncio.run(main())