"""Upload a merged news clip to the owner's YouTube channel as a Short.

    python pipeline/upload_youtube.py login                    sign in once; the owner does this in the browser
    python pipeline/upload_youtube.py upload <id> --dry-run    show the title and description, send nothing
    python pipeline/upload_youtube.py upload <id> [<id> ...]   upload as public
    python pipeline/upload_youtube.py thumbnail [<id> ...]     put cover.jpg on uploaded clips; no id means every one without it

YouTube makes any vertical video up to three minutes a Short, so there is no separate Shorts call.
An upload is public unless --privacy says otherwise (owner, 2026-12-20). YouTube blocks a Short over one minute
that has any copyright claim, so the upload prints a note to read the claim result in YouTube Studio.
YOUTUBE_CLIENT_ID and YOUTUBE_CLIENT_SECRET come from .env; login adds YOUTUBE_REFRESH_TOKEN there.
"""

from __future__ import annotations

import argparse
import base64
import hashlib
import http.client
import http.server
import json
import os
import re
import secrets
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import webbrowser
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import utf8_output  # noqa: E402
from make_clip import OUT, ROOT, SPECS, load_dotenv  # noqa: E402

AUTH = "https://accounts.google.com/o/oauth2/v2/auth"
TOKEN = "https://oauth2.googleapis.com/token"
UPLOAD = "https://www.googleapis.com/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status"
THUMBNAIL = "https://www.googleapis.com/upload/youtube/v3/thumbnails/set?videoId="
SCOPE = "https://www.googleapis.com/auth/youtube.upload"   # upload only: it cannot read, edit or delete videos
NEWS_CATEGORY = "25"       # News & Politics
MAX_SECONDS = 180          # longer than this is not a Short
CLAIM_SECONDS = 60         # over this, any copyright claim blocks the Short worldwide
TITLE_LIMIT, DESCRIPTION_LIMIT = 100, 5000
IN_COMMENT = "ที่มาอยู่ในคอมเมนต์แรก"   # captions made before 2026-12-14 end on this line
TRIES = 6


def metadata(spec: dict, caption: str, sources: str, privacy: str = "public") -> dict:
    """The video resource for videos.insert. YouTube refuses < and > in the title and description."""
    clean = lambda s: s.replace("<", "").replace(">", "").strip()   # noqa: E731
    title = clean(spec["caption_th"]["hook"].replace("*", ""))   # the Thai hook, never the English screen
    # The owner wants no references here (2026-12-14). CC BY and CC BY-SA require naming the author, so only those stay.
    credits = [line for line in sources.splitlines() if ", CC BY" in line]
    text = caption.replace(f"{IN_COMMENT}\n\n", "").replace(IN_COMMENT, "").strip()
    description = clean("\n".join([text] + (["", "เครดิตภาพ"] + credits if credits else [])))
    if not title or len(title) > TITLE_LIMIT:
        raise SystemExit(f"{spec['id']}: the title must be 1 to {TITLE_LIMIT} characters, it is {len(title)}")
    if len(description) > DESCRIPTION_LIMIT:
        raise SystemExit(f"{spec['id']}: the description is {len(description)} characters, YouTube allows {DESCRIPTION_LIMIT}")
    return {"snippet": {"title": title, "description": description, "categoryId": NEWS_CATEGORY,
                        "tags": re.findall(r"#([^\s#]+)", caption),
                        "defaultLanguage": "th", "defaultAudioLanguage": "th"},
            "status": {"privacyStatus": privacy, "selfDeclaredMadeForKids": False}}


def require_merged(clip_id: str, repo: Path = ROOT, names: tuple[str, ...] = ("clip.mp4", "caption.txt", "comment.txt")) -> None:
    """Only what the owner approved by merging may go up: the files must match origin/main exactly."""
    git = lambda *a: subprocess.run(["git", "-C", str(repo), *a], capture_output=True).returncode   # noqa: E731
    if git("fetch", "--quiet", "origin", "main"):
        raise SystemExit("could not fetch origin/main, so the owner's approval cannot be checked")
    for f in (f"content/clips/{clip_id}.json", *(f"clips/{clip_id}/{n}" for n in names)):
        if git("cat-file", "-e", f"origin/main:{f}") or git("diff", "--quiet", "origin/main", "--", f):
            raise SystemExit(f"{clip_id}: {f} is not the version merged to main; merge the clip's pull request first")


def video_shape(video: Path) -> tuple[int, int, float]:
    out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                          "stream=width,height:format=duration", "-of", "json", str(video)],
                         capture_output=True, text=True, check=True).stdout
    d = json.loads(out)
    return d["streams"][0]["width"], d["streams"][0]["height"], float(d["format"]["duration"])


def require_short(clip_id: str, width: int, height: int, seconds: float) -> None:
    if width > height or seconds > MAX_SECONDS:
        raise SystemExit(f"{clip_id}: {width}x{height}, {seconds:.0f} s is not a Short (square or vertical, {MAX_SECONDS} s at most)")


