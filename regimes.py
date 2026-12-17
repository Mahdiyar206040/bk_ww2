"""Unique mechanics for non-democratic regimes (democracies have elections and parliament).

* Fascism   – «اقتدار پیشوا»: leader authority that decays daily, raised by rallies and
               purges and spent on national campaigns.
* Communism – «برنامهٔ پنج‌ساله»: a state plan with a production target measured over the
               daily settlements, plus party unity kept by agitprop and purges.
* Monarchy  – «دربار سلطنتی»: four estates of the realm whose loyalty gives bonuses
               (or penalties); royal favours to one estate anger its rival.

All bonuses use the same modifier keys as the cabinet (see government.EFFECT_KEYS)
and are summed into government_effects().
"""
from __future__ import annotations

import time

PLAN_DAYS = 4                 # daily settlements a plan runs (two game years)


def _f(value, default=0.0):
    try:
        if isinstance(value, bool):
            return default
        return float(value)
    except (TypeError, ValueError):
        return default


def _clamp(value, low=0.0, high=100.0):
    return max(low, min(high, round(float(value), 1)))


# ------------------------------------------------------------------ definitions
FASCIST_ACTIONS = {
    "rally": {"fa": "گردهمایی بزرگ حزبی", "desc": "رژه و سخنرانی پیشوا در میدان اصلی پایتخت.",
              "power": 20, "money_income": 0.2, "authority": 12, "satisfaction": 1, "cooldown": 8 * 3600},
    "purge": {"fa": "پاکسازی مخالفان", "desc": "حذف رقبای درون حزب؛ اقتدار جهش می‌کند اما مردم می‌ترسند.",
              "power": 30, "money_income": 0, "authority": 25, "satisfaction": -5, "cooldown": 24 * 3600},
}
FASCIST_CAMPAIGNS = {
    "youth": {"fa": "بسیج جوانان", "desc": "سازمان جوانان حزب و آموزش شبه‌نظامی.", "authority": 20,
              "effects": {"manpower_pct": 15}},
    "autarky": {"fa": "خودکفایی اقتصادی", "desc": "جایگزینی واردات با تولید داخلی.", "authority": 20,
                "effects": {"resource_pct": 12, "income_pct": -4}},
    "propaganda": {"fa": "وزارت تبلیغات", "desc": "رادیو، روزنامه و سینمای دولتی.", "authority": 15,
                   "effects": {"satisfaction_daily": 1.0}},
    "rearmament": {"fa": "تسلیح مجدد", "desc": "بودجهٔ نظامی و پژوهش جنگ‌افزار.", "authority": 25,
                   "effects": {"manpower_pct": 8, "research_pct": 6, "income_pct": -5}},
}
FASCIST_CAMPAIGN_SECONDS = 2 * 86400
FASCIST_DECAY = 4

COMMUNIST_PLANS = {
    "heavy_industry": {"fa": "صنایع سنگین", "desc": "فولاد، زغال و ماشین‌سازی؛ هدف: مجموع منابع معدنی تولیدشده.",
                       "metric": "materials", "effects": {"resource_pct": 10, "satisfaction_daily": -0.4}},
    "electrification": {"fa": "برق‌رسانی سراسری", "desc": "نیروگاه‌ها و شبکهٔ برق؛ هدف: درآمد تولیدشده.",
                        "metric": "money", "effects": {"income_pct": 6}},
    "collectivization": {"fa": "اشتراکی‌سازی کشاورزی", "desc": "مزارع جمعی؛ هدف: غذای تولیدشده.",
                         "metric": "food", "effects": {"manpower_pct": 5, "satisfaction_daily": -0.6}},
    "red_army": {"fa": "تسلیحات ارتش سرخ", "desc": "سربازگیری و صنایع نظامی؛ هدف: نیروی انسانی جذب‌شده.",
                 "metric": "manpower", "effects": {"manpower_pct": 10, "income_pct": -3}},
}
PLAN_AMBITION = {"standard": {"fa": "برنامهٔ عادی", "target": 1.05, "reward": 1.0},
                 "stakhanov": {"fa": "برنامهٔ استاخانوفی", "target": 1.25, "reward": 2.0}}
PLAN_START_POWER = 25
COMMUNIST_ACTIONS = {
    "agitprop": {"fa": "تبلیغات حزبی (آژیت‌پروپ)", "desc": "پوستر، روزنامه و جلسات حزبی در کارخانه‌ها.",
                 "power": 15, "unity": 8, "satisfaction": 0, "cooldown": 8 * 3600},
    "purge": {"fa": "پاکسازی بزرگ", "desc": "تصفیهٔ کادرها؛ وحدت حزب بالا می‌رود اما جامعه آسیب می‌بیند.",
              "power": 25, "unity": 20, "satisfaction": -4, "cooldown": 24 * 3600},
}
COMMUNIST_DECAY = 1.5

