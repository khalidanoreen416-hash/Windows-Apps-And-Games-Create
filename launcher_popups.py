import os
import datetime
import webbrowser
import tkinter as tk
from tkinter import simpledialog, filedialog
from launcher_engine import THEMES

class ChromeOSPopups:
    def __init__(self, root, engine, icon_cache, refresh_shelf_cb):
        self.root = root
        self.engine = engine
        self.icon_cache = icon_cache
        self.refresh_shelf = refresh_shelf_cb
        self.drawer_win = None
        self.qs_win = None

    def close_all(self):
        if self.drawer_win and tk.Toplevel.winfo_exists(self.drawer_win):
            self.drawer_win.destroy()
            self.drawer_win = None
        if self.qs_win and tk.Toplevel.winfo_exists(self.qs_win):
            self.qs_win.destroy()
            self.qs_win = None

    def toggle_drawer(self):
        was_open = self.drawer_win and tk.Toplevel.winfo_exists(self.drawer_win)
        self.close_all()
        if was_open:
            return

        t = self.engine.get_theme()
        dw = tk.Toplevel(self.root)
        self.drawer_win = dw
        dw.overrideredirect(True)
        dw.attributes("-topmost", True)
        dw.attributes("-alpha", 0.97)
        dw.configure(bg=t["shelf_bg"])

        sh = self.root.winfo_screenheight()
        w, h = 540, 420
        dw.geometry(f"{w}x{h}+14+{sh - h - 62}")

        box = tk.Frame(dw, bg=t["shelf_bg"], highlightbackground=t["border"], highlightthickness=1)
        box.pack(fill="both", expand=True)

        search_wrap = tk.Frame(box, bg=t["pill_bg"], padx=14, pady=8)
        search_wrap.pack(fill="x", padx=20, pady=(18, 14))

        tk.Label(search_wrap, text="G", bg=t["pill_bg"], fg=t["accent"], font=("Segoe UI", 12, "bold")).pack(side="left")
        search_var = tk.StringVar()
        entry = tk.Entry(search_wrap, textvariable=search_var, bg=t["pill_bg"], fg=t["text"], insertbackground=t["text"], font=("Segoe UI", 11), relief="flat")
        entry.pack(side="left", fill="x", expand=True, padx=10)
        entry.focus_set()

        def on_enter(event):
            q = search_var.get().strip()
            if q:
                dw.destroy()
                webbrowser.open("https://google.com" + q)

        entry.bind("<Return>", on_enter)
        tk.Button(search_wrap, text="✕", bg=t["pill_bg"], fg=t["subtext"], font=("Segoe UI", 10, "bold"), relief="flat", command=dw.destroy).pack(side="right")

        grid_frame = tk.Frame(box, bg=t["shelf_bg"])
        grid_frame.pack(fill="both", expand=True, padx=22, pady=4)

        def render_grid(*args):
            for child in grid_frame.winfo_children():
                child.destroy()
            q = search_var.get().lower().strip()
            filtered = [a for a in self.engine.apps if q in a["name"].lower()]
            for idx, item in enumerate(filtered[:12]):
                r, c = divmod(idx, 4)
                cell = tk.Frame(grid_frame, bg=t["shelf_bg"], padx=10, pady=8, cursor="hand2")
                cell.grid(row=r, column=c, padx=8, pady=4)

                ic_key = item.get("icon_file", "app.png") + "_lg"
                photo = self.icon_cache.get(ic_key)

                if photo:
                    lbl_ic = tk.Label(cell, image=photo, bg=t["shelf_bg"], cursor="hand2")
                else:
                    lbl_ic = tk.Label(cell, text="⚡", bg=t["pill_bg"], fg=t["text"], font=("Segoe UI", 16), width=3, cursor="hand2")
                lbl_ic.pack()

                lbl_tx = tk.Label(cell, text=item["name"], bg=t["shelf_bg"], fg=t["text"], font=("Segoe UI", 9, "bold"), cursor="hand2")
                lbl_tx.pack(pady=(4, 0))

                for w_item in (cell, lbl_ic, lbl_tx):
                    w_item.bind("<Button-1>", lambda e, it=item: (dw.destroy(), self.engine.launch_item(it)))

        search_var.trace_add("write", render_grid)
        render_grid()

        footer = tk.Frame(box, bg=t["footer_bg"], pady=10, padx=18)
        footer.pack(fill="x", side="bottom")
        tk.Button(footer, text="+ Pin Web App", bg=t["btn_primary"], fg="white", font=("Segoe UI", 9, "bold"), relief="flat", padx=12, pady=4, cursor="hand2", command=self.add_web_dialog).pack(side="left", padx=(0, 8))
        tk.Button(footer, text="+ Pin Windows App", bg=t["pill_bg"], fg=t["text"], font=("Segoe UI", 9, "bold"), relief="flat", padx=12, pady=4, cursor="hand2", command=self.add_exe_dialog).pack(side="left")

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
        qs.attributes("-alpha", 0.97)
        qs.configure(bg=t["shelf_bg"])

        sw = self.root.winfo_screenwidth()
        sh = self.root.winfo_screenheight()
        w, h = 350, 325
        qs.geometry(f"{w}x{h}+{sw - w - 14}+{sh - h - 62}")

        box = tk.Frame(qs, bg=t["shelf_bg"], highlightbackground=t["border"], highlightthickness=1, padx=16, pady=14)
        box.pack(fill="both", expand=True)

        top = tk.Frame(box, bg=t["shelf_bg"])
        top.pack(fill="x", pady=(0, 10))
        tk.Label(top, text="ChromeOS Quick Settings", bg=t["shelf_bg"], fg=t["text"], font=("Segoe UI", 10, "bold")).pack(side="left")

        tk.Button(top, text="⏻", bg="#EA4335", fg="white", font=("Segoe UI", 9, "bold"), relief="flat", padx=8, cursor="hand2", command=lambda: self.engine.system_action("shutdown")).pack(side="right", padx=(4, 0))
        tk.Button(top, text="🔒", bg=t["pill_bg"], fg=t["text"], font=("Segoe UI", 9, "bold"), relief="flat", padx=8, cursor="hand2", command=lambda: (qs.destroy(), self.engine.system_action("lock"))).pack(side="right", padx=4)
        tk.Button(top, text="⚙", bg=t["pill_bg"], fg=t["text"], font=("Segoe UI", 9, "bold"), relief="flat", padx=8, cursor="hand2", command=lambda: (qs.destroy(), self.engine.system_action("settings"))).pack(side="right")

        toggles = tk.Frame(box, bg=t["shelf_bg"])
        toggles.pack(fill="x", pady=4)

        tk.Button(toggles, text="📶 Wi-Fi Networks", bg=t["btn_primary"], fg="white", font=("Segoe UI", 9, "bold"), relief="flat", pady=7, cursor="hand2", command=lambda: (qs.destroy(), self.engine.system_action("wifi"))).pack(side="left", fill="x", expand=True, padx=(0, 5))
        tk.Button(toggles, text="📊 Task Manager", bg=t["pill_bg"], fg=t["text"], font=("Segoe UI", 9, "bold"), relief="flat", pady=7, cursor="hand2", command=lambda: (qs.destroy(), self.engine.system_action("taskmgr"))).pack(side="right", fill="x", expand=True, padx=(5, 0))

        # ChromeOS Theme Switcher Strip
        theme_box = tk.Frame(box, bg=t["pill_bg"], padx=10, pady=8)
        theme_box.pack(fill="x", pady=(8, 4))
        tk.Label(theme_box, text="🎨 Theme:", bg=t["pill_bg"], fg=t["text"], font=("Segoe UI", 8, "bold")).pack(anchor="w", pady=(0, 5))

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
                pady=3,
                cursor="hand2",
                command=lambda fn=full_name: self._apply_theme(fn),
            ).pack(side="left", expand=True, fill="x", padx=2)

        # Volume Control Strip
        vol_box = tk.Frame(box, bg=t["pill_bg"], padx=10, pady=7)
        vol_box.pack(fill="x", pady=(6, 4))
        tk.Label(vol_box, text="🔊 Audio:", bg=t["pill_bg"], fg=t["text"], font=("Segoe UI", 9, "bold")).pack(side="left")
        tk.Button(vol_box, text="Vol +", bg=t["btn_primary"], fg="white", font=("Segoe UI", 8, "bold"), relief="flat", padx=8, command=lambda: self.engine.system_action("vol_up")).pack(side="right", padx=2)
        tk.Button(vol_box, text="Vol -", bg=t["hover_bg"], fg=t["text"], font=("Segoe UI", 8, "bold"), relief="flat", padx=8, command=lambda: self.engine.system_action("vol_down")).pack(side="right", padx=2)
        tk.Button(vol_box, text="Mute", bg=t["hover_bg"], fg=t["text"], font=("Segoe UI", 8, "bold"), relief="flat", padx=8, command=lambda: self.engine.system_action("mute")).pack(side="right", padx=2)

        date_str = datetime.datetime.now().strftime("%A, %b %d")
        tk.Label(box, text=f"{date_str}  •  RAM: {self.engine.get_ram_text()}  •  Battery: {self.engine.get_battery_text()}", bg=t["shelf_bg"], fg=t["subtext"], font=("Segoe UI", 8)).pack(side="bottom", pady=(6, 0))

    def _apply_theme(self, theme_name):
        self.engine.set_theme(theme_name)
        self.close_all()
        self.refresh_shelf()

    def add_web_dialog(self):
        self.close_all()
        name = simpledialog.askstring("Pin Web App", "App Name (e.g. Facebook):")
        if not name:
            return
        url = simpledialog.askstring("Pin Web App", "Website URL (e.g. https://facebook.com):")
        if url:
            if not url.startswith(("http://", "https://")):
                url = "https://" + url
            self.engine.add_custom_app(name, url)
            self.refresh_shelf()

    def add_exe_dialog(self):
        self.close_all()
        exe = filedialog.askopenfilename(title="Select Windows App (.exe)", filetypes=[("Programs", "*.exe")])
        if exe:
            name = os.path.splitext(os.path.basename(exe))[0]
            self.engine.add_custom_app(name, exe)
            self.refresh_shelf()
