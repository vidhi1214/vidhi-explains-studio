"""Local review and export for the ordered Vidhi Explains curriculum."""
import argparse
import html
from http.server import BaseHTTPRequestHandler, HTTPServer
import json
from pathlib import Path
import secrets
import shutil
import subprocess
import sys
from urllib.parse import parse_qs, urlparse

ROOT = Path(__file__).resolve().parent
WORK = ROOT / "studio-work"
FILES = {"video.mp4", "video.srt", "video.txt", "video-thumbnail.jpg"}
TOKEN = secrets.token_urlsafe(24)
CURRICULUM = [tuple(line.split("|", 1)) for line in
              (ROOT / "curriculum.txt").read_text().splitlines()]
LESSONS = {1: "arrays.json", 2: "strings.json"}

def episode_state(root, episode):
    if episode == 1:
        return root
    return root.setdefault("episodes", {}).setdefault(str(episode), {
        "revision": 1, "decision": "draft", "feedback": "", "edits": {}
    })

def current_episode(root):
    for episode in range(1, len(CURRICULUM) + 1):
        state = root if episode == 1 else root.get("episodes", {}).get(str(episode), {})
        if state.get("decision") != "approved":
            return episode
    return len(CURRICULUM)


def escape(value):
    return html.escape(str(value), quote=True)

def load():
    if (WORK / "review.json").exists():
        return json.loads((WORK / "review.json").read_text())
    return {"revision": 1, "decision": "draft", "feedback": "", "edits": {}}

def save(state):
    WORK.mkdir(exist_ok=True)
    temp = WORK / "review.tmp"
    temp.write_text(json.dumps(state, ensure_ascii=False))
    temp.replace(WORK / "review.json")

def revision_dir(state, episode):
    base = WORK if episode == 1 else WORK / f"episode-{episode:02d}"
    return base / f"revision-{state['revision']:03d}"

