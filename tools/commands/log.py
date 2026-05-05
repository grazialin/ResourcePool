"""rp log <name> — append an interaction entry."""
from __future__ import annotations

from datetime import date as dt_date

import click
from rich.console import Console
from rich.prompt import Prompt

from lib import store

console = Console()


@click.command("log")
@click.argument("query")
@click.option("--date", "log_date", default=None, help="互动日期 YYYY-MM-DD，默认今天")
@click.option("--note", default=None, help="互动内容（不传则交互输入）")
def log_cmd(query: str, log_date: str | None, note: str | None):
    """追加一条互动记录，自动更新 last_contact。"""
    try:
        person = store.find_by_id_or_name(query)
    except ValueError as e:
        console.print(f"[red]{e}[/red]")
        raise SystemExit(1)

    if not person:
        console.print(f"[red]未找到 '{query}'[/red]")
        raise SystemExit(1)

    when = dt_date.fromisoformat(log_date) if log_date else dt_date.today()

    if note is None:
        console.print(f"[bold cyan]{person.name}[/] [dim]({person.id}, tier {person.tier})[/]")
        console.print("[dim]格式建议：形式 / 地点 / 谈了什么 / 后续动作[/dim]")
        note = Prompt.ask("[cyan]互动内容[/]")

    if not note.strip():
        console.print("[red]内容不能为空[/red]")
        raise SystemExit(1)

    store.append_log_entry(person, note.strip(), contact_date=when)
    person.save()

    console.print(
        f"[green]✓[/green] 已记录 [bold]{person.name}[/] 的互动 "
        f"[dim]({when.isoformat()})[/dim]"
    )
    console.print(f"[dim]last_contact 已更新为 {when.isoformat()}[/dim]")
