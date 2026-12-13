"""Persistent world events and national achievements for Burnt Kingdoms WW2.

Every event has a calendar year. Registration opens two game years before it
and closes when the event year ends; the result is then resolved once, stored
globally and paid to the placed countries:

* Nobel prizes (5 fields, every year): one laureate per field.
* Olympic Games (every 4 years from 1936): a medal table over many sports.
* FIFA World Cup (every 4 years from 1938): a knockout bracket, match by match.
* World Expo (every 5 years from 1937): podium of industrial nations.

Scores come from the country's real state (manpower, satisfaction, sports and
leisure buildings, research, industry, prestige) plus the delegation budget the
player chose, with a measured amount of luck. Luck uses a seeded random source,
so a resolved event always shows the same result.
"""
from __future__ import annotations

import hashlib
import json
import math
import random
import time


NOBEL_CATEGORIES = [
    ("physics", "فیزیک", "پژوهش‌های فیزیک و دستاوردهای علمی", "science"),
    ("chemistry", "شیمی", "پیشرفت در شیمی، مواد و صنایع", "science"),
    ("medicine", "پزشکی", "پژوهش‌های پزشکی و سلامت عمومی", "science"),
    ("literature", "ادبیات", "فرهنگ، آموزش و دستاوردهای ادبی", "culture"),
    ("peace", "صلح", "ثبات اجتماعی و اعتبار بین‌المللی", "peace"),
]

# Delegation budget chosen at registration: fee multiplier and score bonus.
TIERS = {
    "basic": {"fa": "هیئت پایه", "fee_mult": 1.0, "bonus": 0.00},
    "standard": {"fa": "هیئت کامل", "fee_mult": 2.5, "bonus": 0.12},
    "elite": {"fa": "هیئت ویژه", "fee_mult": 5.0, "bonus": 0.25},
}

OLYMPIC_SPORTS = [
    "دوومیدانی", "شنا", "کشتی", "بوکس", "وزنه‌برداری", "ژیمناستیک",
    "دوچرخه‌سواری", "شمشیربازی", "تیراندازی", "قایقرانی", "سوارکاری", "فوتبال",
]

# Rewards per placement: money, satisfaction, political power, prestige.
REWARDS = {
    "nobel": [{"money": 150000, "satisfaction": 3, "power": 30, "prestige": 10}],
    "expo": [
        {"money": 300000, "satisfaction": 3, "power": 35, "prestige": 12},
        {"money": 150000, "satisfaction": 2, "power": 20, "prestige": 7},
        {"money": 75000, "satisfaction": 1, "power": 10, "prestige": 4},
    ],
    "worldcup": [
        {"money": 500000, "satisfaction": 8, "power": 40, "prestige": 15},
        {"money": 250000, "satisfaction": 4, "power": 20, "prestige": 8},
        {"money": 100000, "satisfaction": 2, "power": 10, "prestige": 4},
        {"money": 100000, "satisfaction": 2, "power": 10, "prestige": 4},
    ],
}
# Olympic rewards are paid per medal; the top of the medal table gets a bonus.
OLYMPIC_MEDAL_REWARD = {
    "gold": {"money": 60000, "power": 4, "prestige": 2},
    "silver": {"money": 30000, "power": 2, "prestige": 1},
    "bronze": {"money": 15000, "power": 1, "prestige": 0},
}
OLYMPIC_TABLE_BONUS = [
    {"money": 200000, "satisfaction": 6, "power": 20, "prestige": 8},
    {"money": 100000, "satisfaction": 3, "power": 10, "prestige": 4},
    {"money": 50000, "satisfaction": 2, "power": 5, "prestige": 2},
]
PLACE_FA = {1: "رتبه نخست", 2: "رتبه دوم", 3: "رتبه سوم", 4: "نیمه‌نهایی"}
STAGE_FA = {2: "فینال", 4: "نیمه‌نهایی", 8: "یک‌چهارم نهایی", 16: "یک‌هشتم نهایی", 32: "دور نخست", 64: "دور مقدماتی"}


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
    season_number = str(kget("season_number", "1") or "1")
    if data.get("_season") != season_number:
        data = {"_season": season_number}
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


def reward_table(kind):
    if kind == "olympics":
        return {"per_medal": OLYMPIC_MEDAL_REWARD, "table": OLYMPIC_TABLE_BONUS}
    return REWARDS.get(kind, [])


