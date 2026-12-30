import os
import sys
import atexit
import datetime
import threading
import tkinter as tk
from PIL import Image, ImageTk
import pystray
from launcher_engine import LauncherEngine
from launcher_popups import ChromeOSPopups

def resource_path(relative_path):
    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)

class ChromeOSLauncherPro:
    def __init__(self, root):
        self.root = root
        self.engine = LauncherEngine()
        self.icon_cache = {}

        # Hide native Windows Taskbar & apply active ChromeOS Wallpaper
        self.engine.set_windows_taskbar_visible(False)
        self.engine.apply_theme_wallpaper(self.engine.theme_name)
        atexit.register(lambda: self.engine.set_windows_taskbar_visible(True))

        self.icon_file = resource_path("launcher.ico")
        if os.path.exists(self.icon_file):
            self.root.iconbitmap(self.icon_file)

        self.root.overrideredirect(True)
        self.root.attributes("-topmost", True)
        self.root.attributes("-alpha", 0.96)

        self._load_icons()
        self.popups = ChromeOSPopups(self.root, self.engine, self.icon_cache, self._build_shelf)

        self._position_shelf()
        self._build_shelf()
        self._setup_tray()
        self._tick_clock()

    def _load_icons(self):
        names = ("chrome.png", "youtube.png", "tiktok.png", "instagram.png", "whatsapp.png", "files.png", "app.png")
        for name in names:
            p = resource_path(os.path.join("shelf_icons", name))
            if os.path.exists(p):
                img_sm = Image.open(p).resize((30, 30), Image.Resampling.LANCZOS)
                img_lg = Image.open(p).resize((44, 44), Image.Resampling.LANCZOS)
                self.icon_cache[name + "_sm"] = ImageTk.PhotoImage(img_sm)
                self.icon_cache[name + "_lg"] = ImageTk.PhotoImage(img_lg)

    def _position_shelf(self):
        sw = self.root.winfo_screenwidth()
        sh = self.root.winfo_screenheight()
        shelf_h = 54
        # Sits right at the bottom edge replacing Windows Taskbar
        self.root.geometry(f"{sw}x{shelf_h}+0+{sh - shelf_h}")

    def _setup_tray(self):
        def toggle_bar(icon, item):
            self.root.after(0, self._toggle_visibility)

        def quit_app(icon, item):
            self.engine.set_windows_taskbar_visible(True)
            icon.stop()
            self.root.after(0, self.root.destroy)

        img = Image.open(self.icon_file) if os.path.exists(self.icon_file) else Image.new("RGB", (64, 64), "#1A73E8")
        menu = pystray.Menu(
            pystray.MenuItem("Show / Hide ChromeOS Shelf", toggle_bar, default=True),
            pystray.MenuItem("Exit & Restore Windows Taskbar", quit_app),
        )
        self.tray = pystray.Icon("ChromeOSLauncher", img, "ChromeOS Launcher Pro", menu)
        threading.Thread(target=self.tray.run, daemon=True).start()

    def _toggle_visibility(self):
        if self.root.state() == "withdrawn":
            self.engine.set_windows_taskbar_visible(False)
            self.root.deiconify()
        else:
            self.engine.set_windows_taskbar_visible(True)
            self.root.withdraw()

    def _build_shelf(self):
        t = self.engine.get_theme()
        self.root.configure(bg=t["shelf_bg"])

        for w in self.root.winfo_children():
            w.destroy()

        bar = tk.Frame(self.root, bg=t["shelf_bg"], highlightbackground=t["border"], highlightthickness=1)
        bar.pack(fill="both", expand=True)

        # Left: ChromeOS Launcher Circle Button
        left_box = tk.Frame(bar, bg=t["shelf_bg"])
        left_box.pack(side="left", padx=12)

        tk.Button(
            left_box,
            text="◎",
            bg=t["pill_bg"],
            fg=t["accent"],
            activebackground=t["hover_bg"],
            activeforeground=t["text"],
            font=("Segoe UI", 16, "bold"),
            relief="flat",
            width=3,
            cursor="hand2",
            command=self.popups.toggle_drawer,
        ).pack(pady=6)

        # Center: Pinned App Icons
        center_box = tk.Frame(bar, bg=t["shelf_bg"])
        center_box.pack(side="left", expand=True)

        for item in self.engine.apps[:10]:
            slot = tk.Frame(center_box, bg=t["shelf_bg"], padx=6)
            slot.pack(side="left")

            ic_key = item.get("icon_file", "app.png") + "_sm"
            photo = self.icon_cache.get(ic_key)

            if photo:
                btn = tk.Button(
                    slot,
                    image=photo,
                    bg=t["shelf_bg"],
                    activebackground=t["hover_bg"],
                    relief="flat",
                    bd=0,
                    cursor="hand2",
                    command=lambda it=item: (self.popups.close_all(), self.engine.launch_item(it)),
                )
            else:
                btn = tk.Button(
                    slot,
                    text=item["name"][:2].upper(),
                    bg=t["pill_bg"],
                    fg=t["text"],
                    font=("Segoe UI", 10, "bold"),
                    width=3,
                    relief="flat",
                    cursor="hand2",
                    command=lambda it=item: (self.popups.close_all(), self.engine.launch_item(it)),
                )
            btn.pack(pady=(6, 2))
            btn.bind("<Enter>", lambda e, b=btn, h=t["hover_bg"]: b.config(bg=h))
            btn.bind("<Leave>", lambda e, b=btn, bg=t["shelf_bg"]: b.config(bg=bg))

            tk.Frame(slot, bg=t["accent"], width=8, height=3).pack(pady=(0, 3))

        # Right: Status Pill + Power Button + Restore Windows Taskbar Button
        right_box = tk.Frame(bar, bg=t["shelf_bg"])
        right_box.pack(side="right", padx=12)

        pill = tk.Frame(right_box, bg=t["pill_bg"], padx=12, pady=6, cursor="hand2")
        pill.pack(side="left", pady=6)

        self.ram_lbl = tk.Label(pill, text="RAM 35%", bg=t["pill_bg"], fg=t["ram_fg"], font=("Segoe UI", 9, "bold"), cursor="hand2")
        self.ram_lbl.pack(side="left", padx=(0, 10))

        self.bat_lbl = tk.Label(pill, text="🔋 100%", bg=t["pill_bg"], fg=t["text"], font=("Segoe UI", 9, "bold"), cursor="hand2")
        self.bat_lbl.pack(side="left", padx=(0, 10))

        self.clock_lbl = tk.Label(pill, text="12:00 AM", bg=t["pill_bg"], fg=t["text"], font=("Segoe UI", 9, "bold"), cursor="hand2")
        self.clock_lbl.pack(side="left")

        for widget in (pill, self.ram_lbl, self.bat_lbl, self.clock_lbl):
            widget.bind("<Button-1>", lambda e: self.popups.toggle_quick_settings())

        tk.Button(
            right_box,
            text="⏻",
            bg="#DC2626",
            fg="white",
            activebackground="#B91C1C",
            activeforeground="white",
            font=("Segoe UI", 10, "bold"),
            relief="flat",
            padx=9,
            pady=5,
            cursor="hand2",
            command=self.popups.toggle_quick_settings,
        ).pack(side="left", padx=(8, 4), pady=6)

        tk.Button(
            right_box,
            text="⌄",
            bg=t["shelf_bg"],
            fg=t["subtext"],
            activebackground=t["pill_bg"],
            activeforeground=t["text"],
            font=("Segoe UI", 12, "bold"),
            relief="flat",
            padx=5,
            cursor="hand2",
            command=self._toggle_visibility,
        ).pack(side="right")

    def _tick_clock(self):
        self.clock_lbl.config(text=datetime.datetime.now().strftime("%I:%M %p"))
        self.ram_lbl.config(text=f"RAM {self.engine.get_ram_text()}")
        self.bat_lbl.config(text=f"🔋 {self.engine.get_battery_text()}")
        self.root.after(2000, self._tick_clock)

if __name__ == "__main__":
    root = tk.Tk()
    app = ChromeOSLauncherPro(root)
    root.mainloop()