ESTATES = {
    "nobility": {"fa": "اشراف و زمین‌داران", "rival": "merchants", "bonus": {"income_pct": 6}, "penalty": {"income_pct": -5}},
    "clergy": {"fa": "روحانیون", "rival": "army", "bonus": {"satisfaction_daily": 0.6}, "penalty": {"satisfaction_daily": -0.8}},
    "army": {"fa": "فرماندهان ارتش", "rival": "clergy", "bonus": {"manpower_pct": 10}, "penalty": {"power_daily": -1.0}},
    "merchants": {"fa": "بازرگانان و صنعتگران", "rival": "nobility", "bonus": {"resource_pct": 8}, "penalty": {"resource_pct": -6}},
}
FAVOUR_POWER = 15
FAVOUR_GAIN = 18
FAVOUR_RIVAL_LOSS = 6
FAVOUR_COOLDOWN = 6 * 3600
CELEBRATION = {"power": 20, "money_income": 0.5, "gain": 8, "satisfaction": 3, "cooldown": 24 * 3600}
MONARCHY_DECAY = 3

DESCRIPTIONS = {
    "fascism": {
        "title": "اقتدار پیشوا", "en": "Leader's Authority",
        "summary": "حکومت فاشیستی بر کیش شخصیت پیشوا استوار است. اقتدار هر روز ۴ واحد کم می‌شود؛ با گردهمایی و پاکسازی آن را بالا نگه دارید و برای اجرای کارزارهای ملی خرجش کنید.",
        "rules": ["اقتدار ۷۰ به بالا: +۱٫۵ قدرت سیاسی روزانه و +۵٪ نیروی انسانی",
                  "اقتدار ۴۰ تا ۶۹: +۰٫۵ قدرت سیاسی روزانه",
                  "اقتدار زیر ۲۵: خطر کودتا؛ −۱ قدرت سیاسی و −۱ رضایت روزانه",
                  "هر کارزار ملی دو روز واقعی اجرا می‌شود و فقط یکی هم‌زمان فعال است"],
    },
    "communism": {
        "title": "برنامهٔ پنج‌ساله", "en": "Five-Year Plan",
        "summary": "دولت سوسیالیستی اقتصاد را با برنامه اداره می‌کند. یک برنامه انتخاب کنید؛ هدف تولید از تولید فعلی کشور تعیین می‌شود و طی ۴ تسویهٔ روزانه سنجیده می‌شود. وحدت حزب هر روز کم می‌شود.",
        "rules": ["برنامه در حال اجرا اثر خود را هر روز می‌دهد",
                  "تحقق هدف: قدرت سیاسی، رضایت، پول و وحدت حزب؛ برنامهٔ استاخانوفی دو برابر پاداش دارد",
                  "شکست برنامه: −۵ رضایت و −۲۰ وحدت حزب",
                  "وحدت ۷۰ به بالا: +۱ قدرت سیاسی و +۵٪ پژوهش؛ زیر ۳۰: −۰٫۸ رضایت و −۵٪ درآمد"],
    },
    "monarchy": {
        "title": "دربار سلطنتی", "en": "Royal Court",
        "summary": "پادشاه میان چهار طبقهٔ قدرتمند کشور تعادل برقرار می‌کند. وفاداری هر طبقه روزانه ۳ واحد کم می‌شود. اعطای امتیاز به یک طبقه، رقیب آن را ناراضی می‌کند.",
        "rules": ["وفاداری ۶۵ به بالا: پاداش ویژهٔ همان طبقه",
                  "وفاداری زیر ۲۵: جریمهٔ همان طبقه",
                  "مشروعیت سلطنت (میانگین وفاداری) ۷۰ به بالا: +۱ قدرت سیاسی روزانه",
                  "جشن سلطنتی وفاداری همهٔ طبقات و رضایت مردم را بالا می‌برد"],
    },
}


# ------------------------------------------------------------------ state
def regime_state(player, government):
    state = player.get("regime")
    if not isinstance(state, dict) or state.get("type") != government:
        state = {"type": government, "cooldowns": {}}
        if government == "fascism":
            state.update({"authority": 55.0, "campaign": None})
        elif government == "communism":
            state.update({"unity": 60.0, "plan": None, "plans_done": 0})
        elif government == "monarchy":
            state.update({"estates": {key: 55.0 for key in ESTATES}})
    state.setdefault("cooldowns", {})
    player["regime"] = state
    return state


