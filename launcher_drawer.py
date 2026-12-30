import os
import subprocess
import tkinter as tk
from tkinter import simpledialog, filedialog

class ChromeOSDrawer:
    def __init__(self, root, engine, icon_cache, refresh_shelf_cb):
        self.root = root
        self.engine = engine
        self.icon_cache = icon_cache
        self.refresh_shelf = refresh_shelf_cb
        self.win = None

    def close(self):
        if self.win and tk.Toplevel.winfo_exists(self.win):
            self.win.destroy()
            self.win = None

    def open(self):
        t = self.engine.get_theme()
        dw = tk.Toplevel(self.root)
        self.win = dw
        dw.overrideredirect(True)
        dw.attributes("-topmost", True)
        dw.attributes("-alpha", 0.98)
        dw.configure(bg=t["shelf_bg"])

        sh = self.root.winfo_screenheight()
        w, h = 540, 420
        dw.geometry(f"{w}x{h}+18+{sh - h - 72}")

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
                self.close()
                url = "https://google.com" + q
                if self.engine.browser_path:
                    subprocess.Popen([self.engine.browser_path, url])
                else:
                    os.system(f'start "" "{url}"')

        entry.bind("<Return>", on_enter)
        tk.Button(search_wrap, text="✕", bg=t["pill_bg"], fg=t["subtext"], font=("Segoe UI", 10, "bold"), relief="flat", command=self.close).pack(side="right")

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
                    w_item.bind("<Button-1>", lambda e, it=item: (self.close(), self.engine.launch_item(it)))

        search_var.trace_add("write", render_grid)
        render_grid()

        footer = tk.Frame(box, bg=t["footer_bg"], pady=10, padx=18)
        footer.pack(fill="x", side="bottom")
        tk.Button(footer, text="+ Pin Web App", bg=t["btn_primary"], fg="white", font=("Segoe UI", 9, "bold"), relief="flat", padx=12, pady=4, cursor="hand2", command=self.add_web_dialog).pack(side="left", padx=(0, 8))
        tk.Button(footer, text="+ Pin Windows App", bg=t["pill_bg"], fg=t["text"], font=("Segoe UI", 9, "bold"), relief="flat", padx=12, pady=4, cursor="hand2", command=self.add_exe_dialog).pack(side="left")

    def add_web_dialog(self):
        self.close()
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
        self.close()
        exe = filedialog.askopenfilename(title="Select Windows App (.exe)", filetypes=[("Programs", "*.exe")])
        if exe:
            name = os.path.splitext(os.path.basename(exe))[0]
            self.engine.add_custom_app(name, exe)
            self.refresh_shelf()