def event_definitions(year):
    year = max(1934, _int(year, 1934))
    events = []
    for key, label, description, family in NOBEL_CATEGORIES:
        events.append({
            "id": f"nobel-{key}-{year}", "type": "nobel", "category": key,
            "category_fa": label, "title": f"جایزه نوبل {label}",
            "description": description + ". فقط یک کشور برندهٔ جایزه می‌شود.",
            "year": year, "fee": 20000, "family": family,
        })
    olympic_year = _next_cycle(1936, 4, year)
    cup_year = _next_cycle(1938, 4, year)
    expo_year = _next_cycle(1937, 5, year)
    events.extend([
        {
            "id": f"olympics-{olympic_year}", "type": "olympics",
            "title": "بازی‌های المپیک", "category_fa": f"{len(OLYMPIC_SPORTS)} رشته · جدول مدال",
            "description": "کاروان ملی در همهٔ رشته‌ها رقابت می‌کند. نیروی انسانی، رضایت عمومی، ورزشگاه و تفریحات و بودجهٔ کاروان، شانس مدال را تعیین می‌کنند.",
            "year": olympic_year, "fee": 50000, "family": "sports",
        },
        {
            "id": f"worldcup-{cup_year}", "type": "worldcup",
            "title": "جام جهانی فوتبال", "category_fa": "مسابقات حذفی",
            "description": "تیم‌ها در جدول حذفی بازی‌به‌بازی رقابت می‌کنند. ورزشگاه، رضایت عمومی و جمعیت تیم قوی‌تری می‌سازند، اما شگفتی هم ممکن است.",
            "year": cup_year, "fee": 60000, "family": "sports",
        },
        {
            "id": f"expo-{expo_year}", "type": "expo",
            "title": "نمایشگاه جهانی", "category_fa": "صنعت و فناوری",
            "description": "معرفی توان صنعتی کشور. معادن، کارخانه‌ها، فناوری‌ها و درآمد روزانه سه کشور برتر را تعیین می‌کند.",
            "year": expo_year, "fee": 40000, "family": "industry",
        },
    ])
    for event in events:
        event["rewards"] = reward_table(event["type"])
        event["tiers"] = [
            {"key": key, "fa": tier["fa"], "fee": int(event["fee"] * tier["fee_mult"]), "bonus_percent": int(tier["bonus"] * 100)}
            for key, tier in TIERS.items()
        ]
        first = event["rewards"][0] if isinstance(event["rewards"], list) and event["rewards"] else OLYMPIC_TABLE_BONUS[0]
        event["reward"] = first["money"]
    return events


def _metrics(player):
    player = player if isinstance(player, dict) else {}
    research = player.get("research") if isinstance(player.get("research"), dict) else {}
    done = research.get("done") or research.get("completed") or []
    research_count = len(set(str(x) for x in done)) if isinstance(done, list) else _int(done)
    buildings = player.get("buildings") if isinstance(player.get("buildings"), dict) else {}
    count = lambda *keys: sum(max(0, _int(buildings.get(k))) for k in keys)
    factories = player.get("military_factories") if isinstance(player.get("military_factories"), dict) else {}
    return {
        "research": research_count,
        "buildings": sum(max(0, _int(v)) for v in buildings.values()),
        "mines": sum(max(0, _int(v)) for k, v in buildings.items() if str(k).startswith(("mine_", "oil_"))),
        "factories": sum(max(0, _int(v)) for v in factories.values()),
        "stadium": count("stadium"), "leisure": count("fun", "mall", "park"),
        "satisfaction": max(0, min(100, _int(player.get("satisfaction"), 50))),
        "prestige": max(0, _int(player.get("prestige"))),
        "people": max(0, _int(player.get("manpower"))) + max(0, _int(player.get("infantry"))),
        "income": max(0, _int(player.get("income_base"))),
    }


def _eligibility(event, player):
    m = _metrics(player)
    kind, category = event.get("type"), event.get("category")
    if kind == "nobel" and category in {"physics", "chemistry", "medicine"}:
        if m["research"] < 1:
            return False, "برای نامزدی علمی، دست‌کم یک فناوری را تکمیل کنید."
    elif kind == "nobel" and category in {"literature", "peace"}:
        if m["satisfaction"] < 55:
            return False, "رضایت عمومی کشور باید دست‌کم ۵۵ از ۱۰۰ باشد."
    elif kind == "olympics" and m["satisfaction"] < 45:
        return False, "برای اعزام کاروان، رضایت عمومی باید دست‌کم ۴۵ باشد."
    elif kind == "worldcup" and m["satisfaction"] < 40:
        return False, "برای ثبت‌نام تیم ملی، رضایت عمومی باید دست‌کم ۴۰ باشد."
    elif kind == "expo" and m["mines"] < 1 and m["factories"] < 1 and m["research"] < 1:
        return False, "برای حضور در نمایشگاه، دست‌کم یک معدن، کارخانه یا فناوری لازم است."
    return True, "شرایط اولیه ثبت‌نام فراهم است."


