import re

from app.graph.state import ChatState
from app.rag.retriever import KnowledgeRetriever


COUNTRY_ALIASES = {
    "germany": ["герм", "германия", "germany", "berlin", "берлин", "немец"],
    "france": ["франц", "франция", "france", "paris", "париж"],
}

COUNTRY_REQUIRED_KEYWORDS = [
    "стипенд",
    "налог",
    "виза",
    "рабоч",
    "график",
    "правил",
    "локац",
    "visa",
    "stipend",
    "tax",
]


def detect_country(text: str) -> str | None:
    lowered = text.lower()
    for country, aliases in COUNTRY_ALIASES.items():
        if any(alias in lowered for alias in aliases):
            return country
    return None


def is_country_only_message(text: str) -> bool:
    cleaned = re.sub(r"[^\w\s\-]", " ", text.lower(), flags=re.UNICODE)
    words = [w for w in cleaned.split() if w]
    country = detect_country(text)
    return bool(country) and len(words) <= 5


def query_requires_country(text: str) -> bool:
    lowered = text.lower()
    return any(keyword in lowered for keyword in COUNTRY_REQUIRED_KEYWORDS)


class GraphNodes:
    def __init__(self, retriever: KnowledgeRetriever, llm_client) -> None:
        self.retriever = retriever
        self.llm_client = llm_client

    def preprocess(self, state: ChatState) -> ChatState:
        user_message = state["user_message"]
        pending_question = state.get("pending_question")
        detected_country = detect_country(user_message)
        selected_country = detected_country or state.get("selected_country")
        effective_query = user_message
        if pending_question and detected_country and is_country_only_message(user_message):
            effective_query = f"{pending_question}. Страна: {detected_country}."
        return {
            "detected_country": detected_country,
            "selected_country": selected_country,
            "effective_query": effective_query,
            "query_requires_country": query_requires_country(effective_query),
        }

    def decide_clarification(self, state: ChatState) -> ChatState:
        needs_clarification = bool(state.get("query_requires_country") and not state.get("selected_country"))
        clarification_question = None
        if needs_clarification:
            clarification_question = "Уточните, пожалуйста, страну: Германия или Франция?"
        return {
            "needs_clarification": needs_clarification,
            "clarification_question": clarification_question,
        }

    def route(self, state: ChatState) -> str:
        if state.get("needs_clarification"):
            return "clarify"
        return "retrieve"

    def clarify(self, state: ChatState) -> ChatState:
        question = state.get("clarification_question") or "Уточните, пожалуйста, страну."
        return {
            "answer": question,
            "sources": [],
            "new_pending_question": state.get("effective_query") or state.get("user_message"),
        }

    def retrieve(self, state: ChatState) -> ChatState:
        docs = self.retriever.retrieve(
            query=state.get("effective_query") or state["user_message"],
            selected_country=state.get("selected_country"),
            requires_country=bool(state.get("query_requires_country")),
        )
        return {"retrieved_docs": docs}

    def answer(self, state: ChatState) -> ChatState:
        docs = state.get("retrieved_docs", [])
        if not docs:
            return {
                "answer": "В базе знаний нет данных по этому вопросу.",
                "sources": [],
                "new_pending_question": None,
            }
        try:
            answer = self.llm_client.generate(
                question=state.get("effective_query") or state["user_message"],
                context_docs=docs,
                history=state.get("history", []),
            )
        except Exception as exc:
            answer = f"Не удалось получить ответ от модели: {exc}"
        return {
            "answer": answer,
            "sources": [doc.source for doc in docs],
            "new_pending_question": None,
        }
