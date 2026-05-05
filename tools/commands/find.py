"""rp find <query> — search by tag/capability/industry/region."""
from __future__ import annotations

import click
from rich.console import Console
from rich.table import Table

from lib import store

console = Console()


@click.command("find")
@click.argument("query")
@click.option("--tier", default=None, help="只看某 tier (S/A/B/C)")
def find_cmd(query: str, tier: str | None):
    """按标签查找人脉。

    示例：
        rp find 税务合规                # 任意维度匹配
        rp find capability:税务合规     # 仅 capability 维度
        rp find region:深圳
        rp find industry:跨境电商
    """
    matches = []
    for p in store.load_all():
        if tier and p.tier != tier.upper():
            continue
        if p.has_tag(query):
            matches.append(p)

    if not matches:
        console.print(f"[yellow]没有匹配 '{query}' 的人脉。[/yellow]")
        console.print(
            "[dim]提示：先看看 SCHEMA.md 里的标签词表，"
            "或者跑 `rp find` 之前用 `grep -r 'tag' people/` 检查。[/dim]"
        )
        return

    matches.sort(key=lambda p: (store.TIER_PRIORITY.get(p.tier, 9), p.id))

    table = Table(show_lines=False, header_style="bold cyan")
    table.add_column("Tier")
    table.add_column("姓名")
    table.add_column("公司/职位")
    table.add_column("Capability", style="dim")
    table.add_column("Region", style="dim")
    table.add_column("上次互动", style="dim")

    for p in matches:
        cap = ", ".join(p.tags("capability"))
        reg = ", ".join(p.tags("region"))
        company_role = " / ".join(
            x for x in (p.meta.get("company"), p.meta.get("role")) if x
        )
        last = p.last_contact.isoformat() if p.last_contact else "—"
        table.add_row(p.tier, p.name, company_role, cap, reg, last)

    console.print(f"\n[bold]匹配 '{query}' 的人脉（{len(matches)} 位）：[/bold]\n")
    console.print(table)
