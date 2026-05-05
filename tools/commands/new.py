"""rp new — interactive create a new person."""
from __future__ import annotations

from datetime import date

import click
from rich.console import Console
from rich.prompt import Prompt, Confirm

from lib import store

console = Console()

TIER_HELP = {
    "S": "决定 10 年走向（≤10 人，90 天触达）",
    "A": "重要长期关系（≤30 人，180 天触达）",
    "B": "一般维护（≤60 人，365 天触达）",
    "C": "弱联系/节日打卡（不限，730 天）",
}


@click.command("new")
@click.option("--id", "pid", default=None, help="Slug id (英文/拼音). 留空则提示输入。")
@click.option("--name", default=None, help="中文名")
def new_cmd(pid: str | None, name: str | None):
    """交互式录入一个新人脉。"""
    console.print("[bold cyan]录入新人脉[/bold cyan]  [dim](Ctrl+C 中止)[/dim]\n")

    name = name or Prompt.ask("[cyan]姓名[/]")
    pid = pid or Prompt.ask("[cyan]id (英文/拼音 slug)[/]", default=store.slugify(name))

    target = store.PEOPLE_DIR / f"{pid}.md"
    if target.exists():
        console.print(f"[red]已存在 {target}[/red]")
        raise SystemExit(1)

    console.print("\n[dim]Tier 选择：[/dim]")
    for k, v in TIER_HELP.items():
        console.print(f"  [bold]{k}[/bold] — {v}")
    tier = Prompt.ask("[cyan]tier[/]", choices=["S", "A", "B", "C"], default="B")

    role = Prompt.ask("[cyan]职位[/]", default="")
    company = Prompt.ask("[cyan]公司[/]", default="")
    source = Prompt.ask("[cyan]怎么认识的[/]", default="")
    introducer = Prompt.ask("[cyan]引荐人[/]", default="")

    console.print("\n[dim]联系方式（全部可空，回车跳过）：[/dim]")
    wechat = Prompt.ask("[cyan]微信号[/]", default="")
    phone = Prompt.ask("[cyan]手机[/]", default="")
    email = Prompt.ask("[cyan]邮箱[/]", default="")
    linkedin = Prompt.ask("[cyan]LinkedIn URL[/]", default="")
    preferred_channel = Prompt.ask(
        "[cyan]最佳触达方式备注[/] [dim](如：工作日白天微信，紧急电话)[/]", default=""
    )

    industry = _ask_list("行业 tags（逗号分隔）", "industry")
    capability = _ask_list("能力 tags（逗号分隔，最重要）", "capability")
    region = _ask_list("地理 tags（逗号分隔）", "region")

    today = date.today().isoformat()
    first_met = Prompt.ask("[cyan]首次见面日期 YYYY-MM-DD[/]", default=today)

    template = (store.TEMPLATES_DIR / "person.md").read_text(encoding="utf-8")
    rendered = store.render_template(
        template,
        {
            "id": pid,
            "name": name,
            "tier": tier,
            "first_met": first_met,
            "last_contact": first_met,
            "cadence_days": "",
            "source": source,
        },
    )

    import frontmatter

    post = frontmatter.loads(rendered)
    meta = dict(post.metadata)
    meta["role"] = role or None
    meta["company"] = company or None
    meta["introducer"] = introducer or None
    meta["wechat"] = wechat or None
    meta["phone"] = phone or None
    meta["email"] = email or None
    meta["linkedin"] = linkedin or None
    meta["preferred_channel"] = preferred_channel or None
    meta["tags"] = {
        "industry": industry,
        "capability": capability,
        "region": region,
    }
    meta = {k: v for k, v in meta.items() if v not in ("", None)}

    person = store.Person(id=pid, path=target, meta=meta, body=post.content)
    person.save()

    console.print(f"\n[green]✓[/green] 已创建 [bold]{target.relative_to(store.ROOT)}[/bold]")
    console.print(f"[dim]提示：现在可以 `rp log {pid}` 追加互动，或直接打开文件细化。[/dim]")


def _ask_list(label: str, hint: str) -> list[str]:
    raw = Prompt.ask(f"[cyan]{label}[/] [dim]({hint})[/]", default="")
    return [t.strip() for t in raw.split(",") if t.strip()]
