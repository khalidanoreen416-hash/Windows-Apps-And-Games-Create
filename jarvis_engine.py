import os
import datetime
import subprocess
import webbrowser
import ctypes
import threading
import pyttsx3
import psutil

class JarvisEngine:
    def __init__(self, on_reply):
        self.on_reply = on_reply
        self.voice_enabled = True
        self._speak_lock = threading.Lock()

    def speak(self, text):
        self.on_reply(text)
        if not self.voice_enabled:
            return

        def _tts():
            with self._speak_lock:
                try:
                    engine = pyttsx3.init()
                    engine.setProperty("rate", 170)
                    engine.say(text)
                    engine.runAndWait()
                    engine.stop()
                except Exception:
                    pass

        threading.Thread(target=_tts, daemon=True).start()

    def process_command(self, raw_cmd):
        cmd = raw_cmd.lower().strip()
        if not cmd:
            return

        # 1. Greetings & Status
        if any(w in cmd for w in ("hello", "hi", "salam", "jarvis", "hey")):
            self.speak("Hello! Jarvis Pro is online and ready to control your PC.")

        elif "time" in cmd or "waqt" in cmd:
            now = datetime.datetime.now().strftime("%I:%M %p")
            self.speak(f"The current time is {now}.")

        elif "date" in cmd or "tareekh" in cmd:
            today = datetime.datetime.now().strftime("%B %d, %Y")
            self.speak(f"Today's date is {today}.")

        # 2. System Info (RAM / Battery / CPU)
        elif "ram" in cmd or "memory" in cmd:
            mem = psutil.virtual_memory()
            free_mb = mem.available / (1024 * 1024)
            self.speak(f"Memory usage is {mem.percent} percent, with {free_mb:.0f} megabytes free.")

        elif "battery" in cmd:
            bat = psutil.sensors_battery()
            if bat:
                state = "charging" if bat.power_plugged else "on battery"
                self.speak(f"Battery is at {bat.percent} percent and currently {state}.")
            else:
                self.speak("No battery detected. You are running on AC power.")

        # 3. Open Apps
        elif "chrome" in cmd:
            self.speak("Opening Google Chrome.")
            os.system("start chrome")

        elif "notepad" in cmd:
            self.speak("Opening Notepad.")
            subprocess.Popen(("notepad.exe",))

        elif "calculator" in cmd or "calc" in cmd:
            self.speak("Opening Calculator.")
            subprocess.Popen(("calc.exe",))

        elif "cmd" in cmd or "terminal" in cmd or "command prompt" in cmd:
            self.speak("Opening Command Prompt.")
            os.system("start cmd")

        elif "explorer" in cmd or "my computer" in cmd or "this pc" in cmd:
            self.speak("Opening File Explorer.")
            subprocess.Popen(("explorer.exe",))

        elif "task manager" in cmd:
            self.speak("Opening Task Manager.")
            os.system("start taskmgr")

        elif "control panel" in cmd:
            self.speak("Opening Control Panel.")
            os.system("start control")

        # 4. Websites & Search
        elif "youtube" in cmd:
            self.speak("Opening YouTube in your browser.")
            webbrowser.open("https://youtube.com")

        elif "google" in cmd and "search" not in cmd:
            self.speak("Opening Google.")
            webbrowser.open("https://google.com")

        elif cmd.startswith("search "):
            query = cmd.replace("search ", "", 1).strip()
            self.speak(f"Searching Google for {query}.")
            webbrowser.open(f"https://google.com{query}")

        # 5. Volume Control (Windows Virtual Key Codes)
        elif "mute" in cmd:
            ctypes.windll.user32.keybd_event(0xAD, 0, 0, 0)
            self.speak("Audio muted or unmuted.")

        elif "volume up" in cmd or "awaz barhao" in cmd:
            for _ in range(5):
                ctypes.windll.user32.keybd_event(0xAF, 0, 0, 0)
            self.speak("Volume increased.")

        elif "volume down" in cmd or "awaz kam" in cmd:
            for _ in range(5):
                ctypes.windll.user32.keybd_event(0xAE, 0, 0, 0)
            self.speak("Volume decreased.")

        # 6. Power Controls
        elif "lock pc" in cmd or "lock screen" in cmd:
            self.speak("Locking your computer now.")
            ctypes.windll.user32.LockWorkStation()

        elif "shutdown" in cmd:
            self.speak("Shutting down PC in 10 seconds. Say or type abort to cancel.")
            os.system("shutdown /s /t 10")

        elif "restart" in cmd:
            self.speak("Restarting PC in 10 seconds. Say or type abort to cancel.")
            os.system("shutdown /r /t 10")

        elif "abort" in cmd or "cancel shutdown" in cmd:
            os.system("shutdown /a")
            self.speak("System shutdown cancelled.")

        else:
            self.speak("Command not recognized. Try: Open Chrome, Check RAM, Volume Up, or Lock PC.")
