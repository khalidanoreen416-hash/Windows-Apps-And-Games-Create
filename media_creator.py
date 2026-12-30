import os
import sys
import threading
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from PIL import Image
import pystray
from media_engine import MediaEngine

def resource_path(relative_path):
    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)

class MediaCreatorPro:
    def __init__(self, root):
        self.root = root
        self.root.title("Bulk Video & Image Creator Pro")
        self.root.geometry("560x450")
        self.root.resizable(False, False)
        self.root.configure(bg="#F3F4F6")

        self.icon_file = resource_path("media.ico")
        if os.path.exists(self.icon_file):
            self.root.iconbitmap(self.icon_file)

        self.root.protocol("WM_DELETE_WINDOW", self.hide_to_tray)
        self.engine = MediaEngine()
        self.selected_files = []
        self.music_file = ""

        self._build_ui()
        self._setup_tray()

    def _setup_tray(self):
        def show_win(icon, item):
            self.root.after(0, self.show_from_tray)

        def quit_app(icon, item):
            icon.stop()
            self.root.after(0, self.root.destroy)

        img = Image.open(self.icon_file) if os.path.exists(self.icon_file) else Image.new("RGB", (64, 64), "#D97706")
        menu = pystray.Menu(
            pystray.MenuItem("Open Media Creator Pro", show_win, default=True),
            pystray.MenuItem("Exit", quit_app),
        )
        self.tray = pystray.Icon("MediaCreatorPro", img, "Bulk Video & Image Creator Pro", menu)
        threading.Thread(target=self.tray.run, daemon=True).start()

    def hide_to_tray(self):
        self.root.withdraw()

    def show_from_tray(self):
        self.root.deiconify()
        self.root.lift()

    def _build_ui(self):
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Amber.Horizontal.TProgressbar", thickness=14, troughcolor="#E5E7EB", background="#D97706", bordercolor="#E5E7EB")

        header = tk.Frame(self.root, bg="#D97706", height=54)
        header.pack(fill="x")
        header.pack_propagate(False)
        tk.Label(header, text="🎬 Bulk Video & Image Creator Pro", bg="#D97706", fg="white", font=("Segoe UI", 13, "bold")).pack(side="left", padx=18)
        tk.Label(header, text="Offline Shorts Maker", bg="#D97706", fg="#FEF3C7", font=("Segoe UI", 9, "bold")).pack(side="right", padx=18)

        card = tk.Frame(self.root, bg="white", bd=1, relief="solid", highlightbackground="#E5E7EB", highlightthickness=1)
        card.pack(fill="both", expand=True, padx=16, pady=14)

        # File Selection Row
        f_row = tk.Frame(card, bg="white")
        f_row.pack(fill="x", padx=16, pady=(14, 6))
        tk.Button(f_row, text="📂 Select Product Photos", bg="#1E293B", fg="white", font=("Segoe UI", 9, "bold"), relief="flat", padx=14, pady=6, cursor="hand2", command=self.pick_images).pack(side="left")
        self.files_lbl = tk.Label(f_row, text="No photos selected (JPG, PNG, WEBP)", bg="white", fg="#6B7280", font=("Segoe UI", 9))
        self.files_lbl.pack(side="left", padx=10)

        # Music Selection Row
        m_row = tk.Frame(card, bg="white")
        m_row.pack(fill="x", padx=16, pady=4)
        tk.Button(m_row, text="🎵 Add Background MP3 (Optional)", bg="#E5E7EB", fg="#111827", font=("Segoe UI", 9, "bold"), relief="flat", padx=12, pady=4, cursor="hand2", command=self.pick_music).pack(side="left")
        self.music_lbl = tk.Label(m_row, text="No audio selected", bg="white", fg="#6B7280", font=("Segoe UI", 9))
        self.music_lbl.pack(side="left", padx=10)

        # Banner Text Inputs
        grid = tk.Frame(card, bg="white")
        grid.pack(fill="x", padx=16, pady=(10, 4))

        col1 = tk.Frame(grid, bg="white")
        col1.pack(side="left", fill="x", expand=True, padx=(0, 6))
        tk.Label(col1, text="Top Title (Leave blank = Auto Filename)", bg="white", fg="#374151", font=("Segoe UI", 8, "bold")).pack(anchor="w")
        self.title_var = tk.StringVar()
        tk.Entry(col1, textvariable=self.title_var, bg="#F9FAFB", font=("Segoe UI", 9), relief="solid", bd=1).pack(fill="x", ipady=3, pady=2)

        col2 = tk.Frame(grid, bg="white")
        col2.pack(side="right", fill="x", expand=True, padx=(6, 0))
        tk.Label(col2, text="Price / Watermark Banner", bg="white", fg="#374151", font=("Segoe UI", 8, "bold")).pack(anchor="w")
        self.price_var = tk.StringVar(value="Order Now • Cash on Delivery")
        tk.Entry(col2, textvariable=self.price_var, bg="#F9FAFB", font=("Segoe UI", 9), relief="solid", bd=1).pack(fill="x", ipady=3, pady=2)

        # Output Folder & Duration
        out_row = tk.Frame(card, bg="white")
        out_row.pack(fill="x", padx=16, pady=(8, 4))
        default_out = os.path.join(os.path.expanduser("~"), "Videos", "ProLite_Shorts")
        self.out_var = tk.StringVar(value=default_out)
        tk.Entry(out_row, textvariable=self.out_var, bg="#F9FAFB", font=("Segoe UI", 9), relief="solid", bd=1).pack(side="left", fill="x", expand=True, ipady=3)
        tk.Button(out_row, text="Folder...", bg="#E5E7EB", fg="#111827", font=("Segoe UI", 8, "bold"), relief="flat", padx=8, command=self.pick_out_folder).pack(side="left", padx=6, ipady=2)

        self.dur_var = tk.IntVar(value=5)
        ttk.Combobox(out_row, textvariable=self.dur_var, values=(3, 5, 8, 10, 15), width=4, state="readonly").pack(side="right")
        tk.Label(out_row, text="Sec:", bg="white", fg="#374151", font=("Segoe UI", 8, "bold")).pack(side="right", padx=4)

        # Progress Bar
        self.progress = ttk.Progressbar(card, orient="horizontal", mode="determinate", style="Amber.Horizontal.TProgressbar")
        self.progress.pack(fill="x", padx=16, pady=(12, 4))

        self.status_lbl = tk.Label(card, text="Ready — Select photos to generate 9:16 Reels or optimize images", bg="white", fg="#6B7280", font=("Segoe UI", 9))
        self.status_lbl.pack(anchor="w", padx=16)

        # Action Buttons
        btns = tk.Frame(card, bg="white")
        btns.pack(fill="x", padx=16, pady=(12, 10))

        self.vid_btn = tk.Button(btns, text="🎬 Create 9:16 Shorts Videos", bg="#D97706", fg="white", activebackground="#B45309", activeforeground="white", font=("Segoe UI", 10, "bold"), relief="flat", pady=8, cursor="hand2", command=self.start_video_batch)
        self.vid_btn.pack(side="left", fill="x", expand=True, padx=(0, 6))

        self.img_btn = tk.Button(btns, text="🖼 Batch Resize & Watermark", bg="#0284C7", fg="white", activebackground="#0369A1", activeforeground="white", font=("Segoe UI", 9, "bold"), relief="flat", pady=8, cursor="hand2", command=self.start_image_batch)
        self.img_btn.pack(side="right", fill="x", expand=True, padx=(6, 0))

    def pick_images(self):
        files = filedialog.askopenfilenames(
            title="Select Product Photos",
            filetypes=[("Image Files", "*.jpg *.jpeg *.png *.webp *.bmp")]
        )
        if files:
            self.selected_files = list(files)
            self.files_lbl.config(text=f"{len(self.selected_files)} photo(s) selected", fg="#059669")

    def pick_music(self):
        f = filedialog.askopenfilename(title="Select Background MP3", filetypes=[("Audio Files", "*.mp3 *.wav *.m4a")])
        if f:
            self.music_file = f
            self.music_lbl.config(text=os.path.basename(f)[:30], fg="#059669")

    def pick_out_folder(self):
        d = filedialog.askdirectory()
        if d:
            self.out_var.set(d)

    def start_video_batch(self):
        if not self.selected_files:
            messagebox.showwarning("No Photos", "Please select at least 1 product photo first!")
            return
        self.vid_btn.config(state="disabled")
        self.img_btn.config(state="disabled")
        self.progress["value"] = 0

        def _worker():
            def on_prog(curr, tot, name):
                pct = (curr / tot) * 100
                self.root.after(0, lambda: self._update_prog(pct, f"Rendered {curr}/{tot}: {name}_Shorts.mp4"))

            created = self.engine.create_shorts_videos(
                self.selected_files,
                self.out_var.get(),
                duration_sec=self.dur_var.get(),
                title_text=self.title_var.get(),
                price_text=self.price_var.get(),
                music_path=self.music_file,
                on_progress=on_prog,
            )
            self.root.after(0, lambda: self._finish(f"Done! Created {created} vertical video(s) in {self.out_var.get()}"))

        threading.Thread(target=_worker, daemon=True).start()

    def start_image_batch(self):
        if not self.selected_files:
            messagebox.showwarning("No Photos", "Please select at least 1 photo first!")
            return
        self.vid_btn.config(state="disabled")
        self.img_btn.config(state="disabled")

        def _worker():
            count = self.engine.batch_convert_images(
                self.selected_files,
                self.out_var.get(),
                watermark=self.price_var.get(),
            )
            self.root.after(0, lambda: self._finish(f"Done! Optimized {count} image(s) in {self.out_var.get()}"))

        threading.Thread(target=_worker, daemon=True).start()

    def _update_prog(self, pct, msg):
        self.progress["value"] = pct
        self.status_lbl.config(text=msg, fg="#D97706")

    def _finish(self, msg):
        self.progress["value"] = 100
        self.status_lbl.config(text=msg, fg="#059669")
        self.vid_btn.config(state="normal")
        self.img_btn.config(state="normal")
        messagebox.showinfo("Completed", msg)

if __name__ == "__main__":
    root = tk.Tk()
    app = MediaCreatorPro(root)
    root.mainloop()
