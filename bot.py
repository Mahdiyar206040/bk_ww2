# Burnt Kingdoms WW2 (1934) Bot & Server
import asyncio
from collections import OrderedDict
import base64
import hashlib
import hmac
import ipaddress
from html import escape as html_escape
import json
import math
import os
import re
import random
import secrets
import time
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo
from urllib.parse import parse_qsl

from aiohttp import web
from aiogram import Bot, Dispatcher, F
from aiogram.client.session.aiohttp import AiohttpSession
from aiogram.filters import Command
from aiogram.types import BufferedInputFile, CallbackQuery, InlineKeyboardButton, InlineKeyboardMarkup, Message, WebAppInfo
from dotenv import load_dotenv

# COUNTRY_CODES was removed from game_data.py and is not used by this bot.
# Import only symbols that the current game_data module actually exports.
from game_data import COUNTRIES, DEFAULT_MUSIC_URL, ECONOMY_BUILDINGS, FACTIONS, IDEOLOGIES, MATERIAL_KEYS, RESOURCE_TYPES


load_dotenv()

TOKEN = os.environ.get("BOT_TOKEN", "").strip()
URL = os.environ.get("WEBAPP_URL", "").strip().rstrip("/")
# Bump this value when publishing UI changes to avoid Telegram WebView caching the old Mini App.
WEBAPP_LINK = URL + ("&" if "?" in URL else "?") + "v=20261215-government-1" if URL else ""
def parse_admin_ids():
    raw = (
        os.environ.get("ADMINS")
        or os.environ.get("ADMIN_IDS")
        or os.environ.get("ADMIN_ID")
        or ""
    )
    normalized = raw.replace(";", ",").replace("\n", ",").replace("\\r", ",")
    values = []
    for part in normalized.split(","):
        values.extend(part.split())
    return {int(value) for value in values if value.isdigit()}


ADMIN_IDS = parse_admin_ids()


def is_admin(user_id):
    try:
        return int(user_id) in ADMIN_IDS
    except (TypeError, ValueError):
        return False


def is_admin_message(message, allow_groups=False):
    """Allow configured admins in private chats; selected commands may opt into groups."""
    sender = getattr(message, "from_user", None)
    chat = getattr(message, "chat", None)
    chat_type = getattr(chat, "type", None) if chat is not None else None
    allowed_chat = chat_type == "private" or (
        allow_groups and chat_type in {"group", "supergroup"}
    )
    return sender is not None and allowed_chat and is_admin(getattr(sender, "id", None))
ANNOUNCE_CHANNEL = os.environ.get("ANNOUNCE_CHANNEL", "").strip()
PORT = int(os.environ.get("PORT", 8080))
PROCESS_STARTED_MONOTONIC = time.monotonic()

# Per-authenticated-Telegram-user API budget. This is process-local by design;
# multi-instance deployments should move this counter to a shared store.
API_RATE_LIMIT_WINDOW_SECONDS = 60.0
API_RATE_LIMIT_REQUESTS = 90
API_MAX_BODY_BYTES = 128 * 1024
API_BODY_READ_CHUNK_BYTES = 16 * 1024
# The Mini App client exchanges Telegram initData once, then uses a short-lived
# opaque Bearer token. Secure sessions are on by default; the explicit false
# values below provide an emergency compatibility rollback without code edits.
def secure_sessions_enabled(environ=None):
    config = os.environ if environ is None else environ
    value = config.get("BK_ENABLE_SECURE_SESSIONS")
    if value is None:
        return True
    return str(value).strip().lower() not in {"0", "false", "no", "off"}


SECURE_SESSIONS_ENABLED = secure_sessions_enabled()
AUTH_SESSION_TTL_SECONDS = 12 * 60 * 60
_API_REQUEST_TIMESTAMPS = OrderedDict()

# Per-client-IP budget for requests rejected before authentication/body parsing.
# Render's edge forwards CF-Connecting-IP; do not trust arbitrary X-Forwarded-For.
API_IP_RATE_LIMIT_WINDOW_SECONDS = 60.0
API_IP_RATE_LIMIT_REQUESTS = 120
API_IP_RATE_LIMIT_MAX_BUCKETS = 4096
_API_IP_REQUEST_TIMESTAMPS = OrderedDict()


def trusted_api_client_ip(headers):
    """Return a normalized client IP from the edge-provided Cloudflare header only."""
    raw_ip = str(headers.get("CF-Connecting-IP") or "").strip()
    if not raw_ip:
        return None
    try:
        return str(ipaddress.ip_address(raw_ip))
    except ValueError:
        return None


def consume_api_ip_rate_limit(client_ip, now=None):
    """Return (allowed, retry_after_seconds) for a bounded per-IP sliding window."""
    normalized_ip = str(ipaddress.ip_address(client_ip))
    current = time.monotonic() if now is None else float(now)
    cutoff = current - API_IP_RATE_LIMIT_WINDOW_SECONDS

    # Ordered by last activity so expired buckets can be removed from the front.
    while _API_IP_REQUEST_TIMESTAMPS:
        _, oldest_timestamps = next(iter(_API_IP_REQUEST_TIMESTAMPS.items()))
        if oldest_timestamps and oldest_timestamps[-1] > cutoff:
            break
        _API_IP_REQUEST_TIMESTAMPS.popitem(last=False)

    timestamps = _API_IP_REQUEST_TIMESTAMPS.pop(normalized_ip, [])
    while timestamps and timestamps[0] <= cutoff:
        timestamps.pop(0)

    if len(timestamps) >= API_IP_RATE_LIMIT_REQUESTS:
        retry_after = max(
            1, math.ceil(API_IP_RATE_LIMIT_WINDOW_SECONDS - (current - timestamps[0]))
        )
        _API_IP_REQUEST_TIMESTAMPS[normalized_ip] = timestamps
        return False, retry_after

    timestamps.append(current)
    _API_IP_REQUEST_TIMESTAMPS[normalized_ip] = timestamps
    while len(_API_IP_REQUEST_TIMESTAMPS) > API_IP_RATE_LIMIT_MAX_BUCKETS:
        _API_IP_REQUEST_TIMESTAMPS.popitem(last=False)
    return True, 0


def consume_api_rate_limit(user_id, now=None):
    """Return (allowed, retry_after_seconds) and discard expired user buckets."""
    uid = int(user_id)
    current = time.monotonic() if now is None else float(now)
    cutoff = current - API_RATE_LIMIT_WINDOW_SECONDS

    # Buckets are ordered by most recent request. Expired users therefore form
    # a prefix, allowing cleanup without scanning every active user on each call.
    while _API_REQUEST_TIMESTAMPS:
        _, oldest_timestamps = next(iter(_API_REQUEST_TIMESTAMPS.items()))
        if oldest_timestamps and oldest_timestamps[-1] > cutoff:
            break
        _API_REQUEST_TIMESTAMPS.popitem(last=False)

    timestamps = _API_REQUEST_TIMESTAMPS.pop(uid, [])
    while timestamps and timestamps[0] <= cutoff:
        timestamps.pop(0)

    if len(timestamps) >= API_RATE_LIMIT_REQUESTS:
        retry_after = max(1, math.ceil(API_RATE_LIMIT_WINDOW_SECONDS - (current - timestamps[0])))
        _API_REQUEST_TIMESTAMPS[uid] = timestamps
        return False, retry_after

    timestamps.append(current)
    _API_REQUEST_TIMESTAMPS[uid] = timestamps
    return True, 0


def is_production_environment(environ=None):
    """Detect production markers without allowing one env var to override another."""
    config = os.environ if environ is None else environ
    environments = {
        str(config.get(key) or "").strip().lower()
        for key in ("BK_ENV", "APP_ENV")
    }
    return (
        bool(environments & {"production", "prod"})
        or bool(str(config.get("RENDER_SERVICE_ID") or "").strip())
        or str(config.get("RENDER") or "").strip().lower() == "true"
    )


def is_local_development_environment(environ=None):
    """Return true only for an explicitly named local/test environment."""
    config = os.environ if environ is None else environ
    environments = {
        str(config.get(key) or "").strip().lower()
        for key in ("BK_ENV", "APP_ENV")
        if str(config.get(key) or "").strip()
    }
    local_environments = {"development", "dev", "local", "test", "testing"}
    deployment_markers = (
        "RENDER_SERVICE_ID",
        "VERCEL",
        "DYNO",
        "FLY_APP_NAME",
        "RAILWAY_ENVIRONMENT",
        "K_SERVICE",
        "AWS_LAMBDA_FUNCTION_NAME",
        "CF_PAGES",
    )
    has_deployment_marker = any(str(config.get(key) or "").strip() for key in deployment_markers)
    has_render_marker = str(config.get("RENDER") or "").strip().lower() == "true"
    return (
        bool(environments)
        and environments.issubset(local_environments)
        and not has_deployment_marker
        and not has_render_marker
        and not is_production_environment(config)
    )


def insecure_dev_auth_enabled(environ=None):
    """Require an explicit opt-in in a clearly local development environment."""
    config = os.environ if environ is None else environ
    opted_in = str(config.get("BK_ALLOW_INSECURE_DEV_AUTH") or "").strip().lower() == "true"
    return opted_in and is_local_development_environment(config)


def validate_runtime_security_config(environ=None):
    """Fail closed by default; tokenless auth is an explicit local-only opt-in."""
    config = os.environ if environ is None else environ
    if str(config.get("BOT_TOKEN") or "").strip():
        return
    if insecure_dev_auth_enabled(config):
        return
    raise RuntimeError(
        "BOT_TOKEN is required; tokenless authentication is disabled unless "
        "BK_ALLOW_INSECURE_DEV_AUTH=true is set in an explicit local development environment."
    )


BASE_DIR = os.path.dirname(os.path.abspath(__file__))
INDEX_PATH = os.path.join(BASE_DIR, "index.html")
GEOJSON_PATH = os.path.join(BASE_DIR, "world_geo.json")
BACKGROUND_MUSIC_URL = "/static/music/background.ogg"

# Mandatory channels that players must join
REQUIRED_CHANNELS = [
    {
        "id": "burnt_kingdoms",
        "username": "burnt_kingdoms",
        "name": "کانال رسمی Burnt Kingdoms",
        "link": "https://t.me/burnt_kingdoms",
        "desc": "اخبار، رویدادها و اطلاعیه‌های رسمی ستاد کل"
    },
    {
        "id": "bk_chatt",
        "username": "bk_chatt",
        "name": "گروه نبرد و گفتگوی جنگ جهانی دوم",
        "link": "https://t.me/bk_chatt",
        "desc": "مذاکرات دیپلماتیک و پیمان‌های نظامی فرماندهان"
    }
]

from database import (
    all_players, atomic, create_auth_session, find_player_by_country, find_uid_by_username,
    get_auth_session, kget, kset, pdel, pget, pset, reset_season,
    sync_country_catalog, load_country_politics, save_country_politics
)
from world_events import prestige_power_bonus, world_event_join, world_events_process, world_events_snapshot
COUNTRIES = sync_country_catalog(COUNTRIES)

