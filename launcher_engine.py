import os
import json
import shutil
import subprocess
import winreg
import psutil
from launcher_themes import (
    THEMES,
    set_taskbar_visible,
    generate_theme_wallpaper,
    save_custom_wallpaper,
    run_system_command,
)

CONFIG_PATH = os.path.join(os.path.expanduser("~"), ".prolite_chromeos_v5.json")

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

    def set_windows_taskbar_visible(self, visible):
        set_taskbar_visible(visible)

    def _find_modern_browser(self):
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

        exe_names = ("chrome.exe", "msedge.exe", "brave.exe")
        for hive in (winreg.HKEY_CURRENT_USER, winreg.HKEY_LOCAL_MACHINE):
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
            generate_theme_wallpaper(name)

    def apply_theme_wallpaper(self, theme_name):
        generate_theme_wallpaper(theme_name)

    def set_custom_wallpaper(self, image_path):
        save_custom_wallpaper(image_path)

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
        run_system_command(action)
