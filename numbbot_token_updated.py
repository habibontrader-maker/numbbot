# ==========================================
# INTEGRATED OTP MONITOR + BOT SYSTEM
# ==========================================

import requests
import time
import json
import os
import uuid
import threading
import random
import re
import html
import pyotp
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from bs4 import BeautifulSoup
from datetime import datetime, date, timedelta
from urllib.parse import urljoin, quote_plus
import logging
import sys
import itertools
import telebot
from langdetect import detect, DetectorFactory
from langdetect.lang_detect_exception import LangDetectException

# Set seed for consistent language detection
DetectorFactory.seed = 0

# ==========================================
# Logging Setup
# ==========================================
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# ==========================================
# Configuration (Token & Owner ID)
# ==========================================
TOKEN = "8910375822:AAF5CNGi8KUlgWVal0PVQ8jdZV9Ns6HFEw8"
BASE_URL = f"https://api.telegram.org/bot{TOKEN}"
FILE_URL = f"https://api.telegram.org/file/bot{TOKEN}/"

OWNER_ID = 7857957075
BOT_USERNAME = "@number_otp_advanced_bot"
DB_FILE = "mas_v4.json"
USERS_FILE = "users_data.json"
OTP_DB_FILE = "otp_data.json"  # Single OTP database

# ==========================================
# Default Language (English Only)
# ==========================================
DEFAULT_LANG = "en"

# ==========================================
# Premium Emoji Database
# ==========================================
PEM = {
    "ok": '<tg-emoji emoji-id="5352694861990501856">✅</tg-emoji>',
    "no": '<tg-emoji emoji-id="5420130255174145507">❌</tg-emoji>',
    "warn": '<tg-emoji emoji-id="5336944168944047463">⚠️</tg-emoji>',
    "admin": '<tg-emoji emoji-id="5353032893096567467">📊</tg-emoji>',
    "user": '<tg-emoji emoji-id="5352861489541714456">👤</tg-emoji>',
    "file": '<tg-emoji emoji-id="5352721946054268944">📁</tg-emoji>',
    "rocket": '<tg-emoji emoji-id="5352597830089347330">🚀</tg-emoji>',
    "graph": '<tg-emoji emoji-id="5352877703043258544">📊</tg-emoji>',
    "money": '<tg-emoji emoji-id="5348469219761626211">💸</tg-emoji>',
    "gift": '<tg-emoji emoji-id="5420396762189831222">🎁</tg-emoji>',
    "msg": '<tg-emoji emoji-id="5337302974806922068">💬</tg-emoji>',
    "gear": '<tg-emoji emoji-id="5420155432272438703">⚙️</tg-emoji>',
    "link": '<tg-emoji emoji-id="5420517437885943844">🔗</tg-emoji>',
    "trash": '<tg-emoji emoji-id="5422557736330106570">🗑</tg-emoji>',
    "upload": '<tg-emoji emoji-id="5353001161878182134">📤</tg-emoji>',
    "world": '<tg-emoji emoji-id="5336972142066047577">🌐</tg-emoji>',
    "lock": '<tg-emoji emoji-id="5353022963132174959">🔐</tg-emoji>',
    "phone": '<tg-emoji emoji-id="5337132498965010628">📱</tg-emoji>',
    "num": '<tg-emoji emoji-id="5352862640592949843">🔢</tg-emoji>',
    "pin": '<tg-emoji emoji-id="5352922460897452503">📍</tg-emoji>',
    "star": '<tg-emoji emoji-id="5352552689983067014">✨</tg-emoji>',
    "hi": '<tg-emoji emoji-id="5353027129250453493">👋</tg-emoji>',
    "otp": '<tg-emoji emoji-id="5337302974806922068">🔐</tg-emoji>'
}

GLOBAL_BODY_EMOJIS = {
    "➖": "5870818207383686839", "🚫": "5334807341109908955", "😒": "5334763399299506604",
    "🖥": "5334880948259427772", "🌐": "5334590977837403844", "🌟": "5337102391244263212",
    "🕓": "5336983442125001376", "⌛": "5337172996211648018", "💬": "5337302974806922068",
    "🔐": "5337255927735163754", "🍏": "5337132498965010628", "❔": "5336850036145823599",
    "⚠️": "5336944168944047463", "🔥": "5337267511261960341", "💸": "5348469219761626211",
    "🥚": "5348390922507817684", "👨‍⚖": "5334763399299506604", "🐁": "5348494358205207761",
    "🧻": "5348486915026884464", "⚗": "5346311574221000149", "🛴": "5348075478634766440",
    "📊": "5353032893096567467", "🔢": "5352862640592949843", "👤": "5352861489541714456",
    "📁": "5352721946054268944", "🚀": "5352597830089347330", "💎": "5352838545826420397",
    "📍": "5352922460897452503", "👋": "5353027129250453493", "✅": "5352694861990501856",
    "1️⃣": "5352651766288652742", "2️⃣": "5355186458418257716", "3️⃣": "5352867219028091093",
    "4️⃣": "5352566657216714037", "5️⃣": "5353086880835474989", "6️⃣": "5354859211975071385",
    "7️⃣": "5352859127309707652", "8️⃣": "5352957533600389988", "9️⃣": "5353060913463204207",
    "🔤": "5352727417842606016", "📣": "5352980533150259581", "📤": "5353001161878182134",
    "✨": "5352552689983067014", "🔹": "5352638632278660622", "🎙": "5355102594886833928",
    "💴": "5352985330628730418", "📅": "5352585194295564660", "📴": "5352974971167611327",
    "✏️": "5395444784611480792", "📱": "5337132498965010628", "🔗": "5420517437885943844",
    "❌": "5420130255174145507", "⚙️": "5420155432272438703", "🫂": "5420145051336485498",
    "➕": "5420323438508155202", "🗑": "5422557736330106570", "🎁": "5420396762189831222",
    "➤": "5420618897898381296", "🏢": "5420156334215565595", "💳": "5190899075968441286",
    "📝": "5192739271886282680", "🛡": "5190447043545438788", "🤝": "5192805934073685937",
    "💰": "5190576863226933563", "👀": "5190645917711114179", "🕹": "5193100774988617665",
    "🟢": "5192812028632274956", "🧪": "5190781475468915802", "🎨": "5190751148704833975",
    "📂": "5257969839313526622", "🌍": "5780471598922337683", "📌": "5318986077455795572",
    "📢": "5789428375261023681", "🆔": "5352862640592949843", "📈": "5352877703043258544",
    "🔔": "5352980533150259581", "🏦": "5348469219761626211", "🧾": "5192739271886282680",
    "👨‍⚖️": "5334763399299506604", "🔍": "5463352748751753567", "🔑": "5197288647275071607"
}

# ==========================================
# OTP Database - Single Source of Truth
# ==========================================
otp_db = {
    "processed_otps": {},  # hash -> {timestamp, number, sms, delivered_to}
    "sent_messages": set(),  # For in-memory deduplication
    "last_processed_time": None
}

def load_otp_db():
    global otp_db
    if os.path.exists(OTP_DB_FILE):
        try:
            with open(OTP_DB_FILE, "r", encoding='utf-8') as f:
                otp_db = json.load(f)
                # Ensure sent_messages is a set
                if "sent_messages" in otp_db:
                    otp_db["sent_messages"] = set(otp_db["sent_messages"])
                else:
                    otp_db["sent_messages"] = set()
                # Ensure processed_otps exists
                if "processed_otps" not in otp_db:
                    otp_db["processed_otps"] = {}
                logger.info(f"✅ OTP DB Loaded: {len(otp_db['processed_otps'])} records")
        except Exception as e:
            logger.error(f"❌ Error loading OTP DB: {e}")
            otp_db = {"processed_otps": {}, "sent_messages": set(), "last_processed_time": None}
    else:
        otp_db = {"processed_otps": {}, "sent_messages": set(), "last_processed_time": None}
        logger.info("📁 No OTP DB found, starting fresh")

def save_otp_db():
    try:
        # Convert set to list for JSON serialization
        db_copy = otp_db.copy()
        db_copy["sent_messages"] = list(otp_db["sent_messages"])
        with open(OTP_DB_FILE, "w", encoding='utf-8') as f:
            json.dump(db_copy, f, indent=4)
    except Exception as e:
        logger.error(f"❌ Error saving OTP DB: {e}")

def is_otp_processed(otp_hash):
    """Check if an OTP has been processed"""
    return otp_hash in otp_db["processed_otps"]

def mark_otp_processed(otp_hash, number, sms, delivery_status):
    """Mark an OTP as processed"""
    otp_db["processed_otps"][otp_hash] = {
        "timestamp": datetime.utcnow().isoformat(),
        "number": number,
        "sms": sms[:200],  # Store truncated SMS
        "delivered_to": delivery_status
    }
    otp_db["sent_messages"].add(otp_hash)
    
    # Cleanup old entries (keep last 10000)
    if len(otp_db["processed_otps"]) > 10000:
        sorted_keys = sorted(otp_db["processed_otps"].keys(), 
                           key=lambda k: otp_db["processed_otps"][k].get("timestamp", ""))
        for key in sorted_keys[:-10000]:
            del otp_db["processed_otps"][key]
            if key in otp_db["sent_messages"]:
                otp_db["sent_messages"].remove(key)
    
    save_otp_db()

# Load OTP DB at startup
load_otp_db()

# ==========================================
# OTP Dashboard Column Indexes
# ==========================================
IDX_DATE = 0
IDX_NUMBER = 1
IDX_SMS = 8

# Bot Settings
# ==========================================
bot_settings = {
    "admins": [OWNER_ID],
    "fw_groups": [],
    "otp_link": "https://t.me/Ultimate_Worldwide",
    "withdraw_on": True,
    "min_withdraw": 10,
    "max_withdraw": 1000,
    "withdraw_fee": 0.5,
    "otp_reward": 0.0002,
    "refer_reward": 0.03,
    "cooldown": 10,
    "support_link": "https://t.me/akiruzzamanahmed",
    "w_group": "",
    "fj_on": False,
    "fj_channels": [],
    "premium_flags": {
        "1": {"char": "🇺🇸", "iso": "US", "name": "United States", "id": "5913463998522592692"},
        "880": {"char": "🇧🇩", "iso": "BD", "name": "Bangladesh", "id": "5911365056594973179"},
        "91": {"char": "🇮🇳", "iso": "IN", "name": "India", "id": "5913754823643107921"},
        "92": {"char": "🇵🇰", "iso": "PK", "name": "Pakistan", "id": "5913705895375672082"},
        "44": {"char": "🇬🇧", "iso": "GB", "name": "United Kingdom", "id": "5913443365499703513"}
    },
    "premium_apps": {
        "FACEBOOK": {"char": "🚫", "id": "5334807341109908955", "name": "Facebook"},
        "WHATSAPP": {"char": "🚫", "id": "5334759662677957452", "name": "WhatsApp"}
    },
    "custom_messages": {},
    "referral_otp_required": 20,
    "referral_bonus_enabled": True,
    "enable_balance_reservation": True,
    "private_admin_group_id": "",
    "supported_networks": ["USDT (TRC20)", "USDT (BEP20)", "USDT (SOL)", "Binance Pay"],
    "send_otp_to_owner": False,
    "admin_group_set": False,
    "w_methods": ["bKash", "Nagad", "Rocket"],
    "num_per_request": 3,
    "num_share_limit": 1,
    # OTP Dashboard Settings
    "dashboard_configs": [
        {
            "name": "Lamix Panel",
            "base": "http://51.210.208.26",
            "ajax_path": "/ints/agent/res/data_smscdr.php",
            "login_page": "/ints/login",
            "login_post": "/ints/signin",
            "username": "Akiruzzaman266",
            "password": "41236543"
        },
        {
            "name": "Zyron Panel",
            "base": "http://151.80.19.204",
            "ajax_path": "/ints/agent/res/data_smscdr.php",
            "login_page": "/ints/login",
            "login_post": "/ints/signin",
            "username": "Akiruzzaman266",
            "password": "41236543"
        },
        {
            "name": "Green Panel",
            "base": "http://139.99.9.4",
            "ajax_path": "/ints/agent/res/data_smscdr.php",
            "login_page": "/ints/login",
            "login_post": "/ints/signin",
            "username": "Akiruzzaman266",
            "password": "41236543"
        },
        {
            "name": "hadi Panel",
            "base": "http://www.smshadi.net",
            "ajax_path": "/agent/res/data_smscdr.php",
            "login_page": "/login",
            "login_post": "/signin",
            "username": "Akiruzzaman266",
            "password": "41236543"
        },
        {
            "name": "Flex Panel",
            "base": "http://168.119.13.175",
            "ajax_path": "/ints/agent/res/data_smscdr.php",
            "login_page": "/ints/login",
            "login_post": "/ints/signin",
            "username": "Akiruzzaman266",
            "password": "41236543"
        },
    ],
    "otp_chat_ids": ["-1004371273663"],  # OTP group/channel IDs
    "dashboard_refresh_interval": 5,
    # New settings for OTP control
    "enable_otp_monitoring": True,
    "enable_user_otp_delivery": True,
    "enable_group_otp_delivery": True,
    "otp_deduplication_enabled": True
}

FS_KEYS = [
    "admins", "fw_groups", "otp_link", "withdraw_on",
    "min_withdraw", "max_withdraw", "withdraw_fee", "otp_reward", "refer_reward", "cooldown",
    "support_link", "w_group",
    "fj_on", "fj_channels", "referral_otp_required", "referral_bonus_enabled",
    "enable_balance_reservation", "private_admin_group_id", "supported_networks",
    "send_otp_to_owner", "admin_group_set", "w_methods",
    "num_per_request", "num_share_limit", "dashboard_configs", "otp_chat_ids",
    "dashboard_refresh_interval", "enable_otp_monitoring", "enable_user_otp_delivery",
    "enable_group_otp_delivery", "otp_deduplication_enabled"
]

# ==========================================
# Data Stores
# ==========================================
number_batches = {}
used_numbers_list = []
total_uploaded_stats = 0
total_assigned_stats = 0
recent_traffic = []
user_banned_cache = {}
temp_data = {}
user_cooldowns = {}
pending_withdrawals = {}
user_active_sessions = {}
all_known_users = set()

# Number-to-User mapping for OTP delivery
number_to_user = {}  # phone_number -> user_id
user_active_numbers = {}  # user_id -> [phone_numbers]

# ==========================================
# User Data Storage (Local JSON)
# ==========================================
user_cache = {}
users_db = {}

def load_users_db():
    global users_db, user_cache
    if os.path.exists(USERS_FILE):
        try:
            with open(USERS_FILE, "r", encoding='utf-8') as f:
                users_db = json.load(f)
                for uid, data in users_db.items():
                    user_cache[int(uid)] = data
            logger.info(f"✅ Users DB Loaded: {len(users_db)} users")
        except Exception as e:
            logger.error(f"❌ Error loading users DB: {e}")
            users_db = {}
    else:
        users_db = {}
        logger.info("📁 No users DB found, starting fresh")

def save_users_db():
    try:
        with open(USERS_FILE, "w", encoding='utf-8') as f:
            json.dump(users_db, f, indent=4)
    except Exception as e:
        logger.error(f"❌ Error saving users DB: {e}")

def get_user(user_id):
    user_id_str = str(user_id)
    if user_id_str in user_cache:
        return user_cache[user_id_str]
    
    if user_id_str in users_db:
        data = users_db[user_id_str]
        if "total_otps" not in data:
            data["total_otps"] = 0
        if "banned" not in data:
            data["banned"] = False
        if "verified" not in data:
            data["verified"] = False
        if "referral_otp_count" not in data:
            data["referral_otp_count"] = 0
        if "referral_bonus_paid" not in data:
            data["referral_bonus_paid"] = False
        if "referred_by" not in data:
            data["referred_by"] = None
        if "balance" not in data:
            data["balance"] = 0.00
        if "total_refers" not in data:
            data["total_refers"] = 0
        user_cache[user_id_str] = data
        return data
    else:
        new_user = {
            "user_id": user_id,
            "balance": 0.00,
            "total_refers": 0,
            "total_otps": 0,
            "banned": False,
            "verified": False,
            "referral_otp_count": 0,
            "referral_bonus_paid": False,
            "referred_by": None
        }
        users_db[user_id_str] = new_user
        user_cache[user_id_str] = new_user
        save_users_db()
        return new_user

def update_user_field(user_id, field, value):
    user_id_str = str(user_id)
    if user_id_str in user_cache:
        user_cache[user_id_str][field] = value
    if user_id_str in users_db:
        users_db[user_id_str][field] = value
        save_users_db()

def increment_user_field(user_id, field, amount=1):
    user_id_str = str(user_id)
    if user_id_str in user_cache:
        user_cache[user_id_str][field] = user_cache[user_id_str].get(field, 0) + amount
    if user_id_str in users_db:
        users_db[user_id_str][field] = users_db[user_id_str].get(field, 0) + amount
        save_users_db()

def update_balance(user_id, amount):
    user_id_str = str(user_id)
    new_balance = float(get_balance(user_id)) + float(amount)
    if user_id_str in user_cache:
        user_cache[user_id_str]["balance"] = new_balance
    if user_id_str in users_db:
        users_db[user_id_str]["balance"] = new_balance
        save_users_db()

def get_balance(user_id):
    user_data = get_user(user_id)
    return user_data.get("balance", 0.00)

# ==========================================
# Withdrawal System Functions (Local DB)
# ==========================================
withdrawals_db = {}
WITHDRAWALS_FILE = "withdrawals_data.json"

def load_withdrawals_db():
    global withdrawals_db
    if os.path.exists(WITHDRAWALS_FILE):
        try:
            with open(WITHDRAWALS_FILE, "r", encoding='utf-8') as f:
                withdrawals_db = json.load(f)
            logger.info(f"✅ Withdrawals DB Loaded: {len(withdrawals_db)} records")
        except Exception as e:
            logger.error(f"❌ Error loading withdrawals DB: {e}")
            withdrawals_db = {}
    else:
        withdrawals_db = {}

def save_withdrawals_db():
    try:
        with open(WITHDRAWALS_FILE, "w", encoding='utf-8') as f:
            json.dump(withdrawals_db, f, indent=4)
    except Exception as e:
        logger.error(f"❌ Error saving withdrawals DB: {e}")

def validate_wallet_address(network, address):
    address = address.strip()
    if network == "USDT (TRC20)":
        return address.startswith('T') and len(address) == 34
    elif network == "USDT (BEP20)":
        return address.startswith('0x') and len(address) == 42
    elif network == "USDT (SOL)":
        return 32 <= len(address) <= 44
    elif network == "Binance Pay":
        return len(address) > 0
    return False

def generate_withdrawal_id():
    return f"WD-{str(uuid.uuid4())[:8].upper()}"

def process_withdrawal_request(user_id, network, wallet_address, amount):
    min_w = bot_settings.get("min_withdraw", 10)
    max_w = bot_settings.get("max_withdraw", 1000)
    fee = bot_settings.get("withdraw_fee", 0.5)
    enable_reservation = bot_settings.get("enable_balance_reservation", True)
    
    if not bot_settings.get("withdraw_on", True):
        return False, "withdraw_disabled"
    
    bal = get_balance(user_id)
    if amount < min_w:
        return False, "below_minimum"
    if amount > max_w:
        return False, "max_limit_reached"
    if amount > bal:
        return False, "insufficient_balance"
    
    receive_amount = amount - fee
    if receive_amount <= 0:
        return False, "fee_exceeds_amount"
    
    withdrawal_id = generate_withdrawal_id()
    
    withdrawals_db[withdrawal_id] = {
        "withdrawal_id": withdrawal_id,
        "user_id": user_id,
        "network": network,
        "wallet_address": wallet_address,
        "amount": amount,
        "fee": fee,
        "receive_amount": receive_amount,
        "status": "pending",
        "request_time": datetime.utcnow().isoformat()
    }
    save_withdrawals_db()
    
    if enable_reservation:
        update_balance(user_id, -amount)
    
    admin_group = bot_settings.get("private_admin_group_id", "")
    if admin_group:
        send_withdrawal_request_to_admin(withdrawal_id, user_id, network, wallet_address, amount, fee, receive_amount)
    
    return True, {"withdrawal_id": withdrawal_id, "amount": amount, "fee": fee, "receive_amount": receive_amount, "network": network, "wallet_address": wallet_address}

def send_withdrawal_request_to_admin(withdrawal_id, user_id, network, wallet_address, amount, fee, receive_amount):
    admin_group = bot_settings.get("private_admin_group_id", "")
    if not admin_group:
        return
    
    try:
        user_info = get_user(user_id)
        balance = user_info.get('balance', 0)
    except:
        balance = 0
    
    msg = f"""💳 <b>NEW WITHDRAWAL REQUEST</b>
━━━━━━━━━━━━━━━━━━
🧾 <b>ID:</b> <code>{withdrawal_id}</code>
👤 <b>User:</b> <a href='tg://user?id={user_id}'>{user_id}</a>
💰 <b>Balance:</b> {balance} USDT
━━━━━━━━━━━━━━━━━━
💵 <b>Amount:</b> {amount} USDT
💸 <b>Fee:</b> {fee} USDT
📥 <b>Receive:</b> {receive_amount} USDT
🌐 <b>Network:</b> {network}
📱 <b>Wallet:</b> <code>{wallet_address}</code>
━━━━━━━━━━━━━━━━━━
⏰ <b>UTC Time:</b> {datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S')}
━━━━━━━━━━━━━━━━━━"""
    
    kb = {"inline_keyboard": [
        [{"text": "✅ Approve", "icon_custom_emoji_id": "5352694861990501856", "callback_data": f"wapp_{withdrawal_id}", "style": "success"},
         {"text": "❌ Reject", "icon_custom_emoji_id": "5420130255174145507", "callback_data": f"wrej_{withdrawal_id}", "style": "danger"}],
        [{"text": "👤 User Info", "icon_custom_emoji_id": "5352861489541714456", "callback_data": f"wuser_{withdrawal_id}", "style": "primary"},
         {"text": "💬 Message User", "icon_custom_emoji_id": "5337302974806922068", "callback_data": f"wmsg_{withdrawal_id}", "style": "primary"}]
    ]}
    
    send_message(admin_group, render_body_text(msg), reply_markup=kb)

def approve_withdrawal(withdrawal_id, transaction_hash=None):
    if withdrawal_id not in withdrawals_db:
        return False, "withdrawal_not_found"
    
    if withdrawals_db[withdrawal_id].get('status') != 'pending':
        return False, "already_processed"
    
    withdrawals_db[withdrawal_id]["status"] = "approved"
    withdrawals_db[withdrawal_id]["transaction_hash"] = transaction_hash
    withdrawals_db[withdrawal_id]["approval_time"] = datetime.utcnow().isoformat()
    save_withdrawals_db()
    
    withdrawal = withdrawals_db[withdrawal_id]
    user_id = withdrawal.get('user_id')
    amount = withdrawal.get('amount', 0)
    network = withdrawal.get('network', '')
    
    msg = f"""✅ <b>WITHDRAWAL APPROVED</b>
━━━━━━━━━━━━━━━━
🧾 <b>ID:</b> <code>{withdrawal_id}</code>
💰 <b>Amount:</b> {amount} USDT
🌐 <b>Network:</b> {network}
💳 <b>Status:</b> ✅ Approved
{'' if not transaction_hash else f'🔗 <b>Tx Hash:</b> <code>{transaction_hash}</code>'}
━━━━━━━━━━━━━━━━
📅 {datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S')}"""
    
    send_message(user_id, render_body_text(msg))
    return True, "approved"

def reject_withdrawal(withdrawal_id, reason):
    if withdrawal_id not in withdrawals_db:
        return False, "withdrawal_not_found"
    
    if withdrawals_db[withdrawal_id].get('status') != 'pending':
        return False, "already_processed"
    
    withdrawals_db[withdrawal_id]["status"] = "rejected"
    withdrawals_db[withdrawal_id]["rejection_reason"] = reason
    save_withdrawals_db()
    
    withdrawal = withdrawals_db[withdrawal_id]
    user_id = withdrawal.get('user_id')
    amount = withdrawal.get('amount', 0)
    network = withdrawal.get('network', '')
    
    if bot_settings.get("enable_balance_reservation", True):
        update_balance(user_id, amount)
    
    msg = f"""❌ <b>WITHDRAWAL REJECTED</b>
━━━━━━━━━━━━━━━━
🧾 <b>ID:</b> <code>{withdrawal_id}</code>
💰 <b>Amount:</b> {amount} USDT
🌐 <b>Network:</b> {network}
💳 <b>Status:</b> ❌ Rejected
📝 <b>Reason:</b> {reason}
━━━━━━━━━━━━━━━━
📅 {datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S')}"""
    
    send_message(user_id, render_body_text(msg))
    return True, "rejected"

# ==========================================
# Referral System
# ==========================================
def process_referral_otp(user_id):
    user_data = get_user(user_id)
    referred_by = user_data.get("referred_by")
    
    if not referred_by:
        return
    
    if user_data.get("referral_bonus_paid", False):
        return
    
    current_count = user_data.get("referral_otp_count", 0) + 1
    update_user_field(user_id, "referral_otp_count", current_count)
    
    required_otps = bot_settings.get("referral_otp_required", 20)
    if current_count >= required_otps:
        reward = bot_settings.get("refer_reward", 0.03)
        update_balance(referred_by, reward)
        increment_user_field(referred_by, "total_refers", 1)
        update_user_field(user_id, "referral_bonus_paid", True)
        
        ref_msg = get_message(
            referred_by,
            "referral_bonus_unlocked",
            reward=reward,
            user_id=user_id,
            otp_required=required_otps
        )
        send_message(referred_by, render_body_text(ref_msg))
        
        if not user_data.get("referral_notification_sent", False):
            update_user_field(user_id, "referral_notification_sent", True)
            initial_msg = get_message(
                referred_by,
                "new_referral",
                reward=0,
                user_id=user_id,
                otp_count=current_count,
                otp_required=required_otps
            )
            send_message(referred_by, render_body_text(initial_msg))

# ==========================================
# Helper Functions
# ==========================================
def get_user_language(user_id):
    return "en"

def set_user_language(user_id, lang_code):
    return False

