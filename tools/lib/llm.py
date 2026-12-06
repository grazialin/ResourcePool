"""Anthropic API helper for generating touch suggestions."""
from __future__ import annotations

import os
from datetime import date, datetime
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .store import Person

MODEL = "claude-sonnet-4-6"

SYSTEM_PROMPT = """你是用户的人脉维护助手。根据关系等级和距上次互动的大致时间，给出 2-3 条可执行的触达建议。

每条建议用中文写 2-3 句，包括由头、能给对方带来的价值、触达方式和大致时机。可以给出一条简短的开场示例，具体话题用「共同话题」或「你愿意分享的资源」作为占位。请勿凭空设定对方的背景、兴趣、家庭情况或近期活动。

输出格式：
建议 1：<一句话总结>
- 由头：…
- 价值点：…
- 形式：…

建议 2：…
"""


def generate_suggestion(person: "Person") -> str:
    """Call Claude to generate touch suggestions for a person.

    Uses prompt caching on the system prompt so calling for multiple people
    in one batch (e.g., from `rp due --suggest`) reuses the cached prefix.
    """
    if not os.getenv("ANTHROPIC_API_KEY"):
        return "[未配置 ANTHROPIC_API_KEY，跳过 LLM 触达建议]"

    import anthropic

    client = anthropic.Anthropic()

    context = _format_suggestion_context(person)

    response = client.messages.create(
        model=MODEL,
        max_tokens=1500,
        system=[
            {
                "type": "text",
                "text": SYSTEM_PROMPT,
                "cache_control": {"type": "ephemeral"},
            }
        ],
        messages=[
            {
                "role": "user",
                "content": context,
            }
        ],
    )

    return next((b.text for b in response.content if b.type == "text"), "").strip()


def _format_suggestion_context(person: "Person") -> str:
    """Limit external requests to predefined relationship and recency labels."""
    tier = person.tier
    if tier not in ("S", "A", "B", "C"):
        tier = "未知"

    last_contact = person.last_contact
    if isinstance(last_contact, datetime):
        last_contact = last_contact.date()

    days_ago = (date.today() - last_contact).days if last_contact else -1
    if days_ago < 0:
        recency = "未知"
    elif days_ago < 30:
        recency = "不到一个月"
    elif days_ago < 90:
        recency = "一至三个月"
    elif days_ago < 365:
        recency = "三个月至一年"
    else:
        recency = "一年以上"

    return f"关系等级：{tier}\n距上次互动：{recency}"
