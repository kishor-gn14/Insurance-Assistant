# app/agent/agent_tools.py
import time
import logging
from typing import Optional
from langchain.tools import tool

from app.database_sync import (
    sync_get_policy_by_number,
    sync_get_policies_by_holder,
    sync_get_claim_by_number,
    sync_get_claims_by_policy,
    sync_log_agent_action,
)
from app.retrieval.retrieval_engine import retrieval_engine

logger = logging.getLogger(__name__)

_session_id = "default"

def set_session(sid: str):
    global _session_id
    _session_id = sid


# ── Tools (plain sync functions — required by LangGraph ToolNode) ─────────────

@tool
def lookup_policy(policy_number: str) -> str:
    """
    Look up an insurance policy by its policy number.
    Use when the user provides a policy number like POL-2024-001.
    Returns: type, holder, status, coverage, premium, validity dates.
    """
    t0     = time.time()
    policy = sync_get_policy_by_number(policy_number)
    ms     = int((time.time() - t0) * 1000)

    if not policy:
        result = f"No policy found with number '{policy_number}'."
    else:
        result = (
            f"Policy Number : {policy['policy_number']}\n"
            f"Type          : {policy['policy_type'].title()} Insurance\n"
            f"Holder        : {policy['holder_name']}\n"
            f"Status        : {policy['status'].upper()}\n"
            f"Coverage      : ₹{policy['coverage_amount']:,.0f}\n"
            f"Annual Premium: ₹{policy['premium_amount']:,.0f}\n"
            f"Deductible    : ₹{policy['deductible']:,.0f}\n"
            f"Valid From    : {policy['start_date']}\n"
            f"Valid Until   : {policy['end_date']}"
        )

    sync_log_agent_action(_session_id, "lookup_policy",
                          {"policy_number": policy_number}, result, ms)
    return result


@tool
def lookup_policy_by_name(holder_name: str) -> str:
    """
    Find all policies registered under a given holder name.
    Use when the user gives their name instead of a policy number.
    Input: full or partial name.
    """
    t0       = time.time()
    policies = sync_get_policies_by_holder(holder_name)
    ms       = int((time.time() - t0) * 1000)

    if not policies:
        result = f"No policies found for holder name '{holder_name}'."
    else:
        lines = [f"Found {len(policies)} policy(ies) for '{holder_name}':"]
        for p in policies:
            lines.append(
                f"  • {p['policy_number']} | {p['policy_type'].title()} | "
                f"Status: {p['status'].upper()} | "
                f"Coverage: ₹{p['coverage_amount']:,.0f}"
            )
        result = "\n".join(lines)

    sync_log_agent_action(_session_id, "lookup_policy_by_name",
                          {"holder_name": holder_name}, result, ms)
    return result


@tool
def check_claim_status(claim_or_policy_number: str) -> str:
    """
    Check the status of a claim by claim number (CLM-XXXX-XXX)
    or list all claims under a policy number (POL-XXXX-XXX).
    Use when the user asks about claim approval, settlement, or pending status.
    """
    t0  = time.time()
    num = claim_or_policy_number.strip().upper()

    if num.startswith("CLM"):
        claim = sync_get_claim_by_number(num)
        if not claim:
            result = f"No claim found with number '{num}'."
        else:
            approved = (f"₹{claim['approved_amount']:,.0f}"
                        if claim["approved_amount"] else "Pending")
            settled  = claim["settled_date"] or "Not yet settled"
            result = (
                f"Claim Number    : {claim['claim_number']}\n"
                f"Type            : {claim['claim_type'].title()}\n"
                f"Description     : {claim['description']}\n"
                f"Claimed Amount  : ₹{claim['claim_amount']:,.0f}\n"
                f"Approved Amount : {approved}\n"
                f"Status          : {claim['status'].upper().replace('_', ' ')}\n"
                f"Filed On        : {claim['filed_date']}\n"
                f"Settled On      : {settled}\n"
                f"Adjuster Notes  : {claim['adjuster_notes'] or 'N/A'}"
            )
    else:
        claims = sync_get_claims_by_policy(num)
        if not claims:
            result = f"No claims found for policy '{num}'."
        else:
            lines = [f"Claims under policy {num}:"]
            for c in claims:
                lines.append(
                    f"  • {c['claim_number']} | {c['claim_type'].title()} | "
                    f"₹{c['claim_amount']:,.0f} | "
                    f"Status: {c['status'].upper()} | "
                    f"Filed: {c['filed_date']}"
                )
            result = "\n".join(lines)

    ms = int((time.time() - t0) * 1000)
    sync_log_agent_action(_session_id, "check_claim_status",
                          {"input": claim_or_policy_number}, result, ms)
    return result


@tool
def retrieve_policy_info(query: str, policy_type: Optional[str] = None) -> str:
    """
    Search the insurance knowledge base for coverage details, exclusions,
    claim procedures, FAQs, and policy terms.
    Use for any general insurance question that does not require personal policy data.
    Optional policy_type filter: health | auto | life | home
    """
    t0      = time.time()
    results = retrieval_engine.retrieve(query, policy_type_filter=policy_type)
    ms      = int((time.time() - t0) * 1000)

    if not results:
        result = "No relevant information found in the knowledge base."
    else:
        parts = []
        for i, r in enumerate(results, 1):
            m = r["metadata"]
            parts.append(
                f"[Source {i} | {m['title']} | "
                f"{m['policy_type'].title()} | {m['category'].title()} | "
                f"Score: {r['score']:.2f}]\n{r['text']}"
            )
        result = "\n\n---\n\n".join(parts)

    sync_log_agent_action(_session_id, "retrieve_policy_info",
                          {"query": query, "filter": policy_type},
                          result[:500], ms)
    return result


@tool
def calculate_premium_estimate(policy_type: str,
                                coverage_amount: float,
                                age: int,
                                city_tier: str = "metro") -> str:
    """
    Estimate insurance premium based on policy type, coverage, age, and city tier.
    Use when the user asks how much a policy costs or wants a premium quote.
    policy_type     : health | auto | life | home
    coverage_amount : amount in rupees e.g. 500000 for 5 lakh
    age             : applicant age in years
    city_tier       : metro | non-metro
    """
    base_rates = {"health": 0.025, "auto": 0.040,
                  "life":   0.008, "home": 0.015}

    def age_factor(a: int) -> float:
        if a < 30:  return 0.80
        if a < 45:  return 1.00
        if a < 60:  return 1.40
        return 1.90

    base    = base_rates.get(policy_type.lower(), 0.02)
    af      = age_factor(age)
    cf      = 1.2 if city_tier.lower() == "metro" else 1.0
    annual  = coverage_amount * base * af * cf
    monthly = annual / 12

    result = (
        f"Premium Estimate — {policy_type.title()} Insurance\n"
        f"Coverage         : ₹{coverage_amount:,.0f}\n"
        f"Age Factor       : {af}x  |  City Factor: {cf}x\n"
        f"Est. Annual      : ₹{annual:,.0f}\n"
        f"Est. Monthly     : ₹{monthly:,.0f}\n"
        f"(Actual premium varies with medical history, vehicle model, "
        f"and underwriting assessment.)"
    )

    sync_log_agent_action(_session_id, "calculate_premium_estimate",
                          {"type": policy_type, "coverage": coverage_amount,
                           "age": age}, result, 0)
    return result


INSURANCE_TOOLS = [
    lookup_policy,
    lookup_policy_by_name,
    check_claim_status,
    retrieve_policy_info,
    calculate_premium_estimate,
]