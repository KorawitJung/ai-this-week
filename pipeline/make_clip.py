"""Make a 9:16 Thai news clip from one story in the AI Daily brief.

    python pipeline/make_clip.py draft [--item 1] [--also URL]   write content/clips/<id>.json and fetch its images
    python pipeline/make_clip.py check [files...]     refuse a clip whose text or images break the rules
    python pipeline/make_clip.py render [files...]    clips/<id>/clip.mp4 and clips/<id>/sources.json
    python pipeline/make_clip.py add-image <id> <image> --prompt "..."   add a picture you drew in the Gemini app

The story text comes from the dashboard's checked Thai brief, never written here. A clip reaches
the public only through a merged pull request, like a Top 5. Images come from two sources:
  og_image    the preview image the news page sets for sharing, shown with the outlet's credit
  page_image  up to three large images from inside the same article, with the same credit
  gemini    an illustration drawn by Gemini, always labelled as AI: through the API when GEMINI_API_KEY
            is set, or drawn by hand in the Gemini app and added with add-image
Every image carries a fixed on-screen label by kind, so no image can pass as a photo of the event.
"""

from __future__ import annotations

import argparse
import base64
import json
import os
import re
import subprocess
import sys
import tempfile
import urllib.parse
import urllib.request
from datetime import datetime
from pathlib import Path

from common import compile_words, fetch_json, find_words, read_json, write_json
from config import BKK, BLOCKED_WORDS, MONEY_WORDS, ROOT, USER_AGENT

DASHBOARD_BRIEF = "https://raw.githubusercontent.com/KorawitJung/ai-news-dashboard/main/brief/summary.json"
SPECS = ROOT / "content" / "clips"
OUT = ROOT / "clips"
TEMPLATE = Path(__file__).with_name("clip.html")

# The on-screen label and the licence are fixed per kind. The draft can't choose softer wording.
KINDS = {
    "og_image": {"label": "ภาพจากแหล่งข่าว", "license": "Copyright of the rights holder. Shown small with credit; the owner decides on merge."},
    "page_image": {"label": "ภาพจากแหล่งข่าว", "license": "Copyright of the rights holder. Shown small with credit; the owner decides on merge."},
    "gemini": {"label": "ภาพสร้างด้วย AI", "license": "Generated with Gemini for this clip. Not a photo of the event."},
}
BEAT_MAX = 45
BEATS = (2, 6)
SECONDS_PER_BEAT = 4
INTRO_SECONDS = 3
OUTRO_SECONDS = 3
FPS = 24
def load_dotenv(path: Path = ROOT / ".env") -> None:
    """Read KEY=value lines from the git-ignored .env. A variable already set in the environment wins."""
    if not path.is_file():
        return
    for line in path.read_text(encoding="utf-8").splitlines():
        key, sep, value = line.partition("=")
        key, value = key.strip(), value.strip().strip('"').strip("'")
        if sep and key and not key.startswith("#") and value:
            os.environ.setdefault(key, value)


BLOCKED_RE = compile_words(BLOCKED_WORDS)
MONEY_RE = compile_words(MONEY_WORDS)


def fetch(url: str, limit: int | None = None) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read(limit) if limit else r.read()


def image_ext(data: bytes) -> str | None:
    if data[:4] == b"\x89PNG":
        return ".png"
    if data[:3] == b"\xff\xd8\xff":
        return ".jpg"
    if data[:4] == b"RIFF" and data[8:12] == b"WEBP":
        return ".webp"
    return None


PAGE_IMAGES = 3            # images taken from inside one article, besides its share image
MIN_IMAGE_BYTES = 40_000   # smaller files are icons and related-post thumbnails


def og_image(html: str) -> str | None:
    for pat in (r'<meta[^>]+property=["\']og:image["\'][^>]+content=["\']([^"\']+)',
                r'<meta[^>]+content=["\']([^"\']+)["\'][^>]+property=["\']og:image["\']'):
        m = re.search(pat, html)
        if m:
            return m.group(1).replace("&amp;", "&")
    return None


