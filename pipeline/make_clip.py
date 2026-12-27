"""Make a 9:16 news clip, Thai voice and English on screen, from one story on the AI news dashboard.

    python pipeline/make_clip.py stories                list today's dashboard articles not clipped before
    python pipeline/make_clip.py draft --url URL [--also URL]   write content/clips/<id>.json and fetch its images
    python pipeline/make_clip.py check [files...]     refuse a clip whose text or images break the rules
    python pipeline/make_clip.py render [files...]    clips/<id>/clip.mp4, sources.json and caption.txt
    python pipeline/make_clip.py english <id ...>                 clips/<id>/english.mp3 again, from say_en (render makes it too)
    python pipeline/make_clip.py fit <spec.json ...>              seconds, English words and Mandarin characters that fit each slot
    python pipeline/make_clip.py mandarin <id ...>                clips/<id>/mandarin.mp3 again, from say_zh (render makes it too)
    python pipeline/make_clip.py prompts <id>                     Gemini prompts for the images still missing
    python pipeline/make_clip.py add-image <id> <image> --prompt "..."
    python pipeline/make_clip.py commons <id> "File:Name.jpg"     a Commons file under CC0, PD, CC BY or CC BY-SA
    python pipeline/make_clip.py add-infographic <id> <png> --about "..."
    python pipeline/make_clip.py add-youtube <id> <url> --start 216 --end 221 --about "..."   (CC BY only)
    python pipeline/make_clip.py add-x <id> <post url> [--n 1] [--start 0 --end 8] --about "..."   (owner's exception only)
    python pipeline/make_clip.py add-proof <id> <page>            screenshot of the source page's headline, shown in the hook
    python pipeline/make_clip.py characters [id]                  copy the poses the clip's character and quote graphics name; no id lists them
    python pipeline/make_clip.py outliers [channel ...]           recent YouTube videos that beat their own channel's median
    python pipeline/make_clip.py add-video <id> <mp4> --prompt "abstract ..."   add a picture you drew in the Gemini app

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
import html
import json
import os
import re
import statistics
import subprocess
import sys
import tempfile
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from pathlib import Path

import motion_kit
import reading
import thai_accent
from common import compile_words, fetch_json, find_words, read_json, write_json
from config import BKK, BLOCKED_WORDS, MONEY_WORDS, ROOT, USER_AGENT

DASHBOARD_BRIEF = "https://raw.githubusercontent.com/KorawitJung/ai-news-dashboard/main/brief/summary.json"
DASHBOARD_ARTICLES = "https://raw.githubusercontent.com/KorawitJung/ai-news-dashboard/main/brief/articles.json"
CLIPS_PER_DAY = 2   # owner, 2026-12-20: two clips a day, picked from every dashboard article, never a story clipped before
SPECS = ROOT / "content" / "clips"
OUT = ROOT / "clips"
TEMPLATE = Path(__file__).with_name("clip.html")
SFX = Path(__file__).with_name("sfx")

# The on-screen label is fixed per kind, and so is the licence, except a Commons file's, which must be
# one of the open licences below. `needs` lists the fields check requires; `video` marks a moving clip.
NEWS_LICENSE = "Copyright of the rights holder. Shown small with credit; the owner decides on merge."
KINDS = {
    "og_image": {"label": "ภาพจากแหล่งข่าว", "license": NEWS_LICENSE, "needs": ("source_page",)},
    "page_image": {"label": "ภาพจากแหล่งข่าว", "license": NEWS_LICENSE, "needs": ("source_page",)},
    "gemini": {"label": "ภาพสร้างด้วย AI", "license": "Generated with Gemini for this clip. Not a photo of the event.",
               "needs": ("prompt",)},
    "commons": {"label": "ภาพจาก Wikimedia Commons", "license": None,
                "needs": ("source_page", "author", "license_url")},
    "infographic": {"label": "อินโฟกราฟิกสร้างด้วย AI",
                    "license": "Drawn by Claude for this clip from the facts in the spec. Not a photo.",
                    "needs": ("about",)},
    "youtube": {"label": "คลิปจาก YouTube", "license": None,
                "needs": ("source_page", "author", "license_url", "review_frames"), "video": True},
    "social": {"label": "ภาพจากโซเชียล", "license": NEWS_LICENSE, "needs": ("source_page", "author", "about")},
    "gemini_video": {"label": "วิดีโอสร้างด้วย AI",
                     "license": "Generated with Gemini (Veo) for this clip. Abstract, not footage of the event.",
                     "needs": ("prompt", "review_frames"), "video": True},
}
OPEN_LICENSE_RE = re.compile(r"^(CC0( 1\.0)?|Public domain|CC BY(-SA)? [1-4]\.0)$")
VIDEO_EXT = (".mp4", ".webm", ".mov")
# Motion graphics drawn by pipeline/graphics.js: the fields each kind needs, and how long a label may be.
GRAPHICS = {"flow": (("nodes",), 20), "checklist": (("items",), 30), "timeline": (("points", "at"), 14),
            "dots": (("count", "one", "all"), 24), "spread": (("from", "label", "to"), 20), "pulse": (("label",), 30),
            "gauge": (("from", "to"), 16), "goal": (("label", "goal"), 20), "balance": (("light", "heavy"), 16),
            "loop": (("a", "b"), 16), "sign": (("label",), 30), "stamp": (("text",), 30),
            "chat": (("ask",), 30), "character": (("person", "pose", "label"), 24), "quote": (("person", "pose", "quote", "from"), 34)}
CUED = {"flow": "nodes", "checklist": "items", "character": "items"}   # kinds whose parts can appear as the voice names them (`cues`)
# The motion kit (pipeline/kit.js, scenes.js, effects.js): graphics, drawn places and effects for what the clips tell most often.
GRAPHICS.update(motion_kit.GRAPHICS)
CUED.update(motion_kit.CUED)
# The owner's drawn people (2026-12-26), one folder of transparent PNGs each. About 115 MB a person, too big for this public
# repository, so `characters` copies only the poses a clip uses into the clip's own folder.
CHARACTERS = Path(os.environ.get("CHARACTER_LIBRARY", "D:/ai-2d-clips/alpha"))
# Drawn people, AI mascots, drawn places and `effects`, counted together: at least this many in a clip from DRAWN_FROM on
# (owner, 2026-12-28; before that, at most 3 of each). A gentle clip has none.
MIN_DRAWN = 5
DRAWN_FROM = "2026-12-28"
NEUTRAL_POSES = ("p01", "ref01", "ref02", "ref03")
WRONG_POSES = {("Donald Trump", "p04"), ("Mark Zuckerberg", "p04")}   # "point three" drawn with more than three fingers
# A Gemini video prompt must say it is not realistic; check refuses one that doesn't.
NOT_REAL_RE = re.compile(r"abstract|not photorealistic|nothing photorealistic|no people", re.I)
COMMONS_API = "https://commons.wikimedia.org/w/api.php"
# YouTube's only reuse licence is CC BY 3.0 ("Creative Commons Attribution license (reuse allowed)").
# Owner's rule: footage only from these channels (official AI companies and news outlets), by channel id.
YT_CHANNELS = {
    "UCK8sQmJBp8GCxrOtXWBpyEA": "Google", "UCNW6J6bFBIAmvbrnE0rCPnA": "Google Gemini",
    "UCP7jMXSY2xbc3KCAE0MHQ-A": "Google DeepMind", "UC_x5XG1OV2P6uZZ5FSM9Ttw": "Google for Developers",
    "UCrDwWp7EBBv4NwvScIpBDOA": "Anthropic", "UCV03SRZXJEz-hchIAogeJOg": "Claude",
    "UCXZCJLdBC09xxGZ6gcdrc6A": "OpenAI", "UChqUTb7kYRX8-EiaN3XFrSQ": "Reuters",
    "UC52X5wxOL_s5yw0dQk7NtgA": "Associated Press", "UC16niRr50-MSBwiO3YDb3RA": "BBC News",
    "UCrp_UI8XtuYfpiqluWLD7Lw": "CNBC Television", "UCddiUEpeqJcYeBxX1IVBKvQ": "The Verge",
    "UCCjyq_K1Xwfg8Lndy7lKMpA": "TechCrunch", "UC5TOFhyb_LxL2VG_Zenhpzw": "Thai PBS",
}
# The owner decided in chat on 2026-12-11 to use short cuts from these channels under the standard licence too,
# accepting that a post may be taken down or muted. Creative Commons cuts are kept as CC BY 3.0.
YT_STANDARD = "Standard YouTube licence. Short cut from an official channel; the owner accepted the takedown risk (2026-12-11)."
YT_CC = ("CC BY 3.0", "https://creativecommons.org/licenses/by/3.0/legalcode")
# The clip follows the reference reels: a hook, three cards (what happened, what it does, why it
# matters), the story line by line over one picture at a time, then a takeaway. Sources go in comment.txt.
LIMITS = {"hook": 40, "takeaway": 60, "card_head": 20, "card_text": 70, "beat": 45, "topic": 16, "title": 70, "quote": 90}
# Every clip before this date is published and frozen: check only loads it, and render, english, mandarin and fit
# refuse it. The rules below are those of clips from this date on.
CURRENT_FROM = "2026-12-19"
# The words on screen are English (bilingual with Thai), the main voice stays Thai, and the caption stays Thai, written
# in spec["caption_th"] (owner, 2026-12-15).
THAI_RE = re.compile("[\u0e00-\u0e7f]")
BEATS = (4, 14)
CARDS = 3
MIN_IMAGES = 5             # different stills, the proof shot included; cuts and drawn places don't count (owner, 2026-12-27; was 10)
MIN_WIDTH = 720            # a picture must stay sharp in a 640px-wide card on a 1080px frame
SECONDS = {"hook": 3, "card": 3, "beat": 3.3, "close": 4}   # 10 beats: 3 + 9 + 33 + 4 = 49 seconds
MIN_SECONDS = 45           # owner, 2026-12-13: a short story gets its background told, never padding
MAX_SECONDS = 70          # owner, 2026-12-20: a clip is never over 70 seconds (was 90)
FIT_TARGET = 67            # fit warns above this, leaving room under MAX_SECONDS (owner, 2026-12-20)
# Taken from the JooJhome reel Dg2l1hXztv_ (owner, 2026-12-13): the hook shows the source page early, and a line
# above the progress bar names the topic and the next one.
PROOF_AT = 1.5             # seconds into the hook when the source page replaces the first picture; at least half the hook is left
TOPICS = (2, 5)
FPS = 24
ROLL = 0.6                  # seconds a figure rolls before it lands, the length of data-countup-short; the same in clip.html
HASHTAGS = "#ข่าวAI #AI #เทคโนโลยี #AIสัปดาห์นี้"
GEMINI_PROMPT = ("Flat abstract editorial illustration, vertical 9:16, bright colours on a cream background, "
                 "about: {topic}. No people, no faces, no text, no letters, no logos, nothing photorealistic.")


def frozen(spec: dict) -> bool:
    """A clip from before CURRENT_FROM: published, never rendered or changed again."""
    return str(spec.get("id", ""))[:10] < CURRENT_FROM


def is_turn(spec: dict, i: int) -> bool:
    """Whether beat i is the story's turn. The spoken Thai line says so."""
    return (spec.get("say") or {}).get(f"beat{i}", "").startswith("แต่")