def _government_of(player, government):
    if government:
        return government
    state = (player or {}).get("regime")
    return state.get("type") if isinstance(state, dict) else None


def regime_effects(player, government=None):
    government = _government_of(player, government)
    state = (player or {}).get("regime")
    out = {}
    if government not in DESCRIPTIONS or not isinstance(state, dict) or state.get("type") != government:
        return out

    def add(effects):
        for key, value in (effects or {}).items():
            out[key] = out.get(key, 0) + float(value)

    now = int(time.time())
    if government == "fascism":
        authority = _f(state.get("authority"), 55)
        if authority >= 70:
            add({"power_daily": 1.5, "manpower_pct": 5})
        elif authority >= 40:
            add({"power_daily": 0.5})
        elif authority < 25:
            add({"power_daily": -1.0, "satisfaction_daily": -1.0})
        campaign = state.get("campaign")
        if isinstance(campaign, dict) and int(campaign.get("until") or 0) > now:
            add(FASCIST_CAMPAIGNS.get(campaign.get("id"), {}).get("effects"))
    elif government == "communism":
        unity = _f(state.get("unity"), 60)
        if unity >= 70:
            add({"power_daily": 1.0, "research_pct": 5})
        elif unity < 30:
            add({"satisfaction_daily": -0.8, "income_pct": -5})
        plan = state.get("plan")
        if isinstance(plan, dict):
            add(COMMUNIST_PLANS.get(plan.get("id"), {}).get("effects"))
    elif government == "monarchy":
        estates = state.get("estates") or {}
        for key, meta in ESTATES.items():
            loyalty = _f(estates.get(key), 55)
            if loyalty >= 65:
                add(meta["bonus"])
            elif loyalty < 25:
                add(meta["penalty"])
        if estates and sum(_f(estates.get(k), 55) for k in ESTATES) / len(ESTATES) >= 70:
            add({"power_daily": 1.0})
    return out


def _metric_value(metric, yields):
    if metric == "materials":
        return sum(max(0, int(v)) for v in (yields.get("materials") or {}).values())
    return max(0, int(_f(yields.get(metric))))


def regime_daily(player, government, yields, year=None):
    """Run once per daily settlement, after the day's yields were paid."""
    if government not in DESCRIPTIONS:
        return None
    state = regime_state(player, government)
    if government == "fascism":
        state["authority"] = _clamp(_f(state.get("authority"), 55) - FASCIST_DECAY)
        campaign = state.get("campaign")
        if isinstance(campaign, dict) and int(campaign.get("until") or 0) <= int(time.time()):
            state["campaign"] = None
    elif government == "communism":
        state["unity"] = _clamp(_f(state.get("unity"), 60) - COMMUNIST_DECAY)
        plan = state.get("plan")
        if isinstance(plan, dict):
            meta = COMMUNIST_PLANS.get(plan.get("id"))
            if not meta:
                state["plan"] = None
                return None
            plan["progress"] = int(plan.get("progress") or 0) + _metric_value(meta["metric"], yields)
            plan["days"] = int(plan.get("days") or 0) + 1
            if plan["days"] >= PLAN_DAYS:
                ambition = PLAN_AMBITION.get(plan.get("ambition"), PLAN_AMBITION["standard"])
                success = plan["progress"] >= int(plan.get("target") or 0)
                if success:
                    mult = ambition["reward"]
                    reward = {"power": int(30 * mult), "satisfaction": int(4 * mult),
                              "money": int(max(0, _f(player.get("income_base"))) * mult), "unity": int(15 * mult)}
                    player["power"] = min(250.0, _f(player.get("power")) + reward["power"])
                    player["satisfaction"] = min(100.0, _f(player.get("satisfaction"), 50) + reward["satisfaction"])
                    player["money"] = int(_f(player.get("money"))) + reward["money"]
                    state["unity"] = _clamp(state["unity"] + reward["unity"])
                    state["plans_done"] = int(state.get("plans_done") or 0) + 1
                else:
                    reward = {"satisfaction": -5, "unity": -20}
                    player["satisfaction"] = max(0.0, _f(player.get("satisfaction"), 50) - 5)
                    state["unity"] = _clamp(state["unity"] - 20)
                state["last_plan"] = {"id": plan["id"], "fa": meta["fa"], "ambition": plan.get("ambition"),
                                      "progress": plan["progress"], "target": plan.get("target"), "success": success,
                                      "reward": reward, "at": int(time.time())}
                state["plan"] = None
    elif government == "monarchy":
        estates = state.setdefault("estates", {key: 55.0 for key in ESTATES})
        for key in ESTATES:
            estates[key] = _clamp(_f(estates.get(key), 55) - MONARCHY_DECAY)
    return None