def save_env(key: str, value: str, path: Path = ROOT / ".env") -> None:
    """Set one key in the git-ignored .env and keep every other line."""
    old = path.read_text(encoding="utf-8").splitlines() if path.is_file() else []
    lines = [x for x in old if x.split("=", 1)[0].strip() != key]
    path.write_text("\n".join(lines + [f"{key}={value}"]) + "\n", encoding="utf-8")


def env(key: str) -> str:
    value = os.environ.get(key)
    if not value:
        hint = "run: python pipeline/upload_youtube.py login" if key.endswith("TOKEN") else "see docs/youtube-upload.md"
        raise SystemExit(f"{key} is not set in .env; {hint}")
    return value


def token_call(**fields: str) -> dict:
    body = urllib.parse.urlencode({"client_id": env("YOUTUBE_CLIENT_ID"), "client_secret": env("YOUTUBE_CLIENT_SECRET"),
                                   **fields}).encode()
    try:
        with urllib.request.urlopen(urllib.request.Request(TOKEN, body), timeout=30) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        code = json.loads(e.read() or b"{}").get("error", e.code)
        hint = "; the sign-in has expired, run login again" if code == "invalid_grant" else ""
        raise SystemExit(f"Google refused the sign-in: {code}{hint}") from None


def login() -> None:
    client = env("YOUTUBE_CLIENT_ID")
    env("YOUTUBE_CLIENT_SECRET")
    verifier, state, got = secrets.token_urlsafe(64), secrets.token_urlsafe(16), {}

    class Back(http.server.BaseHTTPRequestHandler):
        def do_GET(self):   # noqa: N802
            q = dict(urllib.parse.parse_qsl(urllib.parse.urlsplit(self.path).query))
            ours = secrets.compare_digest(q.get("state", ""), state)
            if ours:
                got.update(q)
            self.send_response(200 if ours else 400)
            self.send_header("Content-Type", "text/plain; charset=utf-8")
            self.end_headers()
            self.wfile.write("กลับไปดูผลในหน้าต่างคำสั่งได้เลย".encode() if ours else b"")

        def log_message(self, *a):   # the request line holds the sign-in code
            pass

    server = http.server.HTTPServer(("127.0.0.1", 0), Back)
    redirect = f"http://127.0.0.1:{server.server_port}"
    challenge = base64.urlsafe_b64encode(hashlib.sha256(verifier.encode()).digest()).rstrip(b"=").decode()
    url = AUTH + "?" + urllib.parse.urlencode({
        "client_id": client, "redirect_uri": redirect, "response_type": "code", "scope": SCOPE, "state": state,
        "code_challenge": challenge, "code_challenge_method": "S256", "prompt": "consent"})
    print(f"Sign in and pick the channel in the browser. If it did not open:\n{url}")
    webbrowser.open(url)
    server.timeout, end = 5, time.time() + 300
    while not got and time.time() < end:
        server.handle_request()
    server.server_close()
    if "code" not in got:
        raise SystemExit(f"not signed in: {got.get('error', 'no answer within 5 minutes')}")
    token = token_call(grant_type="authorization_code", code=got["code"], code_verifier=verifier, redirect_uri=redirect)
    save_env("YOUTUBE_REFRESH_TOKEN", token["refresh_token"])
    print("Signed in. The token is in .env, which git ignores.")


def _send(url: str, method: str, headers: dict, data: bytes = b"") -> tuple[int, dict, bytes]:
    try:
        with urllib.request.urlopen(urllib.request.Request(url, data, headers, method=method), timeout=300) as r:
            return r.status, dict(r.headers), r.read()
    except urllib.error.HTTPError as e:   # 308 "resume incomplete" arrives here too
        return e.code, dict(e.headers), e.read()


def send_video(meta: dict, video: bytes, token: str, send=_send, wait=time.sleep) -> dict:
    """Resumable upload. After a dropped connection it asks YouTube what arrived, so one clip never goes up twice."""
    auth = {"Authorization": f"Bearer {token}"}
    status, head, body = send(UPLOAD, "POST", {
        **auth, "Content-Type": "application/json; charset=UTF-8", "X-Upload-Content-Type": "video/mp4",
        "X-Upload-Content-Length": str(len(video))}, json.dumps(meta).encode())
    session = {k.lower(): v for k, v in head.items()}.get("location")
    if status != 200 or not session:
        raise SystemExit(f"YouTube refused the upload ({status}): {body.decode('utf-8', 'replace')[:500]}")
    at, ask = 0, False
    for n in range(TRIES):
        try:
            if ask:
                status, head, body = send(session, "PUT", {**auth, "Content-Range": f"bytes */{len(video)}"})
            else:
                status, head, body = send(session, "PUT", {
                    **auth, "Content-Type": "video/mp4",
                    "Content-Range": f"bytes {at}-{len(video) - 1}/{len(video)}"}, video[at:])
        except (OSError, http.client.HTTPException):
            status = 0
        if status in (200, 201):
            return json.loads(body)
        if status == 308:
            got = {k.lower(): v for k, v in head.items()}.get("range")
            at, ask = (int(got.rsplit("-", 1)[1]) + 1 if got else 0), False
        elif status == 0 or status >= 500:
            ask = True
            wait(2 ** n)
        else:
            raise SystemExit(f"YouTube stopped the upload ({status}): {body.decode('utf-8', 'replace')[:500]}")
    raise SystemExit("the upload kept failing; look in YouTube Studio before you try again, it may have arrived")


