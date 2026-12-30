import os
import json
import shutil
import subprocess
import webbrowser
import ctypes
import psutil

CONFIG_PATH = os.path.join(os.path.expanduser("~"), ".prolite_chromeos_v2.json")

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
        self.apps = self.load_apps()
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

    def load_apps(self):
        if os.path.exists(CONFIG_PATH):
            try:
                with open(CONFIG_PATH, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    if isinstance(data, list) and data:
                        return data
            except Exception:
                pass
        return list(DEFAULT_APPS)

    def save_apps(self):
        try:
            with open(CONFIG_PATH, "w", encoding="utf-8") as f:
                json.dump(self.apps, f, indent=2)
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
        self.save_apps()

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