def get_message(user_id, key, **kwargs):
    messages = {
        "welcome": "╔═══════════════╗\n       📊 NUMBER BOT\n╚═══════════════╝\n🚀 Welcome to Number & OTP Service\n━━━━━━━━━━━━\n✅ Choose an option below\nto continue using the bot.\n━━━━━━━━━━━━\n💎 Premium OTP Service",
        "get_number": "📌 Select a service:",
        "select_country": "📌 Select a country for {service}:",
        "traffic": "📊 <b>Traffic Overview</b>\n\n✅ Available Numbers: {{avail}}\n🚀 Assigned Numbers: {{assigned}}",
        "refer": "➖➖➖➖➖➖➖\n« 🎁 REFER & EARN »\n➖➖➖➖➖➖➖\n🔗 YOUR LINK:\n<code>{{ref_link}}</code>\n➖➖➖➖➖➖➖\n👤 TOTAL REFERS: <b>{{total_ref}}</b>\n➖➖➖➖➖➖➖\n📊 OTP PROGRESS: <b>{{otp_progress}}/{{otp_required}}</b>\n➖➖➖➖➖➖➖\n💰 EARNED: <b>{{total_earned}} USDT</b>\n➖➖➖➖➖➖➖\n💰 PER REFER: <b>{{ref_reward}} USDT</b>\n➖➖➖➖➖➖➖\n⚠️ <b>Referral Bonus Policy:</b>\nYou will receive the referral bonus only when the referred user completes {{otp_required}} OTP verifications.",
        "balance": "➖➖➖➖➖➖➖\n《 💰 YOUR BALANCE 》\n➖➖➖➖➖➖➖\n👤 User ID: <code>{{user_id}}</code>\n📊 Total OTPs: {{total_otp}}\n🤝 Total Referrals: {{total_ref}}\n💰 Balance: {{bal}} USDT\n➖➖➖➖➖➖➖\n📈 <b>Referral Earnings:</b> {{ref_earnings}} USDT\n📈 <b>OTP Earnings:</b> {{otp_earnings}} USDT",
        "withdrawal": "➖➖➖➖➖➖➖\n《 💸 WITHDRAWAL 》\n➖➖➖➖➖➖➖\n👋 Total OTPs: {{total_otp}}\n➖➖➖➖➖➖➖\n🫂 Total Referrals: {{total_ref}}\n➖➖➖➖➖➖➖\n💰 BALANCE: {{bal}} USDT\n➖➖➖➖➖➖➖\n🔐 MINIMUM: {{min_w}} USDT\n➖➖➖➖➖➖➖\nSELECT METHOD:",
        "support": "💬 Contact us for any help:",
        "admin_startup": "🤖 Bot Started Successfully!\n\n📊 System Status:\n- Referral System: Active ({{otp_required}} OTPs Required)\n- Withdrawal System: Active\n- Balance System: Active",
        "number_found": "✅ Number Found!",
        "no_numbers": "❌ No numbers or services available!",
        "out_of_stock": "❌ Number out of stock!",
        "cooldown": "⌛ Please wait {{cooldown}} seconds.",
        "banned": "🚫 <b>You are banned from using this bot!</b>\nIf you think this is a mistake, please contact support.",
        "force_join": "⚠️ <b>Please join our channels to use the bot!</b>",
        "withdraw_disabled": "❌ Withdrawals are currently disabled.",
        "insufficient_balance": "❌ You don't have enough balance!\n💰 Balance: {{bal}} USDT",
        "below_minimum": "❌ Minimum withdrawal is {{min_w}} USDT!\n💰 Balance: {{bal}} USDT",
        "withdraw_success": "✅ Your withdrawal request has been submitted!\n\n🧾 <b>Req ID:</b> {{req_id}}\n💰 <b>Amount:</b> {{amount}} USDT\n🏦 <b>Method:</b> {{method}}\n📱 <b>Number:</b> <code>{{number}}</code>",
        "withdraw_approved": "✅ Your {{amount}} USDT withdrawal request has been paid successfully!",
        "withdraw_rejected": "❌ Your {{amount}} USDT withdrawal request was rejected. Balance refunded.",
        "new_referral": "🎁 <b>New Referral !</b>\n------------------\n🔥 <b>You Received {{reward}} USDT</b>\n------------------\n👤 <b>From User ID:</b> <code>{{user_id}}</code>\n📊 <b>OTP Progress:</b> {{otp_count}}/{{otp_required}}",
        "referral_bonus_unlocked": "🎉 <b>REFERRAL BONUS UNLOCKED!</b>\n------------------\n🔥 <b>You Received {{reward}} USDT</b>\n------------------\n👤 <b>Referred User:</b> <code>{{user_id}}</code>\n📊 <b>OTPs Completed:</b> {{otp_required}}/{{otp_required}} ✅",
        "otp_reward": "✅ Added {{reward}} USDT for OTP verification!",
        "otp_received": "🔐 <b>NEW OTP RECEIVED!</b>\n━━━━━━━━━━━━━━━━━━\n📱 <b>Number:</b> <code>{{number}}</code>\n🔑 <b>Code:</b> <code>{{otp_code}}</code>\n📝 <b>Service:</b> {{service}}\n🌍 <b>Country:</b> {{country}}\n━━━━━━━━━━━━━━━━━━\n💰 <b>Reward:</b> +{{reward}} USDT"
    }
    msg = messages.get(key, key)
    for k, v in kwargs.items():
        msg = msg.replace("{{" + k + "}}", str(v))
    return msg

def get_button_text(user_id, key):
    buttons = {
        "get_number": "☎️ Get Number",
        "traffic": "📊 Traffic",
        "2fa": "🔐 2FA Online",
        "refer": "🎁 Refer",
        "balance": "💰 Balance",
        "withdraw": "💸 Withdraw",
        "support": "💬 Support",
        "admin": "⚙️ Admin Panel",
        "back": "🔙 Back",
        "close": "❌ Close",
        "cancel": "🚫 Cancel",
        "refresh": "🔄 Refresh",
        "copy": " Copy",
        "change_number": "🔄 Change Number",
        "otp_group": "📢 OTP Group"
    }
    return buttons.get(key, key)

# ==========================================
# Telegram API & Helpers
# ==========================================
tg_session = requests.Session()

def api_call(method, payload=None):
    url = f"{BASE_URL}/{method}"
    try:
        res = tg_session.post(url, json=payload, timeout=15)
        return res.json()
    except Exception as e:
        logger.error(f"API Call Error: {e}")
        return {}

def send_message(chat_id, text, reply_markup=None, parse_mode="HTML"):
    payload = {"chat_id": chat_id, "text": text, "parse_mode": parse_mode, "disable_web_page_preview": True}
    if reply_markup:
        payload["reply_markup"] = reply_markup
    return api_call("sendMessage", payload)

def send_photo(chat_id, photo_url_or_file_id, caption="", reply_markup=None, parse_mode="HTML"):
    payload = {"chat_id": chat_id, "photo": photo_url_or_file_id, "caption": caption, "parse_mode": parse_mode}
    if reply_markup:
        payload["reply_markup"] = reply_markup
    return api_call("sendPhoto", payload)

def edit_message(chat_id, message_id, text, reply_markup=None, parse_mode="HTML"):
    payload = {"chat_id": chat_id, "message_id": message_id, "text": text, "parse_mode": parse_mode, "disable_web_page_preview": True}
    if reply_markup:
        payload["reply_markup"] = reply_markup
    return api_call("editMessageText", payload)

def delete_message(chat_id, message_id):
    return api_call("deleteMessage", {"chat_id": chat_id, "message_id": message_id})

def answer_callback(callback_id, text="", show_alert=False):
    api_call("answerCallbackQuery", {"callback_query_id": callback_id, "text": text, "show_alert": show_alert})

def send_document(chat_id, filename, text_content):
    url = f"{BASE_URL}/sendDocument"
    files = {'document': (filename, text_content)}
    data = {'chat_id': chat_id}
    try:
        requests.post(url, data=data, files=files)
    except:
        pass

def copy_message(from_chat_id, msg_id, target_chat_id):
    return api_call("copyMessage", {"chat_id": target_chat_id, "from_chat_id": from_chat_id, "message_id": msg_id})

def render_body_text(text):
    if not text:
        return str(text)
    parts = re.split(r'(<tg-emoji.*?</tg-emoji>)', str(text))
    for i in range(len(parts)):
        if not parts[i].startswith('<tg-emoji'):
            for normal_emj, prem_id in GLOBAL_BODY_EMOJIS.items():
                if normal_emj in parts[i]:
                    parts[i] = parts[i].replace(normal_emj, f'<tg-emoji emoji-id="{prem_id}">{normal_emj}</tg-emoji>')
    return "".join(parts)

def extract_premium_html(msg):
    text = msg.get("text", msg.get("caption", ""))
    entities = msg.get("entities", msg.get("caption_entities", []))
    if not entities:
        return text
    try:
        b_text = text.encode('utf-16-le')
        c_entities = [e for e in entities if e.get("type") == "custom_emoji"]
        c_entities.sort(key=lambda x: x["offset"], reverse=True)
        for ent in c_entities:
            offset = ent["offset"] * 2
            length = ent["length"] * 2
            eid = ent["custom_emoji_id"]
            emoji_char = b_text[offset:offset+length].decode('utf-16-le')
            html_tag = f'<tg-emoji emoji-id="{eid}">{emoji_char}</tg-emoji>'
            replacement = html_tag.encode('utf-16-le')
            b_text = b_text[:offset] + replacement + b_text[offset+length:]
        return b_text.decode('utf-16-le')
    except Exception:
        return text

def get_flag_info_from_num(num):
    clean = num.replace("+", "").replace(" ", "")
    sorted_codes = sorted(bot_settings.get("premium_flags", {}).keys(), key=len, reverse=True)
    for code in sorted_codes:
        if clean.startswith(code):
            data = bot_settings["premium_flags"][code]
            return data["char"], data.get("iso", "XX"), data.get("id")
    return "🌍", "XX", None

def get_flag_and_code(num):
    char, iso, _ = get_flag_info_from_num(num)
    return char, iso

def get_flag_info_html(num_or_iso):
    if len(num_or_iso) == 2:
        for code, data in bot_settings.get("premium_flags", {}).items():
            if data.get("iso") == num_or_iso:
                eid = data.get("id")
                char = data.get("char")
                if eid:
                    return f'<tg-emoji emoji-id="{eid}">{char}</tg-emoji>'
                return char
        return "🌍"
    char, _, eid = get_flag_info_from_num(num_or_iso)
    if eid:
        return f'<tg-emoji emoji-id="{eid}">{char}</tg-emoji>'
    return char

def mask_number(num):
    clean = num.replace("+", "").replace(" ", "")
    if len(clean) > 6:
        return f"{clean[:3]}❖𝙊𝕏𝙃❖{clean[-3:]}"
    elif len(clean) > 2:
        return f"{clean[:1]}❖𝙊𝕏𝙃❖{clean[-1:]}"
    return clean

def is_admin(user_id):
    return user_id in bot_settings["admins"] or user_id == OWNER_ID

def check_force_join(user_id):
    if not bot_settings["fj_on"] or not bot_settings["fj_channels"]:
        return True
    if is_admin(user_id):
        return True
    for ch in bot_settings["fj_channels"]:
        res = api_call("getChatMember", {"chat_id": ch, "user_id": user_id})
        if res.get("ok") and res["result"]["status"] not in ["left", "kicked"]:
            continue
        else:
            return False
    return True

def send_force_join_msg(chat_id):
    kb = []
    for ch in bot_settings["fj_channels"]:
        url = f"https://t.me/{ch.replace('@', '')}" if ch.startswith("@") else ch
        kb.append([{"text": "Join Channel", "icon_custom_emoji_id": "5789428375261023681", "url": url, "style": "primary"}])
    kb.append([{"text": "Check Joined", "icon_custom_emoji_id": "5352694861990501856", "callback_data": "check_fj", "style": "success"}])
    send_message(chat_id, render_body_text(f"{PEM['warn']} <b>{get_message(chat_id, 'force_join')}</b>"), reply_markup={"inline_keyboard": kb})

def is_user_banned(user_id):
    if is_admin(user_id):
        return False
    if user_id in user_banned_cache and time.time() - user_banned_cache[user_id]['time'] < 60:
        return user_banned_cache[user_id]['banned']
    
    user_data = get_user(user_id)
    banned = user_data.get("banned", False)
    
    user_banned_cache[user_id] = {'banned': banned, 'time': time.time()}
    return banned

def parse_chat_id(text):
    text = text.strip()
    if text.startswith("-100") or (text.startswith("-") and text[1:].isdigit()):
        return text
    if "t.me/" in text:
        parts = text.split("/")
        username = parts[-1]
        if username:
            return "@" + username if not username.startswith("@") else username
    if text.startswith("@"):
        return text
    return "@" + text

# ==========================================
# OTP Dashboard Integration - COMPLETE
# ==========================================

# Country Codes Database with Short Names
COUNTRY_CODES = {
    "1": ("USA/Canada", "🇺🇸", "US"),
    "7": ("Kazakhstan", "🇰🇿", "KZ"),
    "20": ("Egypt", "🇪🇬", "EG"),
    "27": ("South Africa", "🇿🇦", "ZA"),
    "30": ("Greece", "🇬🇷", "GR"),
    "31": ("Netherlands", "🇳🇱", "NL"),
    "32": ("Belgium", "🇧🇪", "BE"),
    "33": ("France", "🇫🇷", "FR"),
    "34": ("Spain", "🇪🇸", "ES"),
    "36": ("Hungary", "🇭🇺", "HU"),
    "39": ("Italy", "🇮🇹", "IT"),
    "40": ("Romania", "🇷🇴", "RO"),
    "41": ("Switzerland", "🇨🇭", "CH"),
    "43": ("Austria", "🇦🇹", "AT"),
    "44": ("UK", "🇬🇧", "GB"),
    "45": ("Denmark", "🇩🇰", "DK"),
    "46": ("Sweden", "🇸🇪", "SE"),
    "47": ("Norway", "🇳🇴", "NO"),
    "48": ("Poland", "🇵🇱", "PL"),
    "49": ("Germany", "🇩🇪", "DE"),
    "51": ("Peru", "🇵🇪", "PE"),
    "52": ("Mexico", "🇲🇽", "MX"),
    "53": ("Cuba", "🇨🇺", "CU"),
    "54": ("Argentina", "🇦🇷", "AR"),
    "55": ("Brazil", "🇧🇷", "BR"),
    "56": ("Chile", "🇨🇱", "CL"),
    "57": ("Colombia", "🇨🇴", "CO"),
    "58": ("Venezuela", "🇻🇪", "VE"),
    "60": ("Malaysia", "🇲🇾", "MY"),
    "61": ("Australia", "🇦🇺", "AU"),
    "62": ("Indonesia", "🇮🇩", "ID"),
    "63": ("Philippines", "🇵🇭", "PH"),
    "64": ("New Zealand", "🇳🇿", "NZ"),
    "65": ("Singapore", "🇸🇬", "SG"),
    "66": ("Thailand", "🇹🇭", "TH"),
    "81": ("Japan", "🇯🇵", "JP"),
    "82": ("South Korea", "🇰🇷", "KR"),
    "84": ("Vietnam", "🇻🇳", "VN"),
    "86": ("China", "🇨🇳", "CN"),
    "90": ("Turkey", "🇹🇷", "TR"),
    "91": ("India", "🇮🇳", "IN"),
    "92": ("Pakistan", "🇵🇰", "PK"),
    "93": ("Afghanistan", "🇦🇫", "AF"),
    "94": ("Sri Lanka", "🇱🇰", "LK"),
    "95": ("Myanmar", "🇲🇲", "MM"),
    "98": ("Iran", "🇮🇷", "IR"),
    "211": ("South Sudan", "🇸🇸", "SS"),
    "212": ("Morocco", "🇲🇦", "MA"),
    "213": ("Algeria", "🇩🇿", "DZ"),
    "216": ("Tunisia", "🇹🇳", "TN"),
    "218": ("Libya", "🇱🇾", "LY"),
    "220": ("Gambia", "🇬🇲", "GM"),
    "221": ("Senegal", "🇸🇳", "SN"),
    "222": ("Mauritania", "🇲🇷", "MR"),
    "223": ("Mali", "🇲🇱", "ML"),
    "224": ("Guinea", "🇬🇳", "GN"),
    "225": ("Ivory Coast", "🇨🇮", "CI"),
    "226": ("Burkina Faso", "🇧🇫", "BF"),
    "227": ("Niger", "🇳🇪", "NE"),
    "228": ("Togo", "🇹🇬", "TG"),
    "229": ("Benin", "🇧🇯", "BJ"),
    "230": ("Mauritius", "🇲🇺", "MU"),
    "231": ("Liberia", "🇱🇷", "LR"),
    "232": ("Sierra Leone", "🇸🇱", "SL"),
    "233": ("Ghana", "🇬🇭", "GH"),
    "234": ("Nigeria", "🇳🇬", "NG"),
    "235": ("Chad", "🇹🇩", "TD"),
    "236": ("CAR", "🇨🇫", "CF"),
    "237": ("Cameroon", "🇨🇲", "CM"),
    "238": ("Cape Verde", "🇨🇻", "CV"),
    "239": ("Sao Tome", "🇸🇹", "ST"),
    "240": ("Eq. Guinea", "🇬🇶", "GQ"),
    "241": ("Gabon", "🇬🇦", "GA"),
    "242": ("Congo", "🇨🇬", "CG"),
    "243": ("DR Congo", "🇨🇩", "CD"),
    "244": ("Angola", "🇦🇴", "AO"),
    "245": ("Guinea-Bissau", "🇬🇼", "GW"),
    "248": ("Seychelles", "🇸🇨", "SC"),
    "249": ("Sudan", "🇸🇩", "SD"),
    "250": ("Rwanda", "🇷🇼", "RW"),
    "251": ("Ethiopia", "🇪🇹", "ET"),
    "252": ("Somalia", "🇸🇴", "SO"),
    "253": ("Djibouti", "🇩🇯", "DJ"),
    "254": ("Kenya", "🇰🇪", "KE"),
    "255": ("Tanzania", "🇹🇿", "TZ"),
    "256": ("Uganda", "🇺🇬", "UG"),
    "257": ("Burundi", "🇧🇮", "BI"),
    "258": ("Mozambique", "🇲🇿", "MZ"),
    "260": ("Zambia", "🇿🇲", "ZM"),
    "261": ("Madagascar", "🇲🇬", "MG"),
    "262": ("Reunion", "🇷🇪", "RE"),
    "263": ("Zimbabwe", "🇿🇼", "ZW"),
    "264": ("Namibia", "🇳🇦", "NA"),
    "265": ("Malawi", "🇲🇼", "MW"),
    "266": ("Lesotho", "🇱🇸", "LS"),
    "267": ("Botswana", "🇧🇼", "BW"),
    "268": ("Eswatini", "🇸🇿", "SZ"),
    "269": ("Comoros", "🇰🇲", "KM"),
    "350": ("Gibraltar", "🇬🇮", "GI"),
    "351": ("Portugal", "🇵🇹", "PT"),
    "352": ("Luxembourg", "🇱🇺", "LU"),
    "353": ("Ireland", "🇮🇪", "IE"),
    "354": ("Iceland", "🇮🇸", "IS"),
    "355": ("Albania", "🇦🇱", "AL"),
    "356": ("Malta", "🇲🇹", "MT"),
    "357": ("Cyprus", "🇨🇾", "CY"),
    "358": ("Finland", "🇫🇮", "FI"),
    "359": ("Bulgaria", "🇧🇬", "BG"),
    "370": ("Lithuania", "🇱🇹", "LT"),
    "371": ("Latvia", "🇱🇻", "LV"),
    "372": ("Estonia", "🇪🇪", "EE"),
    "373": ("Moldova", "🇲🇩", "MD"),
    "374": ("Armenia", "🇦🇲", "AM"),
    "375": ("Belarus", "🇧🇾", "BY"),
    "376": ("Andorra", "🇦🇩", "AD"),
    "377": ("Monaco", "🇲🇨", "MC"),
    "378": ("San Marino", "🇸🇲", "SM"),
    "380": ("Ukraine", "🇺🇦", "UA"),
    "381": ("Serbia", "🇷🇸", "RS"),
    "382": ("Montenegro", "🇲🇪", "ME"),
    "383": ("Kosovo", "🇽🇰", "XK"),
    "385": ("Croatia", "🇭🇷", "HR"),
    "386": ("Slovenia", "🇸🇮", "SI"),
    "387": ("Bosnia", "🇧🇦", "BA"),
    "389": ("N. Macedonia", "🇲🇰", "MK"),
    "420": ("Czech Rep", "🇨🇿", "CZ"),
    "421": ("Slovakia", "🇸🇰", "SK"),
    "423": ("Liechtenstein", "🇱🇮", "LI"),
    "500": ("Falkland", "🇫🇰", "FK"),
    "501": ("Belize", "🇧🇿", "BZ"),
    "502": ("Guatemala", "🇬🇹", "GT"),
    "503": ("El Salvador", "🇸🇻", "SV"),
    "504": ("Honduras", "🇭🇳", "HN"),
    "505": ("Nicaragua", "🇳🇮", "NI"),
    "506": ("Costa Rica", "🇨🇷", "CR"),
    "507": ("Panama", "🇵🇦", "PA"),
    "509": ("Haiti", "🇭🇹", "HT"),
    "591": ("Bolivia", "🇧🇴", "BO"),
    "592": ("Guyana", "🇬🇾", "GY"),
    "593": ("Ecuador", "🇪🇨", "EC"),
    "595": ("Paraguay", "🇵🇾", "PY"),
    "597": ("Suriname", "🇸🇷", "SR"),
    "598": ("Uruguay", "🇺🇾", "UY"),
    "670": ("Timor-Leste", "🇹🇱", "TL"),
    "673": ("Brunei", "🇧🇳", "BN"),
    "674": ("Nauru", "🇳🇷", "NR"),
    "675": ("PNG", "🇵🇬", "PG"),
    "676": ("Tonga", "🇹🇴", "TO"),
    "677": ("Solomon Is", "🇸🇧", "SB"),
    "678": ("Vanuatu", "🇻🇺", "VU"),
    "679": ("Fiji", "🇫🇯", "FJ"),
    "680": ("Palau", "🇵🇼", "PW"),
    "685": ("Samoa", "🇼🇸", "WS"),
    "686": ("Kiribati", "🇰🇮", "KI"),
    "687": ("New Caledonia", "🇳🇨", "NC"),
    "688": ("Tuvalu", "🇹🇻", "TV"),
    "689": ("Fr Polynesia", "🇵🇫", "PF"),
    "691": ("Micronesia", "🇫🇲", "FM"),
    "692": ("Marshall Is", "🇲🇭", "MH"),
    "850": ("North Korea", "🇰🇵", "KP"),
    "852": ("Hong Kong", "🇭🇰", "HK"),
    "853": ("Macau", "🇲🇴", "MO"),
    "855": ("Cambodia", "🇰🇭", "KH"),
    "856": ("Laos", "🇱🇦", "LA"),
    "960": ("Maldives", "🇲🇻", "MV"),
    "961": ("Lebanon", "🇱🇧", "LB"),
    "962": ("Jordan", "🇯🇴", "JO"),
    "963": ("Syria", "🇸🇾", "SY"),
    "964": ("Iraq", "🇮🇶", "IQ"),
    "965": ("Kuwait", "🇰🇼", "KW"),
    "966": ("Saudi Arabia", "🇸🇦", "SA"),
    "967": ("Yemen", "🇾🇪", "YE"),
    "968": ("Oman", "🇴🇲", "OM"),
    "970": ("Palestine", "🇵🇸", "PS"),
    "971": ("UAE", "🇦🇪", "AE"),
    "972": ("Israel", "🇮🇱", "IL"),
    "973": ("Bahrain", "🇧🇭", "BH"),
    "974": ("Qatar", "🇶🇦", "QA"),
    "975": ("Bhutan", "🇧🇹", "BT"),
    "976": ("Mongolia", "🇲🇳", "MN"),
    "977": ("Nepal", "🇳🇵", "NP"),
    "992": ("Tajikistan", "🇹🇯", "TJ"),
    "993": ("Turkmenistan", "🇹🇲", "TM"),
    "994": ("Azerbaijan", "🇦🇿", "AZ"),
    "995": ("Georgia", "🇬🇪", "GE"),
    "996": ("Kyrgyzstan", "🇰🇬", "KG"),
    "998": ("Uzbekistan", "🇺🇿", "UZ"),
}

# Language Names for detection
LANGUAGE_NAMES = {
    'af': 'Afrikaans', 'ar': 'Arabic', 'bg': 'Bulgarian', 'bn': 'Bengali',
    'ca': 'Catalan', 'cs': 'Czech', 'cy': 'Welsh', 'da': 'Danish',
    'de': 'German', 'el': 'Greek', 'en': 'English', 'es': 'Spanish',
    'et': 'Estonian', 'fa': 'Persian', 'fi': 'Finnish', 'fr': 'French',
    'gu': 'Gujarati', 'he': 'Hebrew', 'hi': 'Hindi', 'hr': 'Croatian',
    'hu': 'Hungarian', 'id': 'Indonesian', 'it': 'Italian', 'ja': 'Japanese',
    'kn': 'Kannada', 'ko': 'Korean', 'lt': 'Lithuanian', 'lv': 'Latvian',
    'mk': 'Macedonian', 'ml': 'Malayalam', 'mr': 'Marathi', 'ne': 'Nepali',
    'nl': 'Dutch', 'no': 'Norwegian', 'pa': 'Punjabi', 'pl': 'Polish',
    'pt': 'Portuguese', 'ro': 'Romanian', 'ru': 'Russian', 'sk': 'Slovak',
    'sl': 'Slovenian', 'so': 'Somali', 'sq': 'Albanian', 'sv': 'Swedish',
    'sw': 'Swahili', 'ta': 'Tamil', 'te': 'Telugu', 'th': 'Thai',
    'tl': 'Tagalog', 'tr': 'Turkish', 'uk': 'Ukrainian', 'ur': 'Urdu',
    'vi': 'Vietnamese', 'zh-cn': 'Chinese', 'zh-tw': 'Chinese'
}

def setup_dashboard_session(dash):
    """Initialize session with common headers for a dashboard"""
    if "session" not in dash:
        dash["session"] = requests.Session()
    dash["session"].headers.update({
        "User-Agent": "Mozilla/5.0 (Linux; Android 10)",
        "Accept": "application/json, text/javascript, */*; q=0.01",
        "X-Requested-With": "XMLHttpRequest",
        "Referer": dash["base"] + "/ints/agent/SMSCDRReports",
        "Accept-Language": "ar-EG,ar;q=0.9,en-US;q=0.8"
    })
    dash["login_page_url"] = dash["base"] + dash["login_page"]
    dash["login_post_url"] = dash["base"] + dash["login_post"]
    dash["ajax_url"] = dash["base"] + dash["ajax_path"]
    return dash