# Documented party / opposition flags. Where no period-appropriate party flag is
# verifiable, the UI deliberately says so instead of fabricating a historical flag.
REVOLUTION_FLAG_META = {
    "DE": {
        "fascism": {"url": "https://commons.wikimedia.org/wiki/Special:FilePath/Flag_of_the_NSDAP_(1920%E2%80%931945).svg", "source_url": "https://commons.wikimedia.org/wiki/File:Flag_of_the_NSDAP_(1920%E2%80%931945).svg", "label": "پرچم حزب ناسیونال‌سوسیالیست آلمان (۱۹۲۰ تا ۱۹۴۵)"},
        "communism": {"url": "https://commons.wikimedia.org/wiki/Special:FilePath/Flag_of_the_Communist_Party_of_Germany.svg", "source_url": "https://commons.wikimedia.org/wiki/File:Flag_of_the_Communist_Party_of_Germany.svg", "label": "پرچم حزب کمونیست آلمان (KPD)"},
        "democracy": {"url": "https://commons.wikimedia.org/wiki/Special:FilePath/Flag_of_the_Social_Democratic_Party_of_Germany.svg", "source_url": "https://commons.wikimedia.org/wiki/File:Flag_of_the_Social_Democratic_Party_of_Germany.svg", "label": "پرچم حزب سوسیال‌دموکرات آلمان (SPD)"}
    },
    "IT": {
        "fascism": {"url": "https://commons.wikimedia.org/wiki/Special:FilePath/Flag_of_the_National_Fascist_Party_(PNF).svg", "source_url": "https://commons.wikimedia.org/wiki/File:Flag_of_the_National_Fascist_Party_(PNF).svg", "label": "پرچم حزب ملی فاشیست ایتالیا (PNF)"},
        "communism": {"url": "https://commons.wikimedia.org/wiki/Special:FilePath/Flag_of_the_Italian_Communist_Party.svg", "source_url": "https://commons.wikimedia.org/wiki/File:Flag_of_the_Italian_Communist_Party.svg", "label": "پرچم حزب کمونیست ایتالیا"},
        "democracy": {"url": "https://commons.wikimedia.org/wiki/Special:FilePath/Flag_of_the_Italian_Socialist_Party_(1947-1966).svg", "source_url": "https://commons.wikimedia.org/wiki/File:Flag_of_the_Italian_Socialist_Party_(1947-1966).svg", "label": "پرچم حزب سوسیالیست ایتالیا"},
    },
    "GB": {
        "fascism": {"url": "https://commons.wikimedia.org/wiki/Special:FilePath/Flag_of_the_British_Union_of_Fascists.svg", "source_url": "https://commons.wikimedia.org/wiki/File:Flag_of_the_British_Union_of_Fascists.svg", "label": "پرچم اتحادیه فاشیست‌های بریتانیا (۱۹۳۲ تا ۱۹۳۵)"},
        "communism": {"url": "https://commons.wikimedia.org/wiki/Special:FilePath/Flag_of_Communist_Party_of_Britain.svg", "source_url": "https://commons.wikimedia.org/wiki/File:Flag_of_Communist_Party_of_Britain.svg", "label": "پرچم حزب کمونیست بریتانیا"},
        "democracy": {"url": "https://commons.wikimedia.org/wiki/Special:FilePath/Labour_Party_(UK)_color.svg", "source_url": "https://commons.wikimedia.org/wiki/File:Labour_Party_(UK)_color.svg", "label": "نشان حزب کارگر بریتانیا"},
    },
    "US": {
        "fascism": {"url": "https://commons.wikimedia.org/wiki/Special:FilePath/Flag_of_German_American_Bund.svg", "source_url": "https://commons.wikimedia.org/wiki/File:Flag_of_German_American_Bund.svg", "label": "پرچم اتحادیه آلمانی‌آمریکایی"},
        "communism": {"url": "https://commons.wikimedia.org/wiki/Special:FilePath/Communist_Party_USA_Flag.svg", "source_url": "https://commons.wikimedia.org/wiki/File:Communist_Party_USA_Flag.svg", "label": "پرچم حزب کمونیست آمریکا"},
        "democracy": {"url": "https://commons.wikimedia.org/wiki/Special:FilePath/Democratic_Disc.svg", "source_url": "https://commons.wikimedia.org/wiki/File:Democratic_Disc.svg", "label": "نشان حزب دموکرات ایالات متحده"},
    },
    "FR": {
        "communism": {"url": "https://commons.wikimedia.org/wiki/Special:FilePath/Proposed_flag_of_the_French_Communist_Party_(1936).svg", "source_url": "https://commons.wikimedia.org/wiki/File:Proposed_flag_of_the_French_Communist_Party_(1936).svg", "label": "طرح پیشنهادی پرچم حزب کمونیست فرانسه (۱۹۳۶"},
        "fascism": {"url": "https://commons.wikimedia.org/wiki/Special:FilePath/Flag_of_the_Rassemblement_National_Populaire.svg", "source_url": "https://commons.wikimedia.org/wiki/File:Flag_of_the_Rassemblement_National_Populaire.svg", "label": "پرچم تجمع ملی مردمی فرانسه"},
    },
    "CN": {
        "communism": {"url": "https://commons.wikimedia.org/wiki/Special:FilePath/Chinese_soviet_flag.svg", "source_url": "https://commons.wikimedia.org/wiki/File:Chinese_soviet_flag.svg", "label": "پرچم جمهوری شورایی چین (۱۹۳۱ تا ۱۹۳۴)"},
        "democracy": {"url": "https://commons.wikimedia.org/wiki/Special:FilePath/Prior_Flag_of_the_Kuomintang.svg", "source_url": "https://commons.wikimedia.org/wiki/File:Prior_Flag_of_the_Kuomintang.svg", "label": "پرچم حزب کومینتانگ"},
        "fascism": {"url": "https://commons.wikimedia.org/wiki/Special:FilePath/Flag_of_Chinese_Youth_Party.svg", "source_url": "https://commons.wikimedia.org/wiki/File:Flag_of_Chinese_Youth_Party.svg", "label": "پرچم حزب جوانان چین"},
    },
    "ES": {
        "fascism": {"url": "https://commons.wikimedia.org/wiki/Special:FilePath/Bandera_FE_JONS.svg", "source_url": "https://commons.wikimedia.org/wiki/File:Bandera_FE_JONS.svg", "label": "پرچم فالانژ اسپانیا"},
        "communism": {"url": "https://commons.wikimedia.org/wiki/Special:FilePath/Flag_of_the_Communist_Party_of_Spain_(1930s).svg", "source_url": "https://commons.wikimedia.org/wiki/File:Flag_of_the_Communist_Party_of_Spain_(1930s).svg", "label": "پرچم حزب کمونیست اسپانیا در دههٔ ۱۹۳۰"},
        "democracy": {"url": "https://commons.wikimedia.org/wiki/Special:FilePath/Flag_of_the_Popular_Front_(Spain).svg", "source_url": "https://commons.wikimedia.org/wiki/File:Flag_of_the_Popular_Front_(Spain).svg", "label": "پرچم جبهه خلق اسپانیا"},
    },
    "BR": {
        "fascism": {"url": "https://commons.wikimedia.org/wiki/Special:FilePath/Brasilian_Integralism_Flag.svg", "source_url": "https://commons.wikimedia.org/wiki/File:Brasilian_Integralism_Flag.svg", "label": "پرچم جنبش انتگرالیسم برزیل (AIB)"},
        "communism": {"url": "https://commons.wikimedia.org/wiki/Special:FilePath/Bandeira_antiga_do_PCdoB.svg", "source_url": "https://commons.wikimedia.org/wiki/File:Bandeira_antiga_do_PCdoB.svg", "label": "پرچم پیشین حزب کمونیست برزیل (PCdoB"}
    },
    "PT": {
        "fascism": {"url": "https://commons.wikimedia.org/wiki/Special:FilePath/National_Syndicalist_Movement.png", "source_url": "https://commons.wikimedia.org/wiki/File:National_Syndicalist_Movement.png", "label": "پرچم جنبش ملی‌سندیکالیستی پرتغال"},
        "communism": {"url": "https://commons.wikimedia.org/wiki/Special:FilePath/Flag_of_the_Portuguese_Communist_Party.svg", "source_url": "https://commons.wikimedia.org/wiki/File:Flag_of_the_Portuguese_Communist_Party.svg", "label": "پرچم حزب کمونیست پرتغال"},
        "democracy": {"url": "https://commons.wikimedia.org/wiki/Special:FilePath/Flag_of_the_Social_Democratic_Party_(Portugal).svg", "source_url": "https://commons.wikimedia.org/wiki/File:Flag_of_the_Social_Democratic_Party_(Portugal).svg", "label": "پرچم حزب سوسیال‌دموکرات پرتغال"},
    },
    "RO": {
        "fascism": {"url": "https://commons.wikimedia.org/wiki/Special:FilePath/Flag_of_the_Iron_Guard_(Legion_of_the_Archangel_Michael_or_Legionary_Movement).svg", "source_url": "https://commons.wikimedia.org/wiki/File:Flag_of_the_Iron_Guard_(Legion_of_the_Archangel_Michael_or_Legionary_Movement).svg", "label": "پرچم گارد آهنین رومانی (جنبش لژیونری)"},
        "communism": {"url": "https://commons.wikimedia.org/wiki/Special:FilePath/Flag_of_PCR.svg", "source_url": "https://commons.wikimedia.org/wiki/File:Flag_of_PCR.svg", "label": "بازسازی پرچم حزب کمونیست رومانی"},
        "democracy": {"url": "https://commons.wikimedia.org/wiki/Special:FilePath/Electoral_flag_of_the_National_Peasants%27_Party,_as_reportedly_used_in_Bessarabia_in_1930.svg", "source_url": "https://commons.wikimedia.org/wiki/File:Electoral_flag_of_the_National_Peasants%27_Party,_as_reportedly_used_in_Bessarabia_in_1930.svg", "label": "پرچم حزب ملی دهقانان رومانی"},
    },
    "AT": {
        "fascism": {"url": "https://commons.wikimedia.org/wiki/Special:FilePath/Flag_of_the_Fatherland_Front_of_Austria.svg", "source_url": "https://commons.wikimedia.org/wiki/File:Flag_of_the_Fatherland_Front_of_Austria.svg", "label": "پرچم جبهه میهن‌پرستان اتریش"},
        "communism": {"url": "https://commons.wikimedia.org/wiki/Special:FilePath/Flag_of_the_Communist_Party_of_Austria_(old).svg", "source_url": "https://commons.wikimedia.org/wiki/File:Flag_of_the_Communist_Party_of_Austria_(old).svg", "label": "پرچم قدیمی حزب کمونیست اتریش"},
        "democracy": {"url": "https://commons.wikimedia.org/wiki/Special:FilePath/Flag_of_the_Social_Democratic_Party_of_Austria.svg", "source_url": "https://commons.wikimedia.org/wiki/File:Flag_of_the_Social_Democratic_Party_of_Austria.svg", "label": "پرچم حزب سوسیال‌دموکرات اتریش"},
    },
    "SE": {
        "fascism": {"url": "https://commons.wikimedia.org/wiki/Special:FilePath/Flag_of_Nationalsocialistiska_Arbetarpartiet.svg", "source_url": "https://commons.wikimedia.org/wiki/File:Flag_of_Nationalsocialistiska_Arbetarpartiet.svg", "label": "پرچم حزب کارگران ناسیونال‌سوسیالیست سوئد (از ۱۹۳۳)"},
        "communism": {"url": "https://commons.wikimedia.org/wiki/Special:FilePath/Flag_of_the_Socialist_Party_(Sweden,_1929).svg", "source_url": "https://commons.wikimedia.org/wiki/File:Flag_of_the_Socialist_Party_(Sweden,_1929).svg", "label": "پرچم حزب سوسیالیست سوئد"},
    },
    "CL": {
        "fascism": {"url": "https://commons.wikimedia.org/wiki/Special:FilePath/Flag_of_National_Socialist_Movement_of_Chile.svg", "source_url": "https://commons.wikimedia.org/wiki/File:Flag_of_National_Socialist_Movement_of_Chile.svg", "label": "پرچم جنبش ملی‌سوسیالیست شیلی (۱۹۳۲ تا ۱۹۳۸)"},
        "communism": {"url": "https://commons.wikimedia.org/wiki/Special:FilePath/Flag_of_the_Communist_Party_of_Chile.svg", "source_url": "https://commons.wikimedia.org/wiki/File:Flag_of_the_Communist_Party_of_Chile.svg", "label": "پرچم حزب کمونیست شیلی"},
        "democracy": {"url": "https://commons.wikimedia.org/wiki/Special:FilePath/Flag_of_the_Socialist_Party_of_Chile.svg", "source_url": "https://commons.wikimedia.org/wiki/File:Flag_of_the_Socialist_Party_of_Chile.svg", "label": "پرچم حزب سوسیالیست شیلی"},
    },
    "IE": {
        "fascism": {"url": "https://commons.wikimedia.org/wiki/Special:FilePath/Flag_of_the_Irish_Blueshirts.svg", "source_url": "https://commons.wikimedia.org/wiki/File:Flag_of_the_Irish_Blueshirts.svg", "label": "پرچم جنبش بلوز‌شرت‌های ایرلند در دههٔ ۱۹۳۰"},
        "communism": {"url": "https://commons.wikimedia.org/wiki/Special:FilePath/Flag_of_the_Communist_Party_of_Ireland.svg", "source_url": "https://commons.wikimedia.org/wiki/File:Flag_of_the_Communist_Party_of_Ireland.svg", "label": "پرچم حزب کمونیست ایرلند"}
    },
    "NO": {
        "fascism": {"url": "https://commons.wikimedia.org/wiki/Special:FilePath/Flag_of_Nasjonal_Samling.svg", "source_url": "https://commons.wikimedia.org/wiki/File:Flag_of_Nasjonal_Samling.svg", "label": "پرچم حزب ناسیونال سام‌لینگ نروژ (۱۹۳۳ تا ۱۹۴۵)"},
        "communism": {"url": "https://commons.wikimedia.org/wiki/Special:FilePath/Flag_of_Communist_Party_of_Norway.png", "source_url": "https://commons.wikimedia.org/wiki/File:Flag_of_Communist_Party_of_Norway.png", "label": "پرچم حزب کمونیست نروژ"}
    },
    "FI": {
        "fascism": {"url": "https://commons.wikimedia.org/wiki/Special:FilePath/IKLlippu.png", "source_url": "https://commons.wikimedia.org/wiki/File:IKLlippu.png", "label": "پرچم جنبش مردمی میهن‌پرست فنلاند (IKL"},
        "communism": {"url": "https://commons.wikimedia.org/wiki/Special:FilePath/Flag_-_Suomen_Kommunistinen_Puolue.svg", "source_url": "https://commons.wikimedia.org/wiki/File:Flag_-_Suomen_Kommunistinen_Puolue.svg", "label": "پرچم حزب کمونیست فنلاند"},
        "democracy": {"url": "https://commons.wikimedia.org/wiki/Special:FilePath/Ty%C3%B6v%C3%A4en_ja_Pienviljelij%C3%A4in_Sosialidemokraattinen_Liitto.svg", "source_url": "https://commons.wikimedia.org/wiki/File:Ty%C3%B6v%C3%A4en_ja_Pienviljelij%C3%A4in_Sosialidemokraattinen_Liitto.svg", "label": "پرچم اتحادیه سوسیال‌دموکرات کارگران و کشاورزان خرد فنلاند"},
    },
    "DK": {
        "fascism": {"url": "https://commons.wikimedia.org/wiki/Special:FilePath/DNSAP-FlagV1.svg", "source_url": "https://commons.wikimedia.org/wiki/File:DNSAP-FlagV1.svg", "label": "پرچم حزب کارگران ناسیونال‌سوسیالیست دانمارک"}
    },
    "HU": {
        "fascism": {"url": "https://commons.wikimedia.org/wiki/Special:FilePath/Flag_of_Party_of_National_Unity_Hungary.svg", "source_url": "https://commons.wikimedia.org/wiki/File:Flag_of_Party_of_National_Unity_Hungary.svg", "label": "پرچم حزب وحدت ملی مجارستان"},
        "communism": {"url": "https://commons.wikimedia.org/wiki/Special:FilePath/Flag_of_the_Hungarian_Communist_Party.svg", "source_url": "https://commons.wikimedia.org/wiki/File:Flag_of_the_Hungarian_Communist_Party.svg", "label": "پرچم حزب کمونیست مجارستان"},
        "democracy": {"url": "https://commons.wikimedia.org/wiki/Special:FilePath/Flag_of_the_Hungarian_Socialist_Party.svg", "source_url": "https://commons.wikimedia.org/wiki/File:Flag_of_the_Hungarian_Socialist_Party.svg", "label": "پرچم حزب سوسیالیست مجارستان"},
    },
    "BG": {
        "communism": {"url": "https://commons.wikimedia.org/wiki/Special:FilePath/Flag_of_Bulgarian_Communist_Party_-_%D0%91%D1%8A%D0%BB%D0%B3%D0%B0%D1%80%D1%81%D0%BA%D0%B0_%D0%9A%D0%BE%D0%BC%D1%83%D0%BD%D0%B8%D1%81%D1%82%D0%B8%D1%87%D0%B5%D1%81%D0%BA%D0%B0_%D0%9F%D0%B0%D1%80%D1%82%D0%B8%D1%8F_(%D0%91%D0%9A%D0%9F).svg", "source_url": "https://commons.wikimedia.org/wiki/File:Flag_of_Bulgarian_Communist_Party_-_%D0%91%D1%8A%D0%BB%D0%B3%D0%B0%D1%80%D1%81%D0%BA%D0%B0_%D0%9A%D0%BE%D0%BC%D1%83%D0%BD%D0%B8%D1%81%D1%82%D0%B8%D1%87%D0%B5%D1%81%D0%BA%D0%B0_%D0%9F%D0%B0%D1%80%D1%82%D0%B8%D1%8F_(%D0%91%D0%9A%D0%9F).svg", "label": "بازنمایی ویکی‌مدیا از پرچم حزب کمونیست بلغارستان"},
        "democracy": {"url": "https://commons.wikimedia.org/wiki/Special:FilePath/Flag_of_the_Bulgarian_Agrarian_People%27s_Union.png", "source_url": "https://commons.wikimedia.org/wiki/File:Flag_of_the_Bulgarian_Agrarian_People%27s_Union.png", "label": "پرچم اتحادیهٔ ملی کشاورزان بلغارستان"},
        "fascism": {"url": "https://commons.wikimedia.org/wiki/Special:FilePath/Drapeau_du_N.S.B.A.P_(Bulgarie).jpg", "source_url": "https://commons.wikimedia.org/wiki/File:Drapeau_du_N.S.B.A.P_(Bulgarie).jpg", "label": "پرچم حزب ملی‌سوسیالیست کارگران بلغارستان"},
    },
    "CZ": {
        "communism": {"url": "https://commons.wikimedia.org/wiki/Special:FilePath/Flag_of_the_KSC.svg", "source_url": "https://commons.wikimedia.org/wiki/File:Flag_of_the_KSC.svg", "label": "پرچم معاصر حزب کمونیست چکسلواکی"}
    },
    "NL": {
        "fascism": {"url": "https://commons.wikimedia.org/wiki/Special:FilePath/Flag_of_the_National_Socialist_Movement_in_the_Netherlands.svg", "source_url": "https://commons.wikimedia.org/wiki/File:Flag_of_the_National_Socialist_Movement_in_the_Netherlands.svg", "label": "پرچم جنبش ملی‌سوسیالیستی هلند (NSB"},
        "communism": {"url": "https://commons.wikimedia.org/wiki/Special:FilePath/CPN_woordmerk.png", "source_url": "https://commons.wikimedia.org/wiki/File:CPN_woordmerk.png", "label": "نشان حزب کمونیست هلند"},
        "democracy": {"url": "https://commons.wikimedia.org/wiki/Special:FilePath/Flag_of_the_Labour_Party_(Netherlands).svg", "source_url": "https://commons.wikimedia.org/wiki/File:Flag_of_the_Labour_Party_(Netherlands).svg", "label": "پرچم حزب کارگر هلند"},
    },
    "BE": {
        "fascism": {"url": "https://commons.wikimedia.org/wiki/Special:FilePath/Flag_of_Verdinaso.svg", "source_url": "https://commons.wikimedia.org/wiki/File:Flag_of_Verdinaso.svg", "label": "پرچم جنبش ملی‌گرای اقتدارگرای وردیناسو"},
        "communism": {"url": "https://commons.wikimedia.org/wiki/Special:FilePath/Communist_party_belgium_flag_(1978).png", "source_url": "https://commons.wikimedia.org/wiki/File:Communist_party_belgium_flag_(1978).png", "label": "پرچم حزب کمونیست بلژیک"},
        "democracy": {"url": "https://commons.wikimedia.org/wiki/Special:FilePath/BSP-logo.svg", "source_url": "https://commons.wikimedia.org/wiki/File:BSP-logo.svg", "label": "نشان حزب سوسیالیست بلژیک"},
    },
    "JP": {
        "communism": {"url": "https://commons.wikimedia.org/wiki/Special:FilePath/Old_Japanese_Communist_Flag.gif", "source_url": "https://commons.wikimedia.org/wiki/File:Old_Japanese_Communist_Flag.gif", "label": "پرچم قدیمی حزب کمونیست ژاپن"},
        "fascism": {"url": "https://commons.wikimedia.org/wiki/Special:FilePath/T%C5%8Dh%C5%8Dkai_Flag.svg", "source_url": "https://commons.wikimedia.org/wiki/File:T%C5%8Dh%C5%8Dkai_Flag.svg", "label": "پرچم سازمان توهوکای"},
        "democracy": {"url": "https://commons.wikimedia.org/wiki/Special:FilePath/Flag_of_the_Japan_Socialist_Party.svg", "source_url": "https://commons.wikimedia.org/wiki/File:Flag_of_the_Japan_Socialist_Party.svg", "label": "پرچم حزب سوسیالیست ژاپن"},
    },
    "IN": {
        "communism": {"url": "https://commons.wikimedia.org/wiki/Special:FilePath/Flag_of_the_Communist_Party_of_India.jpg", "source_url": "https://commons.wikimedia.org/wiki/File:Flag_of_the_Communist_Party_of_India.jpg", "label": "پرچم معاصر حزب کمونیست هند"},
        "democracy": {"url": "https://commons.wikimedia.org/wiki/Special:FilePath/Flag_of_the_Indian_National_Congress_(1931%E2%80%931971).svg", "source_url": "https://commons.wikimedia.org/wiki/File:Flag_of_the_Indian_National_Congress_(1931%E2%80%931971).svg", "label": "پرچم کنگرهٔ ملی هند (از ۱۹۳۱)"}
    },
    "ZA": {
        "fascism": {"url": "https://commons.wikimedia.org/wiki/Special:FilePath/Flag_of_the_South_African_Gentile_National_Socialist_Movement.svg", "source_url": "https://commons.wikimedia.org/wiki/File:Flag_of_the_South_African_Gentile_National_Socialist_Movement.svg", "label": "پرچم جنبش ملی‌سوسیالیست آفریقای جنوبی (گری‌شرت‌ها"},
        "democracy": {"url": "https://commons.wikimedia.org/wiki/Special:FilePath/Flag_of_the_African_National_Congress.svg", "source_url": "https://commons.wikimedia.org/wiki/File:Flag_of_the_African_National_Congress.svg", "label": "پرچم کنگرهٔ ملی آفریقا (از ۱۹۲۵"},
        "communism": {"url": "https://commons.wikimedia.org/wiki/Special:FilePath/Flag_of_the_South_African_Communist_Party.svg", "source_url": "https://commons.wikimedia.org/wiki/File:Flag_of_the_South_African_Communist_Party.svg", "label": "پرچم حزب کمونیست آفریقای جنوبی"},
    },
    "AR": {
        "fascism": {"url": "https://commons.wikimedia.org/wiki/Special:FilePath/Flag_of_Fascist_Party_of_Argentina.svg", "source_url": "https://commons.wikimedia.org/wiki/File:Flag_of_Fascist_Party_of_Argentina.svg", "label": "بازسازی پرچم حزب فاشیست آرژانتین"},
        "communism": {"url": "https://commons.wikimedia.org/wiki/Special:FilePath/Flag_of_the_Communist_Party_of_Argentina_(Extraordinary_Congress).svg", "source_url": "https://commons.wikimedia.org/wiki/File:Flag_of_the_Communist_Party_of_Argentina_(Extraordinary_Congress).svg", "label": "پرچم شاخهٔ کنگرهٔ فوق‌العادهٔ حزب کمونیست آرژانتین"},
        "democracy": {"url": "https://commons.wikimedia.org/wiki/Special:FilePath/Flag_of_Radical_Civic_Union.svg", "source_url": "https://commons.wikimedia.org/wiki/File:Flag_of_Radical_Civic_Union.svg", "label": "پرچم اتحادیه مدنی رادیکال آرژانتین"},
    },
    "CA": {
        "fascism": {"url": "https://commons.wikimedia.org/wiki/Special:FilePath/Flag_of_the_Parti_National_Social_Chr%C3%A9tien.svg", "source_url": "https://commons.wikimedia.org/wiki/File:Flag_of_the_Parti_National_Social_Chr%C3%A9tien.svg", "label": "پرچم حزب ملی‌سوسیالیست مسیحی کانادا"},
        "communism": {"url": "https://commons.wikimedia.org/wiki/Special:FilePath/Logo_del_Partido_Comunista_de_Canad%C3%A1.png", "source_url": "https://commons.wikimedia.org/wiki/File:Logo_del_Partido_Comunista_de_Canad%C3%A1.png", "label": "نشان حزب کمونیست کانادا"},
        "democracy": {"url": "https://commons.wikimedia.org/wiki/Special:FilePath/Maple_leaf_--_Liberal.svg", "source_url": "https://commons.wikimedia.org/wiki/File:Maple_leaf_--_Liberal.svg", "label": "نشان حزب لیبرال کانادا"},
    },
    "GR": {
        "fascism": {"url": "https://commons.wikimedia.org/wiki/Special:FilePath/Greek_National_Socialist_party_flag.png", "source_url": "https://commons.wikimedia.org/wiki/File:Greek_National_Socialist_party_flag.png", "label": "پرچم حزب ملی‌سوسیالیست یونان (۱۹۳۲ تا ۱۹۴۳)"},
        "communism": {"url": "https://commons.wikimedia.org/wiki/Special:FilePath/Flag_of_the_Communist_Party_of_Greece_(1940s).svg", "source_url": "https://commons.wikimedia.org/wiki/File:Flag_of_the_Communist_Party_of_Greece_(1940s).svg", "label": "پرچم حزب کمونیست یونان در دههٔ ۱۹۴۰"},
        "democracy": {"url": "https://commons.wikimedia.org/wiki/Special:FilePath/Flag_of_Freethinkers%27_Party.svg", "source_url": "https://commons.wikimedia.org/wiki/File:Flag_of_Freethinkers%27_Party.svg", "label": "پرچم حزب آزاداندیشان یونان"}
    },
    "IQ": {
        "communism": {"url": "https://commons.wikimedia.org/wiki/Special:FilePath/Flag_of_the_Iraqi_Communist_Party_(old).svg", "source_url": "https://commons.wikimedia.org/wiki/File:Flag_of_the_Iraqi_Communist_Party_(old).svg", "label": "نسخهٔ قدیمی پرچم حزب کمونیست عراق"}
    },
    "EG": {
        "fascism": {"url": "https://commons.wikimedia.org/wiki/Special:FilePath/Flag_of_the_Young_Egypt_Party.svg", "source_url": "https://commons.wikimedia.org/wiki/File:Flag_of_the_Young_Egypt_Party.svg", "label": "پرچم حزب مصر جوان"},
        "democracy": {"url": "https://commons.wikimedia.org/wiki/Special:FilePath/Wafd_Flag.svg", "source_url": "https://commons.wikimedia.org/wiki/File:Wafd_Flag.svg", "label": "پرچم حزب وفد مصر"},
        "communism": {"url": "https://commons.wikimedia.org/wiki/Special:FilePath/Egyptian_Communist_Party_logo.svg", "source_url": "https://commons.wikimedia.org/wiki/File:Egyptian_Communist_Party_logo.svg", "label": "نشان حزب کمونیست مصر"},
    },
    "AU": {
        "communism": {"url": "https://commons.wikimedia.org/wiki/Special:FilePath/A_de_facto_flag_used_by_the_CPA.svg", "source_url": "https://commons.wikimedia.org/wiki/File:A_de_facto_flag_used_by_the_CPA.svg", "label": "یکی از پرچم‌های مورد استفادهٔ حزب کمونیست استرالیا"},
        "democracy": {"url": "https://commons.wikimedia.org/wiki/Special:FilePath/Australian_Democrats_flag.svg", "source_url": "https://commons.wikimedia.org/wiki/File:Australian_Democrats_flag.svg", "label": "پرچم حزب دموکرات‌های استرالیا"},
    },
    "SK": {
        "fascism": {"url": "https://commons.wikimedia.org/wiki/Special:FilePath/Flag_of_the_Hlinka_party_(1938%E2%80%931945)_variant_1.svg", "source_url": "https://commons.wikimedia.org/wiki/File:Flag_of_the_Hlinka_party_(1938%E2%80%931945)_variant_1.svg", "label": "پرچم حزب مردم هlinka در اسلواکی (۱۹۳۸ تا ۱۹۴۵"},
        "communism": {"url": "https://commons.wikimedia.org/wiki/Special:FilePath/Flag_of_the_Communist_Party_of_Slovakia.svg", "source_url": "https://commons.wikimedia.org/wiki/File:Flag_of_the_Communist_Party_of_Slovakia.svg", "label": "پرچم حزب کمونیست اسلواکی"}
    },
    "LV": {
        "fascism": {"url": "https://commons.wikimedia.org/wiki/Special:FilePath/Perkonkrusta_karogs.svg", "source_url": "https://commons.wikimedia.org/wiki/File:Perkonkrusta_karogs.svg", "label": "پرچم سازمان ملی‌گرای پِرکُن‌کروستس لتونی"},
        "communism": {"url": "https://commons.wikimedia.org/wiki/Special:FilePath/Flag_of_the_Communist_Party_of_Latvia_(1940-41).png", "source_url": "https://commons.wikimedia.org/wiki/File:Flag_of_the_Communist_Party_of_Latvia_(1940-41).png", "label": "پرچم حزب کمونیست لتونی در ۱۹۴۰ تا ۱۹۴۱"}
    },
    "MZ": {
        "fascism": {"url": "https://commons.wikimedia.org/wiki/Special:FilePath/Flag_of_Concordia_Association.svg", "source_url": "https://commons.wikimedia.org/wiki/File:Flag_of_Concordia_Association.svg", "label": "پرچم انجمن کنکوردیا در منچوکوئو (۱۹۳۲ تا ۱۹۴۵)"}
    },
    "MN": {
        "communism": {"url": "https://commons.wikimedia.org/wiki/Special:FilePath/Mongolian_People%27s_Party_flag.svg", "source_url": "https://commons.wikimedia.org/wiki/File:Mongolian_People%27s_Party_flag.svg", "label": "پرچم رسمی کنونی حزب مردم مغولستان"},
        "democracy": {"url": "https://commons.wikimedia.org/wiki/Special:FilePath/Mongolian_Democratic_Party_Flag.svg", "source_url": "https://commons.wikimedia.org/wiki/File:Mongolian_Democratic_Party_Flag.svg", "label": "پرچم حزب دموکراتیک مغولستان"},
    },
    "VE": {
        "democracy": {"url": "https://commons.wikimedia.org/wiki/Special:FilePath/Flag_of_Partido_liberal_de_Venezuela.svg", "source_url": "https://commons.wikimedia.org/wiki/File:Flag_of_Partido_liberal_de_Venezuela.svg", "label": "پرچم حزب لیبرال ونزوئلا"},
        "fascism": {"url": "https://commons.wikimedia.org/wiki/Special:FilePath/Bandera_Partido_Conservador_de_Venezuela.svg", "source_url": "https://commons.wikimedia.org/wiki/File:Bandera_Partido_Conservador_de_Venezuela.svg", "label": "پرچم حزب محافظه‌کار ونزوئلا"},
        "communism": {"url": "https://commons.wikimedia.org/wiki/Special:FilePath/Flag_of_the_Marxist%E2%80%93Leninist_Communist_Party_of_Venezuela.svg", "source_url": "https://commons.wikimedia.org/wiki/File:Flag_of_the_Marxist%E2%80%93Leninist_Communist_Party_of_Venezuela.svg", "label": "پرچم حزب کمونیست مارکسیست لنینیست ونزوئلا"},
    },
    "HN": {
        "communism": {"url": "https://commons.wikimedia.org/wiki/Special:FilePath/Partido_comunista_de_Honduras.png", "source_url": "https://commons.wikimedia.org/wiki/File:Partido_comunista_de_Honduras.png", "label": "نشان پرچمی حزب کمونیست هندوراس"},
        "democracy": {"url": "https://commons.wikimedia.org/wiki/Special:FilePath/Liberal_Party_of_Honduras_flag.svg", "source_url": "https://commons.wikimedia.org/wiki/File:Liberal_Party_of_Honduras_flag.svg", "label": "پرچم معاصر حزب لیبرال هندوراس"}
    },
    "TR": {
        "democracy": {"url": "https://commons.wikimedia.org/wiki/Special:FilePath/Flag_of_CHF.jpg", "source_url": "https://commons.wikimedia.org/wiki/File:Flag_of_CHF.jpg", "label": "پرچم حزب جمهوری‌خواه خلق ترکیه"},
        "communism": {"url": "https://commons.wikimedia.org/wiki/Special:FilePath/Flag_of_Communist_Party_of_Turkey-Marxist%E2%80%93Leninist.svg", "source_url": "https://commons.wikimedia.org/wiki/File:Flag_of_Communist_Party_of_Turkey-Marxist%E2%80%93Leninist.svg", "label": "پرچم حزب کمونیست ترکیه مارکسیست لنینیست"},
    },
    "CO": {
        "communism": {"url": "https://commons.wikimedia.org/wiki/Special:FilePath/Bandera_del_Partido_Comunista_Colombiano.svg", "source_url": "https://commons.wikimedia.org/wiki/File:Bandera_del_Partido_Comunista_Colombiano.svg", "label": "پرچم معاصر حزب کمونیست کلمبیا"},
        "democracy": {"url": "https://commons.wikimedia.org/wiki/Special:FilePath/Bandera_del_Partido_Liberal_Colombiano.svg", "source_url": "https://commons.wikimedia.org/wiki/File:Bandera_del_Partido_Liberal_Colombiano.svg", "label": "پرچم حزب لیبرال کلمبیا"}
    },
    "CR": {
        "communism": {"url": "https://commons.wikimedia.org/wiki/Special:FilePath/Bandera_Partido_Vanguardia_Popular_Costa_Rica.svg", "source_url": "https://commons.wikimedia.org/wiki/File:Bandera_Partido_Vanguardia_Popular_Costa_Rica.svg", "label": "پرچم حزب پیشتاز خلق کاستاریکا"}
    },
    "SV": {
        "communism": {"url": "https://commons.wikimedia.org/wiki/Special:FilePath/Bandera_del_pcs.gif", "source_url": "https://commons.wikimedia.org/wiki/File:Bandera_del_pcs.gif", "label": "پرچم حزب کمونیست السالوادور"}
    },
    "GT": {
        "communism": {"url": "https://commons.wikimedia.org/wiki/Special:FilePath/Bandera_pgt.jpg", "source_url": "https://commons.wikimedia.org/wiki/File:Bandera_pgt.jpg", "label": "پرچم حزب کارگران گواتمالا"}
    },
    "UY": {
        "communism": {"url": "https://commons.wikimedia.org/wiki/Special:FilePath/Bandera_PCU.svg", "source_url": "https://commons.wikimedia.org/wiki/File:Bandera_PCU.svg", "label": "پرچم معاصر حزب کمونیست اروگوئه"},
        "democracy": {"url": "https://commons.wikimedia.org/wiki/Special:FilePath/Flag_of_Colorado_Party_(Uruguay).svg", "source_url": "https://commons.wikimedia.org/wiki/File:Flag_of_Colorado_Party_(Uruguay).svg", "label": "پرچم حزب کلرادو اروگوئه"}
    },
    "PE": {
        "communism": {"url": "https://commons.wikimedia.org/wiki/Special:FilePath/Bandera_del_Partit_Comunista_del_Per%C3%BA..png", "source_url": "https://commons.wikimedia.org/wiki/File:Bandera_del_Partit_Comunista_del_Per%C3%BA..png", "label": "نسخهٔ ویکی‌مدیا از پرچم حزب کمونیست پرو"},
        "democracy": {"url": "https://commons.wikimedia.org/wiki/Special:FilePath/Flag_of_APRA.svg", "source_url": "https://commons.wikimedia.org/wiki/File:Flag_of_APRA.svg", "label": "پرچم اتحاد انقلابی مردمی آمریکا و حزب آپریست پرو"},
    },
    "PH": {
        "communism": {"url": "https://commons.wikimedia.org/wiki/Special:FilePath/Flag_of_the_Communist_Party_of_the_Philippines.svg", "source_url": "https://commons.wikimedia.org/wiki/File:Flag_of_the_Communist_Party_of_the_Philippines.svg", "label": "پرچم حزب کمونیست فیلیپین"},
        "democracy": {"url": "https://commons.wikimedia.org/wiki/Special:FilePath/Liberal_Party_Philippines_logo_1961.png", "source_url": "https://commons.wikimedia.org/wiki/File:Liberal_Party_Philippines_logo_1961.png", "label": "نشان حزب لیبرال فیلیپین"},
    },
    "BO": {
        "fascism": {"url": "https://commons.wikimedia.org/wiki/Special:FilePath/Flag_of_FSB.png", "source_url": "https://commons.wikimedia.org/wiki/File:Flag_of_FSB.png", "label": "پرچم فالانژ سوسیالیست بولیوی"}
    },
    "LR": {
        "democracy": {"url": "https://commons.wikimedia.org/wiki/Special:FilePath/True_Whig_Party_flag.svg", "source_url": "https://commons.wikimedia.org/wiki/File:True_Whig_Party_flag.svg", "label": "پرچم حزب ویگ واقعی لیبریا"}
    },
    "YU": {
        "communism": {"url": "https://commons.wikimedia.org/wiki/Special:FilePath/Communist_Party_of_Yugoslavia_Flag_(1920%E2%80%931952).svg", "source_url": "https://commons.wikimedia.org/wiki/File:Communist_Party_of_Yugoslavia_Flag_(1920%E2%80%931952).svg", "label": "پرچم حزب کمونیست یوگسلاوی (۱۹۲۰ تا ۱۹۵۲)"},
        "fascism": {"url": "https://commons.wikimedia.org/wiki/Special:FilePath/Flag_of_the_Yugoslav_Radical_Union.svg", "source_url": "https://commons.wikimedia.org/wiki/File:Flag_of_the_Yugoslav_Radical_Union.svg", "label": "پرچم اتحادیه رادیکال یوگسلاو"},
    },
    "CP": {
        "communism": {"url": "https://commons.wikimedia.org/wiki/Special:FilePath/Flag_of_the_Chinese_Communist_Party_(Pre-1996).svg", "source_url": "https://commons.wikimedia.org/wiki/File:Flag_of_the_Chinese_Communist_Party_(Pre-1996).svg", "label": "پرچم حزب کمونیست چین"},
        "democracy": {"url": "https://commons.wikimedia.org/wiki/Special:FilePath/Flag_of_the_China_Zhi_Gong_Party.svg", "source_url": "https://commons.wikimedia.org/wiki/File:Flag_of_the_China_Zhi_Gong_Party.svg", "label": "پرچم حزب ژی‌گونگ چین"},
    },
    "NP": {
        "communism": {"url": "https://commons.wikimedia.org/wiki/Special:FilePath/Flag_of_the_Communist_Party_of_Nepal_(Unified_Marxist-Leninist).svg", "source_url": "https://commons.wikimedia.org/wiki/File:Flag_of_the_Communist_Party_of_Nepal_(Unified_Marxist-Leninist).svg", "label": "پرچم حزب کمونیست نپال (تأسیس ۱۹۹۱"},
        "democracy": {"url": "https://commons.wikimedia.org/wiki/Special:FilePath/Nepali_Congress_flag_edited.svg", "source_url": "https://commons.wikimedia.org/wiki/File:Nepali_Congress_flag_edited.svg", "label": "پرچم کنگره ملی نپال"},
    },
    "CU": {
        "communism": {"url": "https://commons.wikimedia.org/wiki/Special:FilePath/Flag_of_the_Communist_Party_of_Cuba.svg", "source_url": "https://commons.wikimedia.org/wiki/File:Flag_of_the_Communist_Party_of_Cuba.svg", "label": "پرچم حزب کمونیست کوبا (تأسیس ۱۹۶۵"}
    },
    "TU": {
        "communism": {"url": "https://commons.wikimedia.org/wiki/Special:FilePath/Flag_of_the_Tuvinian_Peoples_Revolutionary_Party.svg", "source_url": "https://commons.wikimedia.org/wiki/File:Flag_of_the_Tuvinian_Peoples_Revolutionary_Party.svg", "label": "پرچم حزب انقلابی خلق تووا"}
    },
    "CH": {
        "fascism": {"url": "https://commons.wikimedia.org/wiki/Special:FilePath/Schweiz-alt.svg", "source_url": "https://commons.wikimedia.org/wiki/File:Schweiz-alt.svg", "label": "پرچم قدیمی سوئیس که جنبش جبههٔ ملی سوئیس در دههٔ ۱۹۳۰ نیز از آن استفاده می‌کرد"},
        "communism": {"url": "https://commons.wikimedia.org/wiki/Special:FilePath/Flag_of_the_Revolutionary_Communist_Party_(Switzerland)_(French,_Italian,_Romansh).svg", "source_url": "https://commons.wikimedia.org/wiki/File:Flag_of_the_Revolutionary_Communist_Party_(Switzerland)_(French,_Italian,_Romansh).svg", "label": "پرچم حزب کمونیست انقلابی سوئیس"},
    },
    "EC": {
        "fascism": {"url": "https://commons.wikimedia.org/wiki/Special:FilePath/Flag_of_Falange_Nacional_Garciana_Ecuatoriana.svg", "source_url": "https://commons.wikimedia.org/wiki/File:Flag_of_Falange_Nacional_Garciana_Ecuatoriana.svg", "label": "پرچم فالانژ ملی گارسیا در اکوادور"}
    },
    "AL": {
        "fascism": {"url": "https://commons.wikimedia.org/wiki/Special:FilePath/Flamuri_i_Partis_Nacional-Ballkanike_Shqiptare_(1929).svg", "source_url": "https://commons.wikimedia.org/wiki/File:Flamuri_i_Partis_Nacional-Ballkanike_Shqiptare_(1929).svg", "label": "پرچم حزب ملی‌ـ‌بالکانی آلبانی (۱۹۲۹"}
    },
    "TH": {
        "communism": {"url": "https://commons.wikimedia.org/wiki/Special:FilePath/Flag_of_the_Communist_Party_of_Thailand.svg", "source_url": "https://commons.wikimedia.org/wiki/File:Flag_of_the_Communist_Party_of_Thailand.svg", "label": "پرچم حزب کمونیست تایلند"},
        "democracy": {"url": "https://commons.wikimedia.org/wiki/Special:FilePath/Flag_of_Democrat_Party_(Thailand).svg", "source_url": "https://commons.wikimedia.org/wiki/File:Flag_of_Democrat_Party_(Thailand).svg", "label": "پرچم حزب دموکرات تایلند"},
    },
    "IS": {
        "fascism": {"url": "https://commons.wikimedia.org/wiki/Special:FilePath/Flag_of_the_Nationalist_Party_(Iceland).svg", "source_url": "https://commons.wikimedia.org/wiki/File:Flag_of_the_Nationalist_Party_(Iceland).svg", "label": "پرچم یکی از گونه‌های پرچم حزب ملی‌گرای ایسلند"}
    },
    "MX": {
        "fascism": {"url": "https://commons.wikimedia.org/wiki/Special:FilePath/Bandera_de_la_Uni%C3%B3n_Nacional_Sinarquista.svg", "source_url": "https://commons.wikimedia.org/wiki/File:Bandera_de_la_Uni%C3%B3n_Nacional_Sinarquista.svg", "label": "پرچم اتحادیهٔ ملی سینارکیست مکزیک"},
        "communism": {"url": "https://commons.wikimedia.org/wiki/Special:FilePath/Emblema_PCM_Mexico.svg", "source_url": "https://commons.wikimedia.org/wiki/File:Emblema_PCM_Mexico.svg", "label": "نشان حزب کمونیست مکزیک"},
    },
    "PY": {
        "democracy": {"url": "https://commons.wikimedia.org/wiki/Special:FilePath/Bandera_Partido_Colorado_de_Paraguay.svg", "source_url": "https://commons.wikimedia.org/wiki/File:Bandera_Partido_Colorado_de_Paraguay.svg", "label": "پرچم حزب کلرادو پاراگوئه"}
    },
    "SU": {
        "fascism": {"url": "https://commons.wikimedia.org/wiki/Special:FilePath/Flag_of_Russian_Fascist_Party.svg", "source_url": "https://commons.wikimedia.org/wiki/File:Flag_of_Russian_Fascist_Party.svg", "label": "پرچم حزب فاشیست روسیه"},
        "democracy": {"url": "https://commons.wikimedia.org/wiki/Special:FilePath/Socialist-Revolutionary_Party_flag.svg", "source_url": "https://commons.wikimedia.org/wiki/File:Socialist-Revolutionary_Party_flag.svg", "label": "پرچم حزب سوسیالیست‌های انقلابی روسیه"},
        "communism": {"url": "https://commons.wikimedia.org/wiki/Special:FilePath/Flag_of_the_Russian_Soviet_Federative_Socialist_Republic_(1918%E2%80%931925).svg", "source_url": "https://commons.wikimedia.org/wiki/File:Flag_of_the_Russian_Soviet_Federative_Socialist_Republic_(1918%E2%80%931925).svg", "label": "پرچم جمهوری سوسیالیستی فدراتیو شوروی روسیه"},
    },
    "IR": {
        "fascism": {"url": "https://commons.wikimedia.org/wiki/Special:FilePath/Flag_of_SUMKA.svg", "source_url": "https://commons.wikimedia.org/wiki/File:Flag_of_SUMKA.svg", "label": "پرچم حزب سومکا، حزب سوسیالیست ملی کارگران ایران (تأسیس ۱۹۵۲"},
        "communism": {"url": "https://commons.wikimedia.org/wiki/Special:FilePath/Flag_of_Persian_Socialist_Soviet_Republic.svg", "source_url": "https://commons.wikimedia.org/wiki/File:Flag_of_Persian_Socialist_Soviet_Republic.svg", "label": "پرچم جمهوری شورایی سوسیالیستی ایران (۱۹۲۰ تا ۱۹۲۱"},
        "democracy": {"url": "https://upload.wikimedia.org/wikipedia/commons/0/04/Civil_flag_of_Iran_%281964%E2%80%931980%29.svg", "source_url": "https://commons.wikimedia.org/wiki/File:Civil_flag_of_Iran_(1964%E2%80%931980).svg", "label": "پرچم سه‌رنگ ایران"}
    },
    "EE": {
        "democracy": {"url": "https://commons.wikimedia.org/wiki/Special:FilePath/P%C3%B5llumeeste_Kogud_flag%2C_1934.svg", "source_url": "https://commons.wikimedia.org/wiki/File:P%C3%B5llumeeste_Kogud_flag%2C_1934.svg", "label": "پرچم تشکل سیاسی Põllumeeste Kogud"}
    },
    "PL": {
        "fascism": {"url": "https://commons.wikimedia.org/wiki/Special:FilePath/Green_flag_with_symbol_of_falanga.svg", "source_url": "https://commons.wikimedia.org/wiki/File:Green_flag_with_symbol_of_falanga.svg", "label": "پرچم سبز با نشان فالانگا"},
        "democracy": {"url": "https://commons.wikimedia.org/wiki/Special:FilePath/Banner_of_the_Farmer_Battalions_(Stronnictwo_Ludowe_Roch).svg", "source_url": "https://commons.wikimedia.org/wiki/File:Banner_of_the_Farmer_Battalions_(Stronnictwo_Ludowe_Roch).svg", "label": "پرچم گردان‌های دهقانی و جنبش خلق لهستان"},
    },
    "BT": {
        "communism": {"url": "https://commons.wikimedia.org/wiki/Special:FilePath/Communist_Party_of_Bhutan_Flag.svg", "source_url": "https://commons.wikimedia.org/wiki/File:Communist_Party_of_Bhutan_Flag.svg", "label": "پرچم حزب کمونیست بوتان"},
        "democracy": {"url": "https://commons.wikimedia.org/wiki/Special:FilePath/Flag_of_Druk_National_Congress.svg", "source_url": "https://commons.wikimedia.org/wiki/File:Flag_of_Druk_National_Congress.svg", "label": "پرچم کنگرهٔ ملی دروک بوتان"}
    },
    "YE": {
        "communism": {"url": "https://commons.wikimedia.org/wiki/Special:FilePath/Flag_of_the_Yemeni_Socialist_Party.svg", "source_url": "https://commons.wikimedia.org/wiki/File:Flag_of_the_Yemeni_Socialist_Party.svg", "label": "پرچم حزب سوسیالیست یمن"}
    },
    "OM": {
        "communism": {"url": "https://commons.wikimedia.org/wiki/Special:FilePath/Flag_of_the_Dhofar_Liberation_Front.svg", "source_url": "https://commons.wikimedia.org/wiki/File:Flag_of_the_Dhofar_Liberation_Front.svg", "label": "پرچم جبههٔ آزادی‌بخش ظفار (۱۹۶۵ تا ۱۹۶۸)"}
    },
    "PA": {
        "democracy": {"url": "https://commons.wikimedia.org/wiki/Special:FilePath/Partido_Revolucionario_Democr%C3%A1tico.jpg", "source_url": "https://commons.wikimedia.org/wiki/File:Partido_Revolucionario_Democr%C3%A1tico.jpg", "label": "پرچم حزب انقلابی دموکراتیک پاناما"}
    },
    "DO": {
        "democracy": {"url": "https://commons.wikimedia.org/wiki/Special:FilePath/Dominican_Liberation_Party_flag.svg", "source_url": "https://commons.wikimedia.org/wiki/File:Dominican_Liberation_Party_flag.svg", "label": "پرچم حزب آزادی‌بخش دومینیکن"}
    },
    "ET": {
        "communism": {"url": "https://commons.wikimedia.org/wiki/Special:FilePath/Flag_of_the_Ethiopian_Workers%27_Party.png", "source_url": "https://commons.wikimedia.org/wiki/File:Flag_of_the_Ethiopian_Workers%27_Party.png", "label": "پرچم حزب کارگران اتیوپی"}
    },
    "NI": {
        "democracy": {"url": "https://commons.wikimedia.org/wiki/Special:FilePath/Bandera_del_Partido_Liberal_Nacionalista_de_Nicaragua_%281912-1979%29.png", "source_url": "https://commons.wikimedia.org/wiki/File:Bandera_del_Partido_Liberal_Nacionalista_de_Nicaragua_%281912-1979%29.png", "label": "پرچم حزب لیبرال ملی نیکاراگوئه (۱۹۱۲ تا ۱۹۷۹"}
    },
    "NZ": {
        "democracy": {"url": "https://commons.wikimedia.org/wiki/Special:FilePath/First_NZ_Labour_Logo.jpg", "source_url": "https://commons.wikimedia.org/wiki/File:First_NZ_Labour_Logo.jpg", "label": "نشان تاریخی حزب کارگر نیوزیلند"},
        "communism": {"url": "https://commons.wikimedia.org/wiki/Special:FilePath/CPNZ_logo.jpg", "source_url": "https://commons.wikimedia.org/wiki/File:CPNZ_logo.jpg", "label": "نشان حزب کمونیست نیوزیلند"}
    },
    "LU": {
        "democracy": {"url": "https://commons.wikimedia.org/wiki/Special:FilePath/Logo_of_the_Luxembourg_Socialist_Workers%27_Party.svg", "source_url": "https://commons.wikimedia.org/wiki/File:Logo_of_the_Luxembourg_Socialist_Workers%27_Party.svg", "label": "نشان حزب کارگران سوسیالیست لوکزامبورگ"},
        "communism": {"url": "https://commons.wikimedia.org/wiki/Special:FilePath/Kommunistesch_Partei_Letzzebuerg_Logo.svg", "source_url": "https://commons.wikimedia.org/wiki/File:Kommunistesch_Partei_Letzzebuerg_Logo.svg", "label": "نشان حزب کمونیست لوکزامبورگ"}
    },
    "AF": {
        "communism": {"url": "https://commons.wikimedia.org/wiki/Special:FilePath/Emblem_of_the_People%27s_Democratic_Party_of_Afghanistan.svg", "source_url": "https://commons.wikimedia.org/wiki/File:Emblem_of_the_People%27s_Democratic_Party_of_Afghanistan.svg", "label": "نشان حزب دموکراتیک خلق افغانستان"},
        "democracy": {"url": "https://commons.wikimedia.org/wiki/Special:FilePath/Flag_of_the_National_Congress_of_Afghanistan.png", "source_url": "https://commons.wikimedia.org/wiki/File:Flag_of_the_National_Congress_of_Afghanistan.png", "label": "پرچم حزب کنگره ملی افغانستان"}
    },
    "LT": {
        "fascism": {"url": "https://commons.wikimedia.org/wiki/Special:FilePath/Logo_of_the_Lithuanian_Nationalist_Union.png", "source_url": "https://commons.wikimedia.org/wiki/File:Logo_of_the_Lithuanian_Nationalist_Union.png", "label": "نشان اتحادیه ملی‌گرایان لیتوانی"},
        "democracy": {"url": "https://commons.wikimedia.org/wiki/Special:FilePath/LSDP_Logo.svg", "source_url": "https://commons.wikimedia.org/wiki/File:LSDP_Logo.svg", "label": "نشان حزب سوسیال‌دموکرات لیتوانی"}
    },
    "TB": {
        "democracy": {"url": "https://commons.wikimedia.org/wiki/Special:FilePath/Flag_of_the_National_Democratic_Party_of_Tibet.svg", "source_url": "https://commons.wikimedia.org/wiki/File:Flag_of_the_National_Democratic_Party_of_Tibet.svg", "label": "پرچم حزب ملی‌دموکراتیک تبت"}
    },
    "HT": {
        "communism": {"url": "https://commons.wikimedia.org/wiki/Special:FilePath/Haitian_Communist_Party.svg", "source_url": "https://commons.wikimedia.org/wiki/File:Haitian_Communist_Party.svg", "label": "نشان حزب کمونیست هائیتی"}
    },
}
# Preserve the scenario's original national flag, then overlay any persistent
# country-level political changes saved by previous deployments.
for _code, _country in COUNTRIES.items():
    _country.setdefault("base_flag_url", _country.get("flag_url") or "")
    if _code == "DE":
        # Preserve the original Reich-era artwork in the current-country flag slot.
        # Revolution route flags remain separate in REVOLUTION_FLAG_META.
        _country["base_flag_url"] = "static/flags/DE.svg"


# Plain geographic names used when a revolution renames the state, so a new
# regime never keeps the old royal or imperial title (e.g. "شاهنشاهی ایران").
PLAIN_COUNTRY_NAMES = {
    "IR": ("ایران", "Iran"), "IN": ("هند", "India"), "PH": ("فیلیپین", "Philippines"), "SK": ("اسلواکی", "Slovakia"),
    "CP": ("چین", "China"), "CN": ("چین", "China"), "MZ": ("منچوری", "Manchuria"), "TH": ("تایلند", "Thailand"),
    "DE": ("آلمان", "Germany"), "GB": ("بریتانیا", "Britain"), "SU": ("روسیه", "Russia"), "OM": ("عمان", "Oman"),
    "US": ("آمریکا", "America"), "CH": ("سوئیس", "Switzerland"), "CA": ("کانادا", "Canada"),
}
_TITLE_PREFIXES = ("جمهوری سوسیالیستی ", "دولت ملی‌گرای ", "جمهوری دموکراتیک ", "جمهوری خلق ", "جمهوری شورایی ",
                   "شاهنشاهی ", "پادشاهی ", "امپراتوری ", "سلطنت ", "دومینیون ", "کنفدراسیون ", "جمهوری ")


def plain_country_name(code, country):
    code = str(code or "").upper()
    if code in PLAIN_COUNTRY_NAMES:
        return PLAIN_COUNTRY_NAMES[code]
    country = country or {}
    name = str(country.get("base_name_fa") or country.get("name_fa") or code)
    name = re.sub(r"\s*\([^)]*\)\s*", " ", name).strip()
    changed = True
    while changed:
        changed = False
        for prefix in _TITLE_PREFIXES:
            if name.startswith(prefix) and len(name) > len(prefix):
                name, changed = name[len(prefix):].strip(), True
    name_en = str(country.get("base_name_en") or country.get("name_en") or code)
    for prefix in ("Socialist Republic of ", "National State of ", "Democratic Republic of ", "Kingdom of ", "Empire of "):
        if name_en.startswith(prefix):
            name_en = name_en[len(prefix):]
    return name, name_en


def revolution_names(code, country, target, rule):
    plain_fa, plain_en = plain_country_name(code, country)
    english_leaders = {"communism": "Chair of the People's Council", "fascism": "Leader of the National Council", "democracy": "President"}
    name_fa = {"communism": f"جمهوری سوسیالیستی {plain_fa}", "fascism": f"دولت ملی‌گرای {plain_fa}",
               "democracy": f"جمهوری دموکراتیک {plain_fa}"}[target]
    name_en = {"communism": f"Socialist Republic of {plain_en}", "fascism": f"National State of {plain_en}",
               "democracy": f"Democratic Republic of {plain_en}"}[target]
    leader = f"{rule['leader_prefix']} {plain_fa}"
    return name_fa, name_en, leader, f"{english_leaders[target]} of {plain_en}"

for _code, _politics in load_country_politics().items():
    if _code not in COUNTRIES or not isinstance(_politics, dict):
        continue
    for _key in (
        "government_type", "ideology", "regime_type", "regime_fa", "leader",
        "leader_fa", "leader_en", "leader_title", "leader_img", "leader_url",
        "revolution_used", "revolution_path", "revolution_previous_government", "ruling_party_fa", "desc",
        "revolution_at", "party_popularity", "party_popularity_balanced_v1", "party_popularity_balanced_v2", "party_popularity_balanced_v3", "banned_parties", "banned_parties_until",
        "name_fa", "name_en", "base_name_fa", "base_name_en"
    ):
        if _key in _politics:
            COUNTRIES[_code][_key] = _politics[_key]
    if COUNTRIES[_code].get("revolution_used"):
        _government = str(COUNTRIES[_code].get("government_type", "democracy"))
        _flag_meta = REVOLUTION_FLAG_META.get(_code, {}).get(_government)
        # Keep the country's existing national flag when no documented
        # post-revolution flag is available for this country and route.
        if _flag_meta and _flag_meta.get("url"):
            COUNTRIES[_code]["flag_url"] = _flag_meta["url"]
        else:
            COUNTRIES[_code]["flag_url"] = COUNTRIES[_code].get("base_flag_url") or COUNTRIES[_code].get("flag_url") or ""

REVOLUTION_RULES = {
    "fascism": {
        "government_type": "fascism", "ideology": "fascism",
        "regime_type": "nationalist_fascist_state",
        "regime_fa": "حکومت ملی‌گرای فاشیستی",
        "party_fa": "حزب ملی‌گرا و فاشیست",
        "leader_prefix": "رهبر شورای ملی",
        "leader_title": "رهبر حزب ملی‌گرا"
    },
    "communism": {
        "government_type": "communism", "ideology": "communism",
        "regime_type": "communist_one_party_state",
        "regime_fa": "جمهوری سوسیالیستی تک‌حزبی",
        "party_fa": "حزب کمونیست",
        "leader_prefix": "رئیس شورای خلق",
        "leader_title": "دبیرکل حزب کمونیست"
    },
    "democracy": {
        "government_type": "democracy", "ideology": "democracy",
        "regime_type": "democratic_republic",
        "regime_fa": "جمهوری دموکراتیک",
        "party_fa": "حزب دموکراتیک",
        "leader_prefix": "رئیس‌جمهور",
        "leader_title": "رئیس‌جمهور"
    }
}


def _migrate_revolution_names():
    """Older revolutions kept the royal title (e.g. "جمهوری سوسیالیستی شاهنشاهی ایران")."""
    try:
        saved = load_country_politics()
    except Exception as exc:
        print(f"[revolution-name-migration] {exc}")
        return
    for code, politics in saved.items():
        country = COUNTRIES.get(code)
        target = (politics or {}).get("revolution_path")
        if not country or not politics.get("revolution_used") or target not in REVOLUTION_RULES:
            continue
        name_fa, name_en, leader, leader_en = revolution_names(code, country, target, REVOLUTION_RULES[target])
        update = {"name_fa": name_fa, "name_en": name_en, "leader": leader, "leader_fa": leader, "leader_en": leader_en}
        if all(politics.get(k) == v for k, v in update.items()):
            continue
        old_name = str(politics.get("name_fa") or "")
        politics.update(update)
        if old_name and politics.get("desc"):
            politics["desc"] = str(politics["desc"]).replace(old_name, name_fa)
        try:
            save_country_politics(code, politics)
        except Exception as exc:
            print(f"[revolution-name-migration] {code}: {exc}")
            continue
        country.update(update)
        print(f"[revolution-name-migration] {code}: {old_name} -> {name_fa}")


_migrate_revolution_names()
REVOLUTION_TRANSITIONS = {
    "monarchy": ("communism", "fascism", "democracy"),
    "fascism": ("communism", "democracy"),
    "communism": ("fascism", "democracy"),
    "democracy": ("communism", "fascism")
}
REVOLUTION_REQUIREMENTS = {"popularity": 51, "power": 100, "satisfaction": 35}
REVOLUTION_POWER_COST = 100
PARTY_CAMPAIGN_POWER = 30
PARTY_CAMPAIGN_GAIN = 6
PARTY_CAMPAIGN_COOLDOWN = 6 * 3600
PARTY_BAN_DURATION = PARTY_CAMPAIGN_COOLDOWN
FACTION_LEAVE_POWER_COST = 10
FACTION_KICK_POWER_COST = 15
PARTY_CAMPAIGN_CAP = 75


def revolution_money_cost(player):
    return max(40_000, safe_int(player.get("income_base")) * 2)


