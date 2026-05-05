"""ResourcePool desktop app — Flask backend.

Reuses lib/store.py and lib/llm.py from the CLI. CLI and GUI share the same
Markdown files, so changes in one are immediately visible in the other.
"""
from __future__ import annotations

import sys
from datetime import date as dt_date
from pathlib import Path

# Make tools/ importable
_HERE = Path(__file__).resolve().parent
_TOOLS = _HERE.parent
if str(_TOOLS) not in sys.path:
    sys.path.insert(0, str(_TOOLS))

from flask import Flask, jsonify, request, send_from_directory

from lib import store


app = Flask(__name__, static_folder=str(_HERE / "static"), static_url_path="")


@app.get("/")
def index():
    return send_from_directory(app.static_folder, "index.html")


# ---------- People CRUD ----------


@app.get("/api/people")
def list_people():
    """List all people with optional ?tag= and ?tier= filters."""
    tier = request.args.get("tier")
    tag = request.args.get("tag")

    people = store.load_all()
    if tier:
        people = [p for p in people if p.tier == tier.upper()]
    if tag:
        people = [p for p in people if p.has_tag(tag)]

    today = dt_date.today()
    people.sort(key=lambda p: (store.TIER_PRIORITY.get(p.tier, 9), p.name))
    return jsonify([_summary(p, today) for p in people])


@app.get("/api/people/<pid>")
def get_person(pid: str):
    path = store.PEOPLE_DIR / f"{pid}.md"
    if not path.exists():
        return jsonify({"error": "not found"}), 404
    person = store.load(path)
    return jsonify(_full(person))


@app.post("/api/people")
def create_person():
    """Create a new person from a JSON body."""
    data = request.get_json(force=True)
    name = (data.get("name") or "").strip()
    pid = (data.get("id") or store.slugify(name)).strip()
    tier = (data.get("tier") or "B").upper()

    if not name:
        return jsonify({"error": "name required"}), 400
    if tier not in ("S", "A", "B", "C"):
        return jsonify({"error": "invalid tier"}), 400

    target = store.PEOPLE_DIR / f"{pid}.md"
    if target.exists():
        return jsonify({"error": f"id {pid} 已存在"}), 409

    today = dt_date.today().isoformat()
    first_met = data.get("first_met") or today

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
            "source": data.get("source") or "",
        },
    )

    import frontmatter

    post = frontmatter.loads(rendered)
    meta = dict(post.metadata)
    for field in (
        "role", "company", "introducer", "source",
        "wechat", "phone", "email", "linkedin", "preferred_channel",
    ):
        v = data.get(field)
        if v:
            meta[field] = v
    meta["tags"] = {
        "industry": data.get("industry") or [],
        "capability": data.get("capability") or [],
        "region": data.get("region") or [],
    }
    meta = {k: v for k, v in meta.items() if v not in ("", None)}

    person = store.Person(id=pid, path=target, meta=meta, body=post.content)
    person.save()

    return jsonify(_full(person)), 201


@app.patch("/api/people/<pid>")
def update_person(pid: str):
    """Update editable frontmatter fields and/or body."""
    path = store.PEOPLE_DIR / f"{pid}.md"
    if not path.exists():
        return jsonify({"error": "not found"}), 404
    person = store.load(path)
    data = request.get_json(force=True)

    editable = (
        "name", "tier", "role", "company", "source", "introducer", "status",
        "wechat", "phone", "email", "linkedin", "preferred_channel",
    )
    for field in editable:
        if field in data:
            v = data[field]
            if v == "" or v is None:
                person.meta.pop(field, None)
            else:
                person.meta[field] = v

    if "tags" in data:
        person.meta["tags"] = {
            "industry": data["tags"].get("industry") or [],
            "capability": data["tags"].get("capability") or [],
            "region": data["tags"].get("region") or [],
        }

    if "cadence_days" in data:
        cd = data["cadence_days"]
        if cd in (None, "", 0):
            person.meta.pop("cadence_days", None)
        else:
            person.meta["cadence_days"] = int(cd)

    if "body" in data:
        person.body = data["body"]

    person.save()
    return jsonify(_full(person))


