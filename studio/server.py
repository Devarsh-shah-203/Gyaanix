"""Loopback-only editor with a single bounded render queue."""
import argparse
import io
import json
import re
import secrets
import shutil
import threading
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from . import audio, voices
from .lesson import ROOT, compile_lesson, settings
from .render.frames import SceneArt
from .render.video import render

OUTPUTS = ROOT / "outputs"
MAX_BODY = 64 * 1024 * 1024
FILES = {
    "/": ("web/index.html", "text/html; charset=utf-8"),
    "/app.js": ("web/app.js", "text/javascript; charset=utf-8"),
    "/style.css": ("web/style.css", "text/css; charset=utf-8"),
    "/mira.png": ("assets/avatars/mira-0-0.png", "image/png"),
    "/dev.png": ("assets/avatars/dev-0-0.png", "image/png"),
    "/prompt": ("docs/chatgpt-prompt.txt", "text/plain; charset=utf-8"),
}
for name in ("goodwill", "journal", "ratio"):
    FILES["/examples/" + name] = (f"examples/{name}.json", "application/json")


class Queue:
    """Only one encoding process can use the laptop CPU at once."""
    def __init__(self):
        self.lock = threading.Lock()
        self.jobs = {}

    def start(self, data):
        token = secrets.token_hex(12)
        with self.lock:
            if any(job["state"] == "running" for job in self.jobs.values()):
                raise ValueError("A render is already running. Let it finish first.")
            self.jobs[token] = {"state": "running", "message": "Starting", "progress": 0}
        threading.Thread(target=self.work, args=(token, data), daemon=True).start()
        return token

    def work(self, token, data):
        dest = OUTPUTS / (token + ".mp4")
        def progress(value, message):
            self.jobs[token] = dict(state="running", message=message, progress=round(100*value))
        try:
            OUTPUTS.mkdir(exist_ok=True)
            seconds = render(data, dest, progress, full=data.get("full") is True)
            self.jobs[token] = dict(state="ready", progress=100, duration=seconds)
        except Exception as exc:
            self.jobs[token] = dict(state="error", message=str(exc))
            dest.unlink(missing_ok=True)


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *_):
        pass

    def headers_for(self, size, mime, code=200):
        self.send_response(code)
        self.send_header("Content-Type", mime)
        self.send_header("Content-Length", str(size))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("X-Frame-Options", "DENY")
        self.send_header("Content-Security-Policy",
                         "default-src 'self'; img-src 'self' blob:; media-src 'self' blob:; frame-ancestors 'none'")
        self.end_headers()

    def send(self, data, mime, code=200):
        self.headers_for(len(data), mime, code)
        self.wfile.write(data)

    def respond(self, value, code=200):
        self.send(json.dumps(value).encode(), "application/json", code)

    def do_GET(self):
        if self.headers.get("Host") != self.server.addr:
            return self.send_error(403)
        if self.path in FILES:
            rel, mime = FILES[self.path]
            return self.send((ROOT / rel).read_bytes(), mime)
        if self.path == "/api/config":
            return self.respond({"voices": voices.available()})
        matched = re.fullmatch(r"/(status|media)/([a-f0-9]{24})", self.path)
        if matched:
            action, token = matched.groups()
            info = self.server.queue.jobs.get(token)
            if info and action == "status":
                return self.respond(info)
            if info and info["state"] == "ready":
                path = OUTPUTS / (token + ".mp4")
                if path.is_file():
                    self.headers_for(path.stat().st_size, "video/mp4")
                    with path.open("rb") as f:
                        shutil.copyfileobj(f, self.wfile)
                    return
        self.send_error(404)

    def do_POST(self):
        if (self.headers.get("Host") != self.server.addr or
                self.headers.get("Origin") != "http://" + self.server.addr or
                self.headers.get_content_type() != "application/json"):
            return self.send_error(403)
        try:
            size = int(self.headers.get("Content-Length", "0"))
            if not 0 < size <= MAX_BODY:
                return self.respond({"error": "Project exceeds the 64 MB upload limit."}, 413)
            data = json.loads(self.rfile.read(size))
            scenes = compile_lesson(data)
            cfg = settings(data)
            if self.path == "/api/plan":
                return self.respond([s.json() for s in scenes])
            if self.path == "/api/render":
                return self.respond({"id": self.server.queue.start(data)})
            i = int(data.get("index", 0))
            if not 0 <= i < len(scenes):
                raise ValueError("Select an existing turn.")
            if self.path == "/api/still":
                art = SceneArt(scenes[i], cfg, i, len(scenes), 540)
                out = io.BytesIO()
                art.frame(1, 1, 1).save(out, format="PNG")
                return self.send(out.getvalue(), "image/png")
            if self.path == "/api/audition":
                mode = data.get("mode")
                if mode not in ("sample", "kokoro"):
                    raise ValueError("Choose a voice first.")
                pcm = audio.source(scenes[i], cfg, mode, i, None)
                return self.send(audio.wav_bytes(pcm), "audio/wav")
            self.send_error(404)
        except (BrokenPipeError, ConnectionResetError):
            return
        except Exception as exc:
            self.respond({"error": str(exc)}, 400)


def serve(open_tab=True):
    with ThreadingHTTPServer(("127.0.0.1", 0), Handler) as server:
        server.addr = "127.0.0.1:" + str(server.server_port)
        server.queue = Queue()
        url = "http://" + server.addr + "/"
        print("Gyaanix is running at", url, flush=True)
        print("Keep this window open. Press Ctrl+C to stop.", flush=True)
        if open_tab:
            webbrowser.open(url)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--no-browser", action="store_true")
    serve(not parser.parse_args().no_browser)
