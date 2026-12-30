import datetime
import tkinter as tk
from tkinter import filedialog
from launcher_drawer import ChromeOSDrawer

class ChromeOSPopups:
    def __init__(self, root, engine, icon_cache, refresh_shelf_cb):
        self.root = root
        self.engine = engine
        self.refresh_shelf = refresh_shelf_cb
        self.drawer = ChromeOSDrawer(root, engine, icon_cache, refresh_shelf_cb)
        self.qs_win = None

    def close_all(self):
        self.drawer.close()
        if self.qs_win and tk.Toplevel.winfo_exists(self.qs_win):
            self.qs_win.destroy()
            self.qs_win = None

    def toggle_drawer(self):
        was_open = self.drawer.win and tk.Toplevel.winfo_exists(self.drawer.win)
        self.close_all()
        if not was_open:
            self.drawer.open()

    def toggle_quick_settings(self):
        was_open = self.qs_win and tk.Toplevel.winfo_exists(self.qs_win)
        self.close_all()
        if was_open:
            return

        t = self.engine.get_theme()
        qs = tk.Toplevel(self.root)
        self.qs_win = qs
        qs.overrideredirect(True)
        qs.attributes("-topmost", True)
        qs.attributes("-alpha", 0.98)
        qs.configure(bg=t["shelf_bg"])

        sw = self.root.winfo_screenwidth()
        sh = self.root.winfo_screenheight()
        w, h = 370, 385
        qs.geometry(f"{w}x{h}+{sw - w - 18}+{sh - h - 72}")

        box = tk.Frame(qs, bg=t["shelf_bg"], highlightbackground=t["border"], highlightthickness=1, padx=16, pady=14)
        box.pack(fill="both", expand=True)

        top = tk.Frame(box, bg=t["shelf_bg"])
        top.pack(fill="x", pady=(0, 10))
        tk.Label(top, text="ChromeOS Quick Settings", bg=t["shelf_bg"], fg=t["text"], font=("Segoe UI", 10, "bold")).pack(side="left")
        tk.Button(top, text="⚙ Settings", bg=t["pill_bg"], fg=t["text"], font=("Segoe UI", 8, "bold"), relief="flat", padx=8, pady=2, cursor="hand2", command=lambda: (self.close_all(), self.engine.system_action("settings"))).pack(side="right")

        pwr_box = tk.Frame(box, bg=t["pill_bg"], padx=8, pady=8)
        pwr_box.pack(fill="x", pady=(0, 8))
        tk.Label(pwr_box, text="⚡ Power Options:", bg=t["pill_bg"], fg=t["subtext"], font=("Segoe UI", 8, "bold")).pack(anchor="w", pady=(0, 5))

        pwr_row = tk.Frame(pwr_box, bg=t["pill_bg"])
        pwr_row.pack(fill="x")

        pwr_buttons = (
            ("⏻ Off", "#DC2626", "#FFFFFF", "shutdown"),
            ("↻ Restart", "#D97706", "#FFFFFF", "restart"),
            ("🌙 Sleep", t["hover_bg"], t["text"], "sleep"),
            ("🔒 Lock", t["hover_bg"], t["text"], "lock"),
        )
        for lbl, bg_c, fg_c, act in pwr_buttons:
            tk.Button(
                pwr_row,
                text=lbl,
                bg=bg_c,
                fg=fg_c,
                font=("Segoe UI", 8, "bold"),
                relief="flat",
                pady=5,
                cursor="hand2",
                command=lambda a=act: (self.close_all(), self.engine.system_action(a)),
            ).pack(side="left", expand=True, fill="x", padx=2)

        toggles = tk.Frame(box, bg=t["shelf_bg"])
        toggles.pack(fill="x", pady=4)
        tk.Button(toggles, text="📶 Wi-Fi", bg=t["btn_primary"], fg="white", font=("Segoe UI", 9, "bold"), relief="flat", pady=7, cursor="hand2", command=lambda: (self.close_all(), self.engine.system_action("wifi"))).pack(side="left", fill="x", expand=True, padx=(0, 4))
        tk.Button(toggles, text="📊 Task Manager", bg=t["pill_bg"], fg=t["text"], font=("Segoe UI", 9, "bold"), relief="flat", pady=7, cursor="hand2", command=lambda: (self.close_all(), self.engine.system_action("taskmgr"))).pack(side="right", fill="x", expand=True, padx=(4, 0))

        theme_box = tk.Frame(box, bg=t["pill_bg"], padx=10, pady=8)
        theme_box.pack(fill="x", pady=(6, 4))

        th_top = tk.Frame(theme_box, bg=t["pill_bg"])
        th_top.pack(fill="x", pady=(0, 5))
        tk.Label(th_top, text="🎨 Theme & Wallpaper:", bg=t["pill_bg"], fg=t["text"], font=("Segoe UI", 8, "bold")).pack(side="left")
        tk.Button(th_top, text="🖼 Custom Photo", bg=t["hover_bg"], fg=t["accent"], font=("Segoe UI", 8, "bold"), relief="flat", padx=6, cursor="hand2", command=self._pick_wallpaper).pack(side="right")

        t_row = tk.Frame(theme_box, bg=t["pill_bg"])
        t_row.pack(fill="x")
        short_names = (
            ("Dark", "ChromeOS Dark"),
            ("Light", "ChromeOS Light"),
            ("Ocean", "Material Ocean"),
            ("Emerald", "Material Emerald"),
        )
        for label, full_name in short_names:
            is_active = (self.engine.theme_name == full_name)
            btn_bg = t["btn_primary"] if is_active else t["hover_bg"]
            btn_fg = "#FFFFFF" if is_active else t["text"]
            tk.Button(
                t_row,
                text=label,
                bg=btn_bg,
                fg=btn_fg,
                font=("Segoe UI", 8, "bold"),
                relief="flat",
                padx=7,
                pady=4,
                cursor="hand2",
                command=lambda fn=full_name: self._apply_theme(fn),
            ).pack(side="left", expand=True, fill="x", padx=2)

        vol_box = tk.Frame(box, bg=t["pill_bg"], padx=10, pady=7)
        vol_box.pack(fill="x", pady=(6, 4))
        tk.Label(vol_box, text="🔊 Audio:", bg=t["pill_bg"], fg=t["text"], font=("Segoe UI", 9, "bold")).pack(side="left")
        tk.Button(vol_box, text="Vol +", bg=t["btn_primary"], fg="white", font=("Segoe UI", 8, "bold"), relief="flat", padx=8, command=lambda: self.engine.system_action("vol_up")).pack(side="right", padx=2)
        tk.Button(vol_box, text="Vol -", bg=t["hover_bg"], fg=t["text"], font=("Segoe UI", 8, "bold"), relief="flat", padx=8, command=lambda: self.engine.system_action("vol_down")).pack(side="right", padx=2)
        tk.Button(vol_box, text="Mute", bg=t["hover_bg"], fg=t["text"], font=("Segoe UI", 8, "bold"), relief="flat", padx=8, command=lambda: self.engine.system_action("mute")).pack(side="right", padx=2)

        date_str = datetime.datetime.now().strftime("%A, %b %d")
        tk.Label(box, text=f"{date_str}  •  RAM: {self.engine.get_ram_text()}  •  Battery: {self.engine.get_battery_text()}", bg=t["shelf_bg"], fg=t["subtext"], font=("Segoe UI", 8)).pack(side="bottom", pady=(4, 0))

    def _apply_theme(self, theme_name):
        self.engine.set_theme(theme_name)
        self.close_all()
        self.refresh_shelf()

    def _pick_wallpaper(self):
        self.close_all()
        img = filedialog.askopenfilename(title="Select Desktop Wallpaper", filetypes=[("Images", "*.jpg *.jpeg *.png *.bmp")])
        if img:
            self.engine.set_custom_wallpaper(img)
