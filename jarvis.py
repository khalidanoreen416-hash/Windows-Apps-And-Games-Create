import os
import sys
import threading
import tkinter as tk
from PIL import Image
import pystray
from jarvis_engine import JarvisEngine

def resource_path(relative_path):
    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)

class JarvisAssistantPro:
    def __init__(self, root):
        self.root = root
        self.root.title("Jarvis AI Assistant Pro")
        self.root.geometry("540x420")
        self.root.resizable(False, False)
        self.root.configure(bg="#0F172A")

        self.icon_file = resource_path("jarvis.ico")
        if os.path.exists(self.icon_file):
            self.root.iconbitmap(self.icon_file)

        self.root.protocol("WM_DELETE_WINDOW", self.hide_to_tray)
        self.engine = JarvisEngine(on_reply=self.display_reply)

        self._build_ui()
        self._setup_tray()
        self.engine.speak("Jarvis Assistant Pro is ready.")

    def _setup_tray(self):
        def show_win(icon, item):
            self.root.after(0, self.show_from_tray)

        def quit_app(icon, item):
            icon.stop()
            self.root.after(0, self.root.destroy)

        img = Image.open(self.icon_file) if os.path.exists(self.icon_file) else Image.new("RGB", (64, 64), "#7C3AED")
        menu = pystray.Menu(
            pystray.MenuItem("Open Jarvis Pro", show_win, default=True),
            pystray.MenuItem("Exit", quit_app),
        )
        self.tray = pystray.Icon("JarvisAssistantPro", img, "Jarvis AI Assistant Pro", menu)
        threading.Thread(target=self.tray.run, daemon=True).start()

    def hide_to_tray(self):
        self.root.withdraw()

    def show_from_tray(self):
        self.root.deiconify()
        self.root.lift()

    def _build_ui(self):
        header = tk.Frame(self.root, bg="#7C3AED", height=54)
        header.pack(fill="x")
        header.pack_propagate(False)
        tk.Label(header, text="🤖 Jarvis AI Assistant Pro", bg="#7C3AED", fg="white", font=("Segoe UI", 13, "bold")).pack(side="left", padx=18)

        self.voice_btn = tk.Button(header, text="🔊 Voice: ON", bg="#5B21B6", fg="white", font=("Segoe UI", 9, "bold"), relief="flat", padx=10, cursor="hand2", command=self.toggle_voice)
        self.voice_btn.pack(side="right", padx=16, pady=12)

        # Chat / Console Log Box
        log_frame = tk.Frame(self.root, bg="#1E293B", bd=1, relief="solid", highlightbackground="#334155", highlightthickness=1)
        log_frame.pack(fill="both", expand=True, padx=16, pady=(14, 10))

        self.chat_box = tk.Text(log_frame, bg="#1E293B", fg="#E2E8F0", font=("Segoe UI", 10), relief="flat", wrap="word", state="disabled", padx=12, pady=10)
        self.chat_box.pack(fill="both", expand=True)

        # Quick Command Chips
        chips = tk.Frame(self.root, bg="#0F172A")
        chips.pack(fill="x", padx=16, pady=(0, 10))

        quick_cmds = (
            ("🌐 Chrome", "open chrome"),
            ("📊 Check RAM", "check ram"),
            ("🔊 Vol +", "volume up"),
            ("🔇 Mute", "mute"),
            ("🔒 Lock PC", "lock pc"),
        )
        for label, cmd in quick_cmds:
            tk.Button(
                chips,
                text=label,
                bg="#1E293B",
                fg="#C4B5FD",
                activebackground="#334155",
                activeforeground="white",
                font=("Segoe UI", 8, "bold"),
                relief="flat",
                padx=8,
                pady=4,
                cursor="hand2",
                command=lambda c=cmd: self.send_command(c),
            ).pack(side="left", padx=(0, 6))

        # Command Input Bar
        input_row = tk.Frame(self.root, bg="#0F172A")
        input_row.pack(fill="x", padx=16, pady=(0, 16))

        self.cmd_entry = tk.Entry(input_row, bg="#1E293B", fg="white", insertbackground="white", font=("Segoe UI", 10), relief="solid", bd=1)
        self.cmd_entry.pack(side="left", fill="x", expand=True, ipady=6)
        self.cmd_entry.bind("<Return>", lambda e: self.send_command())

        tk.Button(input_row, text="Send ➤", bg="#7C3AED", fg="white", activebackground="#6D28D9", activeforeground="white", font=("Segoe UI", 10, "bold"), relief="flat", padx=16, cursor="hand2", command=self.send_command).pack(side="right", padx=(8, 0), ipady=4)

    def toggle_voice(self):
        self.engine.voice_enabled = not self.engine.voice_enabled
        state = "ON" if self.engine.voice_enabled else "OFF"
        self.voice_btn.config(text=f"🔊 Voice: {state}")

    def append_log(self, sender, msg):
        self.chat_box.config(state="normal")
        self.chat_box.insert(tk.END, f"{sender}: {msg}\n\n")
        self.chat_box.see(tk.END)
        self.chat_box.config(state="disabled")

    def display_reply(self, text):
        self.root.after(0, lambda: self.append_log("🤖 Jarvis", text))

    def send_command(self, preset=None):
        text = preset if preset else self.cmd_entry.get().strip()
        if not text:
            return
        if not preset:
            self.cmd_entry.delete(0, tk.END)
        self.append_log("🧑 You", text)
        self.engine.process_command(text)

if __name__ == "__main__":
    root = tk.Tk()
    app = JarvisAssistantPro(root)
    root.mainloop()
