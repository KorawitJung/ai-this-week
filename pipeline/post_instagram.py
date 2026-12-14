"""Post a merged news clip to the owner's Instagram as a Reel, with its sources in the first comment.

    python pipeline/post_instagram.py check                  the account, and which clips are on it
    python pipeline/post_instagram.py post <id> --dry-run    show what would be posted, send nothing
    python pipeline/post_instagram.py post <id> [<id> ...]   post it, public at once

Instagram has no private upload, and its API cannot delete a post. Instagram fetches the video itself, from this
public repository at the commit on main, so only a merged clip can go up.
INSTAGRAM_ACCESS_TOKEN comes from .env, made in the Meta app under "API setup with Unified login".
Set up: docs/instagram-upload.md.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from make_clip import OUT, ROOT, SPECS, load_dotenv  # noqa: E402
from upload_youtube import IN_COMMENT, require_merged  # noqa: E402

HOST, VERSION = "https://graph.facebook.com", "v27.0"
USERNAME = "promptswithfacts"     # a token can cover several accounts; post to no other
RAW = "https://raw.githubusercontent.com/KorawitJung/ai-this-week"
TOKEN = "INSTAGRAM_ACCESS_TOKEN"
CAPTION_LIMIT, TAG_LIMIT = 2200, 30
COMMENT_LIMIT = 2000     # Meta's docs give no figure for a comment, so stay under the caption's
POLL_SECONDS, POLLS = 30, 20


def hide(text: str, token: str) -> str:
    return text.replace(token, "[token]") if token else text


def call(method: str, path: str, **fields: str) -> dict:
    token = os.environ.get(TOKEN, "")
    if not token:
        raise SystemExit(f"{TOKEN} is not set in .env; see docs/instagram-upload.md")
    data = urllib.parse.urlencode(fields)
    url = f"{HOST}/{VERSION}/{path}" + (f"?{data}" if method == "GET" and data else "")
    req = urllib.request.Request(url, data.encode() if method == "POST" else None,
                                 {"Authorization": f"Bearer {token}"}, method=method)
    tries = 4 if method == "GET" else 1     # a POST that got no answer may still have worked, so never repeat it
    for n in range(tries):
        try:
            with urllib.request.urlopen(req, timeout=120) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            raise SystemExit(hide(f"Instagram refused {method} {path} ({e.code}): "
                                  f"{e.read().decode('utf-8', 'replace')[:500]}", token)) from None
        except (OSError, ValueError) as e:
            if n == tries - 1:
                raise SystemExit(hide(f"no clear answer from Instagram to {method} {path}: {e}", token)) from None
            time.sleep(10)


def account(api) -> str:
    """The Instagram account's ID. With a Unified login token, /me is a system user and not the account."""
    found = api("GET", "me/assigned_instagram_accounts", fields="id,username")["data"]
    for a in found:
        if a.get("username") == USERNAME:
            return a["id"]
    raise SystemExit(f"the token does not cover @{USERNAME}, only: "
                     f"{', '.join(a.get('username', a['id']) for a in found) or 'no account'}")


def main_commit() -> str:
    return subprocess.run(["git", "-C", str(ROOT), "rev-parse", "origin/main"],
                          capture_output=True, text=True, check=True).stdout.strip()


def check_caption(clip_id: str, caption: str) -> None:
    tags = len(re.findall(r"#[^\s#]", caption))
    if len(caption) > CAPTION_LIMIT or tags > TAG_LIMIT:
        raise SystemExit(f"{clip_id}: the caption has {len(caption)} characters and {tags} hashtags; "
                         f"Instagram allows {CAPTION_LIMIT} and {TAG_LIMIT}")


def split_comment(text: str) -> list[str]:
    parts = [""]
    for line in text.strip().split("\n"):
        if parts[-1] and len(parts[-1]) + 1 + len(line) > COMMENT_LIMIT:
            parts.append(line)
        else:
            parts[-1] = f"{parts[-1]}\n{line}" if parts[-1] else line
    return parts


def clean_caption(text: str) -> str:
    """Without the line that points to the sources, which captions made before 2026-12-14 still have."""
    kept = "\n".join(line for line in text.splitlines() if line.strip() != IN_COMMENT)
    return re.sub(r"\n{3,}", "\n\n", kept).strip()


def headline(caption: str) -> str:
    return next((x.strip() for x in caption.splitlines() if x.strip()), "")


def on_account(caption: str, me: str, api) -> dict | None:
    """The same headline among the account's latest posts: posted by hand, or posted when the reply got lost."""
    posts = api("GET", f"{me}/media", fields="id,caption,permalink", limit="100")["data"]
    return next((p for p in posts if headline(p.get("caption") or "") == headline(caption)), None)


