"""Integration tests exercise a real loopback server and FFmpeg."""
import json
import tempfile
import threading
import time
import unittest
import urllib.error
import urllib.request
from pathlib import Path
from unittest.mock import patch

from studio import server


class StudioAPI(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.patch = patch.object(server, "OUTPUTS", Path(cls.tmp.name))
        cls.patch.start()
        cls.app = server.ThreadingHTTPServer(("127.0.0.1", 0), server.Handler)
        cls.app.addr = "127.0.0.1:" + str(cls.app.server_port)
        cls.app.queue = server.Queue()
        cls.origin = "http://" + cls.app.addr
        threading.Thread(target=cls.app.serve_forever, daemon=True).start()

    @classmethod
    def tearDownClass(cls):
        cls.app.shutdown()
        cls.app.server_close()
        cls.patch.stop()
        cls.tmp.cleanup()

    def request(self, path, body=None, origin=None):
        raw = None if body is None else json.dumps(body).encode()
        req = urllib.request.Request(self.origin + path, raw, {
            "Origin": origin or self.origin, "Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=20) as response:
            return response.read()

    def test_static(self):
        for path in server.FILES:
            self.assertGreater(len(self.request(path)), 12)

    def test_samples(self):
        lesson = json.loads(self.request("/examples/goodwill"))
        self.assertEqual(len(json.loads(self.request("/api/plan", lesson))), 6)
        self.assertTrue(self.request("/api/audition", lesson).startswith(b"RIFF"))
        self.assertTrue(self.request("/api/still", lesson).startswith(b"\x89PNG"))

    def test_origin(self):
        with self.assertRaises(urllib.error.HTTPError) as err:
            self.request("/api/render", {}, "http://other.test")
        self.assertEqual(err.exception.code, 403)

    def test_private_files(self):
        with self.assertRaises(urllib.error.HTTPError) as err:
            self.request("/.git/config")
        self.assertEqual(err.exception.code, 404)

    def test_custom_preview(self):
        data = {"title": "Test", "question": "2 + 3?", "answer": "5"}
        token = json.loads(self.request("/api/render", data))["id"]
        for _ in range(300):
            job = json.loads(self.request("/status/"+token))
            if job["state"] != "running":
                break
            time.sleep(.1)
        self.assertEqual(job["state"], "ready", job)
        self.assertEqual(self.request("/media/"+token)[4:8], b"ftyp")