def timing(spec: dict, said: dict[str, float] | None = None, words: dict[str, list] | None = None) -> dict:
    """Scene lengths, plus each card's and beat's own slot. With a voiceover, a slot lasts as long as its line.
    `words` is when each word of a line is said (word_times)."""
    said = said or {}
    fit = lambda key, least, pad: round(said[key] + pad, 2) if key in said else least  # noqa: E731
    card = [fit(f"card{i}", SECONDS["card"], 0.3) for i in range(CARDS)]
    beat = [fit(f"beat{i}", SECONDS["beat"], 0.3) for i in range(len(spec["beats"]))]
    return {"hook": max(SECONDS["hook"], fit("hook", 0, 0.4)), "cards": round(sum(card), 2),
            "story": round(sum(beat), 2), "close": max(SECONDS["close"], fit("close", 0, 0.8)),
            "card_each": card, "beat_each": beat, "words": words or {}}


def scene_seconds(t: dict) -> float:
    return t["hook"] + t["cards"] + t["story"] + t["close"]


def require_length(clip_id: str, t: dict) -> None:
    if scene_seconds(t) > MAX_SECONDS:
        raise SystemExit(f"{clip_id}: {scene_seconds(t):.1f} s, the most is {MAX_SECONDS} s; cut the least useful beats "
                         "(beats, beats_th, graphics, say, say_en, say_zh and their keys together)")
    if scene_seconds(t) < MIN_SECONDS:
        raise SystemExit(f"{clip_id}: {scene_seconds(t):.1f} s, the least is {MIN_SECONDS} s; "
                         "add beats on the story's background, each from a fact in story.facts")


# The Thai main track of every clip from LU_FENG_FROM on is Long An Lu Feng (owner, 2026-12-27), "voice": "lufeng": see reading.py.
LU_FENG_FROM = "2026-12-27"
# Voiceover through edge-tts (no key). From 2026-12-18 (owner) every track was Andrew, a multilingual voice, who still reads the extras. Thai main then,
# English and Mandarin extras. It reads Latin text in English, so English words and Thai loanwords sound English.
VOICE = {"voice": "en-US-AndrewMultilingualNeural", "rate": "+0%", "english_rate": "+0%"}
SAY_EN = {"เลเยอร์": "layer", "โมเดล": "model", "สไตล์": "style", "คอมเมนต์": "comment", "โพสต์": "post",
          "อินโฟกราฟิก": "infographic", "ฟีเจอร์": "feature", "แอป": "app", "ออนไลน์": "online", "เวอร์ชัน": "version"}
SAY_LIMIT = 160


def spoken(text: str) -> str:
    for th, en in SAY_EN.items():
        text = text.replace(th, f" {en} ")
    text = re.sub(r"\bAI\b", "เอไอ", text)   # Thai viewers say เอไอ, so the voice does too
    return thai_accent.accent(" ".join(text.split()))   # names and figures in Thai letters (owner, 2026-12-18)


def voice_lines(spec: dict) -> list[tuple[str, str]]:
    """What is read in each slot: the hook, each card, each beat, then the takeaway."""
    plain = lambda s: s.replace("*", "").replace("#", "")  # noqa: E731
    lines = ([("hook", plain(spec["hook"]))]
            + [(f"card{i}", plain(f"{c['head']} {c['text']}")) for i, c in enumerate(spec["cards"])]
            + [(f"beat{i}", plain(b)) for i, b in enumerate(spec["beats"])]
            + [("close", plain(spec["takeaway"]))])
    say = spec.get("say") or {}   # a spoken line may differ from the screen text, in the presenter's own words
    said = reading.out_loud if spec.get("voice") == "lufeng" else spoken
    return [(key, said(say.get(key, text))) for key, text in lines]


def cue_spots(line: str, cues: list[str]) -> list[float | None]:
    """How far through the spoken line each cue word starts (0..1), in order; None when it isn't there."""
    out, start = [], 0
    for cue in cues:
        found = [(line.find(w, start), w) for w in (spoken(cue), reading.out_loud(cue)) if w]   # each voice has its own spelling
        i, word = next((f for f in found if f[0] >= 0), (-1, ""))
        out.append(None if i < 0 else i / len(line))
        start = i + len(word) if i >= 0 else start
    return out


def cue_seconds(line: str, cues: list[str], length: float, words: list | None = None) -> list[float | None]:
    """When each cue word is said. From the voice's own word times when it has them (voice files made since 2026-12-27);
    before that, estimated from the word's place in the line, about 0.4 s off."""
    starts, at = [], 0   # where in the line each spoken word begins, and its second
    for sec, word in words or []:
        i = line.find(word, at)
        if i >= 0:
            starts.append((i, sec))
            at = i + len(word)
    exact = lambda i: max((s for s in starts if s[0] <= i), default=(0, 0.0))[1]  # noqa: E731
    return [None if s is None else exact(round(s * len(line))) if starts else s * length for s in cue_spots(line, cues)]


def cued_graphics(spec: dict, t: dict) -> dict:
    """The graphics with `times`, the second each part appears; a touch early, since a late picture looks like a mistake."""
    lines, out = dict(voice_lines(spec)), {}
    for slot, g in (spec.get("graphics") or {}).items():
        if g.get("cues"):
            length = t["beat_each"][int(slot[4:])] - 0.3   # the pause timing() adds after a line
            g = {**g, "times": [round(max(0.0, s - 0.1), 2) for s in cue_seconds(lines[slot], g["cues"], length, t.get("words", {}).get(slot))]}
        if g.get("type") in ("character", "quote"):
            g = {**g, "file": character_file(g)}
        out[slot] = g
    return out


def timed_effects(spec: dict, t: dict) -> dict:
    """The effects with `at`, the second of the beat each starts: its cue word, or its own moment, but never under the band
    that names a new topic."""
    lines, out = dict(voice_lines(spec)), {}
    for slot, e in (spec.get("effects") or {}).items():
        e, i = {"name": e} if isinstance(e, str) else dict(e), int(slot[4:])
        at = cue_seconds(lines[slot], [e["cue"]], t["beat_each"][i] - 0.3, t.get("words", {}).get(slot))[0] - 0.1 if e.get("cue") else motion_kit.EFFECTS[e["name"]][0]
        if e["name"] == "blur":
            out[slot] = {**e, "at": round(t["beat_each"][i] - motion_kit.BLUR, 2)}
            continue
        new_topic = i and i in {tp.get("beat") for tp in spec.get("topics") or []}
        out[slot] = {**e, "at": round(max(motion_kit.AFTER_BAND if new_topic else 0.0, at), 2)}
    return out


def template_spec(spec: dict, t: dict) -> dict:
    """What clip.html needs besides the spec: when each part appears, and whether a drawn picture needs its notice."""
    return {**spec, "graphics": cued_graphics(spec, t), "effects": timed_effects(spec, t), "drawing": motion_kit.shows_drawing(spec), "timing": t,
            "turns": [is_turn(spec, i) for i in range(len(spec["beats"]))], "proof_at": PROOF_AT}


# edge-tts can't set an emotion, so the delivery rises and falls through rate and pitch per line.
MOODS = {"excited": (15, "+22Hz"), "asking": (10, "+16Hz"), "serious": (-4, "-2Hz"), "bright": (10, "+12Hz"),
         "gentle": (-6, "-2Hz")}   # for a whole clip about a loss: spec["tone"] = "gentle"


def mood(key: str, text: str) -> str:
    if key == "hook" or "!" in text:
        return "excited"
    if text.startswith("แต่"):
        return "serious"
    if "?" in text:
        return "asking"
    return "bright"


def _rate(base: str, delta: int) -> str:
    n = int(base.rstrip("%")) + delta
    return f"{n:+d}%"


def split_english(text: str) -> list[tuple[bool, str]]:
    """Runs of English (Latin letters, digits) and of everything else, in order: (is_english, text)."""
    parts = re.findall(r"[A-Za-z0-9][A-Za-z0-9 .'-]*[A-Za-z0-9]|[A-Za-z0-9]|[^A-Za-z0-9]+", text)
    return [(bool(re.match(r"[A-Za-z0-9]", p)), p.strip()) for p in parts if p.strip(" ,")]


def _edge(text: str, rate: str, dest: Path, pitch: str = "+0Hz", voice: str | None = None) -> None:
    for n in range(6):   # the service sometimes drops the connection or hangs; a retry usually works
        try:
            run = subprocess.run(["uvx", "--from", "edge-tts", "python", str(Path(__file__).with_name("edge_words.py")),
                                  voice or VOICE["voice"], rate, pitch, text, str(dest)] + ["plain"] * (n > 2),   # better no word times than no voice
                                 capture_output=True, timeout=60)
        except subprocess.TimeoutExpired:
            continue
        if run.returncode == 0 and dest.is_file() and dest.stat().st_size:
            return
    raise SystemExit(f"edge-tts failed for: {text}")


def edge_tts(text: str, dest: Path, feel: str = "bright") -> None:
    """Thai at the normal rate, English words slower so they come out clear, joined into one file. Beside it goes when each
    word is said, [[seconds, word]]: a piece starts on its first word once its silence is trimmed."""
    delta, pitch = MOODS[feel]
    with tempfile.TemporaryDirectory() as tmp:
        parts, words, at, pieces = [], [], 0.0, split_english(text)
        files = [Path(tmp) / f"{n:02d}.mp3" for n in range(len(pieces))]
        with ThreadPoolExecutor(3) as pool:
            list(pool.map(lambda p, f: _edge(p[1], _rate(VOICE["english_rate"] if p[0] else VOICE["rate"], delta), f, pitch), pieces, files))
        for n, part in enumerate(files):
            # each edge-tts file carries its own silence at both ends; trim it so Thai and English run on without a gap
            trimmed = Path(tmp) / f"{n:02d}.wav"
            edge = "silenceremove=start_periods=1:start_threshold=-45dB"
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(part), "-af",
                            f"{edge},areverse,{edge},areverse,apad=pad_dur=0.02", "-ar", "24000", "-ac", "1",
                            str(trimmed)], check=True)
            parts.append(trimmed)
            said = read_json(Path(f"{part}.json"))
            words = None if words is None or not said and re.search(r"\w", pieces[n][1]) else words + [[round(at + s - said[0][0], 3), w] for s, w in said]
            at += seconds_of(trimmed)
        (Path(tmp) / "list.txt").write_text("".join(f"file '{p.as_posix()}'\n" for p in parts), encoding="utf-8")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i",
                        str(Path(tmp) / "list.txt"), "-c:a", "libmp3lame", "-q:a", "3", str(dest)], check=True)
    if words:   # one piece without its words, and the whole line goes back to the estimate
        dest.with_suffix(".json").write_text(json.dumps(words, ensure_ascii=False), encoding="utf-8")


LEVEL = "acompressor=threshold=-24dB:ratio=4:attack=5:release=120:makeup=6,dynaudnorm=f=100:g=5:m=8,loudnorm=I=-16:TP=-1.5:LRA=4"
LEVEL_TAG = "lv2"
# Every part is read at 1x, one smooth pace for the whole clip and all three tracks (owner, 2026-12-24; was 1.25).
VOICE_SPEED = 1.0


def speed_of(spec: dict) -> float:
    """A clip's own pace: "speed" in its spec when the owner asks for another one, else VOICE_SPEED."""
    return float(spec.get("speed", VOICE_SPEED))