def report(me: str, api=call) -> None:
    """Every rendered clip against the account, so a clip posted by hand under another headline shows up."""
    posts = api("GET", f"{me}/media", fields="id,caption,permalink,timestamp", limit="100")["data"]
    known = {}
    print("\nclips:")
    for f in sorted(SPECS.glob("*.json")):
        text = OUT / f.stem / "caption.txt"
        if text.is_file():
            head = headline(text.read_text(encoding="utf-8"))
            hit = next((p for p in posts if headline(p.get("caption") or "") == head), None)
            if hit:
                known[hit["id"]] = f.stem
            print(f"  {f.stem}: {hit['permalink'] if hit else 'NOT on the account'}  {head}")
    print("\nposts that match no clip (posted by hand with another headline?):")
    for p in posts:
        if p["id"] not in known:
            print(f"  {p.get('timestamp', '')[:10]} {p['permalink']}  {headline(p.get('caption') or '')[:70]}")


def wait_ready(clip_id: str, box: str, api) -> str:
    """The container's last state. IN_PROGRESS here means Instagram was still working when we stopped asking."""
    state = "IN_PROGRESS"
    for n in range(POLLS):
        if n:
            time.sleep(POLL_SECONDS)
        state = api("GET", box, fields="status_code")["status_code"]
        if state != "IN_PROGRESS":
            break
    return state


def post(clip_id: str, api=call, dry_run: bool = False, sources: bool = True) -> None:
    folder = OUT / clip_id
    record = folder / "instagram.json"
    if not (SPECS / f"{clip_id}.json").is_file() or not (folder / "clip.mp4").is_file():
        raise SystemExit(f"{clip_id}: no such rendered clip")
    done = json.loads(record.read_text(encoding="utf-8")) if record.is_file() else {}
    save = lambda: record.write_text(json.dumps(done, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")   # noqa: E731
    if done.get("url") and not done.get("comments_left"):
        print(f"{clip_id}: already posted, {done['url']}")
        return
    require_merged(clip_id)
    caption = clean_caption((folder / "caption.txt").read_text(encoding="utf-8"))
    comments = split_comment((folder / "comment.txt").read_text(encoding="utf-8")) if sources else []
    check_caption(clip_id, caption)
    files = f"{RAW}/{main_commit()}/clips/{clip_id}"
    if dry_run:
        print(f"{clip_id}: would post {files}/clip.mp4\n\n{caption}\n")
        for c in comments:
            print(f"--- comment ---\n{c}\n")
        return

    if not done.get("url"):
        me = account(api)
        seen = on_account(caption, me, api)
        if seen:   # ours only when an earlier run got as far as a container
            done.update(media_id=seen["id"], url=seen["permalink"], comments_left=comments if done.get("container") else [])
            save()
            print(f"{clip_id}: already on the account, {done['url']}")
        else:
            state = api("GET", done["container"], fields="status_code")["status_code"] if done.get("container") else ""
            if state == "PUBLISHED":
                raise SystemExit(f"{clip_id}: Instagram says it is already published, but the account does not list it yet; "
                                 "run this again in a few minutes")
            if state not in ("IN_PROGRESS", "FINISHED"):
                done["container"] = api("POST", f"{me}/media", media_type="REELS", video_url=f"{files}/clip.mp4",
                                        cover_url=f"{files}/cover.jpg", caption=caption, share_to_feed="true",
                                        is_ai_generated="true")["id"]   # every clip has an AI voice
                save()   # before publishing: a lost reply must not lead to a second post
            state = wait_ready(clip_id, done["container"], api)
            if state != "FINISHED":
                raise SystemExit(f"{clip_id}: not posted, Instagram's state for the video is {state}")
            done["media_id"] = api("POST", f"{me}/media_publish", creation_id=done["container"])["id"]
            done.update(url=f"media {done['media_id']}", comments_left=comments)
            save()
            done["url"] = api("GET", done["media_id"], fields="permalink")["permalink"]
            save()
            print(f"{clip_id}: posted, {done['url']}")
    while done.get("comments_left"):
        api("POST", f"{done['media_id']}/comments", message=done["comments_left"][0])
        done["comments_left"].pop(0)
        save()


def main(argv: list[str]) -> int:
    for stream in (sys.stdout, sys.stderr):   # a Windows console may not be UTF-8
        stream.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("check")
    p = sub.add_parser("post")
    p.add_argument("ids", nargs="+")
    p.add_argument("--dry-run", action="store_true")
    p.add_argument("--no-sources", action="store_true", help="leave the sources comment to the owner")
    a = ap.parse_args(argv)
    load_dotenv()
    if a.cmd == "check":
        me = account(call)
        got = call("GET", me, fields="username,media_count")
        print(f"@{got['username']}, {got.get('media_count')} posts")
        report(me)
        return 0
    for clip_id in a.ids:
        post(clip_id, dry_run=a.dry_run, sources=not a.no_sources)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
