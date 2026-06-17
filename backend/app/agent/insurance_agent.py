import asyncio
import logging
import time
from typing import List, Annotated, TypedDict, Optional

from langchain_core.messages import (
    BaseMessage,
    HumanMessage,
    AIMessage,
    SystemMessage,
    ToolMessage,
)
from langchain_groq import ChatGroq
from langgraph.graph import StateGraph, END
from langgraph.prebuilt import ToolNode

from app.config import config
from app.agent.prompts import SYSTEM_PROMPT
from app.agent.agent_tools import INSURANCE_TOOLS, set_session
from app.safety.hallucination_detector import hallucination_detector
from app.database import get_conversation_history, save_conversation

logger = logging.getLogger(__name__)

# ── LLM (Groq — free) ───────────────────────────────────────────────────────

llm = ChatGroq(
    api_key=config.GROQ_API_KEY,
    model=config.LLM_MODEL,
    temperature=0.1,
    max_tokens=2048
)

# ── State ─────────────────────────────────────────────────────────────────────

class AgentState(TypedDict):
    messages:          Annotated[List[BaseMessage], lambda x, y: x + y]
    session_id:        str
    retrieved_context: str
    confidence_score:  float
    is_flagged:        bool
    tool_calls_count:  int

# ── Nodes ─────────────────────────────────────────────────────────────────────

def agent_node(state: AgentState) -> AgentState:
    """LLM reasoning: decide next tool or produce final answer."""
    llm_with_tools = llm.bind_tools(INSURANCE_TOOLS)
    response       = llm_with_tools.invoke(state["messages"])
    return {**state, "messages": [response]}


def tool_node(state: AgentState) -> AgentState:
    """Execute whichever tool the LLM chose; collect context."""
    executor = ToolNode(INSURANCE_TOOLS)
    result   = executor.invoke(state)

    tool_outputs = [
        msg.content for msg in result["messages"]
        if isinstance(msg, ToolMessage)
    ]
    new_context = state["retrieved_context"] + "\n" + "\n\n".join(tool_outputs)

    return {
        **result,
        "retrieved_context": new_context,
        "tool_calls_count":  state["tool_calls_count"] + 1,
    }


def hallucination_node(state: AgentState) -> AgentState:
    """Post-generation NLI entailment check on the final response."""
    final_text = ""
    for msg in reversed(state["messages"]):
        if isinstance(msg, AIMessage) and not getattr(msg, "tool_calls", None):
            final_text = msg.content
            break

    if final_text and state["retrieved_context"]:
        confidence, flagged = hallucination_detector.check(
            final_text, state["retrieved_context"]
        )
    else:
        confidence, flagged = 0.85, False

    return {**state, "confidence_score": confidence, "is_flagged": flagged}


def router(state: AgentState) -> str:
    """Route after agent node: call tools, run hallucination check, or end."""
    last = state["messages"][-1]
    if state["tool_calls_count"] >= 5:
        return "hallucination_check"
    if isinstance(last, AIMessage) and getattr(last, "tool_calls", None):
        return "tools"
    return "hallucination_check"

# ── Graph ─────────────────────────────────────────────────────────────────────

def build_agent():
    g = StateGraph(AgentState)
    g.add_node("agent",              agent_node)
    g.add_node("tools",              tool_node)
    g.add_node("hallucination_check", hallucination_node)

    g.set_entry_point("agent")
    g.add_conditional_edges("agent", router, {
        "tools":              "tools",
        "hallucination_check": "hallucination_check",
    })
    g.add_edge("tools",              "agent")
    g.add_edge("hallucination_check", END)
    return g.compile()

insurance_agent = build_agent()

# ── Public interface ──────────────────────────────────────────────────────────

async def chat(user_message: str, session_id: str) -> dict:
    """
    Full pipeline: load memory → run agent → hallucination check → persist.
    """
    t0 = time.time()
    set_session(session_id)

    # Multi-turn memory: inject last 6 turns as message history
    history  = await get_conversation_history(session_id, limit=6)
    messages: List[BaseMessage] = [SystemMessage(content=SYSTEM_PROMPT)]
    for h in history:
        messages.append(HumanMessage(content=h["user_message"]))
        messages.append(AIMessage(content=h["bot_response"]))
    messages.append(HumanMessage(content=user_message))

    initial_state = AgentState(
        messages=messages,
        session_id=session_id,
        retrieved_context="",
        confidence_score=0.85,
        is_flagged=False,
        tool_calls_count=0,
    )

    # LangGraph runs synchronously; offload to thread to keep FastAPI async
    final_state = await asyncio.get_event_loop().run_in_executor(
        None, insurance_agent.invoke, initial_state
    )

    # Extract last non-tool AI message
    bot_response = ""
    for msg in reversed(final_state["messages"]):
        if isinstance(msg, AIMessage) and not getattr(msg, "tool_calls", None):
            bot_response = msg.content
            break

    if final_state["is_flagged"]:
        bot_response += (
            "\n\n⚠️ *This response could not be fully verified against our "
            "policy documents. Please confirm details with our helpline.*"
        )

    latency_ms = int((time.time() - t0) * 1000)

    await save_conversation(
        session_id=session_id,
        user_msg=user_message,
        bot_response=bot_response,
        context=final_state["retrieved_context"][:2000],
        confidence=final_state["confidence_score"],
        flagged=final_state["is_flagged"],
    )

    return {
        "response":        bot_response,
        "session_id":      session_id,
        "confidence_score": final_state["confidence_score"],
        "is_flagged":      final_state["is_flagged"],
        "latency_ms":      latency_ms,
        "tool_calls":      final_state["tool_calls_count"],
    }