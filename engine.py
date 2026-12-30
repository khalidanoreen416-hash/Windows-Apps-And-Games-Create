import os
import re
import time
import threading
import urllib.parse
from http.server import BaseHTTPRequestHandler, HTTPServer
import requests

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
}

class DownloadEngine:
    def __init__(self, on_progress, on_complete, on_error, on_browser_url):
        self.on_progress = on_progress
        self.on_complete = on_complete
        self.on_error = on_error
        self.on_browser_url = on_browser_url

        self.is_downloading = False
        self.cancel_flag = False
        self.downloaded_bytes = 0
        self.lock = threading.Lock()

    def start_browser_listener(self):
        engine_ref = self

        class Handler(BaseHTTPRequestHandler):
            def _set_cors(self):
                self.send_header("Access-Control-Allow-Origin", "*")
                self.send_header("Access-Control-Allow-Methods", "GET, OPTIONS")
                self.send_header("Access-Control-Allow-Headers", "*")
                self.send_header("Access-Control-Allow-Private-Network", "true")

            def do_OPTIONS(self):
                self.send_response(204)
                self._set_cors()
                self.end_headers()

            def do_GET(self):
                parsed = urllib.parse.urlparse(self.path)
                if parsed.path == "/add":
                    params = urllib.parse.parse_qs(parsed.query)
                    url = params.get("url", ("",))[0]
                    if url:
                        engine_ref.on_browser_url(url)
                    self.send_response(200)
                    self._set_cors()
                    self.end_headers()
                    self.wfile.write(b"OK")
                elif parsed.path == "/ping":
                    self.send_response(200)
                    self._set_cors()
                    self.end_headers()
                    self.wfile.write(b"ALIVE")
                else:
                    self.send_response(404)
                    self._set_cors()
                    self.end_headers()

            def log_message(self, format, *args):
                pass

        def run_server():
            try:
                server = HTTPServer(("0.0.0.0", 45678), Handler)
                server.serve_forever()
            except Exception:
                pass

        threading.Thread(target=run_server, daemon=True).start()

    def cancel(self):
        self.cancel_flag = True

    def start(self, url, save_folder, num_threads):
        if self.is_downloading:
            return
        self.is_downloading = True
        self.cancel_flag = False
        self.downloaded_bytes = 0
        threading.Thread(
            target=self._download_manager,
            args=(url, save_folder, num_threads),
            daemon=True,
        ).start()

    def _get_filename(self, response, url):
        cd = response.headers.get("content-disposition", "")
        match = re.findall(r'filename\*?=(?:UTF-8\'\')?"?([^";\r\n]+)"?', cd, flags=re.IGNORECASE)
        if match:
            name = urllib.parse.unquote(match[0].strip())
        else:
            name = urllib.parse.unquote(url.split("/")[-1].split("?")[0]) or "downloaded_file.bin"
        return re.sub(r'[\\/*?:"<>|]', "_", name)

    def _download_chunk(self, url, start, end, filepath):
        req_headers = dict(HEADERS)
        req_headers["Range"] = f"bytes={start}-{end}"
        try:
            with requests.get(url, headers=req_headers, stream=True, timeout=30, allow_redirects=True) as r:
                r.raise_for_status()
                with open(filepath, "r+b") as f:
                    f.seek(start)
                    for chunk in r.iter_content(chunk_size=65536):
                        if self.cancel_flag:
                            return
                        if chunk:
                            f.write(chunk)
                            with self.lock:
                                self.downloaded_bytes += len(chunk)
        except Exception as e:
            self.last_error = str(e)
            self.cancel_flag = True

    def _single_thread_download(self, url, filepath):
        try:
            with requests.get(url, headers=HEADERS, stream=True, timeout=30, allow_redirects=True) as r:
                r.raise_for_status()
                with open(filepath, "wb") as f:
                    for chunk in r.iter_content(chunk_size=65536):
                        if self.cancel_flag:
                            return
                        if chunk:
                            f.write(chunk)
                            with self.lock:
                                self.downloaded_bytes += len(chunk)
        except Exception as e:
            self.last_error = str(e)
            self.cancel_flag = True

    def _download_manager(self, url, save_folder, requested_threads):
        self.last_error = ""
        try:
            # Probe URL using GET stream (works even if server blocks HEAD)
            with requests.get(url, headers=HEADERS, stream=True, timeout=20, allow_redirects=True) as probe:
                probe.raise_for_status()
                final_url = probe.url
                total_size = int(probe.headers.get("content-length", 0))
                accept_ranges = probe.headers.get("accept-ranges", "").lower()
                filename = self._get_filename(probe, final_url)

            filepath = os.path.join(save_folder, filename)

            # Verify range support safely
            can_multi = False
            if total_size > 1048576 and requested_threads > 1:
                if accept_ranges == "bytes":
                    can_multi = True
                else:
                    test_h = dict(HEADERS)
                    test_h["Range"] = "bytes=0-1"
                    with requests.get(final_url, headers=test_h, stream=True, timeout=10) as tr:
                        if tr.status_code == 206:
                            can_multi = True

            num_threads = requested_threads if can_multi else 1

            with open(filepath, "wb") as f:
                if total_size > 0 and num_threads > 1:
                    f.truncate(total_size)

            start_time = time.time()
            threads = []

            if num_threads > 1:
                part_size = total_size // num_threads
                for i in range(num_threads):
                    s = i * part_size
                    e = (total_size - 1) if (i == num_threads - 1) else (s + part_size - 1)
                    t = threading.Thread(target=self._download_chunk, args=(final_url, s, e, filepath))
                    threads.append(t)
                    t.start()
            else:
                t = threading.Thread(target=self._single_thread_download, args=(final_url, filepath))
                threads.append(t)
                t.start()

            while any(t.is_alive() for t in threads):
                if self.cancel_flag:
                    break
                elapsed = max(time.time() - start_time, 0.1)
                speed_bps = self.downloaded_bytes / elapsed
                self.on_progress(self.downloaded_bytes, total_size, speed_bps, num_threads)
                time.sleep(0.3)

            for t in threads:
                t.join()

            if self.cancel_flag:
                if os.path.exists(filepath):
                    os.remove(filepath)
                err_msg = f"Cancelled: {self.last_error[:45]}" if self.last_error else "Download Cancelled."
                self.on_error(err_msg)
            else:
                self.on_complete(filename, filepath)

        except Exception as e:
            self.on_error(f"Error: {str(e)[:55]}")
        finally:
            self.is_downloading = False
