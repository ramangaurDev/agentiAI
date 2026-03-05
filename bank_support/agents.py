"""
Individual agent definitions.

Each function returns a runnable that can be invoked inside the LangGraph
workflow.  Agents that need tools are bound via `llm.bind_tools(...)`.
"""

from langchain_openai import ChatOpenAI
from langchain_core.messages import SystemMessage

from bank_support.config import LLM_MODEL, LLM_TEMPERATURE
from bank_support.prompts import (
    ROUTER_SYSTEM_PROMPT,
    TECHNICAL_SYSTEM_PROMPT,
    BILLING_SYSTEM_PROMPT,
    GENERAL_SYSTEM_PROMPT,
)
from bank_support.tools import ALL_TOOLS


def _build_llm(**kwargs) -> ChatOpenAI:
    """Create consistency-configured ChatOpenAI instance."""
    return ChatOpenAI(
        model=kwargs.pop("model", LLM_MODEL),
        temperature=kwargs.pop("temperature", LLM_TEMPERATURE),
        **kwargs,
    )


# ── Router Agent ────────────────────────────────────────────────────────────

def get_router_agent():
    """Return the router/classifier LLM (no tools — pure classification)."""
    llm = _build_llm()
    return llm, SystemMessage(content=ROUTER_SYSTEM_PROMPT)


# ── Specialist Agents (with tools) ──────────────────────────────────────────

def get_technical_agent():
    """Return the technical support LLM with tools bound."""
    llm = _build_llm()
    llm_with_tools = llm.bind_tools(ALL_TOOLS)
    return llm_with_tools, SystemMessage(content=TECHNICAL_SYSTEM_PROMPT)


def get_billing_agent():
    """Return the billing support LLM with tools bound."""
    llm = _build_llm()
    llm_with_tools = llm.bind_tools(ALL_TOOLS)
    return llm_with_tools, SystemMessage(content=BILLING_SYSTEM_PROMPT)


def get_general_agent():
    """Return the general support LLM (tools optional but available)."""
    llm = _build_llm()
    llm_with_tools = llm.bind_tools(ALL_TOOLS)
    return llm_with_tools, SystemMessage(content=GENERAL_SYSTEM_PROMPT)
