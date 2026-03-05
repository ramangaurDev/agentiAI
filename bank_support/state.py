"""
State definition for the LangGraph workflow.
"""

from __future__ import annotations

import operator
from typing import Annotated, Sequence, TypedDict

from langchain_core.messages import BaseMessage


class AgentState(TypedDict):
    """Shared state that flows through the LangGraph graph.

    Attributes
    ----------
    messages : list[BaseMessage]
        The full conversation history (user + agent messages).
    category : str
        Query classification produced by the Router Agent.
    ticket_id : str
        Generated ticket ID (used if escalation occurs).
    """

    messages: Annotated[Sequence[BaseMessage], operator.add]
    category: str
    ticket_id: str