def speak(spec: dict, folder: Path, tts=edge_tts) -> list[tuple[str, Path, float]]:
    """One audio file per line, named by a hash of voice and text, so unchanged lines are not spoken again."""
    import hashlib
    (folder / "voice").mkdir(exist_ok=True)
    out, lufeng = [], spec.get("voice") == "lufeng"
    unread = [key for key, text in voice_lines(spec) if lufeng and not reading.file_for(folder, text).is_file()]
    if unread:
        raise SystemExit(f"{spec['id']}: not read yet: {', '.join(unread)}. Run `make_clip.py script {spec['id']}`, read it in chat with "
                         f"/qwen-voice, then `make_clip.py voice {spec['id']} FILE.mp3`")
    for key, text in voice_lines(spec):
        feel = "gentle" if spec.get("tone") == "gentle" else mood(key, text)
        # the spoken file is cached apart from its speed, so changing VOICE_SPEED never pays for the voice again
        raw = folder / "voice" / (hashlib.sha1(f"trim2{VOICE}{MOODS[feel]}1.0{text}".encode()).hexdigest()[:12] + ".mp3")
        raw = reading.file_for(folder, text) if lufeng else raw
        if not raw.is_file():
            tts(text, raw, feel)
        # every line leaves at one loudness, and dynaudnorm keeps a line's tail from fading (owner, 2026-12-11)
        dest = raw.with_name(f"{raw.stem}-x{speed_of(spec)}-{LEVEL_TAG}.mp3")
        if not dest.is_file():
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(raw), "-af", f"atempo={speed_of(spec)}" + ("" if lufeng else f",{LEVEL}"),   # a reading is levelled whole
                            "-ar", "44100", "-c:a", "libmp3lame", "-q:a", "2", str(dest)], check=True)
        probe = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                                str(dest)], capture_output=True, text=True, check=True)
        out.append((key, dest, float(probe.stdout.strip())))
    return out


def word_times(spec: dict, lines: list[tuple[str, Path, float]]) -> dict[str, list]:
    """When each word of each spoken line is said. A voice file made before 2026-12-27 has none."""
    out = {}
    for key, f, _ in lines:
        saved = f.with_name(f.name.split("-x")[0] + ".json")
        if saved.is_file():
            out[key] = [[round(s / speed_of(spec), 3), w] for s, w in read_json(saved)]
    return out


def script_lines(spec: dict, only: list[str] | None = None) -> list[tuple[str, str]]:
    """The spoken lines in the order they are heard: the hook, the story, the recap, the close."""
    lines = dict(voice_lines(spec))
    keys = ["hook", *(k for k in lines if k.startswith("beat")), *(k for k in lines if k.startswith("card")), "close"]
    if set(only or []) - set(keys):
        raise SystemExit(f"no such line: {', '.join(sorted(set(only) - set(keys)))}")
    return [(k, lines[k]) for k in keys if not only or k in only]


def feels(spec: dict) -> dict[str, str]:
    """The mood tag of each line: spec["feel"] where it names one, else from the line itself."""
    own = spec.get("feel") or {}
    return {k: own.get(k) or reading.BY_MOOD["gentle" if spec.get("tone") == "gentle" else mood(k, text)] for k, text in voice_lines(spec)}


def take_reading(spec: dict, file: Path, only: list[str] | None = None) -> None:
    """Cut a finished reading into the clip's voice files, and show what was heard beside each line, for the agent to compare."""
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run(["uv", "run", "--script", str(Path(__file__).with_name("hear.py")), str(file.resolve()), f"{tmp}/heard.json"], check=True)
        heard = read_json(Path(tmp) / "heard.json")
    lines = script_lines(spec, only)
    for row, (key, line) in zip(reading.split(OUT / spec["id"], lines, file, heard), lines):
        ear = "".join(w for a, b, w in heard if row["from"] <= (a + b) / 2 <= row["to"]).strip()
        print(f"{key} {row['to'] - row['from']:.1f} s, {row['heard']:.0%} of the letters heard\n  script: {line}\n  heard:  {ear}")


def voice_starts(spec: dict, t: dict[str, float]) -> dict[str, float]:
    starts = {"hook": 0.0, "close": round(t["hook"] + t["cards"] + t["story"], 2)}
    at = t["hook"]   # the story comes first, then the cards recap it just before the close
    for i, d in enumerate(t["beat_each"]):
        starts[f"beat{i}"], at = round(at, 2), at + d
    for i, d in enumerate(t["card_each"]):
        starts[f"card{i}"], at = round(at, 2), at + d
    return starts


def effects_on(spec: dict) -> bool:
    """The automatic effects of clip.html: on, unless the spec says "fx": false or the clip is a gentle one."""
    return spec.get("fx") is not False and spec.get("tone") != "gentle"


def sound_effects(spec: dict, t: dict) -> list[tuple[str, float]]:
    """Which sound meets which second of the clip. The times repeat those in clip.html and graphics.js, so a change
    to an animation there changes them here. A story about a loss gets none; `"sfx": false` turns them off."""
    if spec.get("tone") == "gentle" or spec.get("sfx") is False:
        return []
    starts, graphics, effects = voice_starts(spec, t), cued_graphics(spec, t), timed_effects(spec, t)
    out = [("whoosh-fast-soft", PROOF_AT + 0.08)] if any(im.get("on") == "proof" for im in spec["images"]) else []
    for i, beat in enumerate(spec["beats"]):
        at, length, g = starts[f"beat{i}"], t["beat_each"][i], graphics.get(f"beat{i}") or {}
        # the turn lands, a figure rolls up and lands, any other beat slides in; the band of a new topic sweeps across
        new_topic = i and i in {tp.get("beat") for tp in spec.get("topics") or []} and effects_on(spec)
        if is_turn(spec, i):
            out.append(("impact-medium-soft", at))
        elif "#" in beat and effects_on(spec):
            out += [("data-countup-short", at), ("data-number-land", at + ROLL)]
        elif "#" in beat:
            out.append(("data-number-land", at))
        if new_topic or not (is_turn(spec, i) or "#" in beat):
            out.append(("whoosh-fast-soft", at + 0.1))
        kind, parts = g.get("type"), motion_kit.sounds(g)
        if kind == "flow":
            parts = [("pop-small-in", s) for s in g.get("times") or [n * 0.55 for n in range(len(g["nodes"]))]]
        elif kind == "checklist":
            step = min(1.3, (length - 0.8) / len(g["items"]))
            parts = [("writing-pen-tick", s + 0.3) for s in g.get("times") or [0.15 + n * step for n in range(len(g["items"]))]]
        elif kind == "character":
            parts = [("pop-small-in", s) for s in g.get("times") or [0.7 + n * 0.6 for n in range(len(g.get("items") or []))]]
        elif kind == "stamp":
            parts = [("impact-light-firm", 0.5)]
        elif kind == "timeline":
            parts = [("pop-small-in", 1.0 if g["at"] else 0.3)]
        elif kind == "chat":
            begin = 0.8 if g.get("file") else 0.3
            typing = min(1.8, max(0.6, length - begin - 1.4))
            parts = [("keyboard-typing-steady-medium", begin), ("click-button-medium", begin + typing + 0.6)]
        if e := effects.get(f"beat{i}"):
            parts = parts + [(motion_kit.EFFECTS[e["name"]][1], e["at"])] * bool(motion_kit.EFFECTS[e["name"]][1])
        out += [(name, at + s) for name, s in parts if s < length]
    out += [(f"tone-step-{i + 1}", starts[f"card{i}"]) for i in range(len(t["card_each"]))]
    return [(name, round(s, 3)) for name, s in out]


def mix_audio(video: Path, voice: list[tuple[Path, float]], effects: list[tuple[str, float]], seconds: float,
              dest: Path) -> None:
    """Lay each spoken line at its start and each effect so its sync point meets its moment, lowered under the voice."""
    sounds = read_json(SFX / "sounds.json")
    tracks = [(f, s, 0) for f, s in voice] + [
        (SFX / f"{name}.wav", max(0.0, s - sounds[name]["sync"]), sounds[name]["under_voice_db"]) for name, s in effects]
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-i", str(video)]
    for f, _, _ in tracks:
        cmd += ["-i", str(f)]
    chains = "".join(f"[{i}:a]aresample=44100,volume={db}dB,adelay={round(s * 1000)}:all=1[a{i}];"
                     for i, (_, s, db) in enumerate(tracks, 1))
    # the limiter holds the voice's own -1.5 dB ceiling where an effect lands on a loud syllable
    mix = ("".join(f"[a{i}]" for i in range(1, len(tracks) + 1))
           + f"amix=inputs={len(tracks)}:normalize=0,alimiter=limit=0.84:level=0:latency=1[v]")
    subprocess.run(cmd + ["-filter_complex", chains + mix, "-map", "0:v", "-map", "[v]", "-c:v", "copy", "-c:a", "aac",
                          "-b:a", "160k", "-t", f"{seconds:.2f}", "-movflags", "+faststart", str(dest)], check=True)


# The English track for YouTube Studio's Languages page (owner, 2026-12-15): Andrew reads spec["say_en"], one line per
# slot of the Thai voiceover, so it fits the finished pictures. The slots can't grow, so a long line is read faster.
# A voiced clip also has say_zh, a Mandarin track for YouTube (owner, 2026-12-18).
EN_VOICE = "en-US-AndrewMultilingualNeural"
ZH_LIMIT = 120
CJK_RE = re.compile(r"[\u4e00-\u9fff]")
# language -> (spec key, file written, cache prefix)
TRACKS = {"en": ("say_en", "english.mp3", "en-"), "zh": ("say_zh", "mandarin.mp3", "zh-")}
EN_LIMIT = 220
EN_FAST = 1.3              # above this a line sounds rushed: shorten it (times speed_of, the pace of the whole track)


def slot_keys(spec: dict) -> list[str]:
    """Every spoken slot in the order it is heard."""
    return ["hook", *(f"beat{i}" for i in range(len(spec.get("beats") or []))), *(f"card{i}" for i in range(CARDS)), "close"]


def seconds_of(path: Path) -> float:
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                                 str(path)], capture_output=True, text=True, check=True).stdout.strip())


def english_track(spec: dict, folder: Path, t: dict, tts=None) -> Path:
    return dub_track(spec, folder, t, "en", tts)


def mandarin_track(spec: dict, folder: Path, t: dict, tts=None) -> Path:
    return dub_track(spec, folder, t, "zh", tts)


def dub_track(spec: dict, folder: Path, t: dict, lang: str, tts=None) -> Path:
    """clips/<id>/english.mp3 or mandarin.mp3: as long as clip.mp4, each line at its Thai line's start, the same sound effects."""
    import hashlib
    key_name, filename, prefix = TRACKS[lang]
    tts = tts or (lambda text, dest: _edge(text, "+0%", dest, voice=EN_VOICE))
    clip, starts, keys, voice = folder / "clip.mp4", voice_starts(spec, t), slot_keys(spec), []
    total = seconds_of(clip)
    if abs(total - scene_seconds(t)) > 0.1:
        raise SystemExit(f"{spec['id']}: clip.mp4 runs {total:.1f} s but its spec gives {scene_seconds(t):.1f} s; render it again")
    (folder / "voice").mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        for key, following in zip(keys, keys[1:] + [None]):
            text = " ".join(spec[key_name][key].split())
            raw = folder / "voice" / f"{prefix}{hashlib.sha1(f'{EN_VOICE}{text}'.encode()).hexdigest()[:12]}.mp3"
            if not raw.is_file():
                part = Path(tmp) / "part.mp3"   # a dropped connection must not leave a broken file in the cache
                tts(text, part)
                raw.write_bytes(part.read_bytes())
            edge = "silenceremove=start_periods=1:start_threshold=-45dB"
            trimmed, line = Path(tmp) / f"{key}-raw.wav", Path(tmp) / f"{key}.wav"
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(raw), "-af", f"{edge},areverse,{edge},areverse",
                            str(trimmed)], check=True)
            slot = (starts[following] if following else total) - starts[key] - 0.1
            tempo = max(speed_of(spec), seconds_of(trimmed) / slot)
            if tempo > EN_FAST * speed_of(spec):
                print(f"{spec['id']}: {key_name} {key} is read at {tempo:.2f}x to fit {slot:.1f} s; shorten it", file=sys.stderr)
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(trimmed), "-af", f"atempo={tempo:.4f},{LEVEL}",
                            "-ar", "44100", str(line)], check=True)
            voice.append((line, starts[key]))
        mixed = Path(tmp) / "mixed.mp4"
        mix_audio(clip, voice, sound_effects(spec, t), total, mixed)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(mixed), "-vn", "-af", f"apad=whole_dur={total}",
                        "-t", f"{total}", "-b:a", "192k", str(folder / filename)], check=True)
    return folder / filename


