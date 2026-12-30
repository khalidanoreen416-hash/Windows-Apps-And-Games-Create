import os
import sys
import winreg
import threading
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from PIL import Image
import pystray
from engine import DownloadEngine

def resource_path(relative_path):
    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)

def enable_windows_startup():
    try:
        exe_path = sys.executable if getattr(sys, "frozen", False) else os.path.abspath(__file__)
        key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\Microsoft\Windows\CurrentVersion\Run", 0, winreg.KEY_SET_VALUE)
        winreg.SetValueEx(key, "FastDownloaderPro", 0, winreg.REG_SZ, f'"{exe_path}" --minimized')
        winreg.CloseKey(key)
    except Exception:
        pass

class FastDownloaderPro:
    def __init__(self, root, start_minimized=False):
        self.root = root
        self.root.title("FastDownloader Pro")
        self.root.geometry("560x340")
        self.root.resizable(False, False)
        self.root.configure(bg="#F3F4F6")

        self.icon_file = resource_path("app.ico")
        if os.path.exists(self.icon_file):
            self.root.iconbitmap(self.icon_file)

        # Hide to tray instead of closing when clicking X
        self.root.protocol("WM_DELETE_WINDOW", self.hide_to_tray)

        self.engine = DownloadEngine(
            on_progress=self.update_progress,
            on_complete=self.handle_complete,
            on_error=self.handle_error,
            on_browser_url=lambda u: self.root.after(0, lambda: self.receive_from_browser(u)),
        )

        self._build_ui()
        self.auto_check_clipboard()
        self.engine.start_browser_listener()
        enable_windows_startup()
        self._setup_tray_icon()

        if start_minimized:
            self.root.withdraw()

    def _setup_tray_icon(self):
        def show_window(icon, item):
            self.root.after(0, self.show_from_tray)

        def quit_app(icon, item):
            icon.stop()
            self.root.after(0, self.root.destroy)

        image = Image.open(self.icon_file) if os.path.exists(self.icon_file) else Image.new("RGB", (64, 64), "#0078D7")
        menu = pystray.Menu(
            pystray.MenuItem("Open FastDownloader Pro", show_window, default=True),
            pystray.MenuItem("Exit Completely", quit_app),
        )
        self.tray = pystray.Icon("FastDownloaderPro", image, "FastDownloader Pro (Active)", menu)
        threading.Thread(target=self.tray.run, daemon=True).start()

    def hide_to_tray(self):
        self.root.withdraw()

    def show_from_tray(self):
        self.root.deiconify()
        self.root.lift()

    def _build_ui(self):
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("TProgressbar", thickness=14, troughcolor="#E5E7EB", background="#0078D7", bordercolor="#E5E7EB")

        header = tk.Frame(self.root, bg="#0078D7", height=54)
        header.pack(fill="x")
        header.pack_propagate(False)
        tk.Label(header, text="⚡ FastDownloader Pro", bg="#0078D7", fg="white", font=("Segoe UI", 13, "bold")).pack(side="left", padx=18)
        tk.Label(header, text="Running in Background", bg="#0078D7", fg="#DCEEFF", font=("Segoe UI", 9)).pack(side="right", padx=18)

        card = tk.Frame(self.root, bg="white", bd=1, relief="solid", highlightbackground="#E5E7EB", highlightthickness=1)
        card.pack(fill="both", expand=True, padx=16, pady=14)

        tk.Label(card, text="Download Link (URL)", bg="white", fg="#374151", font=("Segoe UI", 9, "bold")).pack(anchor="w", padx=15, pady=(12, 3))
        url_row = tk.Frame(card, bg="white")
        url_row.pack(fill="x", padx=15)

        self.url_entry = tk.Entry(url_row, font=("Segoe UI", 10), bg="#F9FAFB", relief="solid", bd=1)
        self.url_entry.pack(side="left", fill="x", expand=True, ipady=4)

        tk.Button(url_row, text="Paste", bg="#E5E7EB", fg="#111827", font=("Segoe UI", 9, "bold"), relief="flat", padx=10, cursor="hand2", command=self.paste_url).pack(side="right", padx=(6, 0), ipady=2)

        mid_row = tk.Frame(card, bg="white")
        mid_row.pack(fill="x", padx=15, pady=(12, 4))

        folder_col = tk.Frame(mid_row, bg="white")
        folder_col.pack(side="left", fill="x", expand=True)
        tk.Label(folder_col, text="Save To Folder", bg="white", fg="#374151", font=("Segoe UI", 9, "bold")).pack(anchor="w", pady=(0, 3))

        f_box = tk.Frame(folder_col, bg="white")
        f_box.pack(fill="x")
        default_dir = os.path.join(os.path.expanduser("~"), "Downloads")
        self.folder_var = tk.StringVar(value=default_dir)
        tk.Entry(f_box, textvariable=self.folder_var, font=("Segoe UI", 9), bg="#F9FAFB", relief="solid", bd=1).pack(side="left", fill="x", expand=True, ipady=3)
        tk.Button(f_box, text="...", bg="#E5E7EB", fg="#111827", font=("Segoe UI", 9, "bold"), relief="flat", padx=8, cursor="hand2", command=self.browse_folder).pack(side="right", padx=(4, 12), ipady=1)

        conn_col = tk.Frame(mid_row, bg="white")
        conn_col.pack(side="right")
        tk.Label(conn_col, text="Connections", bg="white", fg="#374151", font=("Segoe UI", 9, "bold")).pack(anchor="w", pady=(0, 3))
        self.threads_var = tk.IntVar(value=8)
        ttk.Combobox(conn_col, textvariable=self.threads_var, values=(1, 2, 4, 8, 16), width=6, state="readonly", font=("Segoe UI", 9)).pack(ipady=2)

        self.progress = ttk.Progressbar(card, orient="horizontal", mode="determinate", style="TProgressbar")
        self.progress.pack(fill="x", padx=15, pady=(14, 5))

        self.status_label = tk.Label(card, text="Ready — Closing window keeps app active in System Tray", bg="white", fg="#6B7280", font=("Segoe UI", 9))
        self.status_label.pack(anchor="w", padx=15)

        btn_row = tk.Frame(card, bg="white")
        btn_row.pack(pady=(14, 10))

        self.start_btn = tk.Button(btn_row, text="⬇ Start Download", bg="#0078D7", fg="white", activebackground="#005A9E", activeforeground="white", font=("Segoe UI", 10, "bold"), relief="flat", width=18, pady=5, cursor="hand2", command=self.start_download)
        self.start_btn.pack(side="left", padx=8)

        self.cancel_btn = tk.Button(btn_row, text="✕ Cancel", bg="#EF4444", fg="white", activebackground="#DC2626", activeforeground="white", font=("Segoe UI", 10, "bold"), relief="flat", width=12, pady=5, state="disabled", cursor="hand2", command=self.cancel_download)
        self.cancel_btn.pack(side="left", padx=8)

    def receive_from_browser(self, url):
        self.show_from_tray()
        self.url_entry.delete(0, tk.END)
        self.url_entry.insert(0, url)
        if not self.engine.is_downloading:
            self.start_download()

    def auto_check_clipboard(self):
        try:
            clip = self.root.clipboard_get().strip()
            if clip.startswith(("http://", "https://")):
                self.url_entry.insert(0, clip)
        except Exception:
            pass

    def paste_url(self):
        try:
            clip = self.root.clipboard_get().strip()
            self.url_entry.delete(0, tk.END)
            self.url_entry.insert(0, clip)
        except Exception:
            pass

    def browse_folder(self):
        folder = filedialog.askdirectory()
        if folder:
            self.folder_var.set(folder)

    def start_download(self):
        url = self.url_entry.get().strip()
        if not url.startswith(("http://", "https://")):
            messagebox.showerror("Invalid URL", "Please enter a valid HTTP or HTTPS download link!")
            return
        self.progress["value"] = 0
        self.status_label.config(text="Connecting to server...", fg="#0078D7")
        self.start_btn.config(state="disabled", bg="#9CA3AF")
        self.cancel_btn.config(state="normal")
        self.engine.start(url, self.folder_var.get(), self.threads_var.get())

    def cancel_download(self):
        self.engine.cancel()
        self.status_label.config(text="Cancelling download...", fg="#DC2626")

    def update_progress(self, downloaded, total, speed_bps, num_threads):
        speed_kb = speed_bps / 1024
        speed_str = f"{speed_kb/1024:.2f} MB/s" if speed_kb > 1024 else f"{speed_kb:.1f} KB/s"
        mb_done = downloaded / (1024 * 1024)

        if total > 0:
            percent = (downloaded / total) * 100
            mb_total = total / (1024 * 1024)
            rem_sec = int((total - downloaded) / max(speed_bps, 1))
            eta_str = f"{rem_sec//60}m {rem_sec%60}s" if rem_sec >= 60 else f"{rem_sec}s"
            text = f"{percent:.1f}%  •  {mb_done:.1f}/{mb_total:.1f} MB  •  {speed_str} ({num_threads}x)  •  ETA: {eta_str}"
        else:
            percent = 0
            text = f"Downloaded: {mb_done:.1f} MB  •  Speed: {speed_str}"

        self.root.after(0, lambda: self._apply_progress(percent, text))

    def _apply_progress(self, percent, text):
        if percent > 0:
            self.progress["value"] = percent
        self.status_label.config(text=text, fg="#111827")

    def handle_complete(self, filename, filepath):
        def _done():
            self.progress["value"] = 100
            self.status_label.config(text=f"Completed: {filename}", fg="#059669")
            self.start_btn.config(state="normal", bg="#0078D7")
            self.cancel_btn.config(state="disabled")
            messagebox.showinfo("Download Complete", f"File saved successfully:\n{filepath}")
        self.root.after(0, _done)

    def handle_error(self, message):
        def _err():
            self.status_label.config(text=message, fg="#DC2626")
            self.start_btn.config(state="normal", bg="#0078D7")
            self.cancel_btn.config(state="disabled")
        self.root.after(0, _err)

if __name__ == "__main__":
    minimized = "--minimized" in sys.argv
    root = tk.Tk()
app = FastDownloaderPro(root, start_minimized=minimized)
root.mainloop()
