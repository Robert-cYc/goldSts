"""
Push gold price text to LINE using the Messaging API (Push).

Set environment variables (User / system env, or .env via your shell):
  LINE_CHANNEL_ACCESS_TOKEN  — Channel access token from LINE Developers Console
  LINE_USER_ID               — Your user ID (add the bot as a friend; obtain ID via webhook or tools)

Create a provider and Messaging API channel: https://developers.line.biz/
If either variable is missing, sends are skipped (no error).
"""

from __future__ import annotations

import json
import os
from typing import Any

import requests

PUSH_URL = "https://api.line.me/v2/bot/message/push"


def _configured() -> bool:
    return bool(
        os.environ.get("LINE_CHANNEL_ACCESS_TOKEN", "").strip()
        and os.environ.get("LINE_USER_ID", "").strip()
    )


def format_price_message(data: dict[str, Any]) -> str:
    eg = data.get("expan_gold") or {}
    og = data.get("official_gold") or {}
    op = data.get("official_platinum") or {}
    lines = [
        "黃金回收即時牌價",
        f"更新: {data.get('update_time', '')}",
        "",
        "【展寬今日優質回收】",
        f"條塊: {eg.get('bar_recall', '—')}",
        f"飾金: {eg.get('jewelry_recall', '—')}",
        f"白金: {eg.get('platinum_recall', '—')}",
        "",
        "【當日黃金牌價】",
        f"賣出 {og.get('sell', '—')}（{og.get('sell_change', '')}）",
        f"買進 {og.get('buy', '—')}（{og.get('buy_change', '')}）",
        "",
        "【當日白金牌價】",
        f"賣出 {op.get('sell', '—')}（{op.get('sell_change', '')}）",
        f"買進 {op.get('buy', '—')}（{op.get('buy_change', '')}）",
    ]
    return "\n".join(lines)


def send_price_report(data: dict[str, Any]) -> None:
    """POST push message; logs failures to stdout; no-op if not configured."""
    if not _configured():
        return
    text = format_price_message(data)
    if len(text) > 4800:
        text = text[:4797] + "..."

    token = os.environ["LINE_CHANNEL_ACCESS_TOKEN"].strip()
    user_id = os.environ["LINE_USER_ID"].strip()
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json",
    }
    body = {"to": user_id, "messages": [{"type": "text", "text": text}]}
    try:
        r = requests.post(PUSH_URL, headers=headers, data=json.dumps(body), timeout=20)
        if r.status_code != 200:
            print(f"LINE push failed: {r.status_code} {r.text[:500]}")
    except Exception as e:
        print(f"LINE push error: {e}")
