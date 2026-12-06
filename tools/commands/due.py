"""rp due — list overdue contacts with optional LLM touch suggestions."""
from __future__ import annotations

from datetime import date

import click
from rich.console import Console

from lib import store

console = Console()


@click.command("due")
@click.option("--tier", default=None, help="只看某 tier (S/A/B/C)")
@click.option(
    "--suggest/--no-suggest",
    default=False,
    help="向 Anthropic 发送 S/A 类人脉的等级和上次互动的大致时间，生成建议（需 API key）",
)
@click.option(
    "--report",
    is_flag=True,
    help="把结果写入 reports/daily-YYYY-MM-DD.md（用于 launchd 自动调用）",
)
@click.option(
    "--min-overdue",
    default=0,
    type=int,
    help="最低逾期天数（默认 0，即到期即列出）",
)
def due_cmd(tier: str | None, suggest: bool, report: bool, min_overdue: int):
    """列出今天/最近该触达的人。"""
    today = date.today()
    items = list(store.iter_due(today=today, min_overdue=min_overdue))

    if tier:
        items = [p for p in items if p.tier == tier.upper()]

    items.sort(key=lambda p: (store.TIER_PRIORITY.get(p.tier, 9), -p.overdue_days(today)))

    lines = _render(items, today, with_suggest=suggest)

    output = "\n".join(lines)
    console.print(output)

    if report:
        from rich.text import Text
        store.REPORTS_DIR.mkdir(exist_ok=True)
        report_path = store.REPORTS_DIR / f"daily-{today.isoformat()}.md"
        plain = Text.from_markup(output).plain
        report_path.write_text(plain + "\n", encoding="utf-8")
        console.print(f"\n[dim]报告已写入 {report_path}[/dim]")


def _render(items: list, today: date, with_suggest: bool) -> list[str]:
    if not items:
        return ["[green]今天没有人脉到期。✨[/green]"]

    lines = [f"[bold]=== 今日待触达（{len(items)} 位）===[/bold]\n"]
    for p in items:
        overdue = p.overdue_days(today)
        last = p.last_contact.isoformat() if p.last_contact else "未知"
        cap = ", ".join(p.tags("capability")) or "—"
        line = (
            f"[bold]{_tier_color(p.tier)}[{p.tier}][/] "
            f"[bold]{p.name}[/]  "
            f"逾期 {overdue} 天 [dim](上次 {last}, capability: {cap})[/]"
        )
        lines.append(line)

        if with_suggest and p.tier in ("S", "A"):
            try:
                from commands.suggest import generate_suggestion
                suggestion = generate_suggestion(p)
                for ln in suggestion.splitlines():
                    lines.append(f"    [dim]{ln}[/dim]")
            except Exception as e:  # noqa: BLE001
                lines.append(f"    [yellow]建议生成失败: {e}[/yellow]")

        lines.append("")
    return lines


def _tier_color(tier: str) -> str:
    return {"S": "[red]", "A": "[magenta]", "B": "[cyan]", "C": "[white]"}.get(tier, "")
