"""Write the HyperFrames project for one clip from its spec: same scenes as clip.html.

    python pipeline/make_hyperframes.py <id>     writes hyperframes/index.html, compositions/*.html, assets/img

The spec in content/clips/<id>.json stays the only source of text; edit it and rerun.
Layout keeps every word inside the 168-1330 px band that Reels and TikTok leave free.
"""

from __future__ import annotations

import html
import json
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
HF = ROOT / "hyperframes"
SEC = {"hook": 3, "card": 3, "beat": 3.3, "close": 5.6}   # the closing note needs about 5 s to be read
CARD_STEP = 2      # cards land 2 s apart so the last one stays readable for 5 s
L, R = 130, 200
RAIL = 250         # lower half: TikTok's like/comment/share rail sits on the right    # side margins: TikTok's left edge and its right-hand action rail
W, H = 1080, 1920

STYLE = """
@font-face{font-family:"Noto Sans Thai";font-weight:700;src:url('assets/fonts/noto-sans-thai-thai-700-normal.woff2')}
@font-face{font-family:"Noto Sans Thai";font-weight:900;src:url('assets/fonts/noto-sans-thai-thai-900-normal.woff2')}
@font-face{font-family:"Noto Sans Thai Latin";font-weight:700;src:url('assets/fonts/noto-sans-thai-latin-700-normal.woff2')}
@font-face{font-family:"Noto Sans Thai Latin";font-weight:900;src:url('assets/fonts/noto-sans-thai-latin-900-normal.woff2')}
"""
FONT = "'Noto Sans Thai Latin','Noto Sans Thai',sans-serif"   # single quotes: it goes inside style="..."
BOX = "border:6px solid #111;border-radius:26px;box-shadow:9px 9px 0 #111;background:#fff"


def esc(s: str) -> str:
    return html.escape(s, quote=True)


def marked(s: str) -> str:
    return re.sub(r"\*(.+?)\*", r'<b class="hl">\1</b>', esc(s))


def scene(cid: str, body: str, css: str, script: str) -> str:
    return f"""<template>
  <style>
    {STYLE}
    #root{{position:absolute;inset:0;font-family:{FONT};color:#111}}
    #root .hl{{background:#c8f560;padding:0 12px;border-radius:10px}}
    #root .pic{{position:absolute;left:{L}px;right:{R}px;overflow:hidden;{BOX}}}
    #root .pic img{{width:100%;height:100%;object-fit:cover;display:block}}
    #root .meta{{position:absolute;font:900 28px/1.2 {FONT};border-radius:10px;padding:8px 12px}}
    #root .n{{left:14px;top:14px;background:#111;color:#fff}}
    #root .cr{{right:14px;top:14px;background:rgba(255,255,255,.92);border:3px solid #111}}
    #root .lab{{left:16px;bottom:16px;background:#c8f560;border:4px solid #111}}
    #root .lab.ai{{background:#ffd54a}}
    #root .title{{position:absolute;top:380px;left:{L}px;right:{R}px;font:900 38px/1.25 {FONT}}}
    #root .title .first{{background:#c8f560;border:5px solid #111;border-radius:14px;padding:0 14px}}
    {css}
  </style>
  <div id="root" data-composition-id="{cid}" data-width="{W}" data-height="{H}">
{body}
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
{script}
    window.__timelines["{cid}"] = tl;
  </script>
</template>
"""


def picture(cid: str, spec: dict, i: int, start: float, dur: float, top: int, height: int) -> tuple[str, str]:
    im = spec["images"][i]
    pid = f"{cid}-pic{i + 1}"
    ai = " ai" if im["kind"] == "gemini" else ""
    tag = (f'    <div id="{pid}" class="clip pic" data-start="{start:g}" data-duration="{dur:g}" data-track-index="1" '
           f'style="top:{top}px;height:{height}px">\n'
           f'      <img id="{pid}-img" src="assets/img/{Path(im["file"]).name}" alt="">\n'
           f'      <span class="meta n">{i + 1}/{len(spec["images"])}</span>'
           f'<span class="meta cr">{esc(im["credit"])}</span><span class="meta lab{ai}">{esc(im["label"])}</span>\n'
           f'    </div>')
    side = -18 if i % 2 else 18
    js = (f'    tl.fromTo("#{pid}-img", {{scale:1.03, x:0}}, {{scale:1.11, x:{side}, duration:{dur:g}, ease:"none"}}, {start:g});')
    return tag, js


