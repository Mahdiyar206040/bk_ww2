"""International trade: land, sea and air convoys that carry resources,
military equipment and (through national banks) money between countries.

Trades are never instant. When an offer is accepted, both sides' goods are
loaded (taken out of stock), each shipping side pays its freight, and the
convoy travels for a real-time duration based on distance and route.
Goods are delivered on arrival; the convoy is busy until it has sailed back.
"""
import json
import math
import os
import time
import uuid

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
try:
    with open(os.path.join(BASE_DIR, "trade_geo.json"), encoding="utf-8") as fh:
        GEO = json.load(fh)
except (OSError, ValueError):
    GEO = {}

ROUTES = {
    "land": {"fa": "زمینی", "vehicle": "قطار و کاروان کامیون", "speed_kmh": 900, "min_hours": 2.0, "capacity": 4000,
             "fee_per_point_km": 0.004, "slots": 3, "distance_factor": 1.25,
             "desc": "ارزان و پرظرفیت؛ فقط بین کشورهایی که خاک اصلی‌شان از راه خشکی به هم وصل است."},
    "sea": {"fa": "دریایی", "vehicle": "کشتی باری", "speed_kmh": 1100, "min_hours": 3.0, "capacity": 12000,
            "fee_per_point_km": 0.0015, "slots": 2, "distance_factor": 1.4,
            "desc": "بیشترین ظرفیت و کم‌ترین کرایه؛ هر دو کشور باید به دریا راه داشته باشند. تنها راه جابه‌جایی ناوها."},
    "air": {"fa": "هوایی", "vehicle": "هواپیمای باری", "speed_kmh": 3500, "min_hours": 1.0, "capacity": 600,
            "fee_per_point_km": 0.03, "slots": 1, "distance_factor": 1.0,
            "desc": "سریع‌ترین مسیر با ظرفیت کم و کرایهٔ گران؛ مناسب محموله‌های کوچک و فوری."},
}
TRADE_RESOURCES = ("oil", "food", "iron", "coal", "copper", "bauxite", "rubber", "chromium", "tungsten", "uranium", "gold")
RESOURCE_WEIGHT = {"oil": 0.15, "food": 0.5, "gold": 0.1, "uranium": 0.01}
EQUIPMENT_WEIGHT = {"small_arms": 5, "artillery": 4, "armor": 15, "land": 4, "air": 6, "sea": 400}
OFFER_TTL = 24 * 3600
MAX_PENDING_OUT = 5
HISTORY_KEEP = 120
STATE_KEY = "trade_system"


def _now():
    return int(time.time())


def load_state(kget):
    try:
        state = json.loads(kget(STATE_KEY, "{}") or "{}")
    except (TypeError, ValueError):
        state = {}
    if not isinstance(state, dict):
        state = {}
    state.setdefault("trades", [])
    return state


def save_state(kset, state):
    kset(STATE_KEY, json.dumps(state, ensure_ascii=False))


