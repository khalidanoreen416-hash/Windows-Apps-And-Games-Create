import os
import json
import shutil
import subprocess
import webbrowser
import ctypes
import psutil

CONFIG_PATH = os.path.join(os.path.expanduser("~"), ".prolite_chromeos_v3.json")

THEMES = {
    "ChromeOS Dark": {
        "shelf_bg": "#202124",
        "pill_bg": "#303134",
        "hover_bg": "#3C4043",
        "border": "#3C4043",
        "text": "#FFFFFF",
        "subtext": "#9AA0A6",
        "accent": "#8AB4F8",
        "btn_primary": "#1A73E8",
        "ram_fg": "#81C995",
        "footer_bg": "#171717",
    },
    "ChromeOS Light": {
        "shelf_bg": "#F1F3F4",
        "pill_bg": "#FFFFFF",
        "hover_bg": "#E8EAED",
        "border": "#DADCE0",
        "text": "#202124",
        "subtext": "#5F6368",
        "accent": "#1A73E8",
        "btn_primary": "#1A73E8",
        "ram_fg": "#188038",
        "footer_bg": "#E8EAED",
    },
    "Material Ocean": {
        "shelf_bg": "#0F172A",
        "pill_bg": "#1E293B",
        "hover_bg": "#334155",
        "border": "#334155",
        "text": "#F8FAFC",
        "subtext": "#94A3B8",
        "accent": "#38BDF8",
        "btn_primary": "#0284C7",
        "ram_fg": "#34D399",
        "footer_bg": "#090D16",
    },
    "Material Emerald": {
        "shelf_bg": "#062019",
        "pill_bg": "#0D3328",
        "hover_bg": "#144D3D",
        "border": "#1B634F",
        "text": "#ECFDF5",
        "subtext": "#6EE7B7",
        "accent": "#34D399",
        "btn_primary": "#059669",
        "ram_fg": "#A7F3D0",
        "footer_bg": "#041510",
    },
}

DEFAULT_APPS = [
    {"name": "Chrome", "icon_file": "chrome.png", "target": "https://google.com", "type": "web"},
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
        self.browser_path = self._find_chromium_browser()

    def _find_chromium_browser(self):
        candidates = [
            os.path.join(os.environ.get("ProgramFiles", ""), "Google", "Chrome", "Application", "chrome.exe"),
            os.path.join(os.environ.get("ProgramFiles(x86)", ""), "Google", "Chrome", "Application", "chrome.exe"),
            os.path.join(os.environ.get("LocalAppData", ""), "Google", "Chrome", "Application", "chrome.exe"),
            os.path.join(os.environ.get("ProgramFiles(x86)", ""), "Microsoft", "Edge", "Application", "msedge.exe"),
            os.path.join(os.environ.get("ProgramFiles", ""), "Microsoft", "Edge", "Application", "msedge.exe"),
            os.path.join(os.environ.get("ProgramFiles", ""), "BraveSoftware", "Brave-Browser", "Application", "brave.exe"),
        ]
        for path in candidates:
            if path and os.path.exists(path):
                return path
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
            if self.browser_path:
                subprocess.Popen([self.browser_path, f"--app={target}"])
            else:
                webbrowser.open(target)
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
        elif action == "shutdown":
            os.system("shutdown /s /t 5")