def upload(clip_id: str, privacy: str, dry_run: bool) -> None:
    folder = OUT / clip_id
    spec_file, record = SPECS / f"{clip_id}.json", folder / "youtube.json"
    if not spec_file.is_file() or not (folder / "clip.mp4").is_file():
        raise SystemExit(f"{clip_id}: no such rendered clip")
    if record.is_file():
        print(f"{clip_id}: already uploaded, {json.loads(record.read_text(encoding='utf-8'))['url']}")
        return
    require_merged(clip_id)
    width, height, seconds = video_shape(folder / "clip.mp4")
    require_short(clip_id, width, height, seconds)
    meta = metadata(json.loads(spec_file.read_text(encoding="utf-8")), (folder / "caption.txt").read_text(encoding="utf-8"),
                    (folder / "comment.txt").read_text(encoding="utf-8"), privacy)
    if seconds > CLAIM_SECONDS:
        print(f"{clip_id}: {seconds:.0f} s. Over {CLAIM_SECONDS} s, any copyright claim blocks the Short; check its claims in Studio.")
    if dry_run:
        print(f"{clip_id}: would upload as {privacy}\n{meta['snippet']['title']}\n\n{meta['snippet']['description']}\n")
        return
    access = token_call(grant_type="refresh_token", refresh_token=env("YOUTUBE_REFRESH_TOKEN"))["access_token"]
    video = send_video(meta, (folder / "clip.mp4").read_bytes(), access)
    url = f"https://www.youtube.com/shorts/{video['id']}"
    record.write_text(json.dumps({"url": url, "video_id": video["id"], "privacy": privacy}, indent=1) + "\n", encoding="utf-8")
    print(f"{clip_id}: uploaded as {privacy} to {video.get('snippet', {}).get('channelTitle', 'your channel')}\n"
          f"  {url}\n  https://studio.youtube.com/video/{video['id']}/edit")


def set_thumbnails(clip_ids: list[str], folder: Path = OUT, final: bool = True, send=_send) -> list[str]:
    """Put each uploaded clip's cover.jpg on YouTube and return what went wrong; it never raises, so the queue goes on.

    YouTube may ignore a cover sent while the Short is still processing, and the upload-only sign-in can't read that
    state. So a pass soon after an upload uses final=False, which leaves the clip unmarked for the next run to repeat.
    """
    todo = []
    for clip_id in clip_ids:
        record = folder / clip_id / "youtube.json"
        if record.is_file():
            saved = json.loads(record.read_text(encoding="utf-8"))
            if not saved.get("thumbnail"):
                todo.append((clip_id, record, saved))
    if not todo:
        return []
    problems, access = [], None
    for clip_id, record, saved in todo:
        try:
            require_merged(clip_id, names=("cover.jpg",))
            access = access or token_call(grant_type="refresh_token", refresh_token=env("YOUTUBE_REFRESH_TOKEN"))["access_token"]
            status, _, body = send(THUMBNAIL + saved["video_id"], "POST",
                                   {"Authorization": f"Bearer {access}", "Content-Type": "image/jpeg"},
                                   (OUT / clip_id / "cover.jpg").read_bytes())
        except (SystemExit, OSError, http.client.HTTPException) as e:
            problems.append(f"{clip_id}: cover not set: {e}")
            continue
        if status != 200:
            problems.append(f"{clip_id}: cover not set ({status}): {body.decode('utf-8', 'replace')[:300]}")
            if status in (401, 403, 429):   # the sign-in, the quota or the day's cover limit: the rest would fail too
                break
            continue
        if final:
            record.write_text(json.dumps({**saved, "thumbnail": True}, indent=1) + "\n", encoding="utf-8")
        print(f"{clip_id}: cover set on {saved['url']}")
    return problems


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("login")
    up = sub.add_parser("upload")
    up.add_argument("ids", nargs="+")
    up.add_argument("--privacy", choices=("private", "unlisted", "public"), default="public",
                    help="public by default (owner, 2026-12-20)")
    up.add_argument("--dry-run", action="store_true")
    sub.add_parser("thumbnail").add_argument("ids", nargs="*")
    a = ap.parse_args(argv)
    load_dotenv()
    if a.cmd == "login":
        login()
    elif a.cmd == "thumbnail":
        problems = set_thumbnails(a.ids or sorted(p.parent.name for p in OUT.glob("*/youtube.json")))
        print("\n".join(problems))
        return 1 if problems else 0
    else:
        for clip_id in a.ids:
            upload(clip_id, a.privacy, a.dry_run)
    return 0


if __name__ == "__main__":
    utf8_output()
    sys.exit(main(sys.argv[1:]))
