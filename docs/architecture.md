# Architecture

The local Python process serves a small static editor. The same scene parser and encoder also support command-line exports. No database or paid API is needed.

~~~mermaid
flowchart TD
  UI[Browser editor] --> API[Loopback server]
  API --> Parser[Lesson parser]
  CLI[Command line] --> Parser
  Parser --> Frames[Board and avatar layout]
  Parser --> Audio[Voice selection]
  Audio --> TTS[Cached Kokoro speech]
  Audio --> Files[Sample or recording]
  TTS --> Clock[Frame timeline]
  Files --> Clock
  Audio --> Clock
  Clock --> Frames
  Frames --> Encode[FFmpeg]
  Clock --> Encode
  Encode --> Video[MP4]
~~~

## Source map

| Path | Responsibility |
| --- | --- |
| web/ | Editor state, project JSON, recording, audition, polling and download |
| studio/lesson.py | Input bounds, speaker parsing, layout selection and table validation |
| studio/voices.py | Explicit model installation and lazy CPU speech generation |
| studio/audio.py | WAV conversion, recording priority, narration cache, duration and mouth levels |
| studio/render/layout.py | Text shaping, wrapping and overflow checks |
| studio/render/frames.py | Reusable cards, step reveals and sprite animation |
| studio/render/video.py | Duration guard and raw RGB frames streamed into FFmpeg |
| studio/server.py | Local endpoints, static file allowlist and single active render |
| studio/export.py | Headless CLI |
| assets/ | Bundled fonts, recorded sample and prebuilt sprites |
| scripts/avatars.cjs | Optional code to rebuild the avatar images |
| examples/ | Three lessons in the editor format |
| tests/ | Unit and loopback integration tests |

## Timing and resources

1. The parser produces immutable scenes. Both the preview and the final render use the same lesson.
2. Each turn chooses uploaded audio first. Otherwise the selected mode supplies a demo recording, generated speech or silent timing. Recordings-only mode reports any missing clip. Kokoro results are cached in process by speech, voice and speed.
3. PCM is mono at 24 kHz. For each video frame the peak amplitude selects a mouth shape. Audio is padded to whole frames. Silent scenes estimate length from their captions.
4. Static backgrounds and typography are built once per scene. The renderer composites the two sprites, progress indicator and reveal masks for each frame. It streams RGB frames into FFmpeg. Memory usage avoids storing a full raw movie.
5. Rendering runs in a worker thread. A second simultaneous render is rejected so two encoders do not compete for the laptop CPU. Completed files are retained under outputs until manually cleared.

## Next engineering work

Measure peak RAM and real-time factor on both target PCs. Verify Windows microphone capture, Devanagari shaping and the voice-model setup. Add numerical checks for supported journal entries, word-level timings and more layout templates. Benchmark with the supplied JSON files so measurements are reproducible.
