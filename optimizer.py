import os
import sys
import threading
import tkinter as tk
from tkinter import ttk, messagebox
from PIL import Image
import pystray
from optimizer_engine import OptimizerEngine

def resource_path(relative_path):
    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)

class RamOptimizerPro:
    def __init__(self, root):
        self.root = root
        self.root.title("RAM & System Optimizer Pro")
        self.root.geometry("520x370")
        self.root.resizable(False, False)
        self.root.configure(bg="#F3F4F6")

        self.icon_file = resource_path("optimizer.ico")
        if os.path.exists(self.icon_file):
            self.root.iconbitmap(self.icon_file)

        self.root.protocol("WM_DELETE_WINDOW", self.hide_to_tray)
        self.engine = OptimizerEngine()

        self._build_ui()
        self._setup_tray()
        self._refresh_stats()

    def _setup_tray(self):
        def show_win(icon, item):
            self.root.after(0, self.show_from_tray)

        def quick_boost(icon, item):
            self.root.after(0, self.run_boost)

        def quit_app(icon, item):
            icon.stop()
            self.root.after(0, self.root.destroy)

        img = Image.open(self.icon_file) if os.path.exists(self.icon_file) else Image.new("RGB", (64, 64), "#10B981")
        menu = pystray.Menu(
            pystray.MenuItem("Open Optimizer", show_win, default=True),
            pystray.MenuItem("⚡ Quick Boost RAM", quick_boost),
            pystray.MenuItem("Exit", quit_app),
        )
        self.tray = pystray.Icon("RamOptimizerPro", img, "RAM Optimizer Pro", menu)
        threading.Thread(target=self.tray.run, daemon=True).start()

    def hide_to_tray(self):
        self.root.withdraw()

    def show_from_tray(self):
        self.root.deiconify()
        self.root.lift()

    def _build_ui(self):
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Green.Horizontal.TProgressbar", thickness=18, troughcolor="#E5E7EB", background="#10B981", bordercolor="#E5E7EB")

        header = tk.Frame(self.root, bg="#059669", height=54)
        header.pack(fill="x")
        header.pack_propagate(False)
        tk.Label(header, text="🚀 RAM & System Optimizer Pro", bg="#059669", fg="white", font=("Segoe UI", 13, "bold")).pack(side="left", padx=18)
        tk.Label(header, text="2GB RAM Edition", bg="#059669", fg="#D1FAE5", font=("Segoe UI", 9, "bold")).pack(side="right", padx=18)

        card = tk.Frame(self.root, bg="white", bd=1, relief="solid", highlightbackground="#E5E7EB", highlightthickness=1)
        card.pack(fill="both", expand=True, padx=16, pady=14)

        # RAM Usage Header
        top_info = tk.Frame(card, bg="white")
        top_info.pack(fill="x", padx=18, pady=(16, 4))
        self.ram_title = tk.Label(top_info, text="Memory Usage: 0%", bg="white", fg="#111827", font=("Segoe UI", 11, "bold"))
        self.ram_title.pack(side="left")
        self.cpu_label = tk.Label(top_info, text="CPU: 0%", bg="white", fg="#6B7280", font=("Segoe UI", 10, "bold"))
        self.cpu_label.pack(side="right")

        self.ram_bar = ttk.Progressbar(card, orient="horizontal", mode="determinate", style="Green.Horizontal.TProgressbar")
        self.ram_bar.pack(fill="x", padx=18, pady=6)

        self.ram_detail = tk.Label(card, text="Used: 0 MB  |  Available: 0 MB  |  Total: 0 MB", bg="white", fg="#4B5563", font=("Segoe UI", 9))
        self.ram_detail.pack(anchor="w", padx=18, pady=(2, 14))

        # Action Buttons Grid
        btn_grid = tk.Frame(card, bg="white")
        btn_grid.pack(fill="x", padx=18, pady=4)

        self.boost_btn = tk.Button(btn_grid, text="⚡ Boost RAM Now", bg="#10B981", fg="white", activebackground="#059669", activeforeground="white", font=("Segoe UI", 10, "bold"), relief="flat", pady=10, cursor="hand2", command=self.run_boost)
        self.boost_btn.pack(fill="x", pady=4)

        row2 = tk.Frame(btn_grid, bg="white")
        row2.pack(fill="x", pady=4)

        self.clean_btn = tk.Button(row2, text="🧹 Clean Junk & Temp", bg="#0284C7", fg="white", activebackground="#0369A1", activeforeground="white", font=("Segoe UI", 9, "bold"), relief="flat", pady=8, cursor="hand2", command=self.run_clean)
        self.clean_btn.pack(side="left", fill="x", expand=True, padx=(0, 5))

        self.game_btn = tk.Button(row2, text="🎮 Activate Game Mode", bg="#7C3AED", fg="white", activebackground="#6D28D9", activeforeground="white", font=("Segoe UI", 9, "bold"), relief="flat", pady=8, cursor="hand2", command=self.run_gamemode)
        self.game_btn.pack(side="right", fill="x", expand=True, padx=(5, 0))

        self.status_label = tk.Label(card, text="Ready — Click Boost RAM to free background memory", bg="white", fg="#059669", font=("Segoe UI", 9, "bold"))
        self.status_label.pack(anchor="w", padx=18, pady=(12, 6))

    def _refresh_stats(self):
        stats = self.engine.get_system_stats()
        pct = stats["percent"]
        self.ram_bar["value"] = pct
        self.ram_title.config(text=f"Memory Usage: {pct:.1f}%")
        self.cpu_label.config(text=f"CPU: {stats['cpu']:.0f}%")
        self.ram_detail.config(
            text=f"Used: {stats['used_mb']:.0f} MB   •   Free: {stats['free_mb']:.0f} MB   •   Total: {stats['total_mb']:.0f} MB"
        )
        self.root.after(1500, self._refresh_stats)

    def run_boost(self):
        self.status_label.config(text="Optimizing RAM working sets...", fg="#0284C7")
        self.root.update()
        freed_mb, count = self.engine.boost_ram()
        self.status_label.config(text=f"Done! Freed {freed_mb:.1f} MB RAM across {count} background processes.", fg="#059669")

    def run_clean(self):
        self.status_label.config(text="Cleaning Windows Temp & Prefetch junk...", fg="#0284C7")
        self.root.update()
        files, mb = self.engine.clean_junk_files()
        self.status_label.config(text=f"Cleaned {files} junk files ({mb:.1f} MB disk space recovered).", fg="#059669")

    def run_gamemode(self):
        closed = self.engine.activate_game_mode()
        freed_mb, _ = self.engine.boost_ram()
        self.status_label.config(text=f"Game Mode ON! Closed {closed} heavy apps & freed {freed_mb:.1f} MB RAM.", fg="#7C3AED")

if __name__ == "__main__":
    root = tk.Tk()
    app = RamOptimizerPro(root)
    root.mainloop()
