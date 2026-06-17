import json
import logging
from typing import Optional, List, Dict
import asyncpg
from app.config import config

logger = logging.getLogger(__name__)
_pool: Optional[asyncpg.Pool] = None


# ── Pool lifecycle ───────────────────────────────────────────────────────────

async def get_pool() -> asyncpg.Pool:
    global _pool
    if _pool is None:
        _pool = await asyncpg.create_pool(
            config.DATABASE_URL,
            min_size=5,
            max_size=20,
            command_timeout=30
        )
        logger.info("Database pool created")
    return _pool

async def close_pool():
    global _pool
    if _pool:
        await _pool.close()
        _pool = None
        logger.info("Database pool closed")


# ── Policies ─────────────────────────────────────────────────────────────────

async def get_policy_by_number(policy_number: str) -> Optional[Dict]:
    pool = await get_pool()
    async with pool.acquire() as conn:
        row = await conn.fetchrow(
            "SELECT * FROM insurance_policies WHERE policy_number = $1",
            policy_number.upper()
        )
        return dict(row) if row else None

async def get_policies_by_holder(name: str) -> List[Dict]:
    pool = await get_pool()
    async with pool.acquire() as conn:
        rows = await conn.fetch(
            "SELECT * FROM insurance_policies WHERE LOWER(holder_name) LIKE LOWER($1)",
            f"%{name}%"
        )
        return [dict(r) for r in rows]

async def get_policies_by_type(policy_type: str) -> List[Dict]:
    pool = await get_pool()
    async with pool.acquire() as conn:
        rows = await conn.fetch(
            "SELECT * FROM insurance_policies WHERE policy_type = $1 AND status = 'active'",
            policy_type.lower()
        )
        return [dict(r) for r in rows]


# ── Claims ────────────────────────────────────────────────────────────────────

async def get_claim_by_number(claim_number: str) -> Optional[Dict]:
    pool = await get_pool()
    async with pool.acquire() as conn:
        row = await conn.fetchrow(
            "SELECT * FROM insurance_claims WHERE claim_number = $1",
            claim_number.upper()
        )
        return dict(row) if row else None

async def get_claims_by_policy(policy_number: str) -> List[Dict]:
    pool = await get_pool()
    async with pool.acquire() as conn:
        rows = await conn.fetch(
            "SELECT * FROM insurance_claims WHERE policy_number = $1 ORDER BY filed_date DESC",
            policy_number.upper()
        )
        return [dict(r) for r in rows]


# ── Policy Documents ──────────────────────────────────────────────────────────

async def get_all_policy_documents() -> List[Dict]:
    pool = await get_pool()
    async with pool.acquire() as conn:
        rows = await conn.fetch("SELECT * FROM policy_documents")
        return [dict(r) for r in rows]


# ── Conversation History ──────────────────────────────────────────────────────

async def save_conversation(session_id: str, user_msg: str, bot_response: str,
                             context: str, confidence: float, flagged: bool):
    pool = await get_pool()
    async with pool.acquire() as conn:
        await conn.execute("""
            INSERT INTO conversation_history
            (session_id, user_message, bot_response, retrieved_context,
             confidence_score, flagged_hallucination)
            VALUES ($1, $2, $3, $4, $5, $6)
        """, session_id, user_msg, bot_response, context, confidence, flagged)

async def get_conversation_history(session_id: str, limit: int = 6) -> List[Dict]:
    pool = await get_pool()
    async with pool.acquire() as conn:
        rows = await conn.fetch("""
            SELECT user_message, bot_response, created_at
            FROM conversation_history
            WHERE session_id = $1
            ORDER BY created_at DESC
            LIMIT $2
        """, session_id, limit)
        return [dict(r) for r in reversed(rows)]


# ── Agent Logs ────────────────────────────────────────────────────────────────

async def log_agent_action(session_id: str, tool: str, tool_input: Dict,
                            tool_output: str, latency_ms: int):
    pool = await get_pool()
    async with pool.acquire() as conn:
        await conn.execute("""
            INSERT INTO agent_logs
            (session_id, tool_used, tool_input, tool_output, latency_ms)
            VALUES ($1, $2, $3, $4, $5)
        """, session_id, tool, json.dumps(tool_input), tool_output[:1000], latency_ms)