def picture_key(url: str) -> str:
    """The file name in an image link without its size variant, so one picture in two sizes counts once.
    Google: 1920x1080_Sweaters.max-1440x810.png and 1920x1080_Sweaters.width-1200.format-webp.webp."""
    name = urllib.parse.urlsplit(url).path.rsplit("/", 1)[-1].lower()
    name = re.sub(r"\.(?:max|width|height|fill|format)-[^.]+", "", name)
    return name.rsplit(".", 1)[0]


def article_images(html: str) -> list[str]:
    """Large image links inside the page's <article>, or the whole page when it has none, in page order.
    A tag that says it is shown under 300px wide (sizes="125px", width="96") is an avatar or icon."""
    m = re.search(r"<article\b.*?</article>", html, re.S)
    body = m.group(0) if m else html
    out = []
    for tag in re.findall(r"<img\b[^>]*>", body):
        src = re.search(r"""\ssrc=["'](https://[^"']+)["']""", tag)
        shown = re.search(r"""\s(?:sizes|width)=["']?(\d+)(?:px)?["'\s>]""", tag)
        if not src or (shown and int(shown.group(1)) < 300):
            continue
        url = src.group(1).replace("&amp;", "&")
        if url not in out:
            out.append(url)
    return out


def gemini_image(prompt: str, key: str) -> bytes:
    model = os.environ.get("GEMINI_IMAGE_MODEL", "gemini-2.5-flash-image")
    body = json.dumps({"contents": [{"parts": [{"text": prompt}]}]}).encode()
    req = urllib.request.Request(
        f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",
        data=body, headers={"Content-Type": "application/json", "x-goog-api-key": key})
    with urllib.request.urlopen(req, timeout=120) as r:
        res = json.load(r)
    for part in res["candidates"][0]["content"]["parts"]:
        if "inlineData" in part:
            return base64.b64decode(part["inlineData"]["data"])
    raise ValueError("Gemini returned no image")


def split_beats(summary: str) -> list[str]:
    """First draft of the on-screen lines: the summary cut at spaces, since the title is already on screen. Edit in the PR."""
    beats, line = [], ""
    for word in summary.split():
        if line and len(line) + 1 + len(word) > BEAT_MAX:
            beats.append(line)
            line = word
        else:
            line = f"{line} {word}".strip()
    if line:
        beats.append(line)
    return beats[: BEATS[1]]


def draft(item_no: int, also: list[str]) -> Path:
    brief = fetch_json(DASHBOARD_BRIEF)
    story = brief["items"][item_no - 1]
    day = datetime.fromisoformat(brief["generated"]).astimezone(BKK).date().isoformat()
    clip_id = f"{day}-{item_no}"
    img_dir = OUT / clip_id / "img"
    img_dir.mkdir(parents=True, exist_ok=True)

    images, skipped = [], {}
    pages = [(story["url"], story["source"])] + [(u, urllib.parse.urlsplit(u).hostname.removeprefix("www.")) for u in also]
    seen: set[bytes] = set()
    keys: set[str] = set()
    for n, (page, outlet) in enumerate(pages, 1):
        try:
            html = fetch(page, 2_000_000).decode("utf-8", "ignore")
        except Exception as e:  # an outlet may block robots; the clip goes on without its images
            skipped[page] = str(e)[:160]
            continue
        share = og_image(html)
        found = ([("og_image", share)] if share else []) + [("page_image", u) for u in article_images(html) if u != share]
        taken = 0
        for kind, url in found:
            if kind == "page_image" and taken >= PAGE_IMAGES:
                break
            if picture_key(url) in keys:
                continue
            try:
                data = fetch(url)
            except Exception as e:
                skipped[url[:120]] = str(e)[:160]
                continue
            ext = image_ext(data)
            if not ext or len(data) < MIN_IMAGE_BYTES or data in seen:
                continue
            seen.add(data)
            keys.add(picture_key(url))
            taken += kind == "page_image"
            name = f"img/{n}-{len(seen)}{ext}"
            (img_dir.parent / name).write_bytes(data)
            images.append({"kind": kind, "file": name, "credit": f"ภาพ: {outlet}", "source_page": page, "image_url": url})
        if not any(im["source_page"] == page for im in images):
            skipped[page] = "no usable image on the page"

    key = os.environ.get("GEMINI_API_KEY")
    if key:
        prompt = (f"A flat, abstract editorial illustration about: {story['title_en']}. "
                  "Vertical 9:16. Simple shapes and bold colours. No people, no faces, no logos, no text, "
                  "nothing photorealistic, nothing that looks like a photo of a real event.")
        for n in (1, 2):
            try:
                data = gemini_image(prompt, key)
                ext = image_ext(data) or ".png"
                (img_dir / f"gemini-{n}{ext}").write_bytes(data)
                images.append({"kind": "gemini", "file": f"img/gemini-{n}{ext}", "credit": "สร้างด้วย Gemini",
                               "prompt": prompt})
            except Exception as e:
                skipped[f"gemini-{n}"] = str(e)[:160]
    else:
        skipped["gemini"] = "GEMINI_API_KEY is not set"

    spec = {
        "id": clip_id,
        "story": {k: story[k] for k in ("title_th", "summary_th", "title_en", "url", "source")},
        "from": f"ai-news-dashboard brief/summary.json item {item_no}, generated {brief['generated']}",
        "beats": split_beats(story["summary_th"]),
        "images": [{**im, **KINDS[im["kind"]]} for im in images],
        "skipped": skipped,
        "written_by": "make_clip.py draft",
        "written_at": datetime.now(BKK).isoformat(timespec="seconds"),
    }
    path = SPECS / f"{clip_id}.json"
    write_json(path, spec)
    return path


