"""
Send gold price text via Telegram Bot API (sendMessage).

Credentials (first non-empty wins):
  1) Environment variables TELEGRAM_BOT_TOKEN and TELEGRAM_CHAT_ID
  2) The module constants _BOT_TOKEN_INLINE and _CHAT_ID_INLINE below

Do not commit real tokens to git — use env vars on shared machines.
"""

from __future__ import annotations

import os
from typing import Any

import requests

from line_push import format_price_message

# Optional: paste your bot token and chat id here if you do not use Windows env vars.
_BOT_TOKEN_INLINE = "8689195829:AAFhwgI6VyicdpVE_w414jVdSlU3PFuVww8"
_CHAT_ID_INLINE = "8065502143"


def _bot_token() -> str:
    return (
        os.environ.get("TELEGRAM_BOT_TOKEN", "").strip() or _BOT_TOKEN_INLINE.strip()
    )


def _chat_id() -> str:
    return os.environ.get("TELEGRAM_CHAT_ID", "").strip() or _CHAT_ID_INLINE.strip()


def is_configured() -> bool:
    return bool(_bot_token() and _chat_id())


def send_price_report(data: dict[str, Any]) -> bool:
    """POST sendMessage. Returns True if Telegram accepted (HTTP 200)."""
    if not is_configured():
        return False
    text = format_price_message(data)
    if len(text) > 4000:
        text = text[:3997] + "..."

    token = _bot_token()
    chat_id = _chat_id()
    url = f"https://api.telegram.org/bot{token}/sendMessage"
    try:
        r = requests.post(
            url,
            json={"chat_id": chat_id, "text": text},
            timeout=20,
        )
        if not r.ok:
            print(f"Telegram send failed: {r.status_code} {r.text[:500]}")
        return r.ok
    except Exception as e:
        print(f"Telegram send error: {e}")
        return False