def login_dashboard(dash):
    """Login to a dashboard"""
    logger.info(f"[{dash['name']}] Attempting login...")
    
    try:
        resp = dash["session"].get(dash["login_page_url"], timeout=30)
        match = re.search(r'What is (\d+) \+ (\d+)', resp.text)
        if not match:
            logger.error(f"[{dash['name']}] ❌ Captcha not found on login page")
            return False
        
        num1, num2 = int(match.group(1)), int(match.group(2))
        captcha_answer = num1 + num2

        payload = {
            "username": dash["username"],
            "password": dash["password"],
            "capt": str(captcha_answer)
        }
        headers = {
            "Content-Type": "application/x-www-form-urlencoded",
            "Referer": dash["login_page_url"],
            "User-Agent": "Mozilla/5.0 (Linux; Android 10)",
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8"
        }

        resp = dash["session"].post(dash["login_post_url"], data=payload, headers=headers, timeout=30)
        
        if ("dashboard" in resp.text.lower() or "logout" in resp.text.lower() or 
            "/ints/agent" in resp.url or resp.url != dash["login_page_url"]):
            logger.info(f"[{dash['name']}] ✅ Login successful")
            return True
        else:
            logger.error(f"[{dash['name']}] ❌ Login failed")
            return False
    except Exception as e:
        logger.error(f"[{dash['name']}] ❌ Login error: {e}")
        return False

def build_ajax_url(dash, wide_range=False):
    """Build AJAX URL for fetching data"""
    if wide_range:
        start_date = date.today() - timedelta(days=3650)
        end_date = date.today() + timedelta(days=1)
    else:
        start_date = date.today()
        end_date = date.today() + timedelta(days=1)

    fdate1 = f"{start_date.strftime('%Y-%m-%d')} 00:00:00"
    fdate2 = f"{end_date.strftime('%Y-%m-%d')} 23:59:59"

    q = (
        f"fdate1={quote_plus(fdate1)}&fdate2={quote_plus(fdate2)}&frange=&fclient=&fnum=&fcli=&fgdate=&fgmonth=&fgrange="
        f"&fgclient=&fgnumber=&fgcli=&fg=0&sEcho=1&iColumns=9&sColumns=%2C%2C%2C%2C%2C%2C%2C%2C&iDisplayStart=0&iDisplayLength=5000"
        f"&mDataProp_0=0&mDataProp_1=1&mDataProp_2=2&mDataProp_3=3&mDataProp_4=4&mDataProp_5=5&mDataProp_6=6&mDataProp_7=7&mDataProp_8=8"
        f"&sSearch=&bRegex=false&iSortCol_0=0&sSortDir_0=desc&iSortingCols=1&_={int(time.time()*1000)}"
    )
    return dash["ajax_url"] + "?" + q

def fetch_ajax_json(dash, url):
    """Fetch JSON data from dashboard"""
    try:
        r = dash["session"].get(url, timeout=30)
        if r.status_code == 403 or ("login" in r.text.lower() and "login" in r.url.lower()):
            raise Exception("Session expired")
        r.raise_for_status()
        return r.json()
    except json.JSONDecodeError:
        raise Exception("Invalid JSON or redirected to login")
    except Exception as e:
        raise e

def extract_rows_from_json(j):
    """Extract rows from JSON response"""
    if j is None:
        return []
    for key in ("data", "aaData", "rows", "aa_data"):
        if isinstance(j, dict) and key in j:
            return j[key]
    if isinstance(j, list):
        return j
    if isinstance(j, dict):
        for v in j.values():
            if isinstance(v, list):
                return v
    return []

def clean_html(text):
    if not text:
        return ""
    text = str(text)
    text = re.sub(r'<[^>]+>', '', text)
    return text.strip()

def clean_number(number):
    if not number:
        return ""
    number = re.sub(r'\D', '', str(number))
    return number

def get_country_info(number):
    """Get country info from phone number"""
    number = number.strip().replace("+", "").replace(" ", "").replace("-", "")
    for code, (name, flag, short_name) in COUNTRY_CODES.items():
        if number.startswith(code):
            return name, flag, short_name
    return "Unknown", "🌍", "XX"

def detect_language_text(text):
    """Detect language of the SMS message with better accuracy"""
    if not text or len(text.strip()) < 2:
        return "English"
    
    try:
        clean_text = re.sub(r'[^a-zA-Z\u0600-\u06FF\u4e00-\u9fff\u3040-\u309f\u30a0-\u30ff\u0400-\u04FF\u0590-\u05FF\u0370-\u03FF]', ' ', text)
        clean_text = ' '.join(clean_text.split())
        
        if len(clean_text.strip()) < 3:
            if re.search(r'[\u0600-\u06FF]', text):
                return "Arabic"
            if re.search(r'[\u4e00-\u9fff]', text):
                return "Chinese"
            if re.search(r'[\u3040-\u309f\u30a0-\u30ff]', text):
                return "Japanese"
            if re.search(r'[\u0400-\u04FF]', text):
                return "Russian"
            if re.search(r'[\u0590-\u05FF]', text):
                return "Hebrew"
            if re.search(r'[\u0370-\u03FF]', text):
                return "Greek"
            return "English"
        
        from langdetect import detect
        DetectorFactory.seed = 0
        lang_code = detect(clean_text)
        return LANGUAGE_NAMES.get(lang_code, lang_code.upper())
        
    except (LangDetectException, Exception):
        if re.search(r'[\u0600-\u06FF]', text):
            return "Arabic"
        if re.search(r'[\u4e00-\u9fff]', text):
            return "Chinese"
        if re.search(r'[\u3040-\u309f\u30a0-\u30ff]', text):
            return "Japanese"
        if re.search(r'[\u0400-\u04FF]', text):
            return "Russian"
        if re.search(r'[\u0590-\u05FF]', text):
            return "Hebrew"
        if re.search(r'[\u0370-\u03FF]', text):
            return "Greek"
        if re.search(r'[a-zA-Z]', text):
            return "English"
        return "Unknown"

def extract_otp_code(message):
    """Extract OTP code from message"""
    patterns = [
        r'(?:code|رمز|كود|verification|تحقق|otp|pin)[:\s]+[‎]?(\d{3,8}(?:[- ]\d{3,4})?)',
        r'(\d{3})[- ](\d{3,4})',
        r'\b(\d{4,8})\b',
        r'[‎](\d{3,8})',
    ]
    for pattern in patterns:
        match = re.search(pattern, message, re.IGNORECASE)
        if match:
            if len(match.groups()) > 1:
                return ''.join(match.groups())
            return match.group(1).replace(' ', '').replace('-', '')
    all_numbers = re.findall(r'\d{4,8}', message)
    if all_numbers:
        return all_numbers[0]
    return "N/A"

def detect_service_name(message):
    """Detect service from message"""
    message_lower = message.lower()
    services = {
        "WHATSAPP": ["whatsapp", "واتساب", "واتس"],
        "FACEBOOK": ["facebook", "فيسبوك", "fb"],
        "INSTAGRAM": ["instagram", "انستقرام", "انستا"],
        "TELEGRAM": ["telegram", "تيليجرام"],
        "TWITTER": ["twitter", "تويتر"],
        "GOOGLE": ["google", "gmail", "جوجل"],
        "DISCORD": ["discord"],
        "LINE": ["line"],
        "VIBER": ["viber"],
        "SKYPE": ["skype"],
        "SNAPCHAT": ["snapchat"],
        "TIKTOK": ["tiktok", "tik tok"],
        "AMAZON": ["amazon"],
        "APPLE": ["apple"],
        "MICROSOFT": ["microsoft"],
        "LINKEDIN": ["linkedin"],
        "UBER": ["uber"],
        "AIRBNB": ["airbnb", "air bnb"],
        "NETFLIX": ["netflix"],
        "SPOTIFY": ["spotify"],
        "YOUTUBE": ["youtube"],
        "GITHUB": ["github"],
        "PINTEREST": ["pinterest"],
        "PAYPAL": ["paypal"],
        "BOOKING": ["booking"],
    }
    for service, keywords in services.items():
        for keyword in keywords:
            if keyword in message_lower:
                return service
    return "GENERAL"

def get_user_for_number(number):
    """Find which user has this number assigned"""
    clean_num = number.strip().replace("+", "").replace(" ", "").replace("-", "")
    
    for stored_num, user_id in number_to_user.items():
        stored_clean = stored_num.strip().replace("+", "").replace(" ", "").replace("-", "")
        if stored_clean == clean_num or stored_clean == clean_num[-10:]:
            return user_id
    
    return None

def format_otp_display(number, otp_code, service, language):
    """Format OTP message for display"""
    _, country_flag, country_short = get_country_info(number)
    masked_num = mask_number(number)
    message = f"{country_flag} #{country_short} {service} {masked_num}"
    return message

# ==========================================
# CORE OTP PROCESSING - COMPLETE
# ==========================================

def process_otp_and_deliver(date_str, number, sms, dashboard_name):
    """Complete OTP processing with user delivery and group forwarding"""
    
    # Check if OTP monitoring is enabled
    if not bot_settings.get("enable_otp_monitoring", True):
        logger.debug("OTP monitoring is disabled, skipping...")
        return False
    
    # Extract OTP details
    otp_code = extract_otp_code(sms)
    service = detect_service_name(sms)
    language = detect_language_text(sms)
    country_name, country_flag, country_short = get_country_info(number)
    
    # Create unique hash for deduplication
    message_hash = hashlib.md5(f"{number}_{sms[:100]}".encode()).hexdigest()
    
    # Check for duplicates
    if bot_settings.get("otp_deduplication_enabled", True):
        if is_otp_processed(message_hash):
            logger.debug(f"Duplicate OTP skipped: {number} - {otp_code}")
            return False
    
    # Track delivery status
    delivery_status = {"user": False, "groups": False}
    
    # ==========================================
    # 1. DELIVER TO USER (if number is assigned)
    # ==========================================
    if bot_settings.get("enable_user_otp_delivery", True):
        user_id = get_user_for_number(number)
        
        if user_id:
            try:
                # Update user's OTP count and balance
                increment_user_field(user_id, "total_otps", 1)
                reward = bot_settings.get("otp_reward", 0.0002)
                update_balance(user_id, reward)
                
                # Process referral bonus
                process_referral_otp(user_id)
                
                # Format and send OTP to user
                otp_text = get_message(
                    user_id,
                    "otp_received",
                    number=number,
                    otp_code=otp_code,
                    service=service,
                    country=country_name,
                    reward=reward
                )
                
                kb = {
                    "inline_keyboard": [
                        [
                            {"text": f"📋 {otp_code}", "copy_text": {"text": otp_code}, "style": "success"},
                            {"text": "📱 Get More", "callback_data": "back_to_main", "style": "primary"}
                        ]
                    ]
                }
                
                send_message(user_id, render_body_text(otp_text), reply_markup=kb)
                delivery_status["user"] = True
                logger.info(f"✅ OTP delivered to user {user_id} for number {number}")
                
                # Remove number from user's active session
                if user_id in user_active_numbers:
                    if number in user_active_numbers[user_id]:
                        user_active_numbers[user_id].remove(number)
                
                # Clean up number-to-user mapping
                for stored_num in list(number_to_user.keys()):
                    if number_to_user[stored_num] == user_id:
                        stored_clean = stored_num.replace("+", "").replace(" ", "").replace("-", "")
                        if stored_clean == number.replace("+", "").replace(" ", "").replace("-", ""):
                            del number_to_user[stored_num]
                
                if user_id in user_active_sessions:
                    del user_active_sessions[user_id]
                    
            except Exception as e:
                logger.error(f"Error delivering OTP to user {user_id}: {e}")
    
    # ==========================================
    # 2. FORWARD TO GROUPS
    # ==========================================
    if bot_settings.get("enable_group_otp_delivery", True):
        try:
            # Format for group display
            masked_num = mask_number(number)
            service_short = service[:2].upper()
            clean_num = number.replace("+", "").replace(" ", "").replace("-", "")
            
            # Get last digits for display
            if len(clean_num) > 10:
                display_num = clean_num[-10:]
            elif len(clean_num) > 7:
                display_num = clean_num[-7:]
            else:
                display_num = clean_num
            
            # Build group message
            group_message = f"{country_flag} #{country_short} #{service_short} {display_num}\n{language if language != 'Unknown' else 'English'}"
            
            keyboard = {
                "inline_keyboard": [
                    [
                        {"text": f"📋 {otp_code}", "copy_text": {"text": otp_code}, "style": "success"}
                    ],
                    [
                        {"text": "🤖 Number Bot", "url": "https://t.me/Ultimate_Worldwide_Hub_Bot", "style": "primary"},
                        {"text": "📢 Main Channel", "url": "https://t.me/Ultimate_WorldwideHub", "style": "danger"}
                    ]
                ]
            }
            
            # Send to all OTP groups
            group_success = False
            for chat_id in bot_settings.get("otp_chat_ids", []):
                try:
                    payload = {
                        "chat_id": chat_id,
                        "text": group_message,
                        "parse_mode": "HTML",
                        "reply_markup": json.dumps(keyboard)
                    }
                    resp = requests.post(f"https://api.telegram.org/bot{TOKEN}/sendMessage", data=payload, timeout=10)
                    if resp.status_code == 200:
                        group_success = True
                        logger.debug(f"OTP sent to group {chat_id}")
                    else:
                        logger.warning(f"Failed to send to group {chat_id}: {resp.status_code}")
                except Exception as e:
                    logger.error(f"Error sending to group {chat_id}: {e}")
            
            delivery_status["groups"] = group_success
            
        except Exception as e:
            logger.error(f"Error forwarding OTP to groups: {e}")
    
    # ==========================================
    # 3. MARK AS PROCESSED
    # ==========================================
    mark_otp_processed(message_hash, number, sms, delivery_status)
    
    # Log success
    logger.info(f"OTP processed: {number} | {otp_code} | User: {delivery_status['user']} | Groups: {delivery_status['groups']}")
    
    return True

# ==========================================
# Dashboard Monitoring Thread
# ==========================================
dashboard_sessions = {}
dashboard_last_times = {}
dashboard_consecutive_errors = {}

def init_dashboards():
    """Initialize dashboard sessions"""
    for dash in bot_settings.get("dashboard_configs", []):
        if "name" not in dash:
            continue
        dash_copy = dash.copy()
        dash_copy["session"] = requests.Session()
        dash_copy["is_logged_in"] = False
        setup_dashboard_session(dash_copy)
        dashboard_sessions[dash_copy["name"]] = dash_copy
        dashboard_last_times[dash_copy["name"]] = None
        dashboard_consecutive_errors[dash_copy["name"]] = 0
        logger.info(f"✅ Dashboard initialized: {dash_copy['name']}")

def monitor_dashboards():
    """Main monitoring loop for dashboards"""
    logger.info("🚀 Starting OTP Dashboard Monitoring...")
    
    init_dashboards()
    
    for name, dash in dashboard_sessions.items():
        if login_dashboard(dash):
            dash["is_logged_in"] = True
            logger.info(f"[{name}] ✅ Initial login successful")
        else:
            logger.warning(f"[{name}] ⚠️ Initial login failed")
    
    logger.info("🔍 Fetching latest messages from dashboards...")
    for name, dash in dashboard_sessions.items():
        try:
            if not dash["is_logged_in"]:
                continue
            url = build_ajax_url(dash, wide_range=True)
            j = fetch_ajax_json(dash, url)
            rows = extract_rows_from_json(j)
            if rows:
                valid_rows = []
                for row in rows:
                    if not isinstance(row, list) or len(row) <= IDX_SMS:
                        continue
                    date_val = clean_html(row[IDX_DATE])
                    num_val = clean_number(row[IDX_NUMBER])
                    sms_val = clean_html(row[IDX_SMS])
                    if date_val and '-' in date_val and ':' in date_val and num_val and len(num_val) >= 10 and sms_val and len(sms_val) > 5:
                        valid_rows.append(row)
                
                if valid_rows:
                    def get_datetime(row):
                        try:
                            return datetime.strptime(clean_html(row[IDX_DATE]), "%Y-%m-%d %H:%M:%S")
                        except:
                            return datetime.min
                    valid_rows.sort(key=get_datetime, reverse=True)
                    latest_row = valid_rows[0]
                    date_str = clean_html(latest_row[IDX_DATE])
                    number = clean_number(latest_row[IDX_NUMBER])
                    sms = clean_html(latest_row[IDX_SMS])
                    
                    logger.info(f"[{name}] ✅ Latest: {mask_number(number)} at {date_str}")
                    process_otp_and_deliver(date_str, number, sms, name)
                    dashboard_last_times[name] = date_str
        except Exception as e:
            logger.error(f"[{name}] ⚠️ Initial fetch error: {e}")
    
    logger.info("✅ Starting continuous dashboard monitoring...")
    
    dash_names = list(dashboard_sessions.keys())
    while True:
        for name in dash_names:
            try:
                dash = dashboard_sessions[name]
                
                if not dash["is_logged_in"]:
                    logger.info(f"[{name}] 🔁 Re-logging in...")
                    if login_dashboard(dash):
                        dash["is_logged_in"] = True
                    else:
                        logger.warning(f"[{name}] ❌ Login failed, skipping cycle")
                        time.sleep(bot_settings.get("dashboard_refresh_interval", 5))
                        continue
                
                url = build_ajax_url(dash)
                j = fetch_ajax_json(dash, url)
                rows = extract_rows_from_json(j)
                
                if rows:
                    valid_rows = []
                    for row in rows:
                        if not isinstance(row, list) or len(row) <= IDX_SMS:
                            continue
                        date_val = clean_html(row[IDX_DATE])
                        num_val = clean_number(row[IDX_NUMBER])
                        sms_val = clean_html(row[IDX_SMS])
                        if date_val and '-' in date_val and ':' in date_val and num_val and len(num_val) >= 10 and sms_val and len(sms_val) > 5:
                            valid_rows.append(row)
                    
                    if valid_rows:
                        def get_datetime(row):
                            try:
                                return datetime.strptime(clean_html(row[IDX_DATE]), "%Y-%m-%d %H:%M:%S")
                            except:
                                return datetime.min
                        valid_rows.sort(key=get_datetime, reverse=True)
                        latest_row = valid_rows[0]
                        date_str = clean_html(latest_row[IDX_DATE])
                        number = clean_number(latest_row[IDX_NUMBER])
                        sms = clean_html(latest_row[IDX_SMS])
                        
                        if (dashboard_last_times[name] is None or date_str > dashboard_last_times[name]):
                            logger.info(f"[{name}] 🆕 New OTP! Number: {mask_number(number)}")
                            process_otp_and_deliver(date_str, number, sms, name)
                            dashboard_last_times[name] = date_str
                            dashboard_consecutive_errors[name] = 0
                else:
                    logger.debug(f"[{name}] [=] No data received")
                
                # Cleanup old messages from memory
                if len(otp_db["sent_messages"]) > 5000:
                    save_otp_db()
                
            except KeyboardInterrupt:
                logger.info("⛔ Manual stop received")
                return
            except Exception as e:
                dashboard_consecutive_errors[name] += 1
                logger.error(f"[{name}] ❌ Error ({dashboard_consecutive_errors[name]}/5): {e}")
                if dashboard_consecutive_errors[name] >= 5:
                    logger.warning(f"[{name}] ⛔ Pausing after 5 errors")
                    dash["is_logged_in"] = False
                    time.sleep(30)
                    dashboard_consecutive_errors[name] = 0
            
            time.sleep(bot_settings.get("dashboard_refresh_interval", 5))

# ==========================================
# Data Persistence Functions
# ==========================================
def load_db():
    global bot_settings, number_batches, used_numbers_list, total_uploaded_stats, total_assigned_stats, recent_traffic
    global all_known_users, number_to_user, user_active_numbers

    if os.path.exists(DB_FILE):
        try:
            with open(DB_FILE, "r", encoding='utf-8') as f:
                data = json.load(f)
                saved_settings = data.get("bot_settings", {})
                for key, val in saved_settings.items():
                    if key not in FS_KEYS:
                        if key == "custom_messages":
                            for m_key, m_val in val.items():
                                bot_settings["custom_messages"][m_key] = m_val
                        else:
                            bot_settings[key] = val
                number_batches = data.get("number_batches", {})
                used_numbers_list = data.get("used_numbers_list", [])
                total_uploaded_stats = data.get("total_uploaded_stats", 0)
                total_assigned_stats = data.get("total_assigned_stats", 0)
                recent_traffic = data.get("recent_traffic", [])
                all_known_users = set(data.get("all_known_users", []))
                number_to_user = data.get("number_to_user", {})
                user_active_numbers = data.get("user_active_numbers", {})
            logger.info("✅ Local Stock/UI DB Loaded Successfully!")
        except Exception as e:
            logger.error(f"❌ Error loading local DB: {e}")
    
    load_users_db()
    load_withdrawals_db()
    load_otp_db()

def save_local_db():
    local_data = {
        "bot_settings": {k: v for k, v in bot_settings.items() if k not in FS_KEYS},
        "number_batches": number_batches,
        "used_numbers_list": used_numbers_list,
        "total_uploaded_stats": total_uploaded_stats,
        "total_assigned_stats": total_assigned_stats,
        "recent_traffic": recent_traffic,
        "all_known_users": list(all_known_users),
        "number_to_user": number_to_user,
        "user_active_numbers": user_active_numbers
    }
    try:
        with open(DB_FILE, "w", encoding='utf-8') as f:
            json.dump(local_data, f, indent=4)
    except Exception as e:
        pass

def save_db():
    save_local_db()
    save_users_db()
    save_withdrawals_db()
    save_otp_db()

load_db()

# ==========================================
# Main Menu (From Original Bot)
# ==========================================
def main_menu(user_id):
    kb = [
        [
            {"text": get_button_text(user_id, "get_number"), "icon_custom_emoji_id": "5337132498965010628", "style": "primary"}
        ],
        [
            {"text": get_button_text(user_id, "traffic"), "icon_custom_emoji_id": "5352877703043258544", "style": "success"},
            {"text": get_button_text(user_id, "2fa"), "icon_custom_emoji_id": "5267421176841398765", "style": "primary"}
        ],
        [
            {"text": get_button_text(user_id, "refer"), "icon_custom_emoji_id": "5420396762189831222", "style": "success"},
            {"text": get_button_text(user_id, "balance"), "icon_custom_emoji_id": "5190576863226933563", "style": "primary"}
        ],
        [
            {"text": get_button_text(user_id, "support"), "icon_custom_emoji_id": "5420145051336485498", "style": "primary"}
        ]
    ]
    if is_admin(user_id):
        kb.append([{"text": get_button_text(user_id, "admin"), "icon_custom_emoji_id": "5420155432272438703", "style": "danger"}])
    return {"keyboard": kb, "resize_keyboard": True}

def get_cancel_kb(user_id):
    return {"inline_keyboard": [[{"text": get_button_text(user_id, "cancel"), "icon_custom_emoji_id": "5267490665117275176", "callback_data": "cancel_state", "style": "danger"}]]}

# ==========================================
# Admin Panel Keyboards (From Original Bot)
# ==========================================
def get_admin_text(user_id):
    users_count = len(all_known_users)
    total_files = len(number_batches)
    available_nums = sum(len(b["numbers"]) for b in number_batches.values())

    txt = f"""
{PEM['admin']} <b>ADMIN CONTROL PANEL</b> {PEM['admin']}
━━━━━━━━━━━━━━━━━━

{PEM['graph']} <b>DATABASE OVERVIEW</b>
— — — — — — — — — —
{PEM['user']} Users      » {users_count}
{PEM['file']} Files      » {total_files}
{PEM['num']} Numbers    » {total_uploaded_stats}
{PEM['ok']} Assigned   » {total_assigned_stats}
{PEM['rocket']} Available  » {available_nums}

{PEM['graph']} <b>STOCK LEVEL</b>
— — — — — — — — — —
[██████░░░░░░░░░] {available_nums} free
"""
    return render_body_text(txt)

def admin_panel_keyboard(user_id):
    return {"inline_keyboard": [
        [{"text": "LEADER BOARD SYSTEM", "icon_custom_emoji_id": "5353032893096567467", "callback_data": "lb_main", "style": "success"}],
        [{"text": "Upload Number", "icon_custom_emoji_id": "5353001161878182134", "callback_data": "upload_num", "style": "primary"},
         {"text": "Delete files", "icon_custom_emoji_id": "5422557736330106570", "callback_data": "delete_files", "style": "danger"}],
        [{"text": "Broadcast", "icon_custom_emoji_id": "5789428375261023681", "callback_data": "broadcast_msg", "style": "success"},
         {"text": "System", "icon_custom_emoji_id": "5420155432272438703", "callback_data": "system_settings", "style": "primary"}],
        [{"text": "Used number", "icon_custom_emoji_id": "5352694861990501856", "callback_data": "show_used", "style": "success"},
         {"text": "Unused number", "icon_custom_emoji_id": "5352597830089347330", "callback_data": "show_unused", "style": "success"}],
        [{"text": "OTP Settings", "icon_custom_emoji_id": "5353022963132174959", "callback_data": "otp_system_settings", "style": "primary"},
         {"text": "Close", "icon_custom_emoji_id": "5420130255174145507", "callback_data": "close_msg", "style": "danger"}]]
}

def otp_system_settings_keyboard():
    """Keyboard for OTP system settings"""
    return {"inline_keyboard": [
        [{"text": f"OTP Monitoring: {'ON' if bot_settings.get('enable_otp_monitoring', True) else 'OFF'}", 
          "icon_custom_emoji_id": "5353022963132174959", 
          "callback_data": "toggle_otp_monitor", 
          "style": "primary"}],
        [{"text": f"User Delivery: {'ON' if bot_settings.get('enable_user_otp_delivery', True) else 'OFF'}", 
          "icon_custom_emoji_id": "5352861489541714456", 
          "callback_data": "toggle_user_otp", 
          "style": "success"}],
        [{"text": f"Group Delivery: {'ON' if bot_settings.get('enable_group_otp_delivery', True) else 'OFF'}", 
          "icon_custom_emoji_id": "5337302974806922068", 
          "callback_data": "toggle_group_otp", 
          "style": "primary"}],
        [{"text": f"Deduplication: {'ON' if bot_settings.get('otp_deduplication_enabled', True) else 'OFF'}", 
          "icon_custom_emoji_id": "5352721946054268944", 
          "callback_data": "toggle_dedup", 
          "style": "primary"}],
        [{"text": "OTP Groups", 
          "icon_custom_emoji_id": "5190447043545438788", 
          "callback_data": "manage_otp_groups", 
          "style": "danger"}],
        [{"text": "Manage Dashboards", 
          "icon_custom_emoji_id": "5353032893096567467", 
          "callback_data": "manage_dashboards", 
          "style": "success"}],
        [{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "back_to_admin", "style": "danger"}]]
}

