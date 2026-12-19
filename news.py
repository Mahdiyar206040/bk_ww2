"""World newspaper: a short, persistent log of what happens in the game world.

Every public event (a country gets a ruler, revolutions, elections, faction
changes, disasters, world-event results, statements, trade convoys, exposed
spies, sabotage) is written here once, and the Mini App renders it as a daily
paper grouped by game year.
"""
import json
import threading
import time

NEWS_KEY = "world_newspaper_v1"
NEWS_KEEP = 150
_LOCK = threading.Lock()

# kind -> (section label, accent)
SECTIONS = {
    "ruler": ("سیاست", "#60a5fa"),
    "revolution": ("انقلاب", "#f87171"),
    "election": ("انتخابات", "#38bdf8"),
    "congress": ("مجلس", "#38bdf8"),
    "faction": ("دیپلماسی", "#a78bfa"),
    "crisis": ("حوادث", "#fb923c"),
    "world": ("رویدادهای جهانی", "#34d399"),
    "statement": ("بیانیه", "#cbd5e1"),
    "trade": ("اقتصاد", "#2dd4bf"),
    "espionage": ("جاسوسی", "#f472b6"),
    "season": ("ستاد بازی", "#94a3b8"),
}


def _load(kget):
    try:
        items = json.loads(kget(NEWS_KEY, "[]") or "[]")
        return items if isinstance(items, list) else []
    except (TypeError, ValueError):
        return []


def news_add(kget, kset, kind, headline, body="", codes=None, year=None, dedupe=""):
    """Append one story. `dedupe` keeps the same story from being printed twice."""
    if not headline:
        return False
    with _LOCK:
        items = _load(kget)
        if dedupe and any(item.get("dedupe") == dedupe for item in items[-NEWS_KEEP:]):
            return False
        now = int(time.time())
        items.append({
            "id": f"n{now}-{len(items)}", "at": now, "year": int(year) if year else None,
            "kind": kind if kind in SECTIONS else "world",
            "headline": str(headline)[:160], "body": str(body or "")[:600],
            "codes": [str(c).upper() for c in (codes or []) if c][:4], "dedupe": dedupe or "",
        })
        kset(NEWS_KEY, json.dumps(items[-NEWS_KEEP:], ensure_ascii=False))
        return True


def news_payload(kget, limit=60):
    items = list(reversed(_load(kget)))[:limit]
    for item in items:
        label, color = SECTIONS.get(item.get("kind"), SECTIONS["world"])
        item["section"], item["color"] = label, color
        item.pop("dedupe", None)
    return {"items": items, "sections": {k: v[0] for k, v in SECTIONS.items()}}
