"""Build a frame-aligned mono timeline with one clip per turn."""
import array
import base64
import binascii
import io
import json
import math
import shutil
import subprocess
import sys
import wave
from dataclasses import dataclass
from functools import lru_cache

from . import voices
from .lesson import ROOT, compile_lesson

RATE = 24000
MODES = ("silent", "sample", "kokoro", "recordings")


def ffmpeg():
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except ImportError:
        binary = shutil.which("ffmpeg")
        if not binary:
            raise RuntimeError("Install requirements.txt or add FFmpeg to PATH.")
        return binary


@dataclass
class Clip:
    pcm: bytes
    levels: list[int]

    @property
    def seconds(self):
        return len(self.pcm) / (2 * RATE)


def wav_bytes(pcm):
    buf = io.BytesIO()
    with wave.open(buf, "wb") as wav:
        wav.setparams((1, 2, RATE, 0, "NONE", "NONE"))
        wav.writeframes(pcm)
    return buf.getvalue()


def decode(data):
    """Accept a local recording via stdin. Disable external media references."""
    try:
        with wave.open(io.BytesIO(data)) as f:
            if (f.getnchannels(), f.getsampwidth(), f.getframerate()) == (1, 2, RATE):
                return f.readframes(f.getnframes())
    except (wave.Error, EOFError):
        pass
    proc = subprocess.run([
        ffmpeg(), "-v", "error", "-protocol_whitelist", "pipe",
        "-i", "pipe:0", "-t", "61", "-ac", "1", "-ar", str(RATE),
        "-f", "s16le", "pipe:1",
    ], input=data, capture_output=True, timeout=30)
    if proc.returncode:
        raise ValueError("Cannot decode recording. Try WAV or MP3.")
    return proc.stdout


@lru_cache(maxsize=64)
def narration(speech, voice, speed):
    return decode(voices.synthesize(speech, voice, speed))


def source(scene, cfg, mode, index, recording):
    if recording:
        if not isinstance(recording, str) or len(recording) > 16_000_000:
            raise ValueError("Use a clip below 12 MB.")
        try:
            raw = base64.b64decode(recording, validate=True)
        except binascii.Error as exc:
            raise ValueError("Invalid recording data.") from exc
        return decode(raw)
    if mode == "recordings":
        raise ValueError(f"Add audio for turn {index+1}.")
    if mode == "sample":
        original = json.loads((ROOT / "examples/goodwill.json").read_text("utf8"))
        turns = compile_lesson(original)
        if index >= len(turns) or (scene.speech, scene.role) != (turns[index].speech, turns[index].role):
            raise ValueError("The sample voices only match Goodwill. Choose a different audio mode.")
        path = sorted((ROOT / "assets/sample").glob("*.wav"))[index]
        return decode(path.read_bytes())
    if mode == "kokoro":
        return narration(scene.speech, cfg["cast"][scene.role]["voice"], cfg["speed"])
    return None


def make_clip(pcm, scene, fps, pad=True):
    step = RATE // fps
    if pcm is None:
        seconds = max(2.5, len(scene.caption.split()) / 2.6 + .6)
        n = math.ceil(seconds * fps)
        return Clip(bytes(n * step * 2), [0] * n)
    if not RATE // 5 <= len(pcm) <= 120 * RATE:
        raise ValueError("Use a recording between 0.1 and 60 seconds.")
    samples = array.array("h", pcm)
    if sys.byteorder != "little":
        samples.byteswap()
    peaks = [max(map(abs, samples[i:i+step])) for i in range(0, len(samples), step)]
    peak = max(peaks)
    if peak < 12:
        raise ValueError("Recording is silent. Check your microphone.")
    levels = [sum(p > peak * t for t in (.035, .22, .53)) for p in peaks]
    if pad:
        levels += [0] * round(.3 * fps)
    return Clip(pcm.ljust(len(levels) * step * 2, b"\0"), levels)


def timeline(data, scenes, cfg, fps, progress):
    mode = data.get("mode", "silent")
    uploaded = data.get("recordings", {})
    if mode not in MODES or not isinstance(uploaded, dict):
        raise ValueError("Invalid audio configuration.")
    result = []
    for i, scene in enumerate(scenes):
        progress(i / len(scenes), f"Preparing audio {i+1} of {len(scenes)}")
        audio = uploaded.get(str(i))
        pcm = source(scene, cfg, mode, i, audio)
        result.append(make_clip(pcm, scene, fps, mode != "sample" or bool(audio)))
        if sum(c.seconds for c in result) > 360.001:
            raise ValueError("This build supports up to 6 minutes. Split the lesson.")
    return result
