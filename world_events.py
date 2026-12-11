"""Persistent world events and national achievements for Burnt Kingdoms WW2."""
from __future__ import annotations

import json
import time


NOBEL_CATEGORIES = [
    ("physics", "فیزیک", "پژوهش‌های فیزیک و دستاوردهای علمی", "science"),
    ("chemistry", "شیمی", "پیشرفت در شیمی، مواد و صنایع", "science"),
    ("medicine", "پزشکی", "پژوهش‌های پزشکی و سلامت عمومی", "science"),
    ("literature", "ادبیات", "فرهنگ، آموزش و دستاوردهای ادبی", "culture"),
    ("peace", "صلح", "ثبات اجتماعی و اعتبار بین‌المللی", "peace"),
]


def _int(value, default=0):
    try:
        if isinstance(value, bool):
            return default
        return int(float(value))
    except (TypeError, ValueError, OverflowError):
        return default


def _load(kget, kset=None):
    raw = kget("world_events_state", "{}")
    try:
        data = json.loads(raw or "{}")
        if not isinstance(data, dict):
            data = {}
    except (TypeError, ValueError):
        data = {}
    # Results and registrations belong to one season only. Personal honours
    # remain on player profiles as a permanent archive.
    season_number = str(kget("season_number", "1") or "1")
    if data.get("_season") != season_number:
        data = {"_season": season_number}
        # Persist the fresh state only when the caller can write; read-only
        # callers (snapshot) just get the empty in-memory state.
        if kset is not None:
            _save(data, kset)
    return data


def _save(state, kset):
    kset("world_events_state", json.dumps(state, ensure_ascii=False, separators=(",", ":")))


