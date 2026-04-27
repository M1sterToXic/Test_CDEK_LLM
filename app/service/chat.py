from pathlib import Path
from uuid import uuid4

from app.core.config import Settings, get_settings
from app.graph.builder import build_chat_graph
from app.llm.openrouter import OpenRouterClient
from app.rag.loader import load_knowledge_base
from app.rag.retriever import KnowledgeRetriever
from app.storage.session_store import SessionStore


class ChatService:
    def __init__(self, graph, session_store: SessionStore) -> None:
        self.graph = graph
        self.session_store = session_store

    def chat(self, message: str, session_id: str | None = None) -> dict:
        active_session_id = session_id or str(uuid4())
        session = self.session_store.get_or_create(active_session_id)

        initial_state = {
            "session_id": active_session_id,
            "user_message": message,
            "history": session.messages,
            "selected_country": session.selected_country,
            "pending_question": session.pending_question,
        }

        result = self.graph.invoke(initial_state)
        answer = result.get("answer", "В базе знаний нет данных по этому вопросу.")
        needs_clarification = bool(result.get("needs_clarification", False))

        session.selected_country = result.get("selected_country", session.selected_country)
        if needs_clarification:
            session.pending_question = result.get("new_pending_question") or message
        else:
            session.pending_question = None

        session.messages.append({"role": "user", "content": message})
        session.messages.append({"role": "assistant", "content": answer})

        sources = list(dict.fromkeys(result.get("sources", [])))

        return {
            "session_id": active_session_id,
            "answer": answer,
            "needs_clarification": needs_clarification,
            "clarification_question": result.get("clarification_question") if needs_clarification else None,
            "sources": sources,
        }


def create_chat_service(settings: Settings | None = None) -> ChatService:
    current_settings = settings or get_settings()
    project_root = Path(__file__).resolve().parents[2]
    data_path = current_settings.data_path
    if not data_path.is_absolute():
        data_path = project_root / data_path

    docs = load_knowledge_base(data_path)
    retriever = KnowledgeRetriever(docs=docs, top_k=current_settings.retriever_top_k)
    llm_client = OpenRouterClient(
        api_key=current_settings.openrouter_api_key,
        model=current_settings.openrouter_model,
        base_url=current_settings.openrouter_base_url,
        temperature=current_settings.llm_temperature,
        timeout=current_settings.request_timeout,
        use_stub=current_settings.use_stub_llm,
    )
    graph = build_chat_graph(retriever=retriever, llm_client=llm_client)
    return ChatService(graph=graph, session_store=SessionStore())