FIT_EN_WORDS, FIT_ZH_CHARS = 3.2, 4.8   # per second of slot at 1x, times speed_of: English up to EN_FAST x that pace, Mandarin likewise


def fit_table(spec: dict) -> dict:
    """What fits each slot once the Thai line is voiced: seconds, and the most English words and Mandarin characters.
    Speaks the Thai lines (cached, free) so the slots are the real ones. Write say_en and say_zh to these."""
    folder = OUT / spec["id"]
    unread = spec.get("voice") == "lufeng" and not all(reading.file_for(folder, text).is_file() for _, text in voice_lines(spec))
    said = {k: len(text) / reading.PER_SECOND for k, text in voice_lines(spec)} if unread else {k: d for k, _, d in speak(spec, folder)}
    t = timing(spec, said)   # before the reading is made, the slots are estimated from the length of each line
    starts, keys = voice_starts(spec, t), slot_keys(spec)
    total, rows = scene_seconds(t), {}
    for key, following in zip(keys, keys[1:] + [None]):
        slot = (starts[following] if following else total) - starts[key] - 0.1
        rows[key] = {"seconds": round(slot, 1), "en_words": int(slot * FIT_EN_WORDS * speed_of(spec)), "zh_chars": int(slot * FIT_ZH_CHARS * speed_of(spec))}
    rows["_total_seconds"] = round(total, 1)
    return rows


def fit_warning(spec_id: str, rows: dict) -> str | None:
    total = rows["_total_seconds"]
    if total > FIT_TARGET:
        return (f"WARNING {spec_id}: {total} s is over the {FIT_TARGET} s target (render refuses over {MAX_SECONDS} s); "
                "cut the least useful beats before render")
    return None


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
        if line and len(line) + 1 + len(word) > LIMITS["beat"]:
            beats.append(line)
            line = word
        else:
            line = f"{line} {word}".strip()
    if line:
        beats.append(line)
    return beats[: BEATS[1]]


def story_key(url: str) -> str:
    """One story's address with the scheme, www, query, fragment and trailing slash dropped."""
    parts = urllib.parse.urlsplit(url.strip().lower())
    return parts.netloc.removeprefix("www.") + parts.path.rstrip("/")


def clipped(skip_id: str = "") -> dict[str, str]:
    """Every story already made into a clip: story url, pages and English title, to the clip id."""
    seen: dict[str, str] = {}
    for p in sorted(SPECS.glob("*.json")):
        spec = read_json(p)
        clip_id = str(spec.get("id", p.stem))
        if clip_id == skip_id:
            continue
        story = spec.get("story") or {}
        for u in [story.get("url", "")] + list(story.get("pages") or []):
            if isinstance(u, str) and u:
                seen.setdefault(story_key(u), clip_id)
        if story.get("title_en"):
            seen.setdefault(" ".join(str(story["title_en"]).lower().split()), clip_id)
    return seen


def repeated(spec: dict) -> str:
    """The earlier clip that already told this story, or ''."""
    story = spec.get("story") or {}
    seen = clipped(str(spec.get("id", "")))
    keys = [story_key(story["url"])] if story.get("url") else []
    if story.get("title_en"):
        keys.append(" ".join(str(story["title_en"]).lower().split()))
    return next((seen[k] for k in keys if k in seen), "")


def stories() -> list[dict]:
    """Today's dashboard articles not clipped before, most covered first."""
    seen = clipped()
    arts = fetch_json(DASHBOARD_ARTICLES)["articles"]
    fresh = [a for a in arts if story_key(a["url"]) not in seen
             and " ".join(a["title"].lower().split()) not in seen]
    return sorted(fresh, key=lambda a: (int(a.get("coverage") or 1), a.get("published", "")), reverse=True)


def next_clip_id(day: str) -> str:
    taken = {p.stem for p in SPECS.glob(f"{day}-*.json")}
    return next(f"{day}-{n}" for n in range(1, 100) if f"{day}-{n}" not in taken)


def pick_story(url: str) -> tuple[dict, str]:
    """The story for a draft: the brief's Thai item when it has this url, else the dashboard article in English."""
    brief = fetch_json(DASHBOARD_BRIEF)
    for n, item in enumerate(brief.get("items", []), 1):
        if story_key(item["url"]) == story_key(url):
            return item, f"ai-news-dashboard brief/summary.json item {n}, generated {brief['generated']}"
    data = fetch_json(DASHBOARD_ARTICLES)
    for a in data["articles"]:
        if story_key(a["url"]) == story_key(url):
            # Thai fields hold the English until the writer rewrites them; check refuses the clip until then
            return ({"title_th": a["title"], "summary_th": a.get("summary", ""), "title_en": a["title"],
                     "url": a["url"], "source": a["source"]},
                    f"ai-news-dashboard brief/articles.json, generated {data['generated']}")
    raise SystemExit(f"{url}: not in today's dashboard brief or articles")


def draft(url: str, also: list[str]) -> Path:
    story, origin = pick_story(url)
    if (done := repeated({"story": story})):
        raise SystemExit(f"{url}: this story was already clipped in {done}; pick another")
    clip_id = next_clip_id(datetime.now(BKK).date().isoformat())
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
        "from": origin,
        "hook": story["title_th"][: LIMITS["hook"]].rsplit(" ", 1)[0],
        "cards": [{"head": "เกิดอะไรขึ้น", "text": story["title_th"][: LIMITS["card_text"]]},
                  {"head": "ทำอะไรได้", "text": "แก้ในไฟล์นี้ก่อน render"},
                  {"head": "ทำไมต้องสนใจ", "text": "แก้ในไฟล์นี้ก่อน render"}],
        "beats": split_beats(story["summary_th"]),
        "takeaway": "แก้ในไฟล์นี้ก่อน render",
        "images": [{**im, **KINDS[im["kind"]]} for im in images],
        "skipped": skipped,
        "written_by": "make_clip.py draft",
        "written_at": datetime.now(BKK).isoformat(timespec="seconds"),
    }
    # the Thai first draft is the caption's; check refuses the screen until it is rewritten in English
    spec["title"] = "แก้ในไฟล์นี้ก่อน render"
    spec["caption_th"] = {k: spec[k] for k in ("hook", "cards", "takeaway")}
    path = SPECS / f"{clip_id}.json"
    write_json(path, spec)
    return path


def image_width(path: Path) -> int:
    """Width in pixels, read with ffprobe, which render needs anyway."""
    out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width",
                          "-of", "csv=p=0", str(path)], capture_output=True, text=True, check=True)
    return int(out.stdout.strip().splitlines()[0])


def is_landscape(path: Path) -> bool:
    out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height",
                          "-of", "csv=p=0", str(path)], capture_output=True, text=True, check=True)
    w, h = (int(x) for x in out.stdout.strip().splitlines()[0].split(",")[:2])
    return w > h


def _store(clip_id: str, data: bytes, ext: str, prefix: str, entry: dict, specs: Path, out: Path) -> Path:
    """Save a file into clips/<id>/img and add its entry to the spec. The same bytes twice change nothing."""
    spec_path = specs / f"{clip_id}.json"
    spec = read_json(spec_path)
    if spec is None:
        raise SystemExit(f"{spec_path} not found: run draft first")
    img_dir = out / clip_id / "img"
    for im in spec["images"]:
        old = out / clip_id / im["file"]
        if old.is_file() and old.read_bytes() == data:
            return old
    n = 1
    while any(f.stem == f"{prefix}-{n}" for f in img_dir.glob(f"{prefix}-*")):
        n += 1
    img_dir.mkdir(parents=True, exist_ok=True)
    path = img_dir / f"{prefix}-{n}{ext}"
    path.write_bytes(data)
    spec["images"].append({**entry, "file": f"img/{path.name}"})
    write_json(spec_path, spec)
    return path


def _still(image: Path) -> tuple[bytes, str]:
    data = image.read_bytes()
    ext = image_ext(data)
    if not ext:
        raise SystemExit(f"{image} is not a png, jpeg or webp")
    width = image_width(image)
    if width < MIN_WIDTH:
        raise SystemExit(f"{image} is {width}px wide, a thumbnail; download the full picture (at least {MIN_WIDTH}px)")
    return data, ext


def _fixed(kind: str) -> dict:
    return {"kind": kind, "label": KINDS[kind]["label"], "license": KINDS[kind]["license"]}


def add_image(clip_id: str, image: Path, prompt: str, specs: Path = SPECS, out: Path = OUT) -> Path:
    """Add a picture made in the Gemini app."""
    if not prompt.strip():
        raise SystemExit("--prompt is required: write what you asked Gemini for")
    data, ext = _still(image)
    return _store(clip_id, data, ext, "gemini", {**_fixed("gemini"), "credit": "สร้างด้วย Gemini",
                  "prompt": prompt.strip(), "made_in": "Gemini app, added by hand"}, specs, out)


def characters(spec: dict) -> dict[str, dict]:
    """The graphics that show a drawn person, by slot."""
    return {k: g for k, g in (spec.get("graphics") or {}).items()
            if isinstance(g, dict) and g.get("type") in ("character", "quote")}


def character_file(g: dict) -> str:
    return f"img/{str(g.get('person')).lower().replace(' ', '_')}-{g.get('pose')}.webp"


def add_characters(clip_id: str, specs: Path = SPECS, out: Path = OUT, library: Path = CHARACTERS) -> list[Path]:
    """Copy each pose the spec names from the library: half size, the empty rows above and below cut off so it stands
    on the panel's edge. The width stays, so every pose is drawn at one scale."""
    made = []
    for g in characters(read_json(specs / f"{clip_id}.json")).values():
        src = library / str(g.get("person")).replace(" ", "_") / f"{g.get('pose')}.png"
        if not src.is_file():
            raise SystemExit(f"{src} is not in the library; `make_clip.py characters` lists the people and poses")
        _, top, _, tall = motion_kit.rows_used(src)
        dest = out / clip_id / character_file(g)
        dest.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(src), "-vf",
                        f"crop=iw:{tall}:0:{top},scale=iw/2:-1:flags=lanczos", "-c:v", "libwebp", "-quality", "90",
                        str(dest)], check=True)
        made.append(dest)
    return made


def add_infographic(clip_id: str, image: Path, about: str, specs: Path = SPECS, out: Path = OUT) -> Path:
    """Add a diagram Claude drew from the spec's facts."""
    if not about.strip():
        raise SystemExit("--about is required: say which fact the diagram shows")
    data, ext = _still(image)
    return _store(clip_id, data, ext, "info", {**_fixed("infographic"), "credit": "ทำโดย Claude",
                  "about": about.strip()}, specs, out)


def strip_tags(text: str) -> str:
    return html.unescape(re.sub(r"<[^>]+>", "", text)).strip()


