"""
LangGraph orchestrator — builds and compiles the multi-agent workflow.

Flow
----
1. **router_node**  – classifies the query.
2. **route_query**  – conditional edge that sends to the right specialist node.
3. **technical_node / billing_node / general_node** – specialist generates a
   response and may invoke tools.
4. **tool_node** – executes any tool calls requested by a specialist.
5. **should_continue** – if the specialist still has pending tool calls, loop
   back to the tool node; otherwise finish.
6. **escalation_node / off_topic_node** – terminal nodes for non-standard paths.
"""

from __future__ import annotations

import json
import uuid
from typing import Literal

from langchain_core.messages import AIMessage, HumanMessage, ToolMessage
from langgraph.graph import END, StateGraph
from langgraph.prebuilt import ToolNode

from bank_support.agents import (
    get_billing_agent,
    get_general_agent,
    get_router_agent,
    get_technical_agent,
)
from bank_support.config import (
    CATEGORY_BILLING,
    CATEGORY_ESCALATE,
    CATEGORY_GENERAL,
    CATEGORY_OFF_TOPIC,
    CATEGORY_TECHNICAL,
)
from bank_support.prompts import ESCALATION_MESSAGE, OFF_TOPIC_MESSAGE
from bank_support.state import AgentState
from bank_support.tools import ALL_TOOLS


# ═══════════════════════════════════════════════════════════════════════════
# Node implementations
# ═══════════════════════════════════════════════════════════════════════════


def router_node(state: AgentState) -> dict:
    """Classify the user query into a category."""
    llm, system_msg = get_router_agent()
    response = llm.invoke([system_msg] + list(state["messages"]))

    # Parse the JSON classification from the LLM
    try:
        result = json.loads(response.content)
        category = result.get("category", CATEGORY_GENERAL)
    except (json.JSONDecodeError, AttributeError):
        # Fallback: try to extract category from plain text
        text = response.content.lower()
        if "technical" in text:
            category = CATEGORY_TECHNICAL
        elif "billing" in text:
            category = CATEGORY_BILLING
        elif "off_topic" in text or "off topic" in text:
            category = CATEGORY_OFF_TOPIC
        elif "escalat" in text:
            category = CATEGORY_ESCALATE
        else:
            category = CATEGORY_GENERAL

    return {"category": category}


def technical_node(state: AgentState) -> dict:
    """Handle technical support queries."""
    llm, system_msg = get_technical_agent()
    response = llm.invoke([system_msg] + list(state["messages"]))
    return {"messages": [response]}


def billing_node(state: AgentState) -> dict:
    """Handle billing queries."""
    llm, system_msg = get_billing_agent()
    response = llm.invoke([system_msg] + list(state["messages"]))
    return {"messages": [response]}


def general_node(state: AgentState) -> dict:
    """Handle general banking queries."""
    llm, system_msg = get_general_agent()
    response = llm.invoke([system_msg] + list(state["messages"]))
    return {"messages": [response]}


def escalation_node(state: AgentState) -> dict:
    """Simulate escalation to a human agent."""
    ticket_id = str(uuid.uuid4())[:8].upper()
    message = ESCALATION_MESSAGE.format(ticket_id=ticket_id)
    return {
        "messages": [AIMessage(content=message)],
        "ticket_id": ticket_id,
    }


def off_topic_node(state: AgentState) -> dict:
    """Politely inform the user the query is outside scope."""
    return {"messages": [AIMessage(content=OFF_TOPIC_MESSAGE)]}


# ═══════════════════════════════════════════════════════════════════════════
# Conditional edges
# ═══════════════════════════════════════════════════════════════════════════


def route_query(state: AgentState) -> str:
    """Route to the correct specialist node based on category."""
    category = state.get("category", CATEGORY_GENERAL)
    routing_map = {
        CATEGORY_TECHNICAL: "technical_node",
        CATEGORY_BILLING: "billing_node",
        CATEGORY_GENERAL: "general_node",
        CATEGORY_ESCALATE: "escalation_node",
        CATEGORY_OFF_TOPIC: "off_topic_node",
    }
    return routing_map.get(category, "general_node")


def should_continue(state: AgentState) -> str:
    """Decide whether to call tools or finish after a specialist response."""
    last_message = state["messages"][-1]
    if hasattr(last_message, "tool_calls") and last_message.tool_calls:
        return "tool_node"
    return END


# ═══════════════════════════════════════════════════════════════════════════
# Graph construction
# ═══════════════════════════════════════════════════════════════════════════


def build_graph() -> StateGraph:
    """Construct and compile the multi-agent LangGraph workflow.

    Returns a compiled graph that can be invoked with
    ``graph.invoke({"messages": [HumanMessage(content="...")]})``
    """
    tool_node = ToolNode(ALL_TOOLS)

    workflow = StateGraph(AgentState)

    # ── Add nodes ────────────────────────────────────────────────────────
    workflow.add_node("router_node", router_node)
    workflow.add_node("technical_node", technical_node)
    workflow.add_node("billing_node", billing_node)
    workflow.add_node("general_node", general_node)
    workflow.add_node("escalation_node", escalation_node)
    workflow.add_node("off_topic_node", off_topic_node)
    workflow.add_node("tool_node", tool_node)

    # ── Entry point ──────────────────────────────────────────────────────
    workflow.set_entry_point("router_node")

    # ── Router → specialist (conditional) ────────────────────────────────
    workflow.add_conditional_edges(
        "router_node",
        route_query,
        {
            "technical_node": "technical_node",
            "billing_node": "billing_node",
            "general_node": "general_node",
            "escalation_node": "escalation_node",
            "off_topic_node": "off_topic_node",
        },
    )

    # ── Specialist → tool or END (conditional) ──────────────────────────
    for specialist in ("technical_node", "billing_node", "general_node"):
        workflow.add_conditional_edges(
            specialist,
            should_continue,
            {
                "tool_node": "tool_node",
                END: END,
            },
        )

    # ── After tools, return to the specialist that invoked them ─────────
    # We use a simple heuristic: route back based on the stored category
    def route_after_tool(state: AgentState) -> str:
        cat = state.get("category", CATEGORY_GENERAL)
        return {
            CATEGORY_TECHNICAL: "technical_node",
            CATEGORY_BILLING: "billing_node",
            CATEGORY_GENERAL: "general_node",
        }.get(cat, "general_node")

    workflow.add_conditional_edges(
        "tool_node",
        route_after_tool,
        {
            "technical_node": "technical_node",
            "billing_node": "billing_node",
            "general_node": "general_node",
        },
    )

    # ── Terminal nodes ───────────────────────────────────────────────────
    workflow.add_edge("escalation_node", END)
    workflow.add_edge("off_topic_node", END)

    return workflow.compile()


# Pre-built compiled graph — import and use directly
graph = build_graph()