# ------------------------------------------------------------------ actions
def _cooldown_error(state, key):
    left = int((state.get("cooldowns") or {}).get(key) or 0) - int(time.time())
    if left > 0:
        return f"این اقدام تا {left // 3600} ساعت و {(left % 3600) // 60} دقیقهٔ دیگر در دسترس نیست."
    return None


def _pay(player, power, money=0):
    if _f(player.get("power")) < power:
        return f"این اقدام {power} قدرت سیاسی لازم دارد."
    if money and int(_f(player.get("money"))) < money:
        return f"این اقدام {money:,} دلار از خزانه لازم دارد."
    player["power"] = round(_f(player.get("power")) - power, 2)
    if money:
        player["money"] = int(_f(player.get("money"))) - money
    return None


def regime_action(player, body, government, yields=None):
    """body: {"op": ..., "id": ..., "ambition": ...}. Returns an error string or None."""
    if government not in DESCRIPTIONS:
        return "این سازوکار برای نوع حکومت کشور شما فعال نیست."
    state = regime_state(player, government)
    op = str((body or {}).get("op") or "")
    item = str((body or {}).get("id") or "")
    now = int(time.time())
    income = max(0, _f(player.get("income_base")))
    if government == "fascism":
        if op == "act" and item in FASCIST_ACTIONS:
            meta = FASCIST_ACTIONS[item]
            error = _cooldown_error(state, item) or _pay(player, meta["power"], int(round(income * meta["money_income"], -2)))
            if error:
                return error
            state["authority"] = _clamp(_f(state.get("authority"), 55) + meta["authority"])
            player["satisfaction"] = _clamp(_f(player.get("satisfaction"), 50) + meta["satisfaction"])
            state["cooldowns"][item] = now + meta["cooldown"]
            return None
        if op == "campaign" and item in FASCIST_CAMPAIGNS:
            meta = FASCIST_CAMPAIGNS[item]
            current = state.get("campaign")
            if isinstance(current, dict) and int(current.get("until") or 0) > now:
                return "یک کارزار ملی هم‌اکنون در جریان است."
            if _f(state.get("authority"), 55) < meta["authority"]:
                return f"این کارزار {meta['authority']} واحد اقتدار لازم دارد."
            state["authority"] = _clamp(_f(state.get("authority")) - meta["authority"])
            state["campaign"] = {"id": item, "since": now, "until": now + FASCIST_CAMPAIGN_SECONDS}
            return None
    elif government == "communism":
        if op == "act" and item in COMMUNIST_ACTIONS:
            meta = COMMUNIST_ACTIONS[item]
            error = _cooldown_error(state, item) or _pay(player, meta["power"])
            if error:
                return error
            state["unity"] = _clamp(_f(state.get("unity"), 60) + meta["unity"])
            player["satisfaction"] = _clamp(_f(player.get("satisfaction"), 50) + meta["satisfaction"])
            state["cooldowns"][item] = now + meta["cooldown"]
            return None
        if op == "plan" and item in COMMUNIST_PLANS:
            if isinstance(state.get("plan"), dict):
                return "یک برنامهٔ پنج‌ساله هم‌اکنون در حال اجراست."
            ambition = str((body or {}).get("ambition") or "standard")
            if ambition not in PLAN_AMBITION:
                ambition = "standard"
            meta = COMMUNIST_PLANS[item]
            baseline = max(1, _metric_value(meta["metric"], yields or {}))
            error = _pay(player, PLAN_START_POWER)
            if error:
                return error
            state["plan"] = {"id": item, "ambition": ambition, "since": now, "days": 0, "progress": 0,
                             "baseline": baseline, "target": int(round(baseline * PLAN_DAYS * PLAN_AMBITION[ambition]["target"]))}
            return None
    elif government == "monarchy":
        estates = state.setdefault("estates", {key: 55.0 for key in ESTATES})
        if op == "favour" and item in ESTATES:
            key = "favour_" + item
            error = _cooldown_error(state, key) or _pay(player, FAVOUR_POWER)
            if error:
                return error
            rival = ESTATES[item]["rival"]
            estates[item] = _clamp(_f(estates.get(item), 55) + FAVOUR_GAIN)
            estates[rival] = _clamp(_f(estates.get(rival), 55) - FAVOUR_RIVAL_LOSS)
            state["cooldowns"][key] = now + FAVOUR_COOLDOWN
            return None
        if op == "celebration":
            error = _cooldown_error(state, "celebration") or _pay(player, CELEBRATION["power"], int(round(income * CELEBRATION["money_income"], -2)))
            if error:
                return error
            for k in ESTATES:
                estates[k] = _clamp(_f(estates.get(k), 55) + CELEBRATION["gain"])
            player["satisfaction"] = _clamp(_f(player.get("satisfaction"), 50) + CELEBRATION["satisfaction"])
            state["cooldowns"]["celebration"] = now + CELEBRATION["cooldown"]
            return None
    return "اقدام نامعتبر است."


