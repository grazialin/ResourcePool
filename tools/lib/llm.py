"""Anthropic API helper for generating touch suggestions."""
from __future__ import annotations

import os
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .store import Person

MODEL = "claude-sonnet-4-6"

SYSTEM_PROMPT = """你是用户的人脉运营助手。用户给你一份某人的完整人脉档案（包括背景、互动日志、共同兴趣、待跟进项），你要给出 2-3 条具体、可执行的"触达建议"。

每条建议必须包含三件事：
1. **由头**：一个自然的、不突兀的接触理由（不是"好久没联系了"这种没话找话）。优先利用对方近期可能关心的事（孩子、家庭、爱好、职业动向）或共同兴趣。
2. **价值点**：你能给对方什么（信息、引荐、机会、资源）。每次触达都应该给对方带来一点价值，而不是单方面索取。
3. **形式**：建议用什么方式（微信文字、微信语音、电话、约饭、寄送实物）以及大致时机。

风格要求：
- 直接给建议，不要寒暄、不要解释你的方法论
- 中文输出，每条建议 2-3 句话，简洁
- 不要给出无法执行的"看新闻热点再聊"这类空话
- 如果档案信息不足以给出有质量的建议，诚实指出"档案中信息不足，建议先补充 X、Y、Z"

输出格式（严格遵守）：
建议 1: <一句话总结>
- 由头：…
- 价值点：…
- 形式：…

建议 2: …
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

    profile = _format_profile(person)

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
                "content": f"以下是这个人的完整档案，请给出 2-3 条触达建议：\n\n{profile}",
            }
        ],
    )

    return next((b.text for b in response.content if b.type == "text"), "").strip()


def _format_profile(person: "Person") -> str:
    """Render the person file as plain text for the model."""
    lines = [
        f"姓名: {person.name}",
        f"Tier: {person.tier}",
    ]
    if person.meta.get("role") or person.meta.get("company"):
        role_company = " / ".join(
            x for x in (person.meta.get("company"), person.meta.get("role")) if x
        )
        lines.append(f"职位: {role_company}")

    cap = ", ".join(person.tags("capability"))
    industry = ", ".join(person.tags("industry"))
    region = ", ".join(person.tags("region"))
    if cap:
        lines.append(f"能力标签: {cap}")
    if industry:
        lines.append(f"行业标签: {industry}")
    if region:
        lines.append(f"地理标签: {region}")

    if person.last_contact:
        lines.append(f"上次互动: {person.last_contact.isoformat()}")
    if person.first_met:
        lines.append(f"首次见面: {person.first_met.isoformat()}")
    if person.meta.get("source"):
        lines.append(f"认识场合: {person.meta['source']}")

    contact_bits = []
    for key, label in (
        ("wechat", "微信"),
        ("phone", "电话"),
        ("email", "邮箱"),
        ("linkedin", "LinkedIn"),
    ):
        v = person.meta.get(key)
        if v:
            contact_bits.append(f"{label}: {v}")
    if contact_bits:
        lines.append("联系方式: " + " · ".join(contact_bits))
    if person.meta.get("preferred_channel"):
        lines.append(f"最佳触达方式: {person.meta['preferred_channel']}")

    lines.append("")
    lines.append("--- 档案正文 ---")
    lines.append(person.body.strip())

    return "\n".join(lines)
