import os

import httpx
from fastapi import FastAPI
from pydantic import BaseModel


OLLAMA_URL = os.getenv("OLLAMA_URL", "http://ollama:11434")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama3.2:1b")

app = FastAPI(title="LLM Gateway", version="0.1.0")


class GenerateRequest(BaseModel):
    prompt: str


class GenerateResponse(BaseModel):
    response: str
    model: str


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/generate", response_model=GenerateResponse)
async def generate(request: GenerateRequest) -> GenerateResponse:
    payload = {
        "model": OLLAMA_MODEL,
        "prompt": request.prompt,
        "stream": False,
    }

    try:
        async with httpx.AsyncClient(timeout=60.0) as client:
            response = await client.post(f"{OLLAMA_URL}/api/generate", json=payload)
            response.raise_for_status()
            data = response.json()
            return GenerateResponse(
                response=data.get("response", ""),
                model=OLLAMA_MODEL,
            )
    except httpx.HTTPError:
        return GenerateResponse(
            response=(
                "Nao consegui acessar o modelo local agora. "
                "Fallback do MVP: verifique se o Ollama esta ativo e se o modelo foi baixado."
            ),
            model=OLLAMA_MODEL,
        )

