import os
import sys
import shutil
import subprocess
import webbrowser

def resource_path(relative_path):
    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)

def launch_3d_game():
    game_html = resource_path("game-3d-racer.html")
    file_url = "file:///" + game_html.replace("\\", "/")

    browsers = [
        os.path.join(os.environ.get("ProgramFiles(x86)", ""), "Microsoft", "Edge", "Application", "msedge.exe"),
        os.path.join(os.environ.get("ProgramFiles", ""), "Microsoft", "Edge", "Application", "msedge.exe"),
        os.path.join(os.environ.get("ProgramFiles", ""), "Google", "Chrome", "Application", "chrome.exe"),
        os.path.join(os.environ.get("ProgramFiles(x86)", ""), "Google", "Chrome", "Application", "chrome.exe"),
        shutil.which("msedge") or "",
        shutil.which("chrome") or "",
    ]

    for b in browsers:
        if b and os.path.exists(b):
            subprocess.Popen([b, f"--app={file_url}", "--window-size=1100,680"])
            return

    webbrowser.open(file_url)

if __name__ == "__main__":
    launch_3d_game()
