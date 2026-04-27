from fastapi import FastAPI, HTTPException

from app.api.schemas import ChatRequest, ChatResponse
from app.service.chat import create_chat_service

app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)
chat_service = create_chat_service()


@app.post("/chat", response_model=ChatResponse)
def chat(payload: ChatRequest) -> ChatResponse:
    try:
        result = chat_service.chat(message=payload.message, session_id=payload.session_id)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc
    return ChatResponse(**result)