def add_image(clip_id: str, image: Path, prompt: str, specs: Path = SPECS, out: Path = OUT) -> Path:
    """Add a picture made in the Gemini app to a drafted clip. Adding the same picture twice changes nothing."""
    spec_path = specs / f"{clip_id}.json"
    spec = read_json(spec_path)
    if spec is None:
        raise SystemExit(f"{spec_path} not found: run draft first")
    if not prompt.strip():
        raise SystemExit("--prompt is required: write what you asked Gemini for")
    data = image.read_bytes()
    ext = image_ext(data)
    if not ext:
        raise SystemExit(f"{image} is not a png, jpeg or webp")
    img_dir = out / clip_id / "img"
    for im in spec["images"]:
        old = out / clip_id / im["file"]
        if old.is_file() and old.read_bytes() == data:
            return old
    n = 1 + sum(1 for im in spec["images"] if im["kind"] == "gemini")
    while any((img_dir / f"gemini-{n}{e}").exists() for e in (".png", ".jpg", ".webp")):
        n += 1
    img_dir.mkdir(parents=True, exist_ok=True)
    (img_dir / f"gemini-{n}{ext}").write_bytes(data)
    spec["images"].append({"kind": "gemini", "file": f"img/gemini-{n}{ext}", "credit": "สร้างด้วย Gemini",
                           "prompt": prompt.strip(), "made_in": "Gemini app, added by hand", **KINDS["gemini"]})
    write_json(spec_path, spec)
    return img_dir / f"gemini-{n}{ext}"


