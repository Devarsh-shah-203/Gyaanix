"""Bounded-memory rendering and local MP4 encoding."""
import subprocess
import tempfile
from pathlib import Path

from .. import audio
from ..lesson import compile_lesson, settings
from .frames import SceneArt


def render(data, path, progress=lambda *_: None, *, full=False):
    cfg = settings(data)
    scenes = compile_lesson(data)
    width = 1080 if full else 540
    fps = 20 if full else 10
    clips = audio.timeline(data, scenes, cfg, fps, lambda n, s: progress(.18*n, s))
    duration = round(sum(c.seconds for c in clips), 3)
    target = int(data.get("limit", 180))
    if not 0 <= target <= 360:
        raise ValueError("Choose 0–360 seconds. Zero turns off the target.")
    if full and target and duration > target:
        raise ValueError(f"Audio needs {duration:g}s. Shorten the script or raise the {target}s target.")
    frames = sum(len(c.levels) for c in clips)
    with tempfile.TemporaryDirectory() as tmp:
        soundtrack = Path(tmp) / "mix.wav"
        soundtrack.write_bytes(audio.wav_bytes(b"".join(c.pcm for c in clips)))
        command = [
            audio.ffmpeg(), "-v", "error", "-y", "-f", "rawvideo", "-pixel_format", "rgb24",
            "-video_size", f"{width}x{width*16//9}", "-framerate", str(fps), "-i", "pipe:0",
            "-i", str(soundtrack), "-c:v", "libx264", "-threads", "3", "-preset", "veryfast",
            "-crf", "18" if full else "23", "-pix_fmt", "yuv420p", "-c:a", "aac",
            "-b:a", "128k", "-movflags", "+faststart", str(path),
        ]
        done = 0
        with tempfile.TemporaryFile() as log, subprocess.Popen(command, stdin=subprocess.PIPE, stderr=log) as proc:
            try:
                for i, (scene, clip) in enumerate(zip(scenes, clips)):
                    art = SceneArt(scene, cfg, i, len(scenes), width)
                    for j, level in enumerate(clip.levels):
                        frame = art.frame((j+1)/len(clip.levels), done/fps, level)
                        proc.stdin.write(frame.tobytes())
                        done += 1
                        if done % 4 == 0:
                            progress(.18+.81*done/frames, f"Rendering scene {i+1} of {len(scenes)}")
                proc.stdin.close()
                proc.wait(timeout=90)
            except BrokenPipeError:
                proc.wait(timeout=10)
            except BaseException:
                proc.kill()
                raise
            if proc.returncode or done != frames:
                log.seek(0)
                raise RuntimeError("FFmpeg failed. " + log.read().decode(errors="replace")[-380:])
    return duration