def commons_file(title: str) -> dict:
    """URL, author and licence of one Commons file, from the Commons API."""
    q = urllib.parse.urlencode({"action": "query", "titles": title, "prop": "imageinfo", "format": "json",
                                "iiprop": "url|extmetadata", "iiurlwidth": 1600})
    page = next(iter(json.loads(fetch(f"{COMMONS_API}?{q}"))["query"]["pages"].values()))
    if "imageinfo" not in page:
        raise SystemExit(f"{title}: no such file on Wikimedia Commons")
    info = page["imageinfo"][0]
    meta = {k: strip_tags(str(v.get("value", ""))) for k, v in info.get("extmetadata", {}).items()}
    return {"url": info.get("thumburl") or info["url"], "source_page": info["descriptionurl"],
            "author": meta.get("Artist", ""), "license": meta.get("LicenseShortName", ""),
            "license_url": meta.get("LicenseUrl", "")}


def add_commons(clip_id: str, title: str, specs: Path = SPECS, out: Path = OUT, lookup=commons_file) -> Path:
    """Add a Wikimedia Commons file under an open licence, with its author and licence kept."""
    title = title if title.startswith("File:") else f"File:{title}"
    f = lookup(title)
    if not OPEN_LICENSE_RE.match(f["license"]):
        raise SystemExit(f"{title}: licence {f['license']!r} is not CC0, public domain, CC BY or CC BY-SA")
    if not f["author"]:
        raise SystemExit(f"{title}: Commons gives no author; pick another file")
    data = fetch(f["url"])
    ext = image_ext(data)
    if not ext:
        raise SystemExit(f"{title}: not a png, jpeg or webp")
    return _store(clip_id, data, ext, "commons", {
        "kind": "commons", "label": KINDS["commons"]["label"], "license": f["license"],
        "license_url": f["license_url"] or f["source_page"], "author": f["author"],   # a PD file states its status on its page
        "source_page": f["source_page"],
        "commons_title": title, "credit": f"ภาพ: {f['author'][:40]} / Wikimedia Commons ({f['license']})"}, specs, out)


def add_video(clip_id: str, video: Path, prompt: str, specs: Path = SPECS, out: Path = OUT) -> Path:
    """Add a video made in the Gemini app. Saves 3 review frames beside it, kept for the PR reviewer."""
    if not NOT_REAL_RE.search(prompt):
        raise SystemExit("--prompt must ask for an abstract, not photorealistic video (say 'abstract' or 'no people')")
    return _store_video(clip_id, video, {**_fixed("gemini_video"), "credit": "สร้างด้วย Gemini",
                        "prompt": prompt.strip(), "made_in": "Gemini app, added by hand"}, specs, out)


def _store_video(clip_id: str, video: Path, fields: dict, specs: Path, out: Path) -> Path:
    probe = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "json", str(video)],
                           capture_output=True, text=True)
    seconds = float(json.loads(probe.stdout or "{}").get("format", {}).get("duration", 0))
    if not seconds:
        raise SystemExit(f"{video} is not a video")
    path = _store(clip_id, video.read_bytes(), video.suffix.lower() or ".mp4", "video",
                  {**fields, "seconds": round(seconds, 2)}, specs, out)
    frames = []
    for k, at in enumerate((0.1, 0.5, 0.9), 1):
        frame = path.with_name(f"{path.stem}-review-{k}.jpg")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{seconds * at:.2f}", "-i", str(path),
                        "-frames:v", "1", str(frame)], check=True)
        frames.append(f"img/{frame.name}")
    spec_path = specs / f"{clip_id}.json"
    spec = read_json(spec_path)
    for im in spec["images"]:
        if im["file"] == f"img/{path.name}":
            im["review_frames"] = frames
    write_json(spec_path, spec)
    return path


def story_pages(spec: dict) -> list[str]:
    story = spec.get("story") or {}
    return [story.get("url")] + list(story.get("pages") or []) + [f.get("url") for f in story.get("facts") or [] if isinstance(f, dict)]


def shoot_headline(url: str, dest: Path) -> str:
    """Screenshot a page at its headline, unedited, and return the headline so the agent can see what was shot."""
    from playwright.sync_api import sync_playwright

    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": 640, "height": 600}, device_scale_factor=2)
        answer = page.goto(url, wait_until="domcontentloaded", timeout=60_000)
        page.wait_for_timeout(3000)
        h1 = page.locator("h1:visible").first
        if (answer and answer.status >= 400) or not h1.count():
            browser.close()
            raise SystemExit(f"{url}: the page did not open to a headline; use another page the story cites")
        h1.evaluate("e => window.scrollTo(0, e.getBoundingClientRect().top + scrollY - 120)")
        page.wait_for_timeout(500)
        headline = " ".join(h1.inner_text().split())
        page.screenshot(path=str(dest))
        browser.close()
    return headline


def add_proof(clip_id: str, url: str, specs: Path = SPECS, out: Path = OUT, shoot=shoot_headline) -> Path:
    """Add the source page's headline as the hook's proof shot. Only a page the story already cites."""
    spec = read_json(specs / f"{clip_id}.json") or {}
    if url not in story_pages(spec):
        raise SystemExit(f"{url}: not a page this story cites (story.url, story.pages or story.facts)")
    if any(im.get("on") == "proof" for im in spec.get("images", [])):
        raise SystemExit(f"{clip_id}: already has a proof; remove it from images first")
    with tempfile.TemporaryDirectory() as tmp:
        shot = Path(tmp) / "proof.png"
        headline = shoot(url, shot)
        host = urllib.parse.urlsplit(url).netloc.removeprefix("www.")
        return _store(clip_id, shot.read_bytes(), ".png", "proof", {**_fixed("page_image"), "credit": f"ภาพ: {host}",
                      "source_page": url, "about": f"Page headline: {headline}", "on": "proof"}, specs, out)


def channel_videos(channel: str, tab: str, n: int) -> list[dict]:
    """The channel's latest public videos with their view counts. Reads the public listing, never a login."""
    base = channel if channel.startswith("https://") else f"https://www.youtube.com/{channel if channel.startswith('@') else 'channel/' + channel}"
    run = subprocess.run(["uvx", "yt-dlp", "--flat-playlist", "--dump-single-json", "--playlist-end", str(n),
                          f"{base.rstrip('/')}/{tab}"], capture_output=True, text=True, encoding="utf-8")
    return (json.loads(run.stdout).get("entries") or []) if run.returncode == 0 else []


def outliers(videos: list[dict], least: float) -> list[tuple[float, dict]]:
    """Videos at `least` times their own channel's median views or more, best first. Under 4 videos a median means nothing."""
    seen = [v for v in videos if v.get("view_count")]
    if len(seen) < 4:
        return []
    middle = statistics.median(v["view_count"] for v in seen)
    return sorted(((v["view_count"] / middle, v) for v in seen if v["view_count"] >= least * middle), key=lambda x: -x[0])


def youtube_meta(url: str) -> dict:
    """Channel, title and licence of a YouTube video, as YouTube itself reports them."""
    run = subprocess.run(["uvx", "yt-dlp", "--skip-download", "--dump-json", url], capture_output=True, text=True,
                         encoding="utf-8")
    if run.returncode:
        raise SystemExit(f"{url}: yt-dlp could not read it")
    return json.loads(run.stdout)


def youtube_cut(url: str, start: float, end: float, dest: Path) -> Path:
    subprocess.run(["uvx", "yt-dlp", "-q", "-f", "bv*[height<=1080][ext=mp4]/b[ext=mp4]", "--download-sections",
                    f"*{start}-{end}", "--force-keyframes-at-cuts", "-o", str(dest), url], check=True)
    return dest


def add_youtube(clip_id: str, url: str, start: float, end: float, about: str, specs: Path = SPECS,
                out: Path = OUT, meta=youtube_meta, cut=youtube_cut) -> Path:
    """Add a few seconds of a YouTube video whose owner set it to Creative Commons. Others are refused."""
    if not about.strip():
        raise SystemExit("--about is required: say what the footage shows")
    if not 0 <= start < end <= start + 10:
        raise SystemExit("--start and --end must give a cut of 10 seconds or less")
    m = meta(url)
    if m.get("channel_id") not in YT_CHANNELS and not (read_json(specs / f"{clip_id}.json") or {}).get("media_exception"):
        raise SystemExit(f"{url}: channel {m.get('channel')} is not on the official list (YT_CHANNELS)")
    page = f"https://www.youtube.com/watch?v={m['id']}"
    lic = YT_CC if "Creative Commons" in str(m.get("license")) else (YT_STANDARD, page)
    with tempfile.TemporaryDirectory() as tmp:
        video = cut(page, start, end, Path(tmp) / "cut.mp4")
        return _store_video(clip_id, video, {**_fixed("youtube"), "credit": f"คลิป: {m['channel']}",
                            "author": m["channel"], "license": lic[0], "license_url": lic[1],
                            "source_page": page, "title": m.get("title", ""), "cut": [start, end],
                            "about": about.strip()}, specs, out)


def x_post(post: str) -> dict:
    """One public X post, from the endpoint X serves to pages that embed it."""
    return json.loads(fetch(f"https://cdn.syndication.twimg.com/tweet-result?id={post}&lang=en&token=a"))


def add_x(clip_id: str, url: str, n: int, start: float | None, end: float | None, about: str,
          specs: Path = SPECS, out: Path = OUT, lookup=x_post) -> Path:
    """Add picture or video number n of an X post. Only for a clip whose spec records the owner's media_exception."""
    if not (read_json(specs / f"{clip_id}.json") or {}).get("media_exception"):
        raise SystemExit(f"{clip_id}: a social post needs the owner's decision in spec.media_exception")
    if not about.strip():
        raise SystemExit("--about is required: say what the picture shows")
    d = lookup(url.rstrip("/").rsplit("/", 1)[-1])
    m, who = d["mediaDetails"][n - 1], d["user"]["screen_name"]
    fields = {**_fixed("social"), "credit": f"X: @{who}", "author": f"@{who}", "source_page": url, "about": about.strip()}
    with tempfile.TemporaryDirectory() as tmp:
        if m["type"] == "photo":
            data = fetch(m["media_url_https"] + "?name=large")
            return _store(clip_id, data, image_ext(data) or ".jpg", "social", fields, specs, out)
        if start is None or end is None or not 0 <= start < end <= start + 10:
            raise SystemExit("--start and --end must give a cut of 10 seconds or less")
        best = max((v for v in m["video_info"]["variants"] if v.get("bitrate")), key=lambda v: v["bitrate"])
        cut = Path(tmp) / "cut.mp4"
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", str(start), "-t", str(end - start), "-i", best["url"],
                        "-an", "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", str(cut)], check=True)
        return _store_video(clip_id, cut, {**fields, "cut": [start, end]}, specs, out)


def stills(spec: dict) -> list[dict]:
    """The clip's different still pictures. One that is listed again for another line counts once."""
    return list({im.get("file"): im for im in spec.get("images", []) if not KINDS.get(im.get("kind"), {}).get("video")
                 and not str(im.get("file", "")).endswith(VIDEO_EXT)}.values())


