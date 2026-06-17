from pydantic import BaseModel, Field
from typing import Optional, List, Any
from datetime import datetime

# ── Chat ────────────────────────────────────────────────────────────────────

class ChatRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=2000,
                         example="What is covered under my health insurance?")
    session_id: Optional[str] = Field(
        default=None,
        description="Reuse an existing session ID for multi-turn memory. "
                    "Leave blank to start a new session."
    )

class ChatResponse(BaseModel):
    response: str
    session_id: str
    confidence_score: float
    is_flagged: bool
    latency_ms: int
    tool_calls: int

# ── Retrieval ────────────────────────────────────────────────────────────────

class RetrievalRequest(BaseModel):
    query: str = Field(..., example="What is not covered in health insurance?")
    policy_type: Optional[str] = Field(
        default=None,
        description="Filter by policy type: health | auto | life | home"
    )
    top_k: Optional[int] = Field(default=3, ge=1, le=10)

class RetrievalResult(BaseModel):
    text: str
    score: float
    metadata: dict

class RetrievalResponse(BaseModel):
    query: str
    results: List[RetrievalResult]
    count: int
    latency_ms: int

# ── Admin ────────────────────────────────────────────────────────────────────

class RebuildIndexRequest(BaseModel):
    confirm: bool = Field(
        default=False,
        description="Must be true to trigger an index rebuild"
    )

# ── Conversation ─────────────────────────────────────────────────────────────

class ConversationTurn(BaseModel):
    user_message: str
    bot_response: str
    created_at: Optional[datetime]

class SessionHistoryResponse(BaseModel):
    session_id: str
    history: List[ConversationTurn]
    count: int

# ── Health ───────────────────────────────────────────────────────────────────

class HealthResponse(BaseModel):
    status: str
    service: str
    index_ready: bool
    index_chunks: int