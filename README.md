# Gyaanix

Create a vertical teaching video from a question, its answer and a conversation. The editor runs on your computer and renders an MP4 with Python, Pillow and FFmpeg. The bundled Goodwill example includes two fictional Hindi voices. No API key is required.

![Three scenes from a Goodwill lesson](docs/preview.jpg)

## First run on Windows

1. Extract the complete folder into a writable location, for example Documents. Keep the hidden Git folder. Install 64-bit Python 3.12, 3.13 or 3.14 if you do not have Python.
2. Double-click **Start.cmd**. The first run uses the internet to install the editor dependencies inside the project. Later launches reuse the local environment. Keep the console open. If the browser does not start, copy the local address from that window into Chrome or Edge.
3. Click **Build preview** on the Goodwill sample, then press play. Try **Export 1080p** and **Download 1080p MP4**. Use **Save project** to keep your editable JSON.
4. Close the console with Ctrl+C when finished. The next session starts with the sample. Use **Open project** to continue an earlier lesson.

**Optional AI narration.** Keep Python 3.14 for your other projects. The voice setup uses a separate 64-bit Python 3.12 installation. With Python Install Manager, run `py install 3.12` if needed. Check with `py -3.12 --version`. If you use the older launcher, install Python 3.12 from [python.org](https://www.python.org/downloads/windows/) with the launcher enabled.

Run **Setup-Voices.cmd** once while connected to the internet. This installs a second environment, downloads the voice model and creates two test WAVs in the models folder. After setup, stop the previous server and reopen **Start.cmd**. In **Cast & voice**, choose **Kokoro**. Try **Hear voice** on a single line in **Scenes**. The sample recordings and new Kokoro voices will sound different.

## Make a new Short

1. Select **New lesson**. Enter the title, channel, question and verified answer. The channel field controls the name on the video. The app name stays Gyaanix.
2. Leave dialogue empty for a simple exchange, enter one turn per line, or click **Copy ChatGPT prompt**. The button copies instructions and your question and answer to the clipboard. You decide whether to paste them into ChatGPT. Check the reply and paste only the dialogue into Studio.
3. Pick an audio source and assign the two avatars. Use **Scenes** to correct a subtitle, edit the displayed calculation or record a line. Choose **Apply scene** when editing. A recording takes priority over any automatic voice for that turn.
4. Preview the entire video. Check the result, pronunciation and timing. The 180-second target is adjustable. A full render exceeding that target stops before encoding. Set 0 to remove the target within the six-minute project maximum.
5. Export the final video, then download it. The project JSON stores your script, settings and attached clips. Keep it private if it contains personal recordings.

**Production note.** Use the question and answer fields as the first and last boards in simple dialogue. In a structured script, explicit board text takes priority. Applying an edit in Scenes makes the current board text explicit. After editing the source question, check those boards again. Audio clips are indexed by turn. Save the project before rewriting a whole script.

## Examples

| Lesson | Demonstrates | Included audio |
| --- | --- | --- |
| Goodwill | Two voices, a transaction table, explanation and a final quiz | Six sample clips |
| Journal entry | Debit and credit columns and progressive reveals | Captions by default |
| Sacrificing ratio | Worked fractions and old versus new shares | Captions by default |

A short dialogue can be as simple as the following.

~~~text
Student: सर, गुडविल कैसे निकालेंगे?
Teacher: खरीद मूल्य में से शुद्ध संपत्ति घटाएँगे।
~~~

For a different subtitle or a precise visual, add optional fields separated by vertical bars. Use a new line for each turn.

~~~text
Student: कितना पैसा मिला? | How much cash did we receive? | question |
Teacher: कुल पाँच सौ रुपये। | Total cash received | math | ₹300 + ₹200 / = ₹500
~~~

See [script guide](docs/script.md), [system design](docs/architecture.md), [developer and GitHub guide](docs/development.md), and [asset notes](docs/credits.md).

## Scope of v0.1.0

- Six board layouts, two avatars, four selectable Hindi Kokoro voices, audio imports and microphone overrides.
- Uses rule-based scene selection. The app displays the supplied calculations. It does not solve questions or validate the accounting. Review content before publication.
- Reusable artwork with blinking and mouth movements based on audio level. It does not create a custom illustration for each noun or perform phoneme matching.
- 540 × 960 MP4 previews at 10 fps and 1080 × 1920 exports at 20 fps. Downloaded renders use H.264 and AAC. Rendering time depends on the CPU. The duration target refers to the finished video.
- Local single-user service. It listens on the loopback interface only. Temporary render files accumulate in the ignored outputs folder. Close Studio before clearing that folder.

## Development quick start

From the repository root with Python 3.12 or newer, run the following in an activated virtual environment.

~~~sh
python -m pip install -r requirements.txt
python -m studio.server
~~~

To render or test without opening a browser, use the following commands. Pick a new filename for each CLI export.

~~~sh
python -m studio.export examples/goodwill.json outputs/goodwill.mp4
python -m studio.export examples/journal.json outputs/journal.mp4 --preview
python -m unittest discover -v
~~~