# ------------------------------------------------------------------ payload
def regime_payload(player, government, yields=None):
    if government not in DESCRIPTIONS or not (player or {}).get("c"):
        return {"enabled": False, "type": government}
    state = regime_state(player, government)
    now = int(time.time())
    income = max(0, _f(player.get("income_base")))
    cooldowns = {k: int(v) for k, v in (state.get("cooldowns") or {}).items() if int(v or 0) > now}
    out = {"enabled": True, "type": government, **DESCRIPTIONS[government], "effects": regime_effects(player, government),
           "cooldowns": cooldowns, "now": now}
    if government == "fascism":
        campaign = state.get("campaign") if isinstance(state.get("campaign"), dict) and int(state["campaign"].get("until") or 0) > now else None
        out.update({
            "authority": _f(state.get("authority"), 55), "decay": FASCIST_DECAY, "campaign": campaign,
            "actions": [{"id": k, **{x: v[x] for x in ("fa", "desc", "power", "authority", "satisfaction")},
                         "money": int(round(income * v["money_income"], -2)), "cooldown_hours": v["cooldown"] // 3600}
                        for k, v in FASCIST_ACTIONS.items()],
            "campaigns": [{"id": k, **v} for k, v in FASCIST_CAMPAIGNS.items()],
            "campaign_days": FASCIST_CAMPAIGN_SECONDS // 86400,
        })
    elif government == "communism":
        plans = []
        for k, v in COMMUNIST_PLANS.items():
            baseline = max(1, _metric_value(v["metric"], yields or {}))
            plans.append({"id": k, **v, "baseline": baseline,
                          "targets": {a: int(round(baseline * PLAN_DAYS * m["target"])) for a, m in PLAN_AMBITION.items()}})
        out.update({
            "unity": _f(state.get("unity"), 60), "decay": COMMUNIST_DECAY, "plan": state.get("plan"),
            "last_plan": state.get("last_plan"), "plans_done": int(state.get("plans_done") or 0),
            "plans": plans, "plan_days": PLAN_DAYS, "plan_power": PLAN_START_POWER,
            "ambitions": [{"id": k, "fa": v["fa"], "target_pct": int(round(v["target"] * 100)), "reward_mult": v["reward"]}
                          for k, v in PLAN_AMBITION.items()],
            "actions": [{"id": k, **{x: v[x] for x in ("fa", "desc", "power", "unity", "satisfaction")},
                         "cooldown_hours": v["cooldown"] // 3600} for k, v in COMMUNIST_ACTIONS.items()],
        })
    elif government == "monarchy":
        estates = state.get("estates") or {}
        rows = []
        for k, v in ESTATES.items():
            rows.append({"id": k, "fa": v["fa"], "loyalty": _f(estates.get(k), 55), "rival": v["rival"],
                         "rival_fa": ESTATES[v["rival"]]["fa"], "bonus": v["bonus"], "penalty": v["penalty"]})
        legitimacy = round(sum(r["loyalty"] for r in rows) / len(rows), 1)
        out.update({
            "estates": rows, "legitimacy": legitimacy, "decay": MONARCHY_DECAY,
            "favour": {"power": FAVOUR_POWER, "gain": FAVOUR_GAIN, "rival_loss": FAVOUR_RIVAL_LOSS,
                       "cooldown_hours": FAVOUR_COOLDOWN // 3600},
            "celebration": {"power": CELEBRATION["power"], "money": int(round(income * CELEBRATION["money_income"], -2)),
                            "gain": CELEBRATION["gain"], "satisfaction": CELEBRATION["satisfaction"],
                            "cooldown_hours": CELEBRATION["cooldown"] // 3600},
        })
    return out
