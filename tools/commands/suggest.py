"""rp suggest <name> — generate LLM-powered touch suggestions."""
from __future__ import annotations

import click
from rich.console import Console
from rich.panel import Panel

from lib import store
from lib.llm import generate_suggestion as _gen

console = Console()


@click.command("suggest")
@click.argument("query")
def suggest_cmd(query: str):
    """调用 Anthropic 生成建议，仅发送关系等级和上次互动的大致时间。"""
    try:
        person = store.find_by_id_or_name(query)
    except ValueError as e:
        console.print(f"[red]{e}[/red]")
        raise SystemExit(1)

    if not person:
        console.print(f"[red]未找到 '{query}'[/red]")
        raise SystemExit(1)

    console.print(
        f"[bold]为 {person.name}[/] [dim](tier {person.tier})[/] [bold]生成触达建议...[/]\n"
    )

    suggestion = _gen(person)

    panel = Panel(
        suggestion,
        title=f"{person.name} — 触达建议",
        title_align="left",
        border_style="cyan",
    )
    console.print(panel)


# Re-export for due.py
generate_suggestion = _gen
