"""Render a reviewed lesson to 1080p using local speech and deterministic graphics."""
import argparse
import json
import math
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
FPS = 24
EXAMPLE_OUTPUT = "12\n18\n25\n4\n31\n0\nArrayIndexOutOfBoundsException\nArrayIndexOutOfBoundsException"


def run(*args, **kwargs):
    return subprocess.run(args, check=True, text=True, timeout=120, **kwargs)


def verify_demo(lesson_path=ROOT / "lessons/arrays.json"):
    examples = {
        "arrays.json": ("ArrayDemo.java", EXAMPLE_OUTPUT),
        "arrays-hinglish.json": ("ArrayDemo.java", EXAMPLE_OUTPUT),
        "strings.json": ("StringDemo.java", "C\nA\n4\n4\nI\n2"),
    }
    filename, expected = examples[lesson_path.name]
    # Only execute the bundled, reviewed example. Never execute a lesson's input.
    with tempfile.TemporaryDirectory() as folder:
        result = run("java", "-Xmx96m",
                     str(ROOT / "lessons" / filename), cwd=folder,
                     env={"PATH": os.environ["PATH"], "LANG": "C"},
                     capture_output=True)
    if result.stdout.strip() != expected:
        raise ValueError(f"Java example output mismatch: {result.stdout}")
    return result.stdout


def read_lesson(path):
    lesson = json.loads(path.read_text())
    if lesson["version"] != 1 or not lesson["scenes"]:
        raise ValueError("Expected a supported lesson version and at least one scene")
    for scene in lesson["scenes"]:
        for key in scene["claims"]:
            source = lesson["sources"][key]
            if source["status"] != "verified" or not all(
                source[field] for field in ("url", "version", "date", "evidence")
            ):
                raise ValueError(f"Unverified claim: {key}")
    return lesson


def artwork(lesson, scene, focus):
    image = Image.new("RGB", (1920, 1080), "#0e1624")
    draw = ImageDraw.Draw(image)

    def label(x, y, content, size, color="#f3f6fb", font="DejaVuSans-Bold.ttf",
              anchor="la"):
        fonts = ROOT / "fonts"
        filename = str(fonts / font) if (fonts / font).exists() else font
        draw.text((x, y), content, font=ImageFont.truetype(filename, size),
                  fill=color, anchor=anchor)

    accent = "#72edcf"
    draw.rectangle((0, 0, 1920, 12), fill=accent)
    label(112, 76, "VIDHI EXPLAINS", 30, accent)
    label(1808, 76, lesson["topic"], 25, "#9eb2c8", anchor="ra")
    label(112, 166, scene["title"], 100)
    label(116, 320, scene["lead"], 46, "#b5c5d9")
    cells = scene["cells"]
    for index, value in enumerate(cells):
        x = 114 + index * 286
        selected = index == focus
        draw.rounded_rectangle((x, 484, x + 246, 664), radius=30,
                               fill=accent if selected else "#1b2a40",
                               outline=accent if selected else "#48617e", width=3)
        label(x + 123, 574, str(value), 82, "#102233" if selected else "#f3f6fb",
              anchor="mm")
        if scene.get("indexes"):
            label(x + 123, 708, f"index {index}", 34, accent if selected else "#aabed5",
                  anchor="mm")
    if scene.get("invalid"):
        x = 114 + len(cells) * 286
        draw.rounded_rectangle((x, 484, x + 246, 664), radius=30,
                               outline="#ff9c9f", width=4)
        label(x + 123, 574, "×", 82, "#ff9c9f", anchor="mm")
        label(x + 123, 708, f"index {len(cells)}", 34, "#ff9c9f", anchor="mm")
    if scene.get("code"):
        label(116, 787, scene["code"], 42, accent, "DejaVuSansMono.ttf")
    draw.line((112, 910, 1808, 910), fill="#48617e", width=2)
    label(116, 952, scene["note"], 34, "#d5dfec")
    return image


def timestamp(seconds):
    ms = round(seconds * 1000)
    return f"{ms // 3600000:02}:{ms // 60000 % 60:02}:{ms // 1000 % 60:02},{ms % 1000:03}"


def seconds(path):
    return float(run("ffprobe", "-v", "error", "-show_entries", "format=duration",
                     "-of", "csv=p=0", str(path), capture_output=True).stdout)


