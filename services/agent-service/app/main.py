import os
import re
from datetime import UTC, datetime
from typing import Any

import httpx
from fastapi import FastAPI
from pydantic import BaseModel

from app.telemetry import publish_chat_completed


MEMORY_SERVICE_URL = os.getenv("MEMORY_SERVICE_URL", "http://memory-service:8002")
LLM_GATEWAY_URL = os.getenv("LLM_GATEWAY_URL", "http://llm-gateway:8001")
TOOL_REGISTRY_URL = os.getenv("TOOL_REGISTRY_URL", "http://tool-registry:8003")

app = FastAPI(title="Agent Service", version="0.1.0")


class ChatRequest(BaseModel):
    conversation_id: str = "default"
    message: str


class ChatResponse(BaseModel):
    conversation_id: str
    answer: str
    tool_result: Any | None = None


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest) -> ChatResponse:
    async with httpx.AsyncClient(timeout=30.0) as client:
        await save_message(client, request.conversation_id, "user", request.message)
        history = await get_history(client, request.conversation_id)
        tool_result = await maybe_run_calculator(client, request.message)

        prompt = build_prompt(request.message, history, tool_result)
        llm_response = await client.post(
            f"{LLM_GATEWAY_URL}/generate",
            json={"prompt": prompt},
        )
        llm_response.raise_for_status()
        answer = llm_response.json()["response"]

        await save_message(client, request.conversation_id, "assistant", answer)

    await publish_chat_completed(
        {
            "event": "chat.completed",
            "conversation_id": request.conversation_id,
            "message": request.message,
            "answer_preview": answer[:120],
            "used_tool": tool_result["tool"] if tool_result else None,
            "tool_result": tool_result,
            "created_at": datetime.now(UTC).isoformat(),
        }
    )

    return ChatResponse(
        conversation_id=request.conversation_id,
        answer=answer,
        tool_result=tool_result,
    )


async def save_message(
    client: httpx.AsyncClient,
    conversation_id: str,
    role: str,
    content: str,
) -> None:
    await client.post(
        f"{MEMORY_SERVICE_URL}/conversations/{conversation_id}/messages",
        json={"role": role, "content": content},
    )


async def get_history(client: httpx.AsyncClient, conversation_id: str) -> list[dict[str, str]]:
    response = await client.get(f"{MEMORY_SERVICE_URL}/conversations/{conversation_id}")
    response.raise_for_status()
    return response.json()["messages"]


async def maybe_run_calculator(client: httpx.AsyncClient, message: str) -> dict[str, Any] | None:
    expression = extract_math_expression(message)
    if not expression:
        return None

    response = await client.post(
        f"{TOOL_REGISTRY_URL}/tools/calculator/run",
        json={"expression": expression},
    )
    response.raise_for_status()
    return response.json()


def extract_math_expression(message: str) -> str | None:
    matches = re.findall(r"[0-9][0-9\s+\-*/().]*[0-9)]", message)
    return max(matches, key=len).strip() if matches else None


def build_prompt(
    message: str,
    history: list[dict[str, str]],
    tool_result: dict[str, Any] | None,
) -> str:
    recent_history = history[-6:]
    history_text = "\n".join(
        f"{item['role']}: {item['content']}" for item in recent_history
    )
    tool_text = f"\nResultado de ferramenta: {tool_result}" if tool_result else ""

    return (
        "Voce e um agente conversacional de um MVP academico. "
        "Responda de forma objetiva em portugues.\n\n"
        f"Historico:\n{history_text}\n"
        f"{tool_text}\n\n"
        f"Pergunta atual: {message}"
    )
