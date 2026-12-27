"""One short video of the motion kit, to look at after changing kit.js, scenes.js, effects.js, a picture or clip.html:

    python pipeline/preview_kit.py kit.mp4        under two minutes to make; sound effects, no voice
    python pipeline/preview_kit.py ai.mp4 ai      the AI set: mascots, fighters, and the pictures of AI stories
    python pipeline/preview_kit.py moves.mp4 moves   the cards, road, click, icon and phone graphics, a waving mascot, the blur and the peek

Every beat is a real one from a published clip, with that clip's words, pictures and facts, redrawn with the kit."""

from __future__ import annotations

import json
import re
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import make_clip
import motion_kit

WORKERS = 4
# clip, beat, its new graphic, its drawn place (or one of the clip's own pictures; None keeps the beat's), its effect
SAMPLES = [
    ("2026-12-22-2", 0, {"type": "stages", "stages": [{"label": "Senate", "state": "done"}, {"label": "House", "state": "done"},
                                                      {"label": "President", "state": "now"}, {"label": "Law", "state": "next"}]}, "capitol", None),
    ("2026-12-25-1", 0, {"type": "prop", "prop": "gavel", "label": "Stop sales now"}, "courtroom", None),
    ("2026-12-25-1", 2, None, "img/commons-1.jpg", {"name": "circle", "x": 51, "y": 34, "size": 24}),
    ("2026-12-21-1", 2, {"type": "prop", "prop": "ai_chip", "label": "Trackable", "items": ["exported chips"]}, "port", "focus"),
    ("2026-12-21-1", 4, {"type": "map", "places": ["US", "China"], "link": True, "hot": 1}, None, None),
    ("2026-12-25-7", 1, {"type": "switch", "label": "Generative AI", "to": "off", "items": ["Generative Fill", "Generative Expand", "Generative Remove"]},
     {"name": "desk", "text": "Preferences"}, None),
    ("2026-12-22-1", 0, {"type": "flow", "join": "line", "nodes": [{"icon": "prop_price_tag", "label": "Same price"}, {"icon": "prop_laptop_blank", "label": "Sonnet 5.6: free"}]},
     {"name": "stage", "text": "Opus 5.6"}, "confetti"),
    ("2026-12-25-8", 4, {"type": "prop", "prop": "price_tag", "text": "$67.50", "label": "2GB Pi 4", "items": ["$35 before"]}, None, None),
    ("2026-12-25-2", 1, {"type": "share", "value": "1 in 5", "label": "at most, do factory work"}, "robot_factory", None),
    ("2026-12-24-1", 3, {"type": "share", "value": "74%", "label": "search for information"}, {"name": "newsroom", "text": "74%"}, None),
    ("2026-12-23-2", 0, {"type": "guard", "by": "Attack attempts", "what": "Hong Kong", "icon_b": "building"}, "soc", "alarm"),
    ("2026-12-25-6", 5, {"type": "prop", "prop": "lock_open", "label": "Report the leak", "items": ["72 hours", "if the law applies"]}, "datacenter", "crack"),
    ("2026-12-25-8", 0, {"type": "claim", "who": "Micron's CEO", "says": "2027 HBM is sold out", "level": "claimed"}, "chip_fab", {"name": "sticky", "text": "Sold out", "x": 76}),
    ("2026-12-24-2", 0, {"type": "character", "person": "Sam Altman", "pose": "p29_phone_typing", "label": "Posted on X", "items": ["Dec 23"]}, "office", None),
]
TOPICS = [(0, "Law and courts", "กฎหมายและศาล"), (5, "Apps and launches", "แอปและของใหม่"), (8, "Numbers", "ตัวเลข"), (10, "Attacks and claims", "การโจมตีและคำอ้าง")]
AI_SAMPLES = [
    ("2026-12-18-1", 0, {"type": "ai", "who": "Mistral", "pose": "hello", "label": "Two new models", "items": ["Mistral Nano", "Mistral Flash 5"]}, "app_street", None),
    ("2026-12-18-1", 6, {"type": "versus", "a": {"who": "Mistral", "pose": "work", "label": "Flash 5"}, "b": {"who": "Kimi", "pose": "win", "label": "Kimi K3.1"},
                         "lead": "b", "because": "not yet as capable as Moonshot's Kimi K3.1"}, "arena", None),
    ("2026-12-22-1", 0, {"type": "ai", "who": "Claude", "pose": "hello", "label": "Same price", "items": ["Opus 5.6", "Sonnet 5.6"]}, "race", "claude"),
    ("2026-12-22-1", 1, {"type": "ai", "who": "Claude", "pose": "fight_block", "label": "Pretraining blocked", "items": ["Opus 5.6 passes it", "to Opus 5.5"],
                         "because": "blocks research on pretraining"}, "library", None),
    ("2026-12-22-1", 6, {"type": "ai", "who": "Claude", "pose": "worried", "label": "Critics object", "because": "Critics say the limits kneecap competitors"}, None, None),
    ("2026-12-22-3", 4, {"type": "prop", "prop": "open_box", "label": "Code opened", "items": ["DeepSeek DeepInfer", "for Huawei Ascend"]}, "coder_room", "send"),
    ("2026-12-23-1", 2, {"type": "ai", "who": "DeepSeek", "pose": "work", "label": "Checks done", "items": ["DeepSeek", "Kimi"]}, "server_city", None),
    ("2026-12-23-1", 3, {"type": "prop", "prop": "typing", "label": "Billed by token", "items": ["by actual use"]}, None, "tokens"),
    ("2026-12-24-2", 7, {"type": "ai", "who": "ChatGPT", "pose": "think", "label": "OpenAI slowed down", "items": ["gave no numbers"]}, "zero_gravity", None),
]
AI_TOPICS = [(0, "Mistral and Kimi", "Mistral กับ Kimi"), (2, "Claude", "Claude"), (5, "DeepSeek", "DeepSeek"), (8, "ChatGPT", "ChatGPT")]
MOVE_SAMPLES = [
    ("2026-12-22-1", 0, {"type": "ai", "who": "Claude", "pose": "hello", "label": "Same price", "items": ["Opus 5.6", "Sonnet 5.6"]}, None, "blur"),
    ("2026-12-18-1", 7, {"type": "cards", "cards": [{"icon": "money", "label": "Finance"}, {"icon": "robot", "label": "Agents"}, {"icon": "shield", "label": "Cyber defense"}]}, "server_city", None),
    ("2026-12-21-1", 8, {"type": "path", "stops": [{"icon": "gavel", "label": "Senate"}, {"icon": "users", "label": "House"}, {"icon": "doc", "label": "President"}]}, None, {"name": "peek", "prop": "gavel"}),
    ("2026-12-25-7", 1, {"type": "click", "label": "Preferences", "then": "Uncheck generative AI"}, None, "blur"),
    ("2026-12-24-2", 4, {"type": "icons", "lines": [{"icon": "chart", "label": "Shared capability limits"}, {"icon": "doc", "label": "Safety Case required"}, {"icon": "eye", "label": "Agency lab inspections"}]}, None, None),
    ("2026-12-21-1", 1, {"type": "icons", "lines": [{"icon": "flag", "label": "China"}, {"icon": "flag", "label": "Iran"}, {"icon": "flag", "label": "Cuba"}, {"icon": "flag", "label": "North Korea"}]}, None, {"name": "peek", "prop": "ai_chip", "side": "left"}),
    ("2026-12-24-2", 0, {"type": "apps", "text": "X", "cards": [{"icon": "shield", "label": "Cut harm"}, {"icon": "globe", "label": "Keep access"}, {"icon": "scales", "label": "One rule"}, {"icon": "eye", "label": "Inspections"}]}, None, None),
]
MOVE_TOPICS = [(0, "Claude and Mistral", "Claude กับ Mistral"), (2, "Laws and apps", "กฎหมายและแอป")]
SETS = {"kit": (SAMPLES, TOPICS), "ai": (AI_SAMPLES, AI_TOPICS), "moves": (MOVE_SAMPLES, MOVE_TOPICS)}