def manage_dashboards_keyboard():
    """Keyboard for managing OTP dashboards"""
    kb = []
    for idx, dash in enumerate(bot_settings.get("dashboard_configs", [])):
        name = dash.get("name", f"Panel {idx+1}")
        status = "🟢" if idx < len(dashboard_sessions) and dashboard_sessions.get(name, {}).get("is_logged_in", False) else "🔴"
        kb.append([{"text": f"{status} {name}", "callback_data": f"dash_view_{idx}", "style": "primary"}])
    kb.append([{"text": "Refresh All Dashboards", "icon_custom_emoji_id": "5465368548702446780", "callback_data": "refresh_dashboards", "style": "success"}])
    kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "otp_system_settings", "style": "danger"}])
    return {"inline_keyboard": kb}

def system_settings_keyboard(user_id):
    return {"inline_keyboard": [
        [{"text": "Force Join System", "icon_custom_emoji_id": "5420517437885943844", "callback_data": "manage_fj", "style": "primary"},
         {"text": "Admin Management", "icon_custom_emoji_id": "5420145051336485498", "callback_data": "manage_admins", "style": "danger"}],
        [{"text": "OTP Group", "icon_custom_emoji_id": "5190447043545438788", "callback_data": "manage_otp_groups", "style": "danger"},
         {"text": "User Management", "icon_custom_emoji_id": "5193063022226086560", "callback_data": "user_management", "style": "primary"}],
        [{"text": "Reward Settings", "icon_custom_emoji_id": "5193100774988617665", "callback_data": "reward_settings", "style": "primary"},
         {"text": "Premium Emoji", "icon_custom_emoji_id": "5352552689983067014", "callback_data": "manage_emojis", "style": "success"}],
        [{"text": "Menu Design", "icon_custom_emoji_id": "5190751148704833975", "callback_data": "menu_design_list", "style": "primary"}],
        [{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "back_to_admin", "style": "danger"}]]
}

def reward_settings_keyboard(user_id):
    admin_group_status = "SET ✅" if bot_settings.get("private_admin_group_id") else "NOT SET ❌"
    admin_group_id = bot_settings.get("private_admin_group_id", "Not Set")
    
    return {"inline_keyboard": [
        [{"text": f"WITHDRAW: {'ON' if bot_settings['withdraw_on'] else 'OFF'}", "icon_custom_emoji_id": "5348469219761626211", "callback_data": "hmz_toggle_w", "style": "primary"}],
        [{"text": f"MIN WITHDRAW: {bot_settings['min_withdraw']}", "icon_custom_emoji_id": "5352877703043258544", "callback_data": "hmz_min_w", "style": "success"},
         {"text": f"MAX WITHDRAW: {bot_settings['max_withdraw']}", "icon_custom_emoji_id": "5352877703043258544", "callback_data": "hmz_max_w", "style": "primary"}],
        [{"text": f"WITHDRAW FEE: {bot_settings['withdraw_fee']}", "icon_custom_emoji_id": "5348469219761626211", "callback_data": "hmz_fee", "style": "primary"},
         {"text": f"OTP REWARD: {bot_settings['otp_reward']}", "icon_custom_emoji_id": "5190576863226933563", "callback_data": "hmz_otp_r", "style": "success"}],
        [{"text": f"REFER REWARD: {bot_settings['refer_reward']}", "icon_custom_emoji_id": "5420396762189831222", "callback_data": "hmz_ref_r", "style": "success"},
         {"text": f"REFER OTPs: {bot_settings['referral_otp_required']}", "icon_custom_emoji_id": "5352862640592949843", "callback_data": "hmz_ref_otp", "style": "primary"}],
        [{"text": f"COOLDOWN: {bot_settings['cooldown']}s", "icon_custom_emoji_id": "5337172996211648018", "callback_data": "hmz_cool", "style": "primary"},
         {"text": f"NUM/REQ: {bot_settings.get('num_per_request', 3)}", "icon_custom_emoji_id": "5352862640592949843", "callback_data": "hmz_num_req", "style": "success"}],
        [{"text": f"NUM/SHARE: {bot_settings.get('num_share_limit', 1)}", "icon_custom_emoji_id": "5352862640592949843", "callback_data": "hmz_num_share", "style": "primary"},
         {"text": f"BALANCE RES: {'ON' if bot_settings.get('enable_balance_reservation', True) else 'OFF'}", "icon_custom_emoji_id": "5353022963132174959", "callback_data": "hmz_toggle_res", "style": "success"}],
        [{"text": "NETWORKS", "icon_custom_emoji_id": "5336972142066047577", "callback_data": "manage_networks", "style": "primary"},
         {"text": f"ADMIN GROUP: {admin_group_status}", "icon_custom_emoji_id": "5420517437885943844", "callback_data": "hmz_admin_group", "style": "success"}],
        [{"text": f"ADMIN GROUP ID: {admin_group_id[:15] + '...' if len(admin_group_id) > 15 else admin_group_id}", "icon_custom_emoji_id": "5352862640592949843", "callback_data": "view_admin_group", "style": "primary"}],
        [{"text": "WITHDRAW METHODS", "icon_custom_emoji_id": "5348469219761626211", "callback_data": "manage_w_methods", "style": "success"}],
        [{"text": f"SEND OTP TO OWNER: {'ON' if bot_settings.get('send_otp_to_owner', False) else 'OFF'}", "icon_custom_emoji_id": "5337302974806922068", "callback_data": "hmz_toggle_otp_owner", "style": "primary"}],
        [{"text": "BACK", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "system_settings", "style": "danger"}]]
}

# ==========================================
# UI Keyboard & Menu Builders (From Original Bot)
# ==========================================
def build_traffic_ui(user_id):
    global recent_traffic
    current_time = time.time()
    recent_traffic = [t for t in recent_traffic if current_time - t.get("time", 0) <= 3600]
    
    stats = {}
    for t in recent_traffic:
        srv = t.get("service", "Unknown")
        iso = t.get("iso", "XX")
        flag = t.get("flag", "🌍")
        
        if srv not in stats:
            stats[srv] = {}
        if iso not in stats[srv]:
            stats[srv][iso] = {"count": 0, "flag": flag}
        stats[srv][iso]["count"] += 1
        
    txt = "╔═════════════════╗\n║  📈 <b>NETWORK TRAFFIC</b>\n╚═════════════════╝\n\n"
    
    kb = []
    if not stats:
        txt += "<i>No recent traffic found in the last hour...</i>\n"
    else:
        srv_totals = []
        for srv, countries in stats.items():
            total = sum(c["count"] for c in countries.values())
            srv_totals.append((srv, total, countries))
        
        srv_totals.sort(key=lambda x: x[1], reverse=True)
        
        for srv, total, countries in srv_totals:
            app_full_name, prem_app_html = get_service_info_html(srv)
            txt += f"[ {prem_app_html} <b>{app_full_name}</b> ]\n│\n"
            
            c_list = sorted(countries.items(), key=lambda x: x[1]["count"], reverse=True)
            c_list = c_list[:7]
            
            for i, (iso, c_data) in enumerate(c_list):
                prem_flag_html = get_flag_info_html(iso)
                count = c_data["count"]
                
                c_name = iso
                for code, fdata in bot_settings.get("premium_flags", {}).items():
                    if fdata.get("iso") == iso:
                        c_name = fdata.get("name", iso)
                        break
                        
                txt += f"├ {prem_flag_html} <b>{c_name} ({iso})</b>\n"
                txt += f"│ ╰ Success: {count}\n"
                if i < len(c_list) - 1:
                    txt += "│\n"
            txt += "\n"
        
        for srv, _, _ in srv_totals:
            safe_srv = srv[:20]
            app_full_name, _ = get_service_info_html(safe_srv, safe_srv)
            kb.append([{"text": f"Explore {app_full_name} Range", "icon_custom_emoji_id": "5190645917711114179", "callback_data": f"exp_rng_{safe_srv}", "style": "success"}])
            
    txt = render_body_text(txt)
    kb.append([{"text": get_button_text(user_id, "refresh"), "icon_custom_emoji_id": "5465368548702446780", "callback_data": "refresh_traffic", "style": "primary"}])
    kb.append([{"text": get_button_text(user_id, "close"), "icon_custom_emoji_id": "5420130255174145507", "callback_data": "close_msg", "style": "danger"}])
    
    return txt, {"inline_keyboard": kb}

def get_service_info_html(service_text, msg_text=""):
    s = str(service_text).upper().strip()
    m = str(msg_text).lower().strip()
    apps = bot_settings.get("premium_apps", {})
    
    detected_service = s
    if m:
        for service_key, keywords in SERVICE_SMS_KEYWORDS.items():
            for kw in keywords:
                if kw in m:
                    detected_service = service_key.upper()
                    break
            if detected_service != s:
                break

    clean_s = re.sub(r'[^\w\s]', '', detected_service).strip()
    
    for app_name, data in apps.items():
        if app_name == detected_service or app_name == clean_s or app_name in detected_service or detected_service in app_name:
            full_name = data.get("name", app_name.title())
            char = data.get("char", "📱")
            eid = data.get("id")
            if eid:
                return full_name, f'<tg-emoji emoji-id="{eid}">{char}</tg-emoji>'
            return full_name, char
            
    if len(detected_service) > 20:
        return "Message", "💬"
        
    return detected_service.title(), "📱"

# SERVICE_SMS_KEYWORDS for detection
SERVICE_SMS_KEYWORDS = {
    "whatsapp": ["whatsapp", "wa", "wap", "w/a", "whatsapp business", "wa.me", "wa code", "wh", "واتساب", "واتساپ", "واٹس ایپ", "व्हाट्सएप", "वाट्सएप", "वॉट्सऐप", "व्हाट्सप्प", "হোয়াটসঅ্যাপ", "হোটসঅ্যাপ", "ватсап", "уотсап", "вотсап", "ватс апп", "వాట్సాప్", "വാട്‌സ്ആപ്പ്", "வாட்ஸ்அப்", "ವಾಟ್ಸಾಪ್", "વોટ્સએપ", "ਵਟਸਐਪ", "ହ୍ଵାଟସ୍ ଆପ୍", "වට්ස්ඇප්", "วอตส์แอปป์", "วอทส์แอพ", "ဝက်စ်အက်ပ်", "វ៉តសាប់", "ວອດແອັບ", "ワッツアップ", "왓츠앱", "whatsapp的", "whatsapp验证码", "וואטסאפ", "γουάτσαπ", "ዋትስአፕ", "ვოთსაფი", "վոթսափ"],
    "facebook": ["facebook", "fb", "meta", "fbook", "fb code", "facebook code", "فيسبوك", "فيس بوك"],
    "instagram": ["instagram", "insta", "ig", "ig code", "instagram code", "انستغرام", "انستقرام"],
    "telegram": ["telegram", "tg", "tele", "telegram code", "tg code", "t.me", "تيليجرام", "تليجرام"],
    "tiktok": ["tiktok", "tik tok", "tikvideo", "tiktok code", "tik code", "تيك توك"],
    "snapchat": ["snapchat", "snap", "snap code", "سناب شات"],
    "twitter": ["twitter", "x.com", "x code", "twitter code", "تويتر"],
    "discord": ["discord", "discord code", "ديسكورد"],
    "viber": ["viber", "viber code", "فايبر"],
    "line": ["line", "line code", "line verification", "لاين"],
    "wechat": ["wechat", "we chat", "wechat code", "وي تشات"],
    "signal": ["signal", "signal code", "سيجنال"],
    "linkedin": ["linkedin", "linked in", "لينكد إن"],
    "imo": ["imo", "imo code", "imo verification", "ايمو"],
    "kakaotalk": ["kakao", "kakaotalk", "كاكاو"],
    "qq": ["qq", "tencent qq"],
    "vk": ["vk", "vkontakte"],
    "google": ["google", "gmail", "youtube", "g-", "google voice", "جوجل", "غوغل"],
    "microsoft": ["microsoft", "ms", "outlook", "live.com", "hotmail"],
    "apple": ["apple", "icloud", "itunes", "apple id"],
    "yahoo": ["yahoo", "yahoo code", "ymail"],
    "protonmail": ["proton", "protonmail"],
    "binance": ["binance", "bnb", "binances"],
    "coinbase": ["coinbase"],
    "okx": ["okx", "okex"],
    "kucoin": ["kucoin"],
    "bybit": ["bybit"],
    "huobi": ["huobi", "htx"],
    "mexc": ["mexc"],
    "trustwallet": ["trust wallet", "trustwallet"],
    "bkash": ["bkash", "b-kash", "bkash code"],
    "nagad": ["nagad", "nagad code"],
    "rocket": ["rocket", "dutch bangla"],
    "upay": ["upay", "upay code"],
    "paypal": ["paypal", "pay pal"],
    "paytm": ["paytm"],
    "cashapp": ["cash app", "cashapp"],
    "wise": ["wise", "transferwise"],
    "amazon": ["amazon", "amzn", "amazon code"],
    "ebay": ["ebay"],
    "aliexpress": ["aliexpress", "ali express"],
    "alibaba": ["alibaba"],
    "daraz": ["daraz", "daraz code"],
    "foodpanda": ["foodpanda", "food panda"],
    "uber": ["uber", "uber code", "uber verification", "uber eats"],
    "pathao": ["pathao", "pathao ride"],
    "netflix": ["netflix", "netflix code"],
    "spotify": ["spotify", "spotify code"],
    "steam": ["steam", "steam guard"],
    "epicgames": ["epic games", "epicgames"],
    "roblox": ["roblox", "roblox code"],
    "riotgames": ["riot", "riot games", "valorant", "league of legends"],
    "garena": ["garena", "free fire", "freefire"],
    "playstation": ["playstation", "psn"],
    "1xbet": ["1xbet", "1x bet"],
    "melbet": ["melbet", "melbet code"],
    "linebet": ["linebet"],
    "bet365": ["bet365"],
    "megapari": ["megapari"],
    "tinder": ["tinder", "tinder code"],
    "bumble": ["bumble"],
    "badoo": ["badoo"]
}

# ==========================================
# MAIN MESSAGE HANDLER (From Original Bot - Modified)
# ==========================================
user_states = {}