@app.delete("/api/people/<pid>")
def delete_person(pid: str):
    path = store.PEOPLE_DIR / f"{pid}.md"
    if not path.exists():
        return jsonify({"error": "not found"}), 404
    path.unlink()
    return jsonify({"ok": True})


# ---------- Interactions ----------


@app.post("/api/people/<pid>/log")
def log_interaction(pid: str):
    path = store.PEOPLE_DIR / f"{pid}.md"
    if not path.exists():
        return jsonify({"error": "not found"}), 404
    person = store.load(path)
    data = request.get_json(force=True)

    note = (data.get("note") or "").strip()
    if not note:
        return jsonify({"error": "note required"}), 400

    log_date_str = data.get("date")
    log_date = dt_date.fromisoformat(log_date_str) if log_date_str else dt_date.today()

    store.append_log_entry(person, note, contact_date=log_date)
    person.save()

    return jsonify(_full(person))


# ---------- Suggest ----------


@app.post("/api/people/<pid>/suggest")
def suggest_person(pid: str):
    path = store.PEOPLE_DIR / f"{pid}.md"
    if not path.exists():
        return jsonify({"error": "not found"}), 404
    person = store.load(path)

    try:
        from lib.llm import generate_suggestion
        text = generate_suggestion(person)
    except Exception as e:  # noqa: BLE001
        return jsonify({"error": f"LLM error: {e}"}), 500

    return jsonify({"suggestion": text})


# ---------- Aggregates ----------


@app.get("/api/due")
def due():
    """List overdue people."""
    today = dt_date.today()
    items = list(store.iter_due(today=today))
    items.sort(
        key=lambda p: (store.TIER_PRIORITY.get(p.tier, 9), -p.overdue_days(today))
    )
    return jsonify([
        {
            **_summary(p, today),
            "overdue_days": p.overdue_days(today),
        }
        for p in items
    ])


@app.get("/api/tags")
def all_tags():
    """All distinct tags across all people, by dimension."""
    out = {"industry": set(), "capability": set(), "region": set()}
    for p in store.load_all():
        for dim in out.keys():
            out[dim].update(p.tags(dim))
    return jsonify({k: sorted(v) for k, v in out.items()})


@app.get("/api/stats")
def stats():
    today = dt_date.today()
    people = store.load_all()
    by_tier = {"S": 0, "A": 0, "B": 0, "C": 0}
    for p in people:
        by_tier[p.tier] = by_tier.get(p.tier, 0) + 1
    overdue_count = sum(1 for p in people if p.overdue_days(today) >= 0)
    return jsonify({
        "total": len(people),
        "by_tier": by_tier,
        "overdue": overdue_count,
        "has_api_key": _has_api_key(),
    })


# ---------- Helpers ----------


def _summary(p: store.Person, today: dt_date) -> dict:
    return {
        "id": p.id,
        "name": p.name,
        "tier": p.tier,
        "role": p.meta.get("role"),
        "company": p.meta.get("company"),
        "tags": {
            "industry": p.tags("industry"),
            "capability": p.tags("capability"),
            "region": p.tags("region"),
        },
        "last_contact": p.last_contact.isoformat() if p.last_contact else None,
        "cadence_days": p.cadence_days,
        "overdue_days": p.overdue_days(today),
    }


def _full(p: store.Person) -> dict:
    out = _summary(p, dt_date.today())
    out.update({
        "aliases": p.meta.get("aliases") or [],
        "first_met": p.first_met.isoformat() if p.first_met else None,
        "source": p.meta.get("source"),
        "introducer": p.meta.get("introducer"),
        "status": p.meta.get("status", "active"),
        "wechat": p.meta.get("wechat"),
        "phone": p.meta.get("phone"),
        "email": p.meta.get("email"),
        "linkedin": p.meta.get("linkedin"),
        "preferred_channel": p.meta.get("preferred_channel"),
        "body": p.body,
    })
    return out


def _has_api_key() -> bool:
    import os
    return bool(os.getenv("ANTHROPIC_API_KEY"))


def run(host: str = "127.0.0.1", port: int = 5555, debug: bool = False):
    """Entry point used by the launcher."""
    app.run(host=host, port=port, debug=debug, use_reloader=False)


if __name__ == "__main__":
    run(debug=True)
