from __future__ import annotations

from typing import TYPE_CHECKING, Any

from config import GROQ_MODEL, require_groq_api_key

if TYPE_CHECKING:
    from crewai import LLM as CrewAILLM
    from langchain_groq import ChatGroq


def create_langchain_groq_llm(**kwargs: Any) -> ChatGroq:
    from langchain_groq import ChatGroq

    return ChatGroq(
        model=GROQ_MODEL,
        api_key=require_groq_api_key(),
        **kwargs,
    )


def create_crewai_groq_llm(**kwargs: Any) -> CrewAILLM:
    from crewai import LLM

    return LLM(
        model=f"groq/{GROQ_MODEL}",
        api_key=require_groq_api_key(),
        **kwargs,
    )
