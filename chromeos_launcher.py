import os
import sys
import datetime
import threading
import tkinter as tk
from tkinter import simpledialog, filedialog
from PIL import Image
import pystray
from launcher_engine import LauncherEngine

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
        self.drawer_win = None

        self.icon_file = resource_path("launcher.ico")
        if os.path.exists(self.icon_file):
            self.root.iconbitmap(self.icon_file)

        # Frameless Always-on-Top Floating Shelf at Bottom of Screen
        self.root.overrideredirect(True)
        self.root.attributes("-topmost", True)
        self.root.attributes("-alpha", 0.94)
        self.root.configure(bg="#111827")

        self._position_shelf()
        self._build_shelf()
        self._setup_tray()
        self._tick_clock()

    def _position_shelf(self):
        sw = self.root.winfo_screenwidth()
        sh = self.root.winfo_screenheight()
        shelf_w = min(sw - 40, 880)
        shelf_h = 54
        x = (sw - shelf_w) // 2
        y = sh - shelf_h - 46  # Sits cleanly right above Windows taskbar
        self.root.geometry(f"{shelf_w}x{shelf_h}+{x}+{y}")

    def _setup_tray(self):
        def toggle_bar(icon, item):
            self.root.after(0, self._toggle_visibility)

        def quit_app(icon, item):
            icon.stop()
            self.root.after(0, self.root.destroy)

        img = Image.open(self.icon_file) if os.path.exists(self.icon_file) else Image.new("RGB", (64, 64), "#0284C7")
        menu = pystray.Menu(
            pystray.MenuItem("Show / Hide ChromeOS Shelf", toggle_bar, default=True),
            pystray.MenuItem("Exit Launcher", quit_app),
        )
        self.tray = pystray.Icon("ChromeOSLauncher", img, "ChromeOS Launcher Pro", menu)
        threading.Thread(target=self.tray.run, daemon=True).start()

    def _toggle_visibility(self):
        if self.root.state() == "withdrawn":
            self.root.deiconify()
        else:
            self.root.withdraw()

    def _build_shelf(self):
        for w in self.root.winfo_children():
            w.destroy()

        bar = tk.Frame(self.root, bg="#111827", highlightbackground="#374151", highlightthickness=1)
        bar.pack(fill="both", expand=True)

        # Left: ChromeOS Circle Launcher Button
        launcher_btn = tk.Button(
            bar,
            text="◎",
            bg="#1F2937",
            fg="#38BDF8",
            activebackground="#374151",
            activeforeground="white",
            font=("Segoe UI", 15, "bold"),
            relief="flat",
            width=3,
            cursor="hand2",
            command=self.toggle_drawer,
        )
        launcher_btn.pack(side="left", padx=(8, 10), pady=6)

        # Center: Pinned App Icons
        apps_frame = tk.Frame(bar, bg="#111827")
        apps_frame.pack(side="left", fill="y", pady=6)

        for item in self.engine.apps[:9]:
            btn = tk.Button(
                apps_frame,
                text=f"{item['icon']} {item['name']}",
                bg="#1F2937",
                fg="#F9FAFB",
                activebackground=item["color"],
                activeforeground="white",
                font=("Segoe UI", 9, "bold"),
                relief="flat",
                padx=10,
                cursor="hand2",
                command=lambda it=item: self.engine.launch_item(it),
            )
            btn.pack(side="left", padx=3, fill="y")

        # Right: ChromeOS Status Pill (Time + Battery + RAM + Hide)
        right_pill = tk.Frame(bar, bg="#1F2937", padx=10)
        right_pill.pack(side="right", padx=8, pady=6, fill="y")

        hide_btn = tk.Button(
            right_pill,
            text="—",
            bg="#1F2937",
            fg="#9CA3AF",
            font=("Segoe UI", 9, "bold"),
            relief="flat",
            cursor="hand2",
            command=self.root.withdraw,
        )
        hide_btn.pack(side="right", padx=(6, 0))

        self.clock_lbl = tk.Label(right_pill, text="12:00 PM", bg="#1F2937", fg="#FFFFFF", font=("Segoe UI", 9, "bold"))
        self.clock_lbl.pack(side="right", padx=6)

        self.stat_lbl = tk.Label(right_pill, text="RAM 40%", bg="#1F2937", fg="#93C5FD", font=("Segoe UI", 8, "bold"))
        self.stat_lbl.pack(side="right", padx=4)

    def _tick_clock(self):
        now = datetime.datetime.now().strftime("%I:%M %p")
        self.clock_lbl.config(text=now)
        self.stat_lbl.config(text=self.engine.get_status())
        self.root.after(2000, self._tick_clock)

    def toggle_drawer(self):
        if self.drawer_win and tk.Toplevel.winfo_exists(self.drawer_win):
            self.drawer_win.destroy()
            self.drawer_win = None
            return

        dw = tk.Toplevel(self.root)
        self.drawer_win = dw
        dw.overrideredirect(True)
        dw.attributes("-topmost", True)
        dw.attributes("-alpha", 0.96)
        dw.configure(bg="#1E293B")

        sw = self.root.winfo_screenwidth()
        sh = self.root.winfo_screenheight()
        w, h = 520, 380
        dw.geometry(f"{w}x{h}+{(sw - w)//2}+{sh - h - 110}")

        box = tk.Frame(dw, bg="#1E293B", highlightbackground="#475569", highlightthickness=1)
        box.pack(fill="both", expand=True)

        # Search Bar inside Drawer
        top = tk.Frame(box, bg="#1E293B")
        top.pack(fill="x", padx=16, pady=(14, 10))
        tk.Label(top, text="🔍", bg="#1E293B", fg="#38BDF8", font=("Segoe UI", 12)).pack(side="left")

        search_var = tk.StringVar()
        entry = tk.Entry(top, textvariable=search_var, bg="#0F172A", fg="white", insertbackground="white", font=("Segoe UI", 11), relief="flat")
        entry.pack(side="left", fill="x", expand=True, padx=8, ipady=5)
        entry.focus_set()

        tk.Button(top, text="✕", bg="#334155", fg="white", font=("Segoe UI", 9, "bold"), relief="flat", padx=8, command=dw.destroy).pack(side="right")

        # App Grid
        grid_frame = tk.Frame(box, bg="#1E293B")
        grid_frame.pack(fill="both", expand=True, padx=16, pady=4)

        def render_grid(*args):
            for child in grid_frame.winfo_children():
                child.destroy()
            q = search_var.get().lower().strip()
            filtered = [a for a in self.engine.apps if q in a["name"].lower()]
            for idx, item in enumerate(filtered[:12]):
                r, c = divmod(idx, 4)
                b = tk.Button(
                    grid_frame,
                    text=f"{item['icon']}\n{item['name']}",
                    bg="#0F172A",
                    fg="white",
                    activebackground=item["color"],
                    font=("Segoe UI", 9, "bold"),
                    width=12,
                    height=3,
                    relief="flat",
                    cursor="hand2",
                    command=lambda it=item: (dw.destroy(), self.engine.launch_item(it)),
                )
                b.grid(row=r, column=c, padx=6, pady=6)

        search_var.trace_add("write", render_grid)
        render_grid()

        # Bottom Controls (Add Website / Add EXE / Power)
        bottom = tk.Frame(box, bg="#0F172A", pady=10, padx=14)
        bottom.pack(fill="x", side="bottom")

        tk.Button(bottom, text="+ Add Website", bg="#0284C7", fg="white", font=("Segoe UI", 8, "bold"), relief="flat", padx=10, pady=4, command=self._add_web_dialog).pack(side="left", padx=4)
        tk.Button(bottom, text="+ Add PC App", bg="#059669", fg="white", font=("Segoe UI", 8, "bold"), relief="flat", padx=10, pady=4, command=self._add_exe_dialog).pack(side="left", padx=4)

        tk.Button(bottom, text="⏻ Shutdown", bg="#DC2626", fg="white", font=("Segoe UI", 8, "bold"), relief="flat", padx=8, pady=4, command=lambda: self.engine.system_action("shutdown")).pack(side="right", padx=3)
        tk.Button(bottom, text="🔒 Lock", bg="#334155", fg="white", font=("Segoe UI", 8, "bold"), relief="flat", padx=8, pady=4, command=lambda: self.engine.system_action("lock")).pack(side="right", padx=3)

    def _add_web_dialog(self):
        if self.drawer_win:
            self.drawer_win.destroy()
        name = simpledialog.askstring("Add Web App", "App Name (e.g. Facebook):")
        if not name:
            return
        url = simpledialog.askstring("Add Web App", "Website URL (e.g. https://facebook.com):")
        if url:
            if not url.startswith(("http://", "https://")):
                url = "https://" + url
            self.engine.add_custom_app(name, url)
            self._build_shelf()

    def _add_exe_dialog(self):
        if self.drawer_win:
            self.drawer_win.destroy()
        exe = filedialog.askopenfilename(title="Select Program (.exe)", filetypes=[("Programs", "*.exe")])
        if exe:
            name = os.path.splitext(os.path.basename(exe))[0]
            self.engine.add_custom_app(name, exe)
            self._build_shelf()

if __name__ == "__main__":
    root = tk.Tk()
    app = ChromeOSLauncherPro(root)
    root.mainloop()