def title(cid: str, spec: dict, dur: float) -> str:
    t = spec["story"]["title_th"]
    first, _, rest = t.partition(" ")
    return (f'    <div id="{cid}-title" class="clip title" data-start="0" data-duration="{dur:g}" data-track-index="2">'
            f'<span class="first">{esc(first)}</span> {esc(rest)}</div>')


def split_pictures(spec: dict, cards_s: float, story_s: float) -> tuple[list[int], list[int]]:
    rest = list(range(1, len(spec["images"])))
    n_cards = round(len(rest) * cards_s / (cards_s + story_s))
    return rest[:n_cards], rest[n_cards:]


def build(spec: dict) -> dict[str, str]:
    cards_s = SEC["card"] * len(spec["cards"])
    story_s = round(SEC["beat"] * len(spec["beats"]), 2)
    in_cards, in_story = split_pictures(spec, cards_s, story_s)
    files: dict[str, str] = {}

    tag, js = picture("hook", spec, 0, 0, SEC["hook"], 380, 540)
    files["hook"] = scene("hook", tag + f"""
    <div id="hook-text" class="clip" data-start="0" data-duration="{SEC['hook']}" data-track-index="2"
      style="position:absolute;left:{L}px;right:{RAIL}px;top:960px"><div id="hook-text-in" style="font:900 84px/1.22 {FONT}">{marked(spec['hook'])}</div></div>""",
        "", js + '\n    tl.fromTo("#hook-text-in", {opacity:0, y:40}, {opacity:1, y:0, duration:0.45, ease:"back.out(1.6)"}, 0.15);')

    body, script = [title("cards", spec, cards_s)], []
    slot = cards_s / max(1, len(in_cards))
    for k, i in enumerate(in_cards):
        t, j = picture("cards", spec, i, round(k * slot, 2), round(slot, 2), 545, 330)
        body.append(t); script.append(j)
    cards_html = []
    for j, c in enumerate(spec["cards"]):
        start = j * CARD_STEP
        cards_html.append(
            f'      <div id="cards-c{j + 1}" class="card" style="{BOX};flex:1;padding:18px 14px">'
            f'<div style="display:inline-block;font:900 28px/1.2 {FONT};background:#111;color:#c8f560;padding:8px 12px;border-radius:10px;margin-bottom:14px">{esc(c["head"])}</div>'
            f'<div style="font:900 30px/1.35 {FONT}">{marked(c["text"])}</div></div>')
        script.append(f'    tl.fromTo("#cards-c{j + 1}", {{opacity:0.15, y:30}}, {{opacity:1, y:0, duration:0.4, ease:"back.out(1.6)"}}, {start});')
    body.append(f'    <div id="cards-row" class="clip" data-start="0" data-duration="{cards_s:g}" data-track-index="3" '
                f'style="position:absolute;left:{L}px;right:{RAIL}px;top:890px;height:410px;display:flex;gap:16px">\n'
                + "\n".join(cards_html) + "\n    </div>")
    files["cards"] = scene("cards", "\n".join(body), "", "\n".join(script))

    body, script = [title("story", spec, story_s)], []
    slot = story_s / max(1, len(in_story))
    for k, i in enumerate(in_story):
        t, j = picture("story", spec, i, round(k * slot, 2), round(slot, 2), 545, 455)
        body.append(t); script.append(j)
    for k, b in enumerate(spec["beats"]):
        bid, start = f"story-b{k + 1}", round(k * SEC["beat"], 2)
        body.append(f'    <div id="{bid}" class="clip" data-start="{start:g}" data-duration="{SEC["beat"]:g}" data-track-index="3" '
                    f'style="position:absolute;left:{L}px;right:{RAIL}px;top:1020px;height:270px">'
                    f'<div id="{bid}-in" style="{BOX};height:100%;padding:22px 30px;display:flex;align-items:center;font:900 48px/1.32 {FONT}">'
                    f'<span>{marked(b)}</span></div></div>')
        script.append(f'    tl.fromTo("#{bid}-in", {{y:24, opacity:0.6}}, {{y:0, opacity:1, duration:0.2, ease:"power3.out"}}, {start});')
    files["story"] = scene("story", "\n".join(body), "", "\n".join(script))

    note = ('ภาพที่มีป้าย "ภาพสร้างด้วย AI" ไม่ใช่ภาพเหตุการณ์จริง · '
            if any(i["kind"] == "gemini" for i in spec["images"]) else "") + "ที่มาของข่าวและภาพอยู่ในแคปชัน"
    files["close"] = scene("close", f"""
    <div id="close-take" class="clip" data-start="0" data-duration="{SEC['close']}" data-track-index="2"
      style="position:absolute;left:{L}px;right:{R}px;top:420px"><div id="close-take-in" style="{BOX};padding:50px 44px;font:900 76px/1.3 {FONT}">{marked(spec['takeaway'])}</div></div>
    <div id="close-note" class="clip" data-start="0" data-duration="{SEC['close']}" data-track-index="3"
      style="position:absolute;left:{L}px;right:{RAIL}px;top:1000px"><div id="close-note-in" style="font:700 38px/1.5 {FONT};color:#333">{esc(note)}</div></div>""",
        "", '    tl.fromTo("#close-take-in", {opacity:0, y:40}, {opacity:1, y:0, duration:0.45, ease:"back.out(1.6)"}, 0);\n'
            '    tl.fromTo("#close-note-in", {opacity:0, y:20}, {opacity:1, y:0, duration:0.4, ease:"power3.out"}, 0.35);')

    times = {"hook": (0, SEC["hook"]), "cards": (SEC["hook"], cards_s), "story": (SEC["hook"] + cards_s, story_s),
             "close": (SEC["hook"] + cards_s + story_s, SEC["close"])}
    total = round(sum(d for _, d in times.values()), 2)
    hosts = "\n".join(
        f'      <div id="{c}" data-composition-id="{c}" data-composition-src="compositions/{c}.html" data-start="{s:g}" '
        f'data-duration="{d:g}" data-track-index="{n + 1}" data-track-kind="graphics" data-width="{W}" data-height="{H}"></div>'
        for n, (c, (s, d)) in enumerate(times.items()))
    files["index"] = f"""<!doctype html>
<html lang="th">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width={W}, height={H}" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <style>
      {STYLE}
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ width: {W}px; height: {H}px; overflow: hidden; background: #f4f1e8; }}
      #bg {{ position: absolute; inset: 0; background: #f4f1e8; }}
      #chrome {{ position: absolute; top: 300px; left: {L}px; right: {R}px; display: flex; justify-content: space-between; font: 900 28px/1 {FONT}; z-index: 20; }}
      #chrome span {{ padding: 12px 18px; border: 4px solid #111; border-radius: 14px; }}
      #bar {{ position: absolute; left: 0; bottom: 0; height: 14px; width: {W}px; background: #111; transform-origin: 0 50%; z-index: 20; }}
    </style>
  </head>
  <body>
    <!-- Written by pipeline/make_hyperframes.py from content/clips/{spec['id']}.json. Edit the spec and rerun. -->
    <div id="root" data-composition-id="main" data-start="0" data-duration="{total:g}" data-width="{W}" data-height="{H}">
      <div id="bg"></div>
{hosts}
      <div id="chrome" class="clip" data-start="0" data-duration="{total:g}" data-track-index="6">
        <span style="background:#c8f560">ข่าว AI</span><span style="background:#fff">AI สัปดาห์นี้</span><span style="background:#111;color:#f4f1e8">{esc(spec['id'][:10])}</span>
      </div>
      <div id="bar-wrap" class="clip" data-start="0" data-duration="{total:g}" data-track-index="7" data-layout-ignore><div id="bar"></div></div>
    </div>
    <script>
      const tl = gsap.timeline({{ paused: true }});
      tl.fromTo("#bar", {{ scaleX: 0 }}, {{ scaleX: 1, duration: {total:g}, ease: "none" }}, 0);
      window.__timelines["main"] = tl;
    </script>
  </body>
</html>
"""
    return files


def main(argv: list[str]) -> int:
    if len(argv) != 1:
        print(__doc__)
        return 2
    spec = json.loads((ROOT / "content" / "clips" / f"{argv[0]}.json").read_text(encoding="utf-8"))
    (HF / "compositions").mkdir(parents=True, exist_ok=True)
    img = HF / "assets" / "img"
    if img.exists():
        shutil.rmtree(img)
    shutil.copytree(ROOT / "clips" / spec["id"] / "img", img)
    for name, text in build(spec).items():
        path = HF / ("index.html" if name == "index" else f"compositions/{name}.html")
        path.write_text(text, encoding="utf-8")
    print(f"wrote {HF / 'index.html'} and {len(spec['images'])} pictures")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