def handle_message(msg):
    global total_uploaded_stats, total_assigned_stats
    chat_id = msg["chat"]["id"]
    chat_type = msg["chat"].get("type", "private")
    
    if chat_type != "private":
        return
        
    text = msg.get("text", "")
    register_user_local(chat_id)
    
    from_user = msg.get("from", {})
    username = from_user.get("username", "")
    first_name = from_user.get("first_name", "")

    if is_user_banned(chat_id):
        send_message(chat_id, render_body_text(get_message(chat_id, "banned")))
        return
    
    if text.startswith("/start"):
        parts = text.split()
        if len(parts) > 1 and parts[1].isdigit():
            inviter = int(parts[1])
            if inviter != chat_id:
                user_data = get_user(chat_id)
                if not user_data.get("referred_by"):
                    update_user_field(chat_id, "referred_by", inviter)
                    update_user_field(chat_id, "referral_bonus_paid", False)
                    update_user_field(chat_id, "referral_otp_count", 0)
        
        c_msg = bot_settings["custom_messages"].get("start", {})
        txt = render_body_text(get_message(chat_id, "welcome"))
        kb = []
        for b in c_msg.get("buttons", []):
            b_copy = b.copy()
            if "style" not in b_copy:
                b_copy["style"] = "primary"
            kb.append([b_copy])
        
        if kb:
            send_message(chat_id, txt, reply_markup={"inline_keyboard": kb})
            send_message(chat_id, render_body_text(f"{PEM['gear']} Navigation Menu:"), reply_markup=main_menu(chat_id))
        else:
            send_message(chat_id, txt, reply_markup=main_menu(chat_id))
        return
        
    if not check_force_join(chat_id):
        send_force_join_msg(chat_id)
        return
    
    get_num_btn = get_button_text(chat_id, "get_number")
    traffic_btn = get_button_text(chat_id, "traffic")
    twofa_btn = get_button_text(chat_id, "2fa")
    refer_btn = get_button_text(chat_id, "refer")
    balance_btn = get_button_text(chat_id, "balance")
    support_btn = get_button_text(chat_id, "support")
    admin_btn = get_button_text(chat_id, "admin")
    
    MAIN_MENU_CMDS = [get_num_btn, traffic_btn, twofa_btn, refer_btn, balance_btn, support_btn, admin_btn]
    
    is_main_cmd = False
    if text in MAIN_MENU_CMDS or text.startswith("/start"):
        if chat_id in user_states:
            del user_states[chat_id]
        if chat_id in temp_data:
            del temp_data[chat_id]
        is_main_cmd = True
    
    if chat_id in user_states and not is_main_cmd:
        state = user_states[chat_id]
        
        if state == "wait_for_admin_group" and text:
            admin_group_id = text.strip()
            if admin_group_id.startswith("-100") or admin_group_id.startswith("-"):
                bot_settings["private_admin_group_id"] = admin_group_id
                bot_settings["admin_group_set"] = True
                save_db()
                delete_message(chat_id, msg["message_id"])
                if chat_id in temp_data and "msg_id" in temp_data[chat_id]:
                    edit_message(chat_id, temp_data[chat_id]["msg_id"], render_body_text(f"✅ Admin Group ID Set Successfully!\n\n📌 Group ID: <code>{admin_group_id}</code>\n\nAll withdrawal requests will be sent to this group."), reply_markup=reward_settings_keyboard(chat_id))
                else:
                    send_message(chat_id, render_body_text(f"✅ Admin Group ID Set Successfully!\n\n📌 Group ID: <code>{admin_group_id}</code>"))
                if chat_id in user_states:
                    del user_states[chat_id]
                if chat_id in temp_data:
                    del temp_data[chat_id]
            else:
                send_message(chat_id, render_body_text("❌ Invalid Group ID! Please send a valid group ID (e.g. -1001234567890)"), reply_markup=get_cancel_kb(chat_id))
            return

        elif state == "wait_for_add_wm" and text:
            new_method = text.strip()
            if "w_methods" not in bot_settings:
                bot_settings["w_methods"] = []
            if new_method not in bot_settings["w_methods"]:
                bot_settings["w_methods"].append(new_method)
                save_db()
                delete_message(chat_id, msg["message_id"])
                if chat_id in temp_data and "msg_id" in temp_data[chat_id]:
                    edit_message(chat_id, temp_data[chat_id]["msg_id"], render_body_text(f"✅ Withdrawal Method Added Successfully!\n\n📌 Method: <b>{new_method}</b>"), reply_markup=w_methods_keyboard())
                else:
                    send_message(chat_id, render_body_text(f"✅ Withdrawal Method Added: <b>{new_method}</b>"))
            else:
                send_message(chat_id, render_body_text(f"❌ Method <b>{new_method}</b> already exists!"))
            if chat_id in user_states:
                del user_states[chat_id]
            if chat_id in temp_data:
                del temp_data[chat_id]
            return

        elif state == "wait_for_add_network" and text:
            new_network = text.strip()
            if "supported_networks" not in bot_settings:
                bot_settings["supported_networks"] = []
            if new_network not in bot_settings["supported_networks"]:
                bot_settings["supported_networks"].append(new_network)
                save_db()
                delete_message(chat_id, msg["message_id"])
                if chat_id in temp_data and "msg_id" in temp_data[chat_id]:
                    edit_message(chat_id, temp_data[chat_id]["msg_id"], render_body_text(f"✅ Network Added Successfully!\n\n📌 Network: <b>{new_network}</b>"), reply_markup=manage_networks_keyboard())
                else:
                    send_message(chat_id, render_body_text(f"✅ Network Added: <b>{new_network}</b>"))
            else:
                send_message(chat_id, render_body_text(f"❌ Network <b>{new_network}</b> already exists!"))
            if chat_id in user_states:
                del user_states[chat_id]
            if chat_id in temp_data:
                del temp_data[chat_id]
            return

        elif state == "wait_for_um_bal_uid" and text:
            target_uid_str = text.strip()
            if not target_uid_str.isdigit():
                send_message(chat_id, render_body_text("❌ Invalid ID! Please send a numeric User ID."), reply_markup=get_cancel_kb(chat_id))
                return
            target_uid = int(target_uid_str)
            user_data = get_user(target_uid)
            if not user_data:
                send_message(chat_id, render_body_text("❌ User not found in database!"), reply_markup=get_cancel_kb(chat_id))
                return
            current_bal = user_data.get('balance', 0.00)
            temp_data[chat_id]["target_uid"] = target_uid
            user_states[chat_id] = "wait_for_um_bal_amt"
            send_message(chat_id, render_body_text(f"✅ User found!\n💰 Current Balance: {current_bal} $\n\n📝 Send the amount to ADD (e.g. 50) or REMOVE (e.g. -50):"), reply_markup=get_cancel_kb(chat_id))
            return

        elif state == "wait_for_um_bal_amt" and text:
            try:
                amt = float(text.strip())
                target_uid = temp_data[chat_id]["target_uid"]
                update_balance(target_uid, amt)
                send_message(chat_id, render_body_text(f"{PEM['ok']} Balance updated successfully for {target_uid}!"), reply_markup=main_menu(chat_id))
                send_message(target_uid, render_body_text(f"🔔 Your balance has been adjusted by <b>{amt} $</b> by an Admin."))
                del user_states[chat_id]
                del temp_data[chat_id]
            except ValueError:
                send_message(chat_id, render_body_text("❌ Invalid amount! Please send a number."), reply_markup=get_cancel_kb(chat_id))
            return

        elif state == "wait_for_um_ban_uid" and text:
            target_uid_str = text.strip()
            if not target_uid_str.isdigit():
                send_message(chat_id, render_body_text("❌ Invalid ID!"), reply_markup=get_cancel_kb(chat_id))
                return
            target_uid = int(target_uid_str)
            user_data = get_user(target_uid)
            if not user_data:
                send_message(chat_id, render_body_text("❌ User not found in database!"), reply_markup=get_cancel_kb(chat_id))
                return
            current_status = user_data.get("banned", False)
            new_status = not current_status
            update_user_field(target_uid, "banned", new_status)
            
            user_banned_cache[target_uid] = {'banned': new_status, 'time': time.time()}
            
            status_text = "BANNED 🚫" if new_status else "UNBANNED ✅"
            send_message(chat_id, render_body_text(f"✅ User {target_uid} has been {status_text}!"), reply_markup=main_menu(chat_id))
            del user_states[chat_id]
            del temp_data[chat_id]
            return

        elif state == "wait_for_um_prof_uid" and text:
            target_uid_str = text.strip()
            if not target_uid_str.isdigit():
                send_message(chat_id, render_body_text("❌ Invalid ID!"), reply_markup=get_cancel_kb(chat_id))
                return
            target_uid = int(target_uid_str)
            
            user_info = get_user(target_uid)
            if not user_info:
                send_message(chat_id, render_body_text("❌ User not found in database!"), reply_markup=get_cancel_kb(chat_id))
                return
            
            balance = user_info.get('balance', 0)
            total_otp = user_info.get('total_otps', 0)
            total_ref = user_info.get('total_refers', 0)
            is_banned = user_info.get('banned', False)
            referral_otp_count = user_info.get('referral_otp_count', 0)
            join_date = user_info.get('join_date', 'N/A')
            
            required_otps = bot_settings.get('referral_otp_required', 20)
            
            prof_text = f"""👤 <b>USER PROFILE</b>
━━━━━━━━━━━━━━━━━━
🆔 <b>User ID:</b> <code>{target_uid}</code>
━━━━━━━━━━━━━━━━━━
💰 <b>Balance:</b> {balance} USDT
🔐 <b>OTPs Received:</b> {total_otp}
🤝 <b>Total Refers:</b> {total_ref}
📊 <b>Referral OTP Progress:</b> {referral_otp_count}/{required_otps}
🚫 <b>Banned:</b> {'Yes' if is_banned else 'No'}
📅 <b>Joined:</b> {join_date}
━━━━━━━━━━━━━━━━━━"""
            
            kb = {"inline_keyboard": [[{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "user_management", "style": "primary"}]]}
            send_message(chat_id, render_body_text(prof_text), reply_markup=kb)
            del user_states[chat_id]
            del temp_data[chat_id]
            return

        elif state == "wait_for_menu_text" and text:
            try:
                menu_key = temp_data[chat_id]["menu_key"]
                formatted_html_text = extract_premium_html(msg)
                
                bot_settings["custom_messages"][menu_key]["text"] = formatted_html_text
                save_db()
                
                delete_message(chat_id, msg["message_id"])
                
                preview_text = render_body_text(formatted_html_text)
                success_text = f"{PEM['ok']} <b>Message Body Updated successfully!</b>\n\n🎨 <b>Editing: {menu_key.upper()}</b>\n\nPreview of current Text:\n{preview_text}"
                edit_message(chat_id, temp_data[chat_id]["msg_id"], render_body_text(success_text), reply_markup=menu_edit_options_keyboard(menu_key))
            except Exception as e:
                send_message(chat_id, f"❌ Error saving text: {e}")
            finally:
                if chat_id in user_states:
                    del user_states[chat_id]
                if chat_id in temp_data:
                    del temp_data[chat_id]
            return
            
        elif state == "wait_for_menu_btn" and text:
            try:
                menu_key = temp_data[chat_id]["menu_key"]
                if "-" in text:
                    parts = text.split("-", 1)
                    btn_text = parts[0].strip()
                    btn_url = parts[1].strip()
                    
                    emoji_id = None
                    emoji_char = ""
                    for ent in msg.get("entities", []):
                        if ent.get("type") == "custom_emoji":
                            emoji_id = ent.get("custom_emoji_id")
                            offset = ent.get("offset", 0)
                            length = ent.get("length", 0)
                            b_text = text.encode('utf-16-le')
                            emoji_char = b_text[offset*2:(offset+length)*2].decode('utf-16-le')
                            break
                            
                    if emoji_char:
                        btn_text = btn_text.replace(emoji_char, "").strip()
                        
                    btn_data = {"text": btn_text, "url": btn_url, "style": "primary"}
                    if emoji_id:
                        btn_data["icon_custom_emoji_id"] = emoji_id
                        
                    bot_settings["custom_messages"][menu_key]["buttons"].append(btn_data)
                    save_db()
                    delete_message(chat_id, msg["message_id"])
                    edit_message(chat_id, temp_data[chat_id]["msg_id"], render_body_text(f"{PEM['gear']} <b>Edit Inline Buttons: {menu_key.upper()}</b>"), reply_markup=menu_buttons_list_keyboard(menu_key))
                else:
                    send_message(chat_id, render_body_text(f"{PEM['no']} Invalid format. Use <code>Button Text - https://link.com</code>"))
            except Exception:
                pass
            finally:
                if chat_id in user_states:
                    del user_states[chat_id]
                if chat_id in temp_data:
                    del temp_data[chat_id]
            return

        elif state == "wait_for_emoji_extract":
            entities = msg.get("entities", [])
            custom_emoji_id = None
            emoji_text = ""
            for ent in entities:
                if ent.get("type") == "custom_emoji":
                    custom_emoji_id = ent.get("custom_emoji_id")
                    offset = ent.get("offset", 0)
                    length = ent.get("length", 0)
                    b_text = msg.get("text", "").encode('utf-16-le')
                    emoji_text = b_text[offset*2:(offset+length)*2].decode('utf-16-le')
                    break
            
            if custom_emoji_id:
                temp_data[chat_id] = {"id": custom_emoji_id, "char": emoji_text}
                user_states[chat_id] = "wait_for_emoji_details"
                send_message(chat_id, render_body_text(f"{PEM['ok']} Emoji ID পাওয়া গেছে: <code>{custom_emoji_id}</code>\n\n📌 এখন এটি সেভ করার জন্য টাইপ এবং নাম লিখুন।\n\n<b>ফরমেট:</b>\n`FLAG | 880 | BD | Bangladesh`\nঅথবা\n`APP | WhatsApp`"), reply_markup=get_cancel_kb(chat_id))
            else:
                send_message(chat_id, render_body_text(f"{PEM['no']} কোনো Premium Emoji পাওয়া যায়নি! দয়া করে Custom Emoji সেন্ড করুন।"), reply_markup=get_cancel_kb(chat_id))
            return
            
        elif state == "wait_for_emoji_details" and text:
            parts = [p.strip() for p in text.split("|")]
            mode = parts[0].upper()
            eid = temp_data[chat_id]["id"]
            char = temp_data[chat_id]["char"]
            
            if mode == "FLAG" and len(parts) == 4:
                code, iso, name = parts[1], parts[2], parts[3]
                bot_settings["premium_flags"][code] = {"char": char, "iso": iso.upper(), "name": name, "id": eid}
                save_db()
                send_message(chat_id, render_body_text(f"{PEM['ok']} Flag Emoji সেভ হয়েছে!\nCode: {code} | Name: {name}"), reply_markup=emoji_settings_keyboard())
            elif mode == "APP" and len(parts) == 2:
                name = parts[1]
                bot_settings["premium_apps"][name.upper()] = {"char": char, "id": eid, "name": name.title()}
                save_db()
                send_message(chat_id, render_body_text(f"{PEM['ok']} App Emoji সেভ হয়েছে!\nName: {name}"), reply_markup=emoji_settings_keyboard())
            else:
                send_message(chat_id, render_body_text(f"{PEM['no']} ফরম্যাট ভুল!\n\nসঠিক ফরম্যাট:\n`FLAG | 880 | BD | Bangladesh`\n`APP | WhatsApp`"))
            del user_states[chat_id]
            del temp_data[chat_id]
            return

        elif state in ["wait_for_flag_txt", "wait_for_app_txt"] and "document" in msg:
            doc = msg["document"]
            if not doc["file_name"].endswith(".txt"):
                send_message(chat_id, render_body_text(f"{PEM['no']} Please upload a .txt file only."))
                return
            file_id = doc["file_id"]
            file_info = requests.get(f"{BASE_URL}/getFile?file_id={file_id}").json()
            file_path = file_info["result"]["file_path"]
            content = requests.get(f"{FILE_URL}{file_path}").text
            
            mode = "flags" if state == "wait_for_flag_txt" else "apps"
            count = 0
            
            if mode == "flags":
                for line in content.splitlines():
                    json_match = re.search(r'(\{.*\})', line)
                    if json_match:
                        try:
                            data = json.loads(json_match.group(1))
                            char = data.get("emoji")
                            eid = data.get("id")
                            
                            prefix_str = line[:json_match.start()].strip()
                            code_match = re.search(r'\((\d+)\)', prefix_str)
                            iso_match = re.search(r'\(([A-Za-z]+)\)', prefix_str)
                            
                            if code_match and iso_match and char and eid:
                                code = code_match.group(1)
                                iso = iso_match.group(1).upper()
                                name = prefix_str.replace(f"({code})", "").replace(f"({iso_match.group(1)})", "").replace(char, "").strip()
                                bot_settings["premium_flags"][code] = {"char": char, "iso": iso, "name": name, "id": eid}
                                count += 1
                        except:
                            pass
            else:
                for line in content.splitlines():
                    json_match = re.search(r'(\{.*\})', line)
                    if json_match:
                        try:
                            data = json.loads(json_match.group(1))
                            char = data.get("emoji")
                            eid = data.get("id")
                            
                            name_part = line[:json_match.start()].strip()
                            name = name_part.replace(char, '').strip() if char else name_part
                            
                            if char and eid and name:
                                bot_settings["premium_apps"][name.upper()] = {"char": char, "id": eid, "name": name}
                                count += 1
                        except:
                            pass
            
            save_db()
            send_message(chat_id, render_body_text(f"{PEM['ok']} Successfully loaded {count} Emojis!"), reply_markup=emoji_settings_keyboard())
            del user_states[chat_id]
            return

        elif state == "wait_for_broadcast":
            msg_id = msg["message_id"]
            send_message(chat_id, render_body_text(f"{PEM['ok']} Broadcast started..."))
            threading.Thread(target=broadcast_copymessage, args=(chat_id, msg_id)).start()
            del user_states[chat_id]
            return

        elif state == "wait_for_txt" and "document" in msg:
            doc = msg["document"]
            if not doc["file_name"].endswith(".txt"):
                send_message(chat_id, render_body_text(f"{PEM['no']} Please upload a .txt file only."))
                return
            file_id = doc["file_id"]
            file_info = requests.get(f"{BASE_URL}/getFile?file_id={file_id}").json()
            file_path = file_info["result"]["file_path"]
            file_content = requests.get(f"{FILE_URL}{file_path}").text
            
            temp_data[chat_id] = {"numbers": file_content.splitlines(), "filename": doc["file_name"]}
            user_states[chat_id] = "wait_for_service"
            send_message(chat_id, render_body_text(f"{PEM['ok']} File received.\n\n📌 Enter the service name (e.g., WHATSAPP):"), reply_markup=get_cancel_kb(chat_id))
            return

        elif state == "wait_for_service" and text:
            temp_data[chat_id]["service"] = text.upper()
            user_states[chat_id] = "wait_for_country"
            send_message(chat_id, render_body_text(f"{PEM['ok']} Service set.\n\n🌍 Enter the country name (e.g., YEMEN):"), reply_markup=get_cancel_kb(chat_id))
            return

        elif state == "wait_for_country" and text:
            country = text.upper()
            service = temp_data[chat_id]["service"]
            raw_numbers = temp_data[chat_id]["numbers"]
            
            clean_nums = []
            for num in raw_numbers:
                num = num.strip()
                if num:
                    if not num.startswith('+'):
                        num = '+' + num
                    clean_nums.append(num)
            
            batch_id = str(uuid.uuid4())[:8]
            number_batches[batch_id] = {"filename": temp_data[chat_id]["filename"], "service": service, "country": country, "numbers": [{"num": n, "shares": 0, "used_by": []} for n in clean_nums]}
            total_uploaded_stats += len(clean_nums)
            save_db()
            
            app_full_name, prem_app_html = get_service_info_html(service)
            prem_flag_html = get_flag_info_html(clean_nums[0]) if clean_nums else f"{PEM['world']} "
            
            broadcast_txt = f"➖➖➖➖➖➖➖➖\n《 NEW NUMBERS 》\n➖➖➖➖➖➖➖➖\n{prem_flag_html} {country} {prem_app_html} {service}\n➖➖➖➖➖➖➖➖\n📤 Total Added: <b>{len(clean_nums)}</b>\n➖➖➖➖➖➖➖➖\nUse /start to get your numbers!"
            broadcast_txt = render_body_text(broadcast_txt)
            
            send_message(chat_id, render_body_text(f"{PEM['ok']} Numbers added to local stock! Starting broadcast..."))
            
            def simple_broadcast(txt):
                b_session = requests.Session()
                url = f"{BASE_URL}/sendMessage"
                for u_id in list(all_known_users):
                    try:
                        b_session.post(url, json={"chat_id": u_id, "text": txt, "parse_mode": "HTML", "disable_web_page_preview": True}, timeout=5)
                    except:
                        pass
                    time.sleep(0.035)
            threading.Thread(target=simple_broadcast, args=(broadcast_txt,)).start()
            
            del user_states[chat_id]
            del temp_data[chat_id]
            return

        elif state == "wait_for_withdraw_amount" and text:
            msg_id_to_edit = temp_data[chat_id].get("msg_id")
            try:
                amount = float(text.strip())
                bal = get_balance(chat_id)
                min_w = bot_settings.get('min_withdraw', 10)
                max_w = bot_settings.get('max_withdraw', 1000)
                fee = bot_settings.get('withdraw_fee', 0.5)
                receive_amount = amount - fee
                
                if receive_amount <= 0:
                    if msg_id_to_edit:
                        edit_message(chat_id, msg_id_to_edit, render_body_text("❌ Fee exceeds amount! Please enter a larger amount."), reply_markup=get_cancel_kb(chat_id))
                    return
                
                if amount < min_w:
                    if msg_id_to_edit:
                        edit_message(chat_id, msg_id_to_edit, render_body_text(get_message(chat_id, "below_minimum", bal=bal, min_w=min_w)), reply_markup=get_cancel_kb(chat_id))
                    return
                if amount > max_w:
                    if msg_id_to_edit:
                        edit_message(chat_id, msg_id_to_edit, render_body_text(f"❌ Maximum withdrawal is {max_w} USDT!"), reply_markup=get_cancel_kb(chat_id))
                    return
                if amount > bal:
                    if msg_id_to_edit:
                        edit_message(chat_id, msg_id_to_edit, render_body_text(get_message(chat_id, "insufficient_balance", bal=bal)), reply_markup=get_cancel_kb(chat_id))
                    return
                    
                temp_data[chat_id]["amount"] = amount
                temp_data[chat_id]["fee"] = fee
                temp_data[chat_id]["receive_amount"] = receive_amount
                network = temp_data[chat_id]["network"]
                wallet = temp_data[chat_id]["wallet"]
                
                confirm_text = f"""📋 <b>WITHDRAWAL CONFIRMATION</b>
━━━━━━━━━━━━━━━━━━
🌐 <b>Network:</b> {network}
📱 <b>Wallet:</b> <code>{wallet}</code>
💵 <b>Amount:</b> {amount} USDT
💸 <b>Fee:</b> {fee} USDT
📥 <b>Receive Amount:</b> {receive_amount} USDT
━━━━━━━━━━━━━━━━━━
<i>Please confirm or cancel the request.</i>"""
                
                kb = {"inline_keyboard": [
                    [{"text": "✅ Confirm", "icon_custom_emoji_id": "5352694861990501856", "callback_data": f"wconf_{chat_id}", "style": "success"},
                     {"text": "❌ Cancel", "icon_custom_emoji_id": "5420130255174145507", "callback_data": "cancel_state", "style": "danger"}]]
                }
                
                user_states[chat_id] = "wait_for_withdraw_confirm"
                if msg_id_to_edit:
                    edit_message(chat_id, msg_id_to_edit, render_body_text(confirm_text), reply_markup=kb)
            except ValueError:
                if msg_id_to_edit:
                    edit_message(chat_id, msg_id_to_edit, render_body_text("❌ Invalid amount!\n\n📝 Please send a valid number:"), reply_markup=get_cancel_kb(chat_id))
            return
            
        elif state == "wait_for_withdraw_confirm" and text:
            if text.lower() in ["confirm", "yes", "y"]:
                network = temp_data[chat_id]["network"]
                wallet = temp_data[chat_id]["wallet"]
                amount = temp_data[chat_id]["amount"]
                
                success, result = process_withdrawal_request(chat_id, network, wallet, amount)
                
                if success:
                    msg_text = f"""✅ <b>WITHDRAWAL SUBMITTED</b>
━━━━━━━━━━━━━━━━━━
🧾 <b>ID:</b> <code>{result['withdrawal_id']}</code>
🌐 <b>Network:</b> {result['network']}
💵 <b>Amount:</b> {result['amount']} USDT
💸 <b>Fee:</b> {result['fee']} USDT
📥 <b>Receive:</b> {result['receive_amount']} USDT
━━━━━━━━━━━━━━━━━━
<i>Your request is being processed. You will be notified once approved.</i>"""
                    
                    kb = {"inline_keyboard": [[{"text": "Close", "icon_custom_emoji_id": "5420130255174145507", "callback_data": "close_msg", "style": "danger"}]]}
                    edit_message(chat_id, temp_data[chat_id]["msg_id"], render_body_text(msg_text), reply_markup=kb)
                else:
                    error_msgs = {
                        "withdraw_disabled": "❌ Withdrawals are currently disabled.",
                        "below_minimum": f"❌ Minimum withdrawal is {bot_settings.get('min_withdraw', 10)} USDT!",
                        "max_limit_reached": f"❌ Maximum withdrawal is {bot_settings.get('max_withdraw', 1000)} USDT!",
                        "insufficient_balance": "❌ You don't have enough balance!",
                        "fee_exceeds_amount": "❌ Fee exceeds amount! Please enter a larger amount."
                    }
                    edit_message(chat_id, temp_data[chat_id]["msg_id"], render_body_text(error_msgs.get(result, "❌ Unexpected error occurred.")))
                
                del user_states[chat_id]
                del temp_data[chat_id]
            else:
                edit_message(chat_id, temp_data[chat_id]["msg_id"], render_body_text("❌ Request cancelled."), reply_markup={"inline_keyboard": [[{"text": "Close", "icon_custom_emoji_id": "5420130255174145507", "callback_data": "close_msg", "style": "danger"}]]})
                del user_states[chat_id]
                del temp_data[chat_id]
            return

        elif state == "wait_for_2fa_key" and text:
            msg_id_to_edit = temp_data.get(chat_id, {}).get("msg_id")
            delete_message(chat_id, msg.get("message_id"))

            if not msg_id_to_edit:
                send_message(chat_id, render_body_text("❌ Error: Message not found. Try again."))
                del user_states[chat_id]
                return

            try:
                secret = text.strip().replace(" ", "")
                totp = pyotp.TOTP(secret)
                code = totp.now()
                remaining_time = 30 - (int(time.time()) % 30)
                
                success_txt = (
                    f"━━━━━━━━━━━━━━━\n"
                    f"《 🔐 <b>2FA CODE</b> 》\n"
                    f"━━━━━━━━━━━━━━━\n"
                    f"🔐 <b>CODE:</b> <code>{code}</code>\n"
                    f"━━━━━━━━━━━━━━━\n"
                    f"🕓 <b>EXPIRES IN:</b> {remaining_time}s\n"
                    f"━━━━━━━━━━━━━━━"
                )
                kb = [[{"text": f"{get_button_text(chat_id, 'copy')} {code}", "icon_custom_emoji_id": "5353022963132174959", "copy_text": {"text": code}, "style": "success"}],
                      [{"text": get_button_text(chat_id, "refresh"), "icon_custom_emoji_id": "5420155432272438703", "callback_data": f"ref_2fa_{secret}", "style": "primary"},
                       {"text": "New Code", "icon_custom_emoji_id": "5352552689983067014", "callback_data": "gen_2fa", "style": "danger"}],
                      [{"text": get_button_text(chat_id, "close"), "icon_custom_emoji_id": "5420130255174145507", "callback_data": "close_msg", "style": "danger"}]]
                
                edit_message(chat_id, msg_id_to_edit, render_body_text(success_txt), reply_markup={"inline_keyboard": kb})
                del user_states[chat_id]
                if chat_id in temp_data:
                    del temp_data[chat_id]
            except Exception:
                error_txt = "━━━━━━━━━━━━━━━\n《 🔑 <b>ENTER 2FA KEY</b> 》\n━━━━━━━━━━━━━━━\n📝 <b>SEND YOUR 2FA SECRET KEY</b>\n━━━━━━━━━━━━━━━\n❌ <b>Invalid Secret Key! Try again.</b>\n━━━━━━━━━━━━━━━"
                cancel_kb = {"inline_keyboard": [[{"text": get_button_text(chat_id, "cancel"), "icon_custom_emoji_id": "5267490665117275176", "callback_data": "cancel_2fa", "style": "danger"}]]}
                edit_message(chat_id, msg_id_to_edit, render_body_text(error_txt), reply_markup=cancel_kb)
            return

        elif state == "wait_for_withdraw_network":
            network = text.strip()
            supported = bot_settings.get("supported_networks", ["USDT (TRC20)", "USDT (BEP20)", "USDT (SOL)", "Binance Pay"])
            if network not in supported:
                send_message(chat_id, render_body_text("❌ Invalid network selected! Please choose from the list."), reply_markup=get_cancel_kb(chat_id))
                return
            
            temp_data[chat_id]["network"] = network
            user_states[chat_id] = "wait_for_withdraw_wallet"
            edit_message(chat_id, temp_data[chat_id]["msg_id"], render_body_text(f"🌐 <b>Network:</b> {network}\n\n📱 Please send your wallet address for {network}:"), reply_markup=get_cancel_kb(chat_id))
            return
            
        elif state == "wait_for_withdraw_wallet":
            wallet = text.strip()
            network = temp_data[chat_id]["network"]
            
            if not validate_wallet_address(network, wallet):
                send_message(chat_id, render_body_text(f"❌ Invalid {network} wallet address!\nPlease check and try again."), reply_markup=get_cancel_kb(chat_id))
                return
            
            temp_data[chat_id]["wallet"] = wallet
            user_states[chat_id] = "wait_for_withdraw_amount"
            
            bal = get_balance(chat_id)
            min_w = bot_settings.get('min_withdraw', 10)
            max_w = bot_settings.get('max_withdraw', 1000)
            
            edit_message(chat_id, temp_data[chat_id]["msg_id"], render_body_text(f"✅ Wallet validated!\n\n📱 <b>Wallet:</b> <code>{wallet}</code>\n💰 <b>Balance:</b> {bal} USDT\n\n📝 Enter amount (Min: {min_w} | Max: {max_w}):"), reply_markup=get_cancel_kb(chat_id))
            return

        elif state == "set_hmz" and text:
            key = temp_data[chat_id]["key"]
            try:
                if key in ["min_withdraw", "max_withdraw", "cooldown", "referral_otp_required", "num_per_request", "num_share_limit"]:
                    val = int(text.strip())
                    if val < 0:
                        send_message(chat_id, render_body_text("❌ Value must be positive!"), reply_markup=get_cancel_kb(chat_id))
                        return
                    bot_settings[key] = val
                elif key in ["withdraw_fee", "otp_reward", "refer_reward"]:
                    val = float(text.strip())
                    if val < 0:
                        send_message(chat_id, render_body_text("❌ Value must be positive!"), reply_markup=get_cancel_kb(chat_id))
                        return
                    bot_settings[key] = val
                else:
                    send_message(chat_id, render_body_text("❌ Unknown setting!"), reply_markup=get_cancel_kb(chat_id))
                    return
                    
                save_db()
                delete_message(chat_id, msg["message_id"])
                if chat_id in temp_data and "msg_id" in temp_data[chat_id]:
                    edit_message(chat_id, temp_data[chat_id]["msg_id"], render_body_text(f"✅ {key} set to {val}!"), reply_markup=reward_settings_keyboard(chat_id))
                else:
                    send_message(chat_id, render_body_text(f"✅ {key} updated to {val}!"))
                    
            except ValueError:
                send_message(chat_id, render_body_text("❌ Please send a valid number!"), reply_markup=get_cancel_kb(chat_id))
            finally:
                if chat_id in user_states:
                    del user_states[chat_id]
                if chat_id in temp_data:
                    del temp_data[chat_id]
            return

    if text.startswith("/start"):
        c_msg = bot_settings["custom_messages"].get("start", {})
        txt = render_body_text(get_message(chat_id, "welcome"))
        kb = []
        for b in c_msg.get("buttons", []):
            b_copy = b.copy()
            if "style" not in b_copy:
                b_copy["style"] = "primary"
            kb.append([b_copy])
        
        if kb:
            send_message(chat_id, txt, reply_markup={"inline_keyboard": kb})
            send_message(chat_id, render_body_text(f"{PEM['gear']} Navigation Menu:"), reply_markup=main_menu(chat_id))
        else:
            send_message(chat_id, txt, reply_markup=main_menu(chat_id))
        return
        
    elif text == get_button_text(chat_id, "traffic"):
        txt, markup = build_traffic_ui(chat_id)
        send_message(chat_id, txt, reply_markup=markup)
        
    elif text == get_button_text(chat_id, "refer"):
        u_data = get_user(chat_id)
        ref_link = f"https://t.me/{BOT_USERNAME}?start={chat_id}"
        total_ref = u_data.get('total_refers', 0)
        ref_reward = bot_settings.get('refer_reward', 0.03)
        total_earned = round(total_ref * ref_reward, 4)
        otp_progress = u_data.get('referral_otp_count', 0)
        otp_required = bot_settings.get('referral_otp_required', 20)
        
        raw_txt = get_message(chat_id, "refer", 
                              ref_link=ref_link, 
                              total_ref=total_ref, 
                              total_earned=total_earned,
                              ref_reward=ref_reward,
                              otp_progress=otp_progress,
                              otp_required=otp_required)
        txt = render_body_text(raw_txt)
        
        kb = [[{"text": "COPY LINK", "icon_custom_emoji_id": "5192739271886282680", "copy_text": {"text": ref_link}, "style": "success"}]]
        c_msg = bot_settings["custom_messages"].get("refer", {})
        for b in c_msg.get("buttons", []):
            b_copy = b.copy()
            if "style" not in b_copy:
                b_copy["style"] = "primary"
            kb.append([b_copy])
        kb.append([{"text": get_button_text(chat_id, "close"), "icon_custom_emoji_id": "5420130255174145507", "callback_data": "close_msg", "style": "danger"}])
        
        send_message(chat_id, txt, reply_markup={"inline_keyboard": kb})

    elif text == get_button_text(chat_id, "balance"):
        u_data = get_user(chat_id)
        
        balance = u_data.get('balance', 0)
        total_otp = u_data.get('total_otps', 0)
        total_ref = u_data.get('total_refers', 0)
        ref_earnings = round(total_ref * bot_settings.get('refer_reward', 0.03), 4)
        otp_earnings = round(total_otp * bot_settings.get('otp_reward', 0.0002), 4)
        
        txt = f"""👤 <b>USER PROFILE</b>
━━━━━━━━━━━━━━━━━━
🆔 <b>User ID:</b> <code>{chat_id}</code>
━━━━━━━━━━━━━━━━━━
💰 <b>Balance:</b> {balance} USDT
🔐 <b>OTPs Received:</b> {total_otp}
🤝 <b>Total Refers:</b> {total_ref}
📈 <b>Ref Earnings:</b> {ref_earnings} USDT
📈 <b>OTP Earnings:</b> {otp_earnings} USDT
━━━━━━━━━━━━━━━━━━"""
        
        kb = [[{"text": get_button_text(chat_id, "withdraw"), "icon_custom_emoji_id": "5352585194295564660", "callback_data": "withdraw_menu", "style": "primary"}],
              [{"text": get_button_text(chat_id, "back"), "icon_custom_emoji_id": "5267490665117275176", "callback_data": "back_to_main", "style": "danger"}]]
        send_message(chat_id, render_body_text(txt), reply_markup={"inline_keyboard": kb})

    elif text == get_button_text(chat_id, "get_number"):
        local_srvs = set([b["service"] for b in number_batches.values() if b["numbers"]])
        all_services = local_srvs
        
        if not all_services:
            send_message(chat_id, render_body_text(get_message(chat_id, "no_numbers")))
        else:
            txt = render_body_text(get_message(chat_id, "get_number"))
            
            apps_db = bot_settings.get("premium_apps", {})
            kb = []
            for s in all_services:
                emoji_id = "5352694861990501856"
                for app_key, app_data in apps_db.items():
                    if s.upper() == app_key or s.upper() in app_key or app_key in s.upper():
                        if "id" in app_data:
                            emoji_id = app_data["id"]
                            break
                kb.append([{"text": f"{s}", "icon_custom_emoji_id": emoji_id, "callback_data": f"g_s_{s}", "style": "primary"}])
            
            c_msg = bot_settings["custom_messages"].get("get_number", {})
            for b in c_msg.get("buttons", []):
                b_copy = b.copy()
                if "style" not in b_copy:
                    b_copy["style"] = "primary"
                kb.append([b_copy])
            kb.append([{"text": get_button_text(chat_id, "close"), "icon_custom_emoji_id": "5420130255174145507", "callback_data": "close_msg", "style": "danger"}])
            
            send_message(chat_id, txt, reply_markup={"inline_keyboard": kb})

    elif text == get_button_text(chat_id, "2fa"):
        txt = "━━━━━━━━━━━━━━━\n《 🔐 <b>2FA ONLINE</b> 》\n━━━━━━━━━━━━━━━\n<i>Generate your 2FA security code instantly using your secret key.</i>\n━━━━━━━━━━━━━━━"
        kb = [[{"text": "Generate 2fa code", "icon_custom_emoji_id": "5353022963132174959", "callback_data": "gen_2fa", "style": "success"}],
              [{"text": get_button_text(chat_id, "close"), "icon_custom_emoji_id": "5420130255174145507", "callback_data": "close_msg", "style": "danger"}]]
        send_message(chat_id, render_body_text(txt), reply_markup={"inline_keyboard": kb})

    elif text == get_button_text(chat_id, "support"):
        c_msg = bot_settings["custom_messages"].get("support", {})
        txt = render_body_text(get_message(chat_id, "support"))
        kb = []
        for b in c_msg.get("buttons", []):
            b_copy = b.copy()
            if "style" not in b_copy:
                b_copy["style"] = "primary"
            kb.append([b_copy])
            
        sup_link = bot_settings.get("support_link", "")
        if sup_link:
            kb.insert(0, [{"text": "Contact Support", "icon_custom_emoji_id": "5337302974806922068", "url": sup_link, "style": "success"}])
            
        kb.append([{"text": get_button_text(chat_id, "close"), "icon_custom_emoji_id": "5420130255174145507", "callback_data": "close_msg", "style": "danger"}])
        send_message(chat_id, txt, reply_markup={"inline_keyboard": kb} if kb else None)

    elif text == get_button_text(chat_id, "admin") and is_admin(chat_id):
        send_message(chat_id, get_admin_text(chat_id), reply_markup=admin_panel_keyboard(chat_id))