class Studio(BaseHTTPRequestHandler):
    def preview_ready(self, folder):
        marker = folder / "ready"
        return marker.is_file() and marker.read_text() == self.server.preview_profile

    def send(self, status, kind, body):
        self.send_response(status)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", len(body))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        root = load()
        request = urlparse(self.path)
        path = request.path
        selected = parse_qs(request.query).get("episode", [str(current_episode(root))])[0]
        if not selected.isascii() or not selected.isdecimal() or len(selected) > 2:
            return self.send_error(404)
        episode = int(selected)
        if not 1 <= episode <= len(CURRICULUM):
            return self.send_error(404)
        state = episode_state(root, episode)
        if path == "/preview.mp4":
            video = revision_dir(state, episode) / "video.mp4"
            if video.is_file() and self.preview_ready(revision_dir(state, episode)):
                self.send_response(200)
                self.send_header("Content-Type", "video/mp4")
                self.send_header("Content-Length", video.stat().st_size)
                self.end_headers()
                with video.open("rb") as stream:
                    shutil.copyfileobj(stream, self.wfile)
                return
        if path != "/":
            return self.send_error(404)
        lesson_name = LESSONS.get(episode)
        lesson = json.loads((ROOT / "lessons" / lesson_name).read_text()) if lesson_name else {
            "sources": {}, "scenes": []
        }
        folder = revision_dir(state, episode)
        ready = self.preview_ready(folder)
        preview = f'<video controls preload="metadata" src="/preview.mp4?episode={episode}"></video>' if ready else ""
        sources = "".join(f'<li>{escape(s["evidence"])} <a href="{escape(s["url"])}">Official source</a> · {escape(s["version"])} · {escape(s["date"])}</li>'
                          for s in lesson["sources"].values())
        scenes = "".join(f'<label>{escape(s["title"])}<textarea name="scene-{i}">'
                         f'{escape(state["edits"].get(str(i), s["say"]))}</textarea></label>'
                         for i, s in enumerate(lesson["scenes"]))
        actions = '<button name="action" value="revise">Save revision</button>'
        if not state["edits"] and state["decision"] == "draft":
            actions += '<button name="action" value="render">Render preview</button>'
        if ready and state["decision"] == "draft":
            actions += '<button name="action" value="approve">Approve and export</button>'
        if state["decision"] == "draft":
            actions += '<button name="action" value="reject">Reject</button>'
        if episode > current_episode(root) or not lesson_name:
            actions = ""
        queue = "".join(
            f'<li><a href="/?episode={number}">{escape(title)}</a> — {escape(goal)}</li>'
            for number, (title, goal) in enumerate(CURRICULUM, 1)
        )
        availability = ("Waiting for the previous episode to be approved." if episode > current_episode(root)
                        else "Awaiting source review and script." if not lesson_name else "")
        exported = escape(state.get("exported", ""))
        notes = escape(state.get("notice", ""))
        topics = root.get("topics", [])
        topic_rows = "".join(
            f'<li><strong>{escape(item["title"])}</strong> · Awaiting source review'
            f'<p>{escape(item["brief"])}</p></li>' for item in topics
        )
        backlog = f"<ul>{topic_rows}</ul>" if topics else ""
        body = f"""<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>Vidhi Explains Studio</title>
<style>
body{{background:#0e1624;color:#f3f6fb;font:17px system-ui;max-width:800px;margin:36px auto;padding:0 20px}}
a{{color:#72edcf}} textarea,video{{width:100%;box-sizing:border-box}}
textarea{{min-height:82px;margin:8px 0 18px;padding:8px;font:inherit}}
button{{margin:6px 8px 6px 0;padding:9px 13px}} label{{display:block}}
</style><main><h1>Vidhi Explains Studio</h1>
<section><h2>Topics</h2>
<p>In production: episode {current_episode(root)} · {escape(CURRICULUM[current_episode(root)-1][0])}</p>
<details><summary>View all 50 episodes</summary><ol>{queue}</ol></details>
<form method="post" action="/"><input type="hidden" name="episode" value="{episode}"><input type="hidden" name="token" value="{TOKEN}">
<input type="hidden" name="revision" value="{state['revision']}">
<label>Topic <input name="topic" maxlength="140" required></label>
<label>What should the viewer understand?<textarea name="brief" maxlength="2000"></textarea></label>
<button name="action" value="queue-topic">Add topic</button></form>{backlog}</section>
<h2>{episode}. {escape(CURRICULUM[episode-1][0])}</h2><p>{escape(CURRICULUM[episode-1][1])}</p><p>{availability}</p><p>Revision {state['revision']} · {escape(state['decision'])}</p>
<p>{notes}</p><p>{exported}</p>{preview}
<h2>Sources</h2><ul>{sources}</ul>
<form method="post" action="/"><input type="hidden" name="episode" value="{episode}"><input type="hidden" name="token" value="{TOKEN}">
<input type="hidden" name="revision" value="{state['revision']}">
<label>Feedback<textarea name="feedback">{escape(state['feedback'])}</textarea></label>
<details><summary>Edit narration</summary>{scenes}</details>{actions}</form></main></html>"""
        self.send(200, "text/html; charset=utf-8", body.encode())

    def do_POST(self):
        if self.path != "/":
            return self.send_error(404)
        size = int(self.headers.get("Content-Length", 0))
        if not 0 < size < 100_000:
            return self.send_error(400)
        fields = parse_qs(self.rfile.read(size).decode(), keep_blank_values=True)
        def field(key):
            return fields.get(key, [""])[0]
        root = load()
        selected = field("episode") or "1"
        if len(selected) > 2 or not selected.isascii() or not selected.isdecimal():
            return self.send_error(404)
        episode = int(selected)
        if not 1 <= episode <= len(CURRICULUM):
            return self.send_error(404)
        state = episode_state(root, episode)
        if field("token") != TOKEN or field("revision") != str(state["revision"]):
            return self.send_error(409)
        action = field("action")
        folder = revision_dir(state, episode)
        lesson_name = LESSONS.get(episode)
        if action != "queue-topic" and (episode > current_episode(root) or not lesson_name):
            return self.send_error(409, "Episode is waiting for production")
        lesson = json.loads((ROOT / "lessons" / lesson_name).read_text()) if lesson_name else {"scenes": []}
        edits = {str(i): field(f"scene-{i}") for i, scene in enumerate(lesson["scenes"])
                 if field(f"scene-{i}") != scene["say"]}
        if action not in {"revise", "queue-topic"} and state["decision"] != "draft":
            return self.send_error(409)
        if action == "queue-topic":
            topic = field("topic").strip()
            brief = field("brief").strip()
            if not topic or len(topic) > 140 or len(brief) > 2000:
                return self.send_error(400, "Enter a topic and a short brief.")
            topics = root.setdefault("topics", [])
            if not any(item["title"].casefold() == topic.casefold() for item in topics):
                topics.append({"title": topic, "brief": brief})
        elif action == "revise":
            state.pop("exported", None)
            state.update({"revision": state["revision"] + 1, "decision": "draft",
                     "feedback": field("feedback"), "edits": edits,
                     "notice": ("Narration changes saved. Evidence must be reviewed before this draft can render."
                                if edits else "Feedback saved. The reviewed narration is available for a new preview.")})
        elif action == "reject":
            state.update(decision="rejected", feedback=field("feedback"))
        elif action == "render" and not state["edits"] and not edits:
            folder.mkdir(parents=True, exist_ok=True)
            if not self.preview_ready(folder):
                cmd = [sys.executable, str(ROOT / "render.py"), "--voice", self.server.voice,
                       "--lesson", str(ROOT / "lessons" / lesson_name), "--output", str(folder / "video.mp4")]
                if self.server.mac_voice:
                    cmd += ["--mac-voice", self.server.mac_voice]
                result = subprocess.run(cmd, capture_output=True, text=True)
                if result.returncode == 0:
                    (folder / "ready").write_text(self.server.preview_profile)
                    state["notice"] = "Preview rendered. Watch and listen before approving."
                else:
                    (folder / "render.log").write_text(result.stdout + result.stderr)
                    state["notice"] = f"Render failed. Details: {folder / 'render.log'}"
                    if "SLT requires" in result.stderr:
                        state["notice"] = "The SLT narrator needs the FFmpeg Flite filter or the flite executable on PATH."
        elif action == "approve" and self.preview_ready(folder) and not edits:
            target = self.server.exports / CURRICULUM[episode-1][0] / folder.name
            target.mkdir(parents=True, exist_ok=True)
            for name in sorted(FILES):
                shutil.copy2(folder / name, target / name)
            state.update(decision="approved", exported=str(target), feedback=field("feedback"),
                         notice="Approved. The upload files are ready in your export folder.")
        else:
            return self.send_error(400, "Save narration changes as a revision first.")
        save(root)
        self.send_response(303)
        self.send_header("Location", "/" if action == "approve" else f"/?episode={episode}")
        self.end_headers()

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=8765)
    parser.add_argument("--mac-voice")
    parser.add_argument("--exports", type=Path, default=Path.home() / "Movies" / "Vidhi Explains")
    args = parser.parse_args()
    args.exports.expanduser().mkdir(parents=True, exist_ok=True)
    with HTTPServer(("127.0.0.1", args.port), Studio) as server:
        server.voice = "mac" if args.mac_voice else "flite"
        server.preview_profile = f"english-v1:{server.voice}:{args.mac_voice or 'slt'}"
        server.mac_voice = args.mac_voice
        server.exports = args.exports.expanduser().resolve()
        print(f"Studio: http://127.0.0.1:{args.port}", flush=True)
        server.serve_forever()

if __name__ == "__main__":
    main()
