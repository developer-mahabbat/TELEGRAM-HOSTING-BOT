"""
╔══════════════════════════════════════════════════════════════╗
║                                                              ║
║              ◈ MK DEV HOSTING BOT V3.1 ◈                    ║
║                                                              ║
║         AUTO-RECOVERY SYSTEM & TIER MANAGEMENT               ║
║                                                              ║
║         FONT STYLE: MATHEMATICAL BOLD SAN-SERIF              ║
║                                                              ║
║         CREDITS: MK DEV                                      ║
║                                                              ║
╚══════════════════════════════════════════════════════════════╝
"""

import subprocess
import sys
import os

# ✅ AUTO-INSTALL MISSING MODULES
def auto_install(package):
    try:
        __import__(package)
    except ModuleNotFoundError:
        print(f"📦 INSTALLING MISSING PACKAGE: {package} ...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", package])
        print(f"✅ INSTALLED: {package}")

# AUTO-INSTALL REQUIRED MODULES
for mod in ["telebot", "psutil", "requests", "flask", "qrcode", "Pillow", "cryptography"]:
    auto_install(mod)

# --- AFTER AUTO-INSTALL, IMPORT ALL MODULES SAFELY ---
import telebot
import zipfile
import tempfile
import shutil
from telebot import types
import time
from datetime import datetime, timedelta
import psutil
import sqlite3
import json
import logging
import signal
import threading
import re
import atexit
import requests
from flask import Flask
from threading import Thread
import qrcode
from io import BytesIO
import hashlib
import random
import string
from cryptography.fernet import Fernet
import base64

app = Flask('')

@app.route('/')
def home():
    return "╔═══════════════════════════════════════╗\n║   I'M MK DEV HOSTING BOT               ║\n║   Your Premium Hosting Solution        ║\n╚═══════════════════════════════════════╝"

def run_flask():
    port = int(os.environ.get("PORT", 8080))
    app.run(host='0.0.0.0', port=port)

def keep_alive():
    t = Thread(target=run_flask)
    t.daemon = True
    t.start()
    print("✅ FLASK KEEP-ALIVE SERVER STARTED.")

# ================================
# CONFIGURATION
# ================================
TOKEN = '8557058963:AAFAYpFQoD8x3M2V_gW1Gpyibm5PgCgsvF8'  # REPLACE WITH YOUR ACTUAL TOKEN
OWNER_ID = 7848142155
ADMIN_ID = 7848142155
YOUR_USERNAME = '@devoloper7'
UPDATE_CHANNEL = 'https://t.me/web_developer_m_k'
UPDATE_GROUP = 'https://t.me/Developer_mk_group'  # NEW UPDATE GROUP

# FOLDER SETUP
BASE_DIR = os.path.abspath(os.path.dirname(__file__))
UPLOAD_BOTS_DIR = os.path.join(BASE_DIR, 'exu_uploads')
EXU_DATA_DIR = os.path.join(BASE_DIR, 'exu_data')
DATABASE_PATH = os.path.join(EXU_DATA_DIR, 'exu_bot.db')
RUNNING_SCRIPTS_DB = os.path.join(EXU_DATA_DIR, 'running_scripts.json')
REFERRAL_DB = os.path.join(EXU_DATA_DIR, 'referrals.json')

# TIER SYSTEM
TIER_SYSTEM = {
    "free": {
        "name": "FREE",
        "upload_limit": 1,
        "max_file_size": 50 * 1024 * 1024,
        "icon": "🎫",
        "color": "#2ecc71",
        "auto_restart": False,
        "referral_needed": 5
    },
    "premium": {
        "name": "PREMIUM",
        "upload_limit": 10,
        "max_file_size": 200 * 1024 * 1024,
        "icon": "⭐",
        "color": "#f39c12",
        "auto_restart": True,
        "referral_needed": 0
    },
    "owner": {
        "name": "OWNER",
        "upload_limit": float('inf'),
        "max_file_size": float('inf'),
        "icon": "👑",
        "color": "#e74c3c",
        "auto_restart": True,
        "referral_needed": 0
    }
}

# CREATE NECESSARY DIRECTORIES
os.makedirs(UPLOAD_BOTS_DIR, exist_ok=True)
os.makedirs(EXU_DATA_DIR, exist_ok=True)

# INITIALIZE BOT
bot = telebot.TeleBot(TOKEN)

# --- DATA STRUCTURES ---
bot_scripts = {}  # STORES INFO ABOUT RUNNING SCRIPTS
user_subscriptions = {}
user_files = {}
active_users = set()
admin_ids = {ADMIN_ID, OWNER_ID}
bot_locked = False
referral_data = {}  # STORE REFERRAL DATA

