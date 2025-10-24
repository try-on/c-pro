from __future__ import annotations

import hmac
import hashlib
import asyncio
from typing import Any, Dict

from fastapi import FastAPI, Header, HTTPException, BackgroundTasks
from pydantic import BaseModel

from app.config import Settings
from app.clients.perplexity import PerplexityClient
from app.clients.telegram import TelegramClient


settings = Settings.from_env()
app = FastAPI(title="Telegram-Perplexity Bridge")


class TelegramUser(BaseModel):
    id: int


class TelegramChat(BaseModel):
    id: int


class TelegramMessage(BaseModel):
    message_id: int
    text: str | None = None
    chat: TelegramChat
    from_: TelegramUser | None = None

    class Config:
        fields = {"from_": "from"}


class TelegramUpdate(BaseModel):
    update_id: int
    message: TelegramMessage | None = None


async def handle_update(update: TelegramUpdate) -> None:
    if not update.message or not update.message.text:
        return

    chat_id = update.message.chat.id
    message_id = update.message.message_id
    user_text = update.message.text.strip()

    tg = TelegramClient(settings)
    pplx = PerplexityClient(settings)

    try:
        await tg.send_message(chat_id, "Получил запрос. Думаю... ⏳", reply_to_message_id=message_id)

        messages = [
            {"role": "system", "content": "You are a helpful assistant."},
            {"role": "user", "content": user_text},
        ]
        answer = await pplx.create_completion(messages=messages)

        await tg.send_message(chat_id, answer)
    except Exception as e:
        await tg.send_message(chat_id, f"Ошибка: {e}")
    finally:
        await asyncio.gather(tg.aclose(), pplx.aclose())


@app.post("/telegram/webhook")
async def telegram_webhook(
    update: TelegramUpdate,
    x_telegram_bot_api_secret_token: str | None = Header(default=None),
    background_tasks: BackgroundTasks | None = None,
) -> Dict[str, Any]:
    # Optional secret token validation
    if settings.telegram_webhook_secret:
        if x_telegram_bot_api_secret_token != settings.telegram_webhook_secret:
            raise HTTPException(status_code=401, detail="Invalid secret token")

    # process async in background to return 200 fast
    if background_tasks is not None:
        background_tasks.add_task(handle_update, update)
    else:
        asyncio.create_task(handle_update(update))

    return {"ok": True}


@app.get("/healthz")
async def healthz() -> Dict[str, Any]:
    return {"status": "ok"}