def build(clip: str, samples: list = SAMPLES, topics: list = TOPICS) -> dict:
    kinds, props, effects, places = (len(x) for x in (motion_kit.GRAPHICS, motion_kit.PROPS, motion_kit.EFFECTS, motion_kit.SCENES))
    spec = {"id": clip, "title": "Motion kit for the clips", "hook": "New *motion kit* for every clip", "takeaway": "Same facts, *clearer* pictures",
            "caption_th": {"hook": "ชุดกราฟิกใหม่สำหรับทุกคลิป", "takeaway": "ข้อเท็จจริงเดิม ภาพชัดขึ้น",
                           "cards": [{"head": "กราฟิก", "text": f"{kinds} แบบ *กับอุปกรณ์วาด {props} ชิ้น*"}, {"head": "เอฟเฟกต์", "text": f"{effects} แบบ *สั่งได้ทีละช่วง*"},
                                     {"head": "ฉาก", "text": f"{places} ฉาก *วางตัวละครได้*"}]},
            "cards": [{"head": "Graphics", "text": f"{kinds} kinds, *with {props} drawn props*"}, {"head": "Effects", "text": f"{effects} to play *in any beat*"},
                      {"head": "Scenes", "text": f"{places} places *a character can stand in*"}],
            "beats": [], "beats_th": [], "images": [], "graphics": {}, "scenes": {}, "effects": {}, "say": {},
            "topics": [{"beat": b, "label": en, "label_th": th} for b, en, th in topics]}
    wrong = []
    for source, b, g, place, effect in samples:
        old, slot = make_clip.read_json(make_clip.SPECS / f"{source}.json"), f"beat{len(spec['beats'])}"
        story = old["story"]
        said = " ".join([story["title_th"], story["summary_th"], story["title_en"]] + [f["text"] for f in story["facts"]]).replace(",", "")
        picture = place if isinstance(place, str) and "/" in place else None
        one = {"beats": [""], "images": [], "graphics": {"beat0": g} if g else {}, "scenes": {"beat0": place} if place and not picture else {}, "effects": {"beat0": effect} if effect else {}}
        wrong += [w for check in (make_clip.graphic_problems, motion_kit.scene_problems, motion_kit.effect_problems) for w in check(one, f"{source} beat{b}", said)]
        spec["beats"].append(old["beats"][b])
        spec["beats_th"].append(old["beats_th"][b])
        for part in ("graphics", "scenes", "effects"):
            spec[part].update({slot: v for v in one[part].values()})
        if old["say"][f"beat{b}"].startswith("แต่"):
            spec["say"][slot] = "แต่"
        used = [im for im in old["images"] if (im["file"] == picture if picture else im.get("on") == f"beat{b}")]
        for im in used[:1] if picture or not place else []:
            spec["images"].append({**im, "on": slot, "file": f"../{source}/{im['file']}", "review_frames": [f"../{source}/{f}" for f in im.get("review_frames") or []]})
    if wrong:
        raise SystemExit("\n".join(wrong))
    first = next((im for im in spec["images"] if im["kind"] != "youtube"), None) or next(
        {**im, "file": f"../{samples[0][0]}/{im['file']}", "review_frames": []} for im in make_clip.read_json(make_clip.SPECS / f"{samples[0][0]}.json")["images"] if im["kind"] != "youtube")
    spec["images"].insert(0, {**first, "on": "hook"})
    for i in range(3):
        spec["images"].append({**spec["images"][0], "on": f"card{i}"})
    return spec


