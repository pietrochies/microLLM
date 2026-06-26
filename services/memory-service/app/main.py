from collections import defaultdict

from fastapi import FastAPI
from pydantic import BaseModel


app = FastAPI(title="Memory Service", version="0.1.0")

messages_by_conversation: dict[str, list[dict[str, str]]] = defaultdict(list)


class MessageRequest(BaseModel):
    role: str
    content: str


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/conversations/{conversation_id}")
def get_conversation(conversation_id: str) -> dict[str, object]:
    return {
        "conversation_id": conversation_id,
        "messages": messages_by_conversation[conversation_id],
    }


@app.post("/conversations/{conversation_id}/messages")
def add_message(conversation_id: str, message: MessageRequest) -> dict[str, object]:
    messages_by_conversation[conversation_id].append(message.model_dump())
    return {
        "conversation_id": conversation_id,
        "messages_count": len(messages_by_conversation[conversation_id]),
    }