def strength(event, player, tier="basic"):
    """Base strength of a country in an event, before luck."""
    m = _metrics(player)
    kind, category = event.get("type"), event.get("category")
    people = math.sqrt(m["people"] / 1000.0)
    if kind == "nobel" and category in {"physics", "chemistry", "medicine"}:
        base = 10 + m["research"] * 9 + m["satisfaction"] * 0.15 + m["prestige"] * 0.3
    elif kind == "nobel" and category == "literature":
        base = 10 + m["satisfaction"] * 0.6 + m["research"] * 3 + m["leisure"] * 2 + m["prestige"] * 0.3
    elif kind == "nobel":
        base = 10 + m["satisfaction"] * 0.7 + m["prestige"] * 0.5
    elif kind == "olympics":
        base = 20 + m["satisfaction"] * 0.5 + people * 2.2 + m["stadium"] * 8 + m["leisure"] * 3 + m["prestige"] * 0.3
    elif kind == "worldcup":
        base = 20 + m["satisfaction"] * 0.55 + people * 1.6 + m["stadium"] * 10 + m["leisure"] * 1.5 + m["prestige"] * 0.25
    else:
        base = 15 + m["mines"] * 4 + m["factories"] * 5 + m["research"] * 6 + math.sqrt(m["income"] / 1000.0) * 2 + m["prestige"] * 0.25
    return base * (1 + TIERS.get(tier, TIERS["basic"])["bonus"])


def _rng(event_id, season):
    seed = int(hashlib.sha256(f"{season}:{event_id}".encode()).hexdigest()[:16], 16)
    return random.Random(seed)


def _apply_reward(player, reward):
    player["money"] = max(0, _int(player.get("money"))) + _int(reward.get("money"))
    player["satisfaction"] = min(100, max(0, _int(player.get("satisfaction"), 50)) + _int(reward.get("satisfaction")))
    try:
        power = float(player.get("power") or 0)
    except (TypeError, ValueError):
        power = 0.0
    player["power"] = min(250.0, power + _int(reward.get("power")))
    player["prestige"] = max(0, _int(player.get("prestige"))) + _int(reward.get("prestige"))


def _add(total, reward):
    for key in ("money", "satisfaction", "power", "prestige"):
        total[key] = total.get(key, 0) + _int(reward.get(key))
    return total


def _resolve_olympics(record, entrants, rng):
    table = {code: {"gold": 0, "silver": 0, "bronze": 0} for code, *_ in entrants}
    sports = []
    for sport in OLYMPIC_SPORTS:
        rolls = sorted(((s * rng.uniform(0.75, 1.25), code) for code, s, *_ in entrants), reverse=True)
        podium = [code for _, code in rolls[:3]]
        for medal, code in zip(("gold", "silver", "bronze"), podium):
            table[code][medal] += 1
        sports.append({"sport": sport, "podium": podium})
    order = sorted(table, key=lambda c: (-table[c]["gold"], -table[c]["silver"], -table[c]["bronze"], c))
    payouts = {}
    for rank, code in enumerate(order, start=1):
        total = {}
        for medal in ("gold", "silver", "bronze"):
            for _ in range(table[code][medal]):
                _add(total, OLYMPIC_MEDAL_REWARD[medal])
        if rank <= len(OLYMPIC_TABLE_BONUS):
            _add(total, OLYMPIC_TABLE_BONUS[rank - 1])
        medals = table[code]
        label = f"مدال‌ها: {medals['gold']} طلا، {medals['silver']} نقره، {medals['bronze']} برنز"
        payouts[code] = (rank, total, label)
    standings = [{"code": c, "rank": i, **table[c]} for i, c in enumerate(order, start=1)]
    return order, standings, {"sports": sports}, payouts