def draw(page_file: str, clip: dict, frames: list[int], folder: str) -> None:
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": 720, "height": 1280})
        errors: list[str] = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.add_init_script("window.CLIP=" + json.dumps(clip, ensure_ascii=False))
        page.goto(page_file)
        page.wait_for_load_state("networkidle")
        page.evaluate("document.fonts.ready")
        for n in frames:
            page.evaluate(f"render({n / make_clip.FPS})")
            page.screenshot(path=str(Path(folder) / f"{n:04d}.png"))
        browser.close()
        if errors:
            raise SystemExit("\n".join(errors))


def main(dest: Path, which: str = "kit") -> None:
    folder = make_clip.OUT / "_kit"   # beside the clips, so the template finds its files; removed at the end
    spec = build("_kit", *SETS[which])
    folder.mkdir()
    try:
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / "_kit.json").write_text(json.dumps(spec, ensure_ascii=False), encoding="utf-8")
            make_clip.add_characters("_kit", specs=Path(tmp))
            make_clip.SECONDS.update(card=2, beat=3.7)
            t = make_clip.timing(spec)
            page_file = folder / "_clip.html"
            page_file.write_text(make_clip.TEMPLATE.read_text(encoding="utf-8"), encoding="utf-8")
            wide = [{**im, "wide": make_clip.is_landscape(folder / im["file"])} for im in spec["images"]]
            clip = {**make_clip.template_spec(spec, t), "say": None, "images": wide, "proof_at": 99}
            frames = list(range(round(make_clip.scene_seconds(t) * make_clip.FPS)))
            each = -(-len(frames) // WORKERS)
            with ProcessPoolExecutor(WORKERS) as pool:
                for job in [pool.submit(draw, page_file.as_uri(), clip, frames[i:i + each], tmp) for i in range(0, len(frames), each)]:
                    job.result()
            silent = Path(tmp) / "silent.mp4"
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(make_clip.FPS), "-i", str(Path(tmp) / "%04d.png"),
                            "-vf", "scale=1080:1920:flags=lanczos", "-c:v", "libx264", "-pix_fmt", "yuv420p", str(silent)], check=True)
            make_clip.mix_audio(silent, [], make_clip.sound_effects(spec, t), make_clip.scene_seconds(t), dest)
    finally:
        shutil.rmtree(folder)
    print(f"{dest}: {make_clip.scene_seconds(t):.1f} s")


if __name__ == "__main__":
    if len(sys.argv) not in (2, 3) or not re.search(r"\.mp4$", sys.argv[1]) or sys.argv[2:] not in ([], *([k] for k in SETS)):
        raise SystemExit(__doc__)
    main(Path(sys.argv[1]).resolve(), *sys.argv[2:])
