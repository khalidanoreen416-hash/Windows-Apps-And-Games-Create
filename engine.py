import os
import time
import threading
import urllib.parse
from http.server import BaseHTTPRequestHandler, HTTPServer
import requests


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
            def do_GET(self):
                parsed = urllib.parse.urlparse(self.path)
                if parsed.path == "/add":
                    params = urllib.parse.parse_qs(parsed.query)
                    url = params.get("url", [""])[0]
                    if url:
                        engine_ref.on_browser_url(url)
                    self.send_response(200)
                    self.send_header("Access-Control-Allow-Origin", "*")
                    self.end_headers()
                    self.wfile.write(b"OK")
                elif parsed.path == "/ping":
                    self.send_response(200)
                    self.send_header("Access-Control-Allow-Origin", "*")
                    self.end_headers()
                    self.wfile.write(b"ALIVE")
                else:
                    self.send_response(404)
                    self.end_headers()

            def log_message(self, format, *args):
                pass

        def run_server():
            try:
                server = HTTPServer(("127.0.0.1", 45678), Handler)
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

    def _download_chunk(self, url, start, end, filepath):
        headers = {"Range": f"bytes={start}-{end}"}
        try:
            with requests.get(url, headers=headers, stream=True, timeout=25) as r:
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
        except Exception:
            self.cancel_flag = True

    def _single_thread_download(self, url, filepath):
        try:
            with requests.get(url, stream=True, timeout=25) as r:
                r.raise_for_status()
                with open(filepath, "wb") as f:
                    for chunk in r.iter_content(chunk_size=65536):
                        if self.cancel_flag:
                            return
                        if chunk:
                            f.write(chunk)
                            with self.lock:
                                self.downloaded_bytes += len(chunk)
        except Exception:
            self.cancel_flag = True

    def _download_manager(self, url, save_folder, requested_threads):
        try:
            head = requests.head(url, allow_redirects=True, timeout=15)
            total_size = int(head.headers.get("content-length", 0))
            accept_ranges = head.headers.get("accept-ranges", "none")

            filename = url.split("/")[-1].split("?")[0] or "downloaded_file.bin"
            filepath = os.path.join(save_folder, filename)

            num_threads = requested_threads if (total_size > 0 and accept_ranges == "bytes") else 1

            with open(filepath, "wb") as f:
                if total_size > 0:
                    f.truncate(total_size)

            start_time = time.time()
            threads = []

            if num_threads > 1:
                part_size = total_size // num_threads
                for i in range(num_threads):
                    s = i * part_size
                    e = (total_size - 1) if (i == num_threads - 1) else (s + part_size - 1)
                    t = threading.Thread(target=self._download_chunk, args=(url, s, e, filepath))
                    threads.append(t)
                    t.start()
            else:
                t = threading.Thread(target=self._single_thread_download, args=(url, filepath))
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
                self.on_error("Download Cancelled.")
            else:
                self.on_complete(filename, filepath)

        except Exception as e:
            self.on_error(f"Error: {str(e)[:55]}")
        finally:
            self.is_downloading = False