def problems(spec: dict, name: str, root: Path = OUT) -> list[str]:
    out = []
    beats = spec.get("beats")
    if not isinstance(beats, list) or not BEATS[0] <= len(beats) <= BEATS[1]:
        out.append(f"{name}: beats must be a list of {BEATS[0]} to {BEATS[1]} lines")
        beats = []
    for i, b in enumerate(beats, 1):
        text = b.replace("*", "") if isinstance(b, str) else ""
        if not text.strip():
            out.append(f"{name} beat {i}: empty")
        elif len(text) > BEAT_MAX:
            out.append(f"{name} beat {i}: {len(text)} characters, the limit is {BEAT_MAX}")
    story = spec.get("story") or {}
    if not str(story.get("url", "")).startswith("https://"):
        out.append(f"{name}: story.url must be the https link of the brief item")
    texts = [b for b in beats if isinstance(b, str)] + [str(story.get("title_th", ""))]
    if find_words(BLOCKED_RE, *texts):
        out.append(f"{name}: mentions a topic kept off the site ({', '.join(find_words(BLOCKED_RE, *texts))})")
    if find_words(MONEY_RE, *texts):
        out.append(f"{name}: talks about money ({', '.join(find_words(MONEY_RE, *texts))}); clips carry no investment warning, pick another story")

    images = spec.get("images")
    if not isinstance(images, list) or not images:
        return out + [f"{name}: needs at least one image"]
    for i, im in enumerate(images, 1):
        where = f"{name} image {i}"
        kind = KINDS.get(im.get("kind"))
        if not kind:
            out.append(f"{where}: kind must be one of {', '.join(KINDS)}")
            continue
        for field in ("label", "license"):
            if im.get(field) != kind[field]:
                out.append(f"{where}: {field} must be exactly {kind[field]!r} for {im['kind']}")
        if not str(im.get("credit", "")).strip():
            out.append(f"{where}: credit is missing")
        if im["kind"] in ("og_image", "page_image") and not str(im.get("source_page", "")).startswith("https://"):
            out.append(f"{where}: an og_image needs the https source_page it came from")
        if not (root / str(spec.get("id")) / str(im.get("file"))).is_file():
            out.append(f"{where}: file {im.get('file')} is missing")
    return out


def render(spec: dict) -> Path:
    from playwright.sync_api import sync_playwright

    folder = OUT / spec["id"]
    page_file = folder / "_clip.html"
    page_file.write_text(TEMPLATE.read_text(encoding="utf-8"), encoding="utf-8")
    timing = {"intro": INTRO_SECONDS, "story": len(spec["beats"]) * SECONDS_PER_BEAT, "outro": OUTRO_SECONDS}
    seconds = sum(timing.values())
    try:
        with tempfile.TemporaryDirectory() as tmp, sync_playwright() as p:
            browser = p.chromium.launch()
            page = browser.new_page(viewport={"width": 720, "height": 1280})
            page.add_init_script("window.CLIP=" + json.dumps({**spec, "timing": timing}, ensure_ascii=False))
            page.goto(page_file.as_uri())
            page.wait_for_load_state("networkidle")
            page.evaluate("document.fonts.ready")
            for n in range(seconds * FPS):
                page.evaluate(f"render({n / FPS})")
                page.screenshot(path=str(Path(tmp) / f"{n:04d}.png"))
            browser.close()
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS),
                            "-i", str(Path(tmp) / "%04d.png"), "-vf", "scale=1080:1920:flags=lanczos",
                            "-c:v", "libx264", "-pix_fmt", "yuv420p", "-movflags", "+faststart",
                            str(folder / "clip.mp4")], check=True)
    finally:
        page_file.unlink(missing_ok=True)
    write_json(folder / "sources.json", {"story": spec["story"], "from": spec["from"], "images": spec["images"]})
    return folder / "clip.mp4"


def main(argv: list[str]) -> int:
    if argv[:1] == ["add-image"]:
        ap = argparse.ArgumentParser(prog="make_clip.py add-image")
        ap.add_argument("clip_id")
        ap.add_argument("image", type=Path)
        ap.add_argument("--prompt", required=True, help="what you asked Gemini to draw")
        a = ap.parse_args(argv[1:])
        print(add_image(a.clip_id, a.image, a.prompt))
        return 0
    ap = argparse.ArgumentParser()
    ap.add_argument("command", choices=("draft", "check", "render"))
    ap.add_argument("files", nargs="*", type=Path)
    ap.add_argument("--item", type=int, default=1)
    ap.add_argument("--also", action="append", default=[], help="another outlet's page on the same story, for its image")
    a = ap.parse_args(argv)
    if a.command == "draft":
        load_dotenv()
        print(draft(a.item, a.also))
        return 0
    paths = a.files or sorted(SPECS.glob("*.json"))
    found = []
    for p in paths:
        found += problems(read_json(p), str(p))
    for msg in found:
        print(f"::error::{msg}")
    if found:
        return 1
    if a.command == "render":
        for p in paths:
            print(render(read_json(p)))
    else:
        print(f"OK: {len(paths)} clip file(s) pass")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