def party_campaign_money(player):
    return max(8_000, safe_int(player.get("income_base")) // 3)


def active_party_bans(code, now=None):
    """Return only unexpired party bans and persist their expiration state."""
    code = str(code or "").strip().upper()
    if code not in COUNTRIES:
        return {}
    now = int(now or time.time())
    politics = load_country_politics().get(code, {})
    raw_until = politics.get("banned_parties_until")
    if not isinstance(raw_until, dict):
        raw_until = {}
    active = {}
    for key, value in raw_until.items():
        party = str(key).strip().lower()
        until = safe_int(value)
        if party in INTELLIGENCE_IDEOLOGIES and until > now:
            active[party] = until
    normalized = dict(sorted(active.items()))
    if politics.get("banned_parties_until") != normalized or sorted(politics.get("banned_parties") or []) != sorted(active):
        politics["banned_parties"] = sorted(active)
        politics["banned_parties_until"] = normalized
        save_country_politics(code, politics)
    COUNTRIES[code]["banned_parties"] = sorted(active)
    COUNTRIES[code]["banned_parties_until"] = normalized
    return normalized


def revolution_status(player):
    code = str((player or {}).get("c") or "").upper()
    if not code or code not in COUNTRIES:
        return None
    country = COUNTRIES.get(code, {})
    current = str(country.get("government_type") or "democracy").lower()
    now = int(time.time())
    ban_until = active_party_bans(code, now)
    return {
        "current": current,
        "used": bool(country.get("revolution_used")),
        "allowed": list(REVOLUTION_TRANSITIONS.get(current, ())),
        "popularity": political_support_for(code, player),
        "banned_parties": sorted(ban_until),
        "banned_parties_until": ban_until,
        "ban_duration_seconds": PARTY_BAN_DURATION,
        "ban": {"power": 20, "money": 10000},
        "requirements": REVOLUTION_REQUIREMENTS,
        "power_cost": REVOLUTION_POWER_COST,
        "money_cost": revolution_money_cost(player),
        "campaign": {
            "power": PARTY_CAMPAIGN_POWER, "money": party_campaign_money(player),
            "gain": PARTY_CAMPAIGN_GAIN, "cap": PARTY_CAMPAIGN_CAP,
            "ready_at": safe_int((player or {}).get("party_campaign_ready_at")),
            "now": now,
        },
    }


def shift_party_popularity(values, target, gain):
    """Move `gain` percentage points to `target`, taken from the other parties in proportion to their size."""
    values = {key: max(0.0, float(values.get(key, 0))) for key in INTELLIGENCE_IDEOLOGIES}
    others = [key for key in INTELLIGENCE_IDEOLOGIES if key != target]
    pool = sum(values[key] for key in others)
    if gain > 0:
        gain = min(gain, pool)
    else:
        gain = -min(-gain, values[target])
    if not gain:
        return values
    values[target] += gain
    for key in others:
        share = (values[key] / pool) if pool else 1 / len(others)
        values[key] = max(0.0, values[key] - gain * share)
    return values


def absorb_party_bonus(player):
    """Fold national-focus party bonuses into the country's single stored popularity.

    Earlier builds only added these bonuses to the owner's own view, so the owner,
    foreign intelligence agencies and the revolution check each saw different numbers.
    """
    if not isinstance(player, dict):
        return False
    bonuses = player.get("party_popularity_bonus")
    code = str(player.get("c") or "").upper()
    if not isinstance(bonuses, dict) or not any(safe_int(v) for v in bonuses.values()):
        return False
    if code in COUNTRIES:
        values = party_popularity_for(code)
        for key in INTELLIGENCE_IDEOLOGIES:
            points = safe_int(bonuses.get(key))
            if points:
                values = shift_party_popularity(values, key, points)
        save_party_popularity(code, values)
    player["party_popularity_bonus"] = {}
    return True


def party_campaign(player, body):
    """Increase support for a political party through a domestic campaign."""
    code = str(player.get("c") or "").upper()
    target = str(body.get("target") or "").strip().lower()
    if code not in COUNTRIES or target not in INTELLIGENCE_IDEOLOGIES:
        return "حزب انتخاب‌شده معتبر نیست."
    if target in active_party_bans(code):
        return "این حزب تا پایان دورهٔ ممنوعیت امکان تقویت ندارد."
    now = int(time.time())
    ready_at = safe_int(player.get("party_campaign_ready_at"))
    if ready_at > now:
        left = ready_at - now
        return f"کمپین بعدی تا {left // 3600} ساعت و {(left % 3600) // 60} دقیقهٔ دیگر آماده می‌شود."
    values = party_popularity_for(code)
    if values[target] >= PARTY_CAMPAIGN_CAP:
        return f"محبوبیت این حزب به سقف {PARTY_CAMPAIGN_CAP}٪ کمپین داخلی رسیده است."
    money = party_campaign_money(player)
    if safe_float(player.get("power")) < PARTY_CAMPAIGN_POWER:
        return f"برای کمپین به {PARTY_CAMPAIGN_POWER} قدرت سیاسی نیاز دارید."
    if safe_int(player.get("money")) < money:
        return f"برای کمپین به {money:,} دلار نیاز دارید."
    gain = min(PARTY_CAMPAIGN_GAIN, PARTY_CAMPAIGN_CAP - values[target])
    save_party_popularity(code, shift_party_popularity(values, target, gain))
    player["power"] = safe_float(player.get("power")) - PARTY_CAMPAIGN_POWER
    player["money"] = safe_int(player.get("money")) - money
    player["party_campaign_ready_at"] = now + PARTY_CAMPAIGN_COOLDOWN
    return None



def party_ban(player, body):
    code = str(player.get("c") or "").upper()
    target = str(body.get("target") or "").strip().lower()
    if code not in COUNTRIES or target not in INTELLIGENCE_IDEOLOGIES:
        return "حزب انتخاب‌شده معتبر نیست."
    country = COUNTRIES[code]
    government = str(country.get("government_type") or "").lower()
    ideology = str(country.get("ideology") or "").lower()
    ruling = government if government in INTELLIGENCE_IDEOLOGIES else (ideology if ideology in INTELLIGENCE_IDEOLOGIES else "")
    if target == ruling:
        return "حزب حاکم را نمی‌توان با این تصمیم ممنوع کرد."
    ban_until = active_party_bans(code)
    banned = set(ban_until)
    if target in banned:
        left = max(0, ban_until.get(target, 0) - int(time.time()))
        return f"این حزب تا {left // 3600} ساعت و {(left % 3600) // 60} دقیقهٔ دیگر ممنوع است."
    power_cost, money_cost = 20, 10000
    if safe_float(player.get("power")) < power_cost or safe_int(player.get("money")) < money_cost:
        return f"برای ممنوعیت حزب به {power_cost} قدرت سیاسی و {money_cost:,} دلار نیاز دارید."
    values = party_popularity_for(code)
    removed = values.get(target, 0)
    if removed <= 0:
        return "محبوبیت این حزب در حال حاضر صفر است."
    recipients = [key for key in INTELLIGENCE_IDEOLOGIES if key != target and key not in banned]
    if not recipients:
        return "هیچ حزب مجازی برای انتقال بخشی از محبوبیت باقی نمانده است."
    # A ban suppresses public support but does not erase it: part remains as
    # underground sympathy, while the rest shifts to parties that remain legal.
    retained = max(1, round(removed * 0.5))
    reduced = max(0, removed - retained)
    banned.add(target)
    ban_until[target] = int(time.time()) + PARTY_BAN_DURATION
    country["banned_parties"] = sorted(banned)
    country["banned_parties_until"] = dict(sorted(ban_until.items()))
    politics = load_country_politics().get(code, {})
    politics["banned_parties"] = sorted(banned)
    politics["banned_parties_until"] = dict(sorted(ban_until.items()))
    save_country_politics(code, politics)
    pool = sum(values.get(key, 0) for key in recipients) or len(recipients)
    values[target] = retained
    for key in recipients:
        share = values.get(key, 0) / pool if pool else 1 / len(recipients)
        values[key] = values.get(key, 0) + reduced * share
    save_party_popularity(code, values)
    player["power"] = safe_float(player.get("power")) - power_cost
    player["money"] = safe_int(player.get("money")) - money_cost
    return None

def perform_revolution(uid, player, body):
    code = str(player.get("c") or "").strip().upper()
    country = COUNTRIES.get(code)
    target = str(body.get("target") or "").strip().lower()
    if not country or target not in REVOLUTION_RULES:
        return "مسیر انقلاب یا کشور انتخاب‌شده معتبر نیست."
    if country.get("revolution_used"):
        return "این کشور قبلاً یک‌بار انقلاب کرده است؛ امکان انقلاب دوباره وجود ندارد."
    current = str(country.get("government_type") or "democracy").lower()
    allowed = REVOLUTION_TRANSITIONS.get(current, ())
    if target not in allowed:
        return "این مسیر با ساختار سیاسی فعلی کشور سازگار نیست."
    popularity = party_popularity_for(code)
    money_cost = revolution_money_cost(player)
    checks = {
        "popularity": popularity.get(target, 0),
        "power": safe_float(player.get("power")),
        "satisfaction": safe_float(player.get("satisfaction")),
    }
    labels = {"popularity": "محبوبیت حزب انقلابی (٪)", "power": "قدرت سیاسی", "satisfaction": "رضایت عمومی (٪)"}
    missing = [
        f"{labels[key]}: حداقل {REVOLUTION_REQUIREMENTS[key]:,}"
        for key in REVOLUTION_REQUIREMENTS
        if checks[key] < REVOLUTION_REQUIREMENTS[key]
    ]
    if safe_int(player.get("money")) < money_cost:
        missing.append(f"خزانه: حداقل {money_cost:,} دلار")
    if missing:
        return "شرایط انقلاب هنوز کامل نیست: " + "، ".join(missing)

    rule = REVOLUTION_RULES[target]
    country_name = str(country.get("name_fa") or code)
    country_name_en = str(country.get("name_en") or code)
    previous = current
    player["power"] = safe_float(player.get("power")) - REVOLUTION_POWER_COST
    player["money"] = safe_int(player.get("money")) - money_cost
    player["satisfaction"] = max(0, safe_float(player.get("satisfaction")) - 10)
    # Unrest during the takeover costs part of the trained army.
    player["infantry"] = int(safe_int(player.get("infantry")) * 0.9)

    new_name_fa, new_name_en, new_leader, new_leader_en = revolution_names(code, country, target, rule)
    politics = {
        "base_name_fa": country.get("base_name_fa") or country_name,
        "base_name_en": country.get("base_name_en") or country_name_en,
        "name_fa": new_name_fa,
        "name_en": new_name_en,
        "government_type": rule["government_type"],
        "ideology": rule["ideology"],
        "regime_type": rule["regime_type"],
        "regime_fa": rule["regime_fa"],
        "leader": new_leader,
        "leader_fa": new_leader,
        "leader_en": new_leader_en,
        "leader_title": rule["leader_title"],
        "leader_img": f"/revolution-leader/{target}.svg",
        "leader_url": f"/revolution-leader/{target}.svg",
        "revolution_used": True,
        "revolution_path": target,
        "ruling_party_fa": rule["party_fa"],
        "revolution_previous_government": previous,
        "revolution_at": int(time.time())
    }
    politics["desc"] = (
        str(country.get("desc") or "").rstrip()
        + f" در جریان سیزن، انقلاب {rule['party_fa']} به پیروزی رسید؛ "
        + f"ساختار حکومت به {rule['regime_fa']} تغییر کرد و {new_leader} زمام امور را به دست گرفت."
    )
    # The old regime's cabinet and electoral mandate fall with it; a new democracy
    # starts its own election cycle from the current game year.
    player.pop("cabinet", None)
    player.pop("election", None)
    save_country_politics(code, politics)
    country.update(politics)
    _flag_meta = REVOLUTION_FLAG_META.get(code, {}).get(target)
    country["flag_url"] = (_flag_meta or {}).get("url") or ""
    print(f"[revolution] country={code} from={previous} to={target} actor={uid}")
    report_news("revolution", f"انقلاب در {country.get('name_fa') or code}",
                f"نظام {REGIME_FA.get(str(previous), previous)} برچیده شد و حکومت {REGIME_FA.get(target, target)} قدرت را به دست گرفت.", [code])
    return None



# Start the current season workflow in the waiting room on its first launch.
if kget("season_default_migrated") is None:
    kset("season", "wait")
    kset("season_default_migrated", "1")
elif kget("season") is None:
    kset("season", "wait")

ACTION_LOCK = asyncio.Lock()
_MAIN_LOOP = None


TEHRAN_TZ = ZoneInfo("Asia/Tehran")
ECONOMY_DAILY_FOOD_USE = 100
ECONOMY_TAX_AMOUNT = 35_000
ECONOMY_BANK_LIMIT = 250_000
ECONOMY_LOAN_LIMIT = 150_000
EMBASSY_MONEY_COST = 5000
EMBASSY_POWER_COST = 5


def safe_int(value, default=0):
    try:
        if isinstance(value, bool):
            return default
        return int(value)
    except (TypeError, ValueError, OverflowError):
        return default


def same_user_pair(item, first, second):
    return {safe_int(item.get("from"), -1), safe_int(item.get("to"), -1)} == {safe_int(first, -2), safe_int(second, -2)}


def embassy_endpoint_uid(value):
    """Resolve numeric Telegram IDs (including legacy numeric strings) and country codes."""
    if isinstance(value, bool):
        return 0
    if isinstance(value, (int, float)):
        return safe_int(value) if float(value).is_integer() else 0
    raw = str(value or "").strip()
    if not raw:
        return 0
    try:
        numeric = float(raw)
        if numeric.is_integer():
            return int(numeric)
    except (TypeError, ValueError, OverflowError):
        pass
    found_uid, _ = find_player_by_country(raw.upper())
    return safe_int(found_uid)


def embassy_endpoint_code(item, side):
    keys = ("from_country", "from_code", "from") if side == "from" else ("to_country", "to_code", "to")
    for key in keys:
        value = item.get(key)
        if value is None or str(value).strip() == "":
            continue
        raw = str(value).strip()
        if embassy_endpoint_uid(raw) == 0:
            return raw.upper()
    uid = embassy_endpoint_uid(item.get(side + "_uid") or item.get(side))
    player = pget(uid) if uid else None
    return str((player or {}).get("c") or "").strip().upper()


def same_embassy_pair(item, first_uid, second_uid):
    first_uid, second_uid = safe_int(first_uid), safe_int(second_uid)
    raw_from = item.get("from_uid") or item.get("from") or item.get("from_country") or item.get("from_code")
    raw_to = item.get("to_uid") or item.get("to") or item.get("to_country") or item.get("to_code")
    endpoints = {embassy_endpoint_uid(raw_from), embassy_endpoint_uid(raw_to)}
    if endpoints == {first_uid, second_uid}:
        return True
    first, second = pget(first_uid) or {}, pget(second_uid) or {}
    codes = {str(first.get("c") or "").strip().upper(), str(second.get("c") or "").strip().upper()}
    record_codes = {embassy_endpoint_code(item, "from"), embassy_endpoint_code(item, "to")}
    return bool("" not in codes and codes == record_codes)


def active_embassy(item):
    status = str(item.get("status", "")).strip().lower()
    return status in {"active", "accepted", "approved", "established", "open"}


def safe_float(value, default=0.0):
    try:
        if isinstance(value, bool):
            return default
        return float(value)
    except (TypeError, ValueError, OverflowError):
        return default


def starting_resources(code):
    """Historical starting stock scaled by the country's 1934 area, population and industry."""
    return starting_profile(str(code or "").upper())


MILITARY_CATALOG = {
    # Non-combat historical logistics and public-service units for the 1934-era setting.
    "engineering_corps": {"name": "واحد مهندسی و راه‌سازی", "category": "land", "price": 1800, "manufacturer": "نیروی بومی کشور", "year": "۱۹۳۴", "unit_label": "هر واحد", "image": "static/military/engineering.svg"},
    "opel_blitz_logistics": {"name": "کامیون تدارکاتی Opel Blitz", "category": "land", "price": 3800, "manufacturer": "آلمان", "year": "۱۹۳۷", "unit_label": "هر دستگاه", "image": "static/military/truck.svg"},
    "ju52_transport": {"name": "هواپیمای ترابری Junkers Ju 52", "category": "air", "price": 14000, "manufacturer": "آلمان", "year": "۱۹۳۲", "unit_label": "هر فروند", "image": "static/military/transport-plane.svg"},
    "dc3_transport": {"name": "هواپیمای ترابری Douglas DC-3", "category": "air", "price": 16000, "manufacturer": "ایالات متحده", "year": "۱۹۳۵", "unit_label": "هر فروند", "image": "static/military/transport-plane-us.svg"},
    "coastal_cargo": {"name": "کشتی باری ساحلی", "category": "sea", "price": 18000, "manufacturer": "بریتانیا", "year": "دههٔ ۱۹۳۰", "unit_label": "هر فروند", "image": "static/military/cargo-ship.svg"},
    "rescue_flotilla": {"name": "واحد امداد و نجات دریایی", "category": "sea", "price": 11000, "manufacturer": "بریتانیا", "year": "دههٔ ۱۹۳۰", "unit_label": "هر واحد", "image": "static/military/rescue-ship.svg"},
}

from military_forces import country_catalog, production_fields
from country_profiles import POLITICAL_POWER_CAP, daily_rates, public_profiles, starting_profile
from government import (cabinet_action, cabinet_payload, election_action, election_payload, government_effects,
                        process_election, congress_action, congress_payload, process_congress)
from crises import process_crises, crisis_respond, crisis_donate, crises_payload, CRISIS_BY_ID
from regimes import regime_action, regime_daily, regime_payload
import trade as trade_mod


def player_government(player):
    code = str((player or {}).get("c") or "").strip().upper()
    return str((COUNTRIES.get(code) or {}).get("government_type") or "")


def election_campaign_money(player):
    return int(max(5000, round(safe_int((player or {}).get("income_base")) * 0.5, -3)))


def refresh_election(player):
    """Hold a due election for a democracy. Returns True when the player changed."""
    if not player or not player.get("c") or player_government(player) != "democracy":
        return False
    before = json.dumps([player.get("election"), player.get("congress")], sort_keys=True, ensure_ascii=False)
    year = research_game_year(kget)
    code = str(player.get("c") or "").upper()
    held = process_election(player, year, safe_float)
    if held:
        report_news("election", f"انتخابات {country_name_fa(code)}: پیروزی {held.get('winner_fa')}",
                    f"{held.get('winner_fa')} از {held.get('party_fa')} در انتخابات سال {held.get('year')} پیروز شد و دولت تازه را تشکیل می‌دهد.",
                    [code], dedupe=f"election-{code}-{held.get('year')}")
    voted = process_congress(player, year, safe_float)
    if voted:
        report_news("congress", f"مجلس {country_name_fa(code)} لایحهٔ «{voted.get('name_fa')}» را {'تصویب کرد' if voted.get('passed') else 'رد کرد'}",
                    f"{voted.get('yes')} رأی موافق در برابر {voted.get('no')} رأی مخالف.", [code],
                    dedupe=f"congress-{code}-{voted.get('bill_id')}-{voted.get('at')}")
    return json.dumps([player.get("election"), player.get("congress")], sort_keys=True, ensure_ascii=False) != before


def refresh_crises(player):
    """Apply the historical disasters of the current game year. Returns True when the player changed."""
    if not player or not player.get("c"):
        return False
    before = json.dumps(player.get("crises"), sort_keys=True, ensure_ascii=False)
    new_ids = process_crises(player, research_game_year(kget), safe_float, safe_int, safe_int(player.get("income_base"))) or []
    for cid in new_ids:
        crisis = CRISIS_BY_ID.get(cid) or {}
        code = str(player.get("c") or "").upper()
        report_news("crisis", f"{crisis.get('title_fa') or 'بحران'} در {country_name_fa(code)}",
                    f"{crisis.get('place_fa') or ''} — {crisis.get('desc') or ''}".strip(" —"), [code], dedupe=f"crisis-{cid}-{code}")
    return json.dumps(player.get("crises"), sort_keys=True, ensure_ascii=False) != before
from research import (BUILDING_TECH, TECHS, TECH_BRANCHES, TECH_ITEMS, tech_items_for, advance_research, required_tech_for, research_action,
                      research_slots, researched, reset_game_clock, start_game_clock, tech_tree_payload, year_info,
                      game_year as research_game_year, sync_game_clock)
from news import news_add as _news_add, news_payload

REGIME_FA = {"democracy": "دموکراسی", "fascism": "فاشیسم", "communism": "کمونیسم", "monarchy": "پادشاهی"}


def country_name_fa(code):
    code = str(code or "").upper()
    return (COUNTRIES.get(code) or {}).get("name_fa") or code


def report_news(kind, headline, body="", codes=None, dedupe=""):
    """Print one story in the world newspaper; never breaks the calling action."""
    try:
        _news_add(kget, kset, kind, headline, body, codes, research_game_year(kget), dedupe)
    except Exception as exc:
        print(f"[news-error] {exc}")

sync_game_clock(kget, kset)


def military_catalog_for(player):
    catalog = {key: {**item, **production_fields(item)} for key, item in MILITARY_CATALOG.items()}
    code = str((player or {}).get("c") or "").strip().upper()
    if code:
        catalog.update(country_catalog(code))
    for key, item in tech_items_for(code).items():
        entry = {k: v for k, v in item.items() if k not in ("tech", "countries")}
        entry["tech_item"] = True
        entry["manufacturer"] = ""
        entry.update(production_fields(item))
        entry["requires_tech"] = item["tech"]
        catalog[key] = entry
    for key, entry in catalog.items():
        tech = entry.get("requires_tech") or required_tech_for(entry)
        entry["requires_tech"] = tech
        entry["requires_tech_name"] = TECHS[tech]["fa"] if tech in TECHS else ""
        entry["unlocked"] = researched(player, tech)
    # Equipment received through trade: usable for training, but the receiving
    # country cannot build a factory for it (no blueprints).
    inventory = (player or {}).get("military_inventory") or {}
    foreign = (player or {}).get("foreign_equipment") or {}
    for item_id, qty in inventory.items():
        if item_id in catalog or safe_int(qty) <= 0:
            continue
        origin = foreign.get(item_id) or global_item_origin(item_id)
        item = foreign_item(item_id, origin)
        if not item:
            continue
        item["foreign"] = True
        item["origin"] = origin
        item["origin_name"] = COUNTRIES.get(origin, {}).get("name_fa", origin)
        item["unlocked"] = True
        catalog[item_id] = item
    return catalog


_GLOBAL_ITEM_ORIGIN = {}


def global_item_origin(item_id):
    if not _GLOBAL_ITEM_ORIGIN:
        from military_forces import FORCES
        for code, items in FORCES.items():
            for item in items:
                _GLOBAL_ITEM_ORIGIN[item["id"]] = code
        for key, item in TECH_ITEMS.items():
            countries = item.get("countries") or []
            if countries:
                _GLOBAL_ITEM_ORIGIN.setdefault(key, countries[0])
    return _GLOBAL_ITEM_ORIGIN.get(item_id, "")


def foreign_item(item_id, origin):
    if not origin:
        return None
    item = country_catalog(origin).get(item_id)
    if item:
        return dict(item)
    tech_item = TECH_ITEMS.get(item_id)
    if tech_item:
        entry = {k: v for k, v in tech_item.items() if k not in ("tech", "countries")}
        entry["manufacturer"] = ""
        entry.update(production_fields(tech_item))
        entry["requires_tech"] = ""
        return entry
    return None


def trade_item_info(player, item_id):
    item = military_catalog_for(player).get(item_id)
    if not item:
        return None
    category = item.get("category")
    kind = "sea" if category == "sea" else "air" if category == "air" else (equipment_class(item) or "land")
    own = str((player or {}).get("c") or "").upper()
    origin = item.get("origin") or item.get("country") or ""
    if not origin and item_id not in MILITARY_CATALOG:
        origin = global_item_origin(item_id) or own
    return {"name": item.get("name") or item_id, "kind": kind, "origin": origin or "", "category": category,
            "attack": safe_int(item.get("attack")), "image": item.get("image") or ""}


def trade_context():
    return trade_mod.TradeContext(pget, pset, find_player_by_country, kget, kset, trade_item_info,
                                  resource_stock, change_resource, COUNTRIES, all_players)


def resource_stock(player, key):
    if key in ("oil", "food"):
        return safe_int(player.get(key))
    return safe_int((player.get("materials") or {}).get(key))


def change_resource(player, key, delta):
    if key in ("oil", "food"):
        player[key] = max(0, safe_int(player.get(key)) + delta)
    else:
        materials = player.setdefault("materials", {})
        materials[key] = max(0, safe_int(materials.get(key)) + delta)


def military_factory_build(player, body):
    """Production policy: equipment is no longer bought; a factory is built per item."""
    item_id = str(body.get("item_id") or "").strip()
    amount = safe_int(body.get("amount", 1))
    item = military_catalog_for(player).get(item_id)
    if not item or amount < 1:
        return "محصول یا تعداد کارخانهٔ انتخاب‌شده معتبر نیست."
    if item.get("foreign"):
        return "این تجهیزات از راه تجارت وارد شده است؛ نقشهٔ ساخت آن را ندارید و فقط می‌توانید از موجودی آن استفاده کنید."
    if not item.get("unlocked", True):
        return "برای تولید این محصول ابتدا باید فناوری «" + str(item.get("requires_tech_name") or "") + "» را در بخش پژوهش‌ها و فناوری‌ها تحقیق کنید."
    cost = safe_int(item.get("factory_cost")) * amount
    if safe_int(player.get("money")) < cost:
        return "موجودی خزانه برای ساخت این کارخانه کافی نیست."
    player["money"] = safe_int(player.get("money")) - cost
    factories = player.get("military_factories")
    if not isinstance(factories, dict):
        factories = {}
    factories[item_id] = safe_int(factories.get(item_id)) + amount
    player["military_factories"] = factories
    return None


def run_military_factories(player):
    """Run factories at full capacity when supplied, or reduced emergency capacity during resource deficits."""
    factories = player.get("military_factories")
    if not isinstance(factories, dict) or not factories:
        player["military_last_production"] = {}
        return

    catalog = military_catalog_for(player)
    inventory = player.get("military_inventory")
    if not isinstance(inventory, dict):
        inventory = {}

    # Compare daily mine output with the full-capacity demand of all factories.
    # A negative balance reduces every factory's operating efficiency instead of
    # shutting production down completely.
    daily = daily_yields(player)
    daily_supply = dict(daily.get("materials") or {})
    daily_supply["oil"] = safe_int(daily.get("oil"))
    total_need = {}
    for item_id, count in factories.items():
        item = catalog.get(item_id)
        count = safe_int(count)
        if not item or count <= 0:
            continue
        capacity = count * max(1, safe_int(item.get("factory_output"), 1))
        for resource, need in (item.get("recipe") or {}).items():
            total_need[resource] = total_need.get(resource, 0) + max(0, safe_int(need)) * capacity

    efficiency = 1.0
    for resource, demand in total_need.items():
        if demand > 0:
            supply = max(0, safe_int(daily_supply.get(resource)))
            efficiency = min(efficiency, supply / demand)

    # Keep factories running at a reduced emergency rate even when a resource's
    # daily balance is deeply negative. The 15% floor prevents a complete shutdown.
    efficiency = max(0.15, min(1.0, efficiency))

    produced_today = {}
    remainders = player.get("military_production_remainders")
    if not isinstance(remainders, dict):
        remainders = {}
    for item_id, count in factories.items():
        item = catalog.get(item_id)
        count = safe_int(count)
        if not item or count <= 0:
            continue
        wanted = count * max(1, safe_int(item.get("factory_output"), 1))
        if safe_int(player.get("sabotage_until")) > int(time.time()):
            wanted *= 0.85  # foreign sabotage: 15% less output for a day
        # Carry fractional output forward so even a single factory is genuinely
        # slowed by a deficit instead of being rounded back up to full production.
        exact_output = wanted * efficiency + max(0.0, safe_float(remainders.get(item_id)))
        possible = int(exact_output)
        remainders[item_id] = round(exact_output - possible, 6)
        if possible <= 0:
            produced_today[item_id] = 0
            continue
        recipe = item.get("recipe") or {}
        for resource, need in recipe.items():
            need = max(0, safe_int(need))
            if need > 0:
                # Consume only what is actually available; emergency production
                # may continue at reduced efficiency while stocks are depleted.
                consumed = min(resource_stock(player, resource), need * possible)
                if consumed > 0:
                    change_resource(player, resource, -consumed)
        inventory[item_id] = safe_int(inventory.get(item_id)) + possible
        produced_today[item_id] = possible

    player["military_inventory"] = inventory
    player["military_production_remainders"] = remainders
    player["military_last_production"] = produced_today


PROFILE_VERSION = 2


def clamp_power(player):
    player["power"] = round(max(0.0, min(float(POLITICAL_POWER_CAP), safe_float(player.get("power")))), 2)


def ensure_economy(player):
    if not player or not player.get("c"):
        return False
    code = str(player.get("c")).upper()
    base = starting_resources(code)
    changed = False
    defaults = {
        "money": base["money"],
        "income_base": base["income"],
        "power": base["power"],
        "infantry": base["infantry"],
        "manpower": base["manpower"],
        "oil": base["oil"],
        "food": base["food"],
        "satisfaction": safe_int(player.get("happy"), base["satisfaction"]),
        "buildings": dict(base["buildings"]),
        "vault": 0,
        "loan": 0,
        "loan_original": 0,
        "tax_date": "",
        "economy_day": datetime.now(TEHRAN_TZ).date().toordinal(),
        "statement_history": [],
        "statement_strikes": 0,
        "statement_suspended_until": 0,
        "materials": dict(base["materials"]),
        "military_factories": {},
        "military_inventory": {},
        "army_units": [],
        "army_training": [],
        "famine_days": 0,
        "unrest_days": 0,
        "elimination_reason": "",
    }
    fresh = "money" not in player
    for key, value in defaults.items():
        if key not in player:
            player[key] = value
            changed = True
    if not isinstance(player.get("buildings"), dict):
        player["buildings"] = {}
        changed = True
    if not isinstance(player.get("statement_history"), list):
        player["statement_history"] = []
        changed = True
    if not isinstance(player.get("materials"), dict):
        player["materials"] = {key: 0 for key in MATERIAL_KEYS}
        changed = True
    for key in ("military_factories", "military_inventory"):
        if not isinstance(player.get(key), dict):
            player[key] = {}
            changed = True
    for key in ("army_units", "army_training"):
        if not isinstance(player.get(key), list):
            player[key] = []
            changed = True
    for material in MATERIAL_KEYS:
        if material not in player["materials"]:
            player["materials"][material] = 0
            changed = True
    for key in ("famine_days", "unrest_days"):
        if key not in player:
            player[key] = 0
            changed = True
    # One-time migration to the area-based starting profile: existing countries
    # are topped up to (never reduced below) their historical starting stock.
    if safe_int(player.get("profile_version")) < PROFILE_VERSION:
        if not fresh:
            for key in ("money", "oil", "food", "manpower"):
                player[key] = max(safe_int(player.get(key)), safe_int(base[key]))
            player["infantry"] = max(safe_int(player.get("infantry")), safe_int(base["infantry"]))
            player["income_base"] = max(safe_int(player.get("income_base")), safe_int(base["income"]))
            for material, amount in base["materials"].items():
                player["materials"][material] = max(safe_int(player["materials"].get(material)), safe_int(amount))
            for building, amount in base["buildings"].items():
                player["buildings"][building] = max(safe_int(player["buildings"].get(building)), safe_int(amount))
            # The former auto-producing infantry factories are refunded: soldiers now
            # come from daily manpower and player-ordered training.
            old_inf = safe_int(player["military_factories"].pop("infantry_unit", 0))
            if old_inf:
                player["money"] = safe_int(player.get("money")) + old_inf * 15000
            player["military_inventory"].pop("infantry_unit", None)
        player["profile_version"] = PROFILE_VERSION
        changed = True
    previous_power = player.get("power")
    clamp_power(player)
    if previous_power != player["power"]:
        changed = True
    player["satisfaction"] = max(0.0, min(100.0, safe_float(player.get("satisfaction"), base["satisfaction"])))
    return changed


def oil_bonus_percent(buildings):
    bonus = 0
    for key, count in (buildings or {}).items():
        data = ECONOMY_BUILDINGS.get(key) or {}
        bonus += safe_int(data.get("oil_bonus")) * max(0, safe_int(count))
    return min(60, bonus)


BANK_DAILY_INTEREST = 0.003  # 0.3% per day on money kept in the bank vault


def daily_yields(player):
    """What the next midnight settlement will deliver (used by the UI)."""
    buildings = player.get("buildings") or {}
    rates = daily_rates(player.get("c"))
    out = {"money": safe_int(player.get("income_base")), "food": 0, "oil": 0, "materials": {}, "welfare": 0.0}
    oil_mult = 1 + oil_bonus_percent(buildings) / 100
    for key, count in buildings.items():
        data = ECONOMY_BUILDINGS.get(key)
        amount = max(0, safe_int(count))
        if not data or amount <= 0:
            continue
        out["money"] += safe_int(data.get("income")) * amount
        out["food"] += safe_int(data.get("food")) * amount
        out["welfare"] += float(data.get("happy", 0)) * amount
        resource = data.get("resource")
        if resource == "oil":
            out["oil"] += int(safe_int(data.get("production")) * amount * oil_mult)
        elif resource:
            out["materials"][resource] = out["materials"].get(resource, 0) + safe_int(data.get("production")) * amount
    out["political_power"] = round(rates["political_power"] + prestige_power_bonus(player.get("prestige")), 2)
    out["manpower"] = rates["manpower"]
    # Cabinet ministers and the elected government's programme (HOI4-style modifiers).
    gov = government_effects(player, player_government(player))
    out["government_effects"] = gov
    if gov["income_pct"]:
        out["money"] = int(round(out["money"] * (1 + gov["income_pct"] / 100)))
    if gov["resource_pct"]:
        mult = 1 + gov["resource_pct"] / 100
        out["oil"] = int(round(out["oil"] * mult))
        out["materials"] = {k: int(round(v * mult)) for k, v in out["materials"].items()}
    if gov["manpower_pct"]:
        out["manpower"] = int(round(out["manpower"] * (1 + gov["manpower_pct"] / 100)))
    out["political_power"] = round(out["political_power"] + gov["power_daily"], 2)
    # Same unit as the welfare buildings: +1 = one satisfaction point per day.
    out["welfare"] = round(out["welfare"] + gov["satisfaction_daily"], 2)
    out["welfare_need"] = 2 + max(0, safe_int(player.get("infantry"))) // 150000
    out["welfare_net"] = round(out["welfare"] - out["welfare_need"], 2)
    out["manpower_cap"] = rates["manpower_cap"]
    out["political_power_cap"] = POLITICAL_POWER_CAP
    return out


def next_settlement_at():
    now = datetime.now(TEHRAN_TZ)
    tomorrow = (now + timedelta(days=1)).replace(hour=0, minute=0, second=0, microsecond=0)
    return int(tomorrow.timestamp())


def apply_daily_economy(player):
    """Daily settlement, paid once per Tehran calendar day at 00:00 (Asia/Tehran)."""
    if not player or not player.get("c") or player.get("alive") is False:
        return False
    changed = ensure_economy(player)
    changed = advance_training(player) or changed
    today = datetime.now(TEHRAN_TZ).date().toordinal()
    last_day = safe_int(player.get("economy_day"), today)
    days = max(0, min(30, today - last_day))
    if days <= 0:
        return changed
    for _ in range(days):
        y = daily_yields(player)
        materials = player.setdefault("materials", {key: 0 for key in MATERIAL_KEYS})
        player["money"] = safe_int(player.get("money")) + y["money"]
        player["oil"] = safe_int(player.get("oil")) + y["oil"]
        for resource, amount in y["materials"].items():
            materials[resource] = safe_int(materials.get(resource)) + amount
        # Daily political power (max 250) and manpower reserve.
        player["power"] = safe_float(player.get("power")) + y["political_power"]
        clamp_power(player)
        player["manpower"] = min(y["manpower_cap"], safe_int(player.get("manpower")) + y["manpower"])
        # Mines have delivered today's resources; military factories now consume them.
        run_military_factories(player)
        if safe_int(player.get("buildings", {}).get("bank")) > 0:
            player["vault"] = safe_int(player.get("vault")) + int(safe_int(player.get("vault")) * BANK_DAILY_INTEREST)
        daily_food_need = 150 + max(0, safe_int(player.get("infantry"))) // 3000
        next_food = safe_int(player.get("food")) + y["food"] - daily_food_need
        if next_food < 0:
            player["food"] = 0
            player["famine_days"] = safe_int(player.get("famine_days")) + 1
            player["satisfaction"] = max(0.0, safe_float(player.get("satisfaction")) - 10)
        else:
            player["food"] = next_food
            player["famine_days"] = 0
        player["satisfaction"] = max(0.0, min(100.0, safe_float(player.get("satisfaction")) + y["welfare_net"]))
        regime_daily(player, player_government(player), y, research_game_year(kget))
        if safe_float(player.get("satisfaction")) < 20:
            player["unrest_days"] = safe_int(player.get("unrest_days")) + 1
        else:
            player["unrest_days"] = 0
        # A country enters an inactive crisis state after three consecutive
        # daily settlements with famine or severe public unrest. Player data is retained.
        if safe_int(player.get("famine_days")) >= 3:
            player["alive"] = False
            player["elimination_reason"] = "famine"
        elif safe_int(player.get("unrest_days")) >= 3:
            player["alive"] = False
            player["elimination_reason"] = "public_unrest"
        debt = safe_int(player.get("loan"))
        if debt > 0:
            interest = max(1, int(debt * 0.025))
            payment = min(safe_int(player.get("money")), interest + max(1000, int(debt * 0.1)))
            player["money"] = max(0, safe_int(player.get("money")) - payment)
            player["loan"] = max(0, debt + interest - payment)
            if player["loan"] == 0:
                player["loan_original"] = 0
        if player.get("alive") is False:
            break
    # Preserve backlog beyond the per-run safety limit for the next scheduler tick.
    # Advancing straight to today would silently discard settlements after 30+ inactive days.
    player["economy_day"] = min(today, last_day + days)
    player["last_settlement_at"] = int(time.time())
    return True


# ---- Army training: manpower + produced equipment -> battalions ----
ARMY_TEMPLATES = {
    "infantry": {
        "fa": "گردان پیاده‌نظام", "manpower": 1000, "equipment": 1, "money": 2500, "hours": 6, "base_attack": 8,
        "classes": ("small_arms",), "desc": "۱٬۰۰۰ سرباز با یک محمولهٔ سلاح سبک (تفنگ، مسلسل یا تپانچه)",
        "image": "static/military/infantry.svg",
    },
    "artillery": {
        "fa": "گردان توپخانه", "manpower": 500, "equipment": 1, "money": 4000, "hours": 8, "base_attack": 4,
        "classes": ("artillery",), "desc": "۵۰۰ توپچی با یک آتشبار توپخانه، هویتزر، خمپاره، ضدتانک یا پدافند",
        "image": "static/military/engineering.svg",
    },
    "armor": {
        "fa": "گردان زرهی", "manpower": 400, "equipment": 5, "money": 6000, "hours": 10, "base_attack": 6,
        "classes": ("armor",), "desc": "۴۰۰ خدمه با ۵ دستگاه تانک یا خودروی زرهی",
        "image": "static/military/truck.svg",
    },
}
ARMY_TRAINING_LIMIT = 10


def equipment_class(item):
    if not item or item.get("category") != "land":
        return ""
    text = " ".join(str(item.get(k) or "") for k in ("role", "name"))
    if any(k in text for k in ("توپخانه", "هویتزر", "خمپاره", "ضدتانک", "پدافند")):
        return "artillery"
    if any(k in text for k in ("تانک", "خودروی زرهی", "زرهی")):
        return "armor"
    if any(k in text for k in ("تفنگ", "مسلسل", "تپانچه")):
        return "small_arms"
    return ""


def advance_training(player):
    queue = player.get("army_training")
    if not isinstance(queue, list) or not queue:
        return False
    now = int(time.time())
    still, changed = [], False
    units = player.setdefault("army_units", [])
    for order in queue:
        if not isinstance(order, dict):
            changed = True
            continue
        if safe_int(order.get("finish_at")) <= now:
            units.append({
                "id": order.get("id"), "template": order.get("template"), "item_id": order.get("item_id"),
                "item_name": order.get("item_name"), "count": safe_int(order.get("count"), 1),
                "manpower": safe_int(order.get("manpower")), "attack": safe_int(order.get("attack")),
                "trained_at": now,
            })
            player["infantry"] = safe_int(player.get("infantry")) + safe_int(order.get("manpower"))
            changed = True
        else:
            still.append(order)
    player["army_training"] = still
    return changed


def army_train(player, body):
    template_id = str(body.get("template") or "").strip()
    template = ARMY_TEMPLATES.get(template_id)
    item_id = str(body.get("item_id") or "").strip()
    count = safe_int(body.get("count", 1))
    if not template or not 1 <= count <= ARMY_TRAINING_LIMIT:
        return "نوع یگان یا تعداد گردان معتبر نیست."
    if len(player.get("army_training") or []) >= 8:
        return "حداکثر ۸ سفارش آموزش هم‌زمان مجاز است؛ صبر کنید یکی تمام شود."
    catalog = military_catalog_for(player)
    item = catalog.get(item_id)
    if not item or equipment_class(item) not in template["classes"]:
        return "تجهیزات انتخاب‌شده برای این نوع یگان مناسب نیست."
    inventory = player.get("military_inventory") or {}
    need_equipment = template["equipment"] * count
    need_manpower = template["manpower"] * count
    need_money = template["money"] * count
    if safe_int(inventory.get(item_id)) < need_equipment:
        return f"موجودی «{item.get('name')}» کافی نیست؛ {need_equipment:,} واحد لازم است. ابتدا آن را در کارخانه تولید کنید."
    if safe_int(player.get("manpower")) < need_manpower:
        return f"نیروی انسانی کافی نیست؛ {need_manpower:,} نفر لازم است. نیروی انسانی هر روز ساعت ۰۰:۰۰ افزایش می‌یابد."
    if safe_int(player.get("money")) < need_money:
        return f"خزانه برای هزینهٔ آموزش کافی نیست؛ {need_money:,} دلار لازم است."
    inventory[item_id] = safe_int(inventory.get(item_id)) - need_equipment
    player["military_inventory"] = inventory
    player["manpower"] = safe_int(player.get("manpower")) - need_manpower
    player["money"] = safe_int(player.get("money")) - need_money
    now = int(time.time())
    attack = (template["base_attack"] + safe_int(item.get("attack")) * template["equipment"]) * count
    player.setdefault("army_training", []).append({
        "id": f"unit-{now}-{len(player.get('army_units') or []) + len(player['army_training']) + 1}",
        "template": template_id, "item_id": item_id, "item_name": item.get("name"), "count": count,
        "manpower": need_manpower, "attack": attack, "started_at": now,
        "finish_at": now + template["hours"] * 3600,
    })
    return None


def army_disband(player, body):
    unit_id = str(body.get("unit_id") or "")
    units = player.get("army_units") or []
    unit = next((u for u in units if u.get("id") == unit_id), None)
    if not unit:
        return "یگان پیدا نشد."
    units.remove(unit)
    # Soldiers return to the manpower pool; equipment goes back to storage.
    manpower = safe_int(unit.get("manpower"))
    player["infantry"] = max(0, safe_int(player.get("infantry")) - manpower)
    player["manpower"] = safe_int(player.get("manpower")) + manpower
    template = ARMY_TEMPLATES.get(unit.get("template")) or {}
    inv = player.setdefault("military_inventory", {})
    if unit.get("item_id"):
        inv[unit["item_id"]] = safe_int(inv.get(unit["item_id"])) + safe_int(template.get("equipment"), 1) * safe_int(unit.get("count"), 1)
    return None


def tax_amount(player):
    return max(10_000, safe_int(player.get("income_base")))


def economy_action(player, action, body):
    ensure_economy(player)
    if action == "economy_build":
        key = str(body.get("id", ""))
        amount = safe_int(body.get("amount", 1))
        data = ECONOMY_BUILDINGS.get(key)
        if not data or amount < 1:
            return "ساختمان یا تعداد انتخاب‌شده معتبر نیست."
        needed_tech = BUILDING_TECH.get(key)
        if needed_tech and not researched(player, needed_tech):
            return "ساخت این ساختمان نیازمند پژوهش «" + TECHS[needed_tech]["fa"] + "» است."
        owned = safe_int(player["buildings"].get(key))
        if data.get("unique") and owned:
            return "هر کشور فقط یک بانک ملی می‌تواند داشته باشد."
        cost = safe_int(data.get("cost")) * amount
        if safe_int(player.get("money")) < cost:
            return "موجودی خزانه برای این ساخت‌وساز کافی نیست."
        player["money"] -= cost
        player["buildings"][key] = owned + amount
    elif action == "economy_tax":
        today = datetime.now(TEHRAN_TZ).date().isoformat()
        if player.get("tax_date") == today:
            return "مالیات امروز قبلاً دریافت شده است."
        player["tax_date"] = today
        player["money"] = safe_int(player.get("money")) + tax_amount(player)
        player["satisfaction"] = max(0.0, safe_float(player.get("satisfaction")) - 4)
    elif action == "economy_bank":
        if safe_int(player.get("buildings", {}).get("bank")) < 1:
            return "برای استفاده از خدمات بانکی ابتدا بانک ملی بسازید."
        kind = str(body.get("kind", ""))
        amount = safe_int(body.get("amount"))
        if not 1000 <= amount <= ECONOMY_BANK_LIMIT:
            return "مبلغ باید بین ۱٬۰۰۰ تا ۲۵۰٬۰۰۰ دلار باشد."
        if kind == "deposit":
            if safe_int(player.get("money")) < amount:
                return "پول نقد کافی نیست."
            player["money"] -= amount
            player["vault"] = safe_int(player.get("vault")) + amount
        elif kind == "withdraw":
            if safe_int(player.get("vault")) < amount:
                return "موجودی سپرده کافی نیست."
            player["vault"] -= amount
            player["money"] = safe_int(player.get("money")) + amount
        elif kind == "loan":
            if safe_int(player.get("loan")) > 0:
                return "ابتدا وام فعلی را تسویه کنید."
            if amount > ECONOMY_LOAN_LIMIT:
                return f"حداکثر وام قابل دریافت {ECONOMY_LOAN_LIMIT:,}$ است."
            player["loan"] = amount
            player["loan_original"] = amount
            player["money"] = safe_int(player.get("money")) + amount
        elif kind == "repay":
            debt = safe_int(player.get("loan"))
            if debt <= 0:
                return "وام فعالی ندارید."
            payment = min(amount, debt)
            if safe_int(player.get("money")) < payment:
                return "پول نقد کافی نیست."
            player["money"] -= payment
            player["loan"] = debt - payment
            if player["loan"] == 0:
                player["loan_original"] = 0
        else:
            return "عملیات بانکی نامعتبر است."
    else:
        return "عملیات اقتصادی نامعتبر است."
    return None


def tehran_day_start(ts=None):
    moment = datetime.fromtimestamp(int(ts if ts is not None else time.time()), TEHRAN_TZ)
    midnight = moment.replace(hour=0, minute=0, second=0, microsecond=0)
    return int(midnight.timestamp())


def statement_violation(uid, player, reason, severe=False):
    player["statement_strikes"] = safe_int(player.get("statement_strikes")) + (2 if severe else 1)
    if player["statement_strikes"] >= 3:
        player["statement_suspended_until"] = tehran_day_start(int(time.time())) + 86400
        pset(uid, player)
        return "به‌دلیل تکرار تخلف، صدور بیانیه تا ساعت ۰۰:۰۰ امشب به وقت تهران غیرفعال شد."
    pset(uid, player)
    return reason + " در صورت تکرار، امکان صدور بیانیه موقتاً محدود می‌شود."


async def publish_statement(uid, user, player, body):
    ensure_economy(player)
    now = int(time.time())
    suspended = safe_int(player.get("statement_suspended_until"))
    if suspended > now:
        suspended = min(suspended, tehran_day_start(now) + 86400)
    if suspended > now:
        hours = max(1, (suspended - now + 3599) // 3600)
        return f"صدور بیانیه موقتاً غیرفعال است؛ حدود {hours} ساعت دیگر دوباره تلاش کنید."
    text = str(body.get("text", "")).strip()
    if not 5 <= len(text) <= 850:
        return "متن بیانیه باید بین ۵ تا ۸۵۰ نویسه باشد."
    image_data = str(body.get("image", "")).strip()
    image_file = None
    if image_data:
        match = re.fullmatch(r"data:(image/(?:jpeg|png|webp));base64,([A-Za-z0-9+/=]+)", image_data)
        if not match:
            return "تصویر باید از نوع JPG، PNG یا WEBP باشد."
        try:
            raw = base64.b64decode(match.group(2), validate=True)
        except Exception:
            return "فایل تصویر قابل خواندن نیست."
        if not raw or len(raw) > 4 * 1024 * 1024:
            return "حجم تصویر باید کمتر از ۴ مگابایت باشد."
        extension = {"image/jpeg": "jpg", "image/png": "png", "image/webp": "webp"}[match.group(1)]
        image_file = BufferedInputFile(raw, filename=f"statement.{extension}")

    day_start = tehran_day_start(now)
    if safe_int(player.get("statement_day")) != day_start:
        # New Tehran day (00:00 Asia/Tehran): daily quota and strikes reset.
        player["statement_day"] = day_start
        player["statement_strikes"] = 0
    history = [
        item for item in player.get("statement_history", [])
        if safe_int(item.get("time")) >= day_start
    ]
    digest = hashlib.sha256(text.casefold().encode("utf-8")).hexdigest()
    if any(item.get("hash") == digest for item in history):
        return statement_violation(uid, player, "این متن قبلاً ارسال شده است.", severe=True)
    last_time = max((safe_int(item.get("time")) for item in history), default=0)
    if last_time and now - last_time < 900:
        return statement_violation(uid, player, "بین دو بیانیه باید حداقل ۱۵ دقیقه فاصله باشد.")
    if len(history) >= 5:
        return statement_violation(uid, player, "سقف مجاز بیانیه روزانه ۵ مورد است.")
    if not bot or not ANNOUNCE_CHANNEL:
        return "ربات یا کانال اعلامی برای انتشار بیانیه تنظیم نشده است."

    country_name = COUNTRIES.get(player.get("c"), {}).get("name_fa", player.get("c"))
    caption = f"📢 بیانیه رسمی {country_name}\n\n{text}"
    try:
        if image_file:
            await bot.send_photo(ANNOUNCE_CHANNEL, photo=image_file, caption=caption)
        else:
            await bot.send_message(ANNOUNCE_CHANNEL, caption)
    except Exception as exc:
        print(f"[statement-delivery-error] {exc}")
        return "ارسال بیانیه انجام نشد؛ دسترسی ربات به کانال را بررسی کنید."
    history.append({"time": now, "hash": digest})
    report_news("statement", f"بیانیهٔ رسمی {country_name}", text[:420], [player.get("c")])
    player["statement_history"] = history
    player["statement_strikes"] = max(0, safe_int(player.get("statement_strikes")) - 1)
    pset(uid, player)
    return None



def auth(init_data):
    # Tokenless authentication is disabled everywhere except an explicitly
    # opted-in local development/test environment. Never trust a user payload
    # without Telegram's HMAC when the bot token is absent.
    if not TOKEN and not insecure_dev_auth_enabled():
        print("[auth-fail] BOT_TOKEN missing; tokenless auth is disabled")
        return None

    if not init_data:
        if TOKEN:
            print("[auth-fail] empty initData")
            return None
        return {"id": 1001, "first_name": "فرمانده آزمایشی", "username": "commander_dev"}

    # Local-only UI development fallback; never enabled on a public host.
    if not TOKEN:
        try:
            fields = dict(parse_qsl(init_data, keep_blank_values=True, max_num_fields=64))
            if "user" in fields:
                user = json.loads(fields["user"])
                return user if isinstance(user, dict) and str(user.get("id", "")).isdigit() else None
        except Exception:
            pass
        return {"id": 1001, "first_name": "فرمانده", "username": "commander"}

    try:
        fields = dict(parse_qsl(init_data, keep_blank_values=True, max_num_fields=64))
        received_hash = fields.pop("hash", "")
        if not received_hash:
            print("[auth-fail] missing hash")
            return None

        secret = hmac.new(b"WebAppData", TOKEN.encode("utf-8"), hashlib.sha256).digest()
        candidates = [fields]
        if "signature" in fields:
            candidates.append({k: v for k, v in fields.items() if k != "signature"})

        sep = chr(10)
        valid_hash = any(
            hmac.compare_digest(
                hmac.new(secret, sep.join(f"{k}={v}" for k, v in sorted(candidate.items())).encode("utf-8"), hashlib.sha256).hexdigest(),
                received_hash,
            )
            for candidate in candidates
        )

        if not valid_hash:
            print(f"[auth-fail] hash mismatch; fields={sorted(fields)}")
            return None

        # Reject stale or implausibly future Telegram initData even with a valid HMAC.
        try:
            auth_timestamp = int(fields.get("auth_date", ""))
        except (TypeError, ValueError):
            return None
        current_timestamp = int(time.time())
        if auth_timestamp <= 0 or auth_timestamp > current_timestamp + 60:
            return None
        if current_timestamp - auth_timestamp > 24 * 60 * 60:
            return None

        if "user" not in fields:
            print("[auth-fail] missing user identity")
            return None

        user = json.loads(fields["user"])
        if not isinstance(user, dict) or not str(user.get("id", "")).isdigit():
            print("[auth-fail] invalid user identity")
            return None
        return user
    except Exception as exc:
        print("[auth-error]", exc)
        return None


# Telegram membership lookups are slow during API outages. Cache successful
# checks so the 15-30 second Mini App refresh does not call Telegram every time.
_MEMBERSHIP_CACHE = {}
_MEMBERSHIP_CACHE_TTL = 180
_MEMBERSHIP_CHECK_TIMEOUT = 4


async def check_user_membership(uid: int, force: bool = False):
    # Local tokenless development is allowed; production fails closed.
    if not bot:
        return (not TOKEN), ([] if not TOKEN else REQUIRED_CHANNELS)
    if is_admin(uid):
        return True, []

    now = time.monotonic()
    cached = _MEMBERSHIP_CACHE.get(int(uid))
    if not force and cached and now - cached[0] < _MEMBERSHIP_CACHE_TTL:
        return cached[1], list(cached[2])

    async def check_channel(ch):
        try:
            member = await asyncio.wait_for(
                bot.get_chat_member(chat_id=f"@{ch['username']}", user_id=uid),
                timeout=_MEMBERSHIP_CHECK_TIMEOUT,
            )
            status = getattr(member, "status", "")
            is_member_flag = getattr(member, "is_member", True)
            is_member = status in ("creator", "administrator", "member") or (
                status == "restricted" and is_member_flag
            )
            return ch, is_member, None
        except Exception as exc:
            return ch, False, exc

    # Check both required channels concurrently instead of waiting for each
    # Telegram request in sequence.
    results = await asyncio.gather(
        *(check_channel(ch) for ch in REQUIRED_CHANNELS)
    )
    missing = []
    failed = []
    for ch, is_member, error in results:
        if error is not None:
            failed.append(ch)
            print(f"[membership-check] @{ch['username']} for {uid}: {type(error).__name__}: {error}")
        elif not is_member:
            missing.append(ch)

    if failed:
        # Keep the last known decision during a Telegram outage so existing
        # players are not locked out by a temporary Bot API timeout.
        if cached:
            return cached[1], list(cached[2])
        # Telegram signed initData has already authenticated this user. If the
        # Bot API itself is unreachable, temporarily keep the Mini App usable
        # rather than treating a network outage as proof that the user is absent.
        print(f"[membership-check-unavailable] uid={uid}; temporary access while Telegram API is unreachable")
        _MEMBERSHIP_CACHE[int(uid)] = (time.monotonic(), True, [])
        return True, []

    is_member = not missing
    _MEMBERSHIP_CACHE[int(uid)] = (time.monotonic(), is_member, list(missing))
    return is_member, missing



def load_diplomacy():
    try:
        value = json.loads(kget("diplomacy_state", "{}") or "{}")
        return value if isinstance(value, dict) else {}
    except (ValueError, TypeError):
        return {}


def save_diplomacy(value):
    kset("diplomacy_state", json.dumps(value, ensure_ascii=False))


def persist_diplomacy_transaction(player_updates, diplomacy_state):
    """Persist all affected player snapshots and diplomacy state in one commit."""
    if not isinstance(player_updates, dict) or not isinstance(diplomacy_state, dict):
        raise ValueError("Player updates and diplomacy state must be dictionaries.")
    with atomic():
        for player_uid in sorted(player_updates, key=int):
            pset(int(player_uid), player_updates[player_uid])
        save_diplomacy(diplomacy_state)


FACTION_LEADERS_1934 = {"axis": "DE", "allies": "GB", "comintern": "SU"}
FACTION_GOVERNMENT_RULES = {"any", "fascism", "communism", "monarchy", "democracy"}
FACTION_GOVERNMENT_LABELS = {
    "any": "فرقی ندارد", "fascism": "فاشیسم", "communism": "کمونیسم",
    "monarchy": "پادشاهی", "democracy": "دموکراسی"
}


def load_faction_system():
    try:
        state = json.loads(kget("faction_system", "{}") or "{}")
    except (ValueError, TypeError):
        state = {}
    if not isinstance(state, dict) or not isinstance(state.get("factions"), dict):
        state = {"version": 2, "factions": {}}
    groups = state.setdefault("factions", {})
    changed = False
    if safe_int(state.get("version")) < 2:
        for group in groups.values():
            if isinstance(group, dict):
                group["member_codes"] = []
        state["version"] = 2
        changed = True
    for faction_id, meta in FACTIONS.items():
        if faction_id == "neutral":
            continue
        if faction_id not in groups:
            leader_code = FACTION_LEADERS_1934.get(faction_id, "")
            historical_rule = str(COUNTRIES.get(leader_code, {}).get("government_type") or "any").lower()
            if historical_rule not in FACTION_GOVERNMENT_RULES:
                historical_rule = "any"
            rules = ["democracy", "monarchy"] if faction_id == "allies" else ([historical_rule] if historical_rule != "any" else ["any"])
            groups[faction_id] = {"id": faction_id, "name": meta.get("fa", faction_id), "leader_code": leader_code,
                "member_codes": [], "government_rules": rules, "government_rule": rules[0] if len(rules) == 1 else "multiple",
                "rule_source": "historical_1934", "requests": []}
            changed = True
        else:
            group = groups[faction_id]
            group.setdefault("id", faction_id)
            group.setdefault("name", meta.get("fa", faction_id))
            group.setdefault("leader_code", FACTION_LEADERS_1934.get(faction_id, ""))
            group.setdefault("member_codes", [])
            group.setdefault("left_codes", [])
            group.setdefault("requests", [])
            if not isinstance(group["left_codes"], list):
                group["left_codes"] = []
                changed = True
            if not isinstance(group["member_codes"], list):
                group["member_codes"] = []
                changed = True
            if not isinstance(group["requests"], list):
                group["requests"] = []
                changed = True
            rules = group.get("government_rules")
            if not isinstance(rules, list) or not rules:
                old_rule = str(group.get("government_rule") or "any").lower()
                rules = ["democracy", "monarchy"] if faction_id == "allies" and group.get("rule_source") == "historical_1934" else ([old_rule] if old_rule in FACTION_GOVERNMENT_RULES else ["any"])
                group["government_rules"] = rules
                changed = True
            rules = [str(rule).lower() for rule in group["government_rules"] if str(rule).lower() in FACTION_GOVERNMENT_RULES]
            if not rules or "any" in rules:
                rules = ["any"]
            if rules != group.get("government_rules"):
                group["government_rules"] = rules
                changed = True
            group["government_rule"] = rules[0] if len(rules) == 1 else "multiple"
    state["version"] = 2
    if changed or not kget("faction_system"):
        save_faction_system(state)
    return state


def save_faction_system(state):
    kset("faction_system", json.dumps(state, ensure_ascii=False))


def faction_action(uid, player, action, body):
    code = str((player or {}).get("c") or "").strip().upper()
    if not code or code not in COUNTRIES:
        return "کشور فعالی برای مدیریت جناح ثبت نشده است."
    state = load_faction_system()
    groups = state.get("factions", {})
    now = int(time.time())

    if action == "faction_request":
        faction_id = str(body.get("faction_id") or "").strip().lower()
        group = groups.get(faction_id)
        if not group:
            return "جناح انتخاب‌شده معتبر نیست."
        if any(code in g.get("member_codes", []) for g in groups.values()):
            return "کشور شما هم‌اکنون عضو یک جناح است."
        if any(req.get("country_code") == code and req.get("status") == "pending" for g in groups.values() for req in g.get("requests", [])):
            return "درخواست عضویت شما در یک جناح دیگر هنوز بررسی نشده است."
        government = str(COUNTRIES.get(code, {}).get("government_type") or "democracy").lower()
        rules = group.get("government_rules") or [group.get("government_rule") or "any"]
        if "any" not in rules and government not in rules:
            labels = "، ".join(FACTION_GOVERNMENT_LABELS.get(rule, rule) for rule in rules)
            return f"شرط عضویت یکی از این سیاست‌هاست: {labels}؛ نوع حکومت کشور شما مطابقت ندارد."
        if not str(group.get("leader_code") or "").upper() and not group.get("member_codes"):
            group["leader_code"] = code
            group.setdefault("member_codes", []).append(code)
            save_faction_system(state)
            return None
        group.setdefault("requests", []).append({"id": f"{uid}-{now}", "uid": int(uid), "country_code": code, "status": "pending", "created_at": now})
        group["requests"] = group["requests"][-50:]
        save_faction_system(state)
        return None

    faction_id = str(body.get("faction_id") or "").strip().lower()
    group = groups.get(faction_id)
    if not group:
        return "جناح انتخاب‌شده معتبر نیست."

    if action == "faction_leave":
        current = next(((fid, item) for fid, item in groups.items() if code in item.get("member_codes", [])), None)
        if not current:
            current = next(((fid, item) for fid, item in groups.items()
                if str(COUNTRIES.get(code, {}).get("faction") or "neutral").lower() == fid
                and code not in {str(x).upper() for x in item.get("left_codes", [])}), None)
        if not current:
            return "کشور شما عضو هیچ جناحی نیست."
        faction_id, group = current
        group["member_codes"] = [member for member in group.get("member_codes", []) if str(member).upper() != code]
        if safe_float(player.get("power")) < FACTION_LEAVE_POWER_COST:
            return f"برای خروج از جناح به {FACTION_LEAVE_POWER_COST} قدرت سیاسی نیاز دارید."
        player["power"] = safe_float(player.get("power")) - FACTION_LEAVE_POWER_COST
        # Persist an explicit opt-out so historical starting alignment does not
        # silently add the country back on the next state refresh.
        group.setdefault("left_codes", [])
        if code not in group["left_codes"]:
            group["left_codes"].append(code)
        if code == str(group.get("leader_code") or "").upper():
            group["leader_code"] = next((member for member in group["member_codes"] if find_player_by_country(member)[1]), "")
        save_faction_system(state)
        report_news("faction", f"{country_name_fa(code)} از جناح {group.get('name') or FACTIONS.get(faction_id, {}).get('fa') or faction_id} خارج شد",
                    "سفارت‌های خودکار این کشور با اعضای جناح بسته شد.", [code])
        return None

    if code != str(group.get("leader_code") or "").upper():
        return "فقط رهبر جناح می‌تواند قوانین، درخواست‌ها یا اعضای آن را مدیریت کند."

    if action == "faction_rules":
        rules = body.get("government_rules")
        if not isinstance(rules, list):
            rules = [body.get("government_rule") or "any"]
        rules = list(dict.fromkeys(str(rule).strip().lower() for rule in rules))
        if not rules or any(rule not in FACTION_GOVERNMENT_RULES for rule in rules):
            return "حداقل یک سیاست معتبر انتخاب کنید."
        if "any" in rules and len(rules) > 1:
            return "گزینه «فرقی ندارد» باید به‌تنهایی انتخاب شود."
        group["government_rules"] = rules
        group["government_rule"] = rules[0] if len(rules) == 1 else "multiple"
        group["rule_source"] = "leader"
        group["rules_updated_at"] = now
        save_faction_system(state)
        return None

    if action == "faction_kick":
        target_code = str(body.get("target_code") or "").strip().upper()
        if not target_code or target_code == code or target_code not in group.get("member_codes", []):
            return "عضو انتخاب‌شده معتبر نیست یا امکان اخراج رهبر وجود ندارد."
        if safe_float(player.get("power")) < FACTION_KICK_POWER_COST:
            return f"برای اخراج عضو به {FACTION_KICK_POWER_COST} قدرت سیاسی نیاز دارید."
        player["power"] = safe_float(player.get("power")) - FACTION_KICK_POWER_COST
        group["member_codes"] = [member for member in group.get("member_codes", []) if member != target_code]
        group["requests"] = [req for req in group.get("requests", []) if str(req.get("country_code") or "").upper() != target_code or req.get("status") != "pending"]
        save_faction_system(state)
        return None

    if action == "faction_respond":
        request_id = str(body.get("request_id") or "")
        decision = str(body.get("decision") or "").lower()
        request = next((item for item in group.get("requests", []) if str(item.get("id")) == request_id and item.get("status") == "pending"), None)
        if not request or decision not in ("accept", "decline"):
            return "درخواست عضویت معتبر نیست یا قبلاً بررسی شده است."
        applicant_code = str(request.get("country_code") or "").upper()
        applicant_uid = safe_int(request.get("uid"))
        applicant = pget(applicant_uid) if applicant_uid else None
        if decision == "accept":
            if not applicant or str(applicant.get("c") or "").upper() != applicant_code or applicant.get("alive", True) is False:
                request["status"] = "invalid"
                request["responded_at"] = now
                save_faction_system(state)
                return "کشور درخواست‌دهنده دیگر فعال نیست؛ درخواست بسته شد."
            if any(applicant_code in g.get("member_codes", []) for g in groups.values()):
                return "کشور درخواست‌دهنده هم‌اکنون عضو یک جناح است."
            applicant_government = str(COUNTRIES.get(applicant_code, {}).get("government_type") or "democracy").lower()
            rules = group.get("government_rules") or [group.get("government_rule") or "any"]
            if "any" not in rules and applicant_government not in rules:
                return "نوع حکومت کشور درخواست‌دهنده دیگر با قوانین عضویت جناح مطابقت ندارد."
            group.setdefault("member_codes", []).append(applicant_code)
            request["status"] = "accepted"
            report_news("faction", f"{country_name_fa(applicant_code)} به جناح {group.get('name') or FACTIONS.get(group.get('id'), {}).get('fa') or ''} پیوست",
                        f"درخواست عضویت با موافقت رهبر جناح، {country_name_fa(code)}، پذیرفته شد.", [applicant_code, code])
        else:
            request["status"] = "declined"
        request["responded_at"] = now
        save_faction_system(state)
        return None
    return "عملیات جناح معتبر نیست."


def faction_state_for(uid, player, players=None):
    state = load_faction_system()
    players = players if players is not None else all_players()
    active_by_code = {str(p.get("c") or "").upper(): (p_uid, p) for p_uid, p in players
                      if p and p.get("c") and p.get("alive", True) is not False}
    current_code = str((player or {}).get("c") or "").upper()
    # all_players() can be a stale snapshot during a country selection or join
    # request. Refresh each persisted faction member by country and prefer the
    # current request's freshly loaded player record.
    if current_code and player and player.get("alive", True) is not False:
        active_by_code[current_code] = (uid, player)
    for group in state.get("factions", {}).values():
        for member in group.get("member_codes", []):
            member_code = str(member or "").strip().upper()
            if not member_code:
                continue
            member_uid, member_player = find_player_by_country(member_code)
            if member_player and member_player.get("alive", True) is not False:
                active_by_code[member_code] = (member_uid, member_player)
            else:
                active_by_code.pop(member_code, None)
    if current_code and player and player.get("alive", True) is not False:
        active_by_code[current_code] = (uid, player)
    member_to_faction = {}
    groups_out = []
    my_pending = None
    changed = False

    # Historical scenario alignment is a default membership for active player
    # countries, not a persisted application. This keeps the original faction
    # visible without blocking the normal leave/join workflow. Explicit membership
    # in another faction always takes priority.
    existing_assignments = {}
    for existing_id, existing_group in state.get("factions", {}).items():
        for existing_member in existing_group.get("member_codes", []):
            existing_code = str(existing_member or "").strip().upper()
            if existing_code in active_by_code:
                existing_assignments[existing_code] = existing_id

    for faction_id, group in state.get("factions", {}).items():
        group.setdefault("left_codes", [])
        if not isinstance(group.get("left_codes"), list):
            group["left_codes"] = []
            changed = True
        left_codes = {str(item or "").strip().upper() for item in group.get("left_codes", [])}
        explicit_members = [str(member).upper() for member in group.get("member_codes", [])
                            if str(member).upper() in active_by_code]
        historical_members = [
            active_code for active_code in active_by_code
            if str(COUNTRIES.get(active_code, {}).get("faction") or "neutral").lower() == faction_id
            and active_code not in left_codes
            and existing_assignments.get(active_code) in (None, faction_id)
        ]
        clean_members = list(dict.fromkeys(explicit_members + historical_members))
        leader_code = str(group.get("leader_code") or "").upper()
        if leader_code and leader_code in active_by_code:
            # The leader's country always heads the member list.
            clean_members = [leader_code] + [m for m in clean_members if m != leader_code]
        if clean_members != group.get("member_codes", []):
            group["member_codes"] = clean_members
            changed = True
        for member_code in clean_members:
            member_to_faction[member_code] = faction_id
        leader_player = active_by_code.get(leader_code)
        leader_country = COUNTRIES.get(leader_code, {})
        members = []
        for member_code in clean_members:
            country = COUNTRIES.get(member_code)
            if not country:
                continue
            active_player = active_by_code[member_code][1]
            members.append({"code": member_code, "name_fa": country.get("name_fa", member_code),
                "flag_url": country.get("flag_url", ""), "government_type": country.get("government_type", "democracy"),
                "regime_fa": country.get("regime_fa", ""), "ruler": active_player.get("name") or active_player.get("username") or country.get("leader_fa", "فرمانروا"),
                "is_active": True, "is_leader": member_code == leader_code})
        requests = []
        can_manage = current_code == leader_code and bool(leader_player)
        if can_manage:
            for request in group.get("requests", []):
                if request.get("status") != "pending":
                    continue
                request_uid = safe_int(request.get("uid"))
                applicant = pget(request_uid) if request_uid else {}
                applicant_country = COUNTRIES.get(str(request.get("country_code") or "").upper(), {})
                if not applicant or applicant.get("alive", True) is False:
                    continue
                requests.append({"id": str(request.get("id") or ""), "country_code": str(request.get("country_code") or "").upper(),
                    "name_fa": applicant_country.get("name_fa", request.get("country_code", "")), "flag_url": applicant_country.get("flag_url", ""),
                    "government_type": applicant_country.get("government_type", "democracy"), "regime_fa": applicant_country.get("regime_fa", ""),
                    "ruler": applicant.get("name") or applicant.get("username") or "فرمانروا", "created_at": safe_int(request.get("created_at"))})
        for request in group.get("requests", []):
            if request.get("status") == "pending" and str(request.get("country_code") or "").upper() == current_code:
                my_pending = {"faction_id": faction_id, "request_id": str(request.get("id") or "")}
        rules = group.get("government_rules") or [group.get("government_rule") or "any"]
        rule_labels = [FACTION_GOVERNMENT_LABELS.get(rule, rule) for rule in rules]
        meta = FACTIONS.get(faction_id, {})
        groups_out.append({"id": faction_id, "name": group.get("name") or meta.get("fa", faction_id),
            "badge_url": meta.get("badge_url", "static/badges/no-faction.svg"), "color": meta.get("color", "#94a3b8"),
            "leader_code": leader_code, "leader_name": leader_country.get("name_fa", leader_code or "بدون رهبر"),
            "leader_flag_url": leader_country.get("flag_url", ""),
            "leader_ruler": (leader_player[1].get("name") or leader_player[1].get("username")) if leader_player else "",
            "leader_active": bool(leader_player), "government_rules": rules,
            "government_rule": rules[0] if len(rules) == 1 else "multiple",
            "government_rule_label": "، ".join(rule_labels) if "any" not in rules else "فرقی ندارد",
            "rule_source": group.get("rule_source", "leader"), "members": members, "member_count": len(members),
            "requests": requests, "can_manage": can_manage})
    if changed:
        save_faction_system(state)
    my_faction_id = member_to_faction.get(current_code)
    current_government = str(COUNTRIES.get(current_code, {}).get("government_type") or "democracy").lower()
    return {"groups": groups_out, "my_faction_id": my_faction_id, "my_pending_request": my_pending,
        "my_government_type": current_government,
        "can_apply": bool(current_code and current_code not in member_to_faction and (player or {}).get("alive", True) is not False)}


def diplomacy_state_for(uid):
    state = load_diplomacy()
    incoming, outgoing, relations, pacts_incoming, pacts_outgoing, money_incoming, money_outgoing = [], [], [], [], [], [], []
    current_uid = safe_int(uid)
    current_player = pget(current_uid) or {}
    current_code = str(current_player.get("c") or "").strip().upper()
    now = int(time.time())
    changed = False
    for item in state.get("embassies", []):
        from_raw = item.get("from_uid") or item.get("from") or item.get("from_country") or item.get("from_code")
        to_raw = item.get("to_uid") or item.get("to") or item.get("to_country") or item.get("to_code")
        from_uid, to_uid = embassy_endpoint_uid(from_raw), embassy_endpoint_uid(to_raw)
        from_code, to_code = embassy_endpoint_code(item, "from"), embassy_endpoint_code(item, "to")
        status = str(item.get("status", "")).strip().lower()
        is_from = from_uid == current_uid or (current_code and from_code == current_code)
        is_to = to_uid == current_uid or (current_code and to_code == current_code)
        if is_to and status == "pending":
            sender = pget(from_uid) or {}
            incoming.append({**item, "from": from_uid, "to": current_uid,
                "from_country": str(sender.get("c") or from_code).upper()})
        elif is_from and status == "pending":
            receiver = pget(to_uid) or {}
            outgoing.append({**item, "from": current_uid, "to": to_uid,
                "to_country": str(receiver.get("c") or to_code).upper()})
        elif (is_from or is_to) and active_embassy(item):
            other_uid = to_uid if is_from else from_uid
            other_code = to_code if is_from else from_code
            other = pget(other_uid) or {}
            other_code = str(other.get("c") or other_code or "").strip().upper()
            if item.get("pact_until") and safe_int(item.get("pact_until")) <= now:
                item.pop("pact_until", None)
                item.pop("pact_years", None)
                changed = True
            relations.append({"uid": other_uid, "country": other_code,
                "name": other.get("name") or other.get("username") or "فرمانروا",
                "pact_until": item.get("pact_until", 0), "pact_years": item.get("pact_years", 0),
                "auto_faction": item.get("auto_faction") or ""})
    for proposal in state.get("pacts", []):
        other_uid = safe_int(proposal.get("from")) if safe_int(proposal.get("to")) == safe_int(uid) else safe_int(proposal.get("to"))
        other = pget(other_uid) or {}
        if safe_int(proposal.get("to")) == safe_int(uid) and proposal.get("status") == "pending":
            pacts_incoming.append({**proposal, "from_country": other.get("c", "")})
        elif safe_int(proposal.get("from")) == safe_int(uid) and proposal.get("status") == "pending":
            pacts_outgoing.append({**proposal, "to_country": other.get("c", "")})
    for transfer in state.get("money_transfers", []):
        other_uid = safe_int(transfer.get("from")) if safe_int(transfer.get("to")) == safe_int(uid) else safe_int(transfer.get("to"))
        other = pget(other_uid) or {}
        if safe_int(transfer.get("to")) == safe_int(uid) and transfer.get("status") == "pending":
            money_incoming.append({**transfer, "from_country": other.get("c", "")})
        elif safe_int(transfer.get("from")) == safe_int(uid) and transfer.get("status") == "pending":
            money_outgoing.append({**transfer, "to_country": other.get("c", "")})
    if changed:
        save_diplomacy(state)
    return {"incoming": incoming, "outgoing": outgoing, "relations": relations,
        "pacts_incoming": pacts_incoming, "pacts_outgoing": pacts_outgoing,
        "money_incoming": money_incoming, "money_outgoing": money_outgoing,
        "war_open": kget("diplomacy_war_open", "0") == "1"}



INTELLIGENCE_ESTABLISH_COST = 25_000
INTELLIGENCE_UPGRADE_COSTS = {2: 15_000, 3: 25_000, 4: 40_000, 5: 60_000, 6: 85_000, 7: 115_000, 8: 150_000, 9: 190_000, 10: 240_000}
INTELLIGENCE_IDEOLOGIES = {"democracy", "fascism", "communism"}
INTELLIGENCE_DETENTION_SECONDS = 48 * 3600
INFLUENCE_RATE_PER_SPY = 2   # percentage points per spy per hour
INFLUENCE_CAP = 75           # a foreign network cannot push a party above this
INTELLIGENCE_OPERATIONS = {
    "protest": {"cost": 4_000, "duration": 1800},
    "counterintel": {"cost": 6_000, "duration": 3600},
    "influence": {"cost": 10_000},
    "sources": {"cost": 7_000, "duration": 1800},
    "sabotage": {"cost": 12_000, "duration": 2700},
    "spy_hunt": {"cost": 8_000, "duration": 1800},
}
COUNTERINTEL_ALERT_SECONDS = 24 * 3600   # a finished counter-intelligence sweep keeps +15 security for a day
COUNTERINTEL_ALERT_BONUS = 15


def intel_effective_security(target, now=None):
    """Counter-intelligence actually faced by foreign spies: the security index,
    a temporary alert bonus after a sweep, and +1 per agency level above 1."""
    if not isinstance(target, dict):
        return 0
    now = now or int(time.time())
    intel = target.get("intelligence") if isinstance(target.get("intelligence"), dict) else {}
    security = max(0, min(100, safe_int(intel.get("security_index"))))
    if safe_int(intel.get("counterintel_until")) > now:
        security += COUNTERINTEL_ALERT_BONUS
    if target.get("intelligence_agency_established"):
        security += max(0, min(10, safe_int(intel.get("level"), 1)) - 1)
    return max(0, min(100, security))


def counterintel_influence_factor(security):
    """Share of the planned political influence that gets through the target's counter-intelligence."""
    return round(max(0.25, 1 - max(0, min(100, safe_int(security))) / 130), 2)


def counterintel_band(security):
    security = safe_int(security)
    for floor, label in ((80, "نفوذناپذیر"), (55, "قوی"), (30, "متوسط"), (1, "ضعیف")):
        if security >= floor:
            return label
    return "بی‌دفاع"


def detain_spy(uid, player, spy, target_uid, target, now):
    """Move one of `player`'s spies into `target`'s detention centre (both records are saved by the caller / here)."""
    spy["status"] = "detained"
    spy["captured_by"] = target.get("c")
    spy["captured_at"] = now
    for key in ("mission_id", "infiltration_id"):
        spy.pop(key, None)
    target_intel = intelligence_data(target)
    detained = [x for x in target_intel.setdefault("detained_spies", [])
                if not (isinstance(x, dict) and x.get("id") == str(spy.get("id") or "") and x.get("source_uid") == int(uid))]
    detained.append({
        "id": str(spy.get("id") or ""), "source_uid": int(uid),
        "source_code": str(player.get("c") or "").upper(),
        "source_name": country_name_fa(player.get("c")),
        "portrait": safe_int(spy.get("portrait")), "captured_at": now, "detention_held": False,
    })
    target_intel["detained_spies"] = detained[-100:]


def intelligence_data(player):
    data = player.get("intelligence")
    if not isinstance(data, dict):
        data = {}
        player["intelligence"] = data
    data.setdefault("level", 1)
    data.setdefault("spies", 0)
    data.setdefault("recruiting", [])
    data.setdefault("missions", [])
    data.setdefault("reports", [])
    data.setdefault("security_index", 0)
    data.setdefault("infiltrations", [])
    data.setdefault("spy_roster", [])
    if not data["spy_roster"] and safe_int(data.get("spies")) > 0:
        data["spy_roster"] = [
            {"id": "legacy-" + str(index + 1), "portrait": index % 10, "status": "available"}
            for index in range(safe_int(data.get("spies")))
        ]
        data["_roster_migrated"] = True
    return data


def party_popularity_for(code, player=None):
    """Read the country's canonical party distribution without rewriting live values."""
    code = str(code or "").upper()
    country = COUNTRIES.get(code, {})
    existing = country.get("party_popularity")

    # A populated database value is authoritative. Never run old balancing
    # migrations against it: players may have spent hours changing these values.
    if isinstance(existing, dict):
        values = {key: max(0, min(100, safe_int(existing.get(key)))) for key in INTELLIGENCE_IDEOLOGIES}
        if sum(values.values()) > 0:
            return normalize_party_values(values)

    # Only countries with no usable saved distribution receive an initial seed.
    current = str(country.get("ideology") or country.get("government_type") or "democracy").lower()
    if current not in INTELLIGENCE_IDEOLOGIES:
        current = "democracy"
    seed = sum((i + 1) * ord(ch) for i, ch in enumerate(code))

    if code in {"IT", "JP"}:
        values = {"fascism": 80, "democracy": 12, "communism": 8}
    elif code == "GR":
        values = {"democracy": 60, "fascism": 25, "communism": 15}
    elif code == "VE":
        values = {"fascism": 85, "democracy": 10, "communism": 5}
    elif code == "BR":
        values = {"democracy": 70, "fascism": 20, "communism": 10}
    else:
        ruling = (88 + seed % 7) if current == "communism" else (58 + seed % 13)
        remaining = 100 - ruling
        split = 22 + (seed // 7) % 35
        others = [key for key in INTELLIGENCE_IDEOLOGIES if key != current]
        values = {
            current: ruling,
            others[0]: split * remaining / 100,
            others[1]: (100 - split) * remaining / 100,
        }

    normalized = normalize_party_values(values)
    politics = load_country_politics().get(code, {})
    politics["party_popularity"] = normalized
    save_country_politics(code, politics)
    if code in COUNTRIES:
        COUNTRIES[code]["party_popularity"] = normalized
    return normalized


def political_support_for(code, player=None):
    """Build a four-way display distribution without mutating saved party values.

    Monarchist support is shown only for monarchies and the explicitly designated
    monarchist cases GR, YU and RO. Iran is a special case: communism > monarchy
    > democracy. Saved three-party database values are never rewritten here.
    """
    code = str(code or "").upper()
    saved = party_popularity_for(code, player)
    democracy = max(0, safe_int(saved.get("democracy")))
    fascism = max(0, safe_int(saved.get("fascism")))
    communism = max(0, safe_int(saved.get("communism")))
    available = democracy + fascism
    government = str(COUNTRIES.get(code, {}).get("government_type") or "").lower()

    if code == "IR" and government == "monarchy":
        # Keep monarchy strictly between democracy and communism where possible.
        candidates = []
        for candidate in range(available + 1):
            remaining_candidate = available - candidate
            democracy_candidate = (
                int(remaining_candidate * democracy / available) if available else 0
            )
            if democracy_candidate < candidate < communism:
                candidates.append(candidate)
        monarchy = min(candidates, key=lambda value: abs(value - round(available * 0.50))) if candidates else 0
    elif government == "monarchy" or code in {"GR", "YU", "RO"}:
        monarchy = min(available, int(round(available * 0.60)))
    else:
        monarchy = 0

    remaining = available - monarchy
    if available:
        democracy_out = int(remaining * democracy / available)
        fascism_out = remaining - democracy_out
    else:
        democracy_out = 0
        fascism_out = 0
    return {
        "democracy": democracy_out,
        "fascism": fascism_out,
        "communism": communism,
        "monarchy": monarchy,
    }

def normalize_party_values(values):
    """Whole percentages that always add up to exactly 100 (largest-remainder rounding)."""
    raw = {key: max(0.0, min(100.0, safe_float(values.get(key)))) for key in INTELLIGENCE_IDEOLOGIES}
    total = sum(raw.values())
    if total <= 0:
        raw = {key: 100 / len(INTELLIGENCE_IDEOLOGIES) for key in INTELLIGENCE_IDEOLOGIES}
        total = 100.0
    scaled = {key: raw[key] * 100 / total for key in INTELLIGENCE_IDEOLOGIES}
    result = {key: int(scaled[key]) for key in INTELLIGENCE_IDEOLOGIES}
    for key in sorted(INTELLIGENCE_IDEOLOGIES, key=lambda k: scaled[k] - result[k], reverse=True)[:100 - sum(result.values())]:
        result[key] += 1
    return result


def save_party_popularity(code, values):
    normalized = normalize_party_values(values)
    politics = load_country_politics().get(code, {})
    politics["party_popularity"] = normalized
    politics["party_popularity_balanced_v1"] = True
    politics["party_popularity_balanced_v2"] = True
    politics["party_popularity_balanced_v3"] = True
    save_country_politics(code, politics)
    if code in COUNTRIES:
        COUNTRIES[code]["party_popularity"] = normalized
        COUNTRIES[code]["party_popularity_balanced_v1"] = True
        COUNTRIES[code]["party_popularity_balanced_v3"] = True
    return normalized


def intelligence_security_decay_rate(player, now):
    """Return the daily counter-intelligence decay for the country's current conflict state.

    The war system is not yet exposed by the current game build, so this reads
    the canonical player flags/records when that system supplies them.
    """
    if not isinstance(player, dict):
        return 1
    civil = player.get("civil_war_active") or player.get("in_civil_war")
    civil_record = player.get("civil_war")
    if isinstance(civil_record, dict):
        civil = civil or civil_record.get("active") or str(civil_record.get("status", "")).lower() in ("active", "ongoing", "in_progress")
    elif isinstance(civil_record, str):
        civil = civil or civil_record.lower() in ("active", "ongoing", "in_progress")
    if civil:
        return 4

    at_war = any(bool(player.get(key)) for key in ("at_war", "in_war", "war_active", "under_attack", "is_attacked"))
    attacked_until = safe_int(player.get("attacked_until"))
    if attacked_until > now:
        at_war = True
    war_record = player.get("war")
    if isinstance(war_record, dict):
        at_war = at_war or bool(war_record.get("active")) or str(war_record.get("status", "")).lower() in ("active", "ongoing", "in_progress", "under_attack")
    elif isinstance(war_record, str):
        at_war = at_war or war_record.lower() in ("active", "ongoing", "in_progress", "under_attack")
    for key in ("wars", "active_wars"):
        records = player.get(key)
        if isinstance(records, dict):
            records = list(records.values())
        if isinstance(records, list) and any(
            isinstance(war, dict) and (
                bool(war.get("active")) or
                str(war.get("status", "")).lower() in ("active", "ongoing", "in_progress", "under_attack")
            )
            for war in records
        ):
            at_war = True
    return 3 if at_war else 1


def run_spy_hunt(uid, player, now, test_players=None):
    """Counter-intelligence sweep against foreign influence networks inside this country.

    Each active foreign network is found with a chance set by our effective security;
    a found network loses one spy to our detention centre and is dismantled, and its
    origin is written into our reports either way the hunt goes."""
    my_code = str(player.get("c") or "").upper()
    security = intel_effective_security(player, now)
    chance = min(90, 20 + round(security * 0.7))
    rows = list(test_players.items()) if isinstance(test_players, dict) else all_players()
    found, dismantled, suspects = 0, 0, []
    intel = intelligence_data(player)
    for source_uid, source in rows:
        if not isinstance(source, dict) or safe_int(source_uid) == safe_int(uid) or not source.get("c"):
            continue
        source_intel = source.get("intelligence") if isinstance(source.get("intelligence"), dict) else {}
        touched = False
        for net in source_intel.get("infiltrations", []) or []:
            if not isinstance(net, dict) or net.get("status") != "active" or str(net.get("target_code") or "").upper() != my_code:
                continue
            found += 1
            suspects.append(str(source.get("c") or "").upper())
            if random.randint(1, 100) > chance:
                continue
            spies = [spy for spy in source_intel.get("spy_roster", []) if isinstance(spy, dict) and spy.get("id") in (net.get("spy_ids") or [])]
            caught = random.choice(spies) if spies else None
            for spy in spies:
                if spy is not caught:
                    spy["status"] = "available"
                    spy.pop("infiltration_id", None)
            if caught:
                detain_spy(source_uid, source, caught, uid, player, now)
            net["status"] = "captured"
            net["ended_at"] = now
            net["result"] = f"ضد اطلاعات {country_name_fa(my_code)} شبکهٔ نفوذ شما را کشف و متلاشی کرد."
            source_intel.setdefault("reports", []).append({"type": "capture", "country": my_code, "created_at": now,
                                                            "captured_spy": (caught or {}).get("id"), "ideology": net.get("ideology")})
            source_intel["reports"] = source_intel["reports"][-10:]
            dismantled += 1
            touched = True
            report_news("espionage", f"ضد اطلاعات {country_name_fa(my_code)} شبکهٔ نفوذ {country_name_fa(source.get('c'))} را متلاشی کرد",
                        "عملیات شکار جاسوس به بازداشت یک مأمور خارجی و برچیده شدن شبکهٔ نفوذ سیاسی انجامید.", [my_code, source.get("c")])
        if touched:
            if isinstance(test_players, dict):
                test_players[source_uid] = source
            else:
                pset(source_uid, source)
    intel.setdefault("reports", []).append({"type": "hunt", "country": my_code, "created_at": now, "found": found,
                                            "dismantled": dismantled, "suspects": sorted(set(suspects)), "chance": chance})
    intel["reports"] = intel["reports"][-10:]
    if not found:
        return "شکار جاسوس پایان یافت؛ هیچ شبکهٔ نفوذ خارجی فعالی در کشور پیدا نشد."
    names = "، ".join(country_name_fa(code) for code in sorted(set(suspects)))
    return f"{found} شبکهٔ نفوذ خارجی شناسایی شد ({names})؛ {dismantled} شبکه متلاشی شد و مأمورانش بازداشت شدند."


def refresh_intelligence(uid, player, test_players=None):
    if not isinstance(player, dict) or not player.get("c"):
        return False
    intel = intelligence_data(player)
    if not player.get("intelligence_agency_established"):
        return False
    now = int(time.time())
    changed = bool(intel.pop("_roster_migrated", False))

    # Counter-intelligence slowly erodes over time. Peace: 1 point/day,
    # active war or being attacked: 3 points/day, civil war: 4 points/day.
    # Store the tick on the existing player intelligence object; no DB migration.
    last_decay = safe_int(intel.get("security_last_decay_at"), now)
    if last_decay <= 0:
        last_decay = now
    elapsed_days = max(0, (now - last_decay) // 86400)
    if elapsed_days:
        decay_per_day = intelligence_security_decay_rate(player, now)
        previous_security = max(0, min(100, safe_int(intel.get("security_index"))))
        intel["security_index"] = max(0, previous_security - decay_per_day * elapsed_days)
        intel["security_last_decay_at"] = last_decay + elapsed_days * 86400
        changed = True
    elif "security_last_decay_at" not in intel:
        intel["security_last_decay_at"] = now
        changed = True

    for spy in intel.get("spy_roster", []):
        if isinstance(spy, dict) and spy.get("status") == "detained" and not spy.get("detention_held") and now - safe_int(spy.get("captured_at"), now) >= INTELLIGENCE_DETENTION_SECONDS:
            spy["status"] = "available"
            spy.pop("captured_by", None)
            spy.pop("captured_at", None)
            spy.pop("mission_id", None)
            spy.pop("infiltration_id", None)
            intel["last_release_at"] = now
            changed = True

    recruiting = []
    for recruit in intel.get("recruiting", []):
        if not isinstance(recruit, dict):
            continue
        if recruit.get("status") == "training" and safe_int(recruit.get("finish_at")) <= now:
            roster = intel.setdefault("spy_roster", [])
            used_portraits = {safe_int(spy.get("portrait")) for spy in roster if isinstance(spy, dict)}
            portrait = next((index for index in range(10) if index not in used_portraits), len(roster) % 10)
            roster.append({"id": "spy-" + str(now) + "-" + str(len(roster)+1), "portrait": portrait, "status": "available", "recruited_at": now})
            recruit["status"] = "ready"
            recruit["completed_at"] = now
            changed = True
        recruiting.append(recruit)
    intel["recruiting"] = recruiting[-12:]
    roster_size = len([spy for spy in intel.get("spy_roster", []) if isinstance(spy, dict)])
    if safe_int(intel.get("spies")) != roster_size:
        intel["spies"] = roster_size
        changed = True
    # Political influence is a persistent network: each spy adds 2 percentage
    # points per elapsed hour until the owner explicitly cancels the operation.
    for infiltration in intel.get("infiltrations", []):
        if not isinstance(infiltration, dict) or infiltration.get("status") != "active":
            continue
        target_uid = safe_int(infiltration.get("target_uid"))
        target = (test_players or {}).get(target_uid) or pget(target_uid) or {}
        if not target or target.get("alive", True) is False:
            for spy in intel.get("spy_roster", []):
                if spy.get("id") in infiltration.get("spy_ids", []):
                    spy["status"] = "available"
                    spy.pop("infiltration_id", None)
            infiltration["status"] = "ended"
            infiltration["ended_at"] = now
            infiltration["result"] = "کشور هدف از بازی خارج شد؛ جاسوسان بازگشتند."
            changed = True
            continue
        last_tick = safe_int(infiltration.get("last_tick"), now)
        elapsed_hours = max(0, (now - last_tick) // 3600)
        if elapsed_hours:
            target_code = str(infiltration.get("target_code") or target.get("c") or "").upper()
            ideology = str(infiltration.get("ideology") or "")
            spy_count = max(1, safe_int(infiltration.get("spies_used"), 1))
            target_security = intel_effective_security(target, now)
            factor = counterintel_influence_factor(target_security)
            infiltration["counterintel_factor"] = factor
            if target_code in COUNTRIES and ideology in INTELLIGENCE_IDEOLOGIES:
                values = party_popularity_for(target_code)
                planned = INFLUENCE_RATE_PER_SPY * spy_count * elapsed_hours * factor + safe_float(infiltration.get("gain_carry"))
                whole = int(planned)
                infiltration["gain_carry"] = round(planned - whole, 3)
                gain = min(INFLUENCE_CAP - values[ideology], whole)
                if gain > 0:
                    saved = save_party_popularity(target_code, shift_party_popularity(values, ideology, gain))
                    actual = saved[ideology] - values[ideology]
                    infiltration["last_gain"] = actual
                    infiltration["total_gain"] = safe_int(infiltration.get("total_gain")) + actual
                    infiltration["party_popularity"] = saved
                else:
                    infiltration["party_popularity"] = values
                    infiltration["at_cap"] = True
            # Infiltrating spies also face an abstract hourly capture risk.
            # A captured spy remains in the total roster/capacity but leaves the network.
            risk = max(0, min(100, target_security - 6 * (spy_count - 1) - 2 * (safe_int(intel.get("level"), 1) - 1)))
            hourly_capture_chance = min(15, round(risk * 0.15))
            captured_spy = None
            if hourly_capture_chance > 0:
                for _hour in range(elapsed_hours):
                    if random.randint(1, 100) <= hourly_capture_chance:
                        candidates = [spy for spy in intel.get("spy_roster", []) if spy.get("id") in infiltration.get("spy_ids", []) and spy.get("status") == "infiltrating"]
                        if candidates:
                            captured_spy = random.choice(candidates)
                        break
            if captured_spy:
                captured_spy["status"] = "detained"
                captured_spy["captured_by"] = target.get("c")
                captured_spy["captured_at"] = now
                captured_spy.pop("infiltration_id", None)
                target_intel = intelligence_data(target)
                target_detained = target_intel.setdefault("detained_spies", [])
                target_detained = [x for x in target_detained if not (isinstance(x, dict) and x.get("id") == str(captured_spy.get("id") or "") and x.get("source_uid") == int(uid))]
                target_detained.append({
                    "id": str(captured_spy.get("id") or ""),
                    "source_uid": int(uid),
                    "source_code": str(player.get("c") or "").upper(),
                    "source_name": COUNTRIES.get(str(player.get("c") or "").upper(), {}).get("name_fa") or str(player.get("c") or ""),
                    "portrait": safe_int(captured_spy.get("portrait")),
                    "captured_at": now,
                    "detention_held": False,
                })
                target_intel["detained_spies"] = target_detained[-100:]
                pset(target_uid, target)
                for spy in intel.get("spy_roster", []):
                    if spy.get("id") in infiltration.get("spy_ids", []) and spy.get("id") != captured_spy.get("id"):
                        spy["status"] = "available"
                        spy.pop("infiltration_id", None)
                infiltration["status"] = "captured"
                infiltration["ended_at"] = now
                infiltration["captured_spy_id"] = captured_spy.get("id")
                infiltration["result"] = "ضد اطلاعات کشور هدف یکی از جاسوسان شبکه نفوذ را شناسایی و دستگیر کرد؛ سایر جاسوسان بازگشتند."
                report_news("espionage", f"افشای شبکهٔ نفوذ {country_name_fa(player.get('c'))} در {country_name_fa(target_code)}",
                            f"ضد اطلاعات {country_name_fa(target_code)} یک مأمور خارجی را که برای تقویت جریان {REGIME_FA.get(ideology, ideology)} فعالیت می‌کرد بازداشت کرد.",
                            [target_code, player.get("c")])
                intel.setdefault("reports", []).append({
                    "type": "capture", "country": target_code, "created_at": now,
                    "captured_spy": captured_spy.get("id"), "ideology": ideology,
                    "spies_used": spy_count, "security_index": risk
                })
                intel["reports"] = intel["reports"][-10:]
                attacker_code = str(player.get("c") or "")
                defender_code = str(target.get("c") or target_code or "")
                attacker_name = COUNTRIES.get(attacker_code, {}).get("name_fa") or attacker_code or "کشور ناشناس"
                defender_name = COUNTRIES.get(defender_code, {}).get("name_fa") or defender_code or "کشور هدف"
                if bot:
                    try:
                        asyncio.create_task(bot.send_message(target_uid, f"🚨 ضد اطلاعات کشور شما یکی از جاسوسان نفوذی کشور {attacker_name} را شناسایی و دستگیر کرد."))
                        asyncio.create_task(bot.send_message(uid, f"🚨 یکی از جاسوسان شبکه نفوذ شما در کشور {defender_name} دستگیر شد. جاسوس دستگیرشده همچنان ظرفیت سازمان را اشغال می‌کند."))
                    except Exception as exc:
                        print(f"[intelligence-infiltration-capture-notification-error] {exc}")
            infiltration["last_tick"] = last_tick + elapsed_hours * 3600
            changed = True

    for mission in intel.get("missions", []):
        if not isinstance(mission, dict):
            continue
        if mission.get("status") == "active" and mission.get("kind") == "influence":
            legacy_ids = mission.get("spy_ids") or [spy.get("id") for spy in intel.get("spy_roster", []) if spy.get("status") == "available"][:max(1, safe_int(mission.get("spies_used"), 1))]
            mission["spy_ids"] = legacy_ids
            infiltration = {
                "id": "inf-legacy-" + str(uid) + "-" + str(now),
                "status": "active", "target_code": mission.get("target_code"),
                "target_uid": mission.get("target_uid"), "ideology": mission.get("ideology"),
                "spy_ids": legacy_ids, "spies_used": mission.get("spies_used", 1),
                "started_at": mission.get("started_at", now), "last_tick": now
            }
            intel.setdefault("infiltrations", []).append(infiltration)
            for spy in intel.get("spy_roster", []):
                if spy.get("id") in infiltration.get("spy_ids", []):
                    spy["status"] = "infiltrating"
                    spy["infiltration_id"] = infiltration["id"]
            mission["status"] = "converted"
            mission["result"] = "شبکه نفوذ سیاسی به حالت مستمر تبدیل شد."
            changed = True
        if mission.get("status") == "active" and not mission.get("spy_ids"):
            need = max(1, safe_int(mission.get("spies_used"), 1))
            free = [spy for spy in intel.get("spy_roster", []) if spy.get("status") == "available"][:need]
            mission["spy_ids"] = [spy.get("id") for spy in free]
            for spy in free:
                spy["status"] = "mission"
                spy["mission_id"] = mission.get("id") or "legacy-mission"
            changed = True
        if mission.get("status") == "active" and safe_int(mission.get("finish_at")) <= now:
            kind = str(mission.get("kind") or "")
            mission["status"] = "completed"
            mission["completed_at"] = now
            changed = True
            # Timed operations return all assigned spies unless the capture result
            # below explicitly changes some of them to detained.
            for spy in intel.get("spy_roster", []):
                if spy.get("id") in mission.get("spy_ids", []):
                    spy["status"] = "available"
                    spy.pop("mission_id", None)
            if kind == "protest":
                player["satisfaction"] = min(100.0, safe_float(player.get("satisfaction")) + 6)
                player["unrest_days"] = 0
                player["stability_bonus_until"] = now + 12 * 3600
                mission["result"] = "ثبات داخلی بهبود یافت و شاخص ناآرامی کاهش پیدا کرد."
            elif kind == "counterintel":
                intel["security_index"] = min(100, safe_int(intel.get("security_index")) + 15)
                intel["counterintel_until"] = now + COUNTERINTEL_ALERT_SECONDS
                mission["result"] = f"شاخص امنیت ضد اطلاعاتی کشور به {intel['security_index']} از ۱۰۰ رسید و وضعیت هشدار امنیتی تا ۲۴ ساعت +{COUNTERINTEL_ALERT_BONUS} دیگر می‌دهد."
            elif kind == "spy_hunt":
                mission["result"] = run_spy_hunt(uid, player, now, test_players)
            elif kind in ("influence", "sources", "sabotage"):
                target_uid = safe_int(mission.get("target_uid"))
                target = (test_players or {}).get(target_uid) or pget(target_uid) or {}
                if not target or target.get("alive", True) is False:
                    for spy in intel.get("spy_roster", []):
                        if spy.get("id") in mission.get("spy_ids", []):
                            spy["status"] = "available"
                            spy.pop("mission_id", None)
                    mission["result"] = "کشور هدف دیگر در بازی فعال نیست؛ مأموریت ناموفق بود."
                    continue
                target_intel = target.get("intelligence") if isinstance(target.get("intelligence"), dict) else {}
                security = intel_effective_security(target, now)
                deployed = max(1, min(10, safe_int(mission.get("spies_used"), 1)))
                attacker_level = max(1, min(10, safe_int(mission.get("agency_level"), 1)))
                risk = max(0, min(100, security - 6 * (deployed - 1) - 2 * (attacker_level - 1)))
                roll = random.randint(1, 100)
                capture_limit = round(risk * 0.45)
                failure_limit = round(risk * 0.80)
                mission["target_security_index"] = security
                mission["risk_score"] = risk
                mission["capture_chance"] = capture_limit
                mission["failure_chance"] = max(0, failure_limit - capture_limit)
                mission["success_chance"] = max(0, 100 - failure_limit)
                if roll <= capture_limit:
                    captured = min(deployed, max(1, round(deployed * max(0.25, risk / 100))))
                    mission["captured_spies"] = captured
                    captured_ids = list(mission.get("spy_ids", []))[:captured]
                    captured_records = []
                    for spy in intel.get("spy_roster", []):
                        if spy.get("id") in captured_ids:
                            spy["status"] = "detained"
                            spy["captured_by"] = target.get("c")
                            spy["captured_at"] = now
                            spy.pop("mission_id", None)
                            captured_records.append({
                                "id": str(spy.get("id") or ""),
                                "source_uid": int(uid),
                                "source_code": str(player.get("c") or "").upper(),
                                "source_name": COUNTRIES.get(str(player.get("c") or "").upper(), {}).get("name_fa") or str(player.get("c") or ""),
                                "portrait": safe_int(spy.get("portrait")),
                                "captured_at": now,
                                "detention_held": False,
                            })
                        elif spy.get("id") in mission.get("spy_ids", []):
                            spy["status"] = "available"
                            spy.pop("mission_id", None)
                    target_intel = intelligence_data(target)
                    target_detained = target_intel.setdefault("detained_spies", [])
                    for record in captured_records:
                        target_detained = [x for x in target_detained if not (isinstance(x, dict) and x.get("id") == record["id"] and x.get("source_uid") == int(uid))]
                        target_detained.append(record)
                    target_intel["detained_spies"] = target_detained[-100:]
                    pset(target_uid, target)
                    mission["result"] = f"شبکه اطلاعاتی کشور هدف {captured} جاسوس را شناسایی و دستگیر کرد."
                    report_news("espionage", f"بازداشت جاسوسان {country_name_fa(player.get('c'))} در {country_name_fa(target.get('c'))}",
                                f"ضد اطلاعات {country_name_fa(target.get('c'))} {captured} مأمور خارجی را هنگام عملیات {'خرابکاری' if kind == 'sabotage' else 'جاسوسی'} دستگیر کرد.",
                                [target.get("c"), player.get("c")])
                    attacker_code = str(player.get("c") or "")
                    defender_code = str(target.get("c") or mission.get("target_code") or "")
                    attacker_name = COUNTRIES.get(attacker_code, {}).get("name_fa") or attacker_code or "کشور ناشناس"
                    defender_name = COUNTRIES.get(defender_code, {}).get("name_fa") or defender_code or "کشور هدف"
                    if bot:
                        try:
                            asyncio.create_task(bot.send_message(target_uid, f"🚨 یک جاسوس از طرف کشور {attacker_name} در خاک شما شناسایی و دستگیر شد."))
                            asyncio.create_task(bot.send_message(uid, f"🚨 جاسوس شما در کشور {defender_name} شناسایی و دستگیر شد. تعداد دستگیرشده: {captured}"))
                        except Exception as exc:
                            print(f"[intelligence-capture-notification-error] {exc}")
                    continue
                if roll <= failure_limit:
                    for spy in intel.get("spy_roster", []):
                        if spy.get("id") in mission.get("spy_ids", []):
                            spy["status"] = "available"
                            spy.pop("mission_id", None)
                    mission["result"] = "مأموریت شکست خورد؛ جاسوسان بازگشتند."
                    continue
                for spy in intel.get("spy_roster", []):
                    if spy.get("id") in mission.get("spy_ids", []):
                        spy["status"] = "available"
                        spy.pop("mission_id", None)
                code = str(mission.get("target_code") or target.get("c") or "").upper()
                if kind == "influence":
                    ideology = str(mission.get("ideology") or "").lower()
                    if code in COUNTRIES and ideology in INTELLIGENCE_IDEOLOGIES:
                        values = party_popularity_for(code)
                        shift = max(0, min(14, 4 + attacker_level, INFLUENCE_CAP - values[ideology]))
                        saved = save_party_popularity(code, shift_party_popularity(values, ideology, shift))
                        actual_gain = max(0, saved[ideology] - values[ideology])
                        mission["result"] = f"نفوذ سیاسی موفق بود؛ محبوبیت جریان منتخب {actual_gain} واحد درصد افزایش یافت."
                        mission["party_popularity"] = saved
                    else:
                        mission["result"] = "اطلاعات سیاسی کشور هدف در دسترس نبود؛ مأموریت ناموفق شد."
                elif kind == "sabotage":
                    target_code = str(target.get("c") or mission.get("target_code") or "").upper()
                    power_loss = min(safe_float(target.get("power")), 12 + 2 * attacker_level)
                    target["power"] = round(safe_float(target.get("power")) - power_loss, 1)
                    target["satisfaction"] = max(0.0, safe_float(target.get("satisfaction")) - 4)
                    target["sabotage_until"] = now + 24 * 3600
                    if isinstance(test_players, dict):
                        test_players[target_uid] = target
                    else:
                        pset(target_uid, target)
                    mission["result"] = f"خرابکاری موفق بود؛ {country_name_fa(target_code)} {round(power_loss)} قدرت سیاسی و ۴ واحد رضایت از دست داد و تولید کارخانه‌هایش تا ۲۴ ساعت ۱۵٪ کمتر است."
                    report_news("espionage", f"انفجار مرموز در تأسیسات صنعتی {country_name_fa(target_code)}",
                                "منابع محلی از آتش‌سوزی گسترده در کارخانه‌ها خبر می‌دهند؛ عاملان این خرابکاری شناسایی نشده‌اند.", [target_code])
                    if bot and not isinstance(test_players, dict):
                        try:
                            asyncio.create_task(bot.send_message(target_uid, "🚨 تأسیسات صنعتی کشور شما هدف خرابکاری یک سرویس اطلاعاتی خارجی قرار گرفت. ضد اطلاعات خود را تقویت کنید."))
                        except Exception as exc:
                            print(f"[intelligence-sabotage-notification-error] {exc}")
                elif kind == "sources":
                    target_code = str(target.get("c") or mission.get("target_code") or "")
                    country_info = COUNTRIES.get(target_code, {})
                    report = {
                        "country": target_code,
                        "money": safe_int(target.get("money")),
                        "power": safe_int(target.get("power")),
                        "satisfaction": safe_int(target.get("satisfaction")),
                        "oil": safe_int(target.get("oil")),
                        "food": safe_int(target.get("food")),
                        "infantry": safe_int(target.get("infantry")),
                        "government": country_info.get("regime_fa") or country_info.get("government_type", "نامشخص"),
                        "created_at": now,
                    }
                    intel["reports"].append(report)
                    intel["reports"] = intel["reports"][-10:]
                    mission["result"] = "شبکه منابع موفق شد؛ گزارش وضعیت کشور هدف دریافت شد."
                    mission["report"] = report
    intel["missions"] = intel.get("missions", [])[-30:]
    return changed


def intelligence_action(uid, player, action, body, test_players=None):
    now = int(time.time())
    intel = intelligence_data(player)
    if action == "intelligence_establish":
        if player.get("intelligence_agency_established"):
            return "سازمان اطلاعاتی کشور از قبل تأسیس شده است."
        if safe_int(player.get("money")) < INTELLIGENCE_ESTABLISH_COST:
            return f"برای تأسیس سازمان اطلاعاتی به {INTELLIGENCE_ESTABLISH_COST:,} دلار نیاز دارید."
        player["money"] = safe_int(player.get("money")) - INTELLIGENCE_ESTABLISH_COST
        player["intelligence_agency_established"] = True
        intel.update({"level": 1, "spies": 0, "recruiting": [], "missions": [], "reports": [], "infiltrations": [], "spy_roster": []})
        return None

    if not player.get("intelligence_agency_established"):
        return "ابتدا باید سازمان اطلاعاتی کشور را تأسیس کنید."

    refresh_intelligence(uid, player, test_players=test_players)
    if action == "intelligence_upgrade":
        level = max(1, min(10, safe_int(intel.get("level"), 1)))
        next_level = level + 1
        if next_level > 10:
            return "سازمان اطلاعاتی به حداکثر سطح خود رسیده است."
        cost = INTELLIGENCE_UPGRADE_COSTS[next_level]
        if safe_int(player.get("money")) < cost:
            return f"برای ارتقای سطح {next_level} به {cost:,} دلار نیاز دارید."
        player["money"] = safe_int(player.get("money")) - cost
        intel["level"] = next_level
        return None

    if action == "intelligence_recruit":
        level = max(1, min(10, safe_int(intel.get("level"), 1)))
        pending = sum(1 for item in intel.get("recruiting", []) if item.get("status") == "training")
        if len(intel.get("spy_roster", [])) + pending >= min(10, level):
            return f"ظرفیت سطح فعلی پر است؛ سطح {level} حداکثر {level} جاسوس را پشتیبانی می‌کند."
        if safe_int(player.get("money")) < 3_000:
            return "برای استخدام جاسوس به ۳٬۰۰۰ دلار نیاز دارید."
        player["money"] = safe_int(player.get("money")) - 3_000
        intel.setdefault("recruiting", []).append({"status": "training", "started_at": now, "finish_at": now + 3600})
        return None

    if action == "intelligence_detainee":
        spy_id = str(body.get("spy_id") or "").strip()
        decision = str(body.get("decision") or "").strip().lower()
        host_code = str(player.get("c") or "").upper()
        host_intel = intelligence_data(player)
        records = host_intel.setdefault("detained_spies", [])
        requested_source_uid = safe_int(body.get("source_uid"))
        record = next((x for x in records if isinstance(x, dict) and str(x.get("id")) == spy_id
                       and (not requested_source_uid or safe_int(x.get("source_uid")) == requested_source_uid)), None)
        source_uid = requested_source_uid or (safe_int(record.get("source_uid")) if record else 0)
        source_player = (test_players or {}).get(source_uid) if isinstance(test_players, dict) else pget(source_uid)
        if not isinstance(source_player, dict):
            player_rows = list(test_players.items()) if isinstance(test_players, dict) else all_players()
            source_uid = source_player = None
            for candidate_uid, candidate_player in player_rows:
                if not isinstance(candidate_player, dict) or str(candidate_player.get("c") or "").upper() == host_code:
                    continue
                candidate_intel = intelligence_data(candidate_player)
                candidate_spy = next((item for item in candidate_intel.get("spy_roster", [])
                                      if isinstance(item, dict) and str(item.get("id")) == spy_id
                                      and item.get("status") == "detained"
                                      and str(item.get("captured_by") or "").upper() == host_code), None)
                if candidate_spy:
                    source_uid, source_player = candidate_uid, candidate_player
                    break
        if not isinstance(source_player, dict):
            return "پرونده جاسوس بازداشت‌شده در حوزه صلاحیت کشور شما پیدا نشد."
        source_intel = intelligence_data(source_player)
        spy = next((item for item in source_intel.get("spy_roster", [])
                    if isinstance(item, dict) and str(item.get("id")) == spy_id
                    and item.get("status") == "detained"
                    and str(item.get("captured_by") or "").upper() == host_code), None)
        if not spy:
            return "اطلاعات جاسوس بازداشت‌شده با پرونده بازداشتگاه مطابقت ندارد."
        if decision == "release":
            spy["status"] = "available"
            for key in ("captured_by", "captured_at", "detention_held", "mission_id", "infiltration_id"):
                spy.pop(key, None)
            source_intel["last_release_at"] = now
        elif decision == "hold":
            spy["detention_held"] = True
            spy["detention_reviewed_at"] = now
            if record:
                record["detention_held"] = True
        elif decision == "execute":
            source_intel.setdefault("detention_history", []).append({
                "spy_id": spy_id, "captured_by": host_code,
                "captured_at": safe_int(spy.get("captured_at"), now),
                "resolved_at": now, "decision": "executed",
                "source_country": str(source_player.get("c") or "").upper()
            })
            source_intel["detention_history"] = source_intel["detention_history"][-30:]
            source_intel["spy_roster"].remove(spy)
            source_intel["spies"] = len(source_intel["spy_roster"])
        else:
            return "تصمیم انتخاب‌شده معتبر نیست."
        host_intel["detained_spies"] = [x for x in records if not (isinstance(x, dict) and str(x.get("id")) == spy_id and (not source_uid or safe_int(x.get("source_uid")) == source_uid))]
        if isinstance(test_players, dict):
            test_players[source_uid] = source_player
            test_players[uid] = player
        else:
            pset(source_uid, source_player)
            pset(uid, player)
        return None

    if action == "intelligence_cancel_influence":
        infiltration_id = str(body.get("infiltration_id") or "")
        infiltration = next((item for item in intel.get("infiltrations", []) if item.get("id") == infiltration_id and item.get("status") == "active"), None)
        if not infiltration:
            return "شبکه نفوذ فعالی با این شناسه پیدا نشد."
        for spy in intel.get("spy_roster", []):
            if spy.get("id") in infiltration.get("spy_ids", []):
                spy["status"] = "available"
                spy.pop("infiltration_id", None)
        infiltration["status"] = "cancelled"
        infiltration["ended_at"] = now
        infiltration["result"] = "شبکه نفوذ به درخواست شما لغو شد و جاسوسان بازگشتند."
        return None

    operation = {
        "intelligence_protest": "protest",
        "intelligence_counterintel": "counterintel",
        "intelligence_sources": "sources",
        "intelligence_influence": "influence",
        "intelligence_sabotage": "sabotage",
        "intelligence_spy_hunt": "spy_hunt",
    }.get(action)
    if not operation:
        return "عملیات سازمان اطلاعاتی معتبر نیست."
    roster = intel.setdefault("spy_roster", [])
    available_spies = [spy for spy in roster if spy.get("status") == "available"]
    available = len(available_spies)
    if available < 1:
        return "جاسوس آزاد برای انجام این عملیات ندارید."
    deployed = 1 if operation in ("protest", "counterintel") else max(1, min(available, safe_int(body.get("spy_count"), 1)))
    if any(item.get("status") == "active" and item.get("kind") == operation and operation in ("protest", "counterintel", "spy_hunt")
           for item in intel.get("missions", []) if isinstance(item, dict)):
        return "این عملیات هم‌اکنون در جریان است."
    config = INTELLIGENCE_OPERATIONS[operation]
    if safe_int(player.get("money")) < config["cost"]:
        return f"برای این عملیات به {config['cost']:,} دلار نیاز دارید."
    selected_spies = available_spies[:deployed]
    selected_ids = [spy.get("id") for spy in selected_spies]
    if operation in ("influence", "sources", "sabotage"):
        code = str(body.get("target_code") or "").strip().upper()
        if test_players is not None:
            target_uid, target = next(((candidate_uid, candidate) for candidate_uid, candidate in test_players.items() if str(candidate.get("c") or "").upper() == code), (None, None))
        else:
            target_uid, target = find_player_by_country(code)
        if not code or code == str(player.get("c") or "").upper() or not target_uid or not target or target.get("alive", True) is False:
            return "کشور هدف باید یک کشور فعال و متعلق به فرمانده دیگری باشد."
        if operation == "influence":
            ideology = str(body.get("ideology") or "").strip().lower()
            if ideology not in INTELLIGENCE_IDEOLOGIES:
                return "جریان سیاسی انتخاب‌شده معتبر نیست."
            if any(item.get("status") == "active" and item.get("target_code") == code and item.get("ideology") == ideology for item in intel.get("infiltrations", [])):
                return "در این کشور از این جریان سیاسی شبکه نفوذ فعالی دارید."
            current_values = party_popularity_for(code)
            if current_values.get(ideology, 0) >= INFLUENCE_CAP:
                return f"محبوبیت این جریان در کشور هدف به سقف {INFLUENCE_CAP}٪ نفوذ خارجی رسیده است."
            # Apply a visible first increment when the network is established;
            # later increments continue hourly while the network remains active.
            initial_factor = counterintel_influence_factor(intel_effective_security(target, now))
            initial_gain = min(int(INFLUENCE_RATE_PER_SPY * deployed * initial_factor), INFLUENCE_CAP - current_values.get(ideology, 0))
            initial_saved = save_party_popularity(code, shift_party_popularity(current_values, ideology, initial_gain)) if initial_gain > 0 else current_values
            initial_actual = max(0, initial_saved.get(ideology, 0) - current_values.get(ideology, 0))
            infiltration = {
                "id": "inf-" + str(uid) + "-" + str(now) + "-" + str(len(intel.get("infiltrations", []))+1),
                "status": "active", "target_code": code, "target_uid": target_uid,
                "ideology": ideology, "spy_ids": selected_ids, "spies_used": deployed,
                "started_at": now, "last_tick": now,
                "start_popularity": current_values, "party_popularity": initial_saved, "total_gain": initial_actual,
                "counterintel_factor": initial_factor,
                "gain_carry": round(INFLUENCE_RATE_PER_SPY * deployed * initial_factor - int(INFLUENCE_RATE_PER_SPY * deployed * initial_factor), 3),
            }
            intel.setdefault("infiltrations", []).append(infiltration)
            for spy in selected_spies:
                spy["status"] = "infiltrating"
                spy["infiltration_id"] = infiltration["id"]
            player["money"] = safe_int(player.get("money")) - config["cost"]
            return None
    for spy in selected_spies:
        spy["status"] = "mission"
        spy["mission_id"] = "mission-" + str(uid) + "-" + str(now)
    mission = {"kind": operation, "status": "active", "started_at": now,
               "finish_at": now + config["duration"], "spies_used": deployed,
               "spy_ids": selected_ids, "agency_level": max(1, safe_int(intel.get("level"), 1))}
    if operation in ("sources", "sabotage"):
        mission["target_code"] = code
        mission["target_uid"] = target_uid
    player["money"] = safe_int(player.get("money")) - config["cost"]
    intel.setdefault("missions", []).append(mission)
    return None



from national_focus import (NATIONAL_FOCUS_DEFS, focus_tree_payload, research_bonus as focus_research_bonus,
                            advance_national_focus as _advance_focus, national_focus_action as _focus_action)


def advance_national_focus(player):
    return _advance_focus(player, safe_int, safe_float)


def national_focus_action(player, body, action="national_focus"):
    return _focus_action(player, body, research_game_year(kget), safe_int, safe_float, action)


def faction_membership_map(factions_state, players):
    """Country code -> faction id for every active player country (explicit
    membership first, then the 1934 scenario alignment unless they left)."""
    faction_membership = {
        str(member.get("code") or "").upper(): group.get("id")
        for group in factions_state.get("groups", [])
        for member in group.get("members", [])
    }
    # Repair faction labels for every country already selected in the live season.
    # Scenario alignment is the default unless the player explicitly left a faction.
    explicitly_left = {
        str(code or "").strip().upper()
        for faction in load_faction_system().get("factions", {}).values()
        for code in faction.get("left_codes", [])
    }
    for _p_uid, _p in players:
        _code = str((_p or {}).get("c") or "").strip().upper()
        if (_code and _p.get("alive", True) is not False and _code not in faction_membership
                and _code not in explicitly_left and _code in COUNTRIES):
            _scenario_faction = str(COUNTRIES[_code].get("faction") or "neutral").lower()
            if _scenario_faction in FACTIONS:
                faction_membership[_code] = _scenario_faction
    return faction_membership


def sync_faction_embassies(faction_membership, players):
    """Members of the same faction share embassies automatically.

    * Every pair of active player countries in the same (non-neutral) faction gets
      an active embassy record tagged ``auto_faction`` - no request or cost.
    * When a country leaves, its automatic embassies with that faction close and
      pending pacts/transfers between them are cancelled; joining another faction
      opens automatic embassies with the new members.
    * Embassies the players paid for themselves are never touched.
    """
    code_uid = {}
    for p_uid, p in players:
        code = str((p or {}).get("c") or "").strip().upper()
        if code and (p or {}).get("alive", True) is not False:
            code_uid[code] = safe_int(p_uid)
    uid_faction = {}
    for code, fid in faction_membership.items():
        fid = str(fid or "").lower()
        if code in code_uid and fid and fid != "neutral":
            uid_faction[code_uid[code]] = fid
    dstate = load_diplomacy()
    embassies = dstate.setdefault("embassies", [])
    now = int(time.time())
    changed = False

    def endpoints(item):
        a = embassy_endpoint_uid(item.get("from_uid") or item.get("from") or item.get("from_country") or item.get("from_code"))
        b = embassy_endpoint_uid(item.get("to_uid") or item.get("to") or item.get("to_country") or item.get("to_code"))
        return a, b

    active_pairs = set()
    for item in embassies:
        if not active_embassy(item):
            continue
        a, b = endpoints(item)
        fid = item.get("auto_faction")
        if fid and not (uid_faction.get(a) == fid and uid_faction.get(b) == fid):
            item["status"] = "closed"
            item["closed_at"] = now
            item["closed_reason"] = "faction_left"
            item.pop("pact_until", None)
            item.pop("pact_years", None)
            for bucket in ("pacts", "money_transfers"):
                for entry in dstate.get(bucket, []):
                    if {safe_int(entry.get("from")), safe_int(entry.get("to"))} == {a, b} and entry.get("status") == "pending":
                        entry["status"] = "cancelled"
                        entry["responded"] = now
            changed = True
            continue
        active_pairs.add(frozenset((a, b)))
    by_faction = {}
    for member_uid, fid in uid_faction.items():
        by_faction.setdefault(fid, []).append(member_uid)
    for fid, members in by_faction.items():
        members = sorted(members)
        for index, first in enumerate(members):
            for second in members[index + 1:]:
                pair = frozenset((first, second))
                if pair in active_pairs:
                    continue
                # A pending manual request between them is superseded by the faction embassy.
                for item in embassies:
                    if str(item.get("status", "")).strip().lower() == "pending" and set(endpoints(item)) == set(pair):
                        item["status"] = "superseded"
                        item["responded"] = now
                embassies.append({"from": first, "to": second, "status": "active", "created": now,
                                  "accepted": now, "auto_faction": fid})
                active_pairs.add(pair)
                changed = True
    if changed:
        save_diplomacy(dstate)
    return changed


def government_state_payload(player):
    if not player or not player.get("c"):
        return None
    try:
        gov = player_government(player)
        return {"type": gov, "cabinet": cabinet_payload(player, gov),
                "election": election_payload(player, research_game_year(kget), gov, election_campaign_money(player)),
                "congress": congress_payload(player, research_game_year(kget), gov, political_support_for(player.get("c"), player)),
                "regime": regime_payload(player, gov, daily_yields(player))}
    except Exception as exc:
        print(f"[government-state-error] {type(exc).__name__}: {exc}")
        return None


def crises_state_payload(uid, player, players):
    if not player or not player.get("c"):
        return None
    try:
        return crises_payload(player, uid, research_game_year(kget), players, safe_int(player.get("income_base")))
    except Exception as exc:
        print(f"[crises-state-error] {type(exc).__name__}: {exc}")
        return None


def get_api_state(uid, player, season, membership_info=None):
    # Advance political bonuses and intelligence using a fresh DB record for
    # every player. A capture can update another player's detention record during
    # this loop; never write a stale snapshot over that newer record.
    players = all_players()
    for owner_uid, owner_snapshot in players:
        owner_player = pget(owner_uid) or owner_snapshot
        if owner_player and absorb_party_bonus(owner_player):
            pset(owner_uid, owner_player)
    players = all_players()
    for owner_uid, owner_snapshot in players:
        owner_player = pget(owner_uid) or owner_snapshot
        if owner_player and refresh_intelligence(owner_uid, owner_player):
            pset(owner_uid, owner_player)
    # Reload after timed processing so the response contains all cross-country updates.
    players = all_players()
    if season == "live":
        start_game_clock(kget, kset)
    player = pget(uid) or player
    if player and (advance_national_focus(player) | advance_research(player)):
        pset(uid, player)
    player = pget(uid) or player
    factions_state = faction_state_for(uid, player, players)
    faction_membership = faction_membership_map(factions_state, players)
    try:
        if sync_faction_embassies(faction_membership, players):
            print("[faction-embassies] synced automatic faction embassies")
    except Exception as exc:
        print(f"[faction-embassies-error] {type(exc).__name__}: {exc}")
    active_countries = []
    taken_codes = []
    owners = {}

    for p_uid, p in players:
        c = str(p.get("c", "")).strip().upper()
        if not c or p.get("alive", True) is False:
            continue
        taken_codes.append(c)
        p_name = str(p.get("name", "")).strip()
        p_uname = str(p.get("username", "")).strip().lstrip("@")
        owners[c] = {"name": p_name or p_uname or "فرمانروا", "username": p_uname, "uid": p_uid}
        owners[c.lower()] = owners[c]
        if c in COUNTRIES:
            active_countries.append({
                "code": c, "uid": p_uid,
                "name_fa": COUNTRIES[c].get("name_fa", c),
                "name_en": COUNTRIES[c].get("name_en", c),
                "ruler": p_name or p_uname or COUNTRIES[c].get("leader_fa") or "فرمانروا",
                "username": p_uname,
                "faction": faction_membership.get(c, "neutral"),
                "government_type": COUNTRIES[c].get("government_type", "democracy"),
                "regime_type": COUNTRIES[c].get("regime_type", ""),
                "regime_fa": COUNTRIES[c].get("regime_fa", "نوع حکومت ثبت نشده"),
                "flag_url": COUNTRIES[c].get("flag_url", ""),
                "base_flag_url": COUNTRIES[c].get("base_flag_url", ""),
                "revolution_flags": REVOLUTION_FLAG_META.get(c, {}),
                "leader_fa": COUNTRIES[c].get("leader_fa", ""),
                "leader_title": COUNTRIES[c].get("leader_title", ""),
                "leader_img": COUNTRIES[c].get("leader_img", ""),
                "ideology": COUNTRIES[c].get("ideology", ""),
                "revolution_used": bool(COUNTRIES[c].get("revolution_used", False)),
                "revolution_path": COUNTRIES[c].get("revolution_path", ""),
                "ruling_party_fa": COUNTRIES[c].get("ruling_party_fa", ""),
                "party_popularity": party_popularity_for(c, p),
                "ruling_party": (COUNTRIES[c].get("government_type") if COUNTRIES[c].get("government_type") in (INTELLIGENCE_IDEOLOGIES | {"monarchy"}) else COUNTRIES[c].get("ideology", "")),
                "political_support": political_support_for(c, p),
                "counterintel_band": counterintel_band(intel_effective_security(p)),
                "counterintel_factor": counterintel_influence_factor(intel_effective_security(p)),
                "banned_parties": sorted(active_party_bans(c)),
                "banned_parties_until": active_party_bans(c),
            })

    catalog = military_catalog_for(player)
    economy_info = None
    if player and player.get("c"):
        clamp_power(player)
        economy_info = {
            "daily": daily_yields(player),
            "next_settlement_at": next_settlement_at(),
            "last_settlement_at": safe_int(player.get("last_settlement_at")),
            "tax_amount": tax_amount(player),
            "oil_bonus": oil_bonus_percent(player.get("buildings")),
            "server_now": int(time.time()),
        }
    detained_spies = []
    current_code = str((player or {}).get("c") or "").strip().upper()
    current_intel = intelligence_data(player or {})
    # Older captures may have a valid legacy detention mirror on the captor
    # but lack captured_by on the source roster. Use that mirror only to repair
    # the missing link; the source roster remains the canonical spy record.
    players_by_uid = {int(source_uid): source_player for source_uid, source_player in players}
    legacy_repairs = 0
    for legacy_record in current_intel.get("detained_spies", []):
        if not isinstance(legacy_record, dict):
            continue
        source_uid = safe_int(legacy_record.get("source_uid"))
        spy_id = str(legacy_record.get("id") or "")
        source_player = players_by_uid.get(source_uid)
        if not source_uid or not spy_id or not isinstance(source_player, dict):
            continue
        if str(source_player.get("c") or "").upper() == current_code:
            continue
        source_intel = intelligence_data(source_player)
        source_roster = source_intel.setdefault("spy_roster", [])
        source_spy = next((item for item in source_roster
                           if isinstance(item, dict) and str(item.get("id") or "") == spy_id), None)
        # A previous build could leave the captor's detention mirror intact
        # while losing the corresponding spy entry from the source roster.
        # Restore that exact captured spy (same ID/source UID), rather than
        # inventing a replacement or requiring Japan to still have other spies.
        if source_spy is None:
            source_spy = {
                "id": spy_id,
                "status": "detained",
                "captured_by": current_code,
                "captured_at": safe_int(legacy_record.get("captured_at")) or int(time.time()),
                "portrait": safe_int(legacy_record.get("portrait")),
                "detention_held": bool(legacy_record.get("detention_held")),
            }
            source_roster.append(source_spy)
            pset(source_uid, source_player)
            players_by_uid[source_uid] = source_player
            legacy_repairs += 1
            continue
        # Only repair a missing captor link on a spy already marked detained.
        # Do not re-detain a spy whose source record says it was released.
        if source_spy.get("status") != "detained":
            continue
        captured_by = str(source_spy.get("captured_by") or "").strip().upper()
        if not captured_by:
            source_spy["captured_by"] = current_code
            if not safe_int(source_spy.get("captured_at")) and safe_int(legacy_record.get("captured_at")):
                source_spy["captured_at"] = safe_int(legacy_record.get("captured_at"))
            if legacy_record.get("detention_held"):
                source_spy["detention_held"] = True
            pset(source_uid, source_player)
            players_by_uid[source_uid] = source_player
            legacy_repairs += 1
    if legacy_repairs:
        print(f"[intelligence-detention-migration] country={current_code} repaired={legacy_repairs}")
    # Rebuild from source rosters after repairing legacy mirror links. This
    # also keeps release/hold/execute actions attached to the original spy.
    known = set()
    for source_uid, source_player in players_by_uid.items():
        if not isinstance(source_player, dict) or str(source_player.get("c") or "").upper() == current_code:
            continue
        source_intel = intelligence_data(source_player)
        for spy in source_intel.get("spy_roster", []):
            if not isinstance(spy, dict) or spy.get("status") != "detained" or str(spy.get("captured_by") or "").upper() != current_code:
                continue
            spy_id = str(spy.get("id") or "")
            key = (spy_id, int(source_uid))
            if not spy_id or key in known:
                continue
            source_code = str(source_player.get("c") or "").upper()
            detained_spies.append({
                "id": spy_id, "source_uid": int(source_uid),
                "source_code": source_code,
                "source_name": COUNTRIES.get(source_code, {}).get("name_fa") or source_code,
                "portrait": safe_int(spy.get("portrait")),
                "captured_at": safe_int(spy.get("captured_at")),
                "detention_held": bool(spy.get("detention_held")),
            })
            known.add(key)
    if current_intel.get("detained_spies", []) != detained_spies:
        current_intel["detained_spies"] = detained_spies
        if player:
            pset(uid, player)
    return {
        "season": season,
        "uid": uid,
        "influence_rules": {"rate_per_spy": INFLUENCE_RATE_PER_SPY, "cap": INFLUENCE_CAP},
        "intel_self": {"effective_security": intel_effective_security(player or {}),
                       "alert_until": safe_int(((player or {}).get("intelligence") or {}).get("counterintel_until")),
                       "influence_factor": counterintel_influence_factor(intel_effective_security(player or {}))},
        "newspaper": news_payload(kget),
        "detained_spies": detained_spies,
        "p": player,
        "economy_info": economy_info,
        "army_templates": {k: {**{kk: vv for kk, vv in v.items() if kk != "classes"}, "classes": list(v["classes"])} for k, v in ARMY_TEMPLATES.items()},
        "army_equipment": {item_id: equipment_class(item) for item_id, item in catalog.items() if equipment_class(item)},
        "revolution": revolution_status(player) if player else None,
        "government": government_state_payload(player),
        "trade": trade_mod.trade_payload(trade_context(), uid, player) if player and player.get("c") else None,
        "crises": crises_state_payload(uid, player, players),
        "starting_profiles": public_profiles(COUNTRIES.keys()),
        "taken": taken_codes,
        "owners": owners,
        "active_countries": active_countries,
        "diplomacy": diplomacy_state_for(uid),
        "factions": factions_state,
        "world_events": world_events_snapshot(uid, player, year_info(kget)["year"], kget, pget),
        "economy_buildings": ECONOMY_BUILDINGS,
        "military_catalog": catalog,
        "resource_types": RESOURCE_TYPES,
        "tech_tree": tech_tree_payload((player or {}).get("c")),
        "game_year": year_info(kget),
        "research_slots": research_slots(player) if player else 0,
        "research_bonus": {b["id"]: focus_research_bonus(player, b["id"]) for b in TECH_BRANCHES} if player else {},
        "focus_tree": focus_tree_payload(),
        "building_tech": BUILDING_TECH,
        "bg_music": BACKGROUND_MUSIC_URL,
        "membership": membership_info or {"ok": True, "missing": [], "channels": REQUIRED_CHANNELS},
        "required_channels": REQUIRED_CHANNELS,
    }


async def health_handler(request):
    # Liveness only: never touch the database here, or a DB outage could make Render
    # restart an otherwise healthy process. database_configured is not a DB health check.
    return web.json_response({
        "status": "ok",
        "app": "bk_ww2",
        "uptime_seconds": max(0, int(time.monotonic() - PROCESS_STARTED_MONOTONIC)),
        "database_configured": bool(os.environ.get("DATABASE_URL", "").strip()),
    })


def is_allowed_api_origin(request):
    """Allow same-host browser requests and explicitly configured trusted origins."""
    origin = str(request.headers.get("Origin") or "").strip()
    if not origin:
        return True

    try:
        from urllib.parse import urlsplit
        parsed = urlsplit(origin)
        if parsed.scheme not in {"http", "https"} or not parsed.netloc:
            return False
        if parsed.username or parsed.password or parsed.path not in {"", "/"} or parsed.query or parsed.fragment:
            return False
        origin_host = parsed.netloc.lower()
    except ValueError:
        return False

    if origin_host == str(request.host).lower():
        return True

    configured = {
        item.strip().rstrip("/").lower()
        for item in os.environ.get("BK_ALLOWED_ORIGINS", "").split(",")
        if item.strip()
    }
    return origin.rstrip("/").lower() in configured


async def options_handler(request):
    origin = str(request.headers.get("Origin") or "").strip()
    if not is_allowed_api_origin(request):
        return web.json_response({"err": "مبدأ درخواست مجاز نیست.", "origin_not_allowed": True}, status=403)

    resp = web.Response(status=204)
    if origin:
        resp.headers["Access-Control-Allow-Origin"] = origin
        resp.headers["Vary"] = "Origin"
    resp.headers["Access-Control-Allow-Headers"] = "Content-Type, Authorization"
    resp.headers["Access-Control-Allow-Methods"] = "POST, OPTIONS"
    resp.headers["Access-Control-Max-Age"] = "600"
    return resp


FIX_TAG = '<script src="/static/bk_fix.js?v=20261224sessions1"></script>'


_INDEX_CACHE = {"mtime": None, "html": ""}
_GEO_CACHE = {"mtime": None, "body": b""}


async def index_handler(request):
    target = INDEX_PATH if os.path.exists(INDEX_PATH) else "index.html"
    if not os.path.exists(target):
        return web.Response(text="index.html not found on server", status=404)
    headers = {
        "Cache-Control": "no-cache, no-store, must-revalidate, max-age=0",
        "Pragma": "no-cache",
        "Expires": "0",
    }
    try:
        mtime = os.path.getmtime(target)
        if _INDEX_CACHE["mtime"] != mtime:
            with open(target, "r", encoding="utf-8") as fh:
                html = fh.read()
            if "bk_fix.js" not in html:
                match = re.search(r"<head[^>]*>", html, re.I)
                html = (html[:match.end()] + FIX_TAG + html[match.end():]) if match else (FIX_TAG + html)
            _INDEX_CACHE.update(mtime=mtime, html=html)
        html = _INDEX_CACHE["html"]
    except OSError as exc:
        print(f"[index-read-error] {exc}")
        resp = web.FileResponse(target)
        resp.headers.update(headers)
        return resp
    resp = web.Response(text=html, content_type="text/html", charset="utf-8", headers=headers)
    resp.enable_compression()
    return resp


async def geojson_handler(request):
    target = GEOJSON_PATH if os.path.exists(GEOJSON_PATH) else "world_geo.json"
    if not os.path.exists(target):
        return web.json_response({"error": "world_geo.json not found"}, status=404)
    mtime = os.path.getmtime(target)
    if _GEO_CACHE["mtime"] != mtime:
        with open(target, "rb") as fh:
            _GEO_CACHE.update(mtime=mtime, body=fh.read())
    resp = web.Response(body=_GEO_CACHE["body"], content_type="application/json",
                        headers={"Cache-Control": "public, max-age=3600"})
    resp.enable_compression()
    return resp


async def catalog_handler(request):
    # Public, read-only game catalog. Include revolution metadata here as well as
    # in active-country state: the revolution screen reads its country from this catalog.
    catalog_countries = {
        code: {
            **country,
            "revolution_flags": REVOLUTION_FLAG_META.get(code, {}),
        }
        for code, country in COUNTRIES.items()
    }
    return web.json_response({
        "countries": catalog_countries,
        "factions": FACTIONS,
        "ideologies": IDEOLOGIES,
        "default_music": BACKGROUND_MUSIC_URL
    })


async def revolution_flag_handler(request):
    code = str(request.match_info.get("code") or "").upper()
    government = str(request.match_info.get("government") or "").lower()
    country = COUNTRIES.get(code)
    if not country or government not in REVOLUTION_RULES:
        return web.Response(status=404, text="Flag not found")
    flag_meta = REVOLUTION_FLAG_META.get(code, {}).get(government)
    target = (flag_meta or {}).get("url") or ""
    if target.startswith("static/"):
        target = "/" + target
    if not target:
        return web.Response(status=404, text="No documented flag available")
    raise web.HTTPFound(target)


async def revolution_leader_handler(request):
    government = str(request.match_info.get("government") or "").lower()
    if government not in REVOLUTION_RULES:
        return web.Response(status=404, text="Leader emblem not found")
    colors = {"communism": "#ef4444", "fascism": "#c49a43", "democracy": "#38bdf8"}
    color = colors[government]
    svg = (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 240 240">'
        '<circle cx="120" cy="120" r="112" fill="#0b1728" stroke="' + color + '" stroke-width="8"/>'
        '<circle cx="120" cy="84" r="38" fill="' + color + '" opacity=".9"/>'
        '<path d="M48 204c6-45 34-68 72-68s66 23 72 68" fill="' + color + '" opacity=".9"/>'
        '<path d="M32 218h176" stroke="#e2e8f0" stroke-opacity=".45" stroke-width="4"/>'
        '</svg>'
    )
    return web.Response(text=svg, content_type="image/svg+xml", headers={"Cache-Control": "public, max-age=3600"})


def _intel_seal_svg(code):
    """Generated seal for intelligence agencies that have no verified public logo."""
    import html as _html
    country = COUNTRIES.get(code, {})
    name = str(country.get("name_en") or code).upper()
    name = "".join(ch for ch in name if ch.isalnum() or ch in " -.'")[:28]
    faction = str(country.get("faction") or "neutral").lower()
    accent = {"axis": "#9f1d1d", "allies": "#1d4ed8", "comintern": "#b91c1c", "coprosperity": "#b45309"}.get(faction, "#0f766e")
    ring_text = _html.escape(f"NATIONAL INTELLIGENCE SERVICE \u2022 {name} \u2022")
    stars = "".join(
        f'<circle cx="{120 + 70 * math.cos(math.radians(a)):.1f}" cy="{120 + 70 * math.sin(math.radians(a)):.1f}" r="2.4" fill="#e3bd6a"/>'
        for a in range(0, 360, 20)
    )
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 240 240">'
        '<defs><radialGradient id="g" cx="50%" cy="40%" r="60%"><stop offset="0" stop-color="#1e2f4d"/><stop offset="1" stop-color="#08101e"/></radialGradient>'
        '<path id="r" d="M120 120 m-92 0 a92 92 0 1 1 184 0 a92 92 0 1 1 -184 0"/></defs>'
        '<circle cx="120" cy="120" r="116" fill="#e3bd6a"/><circle cx="120" cy="120" r="110" fill="url(#g)"/>'
        '<circle cx="120" cy="120" r="78" fill="none" stroke="#e3bd6a" stroke-width="2"/>'
        '<text font-family="Georgia,serif" font-size="14" font-weight="700" letter-spacing="2.2" fill="#e3bd6a"><textPath href="#r" startOffset="0">' + ring_text + '</textPath></text>'
        + stars +
        '<circle cx="120" cy="120" r="58" fill="' + accent + '" stroke="#e3bd6a" stroke-width="3"/>'
        '<path d="M120 70l8.5 26h27.5l-22.2 16 8.5 26L120 122l-22.3 16 8.5-26L84 96h27.5z" fill="#f8e7b9" opacity=".95"/>'
        '<text x="120" y="172" text-anchor="middle" font-family="Georgia,serif" font-size="22" font-weight="700" fill="#f8fafc" letter-spacing="3">' + _html.escape(code) + '</text>'
        '</svg>'
    )


async def intel_seal_handler(request):
    code = str(request.match_info.get("code") or "").upper()[:4]
    if code not in COUNTRIES:
        return web.Response(status=404, text="Seal not found")
    return web.Response(text=_intel_seal_svg(code), content_type="image/svg+xml", headers={"Cache-Control": "public, max-age=86400"})


def apply_api_security_headers(response):
    """Prevent personalized game/API responses from being cached by browsers or proxies."""
    response.headers["Cache-Control"] = "no-store"
    response.headers["Pragma"] = "no-cache"
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["Referrer-Policy"] = "no-referrer"
    return response


async def api_handler(request):
    """Apply pre-authentication IP limits before parsing or processing API actions."""
    client_ip = trusted_api_client_ip(request.headers)
    if client_ip:
        ip_allowed, ip_retry_after = consume_api_ip_rate_limit(client_ip)
        if not ip_allowed:
            response = web.json_response(
                {
                    "ok": False,
                    "err": "تعداد درخواست‌ها از این شبکه بیش از حد مجاز است؛ کمی بعد دوباره تلاش کنید.",
                    "rate_limited": True,
                    "rate_limit_scope": "ip",
                    "retry_after": ip_retry_after,
                },
                status=429,
            )
            response.headers["Retry-After"] = str(ip_retry_after)
            return apply_api_security_headers(response)

    if not is_allowed_api_origin(request):
        return apply_api_security_headers(web.json_response(
            {"err": "مبدأ درخواست مجاز نیست.", "origin_not_allowed": True}, status=403
        ))
    try:
        response = await _api_handler_impl(request)
        origin = str(request.headers.get("Origin") or "").strip()
        if origin:
            response.headers["Access-Control-Allow-Origin"] = origin
            response.headers["Vary"] = "Origin"
        return apply_api_security_headers(response)
    except web.HTTPException:
        raise
    except Exception as exc:
        import traceback
        traceback.print_exc()
        print(f"[api-error] action={request.match_info.get('a', 'state')} {type(exc).__name__}: {exc}")
        try:
            season = kget("season", "pick")
        except Exception:
            season = ""
        return apply_api_security_headers(web.json_response(
            {"err": "خطای موقت سرور؛ چند لحظه بعد دوباره تلاش کنید.", "server_error": True,
             "s": {"season": season}}, status=500
        ))


async def _api_handler_impl(request):
    if request.content_type != "application/json":
        return web.json_response(
            {"err": "نوع محتوای درخواست باید application/json باشد.", "invalid_json": True},
            status=400,
        )

    # Read in bounded chunks so both Content-Length and chunked requests are
    # subject to the same API-specific limit before JSON parsing/authentication.
    raw_body = bytearray()
    try:
        async for chunk in request.content.iter_chunked(API_BODY_READ_CHUNK_BYTES):
            raw_body.extend(chunk)
            if len(raw_body) > API_MAX_BODY_BYTES:
                return web.json_response(
                    {
                        "ok": False,
                        "err": "حجم درخواست بیش از حد مجاز است.",
                        "payload_too_large": True,
                        "max_bytes": API_MAX_BODY_BYTES,
                    },
                    status=413,
                )
        body = json.loads(bytes(raw_body))
    except Exception:
        return web.json_response(
            {"err": "بدنهٔ درخواست باید JSON معتبر باشد.", "invalid_json": True},
            status=400,
        )

    if not isinstance(body, dict):
        return web.json_response(
            {"err": "ساختار بدنهٔ درخواست نامعتبر است.", "invalid_body": True},
            status=400,
        )

    action = request.match_info.get("a", "state")

    if action == "session":
        if not SECURE_SESSIONS_ENABLED:
            return web.json_response(
                {"ok": False, "err": "نشست امن هنوز فعال نشده است.", "secure_sessions_disabled": True},
                status=404,
            )
        init_data = str(body.get("init") or "")
        user = auth(init_data)
        if not init_data or not isinstance(user, dict) or not str(user.get("id", "")).isdigit():
            return web.json_response({"err": "داده‌های ورود تلگرام نامعتبر است."}, status=401)
        try:
            fields = dict(parse_qsl(init_data, keep_blank_values=True, max_num_fields=64))
            auth_timestamp = int(fields.get("auth_date", ""))
            canonical_init_data = "\n".join(
                f"{key}={value}" for key, value in sorted(fields.items())
            )
        except (TypeError, ValueError):
            return web.json_response({"err": "زمان اعتبار دادهٔ تلگرام نامعتبر است."}, status=401)
        now = int(time.time())
        init_data_expires_at = auth_timestamp + 24 * 60 * 60
        expires_at = min(now + AUTH_SESSION_TTL_SECONDS, init_data_expires_at)
        if expires_at <= now:
            return web.json_response({"err": "اعتبار ورود تلگرام به پایان رسیده است."}, status=401)
        rate_allowed, retry_after = consume_api_rate_limit(int(user["id"]))
        if not rate_allowed:
            response = web.json_response(
                {"ok": False, "err": "تعداد درخواست‌ها بیش از حد مجاز است؛ کمی بعد دوباره تلاش کنید.",
                 "rate_limited": True, "retry_after": retry_after},
                status=429,
            )
            response.headers["Retry-After"] = str(retry_after)
            return response
        raw_session_token = secrets.token_urlsafe(32)
        session_hash = hashlib.sha256(raw_session_token.encode("utf-8")).hexdigest()
        init_data_hash = hashlib.sha256(canonical_init_data.encode("utf-8")).hexdigest()
        created = create_auth_session(
            session_hash, init_data_hash, int(user["id"]), now, expires_at, init_data_expires_at
        )
        if not created:
            return web.json_response(
                {"ok": False, "err": "این دادهٔ ورود قبلاً استفاده شده است؛ بازی را دوباره از ربات باز کنید.",
                 "init_data_replayed": True},
                status=409,
            )
        response = web.json_response({
            "ok": True, "session_token": raw_session_token, "expires_at": expires_at,
            "token_type": "Bearer",
        })
        response.headers["Cache-Control"] = "no-store"
        response.headers["Pragma"] = "no-cache"
        return response

    if SECURE_SESSIONS_ENABLED:
        authorization = str(request.headers.get("Authorization") or "").strip()
        scheme, separator, raw_token = authorization.partition(" ")
        session_uid = None
        if separator and scheme.lower() == "bearer" and raw_token.strip():
            token_hash = hashlib.sha256(raw_token.strip().encode("utf-8")).hexdigest()
            session_uid = get_auth_session(token_hash, int(time.time()))
        user = {"id": session_uid} if session_uid is not None else None
    else:
        user = auth(body.get("init", ""))

    if not isinstance(user, dict) or not str(user.get("id", "")).isdigit():
        return web.json_response({"err": "نشست ورود معتبر نیست؛ بازی را دوباره از ربات باز کنید."}, status=401)

    uid = int(user["id"])
    rate_allowed, retry_after = consume_api_rate_limit(uid)
    if not rate_allowed:
        response = web.json_response(
            {
                "ok": False,
                "err": "تعداد درخواست‌ها بیش از حد مجاز است؛ کمی بعد دوباره تلاش کنید.",
                "rate_limited": True,
                "retry_after": retry_after,
            },
            status=429,
        )
        response.headers["Retry-After"] = str(retry_after)
        return response
    supported_actions = {
        "state", "check_membership", "feedback_submit", "world_event_join",
        "cabinet_appoint", "cabinet_dismiss", "election_endorse", "election_campaign",
        "trade_propose", "trade_accept", "trade_decline", "trade_cancel",
        "regime_action", "congress_propose", "congress_lobby", "congress_repeal",
        "crisis_respond", "crisis_donate", "economy_build", "economy_tax", "economy_bank",
        "army_train", "army_disband", "party_ban", "party_campaign",
        "military_purchase", "military_factory_build", "war_declare", "declare_war",
        "start_war", "attack_country", "war_attack", "research_start", "research_cancel",
        "national_focus", "national_focus_cancel", "revolution", "embassy_request",
        "embassy_respond", "embassy_close", "diplomacy_transfer",
        "diplomacy_money_respond", "diplomacy_pact", "diplomacy_pact_respond",
        "statement", "pick", "claim",
    }
    if action not in supported_actions and not action.startswith(("faction_", "intelligence_")):
        return web.json_response(
            {"ok": False, "err": "عملیات API ناشناخته است.", "unknown_action": True},
            status=404,
        )
    season = kget("season", "pick")

    # Check channels membership
    is_member, missing_channels = await check_user_membership(uid, force=(action == "check_membership"))
    membership_info = {"ok": is_member, "missing": missing_channels, "channels": REQUIRED_CHANNELS}

    if action == "check_membership":
        return web.json_response({
            "ok": is_member,
            "missing": missing_channels,
            "channels": REQUIRED_CHANNELS,
            "s": get_api_state(uid, pget(uid), season, membership_info)
        })

    if not is_member:
        return web.json_response({
            "err": "برای ورود به بازی باید در @burnt_kingdoms و @bk_chatt عضو باشید.",
            "must_join": True, "missing": missing_channels, "channels": REQUIRED_CHANNELS,
            "s": get_api_state(uid, pget(uid), season, membership_info)
        }, status=403)

    # The waiting and country-pick phases must not expose management APIs.
    if season != "live" and action not in {"state", "pick", "claim", "feedback_submit"}:
        phase_message = "امکانات مدیریت کشور پس از آغاز رسمی سیزن فعال می‌شوند."
        return web.json_response({
            "ok": False, "err": phase_message, "season_locked": True,
            "s": get_api_state(uid, pget(uid), season, membership_info)
        }, status=409)

    async with ACTION_LOCK:
        player = pget(uid)
        if player is None:
            # Remember everyone who opens the Mini App, so an admin can assign a
            # country with /assign @username after the season has started.
            pset(uid, {
                "c": "", "alive": True, "created_at": int(time.time()),
                "name": f"{user.get('first_name', '')} {user.get('last_name', '')}".strip(),
                "username": str(user.get("username", "")).strip().lstrip("@"),
            })
        elif not player.get("c"):
            fresh_username = str(user.get("username", "")).strip().lstrip("@")
            if fresh_username and fresh_username != player.get("username"):
                player["username"] = fresh_username
                pset(uid, player)
        world_events_process(year_info(kget)["year"], kget, kset, pget, pset, on_resolved=queue_world_event_announcement)
        try:
            trade_mod.tick(trade_context())
        except Exception as exc:
            print(f"[trade-tick-error] {exc}")
        player = pget(uid) or player
        if player and absorb_party_bonus(player):
            pset(uid, player)
        error = None
        pending_player_updates = {}
        pending_notifications = []
        diplomacy_changed = False

        if action == "state":
            if player and player.get("c"):
                changed = ensure_economy(player)
                changed = apply_daily_economy(player) or changed
                changed = refresh_election(player) or changed
                changed = refresh_crises(player) or changed
                if changed:
                    pset(uid, player)

        elif action == "feedback_submit":
            kind = str(body.get("kind") or "").strip().lower()
            message = str(body.get("text") or "").strip()
            allowed_kinds = {"bug": "گزارش باگ", "criticism": "انتقاد", "suggestion": "پیشنهاد"}
            if kind not in allowed_kinds:
                error = "ابتدا نوع پیام را انتخاب کنید."
            elif len(message) < 10 or len(message) > 1500:
                error = "متن باید بین ۱۰ تا ۱۵۰۰ نویسه باشد."
            else:
                try:
                    feedback_items = json.loads(kget("player_feedback", "[]") or "[]")
                    if not isinstance(feedback_items, list):
                        feedback_items = []
                except (TypeError, ValueError):
                    feedback_items = []
                now = int(time.time())
                previous = next((item for item in reversed(feedback_items) if safe_int(item.get("uid")) == uid), None)
                if previous and now - safe_int(previous.get("created_at")) < 300:
                    error = "برای ثبت پیام بعدی، پنج دقیقه صبر کنید."
                else:
                    feedback_items.append({
                        "uid": uid, "username": str(user.get("username") or ""),
                        "country_code": str((player or {}).get("c") or ""),
                        "kind": kind, "kind_fa": allowed_kinds[kind],
                        "text": message, "created_at": now,
                    })
                    kset("player_feedback", json.dumps(feedback_items[-500:], ensure_ascii=False))
                    print("[player-feedback] {} received from uid={} country={}".format(allowed_kinds[kind], uid, (player or {}).get("c") or "-"))

        elif action == "world_event_join":
            if not player or not player.get("c"):
                error = "ابتدا باید کشور خود را انتخاب کنید."
            elif player.get("alive", True) is False:
                error = "کشور شما از بازی خارج شده است."
            else:
                error = world_event_join(uid, player, body, year_info(kget)["year"], kget, kset)
                if error is None:
                    pset(uid, player)

        elif action in ("cabinet_appoint", "cabinet_dismiss", "election_endorse", "election_campaign"):
            if not player or not player.get("c"):
                error = "ابتدا باید یک کشور انتخاب کنید."
            elif player.get("alive", True) is False:
                error = "کشور شما از بازی خارج شده است."
            else:
                apply_daily_economy(player)
                if action.startswith("cabinet_"):
                    error = cabinet_action(player, body, action, player_government(player), safe_float)
                elif player_government(player) != "democracy":
                    error = "انتخابات فقط در کشورهای دموکراسی برگزار می‌شود."
                else:
                    refresh_election(player)
                    error = election_action(player, body, action, research_game_year(kget), safe_float, safe_int,
                                            election_campaign_money(player))
                if error is None:
                    pset(uid, player)

        elif action in ("trade_propose", "trade_accept", "trade_decline", "trade_cancel"):
            if not player or not player.get("c"):
                error = "ابتدا باید یک کشور انتخاب کنید."
            elif player.get("alive", True) is False:
                error = "کشور شما از بازی خارج شده است."
            else:
                apply_daily_economy(player)
                pset(uid, player)
                error, touched = trade_mod.trade_action(trade_context(), uid, player, action, body)
                for touched_uid, touched_player in touched.items():
                    pset(touched_uid, touched_player)
                player = pget(uid) or player

        elif action == "regime_action":
            if not player or not player.get("c"):
                error = "ابتدا باید یک کشور انتخاب کنید."
            elif player.get("alive", True) is False:
                error = "کشور شما از بازی خارج شده است."
            else:
                apply_daily_economy(player)
                error = regime_action(player, body, player_government(player), daily_yields(player))
                if error is None:
                    pset(uid, player)

        elif action in ("congress_propose", "congress_lobby", "congress_repeal", "crisis_respond", "crisis_donate"):
            if not player or not player.get("c"):
                error = "ابتدا باید یک کشور انتخاب کنید."
            elif player.get("alive", True) is False:
                error = "کشور شما از بازی خارج شده است."
            elif action.startswith("congress_"):
                if player_government(player) != "democracy":
                    error = "کنگره فقط در کشورهای دموکراسی فعال است."
                else:
                    apply_daily_economy(player)
                    error = congress_action(player, body, action, research_game_year(kget),
                                            political_support_for(player.get("c"), player), safe_float)
                    if error is None:
                        pset(uid, player)
            elif action == "crisis_respond":
                apply_daily_economy(player)
                error = crisis_respond(player, body, safe_float, safe_int, safe_int(player.get("income_base")))
                if error is None:
                    pset(uid, player)
            else:
                victim_uid = str(body.get("target_uid") or "").strip()
                victim = pget(int(victim_uid)) if victim_uid.isdigit() else None
                if not victim or not victim.get("c"):
                    error = "کشور درخواست‌کننده پیدا نشد."
                else:
                    error = crisis_donate(player, uid, victim, victim_uid, body, safe_float, safe_int,
                                          safe_int(player.get("income_base")))
                    if error is None:
                        pset(uid, player)
                        pset(int(victim_uid), victim)

        elif action in ("economy_build", "economy_tax", "economy_bank"):
            if not player or not player.get("c"):
                error = "ابتدا باید یک کشور انتخاب کنید."
            elif player.get("alive", True) is False:
                error = "کشور شما به‌دلیل بحران اقتصادی یا اجتماعی از بازی خارج شده است."
            else:
                changed = apply_daily_economy(player)
                error = economy_action(player, action, body)
                if error is None or changed:
                    pset(uid, player)

        elif action in ("army_train", "army_disband"):
            if not player or not player.get("c"):
                error = "ابتدا باید یک کشور انتخاب کنید."
            elif player.get("alive", True) is False:
                error = "کشور شما از بازی خارج شده است."
            elif season != "live":
                error = "آموزش یگان پس از آغاز رسمی سیزن فعال می‌شود."
            else:
                changed = apply_daily_economy(player)
                error = army_train(player, body) if action == "army_train" else army_disband(player, body)
                if error is None or changed:
                    pset(uid, player)

        elif action == "party_ban":
            if not player or not player.get("c"):
                error = "ابتدا باید کشور خود را انتخاب کنید."
            elif player.get("alive", True) is False:
                error = "کشور شما از بازی خارج شده است."
            elif season != "live":
                error = "ممنوعیت احزاب پس از آغاز رسمی سیزن فعال می‌شود."
            else:
                changed = apply_daily_economy(player)
                error = party_ban(player, body)
                if error is None or changed:
                    pset(uid, player)

        elif action == "party_campaign":
            if not player or not player.get("c"):
                error = "ابتدا باید یک کشور انتخاب کنید."
            elif player.get("alive", True) is False:
                error = "کشور شما از بازی خارج شده است."
            elif season != "live":
                error = "کمپین سیاسی پس از آغاز رسمی سیزن فعال می‌شود."
            else:
                changed = apply_daily_economy(player)
                error = party_campaign(player, body)
                if error is None or changed:
                    pset(uid, player)

        elif action == "military_purchase":
            error = "سیاست خرید تجهیزات لغو شده است؛ برای هر محصول نظامی کارخانه بسازید تا روزانه تولید شود."

        elif action == "military_factory_build":
            if not player or not player.get("c"):
                error = "ابتدا باید یک کشور انتخاب کنید."
            elif player.get("alive", True) is False:
                error = "کشور شما از بازی خارج شده است."
            elif season != "live":
                error = "ساخت کارخانهٔ نظامی پس از آغاز رسمی سیزن فعال می‌شود."
            else:
                changed = apply_daily_economy(player)
                error = military_factory_build(player, body)
                if error is None or changed:
                    pset(uid, player)


        elif action in {"war_declare", "declare_war", "start_war", "attack_country", "war_attack"}:
            target_code = str(body.get("target_code") or body.get("country") or body.get("target") or "").strip().upper()
            source_code = str((player or {}).get("c") or "").strip().upper()
            if not player or not source_code or not target_code:
                error = "کشور مبدأ یا مقصد معتبر نیست."
            elif any(source_code in group.get("member_codes", []) and target_code in group.get("member_codes", [])
                     for group in load_faction_system().get("factions", {}).values()):
                error = "کشورهای عضو یک فکشن نمی‌توانند به یکدیگر اعلام جنگ کنند."
            else:
                error = "سامانه نبرد هنوز در این نسخه فعال نشده است."
        elif action.startswith("faction_"):
            if not player or not player.get("c"):
                error = "ابتدا باید کشور خود را انتخاب کنید."
            elif player.get("alive", True) is False:
                error = "کشور شما از بازی خارج شده است."
            elif season != "live":
                error = "سامانه جناح‌ها پس از آغاز رسمی سیزن فعال می‌شود."
            else:
                error = faction_action(uid, player, action, body)
                if error is None:
                    pset(uid, player)

        elif action.startswith("intelligence_"):
            if not player or not player.get("c"):
                error = "ابتدا باید یک کشور انتخاب کنید."
            elif player.get("alive", True) is False:
                error = "کشور شما از بازی خارج شده است."
            elif season != "live":
                error = "سازمان اطلاعاتی پس از آغاز رسمی سیزن قابل استفاده است."
            else:
                error = intelligence_action(uid, player, action, body)
                pset(uid, player)

        elif action in ("research_start", "research_cancel"):
            if not player or not player.get("c"):
                error = "ابتدا باید یک کشور انتخاب کنید."
            elif player.get("alive", True) is False:
                error = "کشور شما از بازی خارج شده است."
            elif season != "live":
                error = "پژوهش پس از آغاز رسمی سیزن فعال می‌شود."
            else:
                changed = apply_daily_economy(player)
                error = research_action(
                    player, action, body, research_game_year(kget),
                    lambda: safe_int(player.get("money")),
                    lambda value: player.__setitem__("money", max(0, safe_int(value))),
                )
                if error is None or changed:
                    pset(uid, player)

        elif action in ("national_focus", "national_focus_cancel"):
            if not player or not player.get("c"):
                error = "ابتدا باید یک کشور انتخاب کنید."
            elif player.get("alive", True) is False:
                error = "کشور شما از بازی خارج شده است."
            else:
                error = national_focus_action(player, body, action)
                if error is None:
                    pset(uid, player)

        elif action == "revolution":
            if not player or not player.get("c"):
                error = "ابتدا باید یک کشور انتخاب کنید."
            elif season != "live":
                error = "انقلاب فقط پس از آغاز رسمی سیزن قابل انجام است."
            elif player.get("alive", True) is False:
                error = "کشور شما از بازی خارج شده است."
            else:
                changed = apply_daily_economy(player)
                if player.get("alive", True) is False:
                    error = "کشور شما پس از محاسبه اقتصاد روزانه از بازی خارج شده است."
                else:
                    error = perform_revolution(uid, player, body)
                if error is None or changed:
                    pset(uid, player)

        elif action in ("embassy_request", "embassy_respond", "embassy_close", "diplomacy_transfer", "diplomacy_money_respond", "diplomacy_pact", "diplomacy_pact_respond"):
            if not player or not player.get("c"):
                error = "ابتدا باید کشور خود را انتخاب کنید."
            elif player.get("alive", True) is False:
                error = "کشور شما از بازی خارج شده است."
            else:
                _players = all_players()
                sync_faction_embassies(faction_membership_map(faction_state_for(uid, player, _players), _players), _players)
                dstate = load_diplomacy()
                dstate.setdefault("embassies", [])
                dstate.setdefault("pacts", [])
                now = int(time.time())
                if action == "embassy_request":
                    target_code = str(body.get("country", "")).upper()
                    target_uid, target = find_player_by_country(target_code)
                    if not target_uid or target_uid == uid or not target or target.get("alive", True) is False:
                        error = "کشور مقصد معتبر یا فعال نیست."
                    elif any(active_embassy(e) and same_embassy_pair(e, uid, target_uid) for e in dstate["embassies"]):
                        error = "سفارت متقابل با این کشور از قبل برقرار است."
                    elif any(str(e.get("status", "")).strip().lower() == "pending" and same_embassy_pair(e, uid, target_uid) for e in dstate["embassies"]):
                        error = "درخواست سفارت با این کشور قبلاً ارسال شده یا از طرف آن کشور منتظر پاسخ شماست."
                    else:
                        dstate["embassies"].append({"from": uid, "to": target_uid, "status": "pending", "created": now})
                        diplomacy_changed = True
                        # Embassy requests are delivered only through the in-app Announcements panel.
                        print(f"[embassy-request] from={uid} to={target_uid} status=pending")
                elif action == "embassy_close":
                    target_uid = safe_int(body.get("target_uid"))
                    target = pget(target_uid)
                    relation = next((e for e in dstate["embassies"]
                        if active_embassy(e) and same_embassy_pair(e, uid, target_uid)), None)
                    if not target_uid or target_uid == uid or not target or not relation:
                        error = "سفارت فعالی میان دو کشور پیدا نشد."
                    elif relation.get("auto_faction"):
                        error = "سفارت میان اعضای یک جناح خودکار است و فقط با خروج از جناح بسته می‌شود."
                    else:
                        relation["status"] = "closed"
                        relation["closed_at"] = now
                        relation["closed_by"] = uid
                        for proposal in dstate.get("pacts", []):
                            if same_user_pair(proposal, uid, target_uid) and proposal.get("status") == "pending":
                                proposal["status"] = "cancelled"
                                proposal["responded"] = now
                        for transfer in dstate.get("money_transfers", []):
                            if same_user_pair(transfer, uid, target_uid) and transfer.get("status") == "pending":
                                transfer["status"] = "cancelled"
                                transfer["responded"] = now
                        diplomacy_changed = True
                        pending_notifications.append((target_uid, f"🏛 کشور {player.get('c')} سفارت متقابل را تعطیل کرد. پیمان‌ها و درخواست‌های در انتظار این رابطه نیز لغو شدند."))
                elif action == "embassy_respond":
                    sender_uid = safe_int(body.get("from"))
                    decision = str(body.get("decision", ""))
                    req = next((e for e in dstate["embassies"] if embassy_endpoint_uid(e.get("from_uid") or e.get("from") or e.get("from_country") or e.get("from_code")) == safe_int(sender_uid) and embassy_endpoint_uid(e.get("to_uid") or e.get("to") or e.get("to_country") or e.get("to_code")) == safe_int(uid) and str(e.get("status", "")).strip().lower() == "pending"), None)
                    sender = pget(sender_uid) if req else None
                    if not req or decision not in ("accept", "decline"):
                        error = "درخواست سفارت معتبر نیست یا قبلاً پاسخ داده شده است."
                    elif decision == "decline":
                        req["status"] = "declined"
                        req["responded"] = now
                        diplomacy_changed = True
                        pending_notifications.append((sender_uid, f"🏛 درخواست سفارت متقابل شما توسط کشور {player.get('c')} رد شد."))
                    elif not sender or safe_int(sender.get("money")) < EMBASSY_MONEY_COST or safe_int(player.get("money")) < EMBASSY_MONEY_COST or safe_int(sender.get("power")) < EMBASSY_POWER_COST or safe_int(player.get("power")) < EMBASSY_POWER_COST:
                        error = "برای تأسیس سفارت، هر دو کشور باید ۵٬۰۰۰ دلار و ۵ واحد قدرت سیاسی داشته باشند."
                    else:
                        sender["money"] -= EMBASSY_MONEY_COST
                        player["money"] -= EMBASSY_MONEY_COST
                        sender["power"] -= EMBASSY_POWER_COST
                        player["power"] -= EMBASSY_POWER_COST
                        pending_player_updates[sender_uid] = sender
                        req["status"] = "active"
                        req["responded"] = now
                        diplomacy_changed = True
                        pending_notifications.append((sender_uid, f"🏛 درخواست سفارت متقابل شما توسط کشور {player.get('c')} پذیرفته شد."))
                elif action == "diplomacy_transfer":
                    target_uid = safe_int(body.get("target_uid"))
                    amount = safe_int(body.get("amount"))
                    note = str(body.get("note", "")).strip()[:300]
                    target = pget(target_uid)
                    relation = any(active_embassy(e) and same_embassy_pair(e, uid, target_uid) for e in dstate["embassies"])
                    if not target or target_uid == uid or target.get("alive", True) is False or safe_int(target.get("buildings", {}).get("bank")) < 1 or safe_int(player.get("buildings", {}).get("bank")) < 1:
                        error = "برای انتقال پول، هر دو کشور باید بانک فعال داشته باشند."
                    elif not relation:
                        error = "ابتدا باید سفارت متقابل برقرار شود."
                    elif not 1000 <= amount <= 100000 or safe_int(player.get("money")) < amount:
                        error = "مبلغ انتقال باید بین ۱٬۰۰۰ تا ۱۰۰٬۰۰۰ دلار و در حد موجودی خزانه باشد."
                    elif len(note) < 5:
                        error = "توضیح درخواست انتقال حداقل ۵ نویسه باشد."
                    elif any(x.get("status") == "pending" and safe_int(x.get("from")) == safe_int(uid) and safe_int(x.get("to")) == safe_int(target_uid) for x in dstate.get("money_transfers", [])):
                        error = "برای این کشور درخواست انتقال وجه در انتظار پاسخ دارید."
                    else:
                        dstate.setdefault("money_transfers", []).append({"from": uid, "to": target_uid, "amount": amount, "note": note, "status": "pending", "created": now})
                        diplomacy_changed = True
                        pending_notifications.append((target_uid, f"💰 کشور {player.get('c')} درخواست انتقال {amount:,} دلار فرستاده است. برای تأیید یا رد، بخش اعلانات مینی‌اپ را باز کنید."))
                elif action == "diplomacy_money_respond":
                    sender_uid = safe_int(body.get("from"))
                    decision = str(body.get("decision", ""))
                    transfer = next((x for x in dstate.get("money_transfers", []) if safe_int(x.get("from")) == safe_int(sender_uid) and safe_int(x.get("to")) == safe_int(uid) and x.get("status") == "pending"), None)
                    sender = pget(sender_uid) if transfer else None
                    amount = safe_int(transfer.get("amount")) if transfer else 0
                    if not transfer or decision not in ("accept", "decline") or not sender:
                        error = "درخواست انتقال وجه معتبر نیست یا قبلاً پاسخ داده شده است."
                    elif decision == "decline":
                        transfer["status"] = "declined"
                        transfer["responded"] = now
                        diplomacy_changed = True
                        pending_notifications.append((sender_uid, f"💰 درخواست انتقال وجه شما توسط کشور {player.get('c')} رد شد."))
                    elif safe_int(sender.get("money")) < amount or safe_int(sender.get("buildings", {}).get("bank")) < 1 or safe_int(player.get("buildings", {}).get("bank")) < 1:
                        error = "موجودی فرستنده یا بانک یکی از دو کشور برای تکمیل انتقال کافی نیست."
                    else:
                        sender["money"] -= amount
                        player["money"] = safe_int(player.get("money")) + amount
                        pending_player_updates[sender_uid] = sender
                        transfer["status"] = "accepted"
                        transfer["responded"] = now
                        diplomacy_changed = True
                        pending_notifications.append((sender_uid, f"💰 انتقال {amount:,} دلار به کشور {player.get('c')} تأیید و انجام شد."))
                elif action == "diplomacy_pact":
                    target_uid = safe_int(body.get("target_uid"))
                    years = safe_int(body.get("years"))
                    note = str(body.get("note", "")).strip()[:500]
                    relation = next((e for e in dstate["embassies"] if active_embassy(e) and same_embassy_pair(e, uid, target_uid)), None)
                    target = pget(target_uid)
                    if not relation or not target or target.get("alive", True) is False or target_uid == uid or years not in (1, 2, 3, 5) or len(note) < 5:
                        error = "ابتدا سفارت برقرار کنید و مدت معتبر انتخاب کنید."
                    elif relation.get("pact_until") and safe_int(relation.get("pact_until")) > now:
                        error = "پیمان عدم تجاوز فعالی با این کشور دارید."
                    elif any(p.get("status") == "pending" and same_user_pair(p, uid, target_uid) for p in dstate["pacts"]):
                        error = "درخواست پیمان قبلاً ارسال شده و منتظر پاسخ است."
                    else:
                        dstate["pacts"].append({"from": uid, "to": target_uid, "years": years, "note": note, "status": "pending", "created": now})
                        diplomacy_changed = True
                        pending_notifications.append((target_uid, f"📜 کشور {player.get('c')} پیشنهاد پیمان عدم تجاوز برای {years} سال فرستاده است. برای پذیرش یا رد، بخش اعلانات خانه را باز کنید."))
                elif action == "diplomacy_pact_respond":
                    sender_uid = safe_int(body.get("from"))
                    decision = str(body.get("decision", ""))
                    proposal = next((p for p in dstate["pacts"] if safe_int(p.get("from")) == safe_int(sender_uid) and safe_int(p.get("to")) == safe_int(uid) and p.get("status") == "pending"), None)
                    relation = next((e for e in dstate["embassies"] if e.get("status") == "active" and {e.get("from"), e.get("to")} == {uid, sender_uid}), None)
                    if not proposal or not relation or decision not in ("accept", "decline"):
                        error = "درخواست پیمان معتبر نیست یا قبلاً پاسخ داده شده است."
                    else:
                        proposal["status"] = "accepted" if decision == "accept" else "declined"
                        proposal["responded"] = now
                        if decision == "accept":
                            relation["pact_until"] = now + safe_int(proposal.get("years")) * 365 * 86400
                            relation["pact_years"] = safe_int(proposal.get("years"))
                        diplomacy_changed = True
                        status_text = "پذیرفته شد" if decision == "accept" else "رد شد"
                        pending_notifications.append((sender_uid, f"📜 پیشنهاد پیمان عدم تجاوز شما توسط کشور {player.get('c')} {status_text}."))

                if error is None:
                    if diplomacy_changed:
                        pending_player_updates[uid] = player
                        persist_diplomacy_transaction(pending_player_updates, dstate)
                    else:
                        pset(uid, player)
                    if bot:
                        for notification_uid, notification_message in pending_notifications:
                            try:
                                await bot.send_message(notification_uid, notification_message)
                            except Exception as exc:
                                print(f"[diplomacy-notification-error] {exc}")

        elif action == "statement":
            if not player or not player.get("c"):
                error = "ابتدا باید یک کشور انتخاب کنید."
            elif player.get("alive", True) is False:
                error = "کشور شما از بازی خارج شده و امکان صدور بیانیه ندارد."
            else:
                error = await publish_statement(uid, user, player, body)

        elif action in ("pick", "claim"):
            if season != "pick":
                phase_text = "سیزن در حالت انتظار است؛ انتخاب کشور هنوز فعال نشده." if season == "wait" else "سیزن شروع شده و انتخاب کشور بسته است."
                return web.json_response({"err": phase_text, "season_locked": True, "s": get_api_state(uid, player, season, membership_info)}, status=409)
            # Membership has already been enforced above.
            if not is_member:
                ch_names = " و ".join(f"@{ch['username']}" for ch in missing_channels)
                error = "برای انتخاب کشور و ورود به بازی، ابتدا باید در کانال‌های زیر عضو شوید:\n" + ch_names
                return web.json_response({
                    "err": error,
                    "must_join": True,
                    "missing": missing_channels,
                    "channels": REQUIRED_CHANNELS,
                    "s": get_api_state(uid, player, season, membership_info)
                })

            code = str(body.get("c", "") or body.get("country", "")).strip().upper()
            if not code or code not in COUNTRIES or COUNTRIES[code].get("selectable") == "no":
                error = "کد کشور نامعتبر است."
            elif player and player.get("c") and player.get("alive", True) is not False:
                error = "شما قبلاً کشور خود را انتخاب کرده‌اید."
            else:
                existing_uid, _ = find_player_by_country(code)
                if existing_uid:
                    error = "این کشور قبلاً توسط فرمانده دیگری تصاحب شده است."
                else:
                    first_name = user.get("first_name", "")
                    last_name = user.get("last_name", "")
                    full_name = f"{first_name} {last_name}".strip() or "فرمانده"
                    username = str(user.get("username", "")).strip().lstrip("@")

                    new_player = {
                        "c": code,
                        "name": full_name,
                        "username": username,
                        "alive": True,
                        "created_at": int(time.time())
                    }
                    ensure_economy(new_player)
                    pset(uid, new_player)
                    player = new_player

                    c_info = COUNTRIES.get(code, {})
                    c_name = c_info.get("name_fa", code)
                    fac_name = FACTIONS.get(c_info.get("faction", ""), {}).get("fa", "")
                    print(f"[PICK] {uid} claimed {code} ({c_name})")

                    report_news("ruler", f"فرماندهی تازه در {c_name}", f"{full_name} زمام امور {c_name} را به دست گرفت" + (f" و در ائتلاف {fac_name} قرار گرفت." if fac_name else "."), [code])
                    if bot and ANNOUNCE_CHANNEL:
                        asyncio.create_task(send_channel_announcement(full_name, username, c_name, fac_name))

        return web.json_response({
            "ok": error is None,
            "s": get_api_state(uid, player, season, membership_info),
            "err": error
        })


def world_event_result_text(record, uid_by_code=None):
    result = record.get("result") or {}
    title = html_escape(str(record.get("title") or "رویداد جهانی"))
    year = record.get("year")
    lines = [f"<b>نتایج {title} {year}</b>", ""]
    def cname(code):
        country = COUNTRIES.get(code) or {}
        return html_escape(str(country.get("name_fa") or code))
    standings = result.get("standings") or []
    if record.get("type") in {"olympics", "winter"}:
        lines.append("جدول مدال:")
        for row in standings[:8]:
            lines.append(f"{row['rank']}. {cname(row['code'])} · {row.get('gold', 0)} طلا · {row.get('silver', 0)} نقره · {row.get('bronze', 0)} برنز")
    elif record.get("type") == "worldcup":
        final = (result.get("rounds") or [{}])[-1].get("matches") or []
        if final and not final[-1].get("bye"):
            match = final[-1]
            lines.append(f"فینال: {cname(match['home'])} {match.get('score', '')} {cname(match['away'])}")
        for row in standings[:4]:
            lines.append(f"{row['rank']}. {cname(row['code'])} · {html_escape(str(row.get('label') or ''))}")
    else:
        for row in standings[:3]:
            if row.get("reward"):
                lines.append(f"{row['rank']}. {cname(row['code'])} · {html_escape(str(row.get('label') or ''))}")
    lines.append("")
    lines.append(f"شرکت‌کنندگان: {result.get('participants', len(standings))} کشور")
    return "\n".join(lines)


def queue_world_event_announcement(record, uid_by_code):
    """Called when a world event is resolved: post to the channel and DM entrants."""
    _res = record.get("result") or {}
    if _res.get("winner_code"):
        _podium = "، ".join(f"{row.get('rank')}. {country_name_fa(row.get('code'))}" for row in ((_res.get("standings") or [])[:3]))
        report_news("world", f"{country_name_fa(_res['winner_code'])} قهرمان {record.get('title') or 'رویداد جهانی'} {record.get('year') or ''}",
                    f"رده‌بندی برتر: {_podium}. {_res.get('participants', len(_res.get('standings') or []))} کشور شرکت کردند.", [_res["winner_code"]],
                    dedupe=f"world-{record.get('id') or record.get('title')}-{record.get('year')}")
    if not bot:
        return
    text = world_event_result_text(record, uid_by_code)
    standings = {row.get("code"): row for row in (record.get("result") or {}).get("standings") or []}

    async def _send():
        if ANNOUNCE_CHANNEL:
            try:
                await bot.send_message(ANNOUNCE_CHANNEL, text, parse_mode="HTML")
            except Exception as exc:
                print(f"[world-event-channel-error] {exc}")
        for code, uid in (uid_by_code or {}).items():
            row = standings.get(code) or {}
            reward = row.get("reward") or {}
            mine = f"\n\nنتیجهٔ کشور شما: رتبه {row.get('rank', '-')} · {html_escape(str(row.get('label') or ''))}"
            if reward:
                mine += f"\nپاداش: {int(reward.get('money', 0)):,} دلار · +{int(reward.get('power', 0))} قدرت سیاسی · +{int(reward.get('prestige', 0))} اعتبار"
            try:
                await bot.send_message(uid, text + mine, parse_mode="HTML")
            except Exception as exc:
                print(f"[world-event-dm-error] {uid}: {exc}")

    try:
        asyncio.get_running_loop().create_task(_send())
    except RuntimeError:
        # Called from a worker thread (economy tick): hand over to the main loop.
        if _MAIN_LOOP is not None and _MAIN_LOOP.is_running():
            asyncio.run_coroutine_threadsafe(_send(), _MAIN_LOOP)


async def announce_season_status(phase: str, season_number=None):
    """Publish season transitions to the configured main announcement channel."""
    if not bot or not ANNOUNCE_CHANNEL:
        return
    labels = {
        "wait": ("اتاق انتظار", "انتخاب کشور غیرفعال است."),
        "pick": ("مرحلهٔ انتخاب کشور", "فرماندهان می‌توانند کشور خود را انتخاب کنند."),
        "live": ("سیزن فعال", "مرحلهٔ انتخاب کشور بسته شده و سیزن آغاز شده است.")
    }
    title, detail = labels.get(phase, ("وضعیت نامشخص", ""))
    number = season_number if season_number is not None else kget("season_number", "1")
    message = (
        "<b>اطلاعیهٔ رسمی Burnt Kingdoms</b>\n\n"
        f"<b>سیزن شمارهٔ {number}</b>\n"
        f"وضعیت جدید: <b>{title}</b>\n"
        f"{detail}"
    )
    try:
        await bot.send_message(ANNOUNCE_CHANNEL, message, parse_mode="HTML")
        print(f"[season-announcement] published phase={phase} season={number}")
    except Exception as exc:
        print(f"[season-announcement-error] {exc}")


async def send_channel_announcement(name, username, country_name, faction_name):
    if not bot or not ANNOUNCE_CHANNEL:
        return
    try:
        user_tag = f"@{username}" if username else name
        text = f"[اعلان] <b>اعلان ستاد کل جنگ جهانی دوم</b>\n\nفرمانده <b>{user_tag}</b> رسماً زمام امور کشور <b>{country_name}</b> را در ائتلاف <b>{faction_name}</b> به دست گرفت!\n\n نیروها در حالت آماده‌باش قرار گرفتند."
        await bot.send_message(ANNOUNCE_CHANNEL, text, parse_mode="HTML")
    except Exception as exc:
        print("[announce-error]", exc)


def player_military_power(player):
    """Offensive strength: trained battalions plus stored equipment (attack × quantity)."""
    total = sum(safe_int(unit.get("attack")) for unit in (player.get("army_units") or []) if isinstance(unit, dict))
    inventory = player.get("military_inventory") or {}
    if inventory:
        catalog = military_catalog_for(player)
        for item_id, qty in inventory.items():
            total += safe_int((catalog.get(item_id) or {}).get("attack")) * max(0, safe_int(qty))
    return total


LEADERBOARD_SORTS = {
    "power": "قدرت کل", "army": "قدرت نظامی", "money": "خزانه", "income": "درآمد روزانه",
}


def leaderboard_rows(sort_key="power"):
    rows = []
    for uid, player in all_players():
        if player.get("alive") is False:
            continue
        ensure_economy(player)
        code = str(player.get("c") or "").upper()
        army = player_military_power(player)
        treasury = max(0, safe_int(player.get("money")) + safe_int(player.get("vault")) - safe_int(player.get("loan")))
        income = safe_int(daily_yields(player).get("money"))
        buildings = sum(max(0, safe_int(v)) for v in (player.get("buildings") or {}).values())
        score = army + income // 50 + treasury // 1000 + buildings * 20 + safe_int(player.get("infantry")) // 5000
        rows.append({
            "uid": uid, "code": code, "name": COUNTRIES.get(code, {}).get("name_fa", code),
            "ruler": player.get("name") or (f"@{player.get('username')}" if player.get("username") else str(uid)),
            "army": army, "money": treasury, "income": income, "power": score,
        })
    rows.sort(key=lambda row: row.get(sort_key, 0), reverse=True)
    return rows


# Shorter HTTP timeout prevents Telegram API outages from freezing bot handlers for a full minute.
bot = Bot(token=TOKEN, session=AiohttpSession(timeout=10)) if TOKEN else None
dp = Dispatcher() if TOKEN else None


if dp:
    @dp.message(Command("start"))
    async def cmd_start(msg: Message):
        # Membership is checked immediately after the Mini App opens via /api/state.
        kb = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="ورود به Burnt kingdoms : ww2", web_app=WebAppInfo(url=WEBAPP_LINK))]
        ]) if URL else None
        await msg.answer(
            "🏰 <b>به Burnt kingdoms : ww2 خوش آمدید!</b> 🎖️\n\nبا ورود به Mini App، عضویت شما در @burnt_kingdoms و @bk_chatt بررسی می‌شود. در صورت نیاز، پنجرهٔ عضویت نمایش داده خواهد شد.\n\n🌍 سناریو از ۱ ژانویهٔ ۱۹۳۴ آغاز می‌شود. برای ساختن تاریخ خود آماده شوید!",
            reply_markup=kb, parse_mode="HTML"
        )

    @dp.callback_query(F.data == "verify_membership")
    async def verify_membership_callback(call: CallbackQuery):
        is_member, _missing = await check_user_membership(call.from_user.id, force=True)
        if not is_member:
            await call.answer("هنوز عضویت در هر دو کانال تأیید نشده است.", show_alert=True)
            return
        await call.answer("عضویت تأیید شد.")
        kb = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="ورود به Burnt kingdoms : ww2", web_app=WebAppInfo(url=WEBAPP_LINK))]
        ]) if URL else None
        if call.message:
            await call.message.answer("🎉 عضویت شما تأیید شد! آماده‌اید؟ وارد بازی شوید و کشور خود را مدیریت کنید. ⚔️", reply_markup=kb)

    @dp.message(Command("season"))
    async def cmd_season(msg: Message):
        if not is_admin_message(msg):
            return await msg.answer("شما دسترسی مدیریت ندارید.")
        p = (msg.text or "").split()
        labels = {"wait": "اتاق انتظار؛ انتخاب کشور بسته", "pick": "انتخاب کشور باز", "live": "سیزن فعال؛ انتخاب کشور بسته"}
        if len(p) < 2:
            current = kget("season", "wait")
            number = kget("season_number", "1")
            return await msg.answer(
                f"سیزن شمارهٔ {number}\nوضعیت فعلی: {labels.get(current, current)}\n"
                "دستورات: /season wait | /season pick | /season live | /season reset"
            )
        if p[1].lower() in ("reset", "restart"):
            number, released = reset_season(msg.from_user.id)
            reset_game_clock(kset)
            await announce_season_status("wait", number)
            return await msg.answer(
                f"سیزن ریست شد.\nشمارهٔ سیزن جدید: {number}\n"
                f"کشورهای آزادشده: {released}\nوضعیت جدید: اتاق انتظار.\n"
                "پروفایل بازیکنان حفظ شد؛ انتخاب کشور پس از /season pick فعال می‌شود."
            )
        phase = p[1].lower()
        if phase not in labels:
            return await msg.answer("استفاده: /season wait | /season pick | /season live | /season reset")
        previous = kget("season", "wait")
        if previous == phase:
            return await msg.answer(f"وضعیت سیزن از قبل «{labels[phase]}» است؛ تغییری انجام نشد.")
        kset("season", phase)
        if phase == "live":
            start_game_clock(kget, kset)
        await announce_season_status(phase)
        await msg.answer(f"وضعیت سیزن تغییر کرد: {labels[phase]}.")

    @dp.message(Command("gameyear"))
    async def cmd_gameyear(msg: Message):
        if not is_admin_message(msg):
            return await msg.answer("شما دسترسی مدیریت ندارید.")
        p = (msg.text or "").split()
        info = year_info(kget)
        if len(p) < 2:
            status = "در جریان" if info["running"] else "متوقف (با /season live شروع می‌شود)"
            return await msg.answer(
                f"سال فعلی بازی: {info['year']}\nهر سال بازی = {info['days_per_year']} روز واقعی\nتقویم: {status}\n"
                "تنظیم دستی: /gameyear 1938"
            )
        try:
            year = int(p[1])
        except ValueError:
            return await msg.answer("سال معتبر نیست. مثال: /gameyear 1938")
        if not 1934 <= year <= 1950:
            return await msg.answer("سال باید بین ۱۹۳۴ تا ۱۹۵۰ باشد.")
        start_game_clock(kget, kset, year)
        await msg.answer(f"سال بازی روی {year} تنظیم شد و تقویم از امروز ادامه پیدا می‌کند.")

    @dp.message(Command("feedbacks"))
    async def cmd_feedbacks(msg: Message):
        if not is_admin_message(msg):
            return await msg.answer("این دستور فقط برای مدیران بازی در دسترس است.")
        try:
            items = json.loads(kget("player_feedback", "[]") or "[]")
            if not isinstance(items, list):
                items = []
        except (TypeError, ValueError):
            items = []
        if not items:
            return await msg.answer("هنوز گزارش یا بازخوردی ثبت نشده است.")
        for item in items[-8:][::-1]:
            stamp = datetime.fromtimestamp(safe_int(item.get("created_at"))).strftime("%Y-%m-%d %H:%M")
            country = str(item.get("country_code") or "بدون کشور")
            header = "{} · {} · {}".format(item.get("kind_fa", "بازخورد"), country, stamp)
            body_text = str(item.get("text") or "")
            await msg.answer(header + "\n\n" + body_text[:3500])

    @dp.message(Command("resetseason"))
    async def cmd_resetseason(msg: Message):
        if not is_admin_message(msg):
            return await msg.answer("شما دسترسی مدیریت ندارید.")
        number, released = reset_season(msg.from_user.id)
        reset_game_clock(kset)
        await announce_season_status("wait", number)
        await msg.answer(
            f"سیزن ریست شد.\nشمارهٔ جدید: {number}\nکشورهای آزادشده: {released}\n"
            "وضعیت: اتاق انتظار. پروفایل بازیکنان حفظ شد."
        )


    @dp.message(Command("switchcountry"))
    async def cmd_switchcountry(msg: Message):
        if not is_admin_message(msg):
            return await msg.answer("این دستور فقط برای مدیران بازی در دسترس است.")

        parts = (msg.text or "").split()
        if len(parts) != 2:
            return await msg.answer(
                "روش استفاده: /switchcountry CODE\n"
                "نمونه: /switchcountry DE\n"
                "کد کشور را از فهرست کشورهای بازی وارد کنید."
            )

        code = parts[1].strip().upper()
        country = COUNTRIES.get(code)
        if not country or country.get("selectable") == "no":
            return await msg.answer("کد کشور معتبر نیست یا این کشور در سناریوی فعلی قابل انتخاب نیست.")

        uid = msg.from_user.id
        async with ACTION_LOCK:
            occupied_uid, _occupied_player = find_player_by_country(code)
            if occupied_uid and occupied_uid != uid:
                return await msg.answer("این کشور در حال حاضر در اختیار فرمانده دیگری است؛ برای جلوگیری از تداخل، تغییر انجام نشد.")

            player = pget(uid)
            if player is None:
                first_name = msg.from_user.first_name or ""
                last_name = msg.from_user.last_name or ""
                player = {
                    "c": code,
                    "name": f"{first_name} {last_name}".strip() or "مدیر آزمایشی",
                    "username": (msg.from_user.username or "").lstrip("@"),
                    "alive": True,
                    "created_at": int(time.time())
                }
                ensure_economy(player)
            else:
                player["c"] = code
                player["alive"] = True
                player.pop("elimination_reason", None)

            pset(uid, player)

        await msg.answer(
            f"کشور آزمایشی شما با موفقیت تغییر کرد.\n"
            f"کشور جدید: <b>{html_escape(country.get('name_fa', code))}</b> ({code})\n"
            "اطلاعات و منابع پروفایل فعلی حفظ شده‌اند؛ کشور قبلی آزاد شد. "
            "این دستور محدودیت مرحلهٔ انتخاب کشور را برای مدیر نادیده می‌گیرد و هیچ اعلان عمومی منتشر نمی‌کند.",
            parse_mode="HTML"
        )

    @dp.message(Command("war"))
    async def cmd_war(msg: Message):
        if not is_admin_message(msg):
            return await msg.answer("شما دسترسی مدیریت ندارید.")
        parts = (msg.text or "").split()
        if len(parts) != 2 or parts[1].lower() not in ("open", "close"):
            return await msg.answer("استفاده: /war open یا /war close")
        opened = parts[1].lower() == "open"
        kset("diplomacy_war_open", "1" if opened else "0")
        await msg.answer("گزینه جنگ در پنل دیپلماسی فعال شد." if opened else "گزینه جنگ در پنل دیپلماسی غیرفعال شد.")

    @dp.message(Command("inteladmin"))
    async def cmd_inteladmin(msg: Message):
        """Admin-only controls for testing the fictional intelligence gameplay system."""
        if not is_admin_message(msg):
            return await msg.answer("این دستور فقط برای مدیران بازی در دسترس است.")
        args = (msg.text or "").split()
        help_text = (
            "ابزار آزمایش سازمان اطلاعاتی (فقط ادمین)\n"
            "/inteladmin establish CODE — تأسیس رایگان برای آزمایش\n"
            "/inteladmin money CODE AMOUNT — افزودن پول به خزانه کشور\n"
            "/inteladmin status CODE — وضعیت سازمان\n"
            "/inteladmin ready CODE [COUNT] — آماده‌سازی فوری جاسوسان در صف\n"
            "/inteladmin recruit CODE COUNT — افزودن جاسوس آزاد\n"
            "/inteladmin capture HOST SOURCE — دستگیری جاسوس نفوذی SOURCE در HOST\n"
            "/inteladmin release CODE [all|SPY_ID] — آزادی جاسوس بازداشت‌شده\n"
            "/inteladmin security CODE 0-100 — تنظیم شاخص ضدجاسوسی\n"
            "/inteladmin level CODE 1-10 — تنظیم سطح سازمان\n"
            "/inteladmin popularity CODE democracy|fascism|communism VALUE — محبوبیت جریان\n"
            "/inteladmin finish CODE — تکمیل فوری مأموریت‌ها"
        )
        if len(args) < 2 or args[1].lower() in ("help", "راهنما"):
            return await msg.answer(help_text)
        action = args[1].lower()
        if action == "capture":
            if len(args) != 4:
                return await msg.answer("استفاده: /inteladmin capture HOST SOURCE")
            host_code, source_code = args[2].upper(), args[3].upper()
            source_uid, source = find_player_by_country(source_code)
            host_uid, host = find_player_by_country(host_code)
            if not source or not host or host_code == source_code:
                return await msg.answer("کشور میزبان یا فرستنده پیدا نشد.")
            source_intel = intelligence_data(source)
            network = next((item for item in source_intel.get("infiltrations", []) if item.get("status") == "active" and item.get("target_code") == host_code), None)
            if not network:
                return await msg.answer("شبکه نفوذ فعالی از این کشور در کشور میزبان وجود ندارد.")
            spy_ids = list(network.get("spy_ids", []))
            spies = source_intel.get("spy_roster", [])
            captured = next((spy for spy in spies if spy.get("id") in spy_ids and spy.get("status") == "infiltrating"), None)
            if not captured:
                return await msg.answer("جاسوس فعالی در این شبکه پیدا نشد.")
            now = int(time.time())
            captured["status"] = "detained"
            captured["captured_by"] = host_code
            captured["captured_at"] = now
            captured.pop("infiltration_id", None)
            for spy in spies:
                if spy.get("id") in spy_ids and spy.get("id") != captured.get("id"):
                    spy["status"] = "available"
                    spy.pop("infiltration_id", None)
            network["status"] = "captured"
            network["ended_at"] = now
            network["captured_spy_id"] = captured.get("id")
            network["result"] = "دستگیری توسط مدیر بازی ثبت شد."
            source_intel.setdefault("reports", []).append({"type": "capture", "country": host_code, "created_at": now, "result": "یک جاسوس شبکه در کشور میزبان دستگیر شد."})
            source_intel["reports"] = source_intel["reports"][-10:]
            pset(source_uid, source)
            return await msg.answer(f"جاسوس {captured.get('id')} از {source_code} در {host_code} دستگیر شد؛ سایر جاسوسان شبکه بازگشتند.")
        if len(args) < 3:
            return await msg.answer(help_text)
        code = args[2].upper()
        uid, player = find_player_by_country(code)
        if not uid or not player:
            return await msg.answer("کشور فعال و صاحب آن پیدا نشد.")
        intel = intelligence_data(player)
        now = int(time.time())
        if action == "money":
            if len(args) != 4:
                return await msg.answer("استفاده: /inteladmin money CODE AMOUNT")
            amount = safe_int(args[3], -1)
            if amount <= 0 or amount > 1_000_000_000:
                return await msg.answer("مبلغ باید بین ۱ تا ۱٬۰۰۰٬۰۰۰٬۰۰۰ باشد.")
            player["money"] = safe_int(player.get("money")) + amount
            pset(uid, player)
            return await msg.answer(f"مبلغ {amount:,} دلار به خزانه {code} اضافه شد. موجودی جدید: {safe_int(player.get('money')):,} دلار.")
        if action == "establish":
            if player.get("intelligence_agency_established"):
                return await msg.answer("سازمان از قبل تأسیس شده است.")
            player["intelligence_agency_established"] = True
            intel.update({"level": 1, "spies": 0, "recruiting": [], "missions": [], "reports": [], "infiltrations": [], "spy_roster": []})
            pset(uid, player)
            return await msg.answer(f"سازمان اطلاعاتی {code} به‌صورت آزمایشی تأسیس شد.")
        if action == "status":
            roster = intel.get("spy_roster", [])
            counts = {state: sum(1 for spy in roster if spy.get("status") == state) for state in ("available", "mission", "infiltrating", "detained")}
            return await msg.answer(f"وضعیت {code}\nسطح: {safe_int(intel.get('level'))}/10\nشاخص ضدجاسوسی: {safe_int(intel.get('security_index'))}/100\nجاسوسان: {safe_int(intel.get('spies'))} | آزاد: {counts['available']} | مأموریت: {counts['mission']} | نفوذ: {counts['infiltrating']} | بازداشت: {counts['detained']}")
        if not player.get("intelligence_agency_established"):
            return await msg.answer("سازمان اطلاعاتی این کشور هنوز تأسیس نشده است.")
        if action == "ready":
            pending = [item for item in intel.get("recruiting", []) if item.get("status") == "training"]
            count = max(0, min(len(pending), safe_int(args[3], len(pending)) if len(args) > 3 else len(pending)))
            for item in pending[:count]:
                item["finish_at"] = now
            refresh_intelligence(uid, player)
            pset(uid, player)
            return await msg.answer(f"{count} جاسوس در {code} فوراً آماده شد.")
        if action == "recruit":
            if len(args) != 4:
                return await msg.answer("استفاده: /inteladmin recruit CODE COUNT")
            count = max(0, min(10, safe_int(args[3])))
            roster = intel.setdefault("spy_roster", [])
            added = min(count, max(0, min(10, safe_int(intel.get("level"), 1)) - len(roster)))
            used = {safe_int(spy.get("portrait")) for spy in roster}
            for index in range(added):
                portrait = next((slot for slot in range(10) if slot not in used), 0)
                used.add(portrait)
                roster.append({"id": "admin-spy-" + str(now) + "-" + str(len(roster) + 1), "portrait": portrait, "status": "available", "recruited_at": now})
            intel["spies"] = len(roster)
            pset(uid, player)
            return await msg.answer(f"{added} جاسوس آزاد به {code} اضافه شد.")
        if action == "release":
            selector = args[3] if len(args) > 3 else "all"
            detained = [spy for spy in intel.get("spy_roster", []) if spy.get("status") == "detained" and (selector.lower() == "all" or spy.get("id") == selector)]
            for spy in detained:
                spy["status"] = "available"
                spy.pop("captured_by", None)
                spy.pop("captured_at", None)
            if detained:
                pset(uid, player)
            return await msg.answer(f"{len(detained)} جاسوس در {code} آزاد شد.")
        if action == "security":
            value = safe_int(args[3], -1) if len(args) == 4 else -1
            if not 0 <= value <= 100:
                return await msg.answer("استفاده: /inteladmin security CODE 0-100")
            intel["security_index"] = value
            intel["security_last_decay_at"] = now
            pset(uid, player)
            return await msg.answer(f"شاخص ضدجاسوسی {code} روی {value}/100 تنظیم شد.")
        if action == "level":
            value = safe_int(args[3], -1) if len(args) == 4 else -1
            if not 1 <= value <= 10:
                return await msg.answer("استفاده: /inteladmin level CODE 1-10")
            intel["level"] = value
            pset(uid, player)
            return await msg.answer(f"سطح سازمان {code} روی {value} تنظیم شد.")
        if action == "popularity":
            if len(args) != 5:
                return await msg.answer("استفاده: /inteladmin popularity CODE democracy|fascism|communism VALUE")
            ideology, value = args[3].lower(), safe_int(args[4], -1)
            if ideology not in INTELLIGENCE_IDEOLOGIES or not 0 <= value <= 100:
                return await msg.answer("جریان یا مقدار محبوبیت معتبر نیست.")
            values = party_popularity_for(code)
            values[ideology] = value
            normalized = save_party_popularity(code, values)
            return await msg.answer("محبوبیت جریان‌ها در " + code + " ثبت شد: " + "، ".join(f"{key}: {val}٪" for key, val in normalized.items()))
        if action == "finish":
            active = [mission for mission in intel.get("missions", []) if mission.get("status") == "active"]
            for mission in active:
                mission["finish_at"] = now
            refresh_intelligence(uid, player)
            pset(uid, player)
            return await msg.answer(f"{len(active)} مأموریت فعال در {code} فوراً تکمیل شد.")
        return await msg.answer(help_text)
    @dp.message(Command("testintel"))
    async def cmd_testintel(msg: Message):
        """Run intelligence feature smoke tests on disposable in-memory data only."""
        if not is_admin_message(msg):
            return await msg.answer("این دستور فقط برای مدیران بازی در دسترس است.")

        owner_code = "IR" if "IR" in COUNTRIES else next(iter(COUNTRIES))
        target_code = next((code for code, data in COUNTRIES.items()
                            if code != owner_code and data.get("selectable") != "no"), None)
        if not target_code:
            return await msg.answer("کشور آزمایشی مناسبی در کاتالوگ پیدا نشد.")

        test_uid, target_uid = -987654321, -987654322
        target_player = {
            "c": target_code, "alive": True, "money": 250000,
            "power": 100, "satisfaction": 60, "oil": 100,
            "food": 100, "infantry": 100,
            "intelligence": {"security_index": 0}
        }
        test_players = {target_uid: target_player}
        sandbox = {
            "c": owner_code, "alive": True, "money": 1000000000,
            "satisfaction": 50, "intelligence": {}
        }
        checks = []

        def record(label, passed):
            checks.append((label, bool(passed)))

        try:
            error = intelligence_action(test_uid, sandbox, "intelligence_establish", {}, test_players)
            record("تأسیس سازمان", error is None and sandbox.get("intelligence_agency_established"))

            error = intelligence_action(test_uid, sandbox, "intelligence_upgrade", {}, test_players)
            record("ارتقای سازمان", error is None and safe_int(sandbox.get("intelligence", {}).get("level")) == 2)

            error = intelligence_action(test_uid, sandbox, "intelligence_recruit", {}, test_players)
            recruiting = sandbox.get("intelligence", {}).get("recruiting", [])
            record("استخدام جاسوس", error is None and bool(recruiting))
            if recruiting:
                recruiting[-1]["finish_at"] = 0
                refresh_intelligence(test_uid, sandbox, test_players=test_players)
            intel = intelligence_data(sandbox)
            record("تکمیل فوری آموزش", safe_int(intel.get("spies")) >= 1)

            roster = intel.setdefault("spy_roster", [])
            while len(roster) < 5:
                roster.append({"id": "test-spy-" + str(len(roster) + 1), "portrait": len(roster), "status": "available"})
            intel["spies"] = len(roster)

            error = intelligence_action(test_uid, sandbox, "intelligence_protest", {}, test_players)
            record("عملیات ثبات داخلی", error is None and any(m.get("kind") == "protest" for m in intel.get("missions", [])))

            error = intelligence_action(test_uid, sandbox, "intelligence_counterintel", {}, test_players)
            record("تقویت ضد اطلاعات", error is None and any(m.get("kind") == "counterintel" for m in intel.get("missions", [])))

            error = intelligence_action(test_uid, sandbox, "intelligence_influence", {
                "target_code": target_code, "ideology": "democracy", "spy_count": 1
            }, test_players)
            active_network = next((x for x in intel.get("infiltrations", []) if x.get("status") == "active"), None)
            record("ایجاد شبکه نفوذ", error is None and active_network is not None)
            cancel_error = intelligence_action(test_uid, sandbox, "intelligence_cancel_influence", {
                "infiltration_id": (active_network or {}).get("id", "")
            }, test_players)
            record("لغو شبکه و بازگشت جاسوس", cancel_error is None and active_network and active_network.get("status") == "cancelled")

            error = intelligence_action(test_uid, sandbox, "intelligence_sources", {
                "target_code": target_code, "spy_count": 1
            }, test_players)
            source_mission = next((m for m in intel.get("missions", []) if m.get("kind") == "sources"), None)
            record("اعزام شبکه گردآوری گزارش", error is None and source_mission is not None)

            for mission in intel.get("missions", []):
                if mission.get("status") == "active":
                    mission["finish_at"] = 0
            refresh_intelligence(test_uid, sandbox, test_players=test_players)
            record("پایان فوری مأموریت‌ها", all(m.get("status") == "completed" for m in intel.get("missions", [])))
            record("ثبت گزارش اطلاعاتی", any(r.get("country") == target_code for r in intel.get("reports", [])))
            record("حفظ جاسوسان و وضعیت نهایی", len(intel.get("spy_roster", [])) >= 5 and safe_int(intel.get("level")) == 2)
        except Exception as exc:
            record("اجرای آزمون", False)
            print("[testintel-error]", repr(exc))

        passed = sum(1 for _, ok in checks if ok)
        lines = [f"گزارش تست سرویس اطلاعاتی: {passed}/{len(checks)} قابلیت موفق"]
        lines.extend(("✅ " if ok else "❌ ") + label for label, ok in checks)
        lines.append("این آزمون فقط روی دادهٔ موقت اجرا شد؛ دیتابیس، سیزن، کشورها و پروفایل بازیکنان واقعی تغییر نکردند.")
        await msg.answer("\n".join(lines))

    @dp.message(Command("assign"))
    async def cmd_assign(msg: Message):
        """Give a country to a player who joined after country selection closed."""
        if not is_admin_message(msg, allow_groups=True):
            return await msg.answer("این دستور فقط برای مدیران بازی در دسترس است.")
        parts = (msg.text or "").split()[1:]
        reply_user = msg.reply_to_message.from_user if msg.reply_to_message and msg.reply_to_message.from_user else None
        taken = {str(p.get("c") or "").upper() for _uid, p in all_players() if p.get("alive", True) is not False}
        free = [code for code, c in COUNTRIES.items() if c.get("selectable") != "no" and code not in taken]
        usage = (
            "اختصاص کشور به بازیکنی که بعد از شروع سیزن آمده:\n"
            "/assign @username CODE\n/assign USER_ID CODE\n"
            "یا روی پیام بازیکن ریپلای کنید: /assign CODE\n\n"
            "بازیکن باید یک‌بار Mini App را باز کرده باشد تا با @username پیدا شود؛ شناسهٔ عددی‌اش در صفحهٔ انتظار نمایش داده می‌شود.\n\n"
            f"کشورهای آزاد ({len(free)}): " + ", ".join(sorted(free))
        )
        if reply_user and len(parts) == 1:
            target_uid, code = reply_user.id, parts[0].upper()
            ref_name = reply_user.full_name or ""
            ref_username = (reply_user.username or "").lstrip("@")
        elif len(parts) == 2:
            ref, code = parts[0], parts[1].upper()
            ref_name, ref_username = "", ""
            if ref.lstrip("-").isdigit():
                target_uid = int(ref)
            else:
                target_uid = find_uid_by_username(ref)
                ref_username = ref.lstrip("@")
                if not target_uid:
                    return await msg.answer(
                        f"کاربر {ref} پیدا نشد. از او بخواهید یک‌بار Mini App را باز کند، یا با شناسهٔ عددی‌اش دستور را بزنید."
                    )
        else:
            return await msg.answer(usage)
        country = COUNTRIES.get(code)
        if not country or country.get("selectable") == "no":
            return await msg.answer("کد کشور معتبر نیست یا این کشور قابل انتخاب نیست.\n\n" + usage)
        async with ACTION_LOCK:
            occupied_uid, _ = find_player_by_country(code)
            if occupied_uid and occupied_uid != target_uid:
                return await msg.answer("این کشور در اختیار فرمانده دیگری است. کشورهای آزاد: " + ", ".join(sorted(free)))
            existing = pget(target_uid) or {}
            if existing.get("c") and existing.get("alive", True) is not False:
                return await msg.answer(
                    f"این بازیکن همین حالا کشور {existing.get('c')} را دارد. اگر می‌خواهید کشورش عوض شود، اول /reset {existing.get('c')} بزنید."
                )
            name = existing.get("name") or ref_name or "فرمانده"
            username = existing.get("username") or ref_username
            player = {
                "c": code, "name": name, "username": username, "alive": True,
                "created_at": int(time.time()), "assigned_by_admin": msg.from_user.id,
            }
            ensure_economy(player)
            pset(target_uid, player)
        c_name = country.get("name_fa", code)
        fac_name = FACTIONS.get(country.get("faction", ""), {}).get("fa", "")
        print(f"[ASSIGN] admin={msg.from_user.id} uid={target_uid} country={code}")
        report_news("ruler", f"فرماندهی تازه در {c_name}", f"{name} زمام امور {c_name} را به دست گرفت.", [code])
        if bot and ANNOUNCE_CHANNEL:
            asyncio.create_task(send_channel_announcement(name, username, c_name, fac_name))
        if bot:
            try:
                await bot.send_message(target_uid, f"کشور {c_name} توسط مدیر بازی به شما اختصاص داده شد. Mini App را دوباره باز کنید تا کشورتان را مدیریت کنید.")
            except Exception as exc:
                print(f"[assign-notify-error] {exc}")
        await msg.answer(
            f"کشور <b>{html_escape(c_name)}</b> ({code}) به {html_escape('@' + username if username else name)} (شناسه {target_uid}) اختصاص یافت.\n"
            "منابع آغازین کشور مطابق پروفایل همان کشور داده شد.",
            parse_mode="HTML",
        )

    @dp.message(Command("unassign"))
    async def cmd_unassign(msg: Message):
        """Release a country's player while preserving the player's profile data."""
        if not is_admin_message(msg):
            return await msg.answer("این دستور فقط برای مدیران بازی در دسترس است.")
        parts = (msg.text or "").split()[1:]
        if len(parts) != 1:
            return await msg.answer("استفاده: /unassign CODE\nمثال: /unassign IR")
        code = parts[0].strip().upper()
        if code not in COUNTRIES:
            return await msg.answer("کد کشور معتبر نیست.")
        async with ACTION_LOCK:
            uid, player = find_player_by_country(code)
            if not uid or not player:
                return await msg.answer("این کشور در حال حاضر بازیکن فعالی ندارد و آزاد است.")
            # Detach the player from the country without deleting their saved profile.
            player["c"] = ""
            player["alive"] = False
            player["unassigned_at"] = int(time.time())
            player["unassigned_by"] = int(msg.from_user.id)
            pset(uid, player)
        country_name = COUNTRIES.get(code, {}).get("name_fa", code)
        if bot:
            try:
                await bot.send_message(
                    uid,
                    f"مدیر بازی شما را از کشور {country_name} ({code}) برکنار کرد. "
                    "این کشور اکنون آزاد است و می‌تواند به بازیکن دیگری واگذار شود."
                )
            except Exception as exc:
                print(f"[unassign-notify-error] {exc}")
        print(f"[UNASSIGN] admin={msg.from_user.id} uid={uid} country={code}")
        await msg.answer(
            f"کشور <b>{html_escape(country_name)}</b> ({code}) از اختیار بازیکن خارج و آزاد شد.\n"
            "داده‌های پروفایل بازیکن حذف نشد؛ فقط دسترسی او به این کشور قطع شد.",
            parse_mode="HTML",
        )

    @dp.message(Command("addpower"))
    async def cmd_addpower(msg: Message):
        if not is_admin_message(msg):
            return await msg.answer("این دستور فقط برای مدیران بازی در دسترس است.")
        parts = (msg.text or "").split()[1:]
        usage = (
            "افزودن یا کم‌کردن قدرت سیاسی کشور:\n"
            "/addpower CODE AMOUNT — مثال: /addpower IR 100\n"
            "/addpower all AMOUNT — برای همهٔ کشورهای فعال\n"
            "عدد منفی قدرت سیاسی کم می‌کند؛ موجودی بین صفر تا سقف مجاز کشور می‌ماند."
        )
        if len(parts) != 2:
            return await msg.answer(usage)
        target = parts[0].upper()
        try:
            amount = float(parts[1].replace(",", "").replace("_", ""))
        except (TypeError, ValueError):
            return await msg.answer("مقدار قدرت سیاسی باید عددی باشد.\n\n" + usage)
        if not math.isfinite(amount) or amount == 0 or abs(amount) > 1_000_000:
            return await msg.answer("مقدار باید عددیِ غیرصفر و حداکثر ۱٬۰۰۰٬۰۰۰ باشد.\n\n" + usage)
        async with ACTION_LOCK:
            if target == "ALL":
                targets = [(uid, p) for uid, p in all_players() if p.get("alive", True) is not False]
            else:
                uid, p = find_player_by_country(target)
                targets = [(uid, p)] if uid and p else []
            if not targets:
                return await msg.answer("کشور فعال با این کد پیدا نشد.")
            updated = []
            for uid, p in targets:
                current = safe_float(p.get("power"))
                p["power"] = round(max(0.0, min(float(POLITICAL_POWER_CAP), current + amount)), 2)
                pset(uid, p)
                updated.append((uid, p))
        verb = "اضافه شد به" if amount > 0 else "کم شد از"
        if target == "ALL":
            return await msg.answer(
                f"قدرت سیاسی {abs(amount):g} واحد {verb} موجودی {len(updated)} کشور فعال شد "
                f"(با رعایت سقف {POLITICAL_POWER_CAP})."
            )
        uid, p = updated[0]
        if bot:
            try:
                await bot.send_message(
                    uid,
                    f"مدیر بازی {abs(amount):g} واحد قدرت سیاسی {'به کشور شما اضافه کرد' if amount > 0 else 'از کشور شما کم کرد'}. "
                    f"موجودی جدید: {safe_float(p.get('power')):g}/{POLITICAL_POWER_CAP}."
                )
            except Exception as exc:
                print(f"[addpower-notify-error] {exc}")
        await msg.answer(
            f"{abs(amount):g} واحد قدرت سیاسی {verb} کشور {target}. "
            f"موجودی جدید: {safe_float(p.get('power')):g}/{POLITICAL_POWER_CAP}."
        )

    @dp.message(Command("addmoney"))
    async def cmd_addmoney(msg: Message):
        if not is_admin_message(msg):
            return await msg.answer("این دستور فقط برای مدیران بازی در دسترس است.")
        parts = (msg.text or "").split()[1:]
        usage = ("افزودن پول به خزانه:\n/addmoney CODE AMOUNT — مثال: /addmoney DE 50000\n"
                 "/addmoney all AMOUNT — به همهٔ کشورهای فعال\nعدد منفی پول کم می‌کند (خزانه زیر صفر نمی‌رود).")
        if len(parts) != 2:
            return await msg.answer(usage)
        target = parts[0].upper()
        amount = safe_int(parts[1].replace(",", "").replace("_", ""), 0)
        if amount == 0 or abs(amount) > 1_000_000_000:
            return await msg.answer("مبلغ باید عددی غیرصفر و حداکثر ۱٬۰۰۰٬۰۰۰٬۰۰۰ باشد.\n\n" + usage)
        async with ACTION_LOCK:
            if target == "ALL":
                targets = [(uid, p) for uid, p in all_players() if p.get("alive", True) is not False]
            else:
                uid, p = find_player_by_country(target)
                targets = [(uid, p)] if uid and p else []
            if not targets:
                return await msg.answer("کشور فعالی با این کد پیدا نشد.")
            for uid, p in targets:
                ensure_economy(p)
                p["money"] = max(0, safe_int(p.get("money")) + amount)
                pset(uid, p)
        verb = "اضافه شد به" if amount > 0 else "کم شد از"
        if target == "ALL":
            return await msg.answer(f"{abs(amount):,} دلار {verb} خزانهٔ {len(targets)} کشور فعال.")
        uid, p = targets[0]
        if bot:
            try:
                await bot.send_message(uid, f"مدیر بازی {abs(amount):,} دلار {'به خزانهٔ کشور شما اضافه کرد' if amount > 0 else 'از خزانهٔ کشور شما کم کرد'}.")
            except Exception as exc:
                print(f"[addmoney-notify-error] {exc}")
        await msg.answer(f"{abs(amount):,} دلار {verb} خزانهٔ {target}. موجودی جدید: {safe_int(p.get('money')):,} دلار.")

    @dp.message(Command("leaderboard"))
    async def cmd_leaderboard(msg: Message):
        if not is_admin_message(msg):
            return await msg.answer("این دستور فقط برای مدیران بازی در دسترس است.")
        parts = (msg.text or "").split()[1:]
        sort_key = parts[0].lower() if parts else "power"
        if sort_key not in LEADERBOARD_SORTS:
            return await msg.answer("استفاده: /leaderboard [power|army|money|income]")
        rows = leaderboard_rows(sort_key)
        if not rows:
            return await msg.answer("هنوز کشور فعالی در بازی نیست.")
        lines = [f"<b>جدول رده‌بندی · {LEADERBOARD_SORTS[sort_key]}</b>", ""]
        for index, row in enumerate(rows[:20], 1):
            lines.append(
                f"{index}. <b>{html_escape(str(row['name']))}</b> ({row['code']}) · {html_escape(str(row['ruler']))}\n"
                f"    قدرت کل {row['power']:,} | نظامی {row['army']:,} | خزانه {row['money']:,}$ | درآمد {row['income']:,}$/روز"
            )
        lines.append("")
        lines.append("مرتب‌سازی دیگر: /leaderboard army | money | income")
        await msg.answer("\n".join(lines), parse_mode="HTML")

    @dp.message(Command("status"))
    async def cmd_status(msg: Message):
        if not is_admin_message(msg):
            return await msg.answer("این دستور فقط برای مدیران بازی در گفتگوی خصوصی در دسترس است.")
        pl = all_players()
        lines = [f"[آمار] <b>آمار سیزن:</b> {len(pl)} از {sum(1 for c in COUNTRIES.values() if c.get('selectable') != 'no')} کشور تصاحب شده"]
        for uid, p in pl:
            code = p.get("c", "")
            c_name = COUNTRIES.get(code, {}).get("name_fa", code)
            ruler = p.get("name") or (f"@{p.get('username')}" if p.get('username') else str(uid))
            lines.append(f"• <b>{c_name}</b>: {ruler}")
        await msg.answer(chr(10).join(lines), parse_mode="HTML")

    @dp.message(Command("reset"))
    async def cmd_reset(msg: Message):
        if not is_admin_message(msg):
            return await msg.answer("شما دسترسی مدیریت ندارید.")
        p = msg.text.split()
        if len(p) < 2:
            return await msg.answer("استفاده: /reset [کد کشور مانند DE یا شناسه عددی]")
        t = p[1].strip().upper()
        uid, _ = find_player_by_country(t)
        if uid:
            pdel(uid)
            return await msg.answer(f"[تأیید] کشور {t} آزاد شد.")
        if t.isdigit():
            pdel(int(t))
            return await msg.answer(f"[تأیید] کاربر {t} ریست شد.")
        await msg.answer("کشور یا کاربری یافت نشد.")


