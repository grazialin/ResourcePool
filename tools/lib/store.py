"""Read/write person Markdown files with YAML frontmatter."""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path
from typing import Iterator

import frontmatter

ROOT = Path(__file__).resolve().parent.parent.parent
PEOPLE_DIR = ROOT / "people"
TEMPLATES_DIR = ROOT / "templates"
PRIVATE_DIR = ROOT / "private"
REPORTS_DIR = ROOT / "reports"

TIER_DEFAULT_CADENCE = {"S": 90, "A": 180, "B": 365, "C": 730}
TIER_PRIORITY = {"S": 0, "A": 1, "B": 2, "C": 3}


@dataclass
class Person:
    id: str
    path: Path
    meta: dict = field(default_factory=dict)
    body: str = ""

    @property
    def name(self) -> str:
        return self.meta.get("name", self.id)

    @property
    def tier(self) -> str:
        return self.meta.get("tier", "C")

    @property
    def cadence_days(self) -> int:
        cd = self.meta.get("cadence_days")
        if cd:
            return int(cd)
        return TIER_DEFAULT_CADENCE.get(self.tier, 730)

    @property
    def last_contact(self) -> date | None:
        v = self.meta.get("last_contact")
        return _coerce_date(v)

    @property
    def first_met(self) -> date | None:
        return _coerce_date(self.meta.get("first_met"))

    def overdue_days(self, today: date | None = None) -> int:
        """Days past the cadence window. Negative = not yet due."""
        today = today or date.today()
        last = self.last_contact or self.first_met
        if not last:
            return 0
        return (today - last).days - self.cadence_days

    def tags(self, dim: str) -> list[str]:
        tags = self.meta.get("tags") or {}
        return list(tags.get(dim) or [])

    def all_tags(self) -> list[str]:
        out = []
        for dim in ("industry", "capability", "region"):
            out.extend(self.tags(dim))
        return out

    def has_tag(self, query: str) -> bool:
        """Match either 'capability:税务' or just '税务' across all dims."""
        if ":" in query:
            dim, val = query.split(":", 1)
            return val in self.tags(dim)
        return query in self.all_tags()

    def save(self) -> None:
        post = frontmatter.Post(self.body, **self.meta)
        with self.path.open("w", encoding="utf-8") as f:
            f.write(frontmatter.dumps(post))
            f.write("\n")


def _coerce_date(v) -> date | None:
    if v is None or v == "":
        return None
    if isinstance(v, date):
        return v
    if isinstance(v, str):
        try:
            return date.fromisoformat(v.strip())
        except ValueError:
            return None
    return None


def load(path: Path) -> Person:
    post = frontmatter.load(path)
    pid = post.metadata.get("id") or path.stem
    return Person(id=pid, path=path, meta=dict(post.metadata), body=post.content)


def load_all() -> list[Person]:
    return [load(p) for p in sorted(PEOPLE_DIR.glob("*.md"))]


def find_by_id_or_name(query: str) -> Person | None:
    """Match by id (exact) or by name/alias substring."""
    candidates = load_all()
    by_id = next((p for p in candidates if p.id == query), None)
    if by_id:
        return by_id
    matches = [
        p for p in candidates
        if query in p.name or query in (p.meta.get("aliases") or [])
    ]
    if len(matches) == 1:
        return matches[0]
    if len(matches) > 1:
        raise ValueError(
            f"歧义匹配 ({len(matches)} 人)：" + ", ".join(p.id for p in matches)
        )
    return None


def slugify(name: str) -> str:
    """Generate a slug-friendly id from a name. Caller should override if name is Chinese."""
    s = re.sub(r"[^a-zA-Z0-9一-龥\-]+", "-", name.strip().lower())
    s = re.sub(r"-+", "-", s).strip("-")
    return s or "unnamed"


def render_template(template: str, vars: dict) -> str:
    out = template
    for k, v in vars.items():
        out = out.replace("{{" + k + "}}", str(v) if v is not None else "")
    return out


def append_log_entry(person: Person, entry: str, contact_date: date | None = None) -> None:
    """Insert an interaction entry under the '## 互动日志' heading (reverse chronological)."""
    contact_date = contact_date or date.today()
    line = f"- {contact_date.isoformat()} {entry}".rstrip()

    pattern = re.compile(r"(##\s*互动日志\s*\n+)", re.MULTILINE)
    if not pattern.search(person.body):
        person.body = person.body.rstrip() + "\n\n## 互动日志\n\n" + line + "\n"
    else:
        person.body = pattern.sub(lambda m: m.group(1) + line + "\n", person.body, count=1)

    person.meta["last_contact"] = contact_date.isoformat()


def iter_due(today: date | None = None, min_overdue: int = 0) -> Iterator[Person]:
    today = today or date.today()
    for p in load_all():
        if p.overdue_days(today) >= min_overdue:
            yield p