def lesson_problems(spec: dict, name: str) -> list[str]:
    """The topic line and the proof shot, both required."""
    out, topics = [], spec.get("topics")
    if not isinstance(topics, list) or not TOPICS[0] <= len(topics) <= TOPICS[1]:
        out.append(f"{name}: topics must be a list of {TOPICS[0]} to {TOPICS[1]} of {{beat, label}}")
    else:
        topics = [t if isinstance(t, dict) else {} for t in topics]
        for i, t in enumerate(topics, 1):
            _text(out, f"{name} topic {i}", t.get("label"), LIMITS["topic"])
        at = [t.get("beat") for t in topics]
        if not all(type(b) is int for b in at) or at[0] != 0 or at != sorted(set(at)) or at[-1] >= len(spec.get("beats") or []):
            out.append(f"{name}: topics must start at beat 0 and go up, each on a beat that exists")
    images = [im for im in spec.get("images") or [] if isinstance(im, dict)]
    proofs = [im for im in images if im.get("on") == "proof"]
    if len(proofs) != 1:
        out.append(f"{name}: needs one picture with on = proof, the source page's headline (add-proof)")
    for im in proofs:
        if im.get("kind") != "page_image" or im.get("source_page") not in story_pages(spec):
            out.append(f"{name}: the proof must be a page_image of a page the story cites (url, pages or facts)")
        if im is images[0]:
            out.append(f"{name}: the proof can't be the first image, which opens the hook and makes the cover")
    return out


def graphic_problems(spec: dict, name: str, said: str) -> list[str]:
    """Each motion graphic must be a kind graphics.js draws, sit on a real beat, and use no number the story lacks."""
    out = []
    for slot, g in (spec.get("graphics") or {}).items():
        where = f"{name} graphic {slot}"
        if slot not in {f"beat{i}" for i in range(len(spec.get("beats") or []))}:
            out.append(f"{where}: there is no such beat")
        if not isinstance(g, dict) or g.get("type") not in GRAPHICS:
            out.append(f"{where}: type must be one of {', '.join(GRAPHICS)}")
            continue
        needs, limit = GRAPHICS[g["type"]]
        out += [f"{where}: {g['type']} needs {f}" for f in needs if g.get(f) in (None, "", [])]
        if "cues" in g:
            cues, parts = g["cues"], g.get(CUED.get(g["type"], "")) or []
            line = dict(voice_lines(spec)).get(slot, "") if parts else ""
            if not parts:
                out.append(f"{where}: only {', '.join(CUED)} take cues")
            elif not isinstance(cues, list) or len(cues) != len(parts) or not all(isinstance(c, str) for c in cues):
                out.append(f"{where}: cues needs one spoken word for each of its {len(parts)} parts")
            else:
                out += [f"{where}: cue {c!r} is not in the spoken line, in this order"
                        for c, s in zip(cues, cue_spots(line, cues)) if s is None]
        words = [v for k, v in g.items() if isinstance(v, str)
                 and k not in ("type", "join", "icon_a", "icon_b", "prop", "person", "pose", "because", "quote", "lead")]   # character_problems and motion_kit read those
        if motion_kit.spelled(g.get("value"), said):   # the story says "two-thirds", the picture counts 2 in 3
            words.remove(g["value"])
        for part in (g.get("nodes") or []) + (g.get("points") or []) + (g.get("items") or []) + motion_kit.parts(g):
            words += [part] if isinstance(part, str) else [v for k, v in part.items() if k != "icon"]
        out += [f"{where}: {w!r} is over {limit} characters" for w in words if len(w) > limit]
        for d in re.findall(r"\d+(?:\.\d+)?", " ".join(words + [str(g.get("count", ""))]).replace(",", "")):
            if not re.search(rf"(?<![\d.]){re.escape(d)}(?!\.?\d)", said):
                out.append(f"{where}: {d} is not a figure from the story title, summary or facts")
        out += motion_kit.problems(g, where, said)
    return out


def effect_cue_problems(spec: dict, name: str) -> list[str]:
    cued = {slot: str(e["cue"]) for slot, e in (spec.get("effects") or {}).items() if isinstance(e, dict) and "cue" in e}
    lines = dict(voice_lines(spec)) if cued else {}
    return [f"{name} effect {slot}: cue {cue!r} is not in the spoken line" for slot, cue in cued.items() if cue_spots(lines.get(slot, ""), [cue]) == [None]]


def drawn_problems(spec: dict, name: str) -> list[str]:
    """Too few drawn things in a clip. What each may show still rests on the story: see the checks of each kind."""
    if spec.get("tone") == "gentle" or str(spec.get("id", ""))[:10] < DRAWN_FROM:
        return []
    kinds = [g.get("type") for g in (spec.get("graphics") or {}).values() if isinstance(g, dict)]
    n = {"drawn people": sum(k in ("character", "quote") for k in kinds), "AI mascots": sum(k in ("ai", "versus") for k in kinds),
         "drawn places": len(spec.get("scenes") or {}), "effects": len(spec.get("effects") or {})}
    if sum(n.values()) >= MIN_DRAWN:
        return []
    return [f"{name}: {sum(n.values())} drawn things ({', '.join(f'{v} {k}' for k, v in n.items())}), needs at least {MIN_DRAWN} together"]


def character_problems(spec: dict, name: str, said: str, root: Path) -> list[str]:
    """A drawing of a real person must not say more than the news: the story names them, a pose that shows an act or a
    feeling rests on the story's own words, and a quote card holds only words a cited page puts in quotation marks."""
    out, drawn = [], characters(spec)
    if drawn and spec.get("tone") == "gentle":
        out.append(f"{name}: a gentle clip shows no drawn person")
    plain = lambda s: re.sub(r"\s+", " ", re.sub("[\"\u2018\u2019\u201c\u201d]", "'", str(s))).strip()  # noqa: E731
    facts = [plain(f.get("text", "")) for f in (spec.get("story") or {}).get("facts") or [] if isinstance(f, dict)]
    for slot, g in drawn.items():
        where, person, pose = f"{name} graphic {slot}", str(g.get("person", "")), str(g.get("pose", ""))
        if not person or person.lower() not in said.lower():
            out.append(f"{where}: the story title, summary or facts never name {person!r}")
        if not isinstance(g.get("items", []), list) or len(g.get("items", [])) > 3:
            out.append(f"{where}: items is a list of up to 3 lines")
        if not re.fullmatch(r"(p|ref)\d\d_\w+", pose):   # the e pictures are close-ups, cut off at the shoulders
            out.append(f"{where}: pose must be a p or ref picture from the library, such as p01_neutral_idle")
        elif (person, pose[:3]) in WRONG_POSES:
            out.append(f"{where}: {person}'s {pose} is drawn wrong; use another pose")
        neutral = pose.startswith(NEUTRAL_POSES)
        if g["type"] == "quote":
            words = plain(_text(out, f"{where} quote", g.get("quote"), LIMITS["quote"])).rstrip(".,!?")
            if not neutral:
                out.append(f"{where}: a quote card takes a neutral pose ({', '.join(NEUTRAL_POSES)})")
            if not any(person.lower() in f.lower() and re.search(rf"'{re.escape(words)}[.,!?]?'", f) for f in facts):
                out.append(f"{where}: no fact naming {person} has these exact words in quotation marks")
        elif not neutral and not motion_kit.rests(g, said):
            out.append(f"{where}: {pose} shows an act or a feeling; `because` must repeat the story's words for it, or use p01")
        if not (root / str(spec.get("id")) / character_file(g)).is_file():
            out.append(f"{where}: {character_file(g)} is missing; run `make_clip.py characters {spec.get('id')}`")
    return out


def _text(out: list[str], where: str, value: object, limit: int) -> str:
    text = value.replace("*", "").replace("#", "") if isinstance(value, str) else ""
    if not text.strip():
        out.append(f"{where}: empty")
    elif len(text) > limit:
        out.append(f"{where}: {len(text)} characters, the limit is {limit}")
    elif "แก้ในไฟล์นี้" in text:
        out.append(f"{where}: still the draft placeholder")
    return text


def screen_problems(spec: dict, name: str, texts: list[str]) -> list[str]:
    """English on screen, Thai in the voice and the caption. Adds the words it reads to `texts` for the topic filters."""
    out: list[str] = []
    texts.append(_text(out, f"{name} title", spec.get("title"), LIMITS["title"]))
    shown = {"title": spec.get("title"), "hook": spec.get("hook"), "takeaway": spec.get("takeaway"),
             "cards": spec.get("cards"), "beats": spec.get("beats"),
             "topics": [{k: v for k, v in tp.items() if k != "label_th"} if isinstance(tp, dict) else tp for tp in spec.get("topics") or []],
             "graphics": {k: {f: v for f, v in g.items() if f not in ("cues", "because")} if isinstance(g, dict) else g
                          for k, g in (spec.get("graphics") or {}).items()}, "scenes": spec.get("scenes") or {},
             "effects": {k: {f: v for f, v in e.items() if f != "cue"} if isinstance(e, dict) else e for k, e in (spec.get("effects") or {}).items()}}   # cues are words of the Thai voice, because of the story
    out += [f"{name}: {k} has Thai in it; the words on screen are English" for k, v in shown.items()
            if THAI_RE.search(json.dumps(v, ensure_ascii=False))]
    for slot, g in (spec.get("graphics") or {}).items():
        nodes = [n for n in (g.get("nodes") if isinstance(g, dict) else None) or [] if isinstance(n, dict)]
        most = int((640 / len(nodes) - 14) / (0.6 * 18)) if nodes else 0   # an English label shrinks to fit; under 18 px it can't be read
        out += [f"{name} graphic {slot}: {n['label']!r} is too long for {len(nodes)} nodes, {most} characters at most"
                for n in nodes if len(str(n.get("label", ""))) > most]
    if spec.get("voice") not in (None, "edge", "lufeng"):
        out.append(f"{name}: voice must be lufeng, or edge on a clip from before {LU_FENG_FROM}")
    if spec.get("voice") == "edge" and str(spec.get("id", ""))[:10] >= LU_FENG_FROM:
        out.append(f"{name}: clips from {LU_FENG_FROM} on have the voice lufeng")
    feel = spec.get("feel") or {}
    if not isinstance(feel, dict) or set(feel) - set(slot_keys(spec)) or not all(v in reading.TAGS for v in feel.values()):
        out.append(f"{name}: feel gives spoken lines one mood each, of {', '.join(sorted(reading.TAGS))}")
    if spec.get("voice"):   # a slot with no `say` would read the English screen text in the Thai voice
        say = spec.get("say") if isinstance(spec.get("say"), dict) else {}
        out += [f"{name}: say {k} needs a Thai line" for k in slot_keys(spec) if not THAI_RE.search(str(say.get(k, "")))]
    th = spec.get("caption_th") if isinstance(spec.get("caption_th"), dict) else {}
    cards = th.get("cards") if isinstance(th.get("cards"), list) else []
    if len(cards) != CARDS:
        out.append(f"{name}: caption_th.cards must be a list of exactly {CARDS}")
    lines = [("hook", th.get("hook"), "hook"), ("takeaway", th.get("takeaway"), "takeaway")]
    for i, c in enumerate(cards, 1):
        c = c if isinstance(c, dict) else {}
        lines += [(f"card {i} head", c.get("head"), "card_head"), (f"card {i} text", c.get("text"), "card_text")]
    for where, value, kind in lines:
        texts.append(_text(out, f"{name} caption_th {where}", value, LIMITS[kind]))
    if not THAI_RE.search(str(th.get("hook", ""))):   # it is also the YouTube title
        out.append(f"{name}: caption_th hook must be Thai")
    return out