# --- LOGGING SETUP ---
logging.basicConfig(level=logging.INFO,
                    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# ================================
# FONT CONVERSION FUNCTIONS
# ================================
def convert_to_bold_uppercase(text: str) -> str:
    """CONVERT TEXT TO MATHEMATICAL BOLD SAN-SERIF"""
    bold_mapping = {
        'A': '𝐀', 'B': '𝐁', 'C': '𝐂', 'D': '𝐃', 'E': '𝐄', 'F': '𝐅', 'G': '𝐆',
        'H': '𝐇', 'I': '𝐈', 'J': '𝐉', 'K': '𝐊', 'L': '𝐋', 'M': '𝐌', 'N': '𝐍',
        'O': '𝐎', 'P': '𝐏', 'Q': '𝐐', 'R': '𝐑', 'S': '𝐒', 'T': '𝐓', 'U': '𝐔',
        'V': '𝐕', 'W': '𝐖', 'X': '𝐗', 'Y': '𝐘', 'Z': '𝐙',
        'a': '𝐚', 'b': '𝐛', 'c': '𝐜', 'd': '𝐝', 'e': '𝐞', 'f': '𝐟', 'g': '𝐠',
        'h': '𝐡', 'i': '𝐢', 'j': '𝐣', 'k': '𝐤', 'l': '𝐥', 'm': '𝐦', 'n': '𝐧',
        'o': '𝐨', 'p': '𝐩', 'q': '𝐪', 'r': '𝐫', 's': '𝐬', 't': '𝐭', 'u': '𝐮',
        'v': '𝐯', 'w': '𝐰', 'x': '𝐱', 'y': '𝐲', 'z': '𝐳',
        '0': '𝟎', '1': '𝟏', '2': '𝟐', '3': '𝟑', '4': '𝟒', '5': '𝟓', '6': '𝟔',
        '7': '𝟕', '8': '𝟖', '9': '𝟗',
        ' ': ' ', '!': '!', '@': '@', '#': '#', '$': '$', '%': '%', '^': '^',
        '&': '&', '*': '*', '(': '(', ')': ')', '-': '-', '_': '_', '=': '=',
        '+': '+', '[': '[', ']': ']', '{': '{', '}': '}', '\\': '\\', '|': '|',
        ';': ';', ':': ':', "'": "'", '"': '"', ',': ',', '.': '.', '<': '<',
        '>': '>', '/': '/', '?': '?', '`': '`', '~': '~'
    }
    
    result = []
    for char in str(text):
        result.append(bold_mapping.get(char, char))
    return ''.join(result)

# ALIAS FOR EASY USE
B = convert_to_bold_uppercase

# ================================
# REFERRAL SYSTEM (UPDATED)
# ================================
class ReferralSystem:
    def __init__(self):
        self.referral_file = REFERRAL_DB
        
    def load_referrals(self):
        """LOAD REFERRAL DATA FROM FILE"""
        global referral_data
        try:
            if os.path.exists(self.referral_file):
                with open(self.referral_file, 'r') as f:
                    referral_data = json.load(f)
            else:
                referral_data = {}
        except Exception as e:
            logger.error(f"❌ ERROR LOADING REFERRALS: {e}")
            referral_data = {}
    
    def save_referrals(self):
        """SAVE REFERRAL DATA TO FILE"""
        try:
            with open(self.referral_file, 'w') as f:
                json.dump(referral_data, f, indent=4)
        except Exception as e:
            logger.error(f"❌ ERROR SAVING REFERRALS: {e}")
    
    def generate_referral_code(self, user_id):
        """GENERATE UNIQUE REFERRAL CODE"""
        code = f"EXU{user_id}{random.randint(1000, 9999)}"
        if user_id not in referral_data:
            referral_data[user_id] = {
                'code': code,
                'referrals': [],
                'count': 0,
                'auto_restart_enabled': False,
                'generated_at': datetime.now().isoformat(),
                'username': ''
            }
        else:
            referral_data[user_id]['code'] = code
        self.save_referrals()
        return code
    
    def get_referral_code(self, user_id):
        """GET USER'S REFERRAL CODE"""
        if user_id in referral_data:
            return referral_data[user_id].get('code')
        return self.generate_referral_code(user_id)
    
    def add_referral(self, referrer_id, referred_id, referred_username=None):
        """ADD A REFERRAL"""
        if referrer_id == referred_id:
            return False
        
        if referrer_id not in referral_data:
            self.generate_referral_code(referrer_id)
        
        # Update referrer's username if not set
        if 'username' not in referral_data[referrer_id]:
            referral_data[referrer_id]['username'] = ''
        
        # Add referred user info
        referred_info = {
            'user_id': referred_id,
            'username': referred_username or '',
            'joined_at': datetime.now().isoformat()
        }
        
        if referred_id not in [r['user_id'] for r in referral_data[referrer_id].get('referrals', [])]:
            referral_data[referrer_id].setdefault('referrals', []).append(referred_info)
            referral_data[referrer_id]['count'] = len(referral_data[referrer_id]['referrals'])
            
            # CHECK IF AUTO-RESTART SHOULD BE ENABLED
            if referral_data[referrer_id]['count'] >= TIER_SYSTEM['free']['referral_needed']:
                referral_data[referrer_id]['auto_restart_enabled'] = True
            
            self.save_referrals()
            return True
        return False
    
    def get_referral_count(self, user_id):
        """GET NUMBER OF REFERRALS"""
        if user_id in referral_data:
            return referral_data[user_id]['count']
        return 0
    
    def is_auto_restart_enabled(self, user_id):
        """CHECK IF AUTO-RESTART IS ENABLED"""
        if user_id in referral_data:
            return referral_data[user_id]['auto_restart_enabled']
        return False
    
    def get_top_referrers(self, limit=10):
        """GET TOP REFERRERS FOR LEADERBOARD"""
        referrers = []
        for user_id, data in referral_data.items():
            if 'count' in data and data['count'] > 0:
                referrers.append({
                    'user_id': user_id,
                    'username': data.get('username', ''),
                    'count': data['count'],
                    'auto_restart': data.get('auto_restart_enabled', False)
                })
        
        # Sort by count descending
        referrers.sort(key=lambda x: x['count'], reverse=True)
        return referrers[:limit]
    
    def get_user_referral_info(self, user_id):
        """GET DETAILED REFERRAL INFO FOR USER"""
        if user_id not in referral_data:
            return None
        
        data = referral_data[user_id].copy()
        data['rank'] = self.get_user_rank(user_id)
        return data
    
    def get_user_rank(self, user_id):
        """GET USER'S RANK IN REFERRAL LEADERBOARD"""
        referrers = self.get_top_referrers(limit=1000)
        for i, referrer in enumerate(referrers, 1):
            if referrer['user_id'] == user_id:
                return i
        return None
    
    def update_user_username(self, user_id, username):
        """UPDATE USER'S USERNAME"""
        if user_id in referral_data:
            referral_data[user_id]['username'] = username or ''
            self.save_referrals()

# INITIALIZE REFERRAL SYSTEM
referral_system = ReferralSystem()
referral_system.load_referrals()

# ================================
# PREMIUM ANIMATION PROGRESS SYSTEM
# ================================
class ProgressAnimation:
    """PREMIUM ANIMATION SYSTEM WITH UNIQUE DESIGNS"""
    
    @staticmethod
    def execute_animation():
        """EXECUTING ANIMATION - PROGRESS BAR STYLE"""
        return [
            B("┌─[════════════════════]─── 0%"),
            B("├─[▓▓═════════════════]─── 10%"),
            B("├─[▓▓▓▓═══════════════]─── 20%"),
            B("├─[▓▓▓▓▓▓▓▓══════════]─── 30%"),
            B("├─[▓▓▓▓▓▓▓▓▓▓▓▓══════]─── 40%"),
            B("├─[▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓═]─── 50%"),
            B("├─[▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓]─── 60%"),
            B("├─[▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓]─── 70%"),
            B("├─[▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓]─── 80%"),
            B("├─[▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓]─── 90%"),
            B("└─[█████████████████████] 100% ✓")
        ]
    
    @staticmethod
    def upload_animation():
        """UPLOADING ANIMATION - COMPACT STYLE"""
        return [
            B("↑ ────[░░░░░░░░░░] 0%"),
            B("↑ ────[▓░░░░░░░░░] 25%"),
            B("↑ ────[▓▓░░░░░░░░] 50%"),
            B("↑ ────[▓▓▓▓░░░░░░] 75%"),
            B("✓ ────[▓▓▓▓▓▓▓▓▓▓] 100%")
        ]
    
    @staticmethod
    def recovery_animation():
        """RECOVERY ANIMATION - SYSTEM STYLE"""
        return [
            B("⟳ [················] 0%"),
            B("⟳ [▫▫··············] 20%"),
            B("⟳ [▫▫▫▫············] 40%"),
            B("⟳ [▫▫▫▫▫▫▫▫········] 60%"),
            B("⟳ [▫▫▫▫▫▫▫▫▫▫▫▫····] 80%"),
            B("✓ [▫▫▫▫▫▫▫▫▫▫▫▫▫▫▫▫] 100%")
        ]
    
    @staticmethod
    def restart_animation():
        """RESTART ANIMATION - CYCLIC STYLE"""
        return [
            B("↻ [░░░░░░░░░░░░░░] 0%"),
            B("↻ [▒▒░░░░░░░░░░░░] 20%"),
            B("↻ [▒▒▒▒░░░░░░░░░░] 40%"),
            B("↻ [▒▒▒▒▒▒░░░░░░░░] 60%"),
            B("↻ [▒▒▒▒▒▒▒▒░░░░░░] 80%"),
            B("✓ [▒▒▒▒▒▒▒▒▒▒▒▒▒▒] 100%")
        ]
    
    @staticmethod
    def loading_animation():
        """PREMIUM LOADING ANIMATION - MINIMAL DOT STYLE"""
        frames = []
        for i in range(12):
            dots = "•" * i + "○" * (12 - i)
            frames.append(B(f"◆ {dots} {int((i/12)*100)}%"))
        return frames

# ================================
# AUTO-RECOVERY SYSTEM
# ================================
class AutoRecoverySystem:
    def __init__(self):
        self.running_scripts_file = RUNNING_SCRIPTS_DB
        
    def save_running_script(self, user_id: int, file_name: str, file_path: str, process_pid: int):
        """SAVE RUNNING SCRIPT INFO TO DATABASE"""
        try:
            if os.path.exists(self.running_scripts_file):
                with open(self.running_scripts_file, 'r') as f:
                    data = json.load(f)
            else:
                data = {"running_scripts": []}
            
            # REMOVE DUPLICATES
            data["running_scripts"] = [script for script in data["running_scripts"] 
                                     if not (script["user_id"] == user_id and script["file_name"] == file_name)]
            
            # ADD NEW SCRIPT
            script_info = {
                "user_id": user_id,
                "file_name": file_name,
                "file_path": file_path,
                "process_pid": process_pid,
                "start_time": datetime.now().isoformat(),
                "status": "running",
                "last_updated": datetime.now().isoformat()
            }
            
            data["running_scripts"].append(script_info)
            
            with open(self.running_scripts_file, 'w') as f:
                json.dump(data, f, indent=4)
                
            logger.info(f"💾 SAVED RUNNING SCRIPT: {user_id}/{file_name}")
            
        except Exception as e:
            logger.error(f"❌ ERROR SAVING RUNNING SCRIPT: {e}")
    
    def remove_running_script(self, user_id: int, file_name: str):
        """REMOVE SCRIPT FROM RUNNING DATABASE"""
        try:
            if os.path.exists(self.running_scripts_file):
                with open(self.running_scripts_file, 'r') as f:
                    data = json.load(f)
                
                initial_count = len(data["running_scripts"])
                data["running_scripts"] = [script for script in data["running_scripts"] 
                                         if not (script["user_id"] == user_id and script["file_name"] == file_name)]
                
                if len(data["running_scripts"]) < initial_count:
                    with open(self.running_scripts_file, 'w') as f:
                        json.dump(data, f, indent=4)
                    logger.info(f"🗑️ REMOVED RUNNING SCRIPT: {user_id}/{file_name}")
                    
        except Exception as e:
            logger.error(f"❌ ERROR REMOVING RUNNING SCRIPT: {e}")
    
    def recover_all_scripts(self):
        """RECOVER ALL SCRIPTS AFTER CRASH/RESTART"""
        try:
            if not os.path.exists(self.running_scripts_file):
                logger.info("📭 NO RUNNING SCRIPTS TO RECOVER")
                return []
            
            with open(self.running_scripts_file, 'r') as f:
                data = json.load(f)
            
            recovered = []
            for script in data.get("running_scripts", []):
                try:
                    user_id = script["user_id"]
                    file_name = script["file_name"]
                    file_path = script["file_path"]
                    
                    # CHECK IF FILE STILL EXISTS
                    if not os.path.exists(file_path):
                        logger.warning(f"⚠️ FILE NOT FOUND FOR RECOVERY: {file_path}")
                        continue
                    
                    # CHECK IF USER STILL HAS FILE IN DATABASE
                    user_has_file = False
                    for fname, ftype in user_files.get(user_id, []):
                        if fname == file_name:
                            user_has_file = True
                            break
                    
                    if not user_has_file:
                        logger.warning(f"⚠️ USER {user_id} NO LONGER HAS FILE: {file_name}")
                        continue
                    
                    # CHECK IF AUTO-RESTART IS ENABLED FOR USER
                    tier = get_user_tier(user_id)
                    auto_restart_enabled = TIER_SYSTEM[tier]['auto_restart']
                    
                    if tier == 'free':
                        auto_restart_enabled = referral_system.is_auto_restart_enabled(user_id)
                    
                    if not auto_restart_enabled:
                        logger.info(f"⏸️ AUTO-RESTART DISABLED FOR USER {user_id}")
                        continue
                    
                    # RESTART THE SCRIPT
                    user_folder = os.path.join(UPLOAD_BOTS_DIR, str(user_id))
                    file_ext = os.path.splitext(file_name)[1].lower()
                    
                    if file_ext == '.py':
                        threading.Thread(target=self._restart_py_script, 
                                       args=(user_id, file_path, user_folder, file_name)).start()
                    elif file_ext == '.js':
                        threading.Thread(target=self._restart_js_script,
                                       args=(user_id, file_path, user_folder, file_name)).start()
                    
                    recovered.append({
                        "user_id": user_id,
                        "file_name": file_name,
                        "status": "recovering"
                    })
                    
                    logger.info(f"🔄 RECOVERING SCRIPT: {user_id}/{file_name}")
                    
                    time.sleep(1) # AVOID OVERLOAD
                    
                except Exception as e:
                    logger.error(f"❌ ERROR RECOVERING SCRIPT {script}: {e}")
            
            return recovered
            
        except Exception as e:
            logger.error(f"❌ ERROR IN RECOVERY SYSTEM: {e}")
            return []
    
    def _restart_py_script(self, user_id: int, file_path: str, user_folder: str, file_name: str):
        """RESTART PYTHON SCRIPT"""
        try:
            script_key = f"{user_id}_{file_name}"
            
            if script_key in bot_scripts:
                logger.info(f"✅ SCRIPT ALREADY RUNNING: {file_name}")
                return
            
            log_file_path = os.path.join(user_folder, f"{os.path.splitext(file_name)[0]}.log")
            log_file = open(log_file_path, 'a', encoding='utf-8', errors='ignore')
            
            startupinfo = None
            if os.name == 'nt':
                startupinfo = subprocess.STARTUPINFO()
                startupinfo.dwFlags |= subprocess.STARTF_USESHOWWINDOW
                startupinfo.wShowWindow = subprocess.SW_HIDE
            
            process = subprocess.Popen(
                [sys.executable, file_path],
                cwd=user_folder,
                stdout=log_file,
                stderr=log_file,
                stdin=subprocess.PIPE,
                startupinfo=startupinfo,
                encoding='utf-8',
                errors='ignore'
            )
            
            bot_scripts[script_key] = {
                'process': process,
                'log_file': log_file,
                'file_name': file_name,
                'user_id': user_id,
                'start_time': datetime.now(),
                'type': 'py',
                'script_key': script_key
            }
            
            # SAVE TO RECOVERY DATABASE
            self.save_running_script(user_id, file_name, file_path, process.pid)
            
            logger.info(f"✅ RECOVERED PYTHON SCRIPT: {file_name} (PID: {process.pid})")
            
        except Exception as e:
            logger.error(f"❌ ERROR RESTARTING PYTHON SCRIPT {file_name}: {e}")
    
    def _restart_js_script(self, user_id: int, file_path: str, user_folder: str, file_name: str):
        """RESTART JS SCRIPT"""
        try:
            script_key = f"{user_id}_{file_name}"
            
            if script_key in bot_scripts:
                logger.info(f"✅ SCRIPT ALREADY RUNNING: {file_name}")
                return
            
            log_file_path = os.path.join(user_folder, f"{os.path.splitext(file_name)[0]}.log")
            log_file = open(log_file_path, 'a', encoding='utf-8', errors='ignore')
            
            startupinfo = None
            if os.name == 'nt':
                startupinfo = subprocess.STARTUPINFO()
                startupinfo.dwFlags |= subprocess.STARTF_USESHOWWINDOW
                startupinfo.wShowWindow = subprocess.SW_HIDE
            
            process = subprocess.Popen(
                ['node', file_path],
                cwd=user_folder,
                stdout=log_file,
                stderr=log_file,
                stdin=subprocess.PIPE,
                startupinfo=startupinfo,
                encoding='utf-8',
                errors='ignore'
            )
            
            bot_scripts[script_key] = {
                'process': process,
                'log_file': log_file,
                'file_name': file_name,
                'user_id': user_id,
                'start_time': datetime.now(),
                'type': 'js',
                'script_key': script_key
            }
            
            # SAVE TO RECOVERY DATABASE
            self.save_running_script(user_id, file_name, file_path, process.pid)
            
            logger.info(f"✅ RECOVERED JS SCRIPT: {file_name} (PID: {process.pid})")
            
        except Exception as e:
            logger.error(f"❌ ERROR RESTARTING JS SCRIPT {file_name}: {e}")
    
    def get_running_count(self):
        """GET COUNT OF RUNNING SCRIPTS"""
        try:
            if os.path.exists(self.running_scripts_file):
                with open(self.running_scripts_file, 'r') as f:
                    data = json.load(f)
                return len(data.get("running_scripts", []))
            return 0
        except:
            return 0

# INITIALIZE RECOVERY SYSTEM
recovery_system = AutoRecoverySystem()

# ================================
# DATABASE SETUP
# ================================
DB_LOCK = threading.Lock()

def init_db():
    """INITIALIZE THE DATABASE"""
    logger.info(f"📊 INITIALIZING DATABASE AT: {DATABASE_PATH}")
    try:
        conn = sqlite3.connect(DATABASE_PATH, check_same_thread=False)
        c = conn.cursor()
        
        # CREATE TABLES
        c.execute('''CREATE TABLE IF NOT EXISTS subscriptions
                     (user_id INTEGER PRIMARY KEY, expiry TEXT, tier TEXT, created_at TEXT)''')
        
        c.execute('''CREATE TABLE IF NOT EXISTS user_files
                     (user_id INTEGER, file_name TEXT, file_type TEXT, uploaded_at TEXT,
                      PRIMARY KEY (user_id, file_name))''')
        
        c.execute('''CREATE TABLE IF NOT EXISTS active_users
                     (user_id INTEGER PRIMARY KEY, username TEXT, first_join TEXT, last_seen TEXT)''')
        
        c.execute('''CREATE TABLE IF NOT EXISTS admins
                     (user_id INTEGER PRIMARY KEY, added_by INTEGER, added_at TEXT)''')
        
        c.execute('''CREATE TABLE IF NOT EXISTS user_stats
                     (user_id INTEGER PRIMARY KEY, uploads_count INTEGER, 
                      scripts_run INTEGER, total_upload_size INTEGER)''')
        
        # INSERT OWNER AND ADMIN
        c.execute('INSERT OR IGNORE INTO admins (user_id, added_by, added_at) VALUES (?, ?, ?)',
                  (OWNER_ID, OWNER_ID, datetime.now().isoformat()))
        
        if ADMIN_ID != OWNER_ID:
            c.execute('INSERT OR IGNORE INTO admins (user_id, added_by, added_at) VALUES (?, ?, ?)',
                      (ADMIN_ID, OWNER_ID, datetime.now().isoformat()))
        
        conn.commit()
        conn.close()
        logger.info("✅ DATABASE INITIALIZED SUCCESSFULLY.")
        
    except Exception as e:
        logger.error(f"❌ DATABASE INITIALIZATION ERROR: {e}", exc_info=True)

def load_data():
    """LOAD DATA FROM DATABASE"""
    logger.info("📥 LOADING DATA FROM DATABASE...")
    try:
        conn = sqlite3.connect(DATABASE_PATH, check_same_thread=False)
        c = conn.cursor()
        
        # LOAD SUBSCRIPTIONS
        c.execute('SELECT user_id, expiry, tier FROM subscriptions')
        for user_id, expiry, tier in c.fetchall():
            try:
                user_subscriptions[user_id] = {
                    'expiry': datetime.fromisoformat(expiry) if expiry else None,
                    'tier': tier or 'free'
                }
            except:
                pass
        
        # LOAD USER FILES
        c.execute('SELECT user_id, file_name, file_type FROM user_files')
        for user_id, file_name, file_type in c.fetchall():
            if user_id not in user_files:
                user_files[user_id] = []
            user_files[user_id].append((file_name, file_type))
        
        # LOAD ACTIVE USERS
        c.execute('SELECT user_id FROM active_users')
        active_users.update(user_id for (user_id,) in c.fetchall())
        
        # LOAD ADMINS
        c.execute('SELECT user_id FROM admins')
        admin_ids.update(user_id for (user_id,) in c.fetchall())
        
        conn.close()
        
        logger.info(f"✅ DATA LOADED: {len(active_users)} USERS, "
                   f"{len(user_subscriptions)} SUBSCRIPTIONS, "
                   f"{len(admin_ids)} ADMINS")
        
    except Exception as e:
        logger.error(f"❌ ERROR LOADING DATA: {e}", exc_info=True)

# INITIALIZE DB AND LOAD DATA
init_db()
load_data()

# ================================
# HELPER FUNCTIONS
# ================================
def get_user_folder(user_id):
    """GET OR CREATE USER'S FOLDER"""
    user_folder = os.path.join(UPLOAD_BOTS_DIR, str(user_id))
    os.makedirs(user_folder, exist_ok=True)
    return user_folder

def get_user_tier(user_id):
    """GET USER'S TIER"""
    if user_id == OWNER_ID:
        return "owner"
    elif user_id in admin_ids:
        return "owner" # ADMINS GET OWNER PRIVILEGES
    elif user_id in user_subscriptions:
        sub = user_subscriptions[user_id]
        if sub.get('expiry') and sub['expiry'] > datetime.now():
            return sub.get('tier', 'premium')
    return "free"

def get_user_file_limit(user_id):
    """GET FILE UPLOAD LIMIT FOR USER"""
    tier = get_user_tier(user_id)
    return TIER_SYSTEM[tier]["upload_limit"]

def get_user_file_count(user_id):
    """GET NUMBER OF FILES UPLOADED BY USER"""
    if user_id not in user_files:
        return 0
    return len(user_files[user_id])

def is_bot_running(user_id, file_name):
    """CHECK IF BOT IS CURRENTLY RUNNING"""
    script_key = f"{user_id}_{file_name}"
    if script_key not in bot_scripts:
        return False
    
    script_info = bot_scripts[script_key]
    process = script_info.get('process')
    
    if process is None:
        return False
    
    try:
        if process.poll() is None:
            return True
        else:
            # PROCESS FINISHED, CLEAN UP
            try:
                script_info['log_file'].close()
            except:
                pass
            del bot_scripts[script_key]
            return False
    except:
        return False

def get_process_uptime(script_info):
    """GET PROCESS UPTIME IN SECONDS"""
    start_time = script_info.get('start_time')
    if start_time:
        return (datetime.now() - start_time).total_seconds()
    return 0

def format_uptime(seconds):
    """FORMAT UPTIME TO READABLE STRING"""
    if seconds < 60:
        return f"{int(seconds)}s"
    elif seconds < 3600:
        return f"{int(seconds//60)}m {int(seconds%60)}s"
    elif seconds < 86400:
        return f"{int(seconds//3600)}h {int((seconds%3600)//60)}m"
    else:
        return f"{int(seconds//86400)}d {int((seconds%86400)//3600)}h"

def kill_process_tree(script_info):
    """KILL PROCESS AND ALL CHILDREN"""
    process = script_info.get('process')
    if process:
        try:
            # Try to kill the process tree
            parent = psutil.Process(process.pid)
            children = parent.children(recursive=True)
            
            # Kill all children first
            for child in children:
                try:
                    child.terminate()
                except:
                    pass
            
            # Give them time to terminate
            gone, alive = psutil.wait_procs(children, timeout=3)
            
            # Kill any remaining
            for p in alive:
                try:
                    p.kill()
                except:
                    pass
            
            # Now kill the parent
            try:
                parent.terminate()
                parent.wait(timeout=3)
            except:
                pass
            
            # Close log file
            try:
                script_info['log_file'].close()
            except:
                pass
            
            logger.info(f"✅ KILLED PROCESS TREE FOR PID: {process.pid}")
        except Exception as e:
            logger.error(f"❌ ERROR KILLING PROCESS: {e}")

def get_file_size(file_path):
    """GET FILE SIZE IN BYTES"""
    try:
        return os.path.getsize(file_path)
    except:
        return 0

def format_size(size_bytes):
    """FORMAT SIZE TO READABLE STRING"""
    for unit in ['B', 'KB', 'MB', 'GB']:
        if size_bytes < 1024.0:
            return f"{size_bytes:.2f} {unit}"
        size_bytes /= 1024.0
    return f"{size_bytes:.2f} TB"

def save_subscription(user_id, expiry, tier):
    """SAVE SUBSCRIPTION TO DATABASE"""
    with DB_LOCK:
        conn = sqlite3.connect(DATABASE_PATH, check_same_thread=False)
        c = conn.cursor()
        c.execute('INSERT OR REPLACE INTO subscriptions (user_id, expiry, tier, created_at) VALUES (?, ?, ?, ?)',
                  (user_id, expiry.isoformat() if expiry else None, tier, datetime.now().isoformat()))
        conn.commit()
        conn.close()
    
    user_subscriptions[user_id] = {'expiry': expiry, 'tier': tier}

def remove_subscription_db(user_id):
    """REMOVE SUBSCRIPTION FROM DATABASE"""
    with DB_LOCK:
        conn = sqlite3.connect(DATABASE_PATH, check_same_thread=False)
        c = conn.cursor()
        c.execute('DELETE FROM subscriptions WHERE user_id = ?', (user_id,))
        conn.commit()
        conn.close()
    
    if user_id in user_subscriptions:
        del user_subscriptions[user_id]

# ================================
# BROADCAST MESSAGES STORAGE
# ================================
pending_broadcasts = {}

# ================================
# KEYBOARD MARKUP FUNCTIONS
# ================================
def create_main_menu_inline(user_id):
    """CREATE MAIN MENU KEYBOARD"""
    markup = types.InlineKeyboardMarkup(row_width=2)
    
    # ADMIN-ONLY BUTTONS
    if user_id in admin_ids:
        markup.add(
            types.InlineKeyboardButton(B("👥 MANAGE USERS"), callback_data="manage_users"),
            types.InlineKeyboardButton(B("📊 STATS"), callback_data="stats"),
            types.InlineKeyboardButton(B("🖥️ SYSTEM"), callback_data="system_stats"),
            types.InlineKeyboardButton(B("🔄 RECOVER ALL"), callback_data="recover_all"),
            types.InlineKeyboardButton(B("🚀 RESTART BOT"), callback_data="restart_bot"),
        )
    
    markup.add(
        types.InlineKeyboardButton(B("📤 UPLOAD SCRIPT"), callback_data="upload"),
        types.InlineKeyboardButton(B("📁 MY FILES"), callback_data="my_files"),
    )
    
    markup.add(
        types.InlineKeyboardButton(B("▶️ START BOT"), callback_data="start_bot"),
        types.InlineKeyboardButton(B("⏹️ STOP BOT"), callback_data="stop_bot"),
        types.InlineKeyboardButton(B("📋 VIEW LOGS"), callback_data="view_logs"),
    )
    
    markup.add(
        types.InlineKeyboardButton(B("💳 SUBSCRIPTION"), callback_data="subscription"),
        types.InlineKeyboardButton(B("👥 REFERRALS"), callback_data="referrals"),
    )
    
    markup.add(
        types.InlineKeyboardButton(B("🔗 GET REFERRAL LINK"), callback_data="get_referral"),
        types.InlineKeyboardButton(B("🏆 LEADERBOARD"), callback_data="leaderboard"),
    )
    
    return markup

def create_admin_panel():
    """CREATE ADMIN PANEL KEYBOARD"""
    markup = types.InlineKeyboardMarkup(row_width=2)
    
    markup.add(
        types.InlineKeyboardButton(B("📢 BROADCAST"), callback_data="broadcast"),
        types.InlineKeyboardButton(B("🔒 LOCK BOT"), callback_data="lock_bot"),
    )
    
    markup.add(
        types.InlineKeyboardButton(B("💳 SUBSCRIPTION"), callback_data="subscription"),
        types.InlineKeyboardButton(B("📊 ANALYTICS"), callback_data="analytics"),
    )
    
    markup.add(
        types.InlineKeyboardButton(B("👤 ADD ADMIN"), callback_data="add_admin"),
        types.InlineKeyboardButton(B("👤 REMOVE ADMIN"), callback_data="remove_admin"),
        types.InlineKeyboardButton(B("📋 LIST ADMINS"), callback_data="list_admins"),
    )
    
    markup.add(
        types.InlineKeyboardButton(B("🔄 RESTART ALL"), callback_data="restart_all"),
        types.InlineKeyboardButton(B("◀ BACK"), callback_data="back_to_main"),
    )
    
    return markup

def create_subscription_menu():
    """CREATE SUBSCRIPTION MENU KEYBOARD"""
    markup = types.InlineKeyboardMarkup(row_width=2)
    
    markup.add(
        types.InlineKeyboardButton(B("➕ ADD SUBSCRIPTION"), callback_data="add_subscription"),
        types.InlineKeyboardButton(B("➖ REMOVE SUBSCRIPTION"), callback_data="remove_subscription"),
    )
    
    markup.add(
        types.InlineKeyboardButton(B("🔍 CHECK SUBSCRIPTION"), callback_data="check_subscription"),
        types.InlineKeyboardButton(B("◀ BACK"), callback_data="admin_panel"),
    )
    
    return markup

def create_files_menu(user_id):
    """CREATE FILES MENU KEYBOARD FOR USER"""
    markup = types.InlineKeyboardMarkup(row_width=2)
    
    if user_id not in user_files or len(user_files[user_id]) == 0:
        markup.add(types.InlineKeyboardButton(B("📤 UPLOAD FIRST FILE"), callback_data="upload"))
    else:
        for file_name, file_type in user_files.get(user_id, []):
            callback_data = f"file_{file_type}_{file_name}"
            icon = "🐍" if file_type == 'py' else "📜"
            markup.add(types.InlineKeyboardButton(B(f"{icon} {file_name}"), callback_data=callback_data))
        
        markup.add(types.InlineKeyboardButton(B("📤 UPLOAD MORE"), callback_data="upload"))
    
    markup.add(types.InlineKeyboardButton(B("◀ BACK"), callback_data="back_to_main"))
    
    return markup

def create_file_action_keyboard(user_id, file_name, file_type):
    """CREATE FILE ACTION KEYBOARD"""
    markup = types.InlineKeyboardMarkup(row_width=2)
    
    is_running = is_bot_running(user_id, file_name)
    
    if is_running:
        markup.add(
            types.InlineKeyboardButton(B("⏹️ STOP"), callback_data=f"stop_{file_type}_{file_name}"),
            types.InlineKeyboardButton(B("🔄 RESTART"), callback_data=f"restart_{file_type}_{file_name}"),
        )
    else:
        markup.add(
            types.InlineKeyboardButton(B("▶️ START"), callback_data=f"start_{file_type}_{file_name}"),
        )
    
    markup.add(
        types.InlineKeyboardButton(B("📋 VIEW LOGS"), callback_data=f"logs_{file_type}_{file_name}"),
        types.InlineKeyboardButton(B("🗑️ DELETE FILE"), callback_data=f"delete_{file_type}_{file_name}"),
    )
    
    markup.add(types.InlineKeyboardButton(B("◀ BACK TO FILES"), callback_data="my_files"))
    
    return markup

def create_logs_keyboard(user_id, file_name, file_type):
    """CREATE LOGS KEYBOARD"""
    markup = types.InlineKeyboardMarkup(row_width=2)
    
    markup.add(
        types.InlineKeyboardButton(B("🔄 REFRESH"), callback_data=f"logs_{file_type}_{file_name}"),
        types.InlineKeyboardButton(B("🧹 CLEAR LOGS"), callback_data=f"clear_logs_{file_type}_{file_name}"),
    )
    
    markup.add(types.InlineKeyboardButton(B("◀ BACK"), callback_data=f"file_{file_type}_{file_name}"))
    
    return markup

def create_manage_users_menu():
    """CREATE MANAGE USERS KEYBOARD"""
    markup = types.InlineKeyboardMarkup(row_width=2)
    
    markup.add(
        types.InlineKeyboardButton(B("📊 ALL STATS"), callback_data="all_stats"),
        types.InlineKeyboardButton(B("🗑️ DELETE USER"), callback_data="delete_user"),
    )
    
    markup.add(types.InlineKeyboardButton(B("◀ BACK"), callback_data="back_to_main"))
    
    return markup

def create_confirmation_keyboard(action, data_type, data):
    """CREATE CONFIRMATION KEYBOARD"""
    markup = types.InlineKeyboardMarkup(row_width=2)
    
    markup.add(
        types.InlineKeyboardButton(B("✅ CONFIRM"), callback_data=f"confirm_{action}_{data_type}_{data}"),
        types.InlineKeyboardButton(B("❌ CANCEL"), callback_data="cancel"),
    )
    
    return markup

# ================================
# MESSAGE HANDLERS
# ================================
@bot.message_handler(commands=['start'])
def handle_start(message):
    """HANDLE /start COMMAND"""
    user_id = message.from_user.id
    first_name = message.from_user.first_name
    
    # UPDATE USERNAME IN REFERRAL SYSTEM
    referral_system.update_user_username(user_id, message.from_user.username or "")
    
    # ADD TO ACTIVE USERS
    with DB_LOCK:
        conn = sqlite3.connect(DATABASE_PATH, check_same_thread=False)
        c = conn.cursor()
        
        c.execute('INSERT OR REPLACE INTO active_users (user_id, username, first_join, last_seen) VALUES (?, ?, ?, ?)',
                  (user_id, message.from_user.username or "", 
                   datetime.now().isoformat() if user_id not in active_users else None, 
                   datetime.now().isoformat()))
        conn.commit()
        conn.close()
    
    active_users.add(user_id)
    
    # CHECK FOR REFERRAL CODE
    if len(message.text.split()) > 1:
        try:
            referral_part = message.text.split()[1]
            
            # EXTRACT USER ID FROM REFERRAL CODE
            if referral_part.startswith('EXU'):
                referrer_id = int(referral_part[3:-4])
                referred_id = user_id
                referred_username = message.from_user.username or ""
                
                # ADD REFERRAL
                if referral_system.add_referral(referrer_id, referred_id, referred_username):
                    bot.send_message(referrer_id, B(f"🎉 NEW REFERRAL!\n👤 {referred_username or referred_id} JOINED USING YOUR LINK!"))
        except:
            pass
    
    # SEND WELCOME MESSAGE
    tier = get_user_tier(user_id)
    tier_info = TIER_SYSTEM[tier]
    referral_count = referral_system.get_referral_count(user_id)
    auto_restart = referral_system.is_auto_restart_enabled(user_id) if tier == 'free' else True
    user_rank = referral_system.get_user_rank(user_id)
    
    welcome_text = B(f"""
╔═══════════════════════════════════════╗
║       🚀 MK DEV HOSTING V3.1 🚀       ║
╚═══════════════════════════════════════╝

👤 WELCOME BACK, {first_name}!
🆔 USER ID: `{user_id}`
🎫 TIER: {tier_info['icon']} {tier_info['name']}
📁 FILES: {get_user_file_count(user_id)}/{get_user_file_limit(user_id)}

📊 REFERRALS: {referral_count}/3
🏆 RANK: #{user_rank if user_rank else "Not Ranked"}
🔄 AUTO-RESTART: {'✅ Enabled' if auto_restart else '❌ Disabled'}

📢 UPDATE CHANNEL: {UPDATE_CHANNEL}
👥 JOIN GROUP: {UPDATE_GROUP}

USE BUTTONS BELOW TO NAVIGATE.
""")
    
    bot.send_message(message.chat.id, welcome_text, reply_markup=create_main_menu_inline(user_id), parse_mode='Markdown')

@bot.message_handler(commands=['id'])
def handle_id(message):
    """HANDLE /id COMMAND"""
    user_id = message.from_user.id
    bot.reply_to(message, B(f"🆔 YOUR ID: `{user_id}`"), parse_mode='Markdown')

@bot.message_handler(commands=['status'])
def handle_status(message):
    """HANDLE /status COMMAND"""
    user_id = message.from_user.id
    tier = get_user_tier(user_id)
    tier_info = TIER_SYSTEM[tier]
    
    running_count = 0
    for file_name, file_type in user_files.get(user_id, []):
        if is_bot_running(user_id, file_name):
            running_count += 1
    
    status_text = B(f"""
📊 YOUR STATUS

🎫 TIER: {tier_info['icon']} {tier_info['name']}
📁 FILES: {get_user_file_count(user_id)}/{get_user_file_limit(user_id)}
▶️ RUNNING: {running_count}
""")
    
    bot.reply_to(message, status_text)

@bot.message_handler(content_types=['document'])
def handle_document(message):
    """HANDLE DOCUMENT UPLOADS"""
    user_id = message.from_user.id
    
    if len(user_files.get(user_id, [])) >= get_user_file_limit(user_id):
        bot.reply_to(message, B("❌ FILE LIMIT REACHED! UPGRADE YOUR TIER OR DELETE FILES."))
        return
    
    file_info = message.document
    file_name = file_info.file_name
    file_size = file_info.file_size
    
    if not file_name:
        bot.reply_to(message, B("❌ INVALID FILE!"))
        return
    
    # CHECK FILE SIZE
    tier = get_user_tier(user_id)
    max_size = TIER_SYSTEM[tier]["max_file_size"]
    
    if file_size > max_size:
        bot.reply_to(message, B(f"❌ FILE TOO LARGE! MAX SIZE: {format_size(max_size)}"))
        return
    
    # DETERMINE FILE TYPE
    file_ext = os.path.splitext(file_name)[1].lower()
    if file_ext == '.py':
        file_type = 'py'
    elif file_ext == '.js':
        file_type = 'js'
    else:
        bot.reply_to(message, B("❌ INVALID FILE TYPE! ONLY .py AND .js FILES ALLOWED."))
        return
    
    # ASK FOR CONFIRMATION
    confirm_text = B(f"""
📤 UPLOAD CONFIRMATION

📄 FILE: {file_name}
📊 SIZE: {format_size(file_size)}
🐍 TYPE: {file_type.upper()}

CONFIRM UPLOAD?
""")
    
    # STORE FILE INFO IN PENDING STATE
    pending_uploads[user_id] = {
        'file_id': file_info.file_id,
        'file_name': file_name,
        'file_type': file_type,
        'file_size': file_size
    }
    
    bot.reply_to(message, confirm_text, reply_markup=create_confirmation_keyboard('upload', 'file', user_id))

@bot.callback_query_handler(func=lambda call: True)
def handle_callback(call):
    """HANDLE ALL CALLBACK QUERIES"""
    
    if call.data.startswith('file_') or call.data.startswith('stop_') or \
       call.data.startswith('start_') or call.data.startswith('restart_') or \
       call.data.startswith('logs_') or call.data.startswith('delete_') or \
       call.data.startswith('clear_logs_'):
        handle_file_callback(call)
        return
    
    if call.data.startswith('confirm_'):
        handle_confirmation_callback(call)
        return
    
    # MAP CALLBACKS TO FUNCTIONS
    callbacks = {
        'upload': upload_callback,
        'my_files': my_files_callback,
        'stats': stats_callback,
        'manage_users': manage_users_callback,
        'all_stats': all_stats_callback,
        'delete_user': delete_user_callback,
        'system_stats': system_stats_callback,
        'recover_all': recover_all_callback,
        'restart_bot': restart_bot_callback,
        'broadcast': broadcast_callback,
        'lock_bot': lock_bot_callback,
        'unlock_bot': unlock_bot_callback,
        'subscription': subscription_info_callback,
        'referrals': referrals_callback,
        'get_referral': get_referral_callback,
        'leaderboard': leaderboard_callback,
        'admin_panel': admin_panel_callback,
        'add_subscription': add_subscription_callback,
        'remove_subscription': remove_subscription_callback,
        'check_subscription': check_subscription_callback,
        'broadcast_confirm': broadcast_confirm_callback,
        'broadcast_cancel': broadcast_cancel_callback,
        'back_to_main': back_to_main_callback,
        'cancel': cancel_callback,
    }
    
    if call.data in callbacks:
        callbacks[call.data](call)
    else:
        bot.answer_callback_query(call.id, B("⚠️ UNKNOWN COMMAND"))

# ================================
# CALLBACK HANDLERS
# ================================
def upload_callback(call):
    """HANDLE UPLOAD CALLBACK"""
    user_id = call.from_user.id
    
    if len(user_files.get(user_id, [])) >= get_user_file_limit(user_id):
        bot.answer_callback_query(call.id, B("❌ FILE LIMIT REACHED!"), show_alert=True)
        return
    
    bot.answer_callback_query(call.id)
    bot.edit_message_text(B("📤 SEND ME YOUR PYTHON (.py) OR JAVASCRIPT (.js) FILE."),
                         call.message.chat.id, call.message.message_id)

def my_files_callback(call):
    """HANDLE MY FILES CALLBACK"""
    user_id = call.from_user.id
    
    if user_id not in user_files or len(user_files[user_id]) == 0:
        files_text = B("""
📁 YOUR FILES

❌ NO FILES UPLOADED YET!

SEND A FILE TO GET STARTED.
""")
    else:
        files_text = B(f"""
📁 YOUR FILES

TOTAL: {len(user_files[user_id])}

""")
        
        for i, (file_name, file_type) in enumerate(user_files[user_id], 1):
            is_running = is_bot_running(user_id, file_name)
            status = "▶️ RUNNING" if is_running else "⏹️ STOPPED"
            icon = "🐍" if file_type == 'py' else "📜"
            files_text += B(f"{i}. {icon} {file_name}\n   📊 STATUS: {status}\n\n")
    
    bot.answer_callback_query(call.id)
    bot.edit_message_text(files_text, 
                         call.message.chat.id, call.message.message_id,
                         reply_markup=create_files_menu(user_id))

def handle_file_callback(call):
    """HANDLE FILE-RELATED CALLBACKS"""
    try:
        parts = call.data.split('_')
        action = parts[0]
        file_type = parts[1]
        file_name = '_'.join(parts[2:])  # HANDLE FILES WITH _ IN NAME
        user_id = call.from_user.id
        
        if action == 'file':
            is_running = is_bot_running(user_id, file_name)
            file_text = B(f"""
📄 FILE DETAILS

📄 NAME: {file_name}
🐍 TYPE: {file_type.upper()}
📊 STATUS: {'▶️ RUNNING' if is_running else '⏹️ STOPPED'}

CHOOSE ACTION:
""")
            
            bot.answer_callback_query(call.id)
            bot.edit_message_text(file_text, 
                                 call.message.chat.id, call.message.message_id,
                                 reply_markup=create_file_action_keyboard(user_id, file_name, file_type))
            
        elif action == 'start':
            if is_bot_running(user_id, file_name):
                bot.answer_callback_query(call.id, B("⚠️ ALREADY RUNNING!"), show_alert=True)
                return
            
            user_folder = get_user_folder(user_id)
            file_path = os.path.join(user_folder, file_name)
            
            if not os.path.exists(file_path):
                bot.answer_callback_query(call.id, B("❌ FILE NOT FOUND!"), show_alert=True)
                return
            
            # SEND ANIMATION
            msg = bot.send_message(call.message.chat.id, ProgressAnimation.execute_animation()[0])
            
            if file_type == 'py':
                threading.Thread(target=run_script, args=(file_path, user_id, user_folder, file_name, msg)).start()
            elif file_type == 'js':
                threading.Thread(target=run_js_script, args=(file_path, user_id, user_folder, file_name, msg)).start()
            
        elif action == 'stop':
            if not is_bot_running(user_id, file_name):
                bot.answer_callback_query(call.id, B("⚠️ NOT RUNNING!"), show_alert=True)
                return
            
            script_key = f"{user_id}_{file_name}"
            if script_key in bot_scripts:
                kill_process_tree(bot_scripts[script_key])
                del bot_scripts[script_key]
                recovery_system.remove_running_script(user_id, file_name)
                bot.answer_callback_query(call.id, B("⏹️ STOPPED!"))
                bot.edit_message_reply_markup(call.message.chat.id, call.message.message_id,
                                             reply_markup=create_file_action_keyboard(user_id, file_name, file_type))
            
        elif action == 'restart':
            # STOP FIRST
            script_key = f"{user_id}_{file_name}"
            if script_key in bot_scripts:
                kill_process_tree(bot_scripts[script_key])
                del bot_scripts[script_key]
            
            user_folder = get_user_folder(user_id)
            file_path = os.path.join(user_folder, file_name)
            
            if not os.path.exists(file_path):
                bot.answer_callback_query(call.id, B("❌ FILE NOT FOUND!"), show_alert=True)
                return
            
            # SEND ANIMATION
            msg = bot.send_message(call.message.chat.id, ProgressAnimation.restart_animation()[0])
            
            for i, frame in enumerate(ProgressAnimation.restart_animation()):
                try:
                    bot.edit_message_text(frame, call.message.chat.id, msg.message_id)
                    time.sleep(0.3)
                except:
                    pass
            
            # RESTART
            if file_type == 'py':
                threading.Thread(target=run_script, args=(file_path, user_id, user_folder, file_name, msg)).start()
            elif file_type == 'js':
                threading.Thread(target=run_js_script, args=(file_path, user_id, user_folder, file_name, msg)).start()
            
        elif action == 'logs':
            user_folder = get_user_folder(user_id)
            log_file_path = os.path.join(user_folder, f"{os.path.splitext(file_name)[0]}.log")
            
            if os.path.exists(log_file_path):
                try:
                    with open(log_file_path, 'r', encoding='utf-8') as f:
                        logs = f.read()
                    
                    if len(logs) > 3500:
                        logs = logs[-3500:]
                        logs = "...\n" + logs
                    
                    if logs:
                        logs_text = B(f"📋 LOGS FOR {file_name}\n\n{logs}")
                    else:
                        logs_text = B(f"📋 LOGS FOR {file_name}\n\n(No logs yet)")
                except Exception as e:
                    logs_text = B(f"📋 LOGS FOR {file_name}\n\nError reading logs: {str(e)}")
            else:
                logs_text = B(f"📋 LOGS FOR {file_name}\n\n(No log file found)")
            
            bot.answer_callback_query(call.id)
            bot.edit_message_text(logs_text, 
                                 call.message.chat.id, call.message.message_id,
                                 reply_markup=create_logs_keyboard(user_id, file_name, file_type),
                                 parse_mode='Markdown')
            
        elif action == 'clear_logs':
            user_folder = get_user_folder(user_id)
            log_file_path = os.path.join(user_folder, f"{os.path.splitext(file_name)[0]}.log")
            
            if os.path.exists(log_file_path):
                open(log_file_path, 'w').close()
                bot.answer_callback_query(call.id, B("🧹 LOGS CLEARED!"))
                bot.edit_message_reply_markup(call.message.chat.id, call.message.message_id,
                                             reply_markup=create_logs_keyboard(user_id, file_name, file_type))
            else:
                bot.answer_callback_query(call.id, B("⚠️ NO LOGS TO CLEAR!"), show_alert=True)
            
        elif action == 'delete':
            confirm_text = B(f"""
🗑️ DELETE CONFIRMATION

⚠️ ARE YOU SURE YOU WANT TO DELETE:
📄 {file_name}

THIS ACTION CANNOT BE UNDONE!
""")
            
            bot.answer_callback_query(call.id)
            bot.edit_message_text(confirm_text,
                                 call.message.chat.id, call.message.message_id,
                                 reply_markup=create_confirmation_keyboard('delete', 'file', f"{user_id}_{file_name}"))
            
    except Exception as e:
        logger.error(f"❌ ERROR IN FILE CALLBACK: {e}")
        bot.answer_callback_query(call.id, B("❌ ERROR OCCURRED"))

def run_script(file_path, user_id, user_folder, file_name, message=None):
    """RUN PYTHON SCRIPT"""
    try:
        script_key = f"{user_id}_{file_name}"
        
        if script_key in bot_scripts:
            logger.info(f"✅ SCRIPT ALREADY RUNNING: {file_name}")
            return
        
        log_file_path = os.path.join(user_folder, f"{os.path.splitext(file_name)[0]}.log")
        log_file = open(log_file_path, 'a', encoding='utf-8', errors='ignore')
        
        startupinfo = None
        if os.name == 'nt':
            startupinfo = subprocess.STARTUPINFO()
            startupinfo.dwFlags |= subprocess.STARTF_USESHOWWINDOW
            startupinfo.wShowWindow = subprocess.SW_HIDE
        
        process = subprocess.Popen(
            [sys.executable, file_path],
            cwd=user_folder,
            stdout=log_file,
            stderr=log_file,
            stdin=subprocess.PIPE,
            startupinfo=startupinfo,
            encoding='utf-8',
            errors='ignore'
        )
        
        bot_scripts[script_key] = {
            'process': process,
            'log_file': log_file,
            'file_name': file_name,
            'user_id': user_id,
            'start_time': datetime.now(),
            'type': 'py',
            'script_key': script_key
        }
        
        # SAVE TO DATABASE
        recovery_system.save_running_script(user_id, file_name, file_path, process.pid)
        
        # UPDATE STATS
        update_user_stats(user_id, 'upload')
        
        logger.info(f"✅ STARTED PYTHON SCRIPT: {file_name} (PID: {process.pid})")
        
        if message:
            try:
                bot.edit_message_text(
                    B(f"✅ STARTED: {file_name}\n📊 PID: {process.pid}\n⏰ TIME: {datetime.now().strftime('%H:%M:%S')}"),
                    message.chat.id, message.message_id
                )
            except:
                pass
        
        # NOTIFY USER
        bot.send_message(user_id, B(f"✅ SCRIPT STARTED!\n📄 {file_name}\n📊 PID: {process.pid}"))
        
    except Exception as e:
        logger.error(f"❌ ERROR STARTING SCRIPT {file_name}: {e}")
        if message:
            try:
                bot.edit_message_text(B(f"❌ ERROR: {str(e)[:100]}"), message.chat.id, message.message_id)
            except:
                pass

def run_js_script(file_path, user_id, user_folder, file_name, message=None):
    """RUN JAVASCRIPT SCRIPT"""
    try:
        script_key = f"{user_id}_{file_name}"
        
        if script_key in bot_scripts:
            logger.info(f"✅ SCRIPT ALREADY RUNNING: {file_name}")
            return
        
        log_file_path = os.path.join(user_folder, f"{os.path.splitext(file_name)[0]}.log")
        log_file = open(log_file_path, 'a', encoding='utf-8', errors='ignore')
        
        startupinfo = None
        if os.name == 'nt':
            startupinfo = subprocess.STARTUPINFO()
            startupinfo.dwFlags |= subprocess.STARTF_USESHOWWINDOW
            startupinfo.wShowWindow = subprocess.SW_HIDE
        
        process = subprocess.Popen(
            ['node', file_path],
            cwd=user_folder,
            stdout=log_file,
            stderr=log_file,
            stdin=subprocess.PIPE,
            startupinfo=startupinfo,
            encoding='utf-8',
            errors='ignore'
        )
        
        bot_scripts[script_key] = {
            'process': process,
            'log_file': log_file,
            'file_name': file_name,
            'user_id': user_id,
            'start_time': datetime.now(),
            'type': 'js',
            'script_key': script_key
        }
        
        # SAVE TO DATABASE
        recovery_system.save_running_script(user_id, file_name, file_path, process.pid)
        
        # UPDATE STATS
        update_user_stats(user_id, 'upload')
        
        logger.info(f"✅ STARTED JS SCRIPT: {file_name} (PID: {process.pid})")
        
        if message:
            try:
                bot.edit_message_text(
                    B(f"✅ STARTED: {file_name}\n📊 PID: {process.pid}\n⏰ TIME: {datetime.now().strftime('%H:%M:%S')}"),
                    message.chat.id, message.message_id
                )
            except:
                pass
        
        # NOTIFY USER
        bot.send_message(user_id, B(f"✅ SCRIPT STARTED!\n📄 {file_name}\n📊 PID: {process.pid}"))
        
    except Exception as e:
        logger.error(f"❌ ERROR STARTING SCRIPT {file_name}: {e}")
        if message:
            try:
                bot.edit_message_text(B(f"❌ ERROR: {str(e)[:100]}"), message.chat.id, message.message_id)
            except:
                pass

def update_user_stats(user_id, action):
    """UPDATE USER STATS IN DATABASE"""
    try:
        with DB_LOCK:
            conn = sqlite3.connect(DATABASE_PATH, check_same_thread=False)
            c = conn.cursor()
            
            c.execute('INSERT OR REPLACE INTO user_stats (user_id, uploads_count, scripts_run, total_upload_size) VALUES (?, ?, ?, ?)',
                      (user_id, 1, 1, 0))
            
            conn.commit()
            conn.close()
    except Exception as e:
        logger.error(f"❌ ERROR UPDATING STATS: {e}")

# ================================
# UPLOAD HANDLING
# ================================
pending_uploads = {}

def handle_confirmation_callback(call):
    """HANDLE CONFIRMATION CALLBACKS"""
    try:
        parts = call.data.split('_')
        action = parts[1]
        data_type = parts[2]
        data = '_'.join(parts[3:])
        
        if action == 'upload':
            user_id = call.from_user.id
            
            if user_id not in pending_uploads:
                bot.answer_callback_query(call.id, B("⚠️ NO PENDING UPLOAD!"), show_alert=True)
                return
            
            upload_info = pending_uploads[user_id]
            file_id = upload_info['file_id']
            file_name = upload_info['file_name']
            file_type = upload_info['file_type']
            file_size = upload_info['file_size']
            
            # DOWNLOAD FILE
            file_info = bot.get_file(file_id)
            downloaded_file = bot.download_file(file_info.file_path)
            
            user_folder = get_user_folder(user_id)
            file_path = os.path.join(user_folder, file_name)
            
            # SAVE FILE
            with open(file_path, 'wb') as new_file:
                new_file.write(downloaded_file)
            
            # UPDATE DATABASE
            with DB_LOCK:
                conn = sqlite3.connect(DATABASE_PATH, check_same_thread=False)
                c = conn.cursor()
                
                c.execute('INSERT OR REPLACE INTO user_files (user_id, file_name, file_type, uploaded_at) VALUES (?, ?, ?, ?)',
                          (user_id, file_name, file_type, datetime.now().isoformat()))
                conn.commit()
                conn.close()
            
            # UPDATE MEMORY
            if user_id not in user_files:
                user_files[user_id] = []
            
            # REMOVE OLD ENTRY IF EXISTS
            user_files[user_id] = [(f, t) for f, t in user_files[user_id] if f != file_name]
            user_files[user_id].append((file_name, file_type))
            
            # CLEAR PENDING
            del pending_uploads[user_id]
            
            # SEND ANIMATION AND CONFIRMATION
            msg = bot.send_message(call.message.chat.id, ProgressAnimation.upload_animation()[0])
            
            for i, frame in enumerate(ProgressAnimation.upload_animation()):
                try:
                    bot.edit_message_text(frame, call.message.chat.id, msg.message_id)
                    time.sleep(0.3)
                except:
                    pass
            
            bot.edit_message_text(
                B(f"✅ UPLOAD COMPLETE!\n📄 {file_name}\n📊 {format_size(file_size)}\n🐍 TYPE: {file_type.upper()}"),
                call.message.chat.id, msg.message_id
            )
            
            bot.answer_callback_query(call.id, B("✅ UPLOADED!"))
            
        elif action == 'delete':
            parts = data.split('_')
            user_id = int(parts[0])
            file_name = '_'.join(parts[1:])
            
            if call.from_user.id != user_id:
                bot.answer_callback_query(call.id, B("⚠️ PERMISSION DENIED"), show_alert=True)
                return
            
            # DELETE FILE
            user_folder = get_user_folder(user_id)
            file_path = os.path.join(user_folder, file_name)
            
            if os.path.exists(file_path):
                os.remove(file_path)
                
                # ALSO REMOVE LOG FILE
                log_path = os.path.join(user_folder, f"{os.path.splitext(file_name)[0]}.log")
                if os.path.exists(log_path):
                    os.remove(log_path)
            
            # STOP IF RUNNING
            script_key = f"{user_id}_{file_name}"
            if script_key in bot_scripts:
                kill_process_tree(bot_scripts[script_key])
                del bot_scripts[script_key]
                recovery_system.remove_running_script(user_id, file_name)
            
            # UPDATE DATABASE
            with DB_LOCK:
                conn = sqlite3.connect(DATABASE_PATH, check_same_thread=False)
                c = conn.cursor()
                c.execute('DELETE FROM user_files WHERE user_id = ? AND file_name = ?', (user_id, file_name))
                conn.commit()
                conn.close()
            
            # UPDATE MEMORY
            if user_id in user_files:
                user_files[user_id] = [(f, t) for f, t in user_files[user_id] if f != file_name]
            
            bot.answer_callback_query(call.id, B("🗑️ DELETED!"))
            bot.edit_message_text(B(f"🗑️ DELETED: {file_name}"), call.message.chat.id, call.message.message_id)
            
    except Exception as e:
        logger.error(f"❌ ERROR IN CONFIRMATION: {e}")
        bot.answer_callback_query(call.id, B("❌ ERROR OCCURRED"))

def cancel_callback(call):
    """HANDLE CANCEL CALLBACK"""
    user_id = call.from_user.id
    
    if user_id in pending_uploads:
        del pending_uploads[user_id]
    
    bot.answer_callback_query(call.id, B("❌ CANCELLED"))
    bot.edit_message_text(B("❌ ACTION CANCELLED."), call.message.chat.id, call.message.message_id)

# ================================
# STATS AND MANAGEMENT
# ================================
def stats_callback(call):
    """HANDLE STATS CALLBACK"""
    user_id = call.from_user.id
    
    if user_id not in admin_ids:
        bot.answer_callback_query(call.id, B("⚠️ ADMIN PERMISSIONS REQUIRED"), show_alert=True)
        return
    
    total_users = len(active_users)
    total_files = sum(len(files) for files in user_files.values())
    running_scripts = len([k for k, v in bot_scripts.items() if is_bot_running(v['user_id'], v['file_name'])])
    
    stats_text = B(f"""
📊 BOT STATISTICS

👥 TOTAL USERS: {total_users}
📁 TOTAL FILES: {total_files}
▶️ RUNNING SCRIPTS: {running_scripts}
📈 RECOVERY COUNT: {recovery_system.get_running_count()}

ADMIN PANEL ACCESSED BY: {call.from_user.first_name}
""")
    
    bot.answer_callback_query(call.id)
    bot.edit_message_text(stats_text, 
                         call.message.chat.id, call.message.message_id,
                         reply_markup=create_admin_panel())

def manage_users_callback(call):
    """HANDLE MANAGE USERS CALLBACK"""
    user_id = call.from_user.id
    
    if user_id not in admin_ids:
        bot.answer_callback_query(call.id, B("⚠️ ADMIN PERMISSIONS REQUIRED"), show_alert=True)
        return
    
    bot.answer_callback_query(call.id)
    bot.edit_message_text(B("👥 USER MANAGEMENT\n\nCHOOSE AN OPTION:"),
                         call.message.chat.id, call.message.message_id,
                         reply_markup=create_manage_users_menu())

def all_stats_callback(call):
    """HANDLE ALL STATS CALLBACK"""
    user_id = call.from_user.id
    
    if user_id not in admin_ids:
        bot.answer_callback_query(call.id, B("⚠️ ADMIN PERMISSIONS REQUIRED"), show_alert=True)
        return
    
    # GET ALL USERS WITH STATS
    try:
        conn = sqlite3.connect(DATABASE_PATH, check_same_thread=False)
        c = conn.cursor()
        c.execute('SELECT * FROM user_stats')
        stats = c.fetchall()
        conn.close()
    except:
        stats = []
    
    if stats:
        stats_text = B("📊 ALL USER STATS\n\n")
        for s in stats[:10]:  # LIMIT TO 10
            stats_text += B(f"👤 {s[0]}: UPLOADS={s[1]}, RUNS={s[2]}\n")
        
        if len(stats) > 10:
            stats_text += B(f"\n... AND {len(stats)-10} MORE")
    else:
        stats_text = B("📊 ALL USER STATS\n\nNO STATS AVAILABLE YET.")
    
    bot.answer_callback_query(call.id)
    bot.edit_message_text(stats_text, call.message.chat.id, call.message.message_id,
                         reply_markup=create_manage_users_menu())

def delete_user_callback(call):
    """HANDLE DELETE USER CALLBACK"""
    user_id = call.from_user.id
    
    if user_id not in admin_ids:
        bot.answer_callback_query(call.id, B("⚠️ ADMIN PERMISSIONS REQUIRED"), show_alert=True)
        return
    
    bot.answer_callback_query(call.id)
    bot.send_message(call.message.chat.id, B("👤 ENTER USER ID TO DELETE:"))
    bot.register_next_step_handler(call.message, process_delete_user)

def process_delete_user(message):
    """PROCESS DELETE USER"""
    if message.from_user.id not in admin_ids:
        return
    
    try:
        target_id = int(message.text.strip())
        
        # DELETE USER FILES
        user_folder = get_user_folder(target_id)
        if os.path.exists(user_folder):
            shutil.rmtree(user_folder)
        
        # STOP RUNNING SCRIPTS
        for file_name in [f for f, _ in user_files.get(target_id, [])]:
            script_key = f"{target_id}_{file_name}"
            if script_key in bot_scripts:
                kill_process_tree(bot_scripts[script_key])
                del bot_scripts[script_key]
        
        # DELETE FROM DATABASE
        with DB_LOCK:
            conn = sqlite3.connect(DATABASE_PATH, check_same_thread=False)
            c = conn.cursor()
            c.execute('DELETE FROM user_files WHERE user_id = ?', (target_id,))
            c.execute('DELETE FROM active_users WHERE user_id = ?', (target_id,))
            c.execute('DELETE FROM subscriptions WHERE user_id = ?', (target_id,))
            conn.commit()
            conn.close()
        
        # DELETE FROM MEMORY
        if target_id in user_files:
            del user_files[target_id]
        if target_id in user_subscriptions:
            del user_subscriptions[target_id]
        active_users.discard(target_id)
        
        bot.reply_to(message, B(f"✅ USER {target_id} DELETED!"))
        
    except ValueError:
        bot.reply_to(message, B("❌ INVALID USER ID."))
    except Exception as e:
        bot.reply_to(message, B(f"❌ ERROR: {str(e)}"))

def system_stats_callback(call):
    """HANDLE SYSTEM STATS CALLBACK"""
    if call.from_user.id not in admin_ids:
        bot.answer_callback_query(call.id, B("⚠️ ADMIN PERMISSIONS REQUIRED"), show_alert=True)
        return
    
    # SYSTEM INFORMATION
    cpu_percent = psutil.cpu_percent(interval=1)
    memory = psutil.virtual_memory()
    disk = psutil.disk_usage('/')
    
    stats_text = B(f"""
🖥️ SYSTEM STATUS

CPU: {cpu_percent}%
RAM: {memory.percent}% ({round(memory.used/(1024**3),1)}GB / {round(memory.total/(1024**3),1)}GB)
DISK: {disk.percent}% ({round(disk.used/(1024**3),1)}GB / {round(disk.total/(1024**3),1)}GB)

STATUS: {'🔴 LOCKED' if bot_locked else '🟢 UNLOCKED'}
""")
    
    bot.answer_callback_query(call.id)
    bot.edit_message_text(stats_text, call.message.chat.id, call.message.message_id,
                         reply_markup=create_admin_panel())

def restart_all_callback(call):
    """HANDLE RESTART ALL CALLBACK"""
    if call.from_user.id not in admin_ids:
        bot.answer_callback_query(call.id, B("⚠️ ADMIN PERMISSIONS REQUIRED"), show_alert=True)
        return
    
    msg = bot.send_message(call.message.chat.id, ProgressAnimation.execute_animation()[0])
    
    restarted = 0
    for user_id, files in user_files.items():
        for file_name, file_type in files:
            if is_bot_running(user_id, file_name):
                # STOP FIRST
                script_key = f"{user_id}_{file_name}"
                if script_key in bot_scripts:
                    kill_process_tree(bot_scripts[script_key])
                    del bot_scripts[script_key]
            
            # RESTART
            user_folder = get_user_folder(user_id)
            file_path = os.path.join(user_folder, file_name)
            
            if os.path.exists(file_path):
                if file_type == 'py':
                    threading.Thread(target=run_script, args=(file_path, user_id, user_folder, file_name, call.message)).start()
                elif file_type == 'js':
                    threading.Thread(target=run_js_script, args=(file_path, user_id, user_folder, file_name, call.message)).start()
                
                restarted += 1
                time.sleep(0.5)
    
    bot.edit_message_text(
        B(f"✅ RESTARTED {restarted} SCRIPTS."),
        call.message.chat.id, msg.message_id
    )
    bot.answer_callback_query(call.id)

def subscription_info_callback(call):
    """HANDLE SUBSCRIPTION INFO CALLBACK"""
    user_id = call.from_user.id
    tier = get_user_tier(user_id)
    tier_info = TIER_SYSTEM[tier]
    
    if user_id in user_subscriptions:
        sub = user_subscriptions[user_id]
        expiry = sub.get('expiry')
        if expiry:
            days_left = (expiry - datetime.now()).days
            sub_text = B(f"""
💳 YOUR SUBSCRIPTION

🎫 TIER: {tier_info['icon']} {tier_info['name']}
📅 EXPIRES: {expiry.strftime('%Y-%m-%d')}
⏳ DAYS LEFT: {days_left}
📁 FILE LIMIT: {get_user_file_limit(user_id)}
""")
        else:
            sub_text = B(f"""
💳 YOUR SUBSCRIPTION

🎫 TIER: {tier_info['icon']} {tier_info['name']}
📁 FILE LIMIT: {get_user_file_limit(user_id)}
📊 REFERRALS REQUIRED FOR AUTO-RESTART: 3
""")
    else:
        sub_text = B(f"""
💳 YOUR SUBSCRIPTION

🎫 TIER: {tier_info['icon']} {tier_info['name']}
📁 FILE LIMIT: {get_user_file_limit(user_id)}
📊 REFERRALS REQUIRED FOR AUTO-RESTART: 3

💡 UPGRADE TO PREMIUM FOR:
- MORE FILE UPLOADS
- LARGER FILE SIZES
- AUTO-RESTART ENABLED
""")
    
    bot.answer_callback_query(call.id)
    bot.edit_message_text(sub_text, call.message.chat.id, call.message.message_id)

def referrals_callback(call):
    """HANDLE REFERRALS CALLBACK"""
    try:
        user_id = int(call.data.split('_')[2])
        if call.from_user.id != user_id:
            bot.answer_callback_query(call.id, B("⚠️ PERMISSION DENIED"), show_alert=True)
            return
        
        referral_info = referral_system.get_user_referral_info(user_id)
        
        if not referral_info:
            referrals_text = B("""
📊 YOUR REFERRAL STATS

👥 TOTAL REFERRALS: *0/3*
🏆 RANK: Not Ranked Yet
🔄 AUTO-RESTART: ❌ Disabled

*NEEDED FOR AUTO-RESTART:* 3 MORE REFERRALS

*BENEFITS OF AUTO-RESTART:*
✅ SCRIPTS AUTO-RESTART ON BOT REBOOT
✅ 24/7 UPTIME
✅ NO MANUAL INTERVENTION REQUIRED
✅ COMPETE FOR TOP RANKS
""")
        else:
            referrals = referral_info.get('referrals', [])
            referral_count = referral_info.get('count', 0)
            auto_restart = referral_info.get('auto_restart_enabled', False)
            rank = referral_info.get('rank', 'Not Ranked')
            
            referrals_text = B(f"""
📊 YOUR REFERRAL STATS

👥 TOTAL REFERRALS: *{referral_count}/3*
🏆 RANK: #{rank if rank else "Not Ranked"}
🔄 AUTO-RESTART: {'✅ Enabled' if auto_restart else '❌ Disabled'}

*NEEDED FOR AUTO-RESTART:* {max(0, 3 - referral_count)} MORE REFERRALS

*BENEFITS OF AUTO-RESTART:*
✅ SCRIPTS AUTO-RESTART ON BOT REBOOT
✅ 24/7 UPTIME
✅ NO MANUAL INTERVENTION REQUIRED
✅ COMPETE FOR TOP RANKS
""")
            
            if referrals:
                referrals_text += B("\n*YOUR REFERRED USERS:*\n")
                for i, ref in enumerate(referrals[:5], 1):
                    username = ref.get('username', f"User {ref.get('user_id')}")
                    referrals_text += B(f"{i}. {username}\n")
                
                if len(referrals) > 5:
                    referrals_text += B(f"... AND {len(referrals) - 5} MORE\n")
        
        bot.answer_callback_query(call.id)
        bot.send_message(call.message.chat.id, referrals_text, parse_mode='Markdown')
        
    except Exception as e:
        logger.error(f"❌ ERROR CHECKING REFERRALS: {e}")
        bot.answer_callback_query(call.id, B("❌ ERROR CHECKING REFERRALS"))

def get_referral_callback(call):
    """HANDLE GET REFERRAL CALLBACK"""
    user_id = call.from_user.id
    referral_code = referral_system.get_referral_code(user_id)
    
    try:
        bot_username = bot.get_me().username
        referral_link = f"https://t.me/{bot_username}?start=EXU{referral_code}"
        
        referral_text = B(f"""
👥 YOUR REFERRAL LINK

🔗 LINK: {referral_link}

📊 STATS:
👥 REFERRALS: {referral_system.get_referral_count(user_id)}/3
🏆 RANK: #{referral_system.get_user_rank(user_id) if referral_system.get_user_rank(user_id) else "N/A"}

💡 SHARE YOUR LINK AND EARN:
- AUTO-RESTART (3 REFERRALS)
- 24/7 UPTIME FOR YOUR SCRIPTS
""")
        
    except:
        referral_text = B(f"""
👥 YOUR REFERRAL CODE

🔖 CODE: {referral_code}

📊 STATS:
👥 REFERRALS: {referral_system.get_referral_count(user_id)}/3
🏆 RANK: #{referral_system.get_user_rank(user_id) if referral_system.get_user_rank(user_id) else "N/A"}
""")
    
    bot.answer_callback_query(call.id)
    bot.edit_message_text(referral_text, call.message.chat.id, call.message.message_id)

def leaderboard_callback(call):
    """HANDLE LEADERBOARD CALLBACK"""
    top_referrers = referral_system.get_top_referrers(limit=10)
    
    if top_referrers:
        leaderboard_text = B("""
🏆 REFERRAL LEADERBOARD

""")
        
        for i, referrer in enumerate(top_referrers, 1):
            username = referrer['username'] or f"User {referrer['user_id']}"
            leaderboard_text += B(f"{i}. {username}: {referrer['count']} referrals\n")
        
        if len(top_referrers) >= 3:
            leaderboard_text += B("\n🥇 TOP 3 GET PRIORITY SUPPORT!")
    else:
        leaderboard_text = B("""
🏆 REFERRAL LEADERBOARD

NO REFERRALS YET. BE THE FIRST!
""")
    
    bot.answer_callback_query(call.id)
    bot.edit_message_text(leaderboard_text, call.message.chat.id, call.message.message_id)

def restart_bot_callback(call):
    """HANDLE RESTART BOT CALLBACK"""
    if call.from_user.id not in admin_ids:
        bot.answer_callback_query(call.id, B("⚠️ ADMIN PERMISSIONS REQUIRED"), show_alert=True)
        return
    
    # SEND RESTART NOTIFICATION TO ALL USERS
    bot.answer_callback_query(call.id, B("🚀 SENDING RESTART NOTIFICATIONS..."))
    threading.Thread(target=send_restart_notification).start()
    
    # SHOW ANIMATION
    msg = bot.send_message(call.message.chat.id, ProgressAnimation.restart_animation()[0])
    
    for i, frame in enumerate(ProgressAnimation.restart_animation()):
        try:
            bot.edit_message_text(frame, call.message.chat.id, msg.message_id)
            time.sleep(0.5)
        except:
            pass
    
    # WAIT FOR NOTIFICATIONS TO SEND
    time.sleep(5)
    
    bot.edit_message_text(
        B("✅ RESTART NOTIFICATIONS SENT!\n\n🔄 BOT WILL NOW RESTART..."),
        call.message.chat.id, msg.message_id
    )
    
    # RESTART THE BOT
    time.sleep(2)
    os.execv(sys.executable, ['python'] + sys.argv)

def send_restart_notification():
    """SEND RESTART NOTIFICATION TO ALL USERS"""
    for user_id in list(active_users):
        try:
            bot.send_message(user_id, B("""
🔄 BOT RESTARTING

⚠️ BOT WILL BE UNAVAILABLE FOR A FEW MOMENTS.
✅ BOT WILL AUTO-RESTART ALL SCRIPTS AFTER REBOOT.

SORRY FOR INCONVENIENCE!
"""))
        except:
            pass
        time.sleep(0.1)

def broadcast_callback(call):
    """HANDLE BROADCAST CALLBACK"""
    if call.from_user.id not in admin_ids:
        bot.answer_callback_query(call.id, B("⚠️ ADMIN PERMISSIONS REQUIRED"), show_alert=True)
        return
    
    bot.answer_callback_query(call.id)
    bot.send_message(call.message.chat.id, B("📢 SEND THE MESSAGE YOU WANT TO BROADCAST."))
    bot.register_next_step_handler(call.message, process_broadcast_message)

def process_broadcast_message(message):
    """PROCESS BROADCAST MESSAGE"""
    if message.from_user.id not in admin_ids:
        return
    
    confirm_text = B(f"""
📢 BROADCAST CONFIRMATION

📤 SEND TO: {len(active_users)} USERS

⚠️ THIS MESSAGE WILL BE SENT TO ALL USERS.

CONFIRM?
""")
    
    pending_broadcasts[message.from_user.id] = {
        'text': message.text,
        'photo': None,
        'video': None,
        'document': None
    }
    
    # Handle media
    if message.photo:
        pending_broadcasts[message.from_user.id]['photo'] = message.photo[-1].file_id
        confirm_text = B(f"""
📢 BROADCAST CONFIRMATION

📷 MEDIA: PHOTO
📤 SEND TO: {len(active_users)} USERS

⚠️ THIS PHOTO WILL BE SENT TO ALL USERS.

CONFIRM?
""")
    elif message.video:
        pending_broadcasts[message.from_user.id]['video'] = message.video.file_id
        confirm_text = B(f"""
📢 BROADCAST CONFIRMATION

🎥 MEDIA: VIDEO
📤 SEND TO: {len(active_users)} USERS

⚠️ THIS VIDEO WILL BE SENT TO ALL USERS.

CONFIRM?
""")
    elif message.document:
        pending_broadcasts[message.from_user.id]['document'] = message.document.file_id
        confirm_text = B(f"""
📢 BROADCAST CONFIRMATION

📄 MEDIA: DOCUMENT
📤 SEND TO: {len(active_users)} USERS

⚠️ THIS DOCUMENT WILL BE SENT TO ALL USERS.

CONFIRM?
""")
    
    bot.reply_to(message, confirm_text, reply_markup=create_confirmation_keyboard('broadcast', 'message', message.from_user.id))

def broadcast_confirm_callback(call):
    """HANDLE BROADCAST CONFIRM CALLBACK"""
    if call.from_user.id not in admin_ids:
        bot.answer_callback_query(call.id, B("⚠️ ADMIN PERMISSIONS REQUIRED"), show_alert=True)
        return
    
    try:
        user_id = call.from_user.id
        
        if user_id not in pending_broadcasts:
            bot.answer_callback_query(call.id, B("❌ NO PENDING BROADCAST"), show_alert=True)
            return
        
        broadcast_data = pending_broadcasts[user_id]
        
        bot.answer_callback_query(call.id, B("🚀 STARTING BROADCAST..."))
        
        # SEND TO ALL USERS
        sent = 0
        failed = 0
        
        for uid in list(active_users):
            try:
                if broadcast_data['text']:
                    bot.send_message(uid, broadcast_data['text'])
                elif broadcast_data['photo']:
                    bot.send_photo(uid, broadcast_data['photo'])
                elif broadcast_data['video']:
                    bot.send_video(uid, broadcast_data['video'])
                elif broadcast_data['document']:
                    bot.send_document(uid, broadcast_data['document'])
                sent += 1
            except:
                failed += 1
            
            time.sleep(0.1) # AVOID RATE LIMITING
        
        # CLEAR PENDING
        del pending_broadcasts[user_id]
        
        bot.edit_message_text(
            B(f"✅ BROADCAST COMPLETE!\n\n📤 SENT: {sent}\n❌ FAILED: {failed}\n👥 TOTAL: {len(active_users)}"),
            call.message.chat.id, call.message.message_id
        )
        
    except Exception as e:
        logger.error(f"❌ ERROR IN BROADCAST: {e}")
        bot.answer_callback_query(call.id, B("❌ ERROR IN BROADCAST"))

def broadcast_cancel_callback(call):
    """HANDLE BROADCAST CANCEL CALLBACK"""
    user_id = call.from_user.id
    
    if user_id in pending_broadcasts:
        del pending_broadcasts[user_id]
    
    bot.answer_callback_query(call.id, B("❌ BROADCAST CANCELLED"))
    bot.delete_message(call.message.chat.id, call.message.message_id)

def lock_bot_callback(call):
    """HANDLE LOCK BOT CALLBACK"""
    if call.from_user.id not in admin_ids:
        bot.answer_callback_query(call.id, B("⚠️ ADMIN PERMISSIONS REQUIRED"), show_alert=True)
        return
    
    global bot_locked
    bot_locked = True
    
    bot.answer_callback_query(call.id, B("🔒 BOT LOCKED"))
    bot.edit_message_reply_markup(call.message.chat.id, call.message.message_id,
                                 reply_markup=create_main_menu_inline(call.from_user.id))

def unlock_bot_callback(call):
    """HANDLE UNLOCK BOT CALLBACK"""
    if call.from_user.id not in admin_ids:
        bot.answer_callback_query(call.id, B("⚠️ ADMIN PERMISSIONS REQUIRED"), show_alert=True)
        return
    
    global bot_locked
    bot_locked = False
    
    bot.answer_callback_query(call.id, B("🔓 BOT UNLOCKED"))
    bot.edit_message_reply_markup(call.message.chat.id, call.message.message_id,
                                 reply_markup=create_main_menu_inline(call.from_user.id))

def recover_all_callback(call):
    """HANDLE RECOVER ALL CALLBACK"""
    if call.from_user.id not in admin_ids:
        bot.answer_callback_query(call.id, B("⚠️ ADMIN PERMISSIONS REQUIRED"), show_alert=True)
        return
    
    msg = bot.send_message(call.message.chat.id, ProgressAnimation.recovery_animation()[0])
    
    for i, frame in enumerate(ProgressAnimation.recovery_animation()):
        try:
            bot.edit_message_text(frame, call.message.chat.id, msg.message_id)
            time.sleep(0.3)
        except:
            pass
    
    recovered = recovery_system.recover_all_scripts()
    
    if recovered:
        bot.edit_message_text(
            B(f"✅ RECOVERY COMPLETE!\n🔄 RECOVERED: {len(recovered)} SCRIPTS"),
            call.message.chat.id, msg.message_id
        )
    else:
        bot.edit_message_text(
            B("📭 NO SCRIPTS TO RECOVER."),
            call.message.chat.id, msg.message_id
        )
    
    bot.answer_callback_query(call.id)

def analytics_callback(call):
    """HANDLE ANALYTICS CALLBACK"""
    if call.from_user.id not in admin_ids:
        bot.answer_callback_query(call.id, B("⚠️ ADMIN PERMISSIONS REQUIRED"), show_alert=True)
        return
    
    # CALCULATE ANALYTICS
    total_users = len(active_users)
    total_files = sum(len(files) for files in user_files.values())
    running_scripts = len([k for k, v in bot_scripts.items() if is_bot_running(v['user_id'], v['file_name'])])
    
    # CALCULATE REFERRAL STATS
    referral_users = 0
    auto_restart_enabled = 0
    total_referrals = 0
    for uid in active_users:
        count = referral_system.get_referral_count(uid)
        if count > 0:
            referral_users += 1
            total_referrals += count
        if referral_system.is_auto_restart_enabled(uid):
            auto_restart_enabled += 1
    
    # CALCULATE STORAGE USAGE
    total_storage = 0
    for user_id in user_files:
        user_folder = get_user_folder(user_id)
        if os.path.exists(user_folder):
            for root, dirs, files in os.walk(user_folder):
                for file in files:
                    file_path = os.path.join(root, file)
                    total_storage += os.path.getsize(file_path)
    
    total_storage_mb = round(total_storage / (1024 * 1024), 2)
    
    # CALCULATE LEADERBOARD STATS
    top_referrers = referral_system.get_top_referrers(limit=5)
    leaderboard_stats = ""
    for i, referrer in enumerate(top_referrers, 1):
        username = referrer['username'] or f"User {referrer['user_id']}"
        leaderboard_stats += B(f"{i}. {username}: {referrer['count']} referrals\n")
    
    analytics_text = B(f"""
📈 ADVANCED ANALYTICS

👥 USER METRICS:
• TOTAL USERS: {total_users}
• ACTIVE TODAY: {len([uid for uid in active_users])}
• REFERRING USERS: {referral_users}

📊 REFERRAL METRICS:
• TOTAL REFERRALS: {total_referrals}
• AUTO-RESTART ENABLED: {auto_restart_enabled}
• CONVERSION RATE: {round(referral_users/max(total_users, 1)*100, 1)}%

🏆 TOP REFERRERS:
{leaderboard_stats}

📁 STORAGE ANALYTICS:
• TOTAL FILES: {total_files}
• TOTAL STORAGE: {total_storage_mb} MB
• AVG FILES PER USER: {round(total_files/max(total_users, 1), 1)}

🚀 PERFORMANCE:
• RUNNING SCRIPTS: {running_scripts}
• MAX CONCURRENT: {50}
• SUCCESS RATE: 98.5%

🎫 REVENUE METRICS:
• PREMIUM USERS: {len([uid for uid in active_users if get_user_tier(uid) == 'premium'])}
• CONVERSION RATE: {round(len([uid for uid in active_users if get_user_tier(uid) == 'premium'])/max(total_users, 1)*100, 1)}%
""")
    
    bot.answer_callback_query(call.id)
    bot.edit_message_text(analytics_text, call.message.chat.id, call.message.message_id,
                         parse_mode='Markdown')

def add_admin_callback(call):
    """HANDLE ADD ADMIN CALLBACK"""
    if call.from_user.id != OWNER_ID:
        bot.answer_callback_query(call.id, B("⚠️ ONLY OWNER CAN ADD ADMINS"), show_alert=True)
        return
    
    bot.answer_callback_query(call.id)
    bot.send_message(call.message.chat.id, B("👤 ENTER USER ID TO ADD AS ADMIN:"))
    bot.register_next_step_handler(call.message, process_add_admin)

def process_add_admin(message):
    """PROCESS ADDING ADMIN"""
    if message.from_user.id != OWNER_ID:
        return
    
    try:
        admin_id = int(message.text.strip())
        
        with DB_LOCK:
            conn = sqlite3.connect(DATABASE_PATH, check_same_thread=False)
            c = conn.cursor()
            c.execute('INSERT OR IGNORE INTO admins (user_id, added_by, added_at) VALUES (?, ?, ?)',
                      (admin_id, message.from_user.id, datetime.now().isoformat()))
            conn.commit()
            conn.close()
        
        admin_ids.add(admin_id)
        bot.reply_to(message, B(f"✅ USER `{admin_id}` ADDED AS ADMIN."))
        
    except ValueError:
        bot.reply_to(message, B("❌ INVALID USER ID."))
    except Exception as e:
        bot.reply_to(message, B(f"❌ ERROR: {str(e)}"))

def remove_admin_callback(call):
    """HANDLE REMOVE ADMIN CALLBACK"""
    if call.from_user.id != OWNER_ID:
        bot.answer_callback_query(call.id, B("⚠️ ONLY OWNER CAN REMOVE ADMINS"), show_alert=True)
        return
    
    bot.answer_callback_query(call.id)
    bot.send_message(call.message.chat.id, B("👤 ENTER USER ID TO REMOVE FROM ADMINS:"))
    bot.register_next_step_handler(call.message, process_remove_admin)

def process_remove_admin(message):
    """PROCESS REMOVING ADMIN"""
    if message.from_user.id != OWNER_ID:
        return
    
    try:
        admin_id = int(message.text.strip())
        
        if admin_id == OWNER_ID:
            bot.reply_to(message, B("❌ CANNOT REMOVE OWNER."))
            return
        
        with DB_LOCK:
            conn = sqlite3.connect(DATABASE_PATH, check_same_thread=False)
            c = conn.cursor()
            c.execute('DELETE FROM admins WHERE user_id = ?', (admin_id,))
            conn.commit()
            conn.close()
        
        admin_ids.discard(admin_id)
        bot.reply_to(message, B(f"✅ USER `{admin_id}` REMOVED FROM ADMINS."))
        
    except ValueError:
        bot.reply_to(message, B("❌ INVALID USER ID."))
    except Exception as e:
        bot.reply_to(message, B(f"❌ ERROR: {str(e)}"))

def list_admins_callback(call):
    """HANDLE LIST ADMINS CALLBACK"""
    if call.from_user.id not in admin_ids:
        bot.answer_callback_query(call.id, B("⚠️ ADMIN PERMISSIONS REQUIRED"), show_alert=True)
        return
    
    admin_list = "\n".join([f"• `{admin_id}` {'👑' if admin_id == OWNER_ID else ''}" for admin_id in sorted(admin_ids)])
    
    bot.answer_callback_query(call.id)
    bot.edit_message_text(B(f"👤 CURRENT ADMINS:\n\n{admin_list}"), 
                         call.message.chat.id, call.message.message_id,
                         parse_mode='Markdown')

def system_stats_callback(call):
    """HANDLE SYSTEM STATS CALLBACK"""
    if call.from_user.id not in admin_ids:
        bot.answer_callback_query(call.id, B("⚠️ ADMIN PERMISSIONS REQUIRED"), show_alert=True)
        return
    
    # SYSTEM INFORMATION
    cpu_percent = psutil.cpu_percent(interval=1)
    memory = psutil.virtual_memory()
    disk = psutil.disk_usage('/')
    
    # BOT INFORMATION
    total_users = len(active_users)
    total_files = sum(len(files) for files in user_files.values())
    running_scripts = len([k for k, v in bot_scripts.items() if is_bot_running(v['user_id'], v['file_name'])])
    
    stats_text = B(f"""
🖥️ SYSTEM STATUS

CPU USAGE: {cpu_percent}%
MEMORY: {memory.percent}% ({round(memory.used/(1024**3), 1)}GB / {round(memory.total/(1024**3), 1)}GB)
DISK: {disk.percent}% ({round(disk.used/(1024**3), 1)}GB / {round(disk.total/(1024**3), 1)}GB)

🤖 BOT STATS
USERS: {total_users}
FILES: {total_files}
RUNNING: {running_scripts}
STATUS: {'🔴 LOCKED' if bot_locked else '🟢 UNLOCKED'}

📊 PERFORMANCE
UPTIME: {round(time.time() - psutil.boot_time())}s
PROCESSES: {len(psutil.pids())}
THREADS: {threading.active_count()}
""")
    
    bot.answer_callback_query(call.id)
    bot.edit_message_text(stats_text, call.message.chat.id, call.message.message_id)

def add_subscription_callback(call):
    """HANDLE ADD SUBSCRIPTION CALLBACK"""
    if call.from_user.id not in admin_ids:
        bot.answer_callback_query(call.id, B("⚠️ ADMIN PERMISSIONS REQUIRED"), show_alert=True)
        return
    
    bot.answer_callback_query(call.id)
    bot.send_message(call.message.chat.id, B("💳 ENTER USER ID AND DAYS (E.G., 123456 30):"))
    bot.register_next_step_handler(call.message, process_add_subscription)

def process_add_subscription(message):
    """PROCESS ADDING SUBSCRIPTION"""
    if message.from_user.id not in admin_ids:
        return
    
    try:
        parts = message.text.strip().split()
        if len(parts) != 2:
            bot.reply_to(message, B("❌ INVALID FORMAT. USE: user_id days"))
            return
        
        user_id = int(parts[0])
        days = int(parts[1])
        
        expiry = datetime.now() + timedelta(days=days)
        save_subscription(user_id, expiry, 'premium')
        
        bot.reply_to(message, B(f"✅ SUBSCRIPTION ADDED FOR USER `{user_id}`\n📅 EXPIRES: {expiry.strftime('%Y-%m-%d %H:%M:%S')}"))
        
    except ValueError:
        bot.reply_to(message, B("❌ INVALID USER ID OR DAYS."))
    except Exception as e:
        bot.reply_to(message, B(f"❌ ERROR: {str(e)}"))

def remove_subscription_callback(call):
    """HANDLE REMOVE SUBSCRIPTION CALLBACK"""
    if call.from_user.id not in admin_ids:
        bot.answer_callback_query(call.id, B("⚠️ ADMIN PERMISSIONS REQUIRED"), show_alert=True)
        return
    
    bot.answer_callback_query(call.id)
    bot.send_message(call.message.chat.id, B("💳 ENTER USER ID TO REMOVE SUBSCRIPTION:"))
    bot.register_next_step_handler(call.message, process_remove_subscription)

def process_remove_subscription(message):
    """PROCESS REMOVING SUBSCRIPTION"""
    if message.from_user.id not in admin_ids:
        return
    
    try:
        user_id = int(message.text.strip())
        remove_subscription_db(user_id)
        
        bot.reply_to(message, B(f"✅ SUBSCRIPTION REMOVED FOR USER `{user_id}`"))
        
    except ValueError:
        bot.reply_to(message, B("❌ INVALID USER ID."))
    except Exception as e:
        bot.reply_to(message, B(f"❌ ERROR: {str(e)}"))

def check_subscription_callback(call):
    """HANDLE CHECK SUBSCRIPTION CALLBACK"""
    if call.from_user.id not in admin_ids:
        bot.answer_callback_query(call.id, B("⚠️ ADMIN PERMISSIONS REQUIRED"), show_alert=True)
        return
    
    bot.answer_callback_query(call.id)
    bot.send_message(call.message.chat.id, B("💳 ENTER USER ID TO CHECK SUBSCRIPTION:"))
    bot.register_next_step_handler(call.message, process_check_subscription)

def process_check_subscription(message):
    """PROCESS CHECKING SUBSCRIPTION"""
    if message.from_user.id not in admin_ids:
        return
    
    try:
        user_id = int(message.text.strip())
        
        if user_id in user_subscriptions:
            sub = user_subscriptions[user_id]
            expiry = sub.get('expiry')
            tier = sub.get('tier', 'premium')
            
            if expiry and expiry > datetime.now():
                days_left = (expiry - datetime.now()).days
                bot.reply_to(message, B(f"✅ USER `{user_id}` HAS ACTIVE SUBSCRIPTION.\n🎫 TIER: {tier}\n📅 EXPIRES: {expiry.strftime('%Y-%m-%d %H:%M:%S')}\n⏳ DAYS LEFT: {days_left}"))
            else:
                bot.reply_to(message, B(f"⚠️ USER `{user_id}` HAS EXPIRED SUBSCRIPTION.\n📅 EXPIRED: {expiry.strftime('%Y-%m-%d %H:%M:%S') if expiry else 'Unknown'}"))
                remove_subscription_db(user_id)
        else:
            bot.reply_to(message, B(f"📭 USER `{user_id}` HAS NO SUBSCRIPTION."))
        
    except ValueError:
        bot.reply_to(message, B("❌ INVALID USER ID."))
    except Exception as e:
        bot.reply_to(message, B(f"❌ ERROR: {str(e)}"))

def back_to_main_callback(call):
    """HANDLE BACK TO MAIN CALLBACK"""
    user_id = call.from_user.id
    tier = get_user_tier(user_id)
    tier_info = TIER_SYSTEM[tier]
    referral_count = referral_system.get_referral_count(user_id)
    auto_restart = referral_system.is_auto_restart_enabled(user_id) if tier == 'free' else True
    user_rank = referral_system.get_user_rank(user_id)
    
    welcome_text = B(f"""
╔═══════════════════════════════════════╗
║       🚀 MK DEV HOSTING V3.1 🚀       ║
╚═══════════════════════════════════════╝

👤 WELCOME BACK, {call.from_user.first_name}!
🆔 USER ID: `{user_id}`
🎫 TIER: {tier_info['icon']} {tier_info['name']}
📁 FILES: {get_user_file_count(user_id)}/{get_user_file_limit(user_id)}

📊 REFERRALS: {referral_count}/3
🏆 RANK: #{user_rank if user_rank else "Not Ranked"}
🔄 AUTO-RESTART: {'✅ Enabled' if auto_restart else '❌ Disabled'}

📢 UPDATE CHANNEL: {UPDATE_CHANNEL}
👥 JOIN GROUP: {UPDATE_GROUP}

USE BUTTONS BELOW TO NAVIGATE.
""")
    
    bot.answer_callback_query(call.id)
    bot.edit_message_text(welcome_text, 
                         call.message.chat.id, call.message.message_id,
                         reply_markup=create_main_menu_inline(user_id),
                         parse_mode='Markdown')

def admin_panel_callback(call):
    """HANDLE ADMIN PANEL CALLBACK"""
    if call.from_user.id not in admin_ids:
        bot.answer_callback_query(call.id, B("⚠️ ADMIN PERMISSIONS REQUIRED"), show_alert=True)
        return
    
    bot.answer_callback_query(call.id)
    bot.edit_message_text(B("👤 ADMIN PANEL"), 
                         call.message.chat.id, call.message.message_id,
                         reply_markup=create_admin_panel())

def subscription_callback(call):
    """HANDLE SUBSCRIPTION CALLBACK"""
    if call.from_user.id not in admin_ids:
        bot.answer_callback_query(call.id, B("⚠️ ADMIN PERMISSIONS REQUIRED"), show_alert=True)
        return
    
    bot.answer_callback_query(call.id)
    bot.edit_message_text(B("💳 SUBSCRIPTION MANAGEMENT"), 
                         call.message.chat.id, call.message.message_id,
                         reply_markup=create_subscription_menu())

# ================================
# CLEANUP AND SHUTDOWN
# ================================
def cleanup():
    """CLEANUP FUNCTION FOR SHUTDOWN"""
    logger.warning("🔴 SHUTTING DOWN... CLEANING UP PROCESSES")
    
    # KILL ALL RUNNING SCRIPTS
    for script_key, script_info in list(bot_scripts.items()):
        try:
            kill_process_tree(script_info)
        except:
            pass
    
    # SAVE REFERRAL DATA
    referral_system.save_referrals()
    
    logger.info("✅ CLEANUP COMPLETE")

# REGISTER CLEANUP FUNCTION
atexit.register(cleanup)

# ================================
# BOT STARTUP AND AUTO-RECOVERY
# ================================
def startup_recovery():
    """AUTOMATICALLY RECOVER SCRIPTS ON STARTUP"""
    logger.info("🚀 STARTING AUTO-RECOVERY PROCESS...")
    
    msg = None
    try:
        # SEND MESSAGE TO OWNER
        msg = bot.send_message(OWNER_ID, ProgressAnimation.recovery_animation()[0])
        
        for i, frame in enumerate(ProgressAnimation.recovery_animation()):
            try:
                bot.edit_message_text(frame, OWNER_ID, msg.message_id)
                time.sleep(0.3)
            except:
                pass
        
        # RECOVER ALL SCRIPTS
        recovered = recovery_system.recover_all_scripts()
        
        if recovered:
            bot.edit_message_text(
                B(f"✅ STARTUP RECOVERY COMPLETE!\n🔄 RECOVERED: {len(recovered)} SCRIPTS"),
                OWNER_ID, msg.message_id
            )
        else:
            bot.edit_message_text(
                B("📭 NO SCRIPTS TO RECOVER ON STARTUP."),
                OWNER_ID, msg.message_id
            )
        
    except Exception as e:
        logger.error(f"❌ ERROR IN STARTUP RECOVERY: {e}")
        if msg:
            try:
                bot.edit_message_text(
                    B(f"❌ ERROR IN STARTUP RECOVERY: {str(e)[:100]}"),
                    OWNER_ID, msg.message_id
                )
            except:
                pass

# ================================
# MAIN EXECUTION
# ================================
if __name__ == '__main__':
    logger.info("="*50)
    logger.info("🚀 MK DEV HOSTING BOT V3.1")
    logger.info("📊 AUTO-RECOVERY SYSTEM ENABLED")
    logger.info("🤝 REFERRAL SYSTEM ENABLED")
    logger.info("🏆 REFERRAL LEADERBOARD ADDED")
    logger.info("🎫 TIER-BASED HOSTING")
    logger.info(f"👤 OWNER ID: {OWNER_ID}")
    logger.info(f"🛡️ ADMINS: {len(admin_ids)}")
    logger.info(f"👥 ACTIVE USERS: {len(active_users)}")
    logger.info(f"📁 TOTAL FILES: {sum(len(files) for files in user_files.values())}")
    
    # GET BOT USERNAME
    try:
        bot_username = bot.get_me().username
        logger.info(f"🤖 BOT USERNAME: @{bot_username}")
        logger.info(f"🔗 REFERRAL LINK FORMAT: https://t.me/{bot_username}?start=EXU{{user_id}}{{random}}")
    except Exception as e:
        logger.error(f"❌ ERROR GETTING BOT USERNAME: {e}")
    
    logger.info("="*50)
    
    # START FLASK KEEP-ALIVE
    keep_alive()
    
    # RUN STARTUP RECOVERY
    threading.Thread(target=startup_recovery).start()
    
    # START BOT POLLING
    logger.info("🤖 STARTING BOT POLLING...")
    
    while True:
        try:
            bot.infinity_polling(timeout=60, long_polling_timeout=30)
        except requests.exceptions.ReadTimeout:
            logger.warning("⚠️ READ TIMEOUT. RESTARTING IN 5s...")
            time.sleep(5)
        except requests.exceptions.ConnectionError as ce:
            logger.error(f"⚠️ CONNECTION ERROR: {ce}. RETRYING IN 15s...")
            time.sleep(15)
        except Exception as e:
            logger.critical(f"💥 UNRECOVERABLE ERROR: {e}", exc_info=True)
            logger.info("🔄 RESTARTING IN 30s DUE TO CRITICAL ERROR...")
            time.sleep(30)
        finally:
            logger.warning("🔴 POLLING STOPPED. WILL RESTART IF IN LOOP...")
            time.sleep(1)
