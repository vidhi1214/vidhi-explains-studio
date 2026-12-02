# Vidhi Explains Studio

Sprint 1 preview. Render a reviewed, structured lesson to a 1080p MP4 with local speech, timed graphics, subtitles, chapters, and a thumbnail.

On Mac, check the installed prerequisites with the commands below. Run them one at a time. Python 3.10+, Java 21, and FFmpeg with libx264 are required. Mac uses the built-in say command. This project includes the fonts.

```sh
uname -m
python3 --version
java -version
ffmpeg -version
```

From the extracted project folder:

```sh
python3 -m venv .venv
```

```sh
.venv/bin/python -m pip install -r requirements.txt
```

```sh
.venv/bin/python render.py --voice mac --output output/java-arrays.mp4
```

On Linux, use the default voice with an FFmpeg build that includes Flite and the SLT voice. Use `--lesson` to select a reviewed version 1 manifest. The bundled Java 21 example is the only program executed by the renderer. The array visual template expects up to five positions including any invalid slot. Review the rendered lesson before uploading the MP4, JPEG, and SRT in YouTube Studio. The TXT supplies upload metadata.

## Local review app

After installing the prerequisites and Python dependencies above, start the app on your Mac:

```sh
.venv/bin/python studio.py
```

Open http://127.0.0.1:8765. Click **Render preview** and wait for the page to return.
Watch and listen, then approve or reject. **Approve and export** copies the MP4, subtitle,
thumbnail and upload notes into a revision folder under
`~/Movies/Vidhi Explains/Java Arrays/`. The app creates the base folder on launch.
Use `--exports` to choose another folder. The preview link works on this Mac while the app runs.

For the Hinglish lesson, listen to the chosen Mac voice before approving. List installed
voices with `say -v '?'` and pass the voice name with `--mac-voice "VOICE NAME"`.
The Mac's default voice is used if none is selected. Linux Flite is a development fallback
and is unsuitable for the bundled Hinglish narration.

This build supports the bundled Java Arrays lesson. Feedback and edited narration are stored
locally. A changed script remains blocked until it is reviewed and incorporated into the lesson.
Automatic topic research and feedback-driven rewriting are pending.

Use **Add topic** to save a proposed title and learning goal locally. Queued topics
remain awaiting source review. This build renders only the verified Java Arrays lesson.

## Ordered curriculum

The home page shows the first episode awaiting approval. Expand **View all 50 episodes**
to see the approved order and learning goals. Episodes 1 and 2 have reviewed lesson files.
Approving and exporting Java Arrays opens Java Strings. Approving Strings opens the
Array vs ArrayList queue entry, which is waiting for a reviewed script. Each ready lesson
has its own revisions, preview, feedback and export directory. Existing Arrays state is
read from the same review.json format. To carry it across ZIP versions, copy your existing
studio-work directory into the extracted app folder with the app stopped.