def distance_km(a, b):
    ga, gb = GEO.get(a), GEO.get(b)
    if not ga or not gb:
        return 3000.0
    lat1, lon1, lat2, lon2 = map(math.radians, (ga["lat"], ga["lon"], gb["lat"], gb["lon"]))
    h = math.sin((lat2 - lat1) / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin((lon2 - lon1) / 2) ** 2
    return max(150.0, 2 * 6371 * math.asin(math.sqrt(h)))


def route_block(route, a, b):
    """Return None when the route works between a and b, else a Persian reason."""
    ga, gb = GEO.get(a, {}), GEO.get(b, {})
    if route == "land":
        if ga.get("home_comp") is None or ga.get("home_comp") != gb.get("home_comp"):
            return "خاک اصلی دو کشور از راه خشکی به هم وصل نیست."
    elif route == "sea":
        missing = [code for code, g in ((a, ga), (b, gb)) if not g.get("coastal")]
        if missing:
            return "کشور محصور در خشکی بندر ندارد و نمی‌تواند تجارت دریایی کند."
    elif route != "air":
        return "مسیر تجارت معتبر نیست."
    return None


def route_options(a, b):
    out = {}
    base = distance_km(a, b)
    for key, r in ROUTES.items():
        dist = base * r["distance_factor"]
        hours = max(r["min_hours"], dist / r["speed_kmh"])
        out[key] = {"available": route_block(key, a, b) is None, "reason": route_block(key, a, b) or "",
                    "distance_km": int(round(dist)), "hours": round(hours, 1)}
    return out


def _clean_bundle(raw):
    raw = raw if isinstance(raw, dict) else {}
    money = raw.get("money")
    try:
        money = int(float(money or 0))
    except (TypeError, ValueError):
        money = 0
    res = {}
    for k, v in (raw.get("resources") or {}).items():
        try:
            v = int(float(v))
        except (TypeError, ValueError):
            continue
        if k in TRADE_RESOURCES and v > 0:
            res[k] = v
    eq = {}
    for k, v in (raw.get("equipment") or {}).items():
        try:
            v = int(float(v))
        except (TypeError, ValueError):
            continue
        if isinstance(k, str) and 0 < len(k) < 80 and v > 0:
            eq[k] = v
    return {"money": max(0, money), "resources": res, "equipment": eq}


def _has_goods(bundle):
    return bool(bundle["resources"] or bundle["equipment"])


class TradeContext:
    """Callbacks into bot.py so this module never imports it."""

    def __init__(self, pget, pset, find_player_by_country, kget, kset, item_info, stock, change, countries, all_players=None):
        self.pget, self.pset, self.find = pget, pset, find_player_by_country
        self.all_players = all_players or (lambda: [])
        self.kget, self.kset = kget, kset
        self.item_info = item_info      # (player, item_id) -> dict|None with name, kind, origin
        self.stock, self.change = stock, change
        self.countries = countries


def bundle_points(ctx, player, bundle):
    pts = 0.0
    for k, v in bundle["resources"].items():
        pts += RESOURCE_WEIGHT.get(k, 1.0) * v
    for k, v in bundle["equipment"].items():
        info = ctx.item_info(player, k) or {}
        pts += EQUIPMENT_WEIGHT.get(info.get("kind"), 4) * v
    return pts


def _check_bundle(ctx, player, bundle, route, who):
    for k, v in bundle["resources"].items():
        if ctx.stock(player, k) < v:
            return f"موجودی {who} از «{RESOURCE_FA.get(k, k)}» کافی نیست."
    inv = player.get("military_inventory") or {}
    for k, v in bundle["equipment"].items():
        info = ctx.item_info(player, k)
        if not info:
            return "یکی از تجهیزات انتخاب‌شده در انبار معتبر نیست."
        if int(inv.get(k) or 0) < v:
            return f"موجودی {who} از «{info.get('name', k)}» کافی نیست."
        if info.get("kind") == "sea" and route != "sea":
            return "ناوهای جنگی فقط از مسیر دریایی جابه‌جا می‌شوند."
    if bundle["money"] and int(player.get("money") or 0) < bundle["money"]:
        return f"خزانهٔ {who} برای این مبلغ کافی نیست."
    return None


RESOURCE_FA = {"oil": "نفت", "food": "غذا", "iron": "آهن", "coal": "زغال‌سنگ", "copper": "مس", "bauxite": "بوکسیت",
               "rubber": "لاستیک", "chromium": "کروم", "tungsten": "تنگستن", "uranium": "اورانیوم", "gold": "طلا"}


def freight(points, route, dist):
    return int(math.ceil(points * dist * ROUTES[route]["fee_per_point_km"]))


def _busy_convoys(state, code, route, now):
    n = 0
    for t in state["trades"]:
        if t.get("status") not in ("in_transit", "returning") or t.get("route") != route:
            continue
        if int(t.get("return_at") or 0) <= now:
            continue
        if t["from_code"] == code and _has_goods(t["give"]):
            n += 1
        if t["to_code"] == code and _has_goods(t["take"]):
            n += 1
    return n


def _has_bank(player):
    return int((player.get("buildings") or {}).get("bank") or 0) > 0


def _move_out(ctx, player, bundle):
    for k, v in bundle["resources"].items():
        ctx.change(player, k, -v)
    inv = player.setdefault("military_inventory", {})
    for k, v in bundle["equipment"].items():
        inv[k] = int(inv.get(k) or 0) - v
        if inv[k] <= 0:
            inv.pop(k, None)
    if bundle["money"]:
        player["money"] = int(player.get("money") or 0) - bundle["money"]


def _move_in(ctx, player, bundle, manifest):
    for k, v in bundle["resources"].items():
        ctx.change(player, k, v)
    inv = player.setdefault("military_inventory", {})
    foreign = player.setdefault("foreign_equipment", {})
    own = str(player.get("c") or "").upper()
    for k, v in bundle["equipment"].items():
        inv[k] = int(inv.get(k) or 0) + v
        origin = (manifest.get(k) or {}).get("origin") or ""
        if origin and origin != own:
            foreign[k] = origin
    if bundle["money"]:
        player["money"] = int(player.get("money") or 0) + bundle["money"]


def _manifest(ctx, player, bundle):
    out = {}
    for k in bundle["equipment"]:
        info = ctx.item_info(player, k) or {}
        out[k] = {"name": info.get("name", k), "kind": info.get("kind", "land"), "origin": info.get("origin", "")}
    return out


def trade_action(ctx, uid, player, action, body):
    """Return (error|None, players_to_save: dict uid->player)."""
    now = _now()
    code = str(player.get("c") or "").upper()
    state = load_state(ctx.kget)
    if action == "trade_propose":
        target = str(body.get("target") or "").upper()
        route = str(body.get("route") or "")
        if target == code or target not in ctx.countries:
            return "کشور طرف معامله معتبر نیست.", {}
        tuid, tplayer = ctx.find(target)
        if not tplayer or tplayer.get("alive", True) is False:
            return "این کشور فرمانروای فعال ندارد.", {}
        if route not in ROUTES:
            return "مسیر تجارت را انتخاب کنید.", {}
        block = route_block(route, code, target)
        if block:
            return block, {}
        give, take = _clean_bundle(body.get("give")), _clean_bundle(body.get("take"))
        if give["money"] and take["money"]:
            return "در یک معامله فقط یک طرف می‌تواند پول بپردازد.", {}
        if not (_has_goods(give) or _has_goods(take)):
            return "دست‌کم یک طرف معامله باید کالا بفرستد.", {}
        if not (_has_goods(give) or give["money"]) or not (_has_goods(take) or take["money"]):
            return "هر دو طرف معامله باید چیزی بدهند: کالا در برابر کالا یا پول در برابر کالا.", {}
        if (give["money"] or take["money"]) and not (_has_bank(player) and _has_bank(tplayer)):
            return "برای معاملهٔ پولی، هر دو کشور باید بانک ملی داشته باشند.", {}
        if give["money"] and give["money"] < 1000 or take["money"] and take["money"] < 1000:
            return "حداقل مبلغ معامله ۱٬۰۰۰ دلار است.", {}
        err = _check_bundle(ctx, player, give, route, "کشور شما")
        if err:
            return err, {}
        # Validate requested goods exist in the partner's catalogue (stock is checked again on acceptance).
        for k in take["equipment"]:
            if not ctx.item_info(tplayer, k):
                return "تجهیزات درخواستی در انبار کشور مقابل وجود ندارد.", {}
            if (ctx.item_info(tplayer, k) or {}).get("kind") == "sea" and route != "sea":
                return "ناوهای جنگی فقط از مسیر دریایی جابه‌جا می‌شوند.", {}
        cap = ROUTES[route]["capacity"]
        p_give, p_take = bundle_points(ctx, player, give), bundle_points(ctx, tplayer, take)
        if p_give > cap or p_take > cap:
            return f"حجم محموله از ظرفیت یک کاروان {ROUTES[route]['fa']} ({cap:,} واحد بار) بیشتر است.", {}
        pending_out = sum(1 for t in state["trades"] if t.get("status") == "pending" and t["from_code"] == code)
        if pending_out >= MAX_PENDING_OUT:
            return f"حداکثر {MAX_PENDING_OUT} پیشنهاد تجاری باز می‌توانید داشته باشید.", {}
        opt = route_options(code, target)[route]
        trade = {"id": uuid.uuid4().hex[:12], "from_code": code, "from_uid": int(uid), "to_code": target, "to_uid": int(tuid),
                 "route": route, "give": give, "take": take, "status": "pending", "created_at": now,
                 "expires_at": now + OFFER_TTL, "distance_km": opt["distance_km"], "hours": opt["hours"],
                 "fee_from": freight(p_give, route, opt["distance_km"]) if _has_goods(give) else 0,
                 "fee_to": freight(p_take, route, opt["distance_km"]) if _has_goods(take) else 0,
                 "points_from": round(p_give, 1), "points_to": round(p_take, 1),
                 "manifest": {**_manifest(ctx, player, give), **_manifest(ctx, tplayer, take)},
                 "note": str(body.get("note") or "")[:140]}
        state["trades"].append(trade)
        save_state(ctx.kset, state)
        return None, {}

    tid = str(body.get("trade_id") or "")
    trade = next((t for t in state["trades"] if t.get("id") == tid), None)
    if not trade:
        return "این معامله پیدا نشد.", {}
    if action == "trade_cancel":
        if trade["from_code"] != code or trade["status"] != "pending":
            return "فقط پیشنهادهای در انتظار خودتان را می‌توانید لغو کنید.", {}
        trade["status"] = "cancelled"
        trade["closed_at"] = now
        save_state(ctx.kset, state)
        return None, {}
    if action == "trade_decline":
        if trade["to_code"] != code or trade["status"] != "pending":
            return "این پیشنهاد قابل رد کردن نیست.", {}
        trade["status"] = "declined"
        trade["closed_at"] = now
        save_state(ctx.kset, state)
        return None, {}
    if action == "trade_accept":
        if trade["to_code"] != code or trade["status"] != "pending":
            return "این پیشنهاد دیگر قابل پذیرش نیست.", {}
        fuid, fplayer = ctx.find(trade["from_code"])
        if not fplayer or fplayer.get("alive", True) is False:
            return "کشور پیشنهاددهنده دیگر فعال نیست.", {}
        route = trade["route"]
        give, take = trade["give"], trade["take"]
        if (give["money"] or take["money"]) and not (_has_bank(player) and _has_bank(fplayer)):
            return "برای معاملهٔ پولی، هر دو کشور باید بانک ملی داشته باشند.", {}
        err = _check_bundle(ctx, player, take, route, "کشور شما") or _check_bundle(ctx, fplayer, give, route, "کشور پیشنهاددهنده")
        if err:
            return err, {}
        if int(player.get("money") or 0) - take["money"] < trade["fee_to"]:
            return f"برای کرایهٔ حمل محمولهٔ خود {trade['fee_to']:,} دلار لازم دارید.", {}
        if int(fplayer.get("money") or 0) - give["money"] < trade["fee_from"]:
            return "خزانهٔ کشور پیشنهاددهنده برای کرایهٔ حمل کافی نیست.", {}
        slots = ROUTES[route]["slots"]
        if _has_goods(take) and _busy_convoys(state, code, route, now) >= slots:
            return f"همهٔ {slots} کاروان {ROUTES[route]['fa']} شما در مأموریت هستند؛ تا بازگشت یکی صبر کنید.", {}
        if _has_goods(give) and _busy_convoys(state, trade["from_code"], route, now) >= slots:
            return "کاروان‌های کشور پیشنهاددهنده همه در مأموریت هستند.", {}
        _move_out(ctx, fplayer, give)
        _move_out(ctx, player, take)
        fplayer["money"] = int(fplayer.get("money") or 0) - trade["fee_from"]
        player["money"] = int(player.get("money") or 0) - trade["fee_to"]
        secs = int(trade["hours"] * 3600)
        trade.update({"status": "in_transit", "accepted_at": now, "arrive_at": now + secs, "return_at": now + 2 * secs,
                      "from_uid": int(fuid), "to_uid": int(uid)})
        save_state(ctx.kset, state)
        return None, {int(fuid): fplayer, int(uid): player}
    return "عملیات تجارت معتبر نیست.", {}


def process(ctx, state, now=None, save=False):
    """Deliver arrived convoys and expire stale offers. Returns True if changed."""
    now = now or _now()
    changed = False
    for t in state["trades"]:
        st = t.get("status")
        if st == "pending" and int(t.get("expires_at") or 0) <= now:
            t["status"], t["closed_at"] = "expired", now
            changed = True
        elif st == "in_transit" and int(t.get("arrive_at") or 0) <= now:
            # Resolve both destinations before mutating either account. If an owner
            # is temporarily unavailable, keep the convoy in transit and retry later.
            deliveries = []
            for code, bundle in ((t["to_code"], t["give"]), (t["from_code"], t["take"])):
                ruid, rplayer = ctx.find(code)
                if not rplayer:
                    deliveries = []
                    break
                deliveries.append((int(ruid), rplayer, bundle))
            if len(deliveries) != 2:
                continue
            # Apply to isolated copies first, so a failed bundle application cannot
            # leave one country's inventory changed while the trade remains in transit.
            import copy
            prepared = []
            try:
                for ruid, rplayer, bundle in deliveries:
                    updated_player = copy.deepcopy(rplayer)
                    _move_in(ctx, updated_player, bundle, t.get("manifest") or {})
                    prepared.append((ruid, updated_player))
            except Exception as exc:
                print(f"[trade-delivery-retry] {t.get('id', '')}: {exc}")
                continue
            for ruid, updated_player in prepared:
                ctx.pset(ruid, updated_player)
            t["status"], t["delivered_at"] = "returning", now
            changed = True
            try:
                from news import news_add
                names = [(ctx.countries.get(c) or {}).get("name_fa") or c for c in (t["from_code"], t["to_code"])]
                route = ROUTES.get(t.get("route"), {})
                news_add(ctx.kget, ctx.kset, "trade", f"کاروان تجاری {route.get('fa', '')} میان {names[0]} و {names[1]} به مقصد رسید",
                         f"{route.get('vehicle', 'محموله')} بار مبادله‌شده را تحویل داد و اکنون در راه بازگشت است.",
                         [t["from_code"], t["to_code"]], dedupe=f"trade-{t.get('id')}")
            except Exception as exc:
                print(f"[news-trade-error] {exc}")
        elif st == "returning" and int(t.get("return_at") or 0) <= now:
            t["status"] = "delivered"
            changed = True
    open_ = [t for t in state["trades"] if t.get("status") in ("pending", "in_transit", "returning")]
    closed = [t for t in state["trades"] if t.get("status") not in ("pending", "in_transit", "returning")]
    if len(closed) > HISTORY_KEEP:
        closed.sort(key=lambda t: int(t.get("closed_at") or t.get("delivered_at") or t.get("created_at") or 0))
        closed = closed[-HISTORY_KEEP:]
        state["trades"] = open_ + closed
        changed = True
    if changed:
        save_state(ctx.kset, state)
    return changed


def tick(ctx):
    state = load_state(ctx.kget)
    return process(ctx, state)


def trade_payload(ctx, uid, player):
    code = str((player or {}).get("c") or "").upper()
    state = load_state(ctx.kget)
    now = _now()
    mine = [t for t in state["trades"] if code and code in (t.get("from_code"), t.get("to_code"))]
    mine.sort(key=lambda t: -int(t.get("created_at") or 0))
    public_moving = [{"from": t["from_code"], "to": t["to_code"], "route": t["route"], "accepted_at": t.get("accepted_at"),
                      "arrive_at": t.get("arrive_at"), "return_at": t.get("return_at"), "status": t["status"]}
                     for t in state["trades"] if t.get("status") in ("in_transit", "returning")]
    busy = {r: _busy_convoys(state, code, r, now) for r in ROUTES} if code else {}
    partners = {}
    for p_uid, p in ctx.all_players():
        pcode = str((p or {}).get("c") or "").upper()
        if not pcode or pcode == code or p.get("alive", True) is False or pcode not in ctx.countries:
            continue
        equipment = []
        for item_id, qty in (p.get("military_inventory") or {}).items():
            try:
                qty = int(qty)
            except (TypeError, ValueError):
                qty = 0
            if qty <= 0:
                continue
            info = ctx.item_info(p, item_id)
            if info:
                equipment.append({"id": item_id, "name": info["name"], "kind": info["kind"]})
        partners[pcode] = {"has_bank": _has_bank(p), "routes": route_options(code, pcode), "equipment": equipment[:60]}
    my_equipment = []
    for item_id, qty in ((player or {}).get("military_inventory") or {}).items():
        try:
            qty = int(qty)
        except (TypeError, ValueError):
            qty = 0
        if qty <= 0:
            continue
        info = ctx.item_info(player, item_id)
        if info:
            my_equipment.append({"id": item_id, "name": info["name"], "kind": info["kind"], "qty": qty,
                                 "foreign": bool(info.get("origin") and info.get("origin") != code)})
    return {"routes": ROUTES, "resources": {k: RESOURCE_FA[k] for k in TRADE_RESOURCES},
            "resource_weight": RESOURCE_WEIGHT, "equipment_weight": EQUIPMENT_WEIGHT,
            "trades": mine[:60], "convoys": public_moving, "busy": busy, "now": now,
            "has_bank": _has_bank(player or {}),
            "max_pending": MAX_PENDING_OUT, "offer_ttl": OFFER_TTL, "partners": partners, "my_equipment": my_equipment,
            "coastal": bool(GEO.get(code, {}).get("coastal"))}
