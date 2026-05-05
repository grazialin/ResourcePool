"""rp encrypt / rp decrypt — age-based file-level encryption for sensitive notes."""
from __future__ import annotations

import os
import re
import subprocess
from pathlib import Path

import click
from rich.console import Console
from rich.prompt import Confirm

from lib import store

console = Console()

KEY_FILE = store.ROOT / "tools" / ".age-key.txt"
PUBKEY_FILE = store.ROOT / "tools" / ".age-pubkey.txt"
SENSITIVE_SECTION_RE = re.compile(
    r"(##\s*敏感\s*\n)(.*?)(?=\n##\s|\Z)", re.DOTALL
)


def _ensure_age() -> None:
    if subprocess.run(["which", "age"], capture_output=True).returncode != 0:
        console.print(
            "[red]age 未安装。请先运行 `brew install age`。[/red]\n"
            "[dim]详见 https://github.com/FiloSottile/age[/dim]"
        )
        raise SystemExit(1)


def _load_pubkey() -> str:
    if not PUBKEY_FILE.exists():
        console.print(
            "[red]未找到 age 公钥。请先运行 `rp encrypt --init` 生成 keypair。[/red]"
        )
        raise SystemExit(1)
    return PUBKEY_FILE.read_text(encoding="utf-8").strip()


@click.command("encrypt")
@click.argument("query", required=False)
@click.option("--init", is_flag=True, help="初始化 age keypair（仅运行一次）")
def encrypt_cmd(query: str | None, init: bool):
    """加密某人档案中的 `## 敏感` 段，写入 private/<id>.md.age。"""
    _ensure_age()

    if init:
        _init_keypair()
        return

    if not query:
        console.print("[red]需要指定要加密的人脉 (id 或姓名)，或用 --init 初始化。[/red]")
        raise SystemExit(1)

    pubkey = _load_pubkey()

    try:
        person = store.find_by_id_or_name(query)
    except ValueError as e:
        console.print(f"[red]{e}[/red]")
        raise SystemExit(1)
    if not person:
        console.print(f"[red]未找到 '{query}'[/red]")
        raise SystemExit(1)

    match = SENSITIVE_SECTION_RE.search(person.body)
    if not match:
        console.print(f"[yellow]{person.name} 档案中没有 `## 敏感` 段，跳过。[/yellow]")
        return

    sensitive_body = match.group(2).strip()
    if not sensitive_body or sensitive_body in ("（待加密）", "（如需，请用 `rp encrypt {{id}}` 把这一段移到 private/）"):
        console.print(f"[yellow]{person.name} 的敏感段为空或仅为占位符，跳过。[/yellow]")
        return

    store.PRIVATE_DIR.mkdir(exist_ok=True)
    out_path = store.PRIVATE_DIR / f"{person.id}.md.age"

    if out_path.exists():
        if not Confirm.ask(
            f"[yellow]{out_path.name} 已存在，是否覆盖？[/yellow]", default=False
        ):
            console.print("[dim]已取消。[/dim]")
            return

    proc = subprocess.run(
        ["age", "-r", pubkey, "-o", str(out_path)],
        input=sensitive_body.encode("utf-8"),
        capture_output=True,
    )
    if proc.returncode != 0:
        console.print(f"[red]加密失败: {proc.stderr.decode()}[/red]")
        raise SystemExit(1)

    placeholder = f"（已加密，存于 `private/{person.id}.md.age`，用 `rp decrypt {person.id}` 查看）"
    person.body = SENSITIVE_SECTION_RE.sub(
        lambda m: m.group(1) + "\n" + placeholder + "\n", person.body, count=1
    )
    person.save()

    console.print(
        f"[green]✓[/green] 已加密 [bold]{person.name}[/] 的敏感段 → "
        f"[bold]{out_path.relative_to(store.ROOT)}[/bold]"
    )
    console.print(f"[dim]原档案中的明文已替换为占位符。[/dim]")


@click.command("decrypt")
@click.argument("query")
def decrypt_cmd(query: str):
    """解密某人的 private/<id>.md.age，打印到终端。"""
    _ensure_age()

    if not KEY_FILE.exists():
        console.print(
            "[red]未找到 age 私钥。请先运行 `rp encrypt --init`。[/red]"
        )
        raise SystemExit(1)

    try:
        person = store.find_by_id_or_name(query)
    except ValueError as e:
        console.print(f"[red]{e}[/red]")
        raise SystemExit(1)

    pid = person.id if person else query
    enc_path = store.PRIVATE_DIR / f"{pid}.md.age"
    if not enc_path.exists():
        console.print(f"[red]未找到 {enc_path}[/red]")
        raise SystemExit(1)

    proc = subprocess.run(
        ["age", "-d", "-i", str(KEY_FILE), str(enc_path)],
        capture_output=True,
    )
    if proc.returncode != 0:
        console.print(f"[red]解密失败: {proc.stderr.decode()}[/red]")
        raise SystemExit(1)

    name = person.name if person else pid
    console.print(f"[bold cyan]=== {name} 的敏感段 ===[/]\n")
    console.print(proc.stdout.decode("utf-8"))


def _init_keypair() -> None:
    if KEY_FILE.exists():
        if not Confirm.ask(
            f"[yellow]{KEY_FILE.name} 已存在，覆盖会让所有已加密文件无法解密。继续？[/yellow]",
            default=False,
        ):
            console.print("[dim]已取消。[/dim]")
            return

    proc = subprocess.run(["age-keygen"], capture_output=True)
    if proc.returncode != 0:
        console.print(f"[red]age-keygen 失败: {proc.stderr.decode()}[/red]")
        raise SystemExit(1)

    output = proc.stdout.decode("utf-8")
    KEY_FILE.write_text(output, encoding="utf-8")
    os.chmod(KEY_FILE, 0o600)

    pubkey = next(
        (line.split(": ", 1)[1].strip() for line in output.splitlines() if line.startswith("# public key:")),
        None,
    )
    if not pubkey:
        console.print("[red]无法从 age-keygen 输出中提取公钥[/red]")
        raise SystemExit(1)
    PUBKEY_FILE.write_text(pubkey + "\n", encoding="utf-8")

    console.print(f"[green]✓[/green] keypair 已生成")
    console.print(f"  私钥: [bold]{KEY_FILE}[/] [red](mode 600，已加入 .gitignore)[/]")
    console.print(f"  公钥: [bold]{PUBKEY_FILE}[/]")
    console.print(
        "\n[bold red]重要[/bold red]：把 [bold]"
        + str(KEY_FILE)
        + "[/bold] 备份到一个安全的位置（密码管理器/U盘）。"
        + "\n如果丢失，所有 private/*.age 文件都无法再解密。"
    )
