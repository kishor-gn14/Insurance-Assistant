import uuid
import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, BackgroundTasks, Query
from fastapi.middleware.cors import CORSMiddleware

from app.config import config
from app.database import get_pool, close_pool, get_policy_by_number, \
    get_claims_by_policy, get_policies_by_type, get_conversation_history
from app.retrieval.retrieval_engine import retrieval_engine
from app.agent.insurance_agent import chat
from app.models.schemas import (
    ChatRequest, ChatResponse,
    RetrievalRequest, RetrievalResponse,
    RebuildIndexRequest, SessionHistoryResponse, HealthResponse
)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s"
)
logger = logging.getLogger(__name__)


# ── Startup / shutdown ────────────────────────────────────────────────────────

@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Starting Insurance ChatBot API ...")
    await get_pool()

    if not retrieval_engine.load_index():
        logger.info("No index on disk — building from DB ...")
        await retrieval_engine.build_index()

    yield

    await close_pool()
    logger.info("Shutdown complete.")


# ── App ───────────────────────────────────────────────────────────────────────

app = FastAPI(
    title="Insurance ChatBot API",
    description=(
        "Agentic AI insurance assistant — "
        "LangGraph + Hybrid RAG (BM25 + FAISS) + NLI hallucination detection. "
        "100% free & open-source stack."
    ),
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


# ── Chat ──────────────────────────────────────────────────────────────────────

@app.post("/chat", response_model=ChatResponse, tags=["Chat"])
async def chat_endpoint(req: ChatRequest):
    """
    Main conversational endpoint.
    - Maintains multi-turn session memory
    - Runs LangGraph agent with tool-calling
    - Applies NLI hallucination check on every response
    """
    session_id = req.session_id or str(uuid.uuid4())
    try:
        result = await chat(req.message, session_id)
        return ChatResponse(**result)
    except Exception as exc:
        logger.error("Chat error: %s", exc, exc_info=True)
        raise HTTPException(status_code=500, detail=str(exc))


# ── Policy REST endpoints ─────────────────────────────────────────────────────

@app.get("/policies/{policy_number}", tags=["Policies"])
async def get_policy(policy_number: str):
    """Fetch a single policy by number."""
    policy = await get_policy_by_number(policy_number)
    if not policy:
        raise HTTPException(status_code=404, detail="Policy not found")
    return policy

@app.get("/policies/{policy_number}/claims", tags=["Policies"])
async def get_claims(policy_number: str):
    """All claims filed under a policy."""
    claims = await get_claims_by_policy(policy_number)
    return {"policy_number": policy_number, "claims": claims, "total": len(claims)}

@app.get("/policies/type/{policy_type}", tags=["Policies"])
async def get_by_type(policy_type: str):
    """Active policies by type: health | auto | life | home."""
    policies = await get_policies_by_type(policy_type)
    return {"policy_type": policy_type, "policies": policies, "total": len(policies)}


# ── Retrieval (test / debug) ──────────────────────────────────────────────────

@app.post("/retrieve", response_model=RetrievalResponse, tags=["Retrieval"])
async def retrieve(req: RetrievalRequest):
    """Direct hybrid retrieval — useful for evaluating retrieval quality."""
    import time
    t0      = time.time()
    results = retrieval_engine.retrieve(
        req.query,
        policy_type_filter=req.policy_type,
        top_k=req.top_k or 3
    )
    return RetrievalResponse(
        query=req.query,
        results=results,
        count=len(results),
        latency_ms=int((time.time() - t0) * 1000)
    )


# ── Admin ─────────────────────────────────────────────────────────────────────

@app.post("/admin/rebuild-index", tags=["Admin"])
async def rebuild_index(req: RebuildIndexRequest,
                         background_tasks: BackgroundTasks):
    """Rebuild FAISS + BM25 index from latest DB content (background task)."""
    if not req.confirm:
        raise HTTPException(status_code=400,
                            detail="Set confirm=true to trigger rebuild")
    background_tasks.add_task(retrieval_engine.build_index)
    return {"message": "Index rebuild started in background"}


# ── Sessions ──────────────────────────────────────────────────────────────────

@app.get("/sessions/{session_id}/history",
         response_model=SessionHistoryResponse, tags=["Sessions"])
async def session_history(session_id: str,
                           limit: int = Query(10, ge=1, le=50)):
    """Conversation history for a session."""
    history = await get_conversation_history(session_id, limit=limit)
    return SessionHistoryResponse(
        session_id=session_id,
        history=history,
        count=len(history)
    )


# ── Health ────────────────────────────────────────────────────────────────────

@app.get("/health", response_model=HealthResponse, tags=["Health"])
async def health():
    """Liveness probe — used by Docker HEALTHCHECK and load balancers."""
    return HealthResponse(
        status="healthy",
        service="insurance-chatbot",
        index_ready=retrieval_engine.is_built,
        index_chunks=len(retrieval_engine.corpus)
    )

@app.get("/", tags=["Health"])
async def root():
    return {"service": "Insurance ChatBot API", "docs": "/docs"}