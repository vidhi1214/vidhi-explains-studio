# Vidhi Explains Studio

Sprint 1 preview. Render a reviewed, structured lesson to a 1080p MP4 with local speech, timed graphics, subtitles, chapters, and a thumbnail.

## Start Studio on Mac

Install Python 3.10+, Java 21+, and FFmpeg with libx264. From the cloned or extracted project folder, run:

```sh
bash start-studio.sh
```

The launcher sets up Pillow in a local virtual environment on first use. Open
http://127.0.0.1:8765 in Chrome. Studio uses the original SLT narrator by default.
The fonts are bundled.

On Linux, use the default voice with an FFmpeg build that includes Flite and the SLT voice. Use `--lesson` to select a reviewed version 1 manifest. The bundled Java 21 example is the only program executed by the renderer. The array visual template expects up to five positions including any invalid slot. Review the rendered lesson before uploading the MP4, JPEG, and SRT in YouTube Studio. The TXT supplies upload metadata.

## Local review app

Open http://127.0.0.1:8765. Click **Render preview** and wait for the page to return.
Watch and listen, then approve or reject. **Approve and export** copies the MP4, subtitle,
thumbnail and upload notes into a revision folder under
`~/Movies/Vidhi Explains/Java Arrays/`. The app creates the base folder on launch.
Use `--exports` to choose another folder. The preview link works on this Mac while the app runs.

Studio defaults to the original Flite SLT narrator for both English lessons. FFmpeg
must include the Flite filter or have the standalone `flite` executable available on
PATH. Check with `ffmpeg -hide_banner -filters | grep flite`. If the filter is missing
on macOS, [MacPorts provides Flite](https://ports.macports.org/port/flite/).
If you explicitly want to preview a macOS voice, list installed voices with `say -v '?'`
and run `bash start-studio.sh --mac-voice "VOICE NAME"`.

This build supports the bundled Java Arrays and Java Strings lessons. Feedback and edited narration are stored
locally. A changed script remains blocked until it is reviewed and incorporated into the lesson.
Automatic topic research and feedback-driven rewriting are pending.

Use **Add topic** to save a proposed title and learning goal locally. Queued topics
remain awaiting source review.

## Ordered curriculum

The home page shows the first episode awaiting approval. Expand **View all 50 episodes**
to see the approved order and learning goals. Episodes 1 and 2 have reviewed lesson files.
Approving and exporting Java Arrays opens Java Strings. Approving Strings opens the
Array vs ArrayList queue entry, which is waiting for a reviewed script. Each ready lesson
has its own revisions, preview, feedback and export directory. Existing Arrays state is
read from the same review.json format. To carry it across ZIP versions, copy your existing
studio-work directory into the extracted app folder with the app stopped.

## Render with recorded narration

Pass `--recordings` to the renderer to use existing audio. Supply one WAV per
sentence in the lesson manifest, numbered by scene and sentence starting at
`01-01.wav`. Use the same words as the manifest so the captions match the audio.
The renderer sets slide and caption timings from these clips.

```sh
.venv/bin/python render.py --lesson lessons/arrays-hinglish.json --recordings /path/to/wav-clips --output output/java-arrays.mp4
```