def _resolve_worldcup(record, entrants, rng):
    seeded = sorted(entrants, key=lambda e: (-e[1], e[0]))
    size = 2
    while size < len(seeded):
        size *= 2
    slots = [e for e in seeded] + [None] * (size - len(seeded))
    # Classic seeding: strongest meets weakest (or a bye) in the first round.
    bracket = [(slots[i], slots[size - 1 - i]) for i in range(size // 2)]
    rounds, eliminated = [], {}
    current = bracket
    while current:
        teams_left = len(current) * 2
        matches, winners = [], []
        for a, b in current:
            if a is None or b is None:
                win = a or b
                if win:
                    matches.append({"home": win[0], "away": "", "bye": True, "winner": win[0]})
                    winners.append(win)
                continue
            pa = a[1] ** 2 / (a[1] ** 2 + b[1] ** 2)
            win, lose = (a, b) if rng.random() < pa else (b, a)
            goals_w = rng.choice([1, 1, 2, 2, 2, 3, 3, 4])
            goals_l = rng.randint(0, goals_w - 1)
            matches.append({"home": a[0], "away": b[0], "winner": win[0],
                            "score": f"{goals_w}-{goals_l}" if win is a else f"{goals_l}-{goals_w}"})
            eliminated[lose[0]] = teams_left
            winners.append(win)
        rounds.append({"stage": STAGE_FA.get(teams_left, f"دور {teams_left} تیمی"), "teams": teams_left, "matches": matches})
        if len(winners) <= 1:
            champion = winners[0][0] if winners else ""
            break
        current = [(winners[i], winners[i + 1]) for i in range(0, len(winners), 2)]
    strength_of = {code: s for code, s, *_ in entrants}
    order = [champion] + sorted(eliminated, key=lambda c: (eliminated[c], -strength_of.get(c, 0), c))
    payouts = {}
    for rank, code in enumerate(order, start=1):
        reached = 1 if rank == 1 else eliminated.get(code, 99)
        if rank == 1:
            reward, label = REWARDS["worldcup"][0], "قهرمان جام جهانی"
        elif reached == 2:
            reward, label = REWARDS["worldcup"][1], "نایب‌قهرمان"
        elif reached == 4:
            reward, label = REWARDS["worldcup"][2], "نیمه‌نهایی"
        else:
            reward, label = {}, f"حذف در {STAGE_FA.get(reached, 'دور مقدماتی')}"
        payouts[code] = (rank, dict(reward), label)
    standings = [{"code": c, "rank": i} for i, c in enumerate(order, start=1)]
    return order, standings, {"rounds": rounds}, payouts


def _resolve_podium(record, entrants, rng, kind):
    rolls = sorted(((s * rng.uniform(0.85, 1.15), code) for code, s, *_ in entrants), reverse=True)
    order = [code for _, code in rolls]
    rewards = REWARDS.get(kind, [])
    payouts = {}
    for rank, code in enumerate(order, start=1):
        reward = rewards[rank - 1] if rank <= len(rewards) else {}
        label = ("برندهٔ جایزه" if kind == "nobel" else PLACE_FA.get(rank, "")) if reward else f"رتبه {rank}"
        payouts[code] = (rank, dict(reward), label)
    standings = [{"code": code, "rank": i, "score": round(score, 1)} for i, (score, code) in enumerate(rolls, start=1)]
    return order, standings, {}, payouts


def world_events_process(year, kget, kset, pget, pset, on_resolved=None):
    """Resolve every event whose year has ended; pays rewards exactly once."""
    year = _int(year, 1934)
    state = _load(kget, kset)
    season = state.get("_season", "1")
    changed = False
    for event_id, record in list(state.items()):
        if not isinstance(record, dict) or record.get("result"):
            continue
        event_year = _int(record.get("year"))
        if not event_year or year <= event_year:
            continue
        participants = record.get("participants") if isinstance(record.get("participants"), dict) else {}
        entrants = []
        for code, entry in participants.items():
            if not isinstance(entry, dict):
                continue
            uid = _int(entry.get("uid"))
            player = pget(uid) if uid else None
            if not player or player.get("alive", True) is False or str(player.get("c") or "").upper() != str(code).upper():
                continue
            entrants.append((str(code).upper(), strength(record, player, entry.get("tier", "basic")), uid, player))
        record["resolved_at"] = int(time.time())
        changed = True
        if not entrants:
            record["result"] = {"status": "no_entries", "winner_code": "", "winner_name": ""}
            continue
        rng = _rng(event_id, season)
        kind = record.get("type")
        if kind == "olympics":
            order, standings, details, payouts = _resolve_olympics(record, entrants, rng)
        elif kind == "worldcup":
            order, standings, details, payouts = _resolve_worldcup(record, entrants, rng)
        else:
            order, standings, details, payouts = _resolve_podium(record, entrants, rng, kind)
        by_code = {code: (uid, player) for code, _, uid, player in entrants}
        title = str(record.get("title") or "رویداد جهانی")
        for entry in standings:
            code = entry["code"]
            uid, player = by_code[code]
            rank, reward, label = payouts.get(code, (entry["rank"], {}, ""))
            entry.update({"name": str(player.get("name") or player.get("username") or code), "label": label, "reward": reward})
            achievements = player.get("world_achievements") if isinstance(player.get("world_achievements"), list) else []
            if any(isinstance(item, dict) and item.get("event_id") == event_id for item in achievements):
                continue
            if any(_int(reward.get(k)) for k in ("money", "power", "prestige", "satisfaction")):
                _apply_reward(player, reward)
                achievements.append({
                    "event_id": event_id, "title": title, "year": event_year,
                    "award": label, "rank": rank, "reward": _int(reward.get("money")),
                    "power": _int(reward.get("power")), "prestige": _int(reward.get("prestige")),
                })
                player["world_achievements"] = achievements[-40:]
                pset(uid, player)
        winner = standings[0]
        record["result"] = {
            "status": "completed", "winner_code": winner["code"], "winner_name": winner["name"],
            "standings": standings[:16], "participants": len(entrants), **details,
        }
        if on_resolved:
            try:
                on_resolved(record, {code: by_code[code][0] for code in by_code})
            except Exception as exc:  # announcements must never block results
                print(f"[world-events-announce-error] {exc}")
    if changed:
        _save(state, kset)
    return state


def world_event_join(uid, player, body, year, kget, kset):
    if not isinstance(player, dict) or not player.get("c"):
        return "ابتدا باید کشور خود را انتخاب کنید."
    if player.get("alive", True) is False:
        return "کشور شما از بازی خارج شده است."
    event_id = str((body or {}).get("event_id") or "").strip()
    tier = str((body or {}).get("tier") or "basic").strip()
    if tier not in TIERS:
        tier = "basic"
    event = next((item for item in event_definitions(year) if item["id"] == event_id), None)
    if not event:
        return "این رویداد در تقویم فعلی وجود ندارد."
    if _int(year) > event["year"] or _int(year) < event["year"] - 2:
        return "مهلت ثبت‌نام این رویداد فعال نیست."
    state = _load(kget, kset)
    record = state.setdefault(event_id, {**event, "participants": {}, "result": None, "created_at": int(time.time())})
    if record.get("result"):
        return "نتایج این رویداد نهایی شده است."
    participants = record.setdefault("participants", {})
    code = str(player.get("c") or "").strip().upper()
    if code in participants:
        return "کشور شما قبلاً در این رویداد ثبت‌نام کرده است."
    eligible, reason = _eligibility(event, player)
    if not eligible:
        return reason
    fee = int(event["fee"] * TIERS[tier]["fee_mult"])
    if _int(player.get("money")) < fee:
        return f"برای ثبت‌نام {TIERS[tier]['fa']} به {fee:,} دلار نیاز دارید."
    player["money"] = _int(player.get("money")) - fee
    participants[code] = {"uid": _int(uid), "registered_at": int(time.time()), "tier": tier, "fee": fee}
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
        open_now = event["year"] - 2 <= _int(year) <= event["year"]
        status = "completed" if result else ("registration" if open_now else "upcoming")
        my_tier = (participants.get(current_code) or {}).get("tier") if registered else None
        events_out.append({
            **event,
            "participants": len(participants),
            "participant_codes": sorted(participants)[:40],
            "registered": registered, "my_tier": my_tier,
            "my_strength": round(strength(event, player, my_tier or "basic"), 1) if player else 0,
            "eligible": eligible, "eligibility_note": reason,
            "can_register": bool(open_now and eligible and not registered and not result),
            "status": status, "result": result,
        })
    history = []
    for event_id, record in state.items():
        if not isinstance(record, dict) or not isinstance(record.get("result"), dict):
            continue
        result = record["result"]
        mine = next((s for s in result.get("standings", []) if s.get("code") == current_code), None)
        history.append({
            "id": event_id, "title": record.get("title", "رویداد جهانی"),
            "year": _int(record.get("year")), "type": record.get("type", ""),
            "result": result, "mine": mine,
        })
    history.sort(key=lambda item: (item["year"], item["id"]), reverse=True)
    achievements = (player or {}).get("world_achievements")
    achievements = sorted(
        [item for item in (achievements if isinstance(achievements, list) else []) if isinstance(item, dict)],
        key=lambda item: (_int(item.get("year")), str(item.get("event_id", ""))), reverse=True,
    )
    prestige = max(0, _int((player or {}).get("prestige")))
    return {
        "year": _int(year, 1934), "events": events_out, "history": history[:12],
        "achievements": achievements[:20], "prestige": prestige,
        "prestige_power_bonus": prestige_power_bonus(prestige),
    }


def prestige_power_bonus(prestige):
    """National prestige adds daily political power (0.02 per point, max +2/day)."""
    return round(min(2.0, max(0, _int(prestige)) * 0.02), 2)
