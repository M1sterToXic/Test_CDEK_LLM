from dataclasses import dataclass, field


@dataclass
class SessionState:
    messages: list[dict[str, str]] = field(default_factory=list)
    selected_country: str | None = None
    pending_question: str | None = None


class SessionStore:
    def __init__(self) -> None:
        self._sessions: dict[str, SessionState] = {}

    def get_or_create(self, session_id: str) -> SessionState:
        if session_id not in self._sessions:
            self._sessions[session_id] = SessionState()
        return self._sessions[session_id]
