# Development and GitHub

## Open the project

Extract the entire ZIP and open the folder containing README.md in VS Code. The development files are plain source. The portable repository includes a local main branch, the v0.1.0 tag and its commit history. No GitHub remote, account details or access tokens are included.

~~~sh
git status
git log --oneline --decorate
git remote -v
~~~

To publish, create an empty repository named gyaanix on GitHub. Leave the auto-generated README, license and ignore file unchecked. In the project folder, replace YOUR-USERNAME with your account name.

~~~sh
git remote add origin https://github.com/YOUR-USERNAME/gyaanix.git
git push -u origin main
git push origin v0.1.0
~~~

The initial implementation commits identify Codex. Set your own normal Git identity for your contributions. No need to initialise a second repository. If your extractor skipped hidden files, re-extract the ZIP including .git. The ZIP also contains an optional portable Git bundle next to the source folder. To reconstruct the repository elsewhere from that file, run the following from the extracted parent directory.

~~~sh
git clone gyaanix.bundle restored-studio
~~~

For a change, create a branch and run the tests before committing.

~~~sh
git switch -c feature/voice-audition-tests
python -m unittest discover -v
git status --short
~~~

Stage only intended files, commit them, push the feature branch and review the diff. Avoid pushing student data, personal voice recordings, saved lesson projects, models, environments or generated outputs. Save your private projects in the ignored projects folder or outside the repository.

## Installation details

The base environment uses Pillow and imageio-ffmpeg. If a system FFmpeg is installed, the backend can use it when imageio-ffmpeg is absent. The only Node dependency is optional for rebuilding avatar sprites. Run the local runtime from the repository root.

For Python 3.12 on Windows, manual voice setup uses the following commands.

~~~bat
py -3.12 -m venv .venv-voice
.venv-voice\Scripts\python.exe -m pip install -r requirements-voice.txt
.venv-voice\Scripts\python.exe -m studio.voices
.venv-voice\Scripts\python.exe -m studio.server
~~~

If using this manual path, use the last command for later launches or run Setup-Voices.cmd once to register that environment with Start.cmd. If a model download is incomplete, rerun voice setup. If model files are invalid, rename the models folder and rerun setup. If Windows reports a missing DLL for ONNX Runtime, check the Visual C++ x64 runtime from Microsoft.

## Checks before a release

- Run the Python suite and the JavaScript syntax check. GitHub Actions is configured to run both on Windows and Ubuntu with Python 3.12 and 3.14. It does not download the voice model.
- Start Studio. Play the Goodwill example, check the two voices and verify its 30-second duration.
- Select the journal example and inspect the table. Add a recording and save and reopen the JSON. Ensure the clip survives and that a headless export works.
- Set the target below the example duration. Preview should still work and full export should ask for a change.
- Test the optional local model separately. Listen to both files in models and audition the technical terms before rendering.

## Portfolio description

After running and reviewing the project, adapt this description to your own contribution.

**Gyaanix** — Developed an AI-assisted, local educational video editor that converts teacher–student scripts into animated vertical MP4s with reusable avatars, progressive accounting tables, captions and optional Hindi text-to-speech. Used Python, JavaScript, Pillow and FFmpeg.

Only add speed, accuracy or time-saving figures once measured. The application automates scene layout and rendering. The teacher supplies and verifies the academic content.
