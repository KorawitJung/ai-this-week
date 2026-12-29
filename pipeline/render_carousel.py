"""Render the Instagram / TikTok carousel for every week that has a Top 5.

    python pipeline/render_carousel.py [--week 2026-11-29] [--site site]

Needs the built site/ and Playwright with Chromium. Writes, per week and language:
  carousel/<week>/<lang>-01.png ... -07.png   1080x1350 slides (cover, five stories, follow)
  carousel/<week>/caption-<lang>.txt          a ready-to-paste caption with hashtags
and carousel/index.json, which the studio page reads. The daily job stopped running this
on 2026-12-29 and carousel/ left the repository, because the weekly Top 5 stopped. The folder is copied into site/.
"""

from __future__ import annotations

import argparse
import functools
import hashlib
import http.server
import json
import os
import shutil
import sys
import threading
from pathlib import Path

ROOT = Path(os.environ.get("AITW_ROOT") or Path(__file__).resolve().parent.parent)
SLIDES = 7
LANGS = ("th", "en")
TAGS = {
    "th": "#AIสัปดาห์นี้ #ข่าวAI #AI #เทคโนโลยี #ปัญญาประดิษฐ์ #สรุปข่าว",
    "en": "#AIThisWeek #AInews #AI #tech #ArtificialIntelligence",
}


def caption(top: dict, lang: str) -> str:
    lines = [top[f"cover_{lang}"], ""]
    for i, it in enumerate(top["items"], 1):
        lines.append(f"{i}. {it[f'title_{lang}']}")
    lines.append("")
    if any(it.get("money") for it in top["items"]):
        lines.append("⚠️ " + ("บางข่าวพูดถึงหุ้นหรือการลงทุน เป็นข่าว ไม่ใช่คำแนะนำการลงทุน" if lang == "th"
                             else "Some stories mention stocks or investing. News, not investment advice."))
    lines.append(("อ่านเต็ม ๆ และดูตัวเลขทั้งสัปดาห์: " if lang == "th" else "Full story and the week's numbers: ")
                 + "korawitjung.github.io/ai-this-week")
    lines += ["", TAGS[lang]]
    return "\n".join(lines) + "\n"


def serve(site: Path) -> tuple[http.server.ThreadingHTTPServer, int]:
    class Quiet(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *args):  # noqa: D102 - keep the CI log readable
            pass
    handler = functools.partial(Quiet, directory=str(site))
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv, srv.server_address[1]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--site", default=str(ROOT / "site"))
    ap.add_argument("--week")
    ap.add_argument("--force", action="store_true")
    args = ap.parse_args()
    site = Path(args.site)
    index = json.loads((site / "data" / "index.json").read_text(encoding="utf-8"))
    weeks = [w["week_start"] for w in index["weeks"] if w["has_top5"] and (not args.week or w["week_start"] == args.week)]
    out_index = {}
    store = ROOT / "carousel"
    prev = store / "index.json"
    previous = json.loads(prev.read_text(encoding="utf-8")) if prev.exists() else {}
    if not weeks:
        print("No week with a Top 5 to render.")

    from playwright.sync_api import sync_playwright  # imported late so the site build never needs it

    srv, port = serve(site)
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(executable_path=os.environ.get("AITW_CHROMIUM") or None)
            page = browser.new_page(viewport={"width": 1080, "height": 1350}, device_scale_factor=1)
            for week in weeks:
                data = json.loads((site / "data" / "weeks" / f"{week}.json").read_text(encoding="utf-8"))
                top = data["top5"]
                digest = hashlib.sha256(json.dumps(top, sort_keys=True).encode()).hexdigest()[:12]
                folder = store / week
                folder.mkdir(parents=True, exist_ok=True)
                files = {lang: [f"{lang}-{i + 1:02d}.png" for i in range(SLIDES)] for lang in LANGS}
                done = previous.get(week, {}).get("digest") == digest and all(
                    (folder / f).exists() for fs in files.values() for f in fs)
                if not done or args.force:
                    for lang in LANGS:
                        for i in range(SLIDES):
                            page.goto(f"http://127.0.0.1:{port}/carousel.html?week={week}&slide={i}&lang={lang}")
                            page.wait_for_selector("body[data-ready='1']", timeout=30000)
                            page.screenshot(path=str(folder / files[lang][i]), clip={"x": 0, "y": 0, "width": 1080, "height": 1350})
                        (folder / f"caption-{lang}.txt").write_text(caption(top, lang), encoding="utf-8")
                    print(f"carousel {week}: rendered {SLIDES * len(LANGS)} slides")
                else:
                    print(f"carousel {week}: unchanged, kept")
                out_index[week] = {"digest": digest, "slides": files, "captions": {l: f"caption-{l}.txt" for l in LANGS}}
            browser.close()
    finally:
        srv.shutdown()
    for week, entry in previous.items():  # keep weeks rendered before, even if not asked for this time
        out_index.setdefault(week, entry)
    store.mkdir(parents=True, exist_ok=True)
    prev.write_text(json.dumps(out_index, ensure_ascii=False, indent=1, sort_keys=True), encoding="utf-8")
    shutil.copytree(store, site / "carousel", dirs_exist_ok=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