def _economy_tick():
    # A corrupt or temporarily unavailable player record must not prevent the
    # remaining countries from receiving their daily settlement.
    for uid, player in all_players():
        try:
            if apply_daily_economy(player):
                pset(uid, player)
        except Exception as exc:
            print(f"[economy-player-error] uid={uid} {type(exc).__name__}: {exc}")
            continue
    # Resolve finished world events even when nobody opens the app.
    world_events_process(year_info(kget)["year"], kget, kset, pget, pset, on_resolved=queue_world_event_announcement)


def _trade_tick():
    trade_mod.tick(trade_context())


async def trade_scheduler():
    """Deliver arriving convoys even when nobody has the Mini App open."""
    while True:
        await asyncio.sleep(60)
        try:
            async with ACTION_LOCK:
                await asyncio.to_thread(_trade_tick)
        except Exception as exc:
            print(f"[trade-scheduler-error] {exc}")


async def economy_scheduler():
    """Daily settlement for every country at 00:00 Tehran time (plus catch-up)."""
    while True:
        try:
            async with ACTION_LOCK:
                # Blocking DB work runs in a worker thread so the bot, the Mini App
                # and /health stay responsive while the daily settlement runs.
                await asyncio.to_thread(_economy_tick)
        except Exception as exc:
            print(f"[economy-scheduler-error] {exc}")
        # Wake up exactly at 00:00 Asia/Tehran so the daily payout lands on time.
        until_midnight = next_settlement_at() - time.time()
        await asyncio.sleep(max(1.0, until_midnight + 1))