def problems(spec: dict, name: str, root: Path = OUT, rendered: bool = True) -> list[str]:
    """What breaks the rules. `rendered` also holds an existing clip.mp4 to the length limit; render and fit make a new one."""
    out: list[str] = []
    if (done := repeated(spec)):
        out.append(f"{name}: this story was already clipped in {done}; every clip tells a new story")
    texts = [_text(out, f"{name} hook", spec.get("hook"), LIMITS["hook"]),
             _text(out, f"{name} takeaway", spec.get("takeaway"), LIMITS["takeaway"])]
    cards = spec.get("cards")
    if not isinstance(cards, list) or len(cards) != CARDS:
        out.append(f"{name}: cards must be a list of exactly {CARDS}")
        cards = []
    for i, c in enumerate(cards, 1):
        c = c if isinstance(c, dict) else {}
        texts.append(_text(out, f"{name} card {i} head", c.get("head"), LIMITS["card_head"]))
        texts.append(_text(out, f"{name} card {i} text", c.get("text"), LIMITS["card_text"]))
    beats = spec.get("beats")
    if not isinstance(beats, list) or not BEATS[0] <= len(beats) <= BEATS[1]:
        out.append(f"{name}: beats must be a list of {BEATS[0]} to {BEATS[1]} lines")
        beats = []
    texts += [_text(out, f"{name} beat {i}", b, LIMITS["beat"]) for i, b in enumerate(beats, 1)]
    say = spec.get("say")
    if say is not None:
        slots = {"hook", "close", *(f"card{i}" for i in range(CARDS)), *(f"beat{i}" for i in range(len(beats)))}
        if not isinstance(say, dict) or set(say) - slots:
            out.append(f"{name}: say keys must be among hook, card0-2, beat0-{len(beats) - 1}, close")
        else:
            texts += [_text(out, f"{name} say {k}", v, SAY_LIMIT) for k, v in say.items()]
    out += screen_problems(spec, name, texts)
    say_en = spec.get("say_en")
    if say_en is not None or spec.get("voice"):
        if not isinstance(say_en, dict) or set(say_en) != set(slot_keys({"beats": beats})):
            out.append(f"{name}: say_en needs one English line for each of hook, beat0-{len(beats) - 1}, card0-2 and close")
        else:
            texts += [_text(out, f"{name} say_en {k}", v, EN_LIMIT) for k, v in say_en.items()]
            out += [f"{name}: say_en {k} has Thai in it" for k, v in say_en.items() if THAI_RE.search(str(v))]
    if isinstance(spec.get("say"), dict) and spec.get("voice") != "lufeng":   # Long An Lu Feng reads names in Latin letters
        for key, line in spec["say"].items():   # the Thai voice must not meet an English word it cannot say in Thai
            left = thai_accent.unknown(str(line))
            if left:
                out.append(f"{name}: say {key} has English words the voice would read in English; add them to pipeline/say_th.json: {', '.join(left)}")
    bth, topics = spec.get("beats_th"), spec.get("topics") if isinstance(spec.get("topics"), list) else []
    if not isinstance(bth, list) or len(bth) != len(beats):
        out.append(f"{name}: beats_th needs one Thai line for each of the {len(beats)} beats")
    else:
        texts += [_text(out, f"{name} beats_th {i}", b, LIMITS["beat"]) for i, b in enumerate(bth, 1)]
        out += [f"{name}: beats_th {i} must be Thai" for i, b in enumerate(bth, 1) if not THAI_RE.search(str(b))]
    for tp in topics:
        if isinstance(tp, dict) and not THAI_RE.search(str(tp.get("label_th", ""))):
            out.append(f"{name}: topic {tp.get('label')!r} needs label_th in Thai ({LIMITS['topic']} characters at most)")
        elif isinstance(tp, dict):
            texts.append(_text(out, f"{name} topic label_th", tp.get("label_th"), LIMITS["topic"]))
    say_zh = spec.get("say_zh")
    if say_zh is not None or spec.get("voice"):
        if not isinstance(say_zh, dict) or set(say_zh) != set(slot_keys({"beats": beats})):
            out.append(f"{name}: say_zh needs one Mandarin line for each of hook, beat0-{len(beats) - 1}, card0-2 and close")
        else:
            texts += [_text(out, f"{name} say_zh {k}", v, ZH_LIMIT) for k, v in say_zh.items()]
            out += [f"{name}: say_zh {k} has Thai in it" for k, v in say_zh.items() if THAI_RE.search(str(v))]
            out += [f"{name}: say_zh {k} has no Chinese in it" for k, v in say_zh.items() if not CJK_RE.search(str(v))]
    story = spec.get("story") or {}
    # A #figure# beat shows the figure big. The figure must be in the brief, so it can't be invented.
    facts = story.get("facts") or []
    for i, f in enumerate(facts, 1):
        if not (isinstance(f, dict) and str(f.get("text", "")).strip() and str(f.get("url", "")).startswith("https://")):
            out.append(f"{name} fact {i}: needs text and the https page it was read on")
    said = " ".join([str(story.get(k, "")) for k in ("title_th", "summary_th", "title_en")]
                    + [str(f.get("text", "")) for f in facts if isinstance(f, dict)]).replace(",", "")
    for i, b in enumerate(beats, 1):
        for fig in re.findall(r"#(.+?)#", b if isinstance(b, str) else ""):
            digits = re.findall(r"\d+(?:\.\d+)?", fig.replace(",", ""))
            if not digits:
                out.append(f"{name} beat {i}: #{fig}# has no number in it")
            elif not all(re.search(rf"(?<![\d.]){re.escape(d)}(?!\.?\d)", said) for d in digits):
                out.append(f"{name} beat {i}: #{fig}# is not a figure from the story title, summary or facts")
    out += graphic_problems(spec, name, said)
    out += motion_kit.cast_problems(spec, name)
    out += motion_kit.lone_problems(spec, name)
    out += motion_kit.scene_problems(spec, name, said)
    out += motion_kit.effect_problems(spec, name, said)
    out += effect_cue_problems(spec, name)
    out += character_problems(spec, name, said, root)
    out += drawn_problems(spec, name)
    out += lesson_problems(spec, name)
    texts += [str(t.get("label", "")) for t in spec.get("topics") or [] if isinstance(t, dict)]
    if not str(story.get("url", "")).startswith("https://"):
        out.append(f"{name}: story.url must be the https link of the brief item")
    texts.append(str(story.get("title_th", "")))
    if find_words(BLOCKED_RE, *texts):
        out.append(f"{name}: mentions a topic kept off the site ({', '.join(find_words(BLOCKED_RE, *texts))})")
    if find_words(MONEY_RE, *texts):
        out.append(f"{name}: talks about money ({', '.join(find_words(MONEY_RE, *texts))}); clips carry no investment warning, pick another story")
    video = root / str(spec.get("id")) / "clip.mp4"
    if rendered and video.is_file() and seconds_of(video) > MAX_SECONDS:
        out.append(f"{name}: clip.mp4 runs {seconds_of(video):.1f} s, the most is {MAX_SECONDS} s; cut beats and render again")

    images = spec.get("images")
    if not isinstance(images, list):
        return out + [f"{name}: images must be a list"]
    if len(stills(spec)) < MIN_IMAGES:
        out.append(f"{name}: has {len(stills(spec))} images, needs at least {MIN_IMAGES}; "
                   "add more pictures from the news pages or Commons (add-image), or cuts from the official "
                   "YouTube channels (add-youtube)")
    for i, im in enumerate(images, 1):
        where = f"{name} image {i}"
        kind = KINDS.get(im.get("kind"))
        if not kind:
            out.append(f"{where}: kind must be one of {', '.join(KINDS)}")
            continue
        if im.get("label") != kind["label"]:
            out.append(f"{where}: label must be exactly {kind['label']!r} for {im['kind']}")
        if im["kind"] == "social" and not spec.get("media_exception"):
            out.append(f"{where}: a social post needs the owner's decision in spec.media_exception")
        if str(im.get("file", "")).endswith(VIDEO_EXT) and not im.get("review_frames"):
            out.append(f"{where}: a video needs review_frames")
        if im["kind"] == "youtube":
            if im.get("license") not in (YT_CC[0], YT_STANDARD):
                out.append(f"{where}: a YouTube cut must be CC BY 3.0 or the recorded standard-licence decision")
        elif kind["license"] is None:
            if not OPEN_LICENSE_RE.match(str(im.get("license", ""))):
                out.append(f"{where}: license {im.get('license')!r} is not CC0, public domain, CC BY or CC BY-SA")
        elif im.get("license") != kind["license"]:
            out.append(f"{where}: license must be exactly {kind['license']!r} for {im['kind']}")
        if not str(im.get("credit", "")).strip():
            out.append(f"{where}: credit is missing")
        for field in kind["needs"]:
            if not im.get(field):
                out.append(f"{where}: {im['kind']} needs {field}")
        if "source_page" in kind["needs"] and im.get("source_page") and not str(im["source_page"]).startswith("https://"):
            out.append(f"{where}: source_page must be an https link")
        if im["kind"] == "gemini_video" and not NOT_REAL_RE.search(str(im.get("prompt", ""))):
            out.append(f"{where}: the video prompt must ask for something abstract, not photorealistic")
        for f in [im.get("file")] + list(im.get("review_frames") or []):
            if not (root / str(spec.get("id")) / str(f)).is_file():
                out.append(f"{where}: file {f} is missing")
    return out


def gemini_prompts(spec: dict) -> list[str]:
    """One prompt per missing image, each about a different line of the story, never about a person."""
    missing = MIN_IMAGES - len(stills(spec))
    beats = [b.replace("*", "").replace("#", "") for b in spec.get("beats", [])] or [spec["story"]["title_th"]]
    asked = {im.get("prompt") for im in spec.get("images", [])}
    out = []
    for i in range(len(beats) * 2):
        if len(out) >= missing:
            break
        prompt = GEMINI_PROMPT.format(topic=beats[(len(beats) - 1 - i) % len(beats)])
        if prompt not in asked and prompt not in out:
            out.append(prompt)
    return out


def caption(spec: dict) -> str:
    """The post caption, in Thai from caption_th. It carries no references and no line pointing to them (owner, 2026-12-14)."""
    th = spec["caption_th"]
    lines = [th["hook"].replace("*", ""), ""]
    lines += [f"• {c['head']}: {c['text']}".replace("*", "") for c in th["cards"]]
    lines += ["", th["takeaway"].replace("*", "")]
    if spec.get("caption_note"):
        lines.append("")
        lines.append(f"หมายเหตุ: {spec['caption_note']['text']}")
    if characters(spec) or motion_kit.shows_drawing(spec) or any(im["kind"] in ("gemini", "gemini_video", "infographic") for im in spec["images"]):
        lines.append("ภาพและวิดีโอที่มีป้าย \"Made with AI\" ไม่ใช่ภาพเหตุการณ์จริง")
    lines += ["", spec.get("hashtags") or HASHTAGS]
    return "\n".join(lines) + "\n"


def first_comment(spec: dict) -> str:
    """References for the first comment: one link per line, plus author and licence where a licence asks for credit."""
    lines = ["ที่มา"]
    note = [spec["caption_note"]["source_page"]] if spec.get("caption_note") else []
    for u in dict.fromkeys([spec["story"]["url"]] + spec["story"].get("pages", [])
                           + [f["url"] for f in spec["story"].get("facts", [])] + note + [im["source_page"] for im in spec["images"] if im.get("source_page")]):
        im = next((i for i in spec["images"] if i.get("source_page") == u
                   and (i["kind"] == "commons" or (i["kind"] == "youtube" and i["license"] == YT_CC[0]))), None)
        credit = f" ({im['author']}, {im['license']})" if im else ""
        lines.append(f"- {u}{credit}")
    return "\n".join(lines) + "\n"


