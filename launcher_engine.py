import os
import json
import shutil
import subprocess
import ctypes
import winreg
import psutil
from PIL import Image, ImageDraw

CONFIG_PATH = os.path.join(os.path.expanduser("~"), ".prolite_chromeos_v4.json")
WALLPAPER_DIR = os.path.join(os.path.expanduser("~"), ".prolite_wallpapers")

THEMES = {
    "ChromeOS Dark": {
        "shelf_bg": "#18191C",
        "pill_bg": "#282A2E",
        "hover_bg": "#383B40",
        "border": "#3C4043",
        "text": "#FFFFFF",
        "subtext": "#9AA0A6",
        "accent": "#8AB4F8",
        "btn_primary": "#1A73E8",
        "ram_fg": "#81C995",
        "footer_bg": "#111214",
        "wp_top": (18, 22, 36),
        "wp_bot": (42, 62, 108),
        "wp_orb": (66, 133, 244),
    },
    "ChromeOS Light": {
        "shelf_bg": "#F1F3F4",
        "pill_bg": "#FFFFFF",
        "hover_bg": "#E4E7EB",
        "border": "#D2D6DC",
        "text": "#202124",
        "subtext": "#5F6368",
        "accent": "#1A73E8",
        "btn_primary": "#1A73E8",
        "ram_fg": "#188038",
        "footer_bg": "#E8EAED",
        "wp_top": (210, 227, 252),
        "wp_bot": (248, 249, 250),
        "wp_orb": (138, 180, 248),
    },
    "Material Ocean": {
        "shelf_bg": "#0B132B",
        "pill_bg": "#1C2541",
        "hover_bg": "#2B3A67",
        "border": "#3A506B",
        "text": "#F8FAFC",
        "subtext": "#94A3B8",
        "accent": "#38BDF8",
        "btn_primary": "#0284C7",
        "ram_fg": "#34D399",
        "footer_bg": "#060B19",
        "wp_top": (6, 18, 42),
        "wp_bot": (14, 116, 144),
        "wp_orb": (56, 189, 248),
    },
    "Material Emerald": {
        "shelf_bg": "#051B14",
        "pill_bg": "#0C2E23",
        "hover_bg": "#154737",
        "border": "#1E604B",
        "text": "#ECFDF5",
        "subtext": "#6EE7B7",
        "accent": "#34D399",
        "btn_primary": "#059669",
        "ram_fg": "#A7F3D0",
        "footer_bg": "#03120D",
        "wp_top": (4, 28, 20),
        "wp_bot": (6, 95, 70),
        "wp_orb": (16, 185, 129),
    },
}

DEFAULT_APPS = [
    {"name": "Cent Browser", "icon_file": "chrome.png", "target": "https://google.com", "type": "web"},
    {"name": "YouTube", "icon_file": "youtube.png", "target": "https://youtube.com", "type": "web"},
    {"name": "TikTok", "icon_file": "tiktok.png", "target": "https://tiktok.com", "type": "web"},
    {"name": "Instagram", "icon_file": "instagram.png", "target": "https://instagram.com", "type": "web"},
    {"name": "WhatsApp", "icon_file": "whatsapp.png", "target": "https://whatsapp.com", "type": "web"},
    {"name": "Files", "icon_file": "files.png", "target": "explorer.exe", "type": "exe"},
]

