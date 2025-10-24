from __future__ import annotations

import math
from typing import Optional

import httpx

from app.config import Settings


MAX_MESSAGE_LENGTH = 4096


class TelegramClient:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        base = f"{self.settings.telegram_api_base}/bot{self.settings.telegram_bot_token}"
        self._client = httpx.AsyncClient(base_url=base, timeout=30)

    async def aclose(self) -> None:
        await self._client.aclose()

    async def send_message(
        self, chat_id: int, text: str, parse_mode: Optional[str] = None, reply_to_message_id: Optional[int] = None
    ) -> None:
        # Chunk the message if too long
        chunks = _chunk_text(text, MAX_MESSAGE_LENGTH)
        for idx, chunk in enumerate(chunks):
            payload = {
                "chat_id": chat_id,
                "text": chunk,
                "disable_web_page_preview": True,
            }
            if parse_mode:
                payload["parse_mode"] = parse_mode
            if reply_to_message_id and idx == 0:
                payload["reply_to_message_id"] = reply_to_message_id
            resp = await self._client.post("/sendMessage", json=payload)
            resp.raise_for_status()

    async def set_webhook(self, url: str, secret_token: Optional[str] = None) -> None:
        payload = {"url": url}
        if secret_token:
            payload["secret_token"] = secret_token
        resp = await self._client.post("/setWebhook", json=payload)
        resp.raise_for_status()

    async def delete_webhook(self) -> None:
        resp = await self._client.post("/deleteWebhook")
        resp.raise_for_status()


def _chunk_text(text: str, limit: int) -> list[str]:
    if len(text) <= limit:
        return [text]
    # Prefer splitting on paragraph boundaries
    chunks: list[str] = []
    remaining = text
    while remaining:
        if len(remaining) <= limit:
            chunks.append(remaining)
            break
        # find last newline before limit
        split_at = remaining.rfind("\n", 0, limit)
        if split_at == -1:
            split_at = limit
        chunks.append(remaining[:split_at])
        remaining = remaining[split_at:].lstrip("\n")
    return chunks
