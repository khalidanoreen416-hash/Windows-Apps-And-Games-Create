import os
import json
import shutil
import subprocess
import webbrowser
import ctypes
import psutil

CONFIG_PATH = os.path.join(os.path.expanduser("~"), ".prolite_chromeos_shelf.json")

DEFAULT_APPS = [
    {"name": "YouTube", "icon": "▶", "color": "#EF4444", "target": "https://youtube.com", "type": "web"},
    {"name": "TikTok", "icon": "🎵", "color": "#EC4899", "target": "https://tiktok.com", "type": "web"},
    {"name": "Instagram", "icon": "📷", "color": "#F59E0B", "target": "https://instagram.com", "type": "web"},
    {"name": "WhatsApp", "icon": "💬", "color": "#10B981", "target": "https://whatsapp.com", "type": "web"},
    {"name": "Google", "icon": "🌐", "color": "#3B82F6", "target": "https://google.com", "type": "web"},
    {"name": "Files", "icon": "📁", "color": "#0EA5E9", "target": "explorer.exe", "type": "exe"},
    {"name": "Notepad", "icon": "📝", "color": "#8B5CF6", "target": "notepad.exe", "type": "exe"},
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
            "name": name.strip()[:16],
            "icon": "🌐" if is_web else "⚡",
            "color": "#06B6D4" if is_web else "#6366F1",
            "target": target.strip(),
            "type": "web" if is_web else "exe",
        }
        self.apps.append(item)
        self.save_apps()

    def launch_item(self, item):
        target = item.get("target", "")
        if item.get("type") == "web" or target.startswith(("http://", "https://")):
            if self.browser_path:
                # Opens in clean ChromeOS-style frameless app window (saves RAM)
                subprocess.Popen([self.browser_path, f"--app={target}"])
            else:
                webbrowser.open(target)
        else:
            try:
                os.startfile(target)
            except Exception:
                subprocess.Popen(target, shell=True)

    def get_status(self):
        mem = psutil.virtual_memory().percent
        bat = psutil.sensors_battery()
        bat_str = f"🔋 {bat.percent}%" if bat else "🔌 AC"
        return f"{bat_str}  •  RAM {mem:.0f}%"

    def system_action(self, action):
        if action == "lock":
            ctypes.windll.user32.LockWorkStation()
        elif action == "taskmgr":
            os.system("start taskmgr")
        elif action == "shutdown":
            os.system("shutdown /s /t 5")