def render(spec: dict) -> Path:
    from playwright.sync_api import sync_playwright

    folder = OUT / spec["id"]
    page_file = folder / "_clip.html"
    page_file.write_text(TEMPLATE.read_text(encoding="utf-8"), encoding="utf-8")
    lines = speak(spec, folder) if spec.get("voice") else []
    t = timing(spec, {k: d for k, _, d in lines}, word_times(spec, lines))
    require_length(spec["id"], t)
    frames = round(scene_seconds(t) * FPS)
    try:
        with tempfile.TemporaryDirectory() as tmp, sync_playwright() as p:
            browser = p.chromium.launch()
            page = browser.new_page(viewport={"width": 720, "height": 1280})
            # A landscape source is shown whole (owner's rule), so the template needs to know which ones are.
            wide = [{**im, "wide": is_landscape(OUT / spec["id"] / im["file"])} for im in spec["images"]]
            page.add_init_script("window.CLIP=" + json.dumps({**template_spec(spec, t), "images": wide}, ensure_ascii=False))
            page.goto(page_file.as_uri())
            page.wait_for_load_state("networkidle")
            page.evaluate("document.fonts.ready")
            for n in range(frames):
                page.evaluate(f"render({n / FPS})")   # returns a promise while a video seeks; evaluate waits
                page.screenshot(path=str(Path(tmp) / f"{n:04d}.png"))
            browser.close()
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS),
                            "-i", str(Path(tmp) / "%04d.png"), "-vf", "scale=1080:1920:flags=lanczos",
                            "-c:v", "libx264", "-pix_fmt", "yuv420p", "-movflags", "+faststart",
                            str(folder / ("silent.mp4" if lines else "clip.mp4"))], check=True)
        if lines:   # each line starts at its slot, with the sound effects under it
            starts = voice_starts(spec, t)
            mix_audio(folder / "silent.mp4", [(f, starts[k]) for k, f, _ in lines], sound_effects(spec, t),
                      scene_seconds(t), folder / "clip.mp4")
            (folder / "silent.mp4").unlink()
    finally:
        page_file.unlink(missing_ok=True)
    write_json(folder / "sources.json", {"story": spec["story"], "from": spec["from"], "images": spec["images"]})
    (folder / "caption.txt").write_text(caption(spec), encoding="utf-8")
    (folder / "comment.txt").write_text(first_comment(spec), encoding="utf-8")
    # The cover shows the first picture, not the proof page that replaces it.
    proof = any(im.get("on") == "proof" for im in spec["images"])
    write_cover(folder, PROOF_AT - 0.1 if proof else t["hook"] - 0.5)
    if lines and spec.get("say_en"):   # last, so a dropped connection costs only this file; `english` makes it again
        english_track(spec, folder, t)
    if lines and spec.get("say_zh"):
        mandarin_track(spec, folder, t)
    return folder / "clip.mp4"


def write_cover(folder: Path, at: float) -> None:
    """The post cover is a hook frame: picture and headline, inside IG's 3:4 grid crop."""
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{max(0.0, at):.2f}",
                    "-i", str(folder / "clip.mp4"), "-frames:v", "1", "-q:v", "2", str(folder / "cover.jpg")], check=True)


def main(argv: list[str]) -> int:
    if argv[:1] == ["prompts"]:
        spec_path = SPECS / f"{argv[1]}.json"
        spec = read_json(spec_path)
        spec["image_prompts"] = gemini_prompts(spec)
        write_json(spec_path, spec)
        print(f"{len(spec['images'])} images, {len(spec['image_prompts'])} more needed. Draw each in the Gemini app:")
        for i, prompt in enumerate(spec["image_prompts"], 1):
            print(f"\n{i}. {prompt}")
        return 0
    if argv[:1] == ["add-youtube"]:
        ap = argparse.ArgumentParser(prog="make_clip.py add-youtube")
        ap.add_argument("clip_id")
        ap.add_argument("url")
        ap.add_argument("--start", type=float, required=True)
        ap.add_argument("--end", type=float, required=True)
        ap.add_argument("--about", required=True, help="what the footage shows")
        a = ap.parse_args(argv[1:])
        print(add_youtube(a.clip_id, a.url, a.start, a.end, a.about))
        return 0
    if argv[:1] == ["add-proof"]:
        ap = argparse.ArgumentParser(prog="make_clip.py add-proof")
        ap.add_argument("clip_id")
        ap.add_argument("url", help="a page in the story's url, pages or facts")
        a = ap.parse_args(argv[1:])
        print(add_proof(a.clip_id, a.url))
        return 0
    if argv[:1] == ["characters"]:
        ap = argparse.ArgumentParser(prog="make_clip.py characters")
        ap.add_argument("clip_id", nargs="?", help="leave out to list the library")
        a = ap.parse_args(argv[1:])
        if a.clip_id:
            print(*add_characters(a.clip_id), sep="\n")
        else:
            for person in sorted(p for p in CHARACTERS.glob("*") if any(p.glob("p01_*.png"))):   # the kit's folders hold no people
                print(f"{person.name.replace('_', ' ')}: {', '.join(f.stem for f in sorted(person.glob('*.png')) if f.stem[0] != 'e')}")
        return 0
    if argv[:1] == ["outliers"]:
        ap = argparse.ArgumentParser(prog="make_clip.py outliers")
        ap.add_argument("channels", nargs="*", default=list(YT_CHANNELS), help="@handle, channel id or link; default YT_CHANNELS")
        ap.add_argument("--tab", choices=("videos", "shorts"), default="videos")
        ap.add_argument("--min", type=float, default=2.0, help="times the channel's own median")
        ap.add_argument("--match", default="", help="regular expression the title must match, after the median is taken")
        a = ap.parse_args(argv[1:])
        rows = []
        for c in a.channels:
            videos = channel_videos(c, a.tab, 30)
            if sum(1 for v in videos if v.get("view_count")) < 4:
                print(f"skipped {YT_CHANNELS.get(c, c)}: fewer than 4 videos with a view count", file=sys.stderr)
            rows += [(x, YT_CHANNELS.get(c, c), v) for x, v in outliers(videos, a.min) if re.search(a.match, v.get("title") or "", re.I)]
        for x, c, v in sorted(rows, key=lambda r: -r[0]):
            print(f"{x:5.1f}x  {v['view_count']:>11,}  {c}  {v.get('title')}  https://www.youtube.com/watch?v={v['id']}")
        return 0
    if argv[:1] == ["add-x"]:
        ap = argparse.ArgumentParser(prog="make_clip.py add-x")
        ap.add_argument("clip_id")
        ap.add_argument("url", help="https://x.com/<name>/status/<id>")
        ap.add_argument("--n", type=int, default=1, help="which picture of the post")
        ap.add_argument("--start", type=float)
        ap.add_argument("--end", type=float)
        ap.add_argument("--about", required=True, help="what the picture shows")
        a = ap.parse_args(argv[1:])
        print(add_x(a.clip_id, a.url, a.n, a.start, a.end, a.about))
        return 0
    if argv[:1] in (["add-infographic"], ["add-video"], ["commons"]):
        ap = argparse.ArgumentParser(prog=f"make_clip.py {argv[0]}")
        ap.add_argument("clip_id")
        ap.add_argument("source", help="the file, or for commons the File: title")
        ap.add_argument("--about", default="", help="add-infographic: the fact the diagram shows")
        ap.add_argument("--prompt", default="", help="add-video: what you asked Gemini for")
        a = ap.parse_args(argv[1:])
        if argv[0] == "commons":
            print(add_commons(a.clip_id, a.source))
        elif argv[0] == "add-video":
            print(add_video(a.clip_id, Path(a.source), a.prompt))
        else:
            print(add_infographic(a.clip_id, Path(a.source), a.about))
        return 0
    if argv[:1] == ["add-image"]:
        ap = argparse.ArgumentParser(prog="make_clip.py add-image")
        ap.add_argument("clip_id")
        ap.add_argument("image", type=Path)
        ap.add_argument("--prompt", required=True, help="what you asked Gemini to draw")
        a = ap.parse_args(argv[1:])
        print(add_image(a.clip_id, a.image, a.prompt))
        return 0
    if argv[:1] in (["script"], ["voice"]):
        ap = argparse.ArgumentParser(prog=f"make_clip.py {argv[0]}")
        ap.add_argument("clip_id")
        if argv[0] == "voice":
            ap.add_argument("reading", type=Path, help="the mp3 /qwen-voice made")
        ap.add_argument("--only", nargs="+", help="some lines, such as beat3 close, after a change")
        a = ap.parse_args(argv[1:])
        spec = read_json(SPECS / f"{a.clip_id}.json")
        if spec.get("voice") != "lufeng":
            raise SystemExit(f"{a.clip_id}: its voice is not lufeng")
        if argv[0] == "voice":
            take_reading(spec, a.reading, a.only)
        else:
            print(reading.sheet(script_lines(spec, a.only), feels(spec)))
        return 0
    ap = argparse.ArgumentParser()
    ap.add_argument("command", choices=("stories", "draft", "check", "render", "english", "mandarin", "fit"))
    ap.add_argument("files", nargs="*", type=Path)
    ap.add_argument("--url", help="draft: the dashboard article to clip, from `stories`")
    ap.add_argument("--also", action="append", default=[], help="another outlet's page on the same story, for its image")
    a = ap.parse_args(argv)
    if a.command == "stories":
        for n, art in enumerate(stories(), 1):
            print(f"{n:2}. [{art.get('coverage', 1)} outlets] {art['title']} ({art['source']})\n    {art['url']}")
        print(f"Pick {CLIPS_PER_DAY}; stories already clipped are left out.")
        return 0
    if a.command == "draft":
        if not a.url:
            ap.error("draft needs --url, one article from `make_clip.py stories`")
        load_dotenv()
        print(draft(a.url, a.also))
        return 0
    if a.command in ("english", "mandarin"):   # clip ids, or spec files
        if not a.files:
            ap.error("english needs at least one clip id")
        a.files = [p if p.suffix == ".json" else SPECS / f"{p}.json" for p in a.files]
    paths = a.files or sorted(SPECS.glob("*.json"))
    specs = {p: read_json(p) for p in paths}   # every file must at least load
    old = [p for p, s in specs.items() if frozen(s)]
    if old and a.command != "check":
        raise SystemExit(f"{', '.join(map(str, old))}: made before {CURRENT_FROM}, published and frozen; "
                         f"{a.command} works only on clips from {CURRENT_FROM} on")
    found = []
    for p, s in specs.items():
        if not frozen(s):
            found += problems(s, str(p), rendered=a.command not in ("render", "fit"))
    for msg in found:
        print(f"::error::{msg}")
    if found:
        return 1
    if a.command == "render":
        for p in paths:
            print(render(specs[p]))
    elif a.command == "fit":
        for p in paths:
            rows = fit_table(specs[p])
            print(json.dumps(rows, ensure_ascii=False, indent=1))
            warning = fit_warning(specs[p]["id"], rows)
            if warning:
                print(warning, file=sys.stderr)
    elif a.command in ("english", "mandarin"):
        lang = "en" if a.command == "english" else "zh"
        for p in paths:
            spec = specs[p]
            if not spec.get(TRACKS[lang][0]):
                raise SystemExit(f"{spec['id']}: has no {TRACKS[lang][0]}")
            folder = OUT / spec["id"]
            print(dub_track(spec, folder, timing(spec, {k: d for k, _, d in speak(spec, folder)}), lang))
    else:
        print(f"OK: {len(paths) - len(old)} clip file(s) pass")
        if old:
            print(f"{len(old)} published clip(s) before {CURRENT_FROM} are frozen: loaded, not checked")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
