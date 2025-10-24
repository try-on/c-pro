import asyncio
import os
from typing import Any, Dict

import httpx

from app.config import Settings
from app.clients.perplexity import PerplexityClient
from app.clients.telegram import TelegramClient


async def main() -> None:
    settings = Settings.from_env()
    tg_base = f"{settings.telegram_api_base}/bot{settings.telegram_bot_token}"

    async with httpx.AsyncClient(base_url=tg_base, timeout=30) as client:
        offset = 0
        pplx = PerplexityClient(settings)
        tg = TelegramClient(settings)
        try:
            print("Polling started...")
            while True:
                resp = await client.get("/getUpdates", params={"offset": offset, "timeout": 25})
                resp.raise_for_status()
                data: Dict[str, Any] = resp.json()
                for update in data.get("result", []):
                    offset = max(offset, update["update_id"] + 1)
                    message = update.get("message")
                    if not message or "text" not in message:
                        continue
                    chat_id = message["chat"]["id"]
                    message_id = message.get("message_id")
                    text = message["text"].strip()
                    await tg.send_message(chat_id, "Получил запрос. Думаю... ⏳", reply_to_message_id=message_id)
                    try:
                        messages = [
                            {"role": "system", "content": "You are a helpful assistant."},
                            {"role": "user", "content": text},
                        ]
                        answer = await pplx.create_completion(messages=messages)
                        await tg.send_message(chat_id, answer)
                    except Exception as e:
                        await tg.send_message(chat_id, f"Ошибка: {e}")
        finally:
            await asyncio.gather(pplx.aclose(), tg.aclose())


if __name__ == "__main__":
    asyncio.run(main())
