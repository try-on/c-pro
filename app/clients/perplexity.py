from __future__ import annotations

import httpx
from typing import Any, Dict, List, Optional

from app.config import Settings


class PerplexityClient:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self._client = httpx.AsyncClient(base_url=self.settings.pplx_api_base, timeout=60)

    async def aclose(self) -> None:
        await self._client.aclose()

    async def create_completion(
        self,
        messages: List[Dict[str, str]],
        model: Optional[str] = None,
        max_tokens: Optional[int] = None,
        temperature: Optional[float] = None,
        search_domain_filter: Optional[List[str]] = None,
    ) -> str:
        payload: Dict[str, Any] = {
            "model": model or self.settings.pplx_model,
            "messages": messages,
            "max_tokens": max_tokens or self.settings.pplx_max_tokens,
            "temperature": temperature if temperature is not None else self.settings.pplx_temperature,
        }
        if search_domain_filter is not None:
            payload["search_domain_filter"] = search_domain_filter

        headers = {
            "Authorization": f"Bearer {self.settings.pplx_api_key}",
            "Content-Type": "application/json",
        }
        resp = await self._client.post("/chat/completions", json=payload, headers=headers)
        resp.raise_for_status()
        data = resp.json()
        # Perplexity returns OpenAI-like choices
        return data["choices"][0]["message"]["content"]