def _next_cycle(base, step, year):
    year = max(1934, _int(year, 1934))
    if year <= base:
        return base
    return base + ((year - base + step - 1) // step) * step


def event_definitions(year):
    year = max(1934, _int(year, 1934))
    events = []
    for key, label, description, family in NOBEL_CATEGORIES:
        events.append({
            "id": f"nobel-{key}-{year}",
            "type": "nobel",
            "category": key,
            "category_fa": label,
            "title": f"جایزه نوبل {label}",
            "description": description,
            "year": year,
            "fee": 4000,
            "reward": 25000,
            "family": family,
        })

    olympic_year = _next_cycle(1936, 4, year)
    cup_year = _next_cycle(1938, 4, year)
    expo_year = _next_cycle(1937, 5, year)
    events.extend([
        {
            "id": f"olympics-{olympic_year}", "type": "olympics",
            "title": "بازی‌های المپیک", "category_fa": "رقابت چندرشته‌ای",
            "description": "ثبت‌نام کاروان ملی و رقابت برای کسب افتخار در میدان ورزش جهان.",
            "year": olympic_year, "fee": 10000, "reward": 40000,
            "family": "sports",
        },
        {
            "id": f"worldcup-{cup_year}", "type": "worldcup",
            "title": "جام جهانی فوتبال", "category_fa": "فوتبال ملی",
            "description": "حضور تیم ملی در بزرگ‌ترین رقابت فوتبال کشورها و تلاش برای قهرمانی.",
            "year": cup_year, "fee": 12000, "reward": 45000,
            "family": "sports",
        },
        {
            "id": f"expo-{expo_year}", "type": "expo",
            "title": "نمایشگاه جهانی", "category_fa": "صنعت و فناوری",
            "description": "معرفی توان صنعتی، دستاوردهای پژوهشی و ظرفیت تجاری کشور.",
            "year": expo_year, "fee": 15000, "reward": 50000,
            "family": "industry",
        },
    ])
    return events


def _metrics(player):
    player = player if isinstance(player, dict) else {}
    research = player.get("research") if isinstance(player.get("research"), dict) else {}
    done = research.get("done") or research.get("completed") or []
    research_count = len(set(str(x) for x in done)) if isinstance(done, list) else _int(done)
    buildings = player.get("buildings") if isinstance(player.get("buildings"), dict) else {}
    building_count = sum(max(0, _int(value)) for value in buildings.values())
    satisfaction = max(0, min(100, _int(player.get("satisfaction"), 50)))
    prestige = max(0, _int(player.get("prestige")))
    return {
        "research": research_count,
        "buildings": building_count,
        "satisfaction": satisfaction,
        "prestige": prestige,
    }


def _eligibility(event, player):
    metrics = _metrics(player)
    kind = event.get("type")
    category = event.get("category")
    if kind == "nobel" and category in {"physics", "chemistry", "medicine"}:
        if metrics["research"] < 1:
            return False, "برای نامزدی علمی، دست‌کم یک فناوری را تکمیل کنید."
    elif kind == "nobel" and category in {"literature", "peace"}:
        if metrics["satisfaction"] < 55:
            return False, "رضایت عمومی کشور باید دست‌کم ۵۵ از ۱۰۰ باشد."
    elif kind == "olympics":
        if metrics["satisfaction"] < 45:
            return False, "برای اعزام کاروان، رضایت عمومی باید دست‌کم ۴۵ باشد."
    elif kind == "worldcup":
        if metrics["satisfaction"] < 40:
            return False, "برای ثبت‌نام تیم ملی، رضایت عمومی باید دست‌کم ۴۰ باشد."
    elif kind == "expo":
        if metrics["buildings"] < 1 and metrics["research"] < 1:
            return False, "برای حضور در نمایشگاه، دست‌کم یک زیرساخت یا فناوری لازم است."
    return True, "شرایط اولیه ثبت‌نام فراهم است."


def _score(event, player):
    m = _metrics(player)
    kind = event.get("type")
    category = event.get("category")
    if kind == "nobel" and category in {"physics", "chemistry", "medicine"}:
        return m["research"] * 14 + m["satisfaction"] * 0.18 + m["prestige"] * 0.25
    if kind == "nobel" and category == "literature":
        return m["satisfaction"] * 0.65 + m["research"] * 3 + m["prestige"] * 0.3
    if kind == "nobel" and category == "peace":
        return m["satisfaction"] * 0.7 + m["prestige"] * 0.55
    if kind == "olympics":
        return m["satisfaction"] * 0.62 + m["buildings"] * 2.5 + m["prestige"] * 0.2
    if kind == "worldcup":
        return m["satisfaction"] * 0.72 + m["buildings"] * 1.8 + m["prestige"] * 0.18
    return m["research"] * 8 + m["buildings"] * 5 + m["satisfaction"] * 0.2 + m["prestige"] * 0.25


def world_events_process(year, kget, kset, pget, pset):
    """Resolve elapsed events once; global state and rewards are persisted."""
    year = _int(year, 1934)
    state = _load(kget, kset)
    changed = False
    for event_id, record in list(state.items()):
        if not isinstance(record, dict) or record.get("result"):
            continue
        event_year = _int(record.get("year"))
        if not event_year or year <= event_year:
            continue
        participants = record.get("participants") if isinstance(record.get("participants"), dict) else {}
        ranked = []
        for code, entry in participants.items():
            if not isinstance(entry, dict):
                continue
            uid = _int(entry.get("uid"))
            player = pget(uid) if uid else None
            if not player or player.get("alive", True) is False:
                continue
            ranked.append((_score(record, player), str(code).upper(), uid, player))
        if not ranked:
            record["result"] = {"status": "no_entries", "winner_code": "", "winner_name": ""}
            record["resolved_at"] = int(time.time())
            changed = True
            continue
        ranked.sort(key=lambda item: (-item[0], item[1]))
        score, code, uid, winner = ranked[0]
        title = str(record.get("title") or "رویداد جهانی")
        category = str(record.get("category_fa") or "")
        award = title if not category else f"{title} · {category}"
        achievements = winner.get("world_achievements")
        if not isinstance(achievements, list):
            achievements = []
        if not any(isinstance(item, dict) and item.get("event_id") == event_id for item in achievements):
            reward = max(0, _int(record.get("reward")))
            winner["money"] = max(0, _int(winner.get("money"))) + reward
            winner["satisfaction"] = min(100, max(0, _int(winner.get("satisfaction"), 50)) + 4)
            winner["prestige"] = max(0, _int(winner.get("prestige"))) + 12
            achievements.append({
                "event_id": event_id, "title": award, "year": event_year,
                "award": "رتبه نخست", "reward": reward,
            })
            winner["world_achievements"] = achievements[-40:]
            pset(uid, winner)
        record["result"] = {
            "status": "completed", "winner_code": code,
            "winner_name": str(winner.get("name") or winner.get("username") or code),
            "score": round(score, 2),
        }
        record["resolved_at"] = int(time.time())
        changed = True
    if changed:
        _save(state, kset)
    return state


def world_event_join(uid, player, body, year, kget, kset):
    if not isinstance(player, dict) or not player.get("c"):
        return "ابتدا باید کشور خود را انتخاب کنید."
    if player.get("alive", True) is False:
        return "کشور شما از بازی خارج شده است."
    event_id = str((body or {}).get("event_id") or "").strip()
    event = next((item for item in event_definitions(year) if item["id"] == event_id), None)
    if not event:
        return "این رویداد در تقویم فعلی وجود ندارد."
    if _int(year) > event["year"] or _int(year) < event["year"] - 2:
        return "مهلت ثبت‌نام این رویداد فعال نیست."
    state = _load(kget, kset)
    record = state.setdefault(event_id, {
        **event, "participants": {}, "result": None,
        "created_at": int(time.time()),
    })
    if record.get("result"):
        return "نتایج این رویداد نهایی شده است."
    participants = record.setdefault("participants", {})
    code = str(player.get("c") or "").strip().upper()
    if code in participants:
        return "کشور شما قبلاً در این رویداد ثبت‌نام کرده است."
    eligible, reason = _eligibility(event, player)
    if not eligible:
        return reason
    fee = _int(event.get("fee"))
    if _int(player.get("money")) < fee:
        return f"برای ثبت‌نام به {fee:,} دلار نیاز دارید."
    player["money"] = _int(player.get("money")) - fee
    participants[code] = {
        "uid": _int(uid), "registered_at": int(time.time()),
    }
    _save(state, kset)
    return None


def world_events_snapshot(uid, player, year, kget):
    state = _load(kget)
    current_code = str((player or {}).get("c") or "").strip().upper()
    events_out = []
    for event in event_definitions(year):
        record = state.get(event["id"]) if isinstance(state.get(event["id"]), dict) else {}
        participants = record.get("participants") if isinstance(record.get("participants"), dict) else {}
        eligible, reason = _eligibility(event, player)
        registered = current_code in participants
        result = record.get("result") if isinstance(record.get("result"), dict) else None
        open_now = _int(year) >= event["year"] - 2 and _int(year) <= event["year"]
        status = "completed" if result else ("registration" if open_now else "upcoming")
        events_out.append({
            **event,
            "participants": len(participants),
            "registered": registered,
            "eligible": eligible,
            "eligibility_note": reason,
            "can_register": bool(open_now and eligible and not registered and not result),
            "status": status,
            "result": result,
        })
    history = []
    for event_id, record in state.items():
        if not isinstance(record, dict) or not isinstance(record.get("result"), dict):
            continue
        result = record["result"]
        history.append({
            "id": event_id, "title": record.get("title", "رویداد جهانی"),
            "year": _int(record.get("year")), "type": record.get("type", ""),
            "result": result,
        })
    history.sort(key=lambda item: (item["year"], item["id"]), reverse=True)
    achievements = (player or {}).get("world_achievements")
    if not isinstance(achievements, list):
        achievements = []
    achievements = sorted(
        [item for item in achievements if isinstance(item, dict)],
        key=lambda item: (_int(item.get("year")), str(item.get("event_id", ""))),
        reverse=True,
    )
    return {
        "year": _int(year, 1934),
        "events": events_out,
        "history": history[:12],
        "achievements": achievements[:20],
        "prestige": max(0, _int((player or {}).get("prestige"))),
    }