# ==========================================
# Callback Query Handler (From Original Bot - Modified)
# ==========================================
def handle_callback(call):
    global total_assigned_stats
    chat_id = call["message"]["chat"]["id"]
    chat_type = call["message"]["chat"].get("type", "private")
    data = call.get("data", "")
    
    from_user = call.get("from", {})
    username = from_user.get("username", "")
    first_name = from_user.get("first_name", "")

    if not data.startswith("c_n_"):
        try:
            threading.Thread(target=answer_callback, args=(call["id"],)).start()
        except:
            pass

    if chat_type != "private" and not (data.startswith("wapp_") or data.startswith("wrej_") or data.startswith("wuser_") or data.startswith("wmsg_")):
        return

    msg_id = call["message"]["message_id"]

    if chat_type == "private":
        if is_user_banned(chat_id):
            answer_callback(call["id"], "🚫 You are banned from using this bot!", show_alert=True)
            return

        if not check_force_join(chat_id) and data != "check_fj":
            send_force_join_msg(chat_id)
            return

    if data == "check_fj":
        if check_force_join(chat_id):
            delete_message(chat_id, msg_id)
            send_message(chat_id, render_body_text(f"{PEM['ok']} Thanks for joining! You can now use the bot."), reply_markup=main_menu(chat_id))
        else:
            answer_callback(call["id"], "❌ You haven't joined all channels yet!", show_alert=True)
        return

    if data == "close_msg":
        delete_message(chat_id, msg_id)
        
    elif data == "cancel_state":
        if chat_id in user_states:
            del user_states[chat_id]
        if chat_id in temp_data:
            del temp_data[chat_id]
        delete_message(chat_id, msg_id)

    elif data == "cancel_2fa":
        if chat_id in user_states:
            del user_states[chat_id]
        if chat_id in temp_data:
            del temp_data[chat_id]
        txt = "━━━━━━━━━━━━━━━\n《 🔐 <b>2FA ONLINE</b> 》\n━━━━━━━━━━━━━━━\n<i>Generate your 2FA security code instantly using your secret key.</i>\n━━━━━━━━━━━━━━━"
        kb = [[{"text": "Generate 2fa code", "icon_custom_emoji_id": "5353022963132174959", "callback_data": "gen_2fa", "style": "success"}],
              [{"text": get_button_text(chat_id, "close"), "icon_custom_emoji_id": "5420130255174145507", "callback_data": "close_msg", "style": "danger"}]]
        edit_message(chat_id, msg_id, render_body_text(txt), reply_markup={"inline_keyboard": kb})

    # ==========================================
    # OTP SYSTEM SETTINGS
    # ==========================================
    elif data == "otp_system_settings":
        edit_message(chat_id, msg_id, render_body_text("🔐 <b>OTP SYSTEM SETTINGS</b>\n\nConfigure how OTPs are processed and delivered:"), reply_markup=otp_system_settings_keyboard())

    elif data == "toggle_otp_monitor":
        bot_settings["enable_otp_monitoring"] = not bot_settings.get("enable_otp_monitoring", True)
        save_db()
        edit_message(chat_id, msg_id, render_body_text("🔐 <b>OTP SYSTEM SETTINGS</b>\n\nConfigure how OTPs are processed and delivered:"), reply_markup=otp_system_settings_keyboard())

    elif data == "toggle_user_otp":
        bot_settings["enable_user_otp_delivery"] = not bot_settings.get("enable_user_otp_delivery", True)
        save_db()
        edit_message(chat_id, msg_id, render_body_text("🔐 <b>OTP SYSTEM SETTINGS</b>\n\nConfigure how OTPs are processed and delivered:"), reply_markup=otp_system_settings_keyboard())

    elif data == "toggle_group_otp":
        bot_settings["enable_group_otp_delivery"] = not bot_settings.get("enable_group_otp_delivery", True)
        save_db()
        edit_message(chat_id, msg_id, render_body_text("🔐 <b>OTP SYSTEM SETTINGS</b>\n\nConfigure how OTPs are processed and delivered:"), reply_markup=otp_system_settings_keyboard())

    elif data == "toggle_dedup":
        bot_settings["otp_deduplication_enabled"] = not bot_settings.get("otp_deduplication_enabled", True)
        save_db()
        edit_message(chat_id, msg_id, render_body_text("🔐 <b>OTP SYSTEM SETTINGS</b>\n\nConfigure how OTPs are processed and delivered:"), reply_markup=otp_system_settings_keyboard())

    elif data == "manage_dashboards":
        edit_message(chat_id, msg_id, render_body_text("📡 <b>MANAGE OTP DASHBOARDS</b>\n\nStatus of each dashboard:"), reply_markup=manage_dashboards_keyboard())

    elif data == "refresh_dashboards":
        # Re-login to all dashboards
        for name, dash in dashboard_sessions.items():
            if login_dashboard(dash):
                dash["is_logged_in"] = True
                logger.info(f"[{name}] ✅ Re-login successful")
            else:
                dash["is_logged_in"] = False
                logger.warning(f"[{name}] ❌ Re-login failed")
        answer_callback(call["id"], "🔄 Dashboards refreshed!", show_alert=True)
        edit_message(chat_id, msg_id, render_body_text("📡 <b>MANAGE OTP DASHBOARDS</b>\n\nStatus of each dashboard:"), reply_markup=manage_dashboards_keyboard())

    elif data.startswith("dash_view_"):
        idx = int(data.split("_")[2])
        dash_list = bot_settings.get("dashboard_configs", [])
        if idx < len(dash_list):
            dash = dash_list[idx]
            name = dash.get("name", f"Panel {idx+1}")
            is_logged = dashboard_sessions.get(name, {}).get("is_logged_in", False)
            
            status_text = "🟢 Online" if is_logged else "🔴 Offline"
            info_text = f"""📡 <b>Dashboard: {name}</b>
━━━━━━━━━━━━━━━━━━
🌐 <b>Base URL:</b> <code>{dash.get('base', 'N/A')}</code>
👤 <b>Username:</b> <code>{dash.get('username', 'N/A')}</code>
🔐 <b>Status:</b> {status_text}
━━━━━━━━━━━━━━━━━━
<i>Last checked: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</i>"""
            
            kb = {"inline_keyboard": [
                [{"text": "Test Login", "callback_data": f"dash_test_{idx}", "style": "primary"}],
                [{"text": "Back", "callback_data": "manage_dashboards", "style": "danger"}]
            ]}
            edit_message(chat_id, msg_id, render_body_text(info_text), reply_markup=kb)

    elif data.startswith("dash_test_"):
        idx = int(data.split("_")[2])
        dash_list = bot_settings.get("dashboard_configs", [])
        if idx < len(dash_list):
            dash = dash_list[idx]
            name = dash.get("name", f"Panel {idx+1}")
            
            # Try to login
            dash_copy = dash.copy()
            setup_dashboard_session(dash_copy)
            success = login_dashboard(dash_copy)
            
            if success:
                dashboard_sessions[name] = dash_copy
                dashboard_sessions[name]["is_logged_in"] = True
                answer_callback(call["id"], f"✅ {name} login successful!", show_alert=True)
            else:
                answer_callback(call["id"], f"❌ {name} login failed!", show_alert=True)
            
            # Refresh the view
            handle_callback({"message": {"chat": {"id": chat_id}, "message_id": msg_id}, "data": f"dash_view_{idx}", "id": call["id"]})

    elif data == "withdraw_menu":
        if not bot_settings["withdraw_on"]:
            send_message(chat_id, render_body_text(get_message(chat_id, "withdraw_disabled")))
            return
        
        u_data = get_user(chat_id)
        bal = get_balance(chat_id)
        total_otp = u_data.get('total_otps', 0)
        total_ref = u_data.get('total_refers', 0)
        
        raw_txt = get_message(chat_id, "withdrawal",
                              total_otp=total_otp,
                              total_ref=total_ref,
                              bal=bal,
                              min_w=bot_settings['min_withdraw'])
        txt = render_body_text(raw_txt)
        
        kb = []
        for m in bot_settings.get("supported_networks", ["USDT (TRC20)", "USDT (BEP20)", "USDT (SOL)", "Binance Pay"]):
            kb.append([{"text": m.strip(), "icon_custom_emoji_id": "5190899075968441286", "callback_data": f"sel_net_{m.strip()}", "style": "primary"}])
        kb.append([{"text": get_button_text(chat_id, "back"), "icon_custom_emoji_id": "5267490665117275176", "callback_data": "back_to_balance", "style": "danger"}])
        edit_message(chat_id, msg_id, txt, reply_markup={"inline_keyboard": kb})

    elif data == "back_to_balance":
        u_data = get_user(chat_id)
        
        balance = u_data.get('balance', 0)
        total_otp = u_data.get('total_otps', 0)
        total_ref = u_data.get('total_refers', 0)
        ref_earnings = round(total_ref * bot_settings.get('refer_reward', 0.03), 4)
        otp_earnings = round(total_otp * bot_settings.get('otp_reward', 0.0002), 4)
        
        txt = f"""👤 <b>USER PROFILE</b>
━━━━━━━━━━━━━━━━━━
🆔 <b>User ID:</b> <code>{chat_id}</code>
━━━━━━━━━━━━━━━━━━
💰 <b>Balance:</b> {balance} USDT
🔐 <b>OTPs Received:</b> {total_otp}
🤝 <b>Total Refers:</b> {total_ref}
📈 <b>Ref Earnings:</b> {ref_earnings} USDT
📈 <b>OTP Earnings:</b> {otp_earnings} USDT
━━━━━━━━━━━━━━━━━━"""
        
        kb = [[{"text": get_button_text(chat_id, "withdraw"), "icon_custom_emoji_id": "5352585194295564660", "callback_data": "withdraw_menu", "style": "primary"}],
              [{"text": get_button_text(chat_id, "back"), "icon_custom_emoji_id": "5267490665117275176", "callback_data": "back_to_main", "style": "danger"}]]
        edit_message(chat_id, msg_id, render_body_text(txt), reply_markup={"inline_keyboard": kb})

    elif data == "back_to_main":
        delete_message(chat_id, msg_id)
        send_message(chat_id, render_body_text(f"{PEM['gear']} Navigation Menu:"), reply_markup=main_menu(chat_id))

    elif data == "gen_2fa":
        user_states[chat_id] = "wait_for_2fa_key"
        temp_data[chat_id] = {"msg_id": msg_id}
        txt = "━━━━━━━━━━━━━━━\n《 🔑 <b>ENTER 2FA KEY</b> 》\n━━━━━━━━━━━━━━━\n📝 <b>SEND YOUR 2FA SECRET KEY</b>\n━━━━━━━━━━━━━━━"
        kb = {"inline_keyboard": [[{"text": get_button_text(chat_id, "cancel"), "icon_custom_emoji_id": "5267490665117275176", "callback_data": "cancel_2fa", "style": "danger"}]]}
        edit_message(chat_id, msg_id, render_body_text(txt), reply_markup=kb)

    elif data.startswith("ref_2fa_"):
        secret = data.replace("ref_2fa_", "")
        try:
            totp = pyotp.TOTP(secret)
            code = totp.now()
            remaining_time = 30 - (int(time.time()) % 30)
            
            success_txt = (
                f"━━━━━━━━━━━━━━━\n"
                f"《 🔐 <b>2FA CODE</b> 》\n"
                f"━━━━━━━━━━━━━━━\n"
                f"🔐 <b>CODE:</b> <code>{code}</code>\n"
                f"━━━━━━━━━━━━━━━\n"
                f"🕓 <b>EXPIRES IN:</b> {remaining_time}s\n"
                f"━━━━━━━━━━━━━━━"
            )
            kb = [[{"text": f"{get_button_text(chat_id, 'copy')} {code}", "icon_custom_emoji_id": "5353022963132174959", "copy_text": {"text": code}, "style": "success"}],
                  [{"text": get_button_text(chat_id, "refresh"), "icon_custom_emoji_id": "5420155432272438703", "callback_data": f"ref_2fa_{secret}", "style": "primary"},
                   {"text": "New Code", "icon_custom_emoji_id": "5352552689983067014", "callback_data": "gen_2fa", "style": "danger"}],
                  [{"text": get_button_text(chat_id, "close"), "icon_custom_emoji_id": "5420130255174145507", "callback_data": "close_msg", "style": "danger"}]]
            
            edit_message(chat_id, msg_id, render_body_text(success_txt), reply_markup={"inline_keyboard": kb})
        except:
            answer_callback(call["id"], "❌ Error refreshing code!", show_alert=True)

    elif data == "cancel_hmz_edit":
        if chat_id in user_states:
            del user_states[chat_id]
        if chat_id in temp_data:
            del temp_data[chat_id]
        edit_message(chat_id, msg_id, render_body_text("⚙️ <b>REWARD SETTINGS</b>"), reply_markup=reward_settings_keyboard(chat_id))
        
    elif data == "refresh_traffic":
        txt, markup = build_traffic_ui(chat_id)
        edit_message(chat_id, msg_id, txt, reply_markup=markup)
        answer_callback(call["id"], "✅ Traffic Refreshed!", show_alert=False)

    elif data.startswith("exp_rng_"):
        srv_query = data.replace("exp_rng_", "")
        
        country_stats = {}
        current_time = time.time()
        for t in recent_traffic:
            if current_time - t.get("time", 0) <= 3600:
                if t.get("service", "").startswith(srv_query):
                    iso = t.get("iso", "XX")
                    flag = t.get("flag", "🌍")
                    if iso not in country_stats:
                        country_stats[iso] = {"count": 0, "flag": flag}
                    country_stats[iso]["count"] += 1
        
        if not country_stats:
            answer_callback(call["id"], "❌ No recent traffic found for this service!", show_alert=True)
            return
            
        kb = []
        for iso, c_data in sorted(country_stats.items(), key=lambda x: x[1]["count"], reverse=True):
            count = c_data["count"]
            c_name = iso
            emoji_id = "5780471598922337683"
            for code, fdata in bot_settings.get("premium_flags", {}).items():
                if fdata.get("iso") == iso:
                    c_name = fdata.get("name", iso)
                    if "id" in fdata:
                        emoji_id = fdata["id"]
                    break
            
            btn_text = f"{c_name} ({iso}) - {count} OTP"
            kb.append([{"text": btn_text, "icon_custom_emoji_id": emoji_id, "callback_data": f"exp_c_{srv_query}_{iso}", "style": "primary"}])
            
        kb.append([{"text": get_button_text(chat_id, "back"), "icon_custom_emoji_id": "5267490665117275176", "callback_data": "refresh_traffic", "style": "danger"}])
        
        app_full_name, prem_app_html = get_service_info_html(srv_query)
        edit_message(chat_id, msg_id, render_body_text(f"📊 <b>Explore Service: {prem_app_html} {app_full_name}</b>\n\nSelect a country to view available ranges:"), reply_markup={"inline_keyboard": kb})

    elif data.startswith("exp_c_"):
        parts = data.split("_")
        srv_query = parts[2]
        iso_query = parts[3]
        
        nums = []
        current_time = time.time()
        for t in recent_traffic:
            if current_time - t.get("time", 0) <= 3600:
                if t.get("service", "").startswith(srv_query) and t.get("iso") == iso_query:
                    num = t.get("number", "").replace("+", "").strip()
                    if num:
                        nums.append(num)
        
        if not nums:
            answer_callback(call["id"], "❌ No recent numbers found for this country!", show_alert=True)
            return
            
        r_counts = Counter()
        for num in nums:
            if len(num) >= 7:
                r_counts[num[:7]] += 1
            else:
                r_counts[num] += 1
                    
        r_list = r_counts.most_common(12)
        
        kb = []
        for r, count in r_list:
            kb.append([{"text": f"{r} ({count})", "icon_custom_emoji_id": "5352862640592949843", "copy_text": {"text": r}, "style": "primary"}])
            
        kb.append([{"text": get_button_text(chat_id, "back"), "icon_custom_emoji_id": "5267490665117275176", "callback_data": f"exp_rng_{srv_query}", "style": "danger"}])
        
        app_full_name, prem_app_html = get_service_info_html(srv_query)
        prem_flag_html = get_flag_info_html(iso_query)
        
        edit_message(chat_id, msg_id, render_body_text(f"📊 <b>Ranges for {prem_app_html} {app_full_name} - {prem_flag_html} {iso_query}</b>\n\nClick on any range to copy it."), reply_markup={"inline_keyboard": kb})

    elif data == "user_management":
        edit_message(chat_id, msg_id, get_user_management_text(), reply_markup=user_management_keyboard())

    elif data == "um_manage_balance":
        user_states[chat_id] = "wait_for_um_bal_uid"
        temp_data[chat_id] = {"msg_id": msg_id}
        edit_message(chat_id, msg_id, render_body_text("📝 Send the User ID to Manage Balance:"), reply_markup=get_cancel_kb(chat_id))
        
    elif data == "um_ban_unban":
        user_states[chat_id] = "wait_for_um_ban_uid"
        temp_data[chat_id] = {"msg_id": msg_id}
        edit_message(chat_id, msg_id, render_body_text("📝 Send the User ID to Ban or Unban:"), reply_markup=get_cancel_kb(chat_id))

    elif data == "um_user_profile":
        user_states[chat_id] = "wait_for_um_prof_uid"
        temp_data[chat_id] = {"msg_id": msg_id}
        edit_message(chat_id, msg_id, render_body_text("📝 Send the User ID to View Profile:"), reply_markup=get_cancel_kb(chat_id))

    elif data == "menu_design_list":
        edit_message(chat_id, msg_id, render_body_text(f"🎨 <b>Menu Design Editor</b>\n\nSelect a menu block to edit its Body Text and Inline Buttons. You can use Premium Emojis too!"), reply_markup=menu_design_list_keyboard())

    elif data == "md_reset_defaults":
        bot_settings["custom_messages"] = {}
        save_db()
        answer_callback(call["id"], "✅ Resetted to Premium Defaults!", show_alert=True)

    elif data.startswith("md_edit_"):
        if chat_id in user_states:
            del user_states[chat_id]
        if chat_id in temp_data:
            del temp_data[chat_id]
        key = data.replace("md_edit_", "")
        cm_text = render_body_text(bot_settings["custom_messages"].get(key, {}).get("text", "..."))
        try:
            edit_message(chat_id, msg_id, render_body_text(f"🎨 <b>Editing: {key.upper()}</b>\n\nPreview of current Text:\n{cm_text}"), reply_markup=menu_edit_options_keyboard(key))
        except:
            pass

    elif data.startswith("md_text_"):
        key = data.replace("md_text_", "")
        user_states[chat_id] = "wait_for_menu_text"
        temp_data[chat_id] = {"msg_id": msg_id, "menu_key": key}
        edit_message(chat_id, msg_id, render_body_text(f"📝 <b>Edit Body: {key.upper()}</b>\n\nSend the new text. You can use Premium Emojis directly here.\n(Use standard HTML like <b>bold</b>, <i>italic</i> for formatting)"), reply_markup={"inline_keyboard": [[{"text": get_button_text(chat_id, "cancel"), "icon_custom_emoji_id": "5267490665117275176", "callback_data": f"md_edit_{key}", "style": "danger"}]]})

    elif data.startswith("md_btns_"):
        if chat_id in user_states:
            del user_states[chat_id]
        if chat_id in temp_data:
            del temp_data[chat_id]
        key = data.replace("md_btns_", "")
        try:
            edit_message(chat_id, msg_id, render_body_text(f"⚙️ <b>Edit Inline Buttons: {key.upper()}</b>"), reply_markup=menu_buttons_list_keyboard(key))
        except:
            pass

    elif data.startswith("md_addbtn_"):
        key = data.replace("md_addbtn_", "")
        user_states[chat_id] = "wait_for_menu_btn"
        temp_data[chat_id] = {"msg_id": msg_id, "menu_key": key}
        edit_message(chat_id, msg_id, render_body_text(f"➕ <b>Add Button: {key.upper()}</b>\n\nSend custom button in this format:\n<code>Button Text - https://link.com</code>\n\n<i>(Only normal Emojis supported here!)</i>"), reply_markup={"inline_keyboard": [[{"text": get_button_text(chat_id, "cancel"), "icon_custom_emoji_id": "5267490665117275176", "callback_data": f"md_btns_{key}", "style": "danger"}]]})

    elif data.startswith("md_delbtn_"):
        parts = data.split("_")
        key = parts[2]
        b_idx = int(parts[3])
        if b_idx < len(bot_settings["custom_messages"][key]["buttons"]):
            del bot_settings["custom_messages"][key]["buttons"][b_idx]
            save_db()
            answer_callback(call["id"], "✅ Button Deleted!", show_alert=True)
            edit_message(chat_id, msg_id, render_body_text(f"⚙️ <b>Edit Inline Buttons: {key.upper()}</b>"), reply_markup=menu_buttons_list_keyboard(key))

    elif data.startswith("sel_net_"):
        network = data.replace("sel_net_", "")
        bal = get_balance(chat_id)
        min_w = bot_settings.get('min_withdraw', 10)
        
        if bal < min_w:
            answer_callback(call["id"], f"❌ Insufficient balance! Minimum {min_w} $ required.", show_alert=True)
            return
            
        temp_data[chat_id] = {"network": network, "msg_id": msg_id}
        user_states[chat_id] = "wait_for_withdraw_wallet"
        edit_message(chat_id, msg_id, render_body_text(f"🌐 <b>Network:</b> {network}\n\n📱 Please send your wallet address for {network}:"), reply_markup=get_cancel_kb(chat_id))

    elif data == "manage_emojis":
        edit_message(chat_id, msg_id, render_body_text(f"{PEM['star']} <b>Premium Emoji Management</b>\n\nUpload your TXT files or manually add them below:"), reply_markup=emoji_settings_keyboard())

    elif data == "up_flags_txt":
        user_states[chat_id] = "wait_for_flag_txt"
        edit_message(chat_id, msg_id, render_body_text("📂 Please upload the <b>Flag Emojis</b> <code>.txt</code> file."), reply_markup={"inline_keyboard": [[{"text": get_button_text(chat_id, "cancel"), "icon_custom_emoji_id": "5267490665117275176", "callback_data": "manage_emojis", "style": "danger"}]]})

    elif data == "up_apps_txt":
        user_states[chat_id] = "wait_for_app_txt"
        edit_message(chat_id, msg_id, render_body_text("📂 Please upload the <b>Service Apps</b> <code>.txt</code> file."), reply_markup={"inline_keyboard": [[{"text": get_button_text(chat_id, "cancel"), "icon_custom_emoji_id": "5267490665117275176", "callback_data": "manage_emojis", "style": "danger"}]]})

    elif data == "add_single_emoji":
        user_states[chat_id] = "wait_for_emoji_extract"
        edit_message(chat_id, msg_id, render_body_text("📝 যেকোনো একটি Premium Emoji সেন্ড করুন (যেমন: 🇧🇩 বা 🚫):"), reply_markup={"inline_keyboard": [[{"text": get_button_text(chat_id, "cancel"), "icon_custom_emoji_id": "5267490665117275176", "callback_data": "manage_emojis", "style": "danger"}]]})

    elif data == "dl_flags_txt":
        content = generate_emoji_txt("flags")
        if content:
            send_document(chat_id, "Flag_Emojis.txt", content)
            answer_callback(call["id"], "✅ Downloaded!")
        else:
            answer_callback(call["id"], "❌ No Flag Emojis found!", show_alert=True)

    elif data == "dl_apps_txt":
        content = generate_emoji_txt("apps")
        if content:
            send_document(chat_id, "Service_Apps.txt", content)
            answer_callback(call["id"], "✅ Downloaded!")
        else:
            answer_callback(call["id"], "❌ No App Emojis found!", show_alert=True)

    elif data == "del_all_flags":
        bot_settings["premium_flags"] = {}
        save_db()
        answer_callback(call["id"], "✅ All Premium Flags Deleted Successfully!", show_alert=True)

    elif data == "broadcast_msg":
        user_states[chat_id] = "wait_for_broadcast"
        edit_message(chat_id, msg_id, render_body_text("📢 <b>Broadcast Mode</b>\n\nSend the message you want to broadcast (Text, Photo, Video, File etc)."), reply_markup={"inline_keyboard": [[{"text": get_button_text(chat_id, "cancel"), "icon_custom_emoji_id": "5267490665117275176", "callback_data": "back_to_admin", "style": "danger"}]]})

    elif data == "upload_num":
        user_states[chat_id] = "wait_for_txt"
        edit_message(chat_id, msg_id, render_body_text("📂 Please upload the numbers in a <b>.txt</b> file."), reply_markup={"inline_keyboard": [[{"text": get_button_text(chat_id, "back"), "icon_custom_emoji_id": "5267490665117275176", "callback_data": "back_to_admin", "style": "danger"}]]})

    elif data == "delete_files":
        kb = []
        for b_id, b_data in number_batches.items():
            kb.append([{"text": f"{b_data['filename']} ({len(b_data['numbers'])})", "icon_custom_emoji_id": "5422557736330106570", "callback_data": f"del_b_{b_id}", "style": "danger"}])
        kb.append([{"text": get_button_text(chat_id, "back"), "icon_custom_emoji_id": "5267490665117275176", "callback_data": "back_to_admin", "style": "primary"}])
        txt = "🗑 Select a file to delete:" if len(kb) > 1 else f"{PEM['no']} No files found."
        edit_message(chat_id, msg_id, render_body_text(txt), reply_markup={"inline_keyboard": kb})

    elif data.startswith("del_b_"):
        b_id = data.split("del_b_")[1]
        if b_id in number_batches:
            del number_batches[b_id]
            save_db()
            answer_callback(call["id"], "✅ File deleted!", show_alert=True)
            handle_callback({"message": {"chat": {"id": chat_id}, "message_id": msg_id}, "data": "delete_files", "id": call["id"]})

    elif data == "show_used":
        kb = {"inline_keyboard": [[{"text": "Download TXT", "icon_custom_emoji_id": "5257969839313526622", "callback_data": "dl_used", "style": "primary"}], [{"text": get_button_text(chat_id, "back"), "icon_custom_emoji_id": "5267490665117275176", "callback_data": "back_to_admin", "style": "danger"}]]
        }
        edit_message(chat_id, msg_id, render_body_text(f"{PEM['ok']} <b>Total Used Numbers:</b> {len(used_numbers_list)}"), reply_markup=kb)

    elif data == "show_unused":
        unused_count = sum(len(b["numbers"]) for b in number_batches.values())
        kb = {"inline_keyboard": [[{"text": "Download TXT", "icon_custom_emoji_id": "5257969839313526622", "callback_data": "dl_unused", "style": "primary"}], [{"text": get_button_text(chat_id, "back"), "icon_custom_emoji_id": "5267490665117275176", "callback_data": "back_to_admin", "style": "danger"}]]
        }
        edit_message(chat_id, msg_id, render_body_text(f"{PEM['rocket']} <b>Total Unused Numbers:</b> {unused_count}"), reply_markup=kb)

    elif data == "dl_used":
        if not used_numbers_list:
            answer_callback(call["id"], "❌ No used numbers found!", show_alert=True)
            return
        content = "\n".join(used_numbers_list).encode('utf-8')
        send_document(chat_id, "used_numbers.txt", content)

    elif data == "dl_unused":
        unused_list = [n["num"] for b in number_batches.values() for n in b["numbers"]]
        if not unused_list:
            answer_callback(call["id"], "❌ No unused numbers found!", show_alert=True)
            return
        content = "\n".join(unused_list).encode('utf-8')
        send_document(chat_id, "unused_numbers.txt", content)

    elif data == "lb_main":
        txt = f"━━━━━━━━━━━━━━━\n《 {PEM['admin']} <b>LEADER BOARD MENU</b> 》\n━━━━━━━━━━━━━━━\n<i>Select a category to view the top performers or history.</i>\n━━━━━━━━━━━━━━━"
        kb = [
            [{"text": "Top Referrers", "icon_custom_emoji_id": "5420145051336485498", "callback_data": "lb_top_refs", "style": "primary"}],
            [{"text": "Top OTP Receivers", "icon_custom_emoji_id": "5353001161878182134", "callback_data": "lb_top_otps", "style": "primary"}],
            [{"text": "Withdrawal History", "icon_custom_emoji_id": "5348469219761626211", "callback_data": "lb_w_history", "style": "success"}],
            [{"text": get_button_text(chat_id, "back"), "icon_custom_emoji_id": "5267490665117275176", "callback_data": "back_to_admin", "style": "danger"}]]
        edit_message(chat_id, msg_id, render_body_text(txt), reply_markup={"inline_keyboard": kb})

    elif data.startswith("lb_"):
        sub = data.replace("lb_", "")
        edit_message(chat_id, msg_id, render_body_text("⌛ <i>Fetching Data...</i>"))
        
        num_map = {"1": "1️⃣", "2": "2️⃣", "3": "3️⃣", "4": "4️⃣", "5": "5️⃣", "6": "6️⃣", "7": "7️⃣", "8": "8️⃣", "9": "9️⃣", "0": "0️⃣"}
        def get_p_num(n):
            return "".join([num_map.get(c, c) for c in str(n)])
        
        try:
            if sub == "top_refs":
                title, field, limit, icon = "TOP 5 REFERRERS", "total_refers", 5, PEM.get('user', '👥')
                sorted_users = sorted(users_db.items(), key=lambda x: x[1].get(field, 0), reverse=True)[:limit]
                res_txt = ""
                count = 1
                for uid, data in sorted_users:
                    if data.get(field, 0) > 0:
                        p = "└" if count == limit else "├"
                        res_txt += f"{p} {get_p_num(count)} <a href='tg://user?id={uid}'>{uid}</a> ➔ <b>{data.get(field,0)}</b>\n"
                        count += 1
                if not res_txt:
                    res_txt = "└ <i>No data found.</i>\n"

            elif sub == "top_otps":
                title, field, limit, icon = "TOP 5 OTP RECEIVERS", "total_otps", 5, PEM.get('msg', '📩')
                sorted_users = sorted(users_db.items(), key=lambda x: x[1].get(field, 0), reverse=True)[:limit]
                res_txt = ""
                count = 1
                for uid, data in sorted_users:
                    if data.get(field, 0) > 0:
                        p = "└" if count == limit else "├"
                        res_txt += f"{p} {get_p_num(count)} <a href='tg://user?id={uid}'>{uid}</a> ➔ <b>{data.get(field,0)}</b>\n"
                        count += 1
                if not res_txt:
                    res_txt = "└ <i>No data found.</i>\n"

            elif sub == "w_history":
                title, limit, icon = "LAST 10 WITHDRAWALS", 10, PEM.get('money', '💸')
                sorted_withdrawals = sorted(withdrawals_db.items(), key=lambda x: x[1].get('request_time', ''), reverse=True)[:limit]
                res_txt = ""
                count = 1
                for w_id, w_data in sorted_withdrawals:
                    s = str(w_data.get('status', 'Pending')).lower()
                    stat_icon = PEM.get('ok', '✅') if s in ["approved", "success"] else PEM.get('no', '❌') if s == "rejected" else "⏳"
                    uid = w_data.get('user_id', 'User')
                    p = "└" if count == limit else "├"
                    res_txt += f"{p} {get_p_num(count)} <a href='tg://user?id={uid}'>{uid}</a> ➔ <b>{w_data.get('amount', 0)}$</b> {stat_icon}\n"
                    count += 1
                if not res_txt:
                    res_txt = "└ <i>No history found.</i>\n"

            final_msg = f"━━━━━━━━━━━━━━━\n{icon} <b>{title}</b>\n━━━━━━━━━━━━━━━\n{res_txt}━━━━━━━━━━━━━━━"
            kb = [[{"text": get_button_text(chat_id, "refresh"), "icon_custom_emoji_id": "5420155432272438703", "callback_data": data, "style": "success"}, {"text": get_button_text(chat_id, "back"), "icon_custom_emoji_id": "5267490665117275176", "callback_data": "lb_main", "style": "danger"}]]
            edit_message(chat_id, msg_id, render_body_text(final_msg), reply_markup={"inline_keyboard": kb})

        except Exception as e:
            edit_message(chat_id, msg_id, render_body_text(f"❌ Error: {e}"), reply_markup={"inline_keyboard": [[{"text": get_button_text(chat_id, "back"), "icon_custom_emoji_id": "5267490665117275176", "callback_data": "lb_main", "style": "danger"}]]})

    elif data == "back_to_admin":
        if chat_id in user_states:
            del user_states[chat_id]
        edit_message(chat_id, msg_id, get_admin_text(chat_id), reply_markup=admin_panel_keyboard(chat_id))
        
    elif data == "system_settings":
        edit_message(chat_id, msg_id, render_body_text(f"{PEM['gear']} <b>System Settings</b>\nManage advanced bot configurations below:"), reply_markup=system_settings_keyboard(chat_id))

    elif data == "manage_fj":
        edit_message(chat_id, msg_id, render_body_text(f"{PEM['link']} <b>FORCE JOIN SYSTEM</b>\nManage channels below:"), reply_markup=fj_settings_keyboard())

    elif data == "toggle_fj":
        bot_settings["fj_on"] = not bot_settings["fj_on"]
        save_db()
        edit_message(chat_id, msg_id, render_body_text(f"{PEM['link']} <b>FORCE JOIN SYSTEM</b>\nManage channels below:"), reply_markup=fj_settings_keyboard())

    elif data == "add_fj":
        user_states[chat_id] = "wait_for_add_fj"
        temp_data[chat_id] = {"msg_id": msg_id}
        edit_message(chat_id, msg_id, render_body_text("📝 Send Channel Username or Invite Link:\n<i>(Note: For private channels, use the numeric ID like -100...)</i>"), reply_markup={"inline_keyboard": [[{"text": get_button_text(chat_id, "cancel"), "icon_custom_emoji_id": "5267490665117275176", "callback_data": "manage_fj", "style": "danger"}]]})

    elif data.startswith("del_fj_"):
        idx = int(data.split("_")[2])
        if 0 <= idx < len(bot_settings["fj_channels"]):
            del bot_settings["fj_channels"][idx]
            save_db()
            answer_callback(call["id"], "✅ Channel deleted!", show_alert=True)
            edit_message(chat_id, msg_id, render_body_text(f"{PEM['link']} <b>FORCE JOIN SYSTEM</b>\nManage channels below:"), reply_markup=fj_settings_keyboard())

    elif data == "manage_admins":
        edit_message(chat_id, msg_id, render_body_text(f"{PEM['user']} <b>ADMIN MANAGEMENT</b>\nManage your bot admins below:"), reply_markup=admin_settings_keyboard())

    elif data == "add_adm":
        user_states[chat_id] = "wait_for_add_adm"
        temp_data[chat_id] = {"msg_id": msg_id}
        edit_message(chat_id, msg_id, render_body_text("📝 Send the User ID of the new Admin:"), reply_markup={"inline_keyboard": [[{"text": get_button_text(chat_id, "cancel"), "icon_custom_emoji_id": "5267490665117275176", "callback_data": "manage_admins", "style": "danger"}]]})

    elif data.startswith("del_adm_"):
        idx = int(data.split("_")[2])
        if 0 <= idx < len(bot_settings["admins"]):
            del bot_settings["admins"][idx]
            save_db()
            answer_callback(call["id"], "✅ Admin deleted!", show_alert=True)
            edit_message(chat_id, msg_id, render_body_text(f"{PEM['user']} <b>ADMIN MANAGEMENT</b>\nManage your bot admins below:"), reply_markup=admin_settings_keyboard())

    elif data == "manage_otp_groups":
        edit_message(chat_id, msg_id, render_body_text("🛡 <b>OTP GROUP MANAGEMENT</b>\nManage settings below:"), reply_markup=otp_groups_list_keyboard())

    elif data == "add_fw":
        user_states[chat_id] = "wait_for_add_fw_id"
        temp_data[chat_id] = {"msg_id": msg_id}
        edit_message(chat_id, msg_id, render_body_text("📝 Send the Group ID/Username to forward messages to:"), reply_markup={"inline_keyboard": [[{"text": get_button_text(chat_id, "cancel"), "icon_custom_emoji_id": "5267490665117275176", "callback_data": "manage_otp_groups", "style": "danger"}]]})

    elif data.startswith("manage_fw_"):
        idx = int(data.split("_")[2])
        if 0 <= idx < len(bot_settings["fw_groups"]):
            grp_id = bot_settings["fw_groups"][idx]["chat_id"]
            edit_message(chat_id, msg_id, render_body_text(f"🛡 <b>Manage Group:</b> {grp_id}"), reply_markup=specific_fw_group_keyboard(idx))

    elif data.startswith("add_fwbtn_"):
        idx = int(data.split("_")[2])
        user_states[chat_id] = "wait_for_add_fw_btn"
        temp_data[chat_id] = {"msg_id": msg_id, "fw_idx": idx}
        edit_message(chat_id, msg_id, render_body_text("📝 Send Custom Inline Button format:\n<code>Button Text - https://link.com</code>"), reply_markup={"inline_keyboard": [[{"text": get_button_text(chat_id, "cancel"), "icon_custom_emoji_id": "5267490665117275176", "callback_data": f"manage_fw_{idx}", "style": "danger"}]]})

    elif data.startswith("del_fwbtn_"):
        parts = data.split("_")
        idx, b_idx = int(parts[2]), int(parts[3])
        if 0 <= idx < len(bot_settings["fw_groups"]):
            if 0 <= b_idx < len(bot_settings["fw_groups"][idx]["buttons"]):
                del bot_settings["fw_groups"][idx]["buttons"][b_idx]
                save_db()
                answer_callback(call["id"], "✅ Button deleted!", show_alert=True)
                edit_message(chat_id, msg_id, render_body_text(f"🛡 <b>Manage Group:</b> {bot_settings['fw_groups'][idx]['chat_id']}"), reply_markup=specific_fw_group_keyboard(idx))

    elif data.startswith("del_fw_"):
        idx = int(data.split("_")[2])
        if 0 <= idx < len(bot_settings["fw_groups"]):
            del bot_settings["fw_groups"][idx]
            save_db()
            answer_callback(call["id"], "✅ Group deleted!", show_alert=True)
            edit_message(chat_id, msg_id, render_body_text("🛡 <b>OTP GROUP MANAGEMENT</b>\nManage settings below:"), reply_markup=otp_groups_list_keyboard())

    elif data == "edit_otp_link":
        user_states[chat_id] = "wait_for_otp_link"
        temp_data[chat_id] = {"msg_id": msg_id}
        edit_message(chat_id, msg_id, render_body_text("📝 Send the new OTP Group Link:"), reply_markup={"inline_keyboard": [[{"text": get_button_text(chat_id, "cancel"), "icon_custom_emoji_id": "5267490665117275176", "callback_data": "manage_otp_groups", "style": "danger"}]]})

    elif data == "reward_settings":
        if chat_id in user_states:
            del user_states[chat_id]
        edit_message(chat_id, msg_id, render_body_text("⚙️ <b>REWARD SETTINGS</b>"), reply_markup=reward_settings_keyboard(chat_id))

    elif data == "hmz_toggle_w":
        bot_settings["withdraw_on"] = not bot_settings["withdraw_on"]
        save_db()
        edit_message(chat_id, msg_id, render_body_text("⚙️ <b>REWARD SETTINGS</b>"), reply_markup=reward_settings_keyboard(chat_id))
        
    elif data == "hmz_toggle_res":
        bot_settings["enable_balance_reservation"] = not bot_settings.get("enable_balance_reservation", True)
        save_db()
        edit_message(chat_id, msg_id, render_body_text("⚙️ <b>REWARD SETTINGS</b>"), reply_markup=reward_settings_keyboard(chat_id))
    
    elif data == "hmz_toggle_otp_owner":
        bot_settings["send_otp_to_owner"] = not bot_settings.get("send_otp_to_owner", False)
        save_db()
        edit_message(chat_id, msg_id, render_body_text("⚙️ <b>REWARD SETTINGS</b>"), reply_markup=reward_settings_keyboard(chat_id))

    elif data == "hmz_ref_otp":
        temp_data[chat_id] = {"msg_id": msg_id, "key": "referral_otp_required"}
        user_states[chat_id] = "set_hmz"
        cancel_kb = {"inline_keyboard": [[{"text": get_button_text(chat_id, "cancel"), "icon_custom_emoji_id": "5267490665117275176", "callback_data": "cancel_hmz_edit", "style": "danger"}]]}
        edit_message(chat_id, msg_id, render_body_text(f"📝 Please send the new value for <code>referral_otp_required</code>:"), reply_markup=cancel_kb)

    elif data == "hmz_num_req":
        temp_data[chat_id] = {"msg_id": msg_id, "key": "num_per_request"}
        user_states[chat_id] = "set_hmz"
        cancel_kb = {"inline_keyboard": [[{"text": get_button_text(chat_id, "cancel"), "icon_custom_emoji_id": "5267490665117275176", "callback_data": "cancel_hmz_edit", "style": "danger"}]]}
        edit_message(chat_id, msg_id, render_body_text(f"📝 Please send the new value for <code>num_per_request</code> (how many numbers per request):"), reply_markup=cancel_kb)

    elif data == "hmz_num_share":
        temp_data[chat_id] = {"msg_id": msg_id, "key": "num_share_limit"}
        user_states[chat_id] = "set_hmz"
        cancel_kb = {"inline_keyboard": [[{"text": get_button_text(chat_id, "cancel"), "icon_custom_emoji_id": "5267490665117275176", "callback_data": "cancel_hmz_edit", "style": "danger"}]]}
        edit_message(chat_id, msg_id, render_body_text(f"📝 Please send the new value for <code>num_share_limit</code> (how many times a number can be shared):"), reply_markup=cancel_kb)

    elif data == "manage_networks":
        kb = []
        for idx, net in enumerate(bot_settings.get("supported_networks", [])):
            kb.append([{"text": f"Delete: {net}", "icon_custom_emoji_id": "5420130255174145507", "callback_data": f"del_net_{idx}", "style": "danger"}])
        kb.append([{"text": "Add Network", "icon_custom_emoji_id": "5420323438508155202", "callback_data": "add_network", "style": "success"}])
        kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "reward_settings", "style": "primary"}])
        edit_message(chat_id, msg_id, render_body_text("🌐 <b>SUPPORTED NETWORKS</b>\n\nManage withdrawal networks below:"), reply_markup={"inline_keyboard": kb})

    elif data == "manage_w_methods":
        kb = []
        for idx, m in enumerate(bot_settings.get("w_methods", [])):
            kb.append([{"text": f"Delete: {m}", "icon_custom_emoji_id": "5420130255174145507", "callback_data": f"del_wm_{idx}", "style": "danger"}])
        kb.append([{"text": "Add Method", "icon_custom_emoji_id": "5420323438508155202", "callback_data": "add_wm", "style": "success"}])
        kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "reward_settings", "style": "primary"}])
        edit_message(chat_id, msg_id, render_body_text("💳 <b>WITHDRAWAL METHODS</b>\n\nManage your withdrawal methods below:"), reply_markup={"inline_keyboard": kb})

    elif data == "add_wm":
        user_states[chat_id] = "wait_for_add_wm"
        temp_data[chat_id] = {"msg_id": msg_id}
        edit_message(chat_id, msg_id, render_body_text("📝 Send the name of the new Withdrawal Method:"), reply_markup={"inline_keyboard": [[{"text": get_button_text(chat_id, "cancel"), "icon_custom_emoji_id": "5267490665117275176", "callback_data": "manage_w_methods", "style": "danger"}]]})

    elif data.startswith("del_wm_"):
        idx = int(data.split("_")[2])
        if 0 <= idx < len(bot_settings["w_methods"]):
            del bot_settings["w_methods"][idx]
            save_db()
            answer_callback(call["id"], "✅ Method deleted!", show_alert=True)
            handle_callback({"message": {"chat": {"id": chat_id}, "message_id": msg_id}, "data": "manage_w_methods", "id": call["id"]})

    elif data == "add_network":
        user_states[chat_id] = "wait_for_add_network"
        temp_data[chat_id] = {"msg_id": msg_id}
        edit_message(chat_id, msg_id, render_body_text("📝 Send the new network name (e.g. USDT (TRC20)):"), reply_markup={"inline_keyboard": [[{"text": get_button_text(chat_id, "cancel"), "icon_custom_emoji_id": "5267490665117275176", "callback_data": "manage_networks", "style": "danger"}]]})

    elif data.startswith("del_net_"):
        idx = int(data.split("_")[2])
        if 0 <= idx < len(bot_settings.get("supported_networks", [])):
            del bot_settings["supported_networks"][idx]
            save_db()
            answer_callback(call["id"], "✅ Network deleted!", show_alert=True)
            handle_callback({"message": {"chat": {"id": chat_id}, "message_id": msg_id}, "data": "manage_networks", "id": call["id"]})

    elif data == "hmz_admin_group":
        user_states[chat_id] = "wait_for_admin_group"
        temp_data[chat_id] = {"msg_id": msg_id}
        edit_message(chat_id, msg_id, render_body_text("📝 Send the Admin Group ID (e.g. -1001234567890):"), reply_markup={"inline_keyboard": [[{"text": get_button_text(chat_id, "cancel"), "icon_custom_emoji_id": "5267490665117275176", "callback_data": "reward_settings", "style": "danger"}]]})

    elif data == "view_admin_group":
        admin_group_id = bot_settings.get("private_admin_group_id", "Not Set")
        if admin_group_id != "Not Set":
            answer_callback(call["id"], f"📌 Admin Group ID: {admin_group_id}", show_alert=True)
        else:
            answer_callback(call["id"], "❌ Admin Group ID is not set yet!", show_alert=True)

    elif data.startswith("hmz_"):
        key = data.replace("hmz_", "")
        key_map = {
            "min_w": "min_withdraw", 
            "max_w": "max_withdraw", 
            "fee": "withdraw_fee", 
            "otp_r": "otp_reward", 
            "ref_r": "refer_reward", 
            "cool": "cooldown",
            "num_req": "num_per_request",
            "num_share": "num_share_limit"
        }
        if key in key_map:
            temp_data[chat_id] = {"msg_id": msg_id, "key": key_map[key]}
            user_states[chat_id] = "set_hmz"
            cancel_kb = {"inline_keyboard": [[{"text": get_button_text(chat_id, "cancel"), "icon_custom_emoji_id": "5267490665117275176", "callback_data": "cancel_hmz_edit", "style": "danger"}]]}
            edit_message(chat_id, msg_id, render_body_text(f"📝 Please send the new value for <code>{key_map[key]}</code>:"), reply_markup=cancel_kb)

    elif data.startswith("g_s_"):
        service = data.split("g_s_")[1]
        local_cnts = set([b["country"] for b in number_batches.values() if b["service"] == service and b["numbers"]])
        all_countries = local_cnts
        
        raw_txt = get_message(chat_id, "select_country", service=service)
        txt = render_body_text(raw_txt)
        
        flags_db = bot_settings.get("premium_flags", {})
        kb = []
        for c in all_countries:
            emoji_id = "5780471598922337683"
            for flag_code, flag_data in flags_db.items():
                iso = flag_data.get("iso", "").upper()
                name = flag_data.get("name", "").upper()
                if c.upper() == iso or c.upper() == name or c.upper() in name or name in c.upper():
                    if "id" in flag_data:
                        emoji_id = flag_data["id"]
                        break
            kb.append([{"text": f"{c}", "icon_custom_emoji_id": emoji_id, "callback_data": f"g_c_{service}_{c}", "style": "success"}])
        
        c_msg = bot_settings["custom_messages"].get("select_country", {})
        for b in c_msg.get("buttons", []):
            b_copy = b.copy()
            if "style" not in b_copy:
                b_copy["style"] = "primary"
            kb.append([b_copy])
            
        kb.append([{"text": get_button_text(chat_id, "back"), "icon_custom_emoji_id": "5267490665117275176", "callback_data": "close_msg", "style": "danger"}])
        edit_message(chat_id, msg_id, txt, reply_markup={"inline_keyboard": kb})

    elif data.startswith("g_c_"):
        now = time.time()
        if now - user_cooldowns.get(chat_id, 0) < bot_settings["cooldown"]:
            answer_callback(call["id"], f"⌛ Please wait {int(bot_settings['cooldown'] - (now - user_cooldowns.get(chat_id, 0)))}s.", show_alert=True)
            return
        
        user_cooldowns[chat_id] = now
        expire_previous_number(chat_id)

        parts = data.split("_")
        service = parts[2]
        country = parts[3]

        available_indices = []
        for b_id, b_data in number_batches.items():
            if b_data["service"] == service and b_data["country"] == country:
                for idx, n_obj in enumerate(b_data["numbers"]):
                    if chat_id not in n_obj.get("used_by", []):
                        available_indices.append((b_id, idx))

        if not available_indices:
            answer_callback(call["id"], "❌ Number out of stock!", show_alert=True)
            if data.startswith("c_n_"):
                delete_message(chat_id, msg_id)
            return

        random.shuffle(available_indices)
        
        max_nums = bot_settings.get("num_per_request", 3)
        fetched_nums = []
        for b_id, idx in available_indices:
            if len(fetched_nums) >= max_nums:
                break
            n_obj = number_batches[b_id]["numbers"][idx]
            
            fetched_nums.append(n_obj["num"])
            n_obj["shares"] += 1
            n_obj["used_by"].append(chat_id)
            total_assigned_stats += 1
            
            # Map number to user for OTP delivery
            number_to_user[n_obj["num"]] = chat_id
            if chat_id not in user_active_numbers:
                user_active_numbers[chat_id] = []
            user_active_numbers[chat_id].append(n_obj["num"])
            
            if n_obj["shares"] >= bot_settings.get("num_share_limit", 1):
                n_obj["to_remove"] = True
                used_numbers_list.append(n_obj["num"])

        for b_id in number_batches:
            number_batches[b_id]["numbers"] = [n for n in number_batches[b_id]["numbers"] if not n.get("to_remove")]
        save_db()

        if not fetched_nums:
            answer_callback(call["id"], "❌ You have already taken all numbers or stock is empty!", show_alert=True)
            if data.startswith("c_n_"):
                delete_message(chat_id, msg_id)
            return

        app_full_name, _ = get_service_info_html(service)
        emoji_id = "5337302974806922068"
        apps_db = bot_settings.get("premium_apps", {})
        for app_key, app_data in apps_db.items():
            if service.upper() == app_key or service.upper() in app_key or app_key in service.upper():
                if "id" in app_data:
                    emoji_id = app_data["id"]
                    break
        kb = [[{"text": f"{app_full_name}", "icon_custom_emoji_id": emoji_id, "callback_data": "ignore", "style": "success"}]]
        
        flags_db = bot_settings.get("premium_flags", {})
        for num in fetched_nums:
            _, iso = get_flag_and_code(num)
            display_num = f"+{num}" if not num.startswith("+") else num
            
            emoji_id = "5780471598922337683"
            for flag_code, flag_data in flags_db.items():
                if iso == flag_data.get("iso"):
                    if "id" in flag_data:
                        emoji_id = flag_data["id"]
                    break
            kb.append([{"text": f"{display_num}", "icon_custom_emoji_id": emoji_id, "copy_text": {"text": display_num}, "style": "primary"}])
            
        kb.append([{"text": get_button_text(chat_id, "change_number"), "icon_custom_emoji_id": "5465368548702446780", "callback_data": f"c_n_{service}_{country}", "style": "danger"},
                   {"text": get_button_text(chat_id, "otp_group"), "icon_custom_emoji_id": "5190447043545438788", "url": bot_settings["otp_link"], "style": "primary"}])
                   
        c_btns = bot_settings["custom_messages"].get("get_number", {}).get("buttons", [])
        for c_b in c_btns:
            b_copy = c_b.copy()
            if "style" not in b_copy:
                b_copy["style"] = "primary"
            kb.append([b_copy])
            
        kb.append([{"text": get_button_text(chat_id, "close"), "icon_custom_emoji_id": "5420130255174145507", "callback_data": "close_msg", "style": "danger"}])
        
        text_numbers = "ㅤ\n"
        try:
            edit_message(chat_id, msg_id, text_numbers, reply_markup={"inline_keyboard": kb})
            user_active_sessions[chat_id] = {"msg_id": msg_id, "nums": fetched_nums}
        except:
            msg_res = send_message(chat_id, text_numbers, reply_markup={"inline_keyboard": kb})
            if msg_res and "result" in msg_res:
                user_active_sessions[chat_id] = {"msg_id": msg_res["result"]["message_id"], "nums": fetched_nums}

    elif data.startswith("c_n_"):
        now = time.time()
        if now - user_cooldowns.get(chat_id, 0) < bot_settings["cooldown"]:
            answer_callback(call["id"], f"⌛ Please wait {int(bot_settings['cooldown'] - (now - user_cooldowns.get(chat_id, 0)))}s.", show_alert=True)
            return
        
        user_cooldowns[chat_id] = now
        expire_previous_number(chat_id)

        parts = data.split("_")
        service = parts[2]
        country = parts[3]

        available_indices = []
        for b_id, b_data in number_batches.items():
            if b_data["service"] == service and b_data["country"] == country:
                for idx, n_obj in enumerate(b_data["numbers"]):
                    if chat_id not in n_obj.get("used_by", []):
                        available_indices.append((b_id, idx))

        if not available_indices:
            answer_callback(call["id"], "❌ Number out of stock!", show_alert=True)
            delete_message(chat_id, msg_id)
            return

        random.shuffle(available_indices)
        
        max_nums = bot_settings.get("num_per_request", 3)
        fetched_nums = []
        for b_id, idx in available_indices:
            if len(fetched_nums) >= max_nums:
                break
            n_obj = number_batches[b_id]["numbers"][idx]
            
            fetched_nums.append(n_obj["num"])
            n_obj["shares"] += 1
            n_obj["used_by"].append(chat_id)
            total_assigned_stats += 1
            
            # Map number to user for OTP delivery
            number_to_user[n_obj["num"]] = chat_id
            if chat_id not in user_active_numbers:
                user_active_numbers[chat_id] = []
            user_active_numbers[chat_id].append(n_obj["num"])
            
            if n_obj["shares"] >= bot_settings.get("num_share_limit", 1):
                n_obj["to_remove"] = True
                used_numbers_list.append(n_obj["num"])

        for b_id in number_batches:
            number_batches[b_id]["numbers"] = [n for n in number_batches[b_id]["numbers"] if not n.get("to_remove")]
        save_db()

        if not fetched_nums:
            answer_callback(call["id"], "❌ You have already taken all numbers or stock is empty!", show_alert=True)
            delete_message(chat_id, msg_id)
            return

        app_full_name, _ = get_service_info_html(service)
        emoji_id = "5337302974806922068"
        apps_db = bot_settings.get("premium_apps", {})
        for app_key, app_data in apps_db.items():
            if service.upper() == app_key or service.upper() in app_key or app_key in service.upper():
                if "id" in app_data:
                    emoji_id = app_data["id"]
                    break
        kb = [[{"text": f"{app_full_name}", "icon_custom_emoji_id": emoji_id, "callback_data": "ignore", "style": "success"}]]
        
        flags_db = bot_settings.get("premium_flags", {})
        for num in fetched_nums:
            _, iso = get_flag_and_code(num)
            display_num = f"+{num}" if not num.startswith("+") else num
            
            emoji_id = "5780471598922337683"
            for flag_code, flag_data in flags_db.items():
                if iso == flag_data.get("iso"):
                    if "id" in flag_data:
                        emoji_id = flag_data["id"]
                    break
            kb.append([{"text": f"{display_num}", "icon_custom_emoji_id": emoji_id, "copy_text": {"text": display_num}, "style": "primary"}])
            
        kb.append([{"text": get_button_text(chat_id, "change_number"), "icon_custom_emoji_id": "5465368548702446780", "callback_data": f"c_n_{service}_{country}", "style": "danger"},
                   {"text": get_button_text(chat_id, "otp_group"), "icon_custom_emoji_id": "5190447043545438788", "url": bot_settings["otp_link"], "style": "primary"}])
                   
        c_btns = bot_settings["custom_messages"].get("get_number", {}).get("buttons", [])
        for c_b in c_btns:
            b_copy = c_b.copy()
            if "style" not in b_copy:
                b_copy["style"] = "primary"
            kb.append([b_copy])
            
        kb.append([{"text": get_button_text(chat_id, "close"), "icon_custom_emoji_id": "5420130255174145507", "callback_data": "close_msg", "style": "danger"}])
        
        text_numbers = "ㅤ\n"
        try:
            edit_message(chat_id, msg_id, text_numbers, reply_markup={"inline_keyboard": kb})
            user_active_sessions[chat_id] = {"msg_id": msg_id, "nums": fetched_nums}
        except:
            msg_res = send_message(chat_id, text_numbers, reply_markup={"inline_keyboard": kb})
            if msg_res and "result" in msg_res:
                user_active_sessions[chat_id] = {"msg_id": msg_res["result"]["message_id"], "nums": fetched_nums}

    elif data.startswith("wapp_") or data.startswith("wrej_"):
        user_id_clicked = call["from"]["id"]
        if not is_admin(user_id_clicked):
            answer_callback(call["id"], "🚫 Only Bot Admins can process withdrawals!", show_alert=True)
            return
            
        action = "APPROVE" if data.startswith("wapp_") else "REJECT"
        withdrawal_id = data.replace("wapp_", "").replace("wrej_", "")
        
        if withdrawal_id not in withdrawals_db:
            answer_callback(call["id"], "❌ Withdrawal not found!", show_alert=True)
            return
        if withdrawals_db[withdrawal_id].get('status') != 'pending':
            answer_callback(call["id"], f"❌ Already {withdrawals_db[withdrawal_id].get('status')}!", show_alert=True)
            return
            
        if action == "APPROVE":
            user_states[user_id_clicked] = "wait_for_tx_hash"
            temp_data[user_id_clicked] = {"withdrawal_id": withdrawal_id, "msg_id": msg_id}
            edit_message(chat_id, msg_id, render_body_text(f"📝 Enter Transaction Hash for <code>{withdrawal_id}</code> (or send 'skip'):"), reply_markup={"inline_keyboard": [[{"text": "Skip", "icon_custom_emoji_id": "5267490665117275176", "callback_data": f"skip_tx_{withdrawal_id}", "style": "primary"}]]})
        else:
            user_states[user_id_clicked] = "wait_for_reject_reason"
            temp_data[user_id_clicked] = {"withdrawal_id": withdrawal_id, "msg_id": msg_id}
            edit_message(chat_id, msg_id, render_body_text(f"📝 Enter rejection reason for <code>{withdrawal_id}</code>:"), reply_markup={"inline_keyboard": [[{"text": "Invalid Wallet", "callback_data": f"rej_reason_{withdrawal_id}_Invalid Wallet", "style": "danger"}], [{"text": "Suspicious Activity", "callback_data": f"rej_reason_{withdrawal_id}_Suspicious Activity", "style": "danger"}], [{"text": "Manual Verification Failed", "callback_data": f"rej_reason_{withdrawal_id}_Manual Verification Failed", "style": "danger"}], [{"text": "Other", "callback_data": f"rej_reason_{withdrawal_id}_Other", "style": "danger"}], [{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "cancel_state", "style": "primary"}]]})

    elif data.startswith("skip_tx_"):
        withdrawal_id = data.replace("skip_tx_", "")
        success, result = approve_withdrawal(withdrawal_id, None)
        if success:
            answer_callback(call["id"], f"✅ Withdrawal {withdrawal_id} approved!", show_alert=True)
            edit_message(chat_id, msg_id, render_body_text(f"✅ Withdrawal <code>{withdrawal_id}</code> approved successfully!"), reply_markup={"inline_keyboard": [[{"text": "Close", "icon_custom_emoji_id": "5420130255174145507", "callback_data": "close_msg", "style": "danger"}]]})
        else:
            answer_callback(call["id"], f"❌ Error: {result}", show_alert=True)
        if user_id_clicked in user_states:
            del user_states[user_id_clicked]
        if user_id_clicked in temp_data:
            del temp_data[user_id_clicked]

    elif data.startswith("rej_reason_"):
        parts = data.split("_", 3)
        withdrawal_id = parts[2]
        reason = parts[3] if len(parts) > 3 else "Other"
        success, result = reject_withdrawal(withdrawal_id, reason)
        if success:
            answer_callback(call["id"], f"✅ Withdrawal {withdrawal_id} rejected!", show_alert=True)
            edit_message(chat_id, msg_id, render_body_text(f"❌ Withdrawal <code>{withdrawal_id}</code> rejected!\nReason: {reason}"), reply_markup={"inline_keyboard": [[{"text": "Close", "icon_custom_emoji_id": "5420130255174145507", "callback_data": "close_msg", "style": "danger"}]]})
        else:
            answer_callback(call["id"], f"❌ Error: {result}", show_alert=True)
        if user_id_clicked in user_states:
            del user_states[user_id_clicked]
        if user_id_clicked in temp_data:
            del temp_data[user_id_clicked]

    elif data.startswith("wuser_"):
        withdrawal_id = data.replace("wuser_", "")
        if withdrawal_id not in withdrawals_db:
            answer_callback(call["id"], "❌ Withdrawal not found!", show_alert=True)
            return
        withdrawal = withdrawals_db[withdrawal_id]
        user_id = withdrawal.get('user_id')
        
        user_info = get_user(user_id)
        balance = user_info.get('balance', 0)
        total_otp = user_info.get('total_otps', 0)
        total_ref = user_info.get('total_refers', 0)
        is_banned = user_info.get('banned', False)
        
        msg = f"""👤 <b>USER INFO</b>
━━━━━━━━━━━━━━━━━━
🧾 <b>Withdrawal:</b> <code>{withdrawal_id}</code>
🆔 <b>User ID:</b> <code>{user_id}</code>
━━━━━━━━━━━━━━━━━━
💰 <b>Balance:</b> {balance} USDT
🔐 <b>Total OTPs:</b> {total_otp}
🤝 <b>Total Refers:</b> {total_ref}
🚫 <b>Banned:</b> {'Yes' if is_banned else 'No'}
━━━━━━━━━━━━━━━━━━"""
        
        kb = {"inline_keyboard": [[{"text": "Close", "icon_custom_emoji_id": "5420130255174145507", "callback_data": "close_msg", "style": "danger"}]]}
        send_message(chat_id, render_body_text(msg), reply_markup=kb)
        answer_callback(call["id"])

    elif data.startswith("wmsg_"):
        withdrawal_id = data.replace("wmsg_", "")
        user_states[chat_id] = "wait_for_message_user"
        temp_data[chat_id] = {"withdrawal_id": withdrawal_id, "msg_id": msg_id}
        edit_message(chat_id, msg_id, render_body_text(f"📝 Send a message to the user for withdrawal <code>{withdrawal_id}</code>:"), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "cancel_state", "style": "danger"}]]})

    elif data.startswith("wconf_"):
        try:
            answer_callback(call["id"])
        except:
            pass

        if (chat_id not in temp_data or 
            "network" not in temp_data[chat_id] or 
            "wallet" not in temp_data[chat_id] or 
            "amount" not in temp_data[chat_id]):
            edit_message(chat_id, msg_id, "❌ Withdrawal session expired or invalid. Please start over.")
            return

        network = temp_data[chat_id]["network"]
        wallet = temp_data[chat_id]["wallet"]
        amount = temp_data[chat_id]["amount"]

        success, result = process_withdrawal_request(chat_id, network, wallet, amount)

        if success:
            msg_text = f"""✅ <b>WITHDRAWAL SUBMITTED</b>
━━━━━━━━━━━━━━━━━━
🧾 <b>ID:</b> <code>{result['withdrawal_id']}</code>
🌐 <b>Network:</b> {result['network']}
💵 <b>Amount:</b> {result['amount']} USDT
💸 <b>Fee:</b> {result['fee']} USDT
📥 <b>Receive:</b> {result['receive_amount']} USDT
━━━━━━━━━━━━━━━━━━
<i>Your request is being processed. You will be notified once approved.</i>"""
            kb = {"inline_keyboard": [[{"text": "Close", "icon_custom_emoji_id": "5420130255174145507", "callback_data": "close_msg", "style": "danger"}]]}
            edit_message(chat_id, msg_id, render_body_text(msg_text), reply_markup=kb)
        else:
            error_msgs = {
                "withdraw_disabled": "❌ Withdrawals are currently disabled.",
                "below_minimum": f"❌ Minimum withdrawal is {bot_settings.get('min_withdraw', 10)} USDT!",
                "max_limit_reached": f"❌ Maximum withdrawal is {bot_settings.get('max_withdraw', 1000)} USDT!",
                "insufficient_balance": "❌ You don't have enough balance!",
                "fee_exceeds_amount": "❌ Fee exceeds amount! Please enter a larger amount."
            }
            edit_message(chat_id, msg_id, render_body_text(error_msgs.get(result, "❌ Unexpected error occurred.")))

        if chat_id in user_states:
            del user_states[chat_id]
        if chat_id in temp_data:
            del temp_data[chat_id]