class LauncherEngine:
    def __init__(self):
        self.theme_name = "ChromeOS Dark"
        self.apps = list(DEFAULT_APPS)
        self.load_config()
        self.browser_path = self._find_modern_browser()

    def _find_modern_browser(self):
        # 1. Priority: Check Cent Browser folders first
        roots = (
            os.environ.get("LocalAppData", ""),
            os.environ.get("ProgramFiles", r"C:\Program Files"),
            os.environ.get("ProgramFiles(x86)", r"C:\Program Files (x86)"),
        )
        rel_paths = (
            r"CentBrowser\Application\chrome.exe",
            r"Google\Chrome\Application\chrome.exe",
            r"Microsoft\Edge\Application\msedge.exe",
            r"BraveSoftware\Brave-Browser\Application\brave.exe",
        )
        for r in roots:
            if not r:
                continue
            for rel in rel_paths:
                full = os.path.join(r, rel)
                if os.path.exists(full):
                    return full

        # 2. Check Windows Registry App Paths & Default HTTP Handler
        exe_names = ("chrome.exe", "msedge.exe", "brave.exe")
        hives = (winreg.HKEY_CURRENT_USER, winreg.HKEY_LOCAL_MACHINE)
        for hive in hives:
            for exe in exe_names:
                try:
                    key_path = rf"SOFTWARE\Microsoft\Windows\CurrentVersion\App Paths\{exe}"
                    with winreg.OpenKey(hive, key_path) as key:
                        val, _ = winreg.QueryValueEx(key, "")
                        val = val.strip('"')
                        if val and os.path.exists(val):
                            return val
                except Exception:
                    pass

        return shutil.which("chrome") or shutil.which("msedge") or ""

    def load_config(self):
        if os.path.exists(CONFIG_PATH):
            try:
                with open(CONFIG_PATH, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    if isinstance(data, dict):
                        if data.get("theme") in THEMES:
                            self.theme_name = data["theme"]
                        if isinstance(data.get("apps"), list) and data["apps"]:
                            self.apps = data["apps"]
            except Exception:
                pass

    def save_config(self):
        try:
            with open(CONFIG_PATH, "w", encoding="utf-8") as f:
                json.dump({"theme": self.theme_name, "apps": self.apps}, f, indent=2)
        except Exception:
            pass

    def get_theme(self):
        return THEMES.get(self.theme_name, THEMES["ChromeOS Dark"])

    def set_theme(self, name):
        if name in THEMES:
            self.theme_name = name
            self.save_config()
            self.apply_theme_wallpaper(name)

    def apply_theme_wallpaper(self, theme_name):
        try:
            os.makedirs(WALLPAPER_DIR, exist_ok=True)
            t = THEMES[theme_name]
            W, H = 1366, 768
            img = Image.new("RGB", (W, H), t["wp_top"])
            draw = ImageDraw.Draw(img)

            r1, g1, b1 = t["wp_top"]
            r2, g2, b2 = t["wp_bot"]
            for y in range(H):
                ratio = y / H
                r = int(r1 + (r2 - r1) * ratio)
                g = int(g1 + (g2 - g1) * ratio)
                b = int(b1 + (b2 - b1) * ratio)
                draw.line(((0, y), (W, y)), fill=(r, g, b))

            orb = t["wp_orb"]
            draw.ellipse(((W - 560, -180), (W + 180, 560)), fill=orb)
            draw.ellipse(((-220, H - 460), (480, H + 220)), fill=orb)

            wp_path = os.path.join(WALLPAPER_DIR, f"{theme_name.replace(' ', '_')}.bmp")
            img.save(wp_path, "BMP")
            ctypes.windll.user32.SystemParametersInfoW(20, 0, wp_path, 3)
        except Exception:
            pass

    def set_custom_wallpaper(self, image_path):
        try:
            os.makedirs(WALLPAPER_DIR, exist_ok=True)
            wp_path = os.path.join(WALLPAPER_DIR, "custom_wp.bmp")
            img = Image.open(image_path).convert("RGB")
            img.save(wp_path, "BMP")
            ctypes.windll.user32.SystemParametersInfoW(20, 0, wp_path, 3)
        except Exception:
            pass

    def add_custom_app(self, name, target):
        is_web = target.startswith(("http://", "https://"))
        item = {
            "name": name.strip()[:14],
            "icon_file": "chrome.png" if is_web else "app.png",
            "target": target.strip(),
            "type": "web" if is_web else "exe",
        }
        self.apps.append(item)
        self.save_config()

    def launch_item(self, item):
        target = item.get("target", "")
        if item.get("type") == "web" or target.startswith(("http://", "https://")):
            if not self.browser_path:
                self.browser_path = self._find_modern_browser()
            if self.browser_path:
                subprocess.Popen([self.browser_path, f"--app={target}"])
            else:
                os.system(f'start "" "{target}"')
        else:
            try:
                os.startfile(target)
            except Exception:
                subprocess.Popen(target, shell=True)

    def get_battery_text(self):
        bat = psutil.sensors_battery()
        return f"{bat.percent}%" if bat else "AC"

    def get_ram_text(self):
        mem = psutil.virtual_memory()
        return f"{mem.percent:.0f}%"

    def system_action(self, action):
        if action == "lock":
            ctypes.windll.user32.LockWorkStation()
        elif action == "sleep":
            os.system("rundll32.exe powrprof.dll,SetSuspendState 0,1,0")
        elif action == "restart":
            os.system("shutdown /r /t 3")
        elif action == "shutdown":
            os.system("shutdown /s /t 3")
        elif action == "taskmgr":
            os.system("start taskmgr")
        elif action == "settings":
            os.system("start ms-settings:")
        elif action == "wifi":
            os.system("start ms-availablenetworks:")
        elif action == "vol_up":
            for _ in range(4):
                ctypes.windll.user32.keybd_event(0xAF, 0, 0, 0)
        elif action == "vol_down":
            for _ in range(4):
                ctypes.windll.user32.keybd_event(0xAE, 0, 0, 0)
        elif action == "mute":
            ctypes.windll.user32.keybd_event(0xAD, 0, 0, 0)
