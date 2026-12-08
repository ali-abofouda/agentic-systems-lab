"""LangGraph Studio runnable agent entrypoint (configured via langgraph.json)."""

from __future__ import annotations

import os
from typing import Annotated, TypedDict

from dotenv import load_dotenv
from langchain_core.language_models.chat_models import BaseChatModel
from langchain_core.messages import AnyMessage
from langgraph.graph import START, StateGraph
from langgraph.graph.message import add_messages
from langgraph.prebuilt import ToolNode, tools_condition

load_dotenv(override=True)


class State(TypedDict):
    """Shared conversation state for the Studio debugging agent."""

    messages: Annotated[list[AnyMessage], add_messages]


def get_llm() -> BaseChatModel:
    """Initialize ChatGroq (default) or ChatGoogleGenerativeAI fallback."""
    if os.getenv("GROQ_API_KEY"):
        from langchain_groq import ChatGroq

        return ChatGroq(
            model=os.getenv("GROQ_MODEL", "openai/gpt-oss-120b"), temperature=0
        )
    if os.getenv("GOOGLE_API_KEY"):
        from langchain_google_genai import ChatGoogleGenerativeAI

        return ChatGoogleGenerativeAI(
            model=os.getenv("GEMINI_MODEL", "gemini-2.5-flash"), temperature=0
        )
    raise EnvironmentError("Set GROQ_API_KEY or GOOGLE_API_KEY in .env.")


def get_shipping_rate(city: str) -> dict:
    """Return deterministic shipping fee (EGP) and ETA days for a supported city."""
    rates = {
        "cairo": {"fee_egp": 45, "eta_days": 1},
        "alexandria": {"fee_egp": 65, "eta_days": 2},
        "giza": {"fee_egp": 50, "eta_days": 1},
    }
    info = rates.get(city.strip().lower())
    if not info:
        return {"error": f"Shipping is not available for '{city}'."}
    return {"city": city, **info}


def calculate_order_total(subtotal_egp: float, shipping_fee_egp: float) -> float:
    """Add subtotal and shipping fee deterministically."""
    return round(subtotal_egp + shipping_fee_egp, 2)


def make_tool_agent_graph():
    """Build and compile a ReAct StateGraph for LangGraph Studio."""
    tools = [get_shipping_rate, calculate_order_total]
    llm_with_tools = get_llm().bind_tools(tools)

    def call_model(state: State) -> dict[str, list[AnyMessage]]:
        return {"messages": [llm_with_tools.invoke(state["messages"])]}

    builder = StateGraph(State)
    builder.add_node("agent", call_model)
    builder.add_node("tools", ToolNode(tools))
    builder.add_edge(START, "agent")
    builder.add_conditional_edges("agent", tools_condition)
    builder.add_edge("tools", "agent")
    return builder.compile()


# Exported compiled graph referenced by langgraph.json
agent = make_tool_agent_graph()