async def safe_bot_polling():
    # Keep Telegram update polling alive after transient network failures or a
    # short-lived getUpdates conflict during a Render zero-downtime deploy.
    retry_delay = 3
    while True:
        try:
            await dp.start_polling(bot, allowed_updates=dp.resolve_used_update_types())
            retry_delay = 3
            await asyncio.sleep(2)
        except asyncio.CancelledError:
            raise
        except Exception as exc:
            print(f"[bot-polling-error] {type(exc).__name__}: {exc}; retrying in {retry_delay}s")
            await asyncio.sleep(retry_delay)
            retry_delay = min(60, retry_delay * 2)


async def main():
    validate_runtime_security_config()
    global _MAIN_LOOP
    _MAIN_LOOP = asyncio.get_running_loop()
    economy_task = asyncio.create_task(economy_scheduler())
    trade_task = asyncio.create_task(trade_scheduler())
    polling_task = None
    app = web.Application(client_max_size=6 * 1024 * 1024)
    app.router.add_get("/health", health_handler)
    app.router.add_get("/api/catalog", catalog_handler)
    app.router.add_get("/flag/{code}/{government}.svg", revolution_flag_handler)
    app.router.add_get("/revolution-leader/{government}.svg", revolution_leader_handler)
    app.router.add_get("/intel-seal/{code}.svg", intel_seal_handler)
    app.router.add_get("/", index_handler)
    static_dir = os.path.join(BASE_DIR, "static")
    if os.path.isdir(static_dir):
        app.router.add_static("/static/", static_dir, name="static")

    app.router.add_get("/world_geo.json", geojson_handler)
    app.router.add_route("OPTIONS", "/api/{a}", options_handler)
    app.router.add_post("/api/{a}", api_handler)

    runner = web.AppRunner(app)
    await runner.setup()
    # Render routes traffic to the container port, so binding all interfaces is required.
    site = web.TCPSite(runner, "0.0.0.0", PORT)  # nosec B104

    try:
        await site.start()
        print(f"[*] WW2 Web server running on http://0.0.0.0:{PORT}")

        if bot and dp:
            try:
                bot_me = await bot.get_me()
                print(f"[*] Telegram Bot @{bot_me.username} connected successfully!")
            except Exception as exc:
                print(f"[bot-connection-warning] {exc}")
            polling_task = asyncio.create_task(safe_bot_polling())
        else:
            print("[*] Running in standalone web server mode (No BOT_TOKEN configured)")

        # Keep the web app and outbound statement publishing alive even if
        # Telegram polling is already running in another test process.
        await asyncio.Event().wait()
    finally:
        if polling_task:
            polling_task.cancel()
            try:
                await polling_task
            except asyncio.CancelledError:
                pass
        economy_task.cancel()
        try:
            await economy_task
        except asyncio.CancelledError:
            pass
        await runner.cleanup()
        if bot:
            await bot.session.close()


if __name__ == "__main__":
    asyncio.run(main())
