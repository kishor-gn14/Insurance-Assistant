# app/database_sync.py
# Synchronous DB access using psycopg2 — used exclusively by agent tools
# which run inside thread executors (no async allowed there).

import psycopg2
import psycopg2.extras
import json
import logging
from typing import Optional, List, Dict
from app.config import config

logger = logging.getLogger(__name__)


def _get_conn():
    """Open a fresh short-lived connection. Tools are called infrequently."""
    return psycopg2.connect(config.DATABASE_URL)


def _fetchone(sql: str, *params) -> Optional[Dict]:
    with _get_conn() as conn:
        with conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor) as cur:
            cur.execute(sql, params)
            row = cur.fetchone()
            return dict(row) if row else None


def _fetchall(sql: str, *params) -> List[Dict]:
    with _get_conn() as conn:
        with conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor) as cur:
            cur.execute(sql, params)
            return [dict(r) for r in cur.fetchall()]


def _execute(sql: str, *params):
    with _get_conn() as conn:
        with conn.cursor() as cur:
            cur.execute(sql, params)
        conn.commit()


# ── Policies ──────────────────────────────────────────────────────────────────

def sync_get_policy_by_number(policy_number: str) -> Optional[Dict]:
    return _fetchone(
        "SELECT * FROM insurance_policies WHERE policy_number = %s",
        policy_number.upper()
    )

def sync_get_policies_by_holder(name: str) -> List[Dict]:
    return _fetchall(
        "SELECT * FROM insurance_policies WHERE LOWER(holder_name) LIKE LOWER(%s)",
        f"%{name}%"
    )

# ── Claims ────────────────────────────────────────────────────────────────────

def sync_get_claim_by_number(claim_number: str) -> Optional[Dict]:
    return _fetchone(
        "SELECT * FROM insurance_claims WHERE claim_number = %s",
        claim_number.upper()
    )

def sync_get_claims_by_policy(policy_number: str) -> List[Dict]:
    return _fetchall(
        "SELECT * FROM insurance_claims WHERE policy_number = %s ORDER BY filed_date DESC",
        policy_number.upper()
    )

# ── Logs ──────────────────────────────────────────────────────────────────────

def sync_log_agent_action(session_id: str, tool: str,
                           tool_input: Dict, tool_output: str, latency_ms: int):
    try:
        _execute(
            """INSERT INTO agent_logs
               (session_id, tool_used, tool_input, tool_output, latency_ms)
               VALUES (%s, %s, %s, %s, %s)""",
            session_id, tool, json.dumps(tool_input), tool_output[:1000], latency_ms
        )
    except Exception as e:
        logger.warning("Failed to log agent action: %s", e)