# ==========================================
# Helper Functions for Admin Keyboards (From Original Bot)
# ==========================================
def menu_edit_options_keyboard(menu_key):
    return {"inline_keyboard": [
        [{"text": "Edit Body (Text)", "icon_custom_emoji_id": "5395444784611480792", "callback_data": f"md_text_{menu_key}", "style": "primary"}],
        [{"text": "Edit Inline Buttons", "icon_custom_emoji_id": "5420155432272438703", "callback_data": f"md_btns_{menu_key}", "style": "success"}],
        [{"text": "Back to Menus", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "menu_design_list", "style": "danger"}]]
}

def menu_buttons_list_keyboard(menu_key):
    kb = []
    btns = bot_settings["custom_messages"].get(menu_key, {}).get("buttons", [])
    for idx, btn in enumerate(btns):
        kb.append([{"text": f"Del: {btn['text']}", "icon_custom_emoji_id": "5420130255174145507", "callback_data": f"md_delbtn_{menu_key}_{idx}", "style": "danger"}])
    kb.append([{"text": "Add Inline Button", "icon_custom_emoji_id": "5420323438508155202", "callback_data": f"md_addbtn_{menu_key}", "style": "success"}])
    kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": f"md_edit_{menu_key}", "style": "primary"}])
    return {"inline_keyboard": kb}

