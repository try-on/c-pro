from __future__ import annotations

import os
from dataclasses import dataclass
from typing import Optional

from dotenv import load_dotenv


load_dotenv()


@dataclass(frozen=True)
class Settings:
    telegram_bot_token: str
    telegram_webhook_secret: Optional[str]
    telegram_api_base: str

    pplx_api_key: str
    pplx_api_base: str
    pplx_model: str
    pplx_max_tokens: int
    pplx_temperature: float

    app_host: str
    app_port: int
    public_base_url: Optional[str]

    @staticmethod
    def from_env() -> "Settings":
        token = os.getenv("TELEGRAM_BOT_TOKEN")
        if not token:
            raise RuntimeError("TELEGRAM_BOT_TOKEN is required")

        pplx_key = os.getenv("PPLX_API_KEY")
        if not pplx_key:
            raise RuntimeError("PPLX_API_KEY is required")

        return Settings(
            telegram_bot_token=token,
            telegram_webhook_secret=os.getenv("TELEGRAM_WEBHOOK_SECRET"),
            telegram_api_base=os.getenv("TELEGRAM_API_BASE", "https://api.telegram.org"),
            pplx_api_key=pplx_key,
            pplx_api_base=os.getenv("PPLX_API_BASE", "https://api.perplexity.ai"),
            pplx_model=os.getenv("PPLX_MODEL", "llama-3.1-sonar-small-128k-online"),
            pplx_max_tokens=int(os.getenv("PPLX_MAX_TOKENS", "1024")),
            pplx_temperature=float(os.getenv("PPLX_TEMPERATURE", "0.2")),
            app_host=os.getenv("APP_HOST", "0.0.0.0"),
            app_port=int(os.getenv("APP_PORT", "8000")),
            public_base_url=os.getenv("PUBLIC_BASE_URL"),
        )
