import os
import shutil
import ctypes
import tempfile
import psutil

class OptimizerEngine:
    def get_system_stats(self):
        mem = psutil.virtual_memory()
        cpu = psutil.cpu_percent(interval=0.1)
        total_mb = mem.total / (1024 * 1024)
        used_mb = mem.used / (1024 * 1024)
        free_mb = mem.available / (1024 * 1024)
        return {
            "percent": mem.percent,
            "total_mb": total_mb,
            "used_mb": used_mb,
            "free_mb": free_mb,
            "cpu": cpu
        }

    def boost_ram(self):
        before = psutil.virtual_memory().available
        freed_processes = 0

        # Trim working set of running processes using Windows API
        psapi = ctypes.windll.psapi
        kernel32 = ctypes.windll.kernel32
        PROCESS_QUERY_INFORMATION = 0x0400
        PROCESS_SET_QUOTA = 0x0100

        for proc in psutil.process_iter(("pid", "name")):
            try:
                pid = proc.info["pid"]
                if pid <= 4:
                    continue
                handle = kernel32.OpenProcess(PROCESS_QUERY_INFORMATION | PROCESS_SET_QUOTA, False, pid)
                if handle:
                    psapi.EmptyWorkingSet(handle)
                    kernel32.CloseHandle(handle)
                    freed_processes += 1
            except Exception:
                continue

        after = psutil.virtual_memory().available
        freed_mb = max((after - before) / (1024 * 1024), 0)
        return freed_mb, freed_processes

    def clean_junk_files(self):
        temp_dirs = (
            tempfile.gettempdir(),
            os.path.join(os.environ.get("SystemRoot", "C:\\Windows"), "Temp"),
            os.path.join(os.environ.get("SystemRoot", "C:\\Windows"), "Prefetch"),
        )
        deleted_files = 0
        freed_bytes = 0

        for folder in temp_dirs:
            if not os.path.exists(folder):
                continue
            for root, dirs, files in os.walk(folder):
                for file in files:
                    fpath = os.path.join(root, file)
                    try:
                        size = os.path.getsize(fpath)
                        os.remove(fpath)
                        deleted_files += 1
                        freed_bytes += size
                    except Exception:
                        pass
                for d in dirs:
                    dpath = os.path.join(root, d)
                    try:
                        shutil.rmtree(dpath, ignore_errors=True)
                    except Exception:
                        pass

        return deleted_files, freed_bytes / (1024 * 1024)

    def activate_game_mode(self):
        # Safe non-essential background bloatware list
        bloat_targets = (
            "onedrive.exe",
            "skype.exe",
            "teams.exe",
            "cortana.exe",
            "yourphone.exe",
            "phoneexperiencehost.exe",
            "gamebar.exe",
            "spotify.exe",
            "discord.exe",
        )
        closed = 0
        for proc in psutil.process_iter(("name",)):
            try:
                pname = (proc.info["name"] or "").lower()
                if pname in bloat_targets:
                    proc.kill()
                    closed += 1
            except Exception:
                pass
        return closed
