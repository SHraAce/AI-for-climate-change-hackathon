import os
import logging
import httpx
from typing import Optional

from backend.schemas.contracts import ChatResult, DataProvenance

logger = logging.getLogger(__name__)

class KrishiGPTModule:
    def __init__(self):
        self.ollama_url = os.getenv("OLLAMA_URL", "http://localhost:11434/api/generate")
        self.model_name = os.getenv("OLLAMA_MODEL", "llama3")

    async def explain(self, prompt: str, context: Optional[dict] = None) -> ChatResult:
        system_prompt = (
            "You are KrishiGPT. Explain agricultural recommendations clearly and concisely. "
            "Use only the supplied context for farm-specific claims. Distinguish possibilities "
            "from confirmed facts, and state when the context is insufficient."
        )
        full_prompt = f"{system_prompt}\n\nContext: {context}\n\nQuestion: {prompt}"
        try:
            async with httpx.AsyncClient(timeout=15.0) as client:
                resp = await client.post(
                    self.ollama_url,
                    json={"model": self.model_name, "prompt": full_prompt, "stream": False},
                )
                resp.raise_for_status()
                payload = resp.json()
                text = payload.get("response") if isinstance(payload, dict) else None
                if not isinstance(text, str):
                    raise ValueError("Ollama returned an invalid response.")
                text = text.strip()
                if not text:
                    raise ValueError("Ollama returned an empty response.")
                return ChatResult(response=text, provenance=DataProvenance.MODEL_PREDICTION)
        except (httpx.HTTPError, ValueError, TypeError) as exc:
            logger.warning("KrishiGPT request failed: %s", exc)
            return ChatResult(
                response="KrishiGPT is currently unavailable. Refer to the structured recommendation and consult a local agricultural expert.",
                provenance=DataProvenance.UNAVAILABLE,
                note="Ollama did not provide a response; no AI-generated explanation is available.",
            )