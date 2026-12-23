# Assets and dependencies

The two fictional character designs were adapted from the earlier Goodwill prototype for this project. Source drawing code is in scripts/avatars.cjs. The runtime reads the included PNGs. To rebuild them optionally use Node with @napi-rs/canvas available, then run the following from the project root.

~~~sh
node scripts/avatars.cjs
~~~

The six prerecorded WAVs are synthetic dialogue created for the Goodwill example. The two reusable voice profiles stay outside this repository. The local model has its own voice presets. The demonstration retains the Sanskruti Coaching channel name. Decide whether to keep the branding before publishing.

Poppins Bold and Noto Sans Devanagari Bold are included with their SIL Open Font License notices under assets/fonts. Third-party dependencies keep their own licenses. Voice weights and FFmpeg binaries are downloaded separately.

- [Kokoro model and voice information](https://huggingface.co/hexgrad/Kokoro-82M)
- [ONNX model files](https://github.com/thewh1teagle/kokoro-onnx/releases/tag/model-files-v1.1)
- [Pillow](https://python-pillow.org/)
- [imageio-ffmpeg](https://github.com/imageio/imageio-ffmpeg)
- [FFmpeg](https://ffmpeg.org/)

No open-source license has been chosen for the project source. Decide how others should be allowed to reuse it before distributing it as open source.
