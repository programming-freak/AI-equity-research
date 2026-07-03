from __future__ import annotations

from utils.config import get_settings


class ResearchAssistant:
    """Document-grounded assistant facade with deterministic fallback behavior."""

    def answer(self, question: str, context: str) -> str:
        settings = get_settings()
        if not settings.openai_api_key:
            return self._fallback_answer(question, context)
        try:
            from langchain_openai import ChatOpenAI

            llm = ChatOpenAI(model="gpt-4o-mini", api_key=settings.openai_api_key, temperature=0.1)
            response = llm.invoke(
                "Answer using only the provided equity research context.\n"
                f"Question: {question}\nContext:\n{context[:12000]}"
            )
            return str(response.content)
        except Exception:
            return self._fallback_answer(question, context)

    def _fallback_answer(self, question: str, context: str) -> str:
        excerpt = " ".join(context.split())[:700]
        return (
            "AI provider is not configured, so this is a context-only extractive response. "
            f"Question: {question}. Relevant context: {excerpt}"
        )
