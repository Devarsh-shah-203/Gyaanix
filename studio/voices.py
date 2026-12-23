"""Local speech synthesis. Download model data only on explicit setup."""
import io
import threading
import urllib.request
import wave
from importlib.util import find_spec

from .lesson import ROOT, VOICES

MODELS = ROOT / "models"
FILES = ("kokoro-v1.0.int8.onnx", "voices-v1.0.bin")
RELEASE = "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.1/"
_engine = None
_lock = threading.Lock()


def available():
    return bool(find_spec("kokoro_onnx")) and all((MODELS / f).is_file() for f in FILES)


def synthesize(text, voice, speed):
    global _engine
    if not available():
        raise ValueError("Run Setup-Voices.cmd first, or choose recordings or captions.")
    if voice not in VOICES or not .75 <= speed <= 1.25 or not 0 < len(text) <= 180:
        raise ValueError("Invalid speech settings.")
    import numpy as np
    from kokoro_onnx import Kokoro

    with _lock:
        if _engine is None:
            _engine = Kokoro(*(str(MODELS / f) for f in FILES))
        samples, rate = _engine.create(text, voice=voice, speed=speed, lang="hi")
    a = np.asarray(samples, dtype=np.float32).reshape(-1)
    if a.size < rate * .1 or not np.isfinite(a).all() or np.abs(a).max() < .002:
        raise ValueError("Speech is silent. Try spelling the line in Devanagari.")
    raw = io.BytesIO()
    with wave.open(raw, "wb") as wav:
        wav.setparams((1, 2, int(rate), 0, "NONE", "NONE"))
        wav.writeframes((a * (29000 / np.abs(a).max())).astype("<i2").tobytes())
    return raw.getvalue()


def install():
    MODELS.mkdir(exist_ok=True)
    for name in FILES:
        target = MODELS / name
        if target.is_file():
            continue
        print("Downloading", name, flush=True)
        temp = target.with_suffix(".part")
        with urllib.request.urlopen(RELEASE + name, timeout=120) as src, temp.open("wb") as out:
            while block := src.read(1024 * 1024):
                out.write(block)
                print(f"\r{out.tell() // 1048576} MB", end="", flush=True)
            if out.tell() < 10_000_000 or int(src.headers.get("Content-Length", out.tell())) != out.tell():
                raise OSError("Incomplete model download. Run setup again.")
        temp.replace(target)
    for voice in ("hf_alpha", "hm_omega"):
        (MODELS / f"{voice}.wav").write_bytes(synthesize("गुडविल क्या है?", voice, 1))
    print("\nReady. Listen to the two test files in models.")


if __name__ == "__main__":
    install()