def menu_design_list_keyboard():
    return {"inline_keyboard": [
        [{"text": "Edit /start Menu", "icon_custom_emoji_id": "5395444784611480792", "callback_data": "md_edit_start", "style": "primary"}],
        [{"text": "Edit GET NUMBER", "icon_custom_emoji_id": "5337132498965010628", "callback_data": "md_edit_get_number", "style": "success"}],
        [{"text": "Edit Select Country", "icon_custom_emoji_id": "5336972142066047577", "callback_data": "md_edit_select_country", "style": "primary"}],
        [{"text": "Edit TRAFFIC", "icon_custom_emoji_id": "5353032893096567467", "callback_data": "md_edit_traffic", "style": "primary"},
         {"text": "Edit Refer", "icon_custom_emoji_id": "5420396762189831222", "callback_data": "md_edit_refer", "style": "primary"}],
        [{"text": "Edit WITHDRAWAL", "icon_custom_emoji_id": "5352585194295564660", "callback_data": "md_edit_withdrawal", "style": "danger"},
         {"text": "Edit SUPPORT", "icon_custom_emoji_id": "5420145051336485498", "callback_data": "md_edit_support", "style": "danger"}],
        [{"text": "Reset Defaults", "icon_custom_emoji_id": "5192812028632274956", "callback_data": "md_reset_defaults", "style": "success"}],
        [{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "system_settings", "style": "primary"}]]
}

def emoji_settings_keyboard():
    return {"inline_keyboard": [
        [{"text": "Upload Flags (TXT)", "icon_custom_emoji_id": "5353001161878182134", "callback_data": "up_flags_txt", "style": "primary"},
         {"text": "Download Flags", "icon_custom_emoji_id": "5257969839313526622", "callback_data": "dl_flags_txt", "style": "success"}],
        [{"text": "Upload Services (TXT)", "icon_custom_emoji_id": "5353001161878182134", "callback_data": "up_apps_txt", "style": "primary"},
         {"text": "Download Services", "icon_custom_emoji_id": "5257969839313526622", "callback_data": "dl_apps_txt", "style": "success"}],
        [{"text": "Delete All Flags", "icon_custom_emoji_id": "5422557736330106570", "callback_data": "del_all_flags", "style": "danger"},
         {"text": "Add Single Emoji", "icon_custom_emoji_id": "5420323438508155202", "callback_data": "add_single_emoji", "style": "success"}],
        [{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "system_settings", "style": "danger"}]]
}

def fj_settings_keyboard():
    status_text = 'ON' if bot_settings['fj_on'] else 'OFF'
    status_icon = "5352694861990501856" if bot_settings['fj_on'] else "5318840353510408444"
    kb = [[{"text": f"STATUS: {status_text}", "icon_custom_emoji_id": status_icon, "callback_data": "toggle_fj", "style": "primary"}]]
    for idx, ch in enumerate(bot_settings["fj_channels"]):
        kb.append([{"text": f"Delete: {ch}", "icon_custom_emoji_id": "5420130255174145507", "callback_data": f"del_fj_{idx}", "style": "danger"}])
    kb.append([{"text": "Add Channel", "icon_custom_emoji_id": "5420323438508155202", "callback_data": "add_fj", "style": "success"}])
    kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "system_settings", "style": "primary"}])
    return {"inline_keyboard": kb}

def admin_settings_keyboard():
    kb = []
    for idx, adm in enumerate(bot_settings["admins"]):
        text_btn = f"Owner: {adm}" if adm == OWNER_ID else f"Delete: {adm}"
        icon_id = "5353032893096567467" if adm == OWNER_ID else "5420130255174145507"
        cb_data = "ignore" if adm == OWNER_ID else f"del_adm_{idx}"
        kb.append([{"text": text_btn, "icon_custom_emoji_id": icon_id, "callback_data": cb_data, "style": "danger" if adm != OWNER_ID else "primary"}])
    kb.append([{"text": "Add Admin", "icon_custom_emoji_id": "5420323438508155202", "callback_data": "add_adm", "style": "success"}])
    kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "system_settings", "style": "primary"}])
    return {"inline_keyboard": kb}

def otp_groups_list_keyboard():
    kb = [[{"text": "Edit OTP Button Link", "icon_custom_emoji_id": "5420517437885943844", "callback_data": "edit_otp_link", "style": "primary"}]]
    for idx, fg in enumerate(bot_settings["fw_groups"]):
        kb.append([{"text": f"Group: {fg['chat_id']}", "icon_custom_emoji_id": "5193063022226086560", "callback_data": f"manage_fw_{idx}", "style": "primary"}])
    kb.append([{"text": "Add Forward Group", "icon_custom_emoji_id": "5420323438508155202", "callback_data": "add_fw", "style": "success"}])
    kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "system_settings", "style": "danger"}])
    return {"inline_keyboard": kb}

def specific_fw_group_keyboard(idx):
    group = bot_settings["fw_groups"][idx]
    kb = []
    for b_idx, btn in enumerate(group.get("buttons", [])):
        kb.append([{"text": f"Del: {btn['text']}", "icon_custom_emoji_id": "5420130255174145507", "callback_data": f"del_fwbtn_{idx}_{b_idx}", "style": "danger"}])
    
    kb.append([{"text": "Add Inline Button", "icon_custom_emoji_id": "5420323438508155202", "callback_data": f"add_fwbtn_{idx}", "style": "success"}])
    kb.append([{"text": "Delete Entire Group", "icon_custom_emoji_id": "5422557736330106570", "callback_data": f"del_fw_{idx}", "style": "danger"}])
    kb.append([{"text": "Back to Groups", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "manage_otp_groups", "style": "primary"}])
    return {"inline_keyboard": kb}

def manage_networks_keyboard():
    return {"inline_keyboard": [
        [{"text": "Add Network", "icon_custom_emoji_id": "5420323438508155202", "callback_data": "add_network", "style": "success"}],
        [{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "reward_settings", "style": "primary"}]]
}

def w_methods_keyboard():
    return {"inline_keyboard": [
        [{"text": "Add Method", "icon_custom_emoji_id": "5420323438508155202", "callback_data": "add_wm", "style": "success"}],
        [{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "reward_settings", "style": "primary"}]]
}

def get_user_management_text():
    total = len(all_known_users)
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    txt = f"""➖➖➖➖➖➖➖➖
《 👋 USER VIEW 》
➖➖➖➖➖➖➖➖
📊 LIVE STATISTICS:
➖➖➖➖➖➖➖➖
🫂 TOTAL USERS: {total}
✅ VERIFIED USERS: (Hidden to save DB Cost)
🚫 BANNED USERS: (Hidden to save DB Cost)
➖➖➖➖➖➖➖➖
⌛ UPDATED: {now_str}"""
    return render_body_text(txt)

def user_management_keyboard():
    return {"inline_keyboard": [
        [{"text": "Manage Balance", "icon_custom_emoji_id": "5190576863226933563", "callback_data": "um_manage_balance", "style": "primary"},
         {"text": "Ban/Unban User", "icon_custom_emoji_id": "5334807341109908955", "callback_data": "um_ban_unban", "style": "danger"}],
        [{"text": "User Profile", "icon_custom_emoji_id": "5352861489541714456", "callback_data": "um_user_profile", "style": "success"}],
        [{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "system_settings", "style": "primary"}]]
}

def generate_emoji_txt(mode):
    content = ""
    if mode == "flags":
        for code, data in bot_settings.get("premium_flags", {}).items():
            content += f"{data['char']} {data['name']} ({code}) ({data['iso']}) {json.dumps({'emoji': data['char'], 'id': data['id']})}\n"
    else:
        for name, data in bot_settings.get("premium_apps", {}).items():
            content += f"{data['char']} {data['name']} {json.dumps({'emoji': data['char'], 'id': data['id']})}\n"
    return content

def expire_previous_number(chat_id):
    if chat_id in user_active_sessions:
        prev_data = user_active_sessions[chat_id]
        prev_msg_id = prev_data["msg_id"]
        nums = prev_data["nums"]
        kb = [[{"text": "Number Expired", "icon_custom_emoji_id": "5336997731481193790", "callback_data": "ignore", "style": "danger"}]]
        try:
            edit_message(chat_id, prev_msg_id, "ㅤ\n", reply_markup={"inline_keyboard": kb})
        except:
            pass
        del user_active_sessions[chat_id]

# ==========================================
# Broadcast & User List
# ==========================================
def sync_users_list():
    global all_known_users
    try:
        if os.path.exists("users_list.json"):
            with open("users_list.json", "r") as f:
                all_known_users = set(json.load(f))
        if not all_known_users:
            for uid in users_db.keys():
                all_known_users.add(uid)
            with open("users_list.json", "w") as f:
                json.dump(list(all_known_users), f)
    except:
        pass

threading.Thread(target=sync_users_list, daemon=True).start()

def _save_users_list():
    try:
        with open("users_list.json", "w") as f:
            json.dump(list(all_known_users), f)
    except:
        pass

def register_user_local(uid):
    uid_str = str(uid)
    if uid_str not in all_known_users:
        all_known_users.add(uid_str)
        threading.Thread(target=_save_users_list, daemon=True).start()

def broadcast_copymessage(from_chat_id, msg_id):
    success = 0
    failed = 0
    users = list(all_known_users)
    
    b_session = requests.Session()
    url = f"{BASE_URL}/copyMessage"
    
    for user_id in users:
        payload = {"chat_id": user_id, "from_chat_id": from_chat_id, "message_id": msg_id}
        try:
            res = b_session.post(url, json=payload, timeout=5).json()
            if res.get("ok"):
                success += 1
            else:
                failed += 1
        except:
            failed += 1
        time.sleep(0.035)
        
    send_message(from_chat_id, render_body_text(f"📢 <b>Broadcast Completed!</b>\n✅ Success: {success}\n❌ Failed: {failed}\n👥 Total Sent: {len(users)}"))

# ==========================================
# Polling Loop (Main Bot)
# ==========================================
def main():
    global BOT_USERNAME
    
    # Start dashboard monitoring in a separate thread
    def start_dashboard_monitor():
        while True:
            try:
                monitor_dashboards()
            except Exception as e:
                logger.error(f"Dashboard monitor error: {e}")
                time.sleep(10)
    
    dashboard_thread = threading.Thread(target=start_dashboard_monitor, daemon=True)
    dashboard_thread.start()
    logger.info("🔄 Dashboard monitor started in background")
    
    try:
        res = api_call("getMe")
        if res and res.get("ok") and "result" in res:
            BOT_USERNAME = res["result"].get("username", BOT_USERNAME)
            logger.info(f"🤖 Bot is starting... @{BOT_USERNAME}")
        else:
            logger.warning("⚠️ Could not fetch bot username. Using default.")
    except Exception as e:
        logger.error(f"❌ Error fetching bot info: {e}")
        logger.warning("⚠️ Using default bot username.")
    
    required_otps = bot_settings.get('referral_otp_required', 20)
    for admin_id in bot_settings.get("admins", []):
        try:
            msg = get_message(admin_id, "admin_startup", otp_required=required_otps)
            send_message(admin_id, render_body_text(msg))
        except:
            pass
    
    logger.info("📡 Bot started successfully!")
    
    executor = ThreadPoolExecutor(max_workers=500)
    
    offset = None
    while True:
        try:
            updates = api_call(f"getUpdates?timeout=50&offset={offset}")
            if updates and "result" in updates:
                for update in updates["result"]:
                    offset = update["update_id"] + 1
                    if "message" in update:
                        executor.submit(handle_message, update["message"])
                    elif "callback_query" in update:
                        executor.submit(handle_callback, update["callback_query"])
        except Exception as e:
            logger.error(f"Polling error: {e}")
            time.sleep(2)

if __name__ == "__main__":
    import hashlib  # Ensure hashlib is imported
    main()