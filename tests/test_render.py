import base64
import json
import tempfile
import unittest
from pathlib import Path

from studio import audio
from studio.lesson import ROOT, compile_lesson, settings
from studio.render.frames import SceneArt
from studio.render.video import render


def example():
    return json.loads((ROOT / "examples/goodwill.json").read_text("utf8"))


class RenderTests(unittest.TestCase):
    def test_all_cards_fit(self):
        for file in (ROOT / "examples").glob("*.json"):
            data = json.loads(file.read_text("utf8"))
            scenes = compile_lesson(data)
            for w in (540, 1080):
                for i, scene in enumerate(scenes):
                    art = SceneArt(scene, settings(data), i, len(scenes), w)
                    self.assertEqual(art.frame(.8, 1, 2).size, (w, w*16//9))

    def test_demo_timing_and_mouth(self):
        data = example()
        for fps in (10, 20):
            clips = audio.timeline(data, compile_lesson(data), settings(data), fps, lambda *_: None)
            self.assertAlmostEqual(sum(c.seconds for c in clips), 30)
            self.assertTrue(all(max(c.levels) == 3 for c in clips))

    def test_custom_audio(self):
        data = example()
        scene = compile_lesson(data)[0]
        raw = next((ROOT / "assets/sample").glob("*.wav")).read_bytes()
        clip = audio.source(scene, settings(data), "recordings", 0, base64.b64encode(raw).decode())
        self.assertEqual(audio.wav_bytes(clip), raw)

    def test_mismatched_sample(self):
        data = example()
        data["script"] = "S: Changed\nT: Done"
        with self.assertRaisesRegex(ValueError, "Goodwill"):
            audio.timeline(data, compile_lesson(data), settings(data), 10, lambda *_: None)

    def test_limit_checked_before_export(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "out.mp4"
            with self.assertRaisesRegex(ValueError, "30s"):
                render(dict(example(), limit=20), path, full=True)
            self.assertFalse(path.exists())

    def test_mp4(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "test.mp4"
            duration = render(dict(title="Demo", question="Question?", answer="Answer."), path)
            self.assertEqual(duration, 5)
            self.assertEqual(path.read_bytes()[4:8], b"ftyp")
