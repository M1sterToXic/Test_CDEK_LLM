from typing import Any, TypedDict


class ChatState(TypedDict, total=False):
    session_id: str
    user_message: str
    effective_query: str
    history: list[dict[str, str]]
    selected_country: str | None
    detected_country: str | None
    pending_question: str | None
    query_requires_country: bool
    needs_clarification: bool
    clarification_question: str | None
    retrieved_docs: list[Any]
    answer: str
    sources: list[str]
    new_pending_question: str | None