def render(lesson, output, voice, folder, mac_voice=None, recordings=None):
    segments = []
    subtitles = []
    chapters = []
    standalone_flite = None
    if voice == "flite" and recordings is None:
        filters = run("ffmpeg", "-hide_banner", "-filters", capture_output=True).stdout
        if not re.search(r"^\s*\S+\s+flite\s", filters, re.MULTILINE):
            standalone_flite = shutil.which("flite")
            if not standalone_flite:
                raise RuntimeError("SLT requires an FFmpeg build with the Flite filter or the flite executable on PATH.")
    elapsed = 0
    for index, scene in enumerate(lesson["scenes"]):
        scene_duration = 0
        chapters.append(f"{int(elapsed) // 60:02}:{int(elapsed) % 60:02} {scene['title']}")
        # Sentence timings come from the actual synthesized audio.
        sentences = re.split(r"(?<=[.!?।]) +", scene["say"])
        steps = scene.get("steps", [scene.get("focus")])
        for beat, sentence in enumerate(sentences):
            wav = folder / "voice.wav"
            (folder / "line.txt").write_text(sentence + "\n")
            if recordings is not None:
                recording = recordings / f"{index + 1:02}-{beat + 1:02}.wav"
                if not recording.is_file():
                    raise ValueError(f"Missing narration recording: {recording}")
                run("ffmpeg", "-v", "error", "-y", "-i", str(recording),
                    "-map", "0:a:0", "-ac", "1", "-ar", "48000", str(wav))
            elif voice == "mac":
                voice_args = ["-v", mac_voice] if mac_voice else []
                run("say", *voice_args, "-r", "155", "-f", str(folder / "line.txt"),
                    "-o", str(folder / "voice.aiff"))
                run("ffmpeg", "-v", "error", "-y", "-i", str(folder / "voice.aiff"), str(wav))
            elif standalone_flite:
                run(standalone_flite, "-voice", "slt", "-f", str(folder / "line.txt"),
                    "-o", str(wav))
            else:
                run("ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i",
                    "flite=textfile=line.txt:voice=slt", str(wav), cwd=folder)
            duration = seconds(wav)
            pause = scene.get("pause", 0.85) if beat == len(sentences) - 1 else 0.15
            frames = math.ceil((duration + pause) * FPS)
            focus = steps[min(beat, len(steps) - 1)]
            artwork(lesson, scene, focus).save(folder / "slide.png")
            segment = folder / f"{index:02}-{beat:02}.mp4"
            run("ffmpeg", "-v", "error", "-y", "-loop", "1", "-framerate", str(FPS),
                "-i", str(folder / "slide.png"), "-i", str(wav), "-af",
                "aresample=48000,apad", "-t", f"{frames / FPS:.9f}", "-c:v", "libx264",
                "-threads", "2", "-preset", "ultrafast", "-crf", "19", "-pix_fmt",
                "yuv420p", "-c:a", "aac", str(segment))
            segments.append(f"file '{segment.name}'")
            start = elapsed + scene_duration
            subtitles.append(f"{len(subtitles)+1}\n{timestamp(start)} --> "
                             f"{timestamp(start + duration)}\n{sentence}\n")
            scene_duration += seconds(segment)
        elapsed += scene_duration

    manifest = folder / "segments.txt"
    manifest.write_text("\n".join(segments) + "\n")
    finished = folder / "finished.mp4"
    run("ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "1",
        "-i", str(manifest), "-c", "copy", "-movflags", "+faststart", str(finished))
    output.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(finished, output)
    output.with_suffix(".srt").write_text("\n".join(subtitles))
    output.with_suffix(".txt").write_text(
        lesson["title"] + "\n\n" + lesson["description"] + "\n\n" + "\n".join(chapters)
        + "\n\nTechnical sources\n" + "\n".join(
            dict.fromkeys(source["url"] for source in lesson["sources"].values()))
        + "\n\nKeywords\n" + ", ".join(lesson["keywords"]) + "\n")
    artwork(lesson, lesson["scenes"][0], lesson["scenes"][0].get("focus")).resize((1280, 720)).save(
        output.with_name(output.stem + "-thumbnail.jpg"), quality=93)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--lesson", type=Path, default=ROOT / "lessons/arrays.json")
    parser.add_argument("--output", type=Path, default=Path("java-arrays.mp4"))
    parser.add_argument("--voice", choices=["flite", "mac"], default="flite")
    parser.add_argument("--mac-voice")
    parser.add_argument("--recordings", type=Path, help="Folder of WAV clips named SCENE-SENTENCE.wav, numbered from 01")
    options = parser.parse_args()
    if options.lesson.name == "arrays-hinglish.json" and options.recordings is None:
        parser.error("The approved Hinglish lesson requires --recordings.")
    lesson = read_lesson(options.lesson)
    print(verify_demo(options.lesson), end="", flush=True)
    with tempfile.TemporaryDirectory(prefix="vidhi-explains-") as folder:
        render(lesson, options.output.resolve(), options.voice, Path(folder), options.mac_voice, options.recordings)


if __name__ == "__main__":
    main()
