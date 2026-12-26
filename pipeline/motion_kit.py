"""The motion kit's fields, checks and sounds. pipeline/kit.js draws its graphics, pipeline/scenes.js its places and
pipeline/effects.js its effects; make_clip.py adds them to its own. What each one is for: docs/clip-style.md.

    python pipeline/motion_kit.py            bring the owner's pictures in again after one changed in the library

The pictures in pipeline/kit/ are the owner's, made with Gemini in the drawn people's style: scene_ a place, fg_ what stands in
front of one, prop_ a thing, fx_ an effect. A new one needs no list here: its file name is its name in a spec."""

from __future__ import annotations

import os
import re
import subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).parent
KIT_JS, SCENES_JS, EFFECTS_JS = HERE / "kit.js", HERE / "scenes.js", HERE / "effects.js"
PICTURES = HERE / "kit"
LIBRARY = Path(os.environ.get("CHARACTER_LIBRARY", "D:/ai-2d-clips/alpha"))   # the drawn people's folder; the kit is beside them

# As in make_clip.GRAPHICS: the fields each kind needs, and how long its words may be.
GRAPHICS = {"bars": (("rows",), 16), "share": (("value", "label"), 26), "stages": (("stages",), 16), "map": (("places",), 16),
            "date": (("dates",), 22), "guard": (("by", "what"), 24), "switch": (("label", "to"), 24), "claim": (("who", "says", "level"), 34),
            "prop": (("prop", "label"), 24)}
CUED = {"prop": "items", "bars": "rows", "stages": "stages", "map": "places", "date": "dates", "switch": "items"}
COUNTS = {"rows": (2, 4), "stages": (2, 4), "places": (1, 4), "dates": (1, 3)}
STATES = ("done", "now", "next", "stopped")
LEVELS = ("alleged", "claimed", "reported", "confirmed")
DRAWN_ICONS = ("flow", "guard")   # the kinds whose icons are large enough for a drawn prop
MAX_SCENES = 3               # a drawn place never pushes the story's real pictures aside
SCENE_TEXT = 14              # letters that fit the screen of the places in TAKES_TEXT
PROP_TEXT = 10               # letters that fit a price tag or a phone
MAX_EFFECTS = 3
# Seconds into its beat when an effect starts, its sound, and how many letters it holds. The marks point at something, so the
# spec places them; the papers carry words.
EFFECTS = {"impact": (0.35, "impact-light-firm", 0), "puff": (0.35, "appear-poof", 0), "spark": (0.35, "digital-glitch-subtle", 0),
           "confetti": (0.35, "celebration-popper", 0), "crack": (0.35, "impact-light-firm", 0), "alarm": (0.35, "notification-attention-soft", 0),
           "focus": (0.3, None, 0), "speed": (0.0, "whoosh-fast-soft", 0),
           "circle": (0.8, "writing-marker-draw", 0), "arrow": (0.8, "writing-marker-draw", 0), "cross": (0.8, "writing-marker-draw", 0),
           "underline": (0.8, "writing-marker-draw", 0),
           "note": (0.5, "foley-paper-touch", 40), "card": (0.5, "foley-paper-touch", 12), "sticky": (0.5, "foley-paper-touch", 28)}
MARKS = ("circle", "arrow", "cross", "underline")
AFTER_BAND = 1.0             # a new topic's band covers the picture until 0.95 s
# A picture of one country's things is only for a story that names the country.
NAMED = {"flag_us": r"\bUS\b|U\.S\.|United States|America|สหรัฐ|อเมริกา", "flag_china": r"China|Chinese|Beijing|จีน", "flag_eu": r"\bEU\b|Europe|ยุโรป",
         "capitol": r"\bUS\b|U\.S\.|United States|America|Congress|Senat|Washington|White House|สหรัฐ|อเมริกา|คองเกรส"}
# A share the story gives in words. The picture may count it out.
SPELLED = {"1 in 2": "half", "1 in 3": "third", "2 in 3": "two-thirds|two thirds", "1 in 4": "quarter", "3 in 4": "three-quarters|three quarters",
           "1 in 5": "one-fifth|a fifth|one fifth", "1 in 10": "a tenth|one-tenth|one tenth"}


def names(js: Path, start: str, pattern: str) -> set[str]:
    """The names a drawing file defines, so the check and the drawing can't drift apart."""
    text = js.read_text(encoding="utf-8")
    return set(re.findall(pattern, text[text.index(start):text.index("\n}", text.index(start))]))


ICONS = names(HERE / "graphics.js", "const ICONS = {", r'(\w+): "M') | names(KIT_JS, "Object.assign(ICONS, {", r'(\w+): "M')
PLACES = names(KIT_JS, "const PLACES = {", r'"([^"]+)": \[')
SCENES = {f.stem[6:] for f in PICTURES.glob("scene_*.webp")}
PROPS = {f.stem[5:] for f in PICTURES.glob("prop_*.webp")} - {"gavel_block", "calendar_page"}   # those two belong to the gavel and the calendar
TAKES_TEXT = names(SCENES_JS, "const SCREENS = {", r"\n  (\w+): ")      # places with a screen
FACES = names(KIT_JS, "const FACES = {", r"\n  (\w+): ")                # props with a blank face


def amount(text: str) -> float | None:
    """"$67.50" is 67.5 and "8.8M" is 8,800,000: the length of a bar. kit.js reads figures the same way."""
    m = re.search(r"(\d+(?:\.\d+)?)\s*(k|m|b|t|thousand|million|billion|trillion)?\b", str(text).replace(",", ""), re.I)
    return float(m[1]) * {"k": 1e3, "m": 1e6, "b": 1e9, "t": 1e12}.get((m[2] or " ")[0].lower(), 1) if m else None


def unit(text: str) -> str:
    """What is left of a figure without its number: bars may only compare like with like."""
    return re.sub(r"(\d+(?:\.\d+)?)\s*(k|m|b|t|thousand|million|billion|trillion)?\b|[~+<>≈\s]", "", str(text).replace(",", ""), flags=re.I).lower()


def spelled(text: str, said: str) -> bool:
    words = SPELLED.get(str(text).strip())
    return bool(words and re.search(rf"\b(?:{words})\b", said, re.I))


def parts(g: dict) -> list:
    """The words inside a graphic's lists, for the checks on length and figures."""
    found = [p for key in COUNTS for p in (g.get(key) if isinstance(g.get(key), list) else [])]
    return [p if isinstance(p, str) else {k: v for k, v in p.items() if k != "state"} for p in found if isinstance(p, (str, dict))]


def unnamed(picture: str, said: str) -> list[str]:
    return [f"{picture} shows one country, and the story never names it"] if picture in NAMED and not re.search(NAMED[picture], said) else []


def problems(g: dict, where: str, said: str = "") -> list[str]:
    """What is wrong with one graphic, any kind: icons that don't exist, and the kit's own fields."""
    kind, out = g.get("type"), []
    icons = [n.get("icon") for n in g.get("nodes") or [] if isinstance(n, dict)] + [g[k] for k in ("icon_a", "icon_b") if k in g]
    drawn = [i for i in icons if str(i).startswith("prop_") and i[5:] in PROPS]
    out += [f"{where}: there is no icon {i!r}; use one of {', '.join(sorted(ICONS))}, or prop_ and a prop's name" for i in icons if i not in ICONS and i not in drawn]
    if drawn and (kind not in DRAWN_ICONS or len(drawn) < len(icons)):
        out.append(f"{where}: drawn icons are for {' and '.join(DRAWN_ICONS)}, and all of its icons are drawn or none")
    out += [f"{where}: {w}" for i in drawn for w in unnamed(i[5:], said)]
    if kind not in GRAPHICS:
        return out
    listed = {"bars": "rows", "stages": "stages", "map": "places", "date": "dates"}.get(kind)
    if listed:
        items, (least, most) = g.get(listed), COUNTS[listed]
        if not isinstance(items, list) or not least <= len(items) <= most:
            return out + [f"{where}: {kind} needs {least} to {most} {listed}"]
        need = {"bars": ("label", "value"), "stages": ("label", "state"), "date": ("top", "big")}.get(kind, ())
        if need and not all(isinstance(i, dict) and all(isinstance(i.get(f), str) and i[f].strip() for f in need) for i in items):
            return out + [f"{where}: each of the {listed} needs {' and '.join(need)}, in quotation marks"]
    if kind == "bars":
        if any(not amount(r["value"]) for r in g["rows"]):
            out.append(f"{where}: every bar needs a figure above zero")
        elif len({unit(r["value"]) for r in g["rows"]}) > 1:
            out.append(f"{where}: bars must share one unit, not {', '.join(r['value'] for r in g['rows'])}")
    elif kind == "share":
        of = re.fullmatch(r"(\d+) in (\d+)", str(g.get("value", "")))
        if of and not 0 < int(of[1]) <= int(of[2]) <= 10:
            out.append(f"{where}: {g['value']!r} must be a part of 10 people at most")
        elif not of and not ("%" in str(g.get("value", "")) and 0 < (amount(g["value"]) or 0) <= 100):
            out.append(f"{where}: value must be like '1 in 5' or '74%'")
    elif kind == "stages":
        out += [f"{where}: state {s['state']!r} must be one of {', '.join(STATES)}" for s in g["stages"] if s["state"] not in STATES]
    elif kind == "map":
        out += [f"{where}: {p!r} is not on the map; add it to PLACES in kit.js" for p in g["places"] if p not in PLACES]
    elif kind == "date":
        out += [f"{where}: {d[f]!r} is over 7 characters" for d in g["dates"] for f in ("top", "big") if len(str(d[f])) > 7]
    elif kind == "switch":
        if g.get("to") not in ("on", "off"):
            out.append(f"{where}: to must be 'on' or 'off'")
        if len(g.get("items") or []) > 3:
            out.append(f"{where}: a switch takes 3 items at most")
    elif kind == "prop":
        prop, text = g.get("prop"), str(g.get("text", ""))
        if prop not in PROPS:
            out.append(f"{where}: there is no prop {prop!r}; use one of {', '.join(sorted(PROPS))}")
        out += [f"{where}: {w}" for w in unnamed(prop, said)]
        if text and prop not in FACES:
            out.append(f"{where}: only {', '.join(sorted(FACES))} have a blank face for text")
        if len(text) > PROP_TEXT:
            out.append(f"{where}: text {text!r} is over {PROP_TEXT} characters")
        if not isinstance(g.get("items", []), list) or len(g.get("items", [])) > 3:
            out.append(f"{where}: items is a list of up to 3 lines")
    elif kind == "claim" and g.get("level") not in LEVELS:
        out.append(f"{where}: level must be one of {', '.join(LEVELS)}")
    return out


def scene_problems(spec: dict, name: str, said: str) -> list[str]:
    """`scenes` puts a drawn place in a beat's picture box: {"beat2": "courtroom"} or {"beat2": {"name": "stage", "text": "V7"}}."""
    scenes, beats, out = spec.get("scenes") or {}, len(spec.get("beats") or []), []
    if not isinstance(scenes, dict):
        return [f"{name}: scenes must be an object keyed beat0, beat1 and so on"]
    if scenes and spec.get("tone") == "gentle":
        out.append(f"{name}: a gentle clip shows no drawn place")
    if len(scenes) > MAX_SCENES:
        out.append(f"{name}: {len(scenes)} drawn places, the most is {MAX_SCENES}; the story's own pictures come first")
    for slot, s in scenes.items():
        where, s = f"{name} scene {slot}", {"name": s} if isinstance(s, str) else s if isinstance(s, dict) else {}
        text = str(s.get("text", ""))
        if slot not in {f"beat{i}" for i in range(beats)}:
            out.append(f"{where}: there is no such beat")
        if s.get("name") not in SCENES:
            out.append(f"{where}: name must be one of {', '.join(sorted(SCENES))}")
        out += [f"{where}: {w}" for w in unnamed(s.get("name"), said)]
        if any(isinstance(im, dict) and im.get("on") == slot for im in spec.get("images") or []):
            out.append(f"{where}: a picture is set on this beat too, and the scene would hide it")
        if text and s.get("name") not in TAKES_TEXT:
            out.append(f"{where}: only {', '.join(sorted(TAKES_TEXT))} show text")
        if len(text) > SCENE_TEXT:
            out.append(f"{where}: {text!r} is over {SCENE_TEXT} characters")
        out += [f"{where}: {w}" for w in invented(text, said)]
    return out


def invented(text: str, said: str) -> list[str]:
    return [f"{d} is not a figure from the story title, summary or facts" for d in re.findall(r"\d+(?:\.\d+)?", text.replace(",", ""))
            if not re.search(rf"(?<![\d.]){re.escape(d)}(?!\.?\d)", said)]


def effect_problems(spec: dict, name: str, said: str) -> list[str]:
    """`effects` plays one over a beat's picture: {"beat2": "spark"} or {"beat2": {"name": "circle", "x": 40, "y": 62, "size": 30}},
    in percent of the picture. A cue word is checked in make_clip.py, which knows the spoken line."""
    effects, beats, out = spec.get("effects") or {}, len(spec.get("beats") or []), []
    if not isinstance(effects, dict):
        return [f"{name}: effects must be an object keyed beat0, beat1 and so on"]
    if effects and (spec.get("tone") == "gentle" or spec.get("fx") is False):
        out.append(f"{name}: a gentle clip, or one with fx off, plays no effects")
    if len(effects) > MAX_EFFECTS:
        out.append(f"{name}: {len(effects)} effects, the most is {MAX_EFFECTS}")
    for slot, e in effects.items():
        where, e = f"{name} effect {slot}", {"name": e} if isinstance(e, str) else e if isinstance(e, dict) else {}
        kind, text = e.get("name"), e.get("text", "")
        if slot not in {f"beat{i}" for i in range(beats)}:
            out.append(f"{where}: there is no such beat")
        if kind not in EFFECTS:
            out.append(f"{where}: name must be one of {', '.join(EFFECTS)}")
            continue
        out += [f"{where}: {k} must be a number from {a} to {b}" for k, a, b in (("x", 0, 100), ("y", 0, 100), ("size", 10, 120), ("turn", -180, 180))
                if k in e and (isinstance(e[k], bool) or not isinstance(e[k], (int, float)) or not a <= e[k] <= b)]
        if kind in MARKS and not all(k in e for k in ("x", "y", "size")):
            out.append(f"{where}: {kind} points at something, so it needs x, y and size; look at the frame")
        most = EFFECTS[kind][2]
        if most and not (isinstance(text, str) and text.strip()):
            out.append(f"{where}: {kind} needs text")
        elif text and not most:
            out.append(f"{where}: {kind} shows no text")
        elif len(str(text)) > most:
            out.append(f"{where}: {text!r} is over {most} characters")
        out += [f"{where}: {w}" for w in invented(str(text), said)]
    return out


def shows_drawing(spec: dict) -> bool:
    """A drawn place or prop is on screen, so the clip and its caption say what "Made with AI" means."""
    return bool(spec.get("scenes")) or any(isinstance(g, dict) and (g.get("type") == "prop" or '"prop_' in str(g).replace("'", '"'))
                                           for g in (spec.get("graphics") or {}).values())


def sounds(g: dict) -> list[tuple[str, float]]:
    """The sound of each moving part, in seconds from the start of its beat. The times are those in kit.js."""
    kind, at = g.get("type"), lambda key, start, step: g.get("times") or [start + i * step for i in range(len(g.get(key) or []))]
    if kind == "bars":
        return [("pop-small-in", s) for s in at("rows", 0.2, 0.45)]
    if kind == "stages":
        return [("pop-small-in", s) for s in at("stages", 0.15, 0.5)]
    if kind == "map":
        return [("pop-small-in", s) for s in at("places", 0.5, 0.45)]
    if kind == "date":
        return [("props-page-turn", s) for s in at("dates", 0.1, 0.6)]
    if kind == "share":
        return [("pop-small-in", 0.85)]
    if kind == "guard":
        return [("mechanical-lock-light", 0.6) if g.get("held", True) else ("impact-light-firm", 1.2)]
    if kind == "switch":
        return [] if g.get("still") else [("click-toggle-medium", 0.85)]
    if kind == "prop":
        act, items = ACTS.get(g.get("prop"), ("pop-small-in", 0.2)), g.get("items") or []
        return [act] + [("pop-small-in", s) for s in g.get("times") or [ITEMS_FROM + i * 0.5 for i in range(len(items))]]
    return [("pop-small-in", 1.0)] if kind == "claim" else []


# The sound of what a prop does, and the second it does it; the rest just pop in. The times are those in kit.js.
ACTS = {"gavel": ("impact-light-firm", 0.75), "rubber_stamp": ("impact-light-firm", 0.55), "lock_open": ("mechanical-lock-light", 0.9),
        "lock_closed": ("mechanical-lock-light", 0.9), "shield_cracked": ("impact-light-firm", 0.9), "shield_whole": ("impact-light-firm", 0.9),
        "calendar": ("props-page-turn", 0.6), "hourglass": ("whoosh-fast-soft", 0.7), "car": ("whoosh-fast-soft", 0.2)}
ITEMS_FROM = 1.1


def bring_in(library: Path = LIBRARY, out: Path = PICTURES) -> list[Path]:
    """Every picture of the kit as a small WebP: about 3 MB in all, so they live in the repository and every clip shares them."""
    # The low pile was drawn larger and higher than the tall one; the focus lines stop 5% short of the edge.
    fixes = {"prop_coins_low": "crop=iw:760:0:0,scale=iw*0.835:-1,pad=1024:1024:(ow-iw)/2:273:color=black@0,", "fx_focus_a": "crop=iw*0.9:ih*0.9,", "fx_focus_b": "crop=iw*0.9:ih*0.9,"}
    jobs = [(f, "scene_" + re.sub(r"Kit_scenes_\d+_", "", f.stem), "scale=1360:-2") for f in (library.parent / "raw").glob("Kit_scenes_*.jpg") if "foreground" not in f.stem]
    jobs += [(f, f.stem, f"format=rgba,{fixes.get(f.stem, '')}scale={dict(prop=512, fg=1024).get(f.stem.split('_')[0], 640)}:-2")
             for f in (library / "Motion_Kit").glob("*.png")]
    out.mkdir(exist_ok=True)

    def make(job: tuple[Path, str, str]) -> Path:
        src, name, vf = job
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(src), "-vf", f"{vf}:flags=lanczos", "-c:v", "libwebp", "-quality", "86",
                        str(out / f"{name}.webp")], check=True)
        return out / f"{name}.webp"
    with ThreadPoolExecutor(4) as pool:
        return list(pool.map(make, jobs))


if __name__ == "__main__":
    made = bring_in()
    print(f"{len(made)} pictures in {PICTURES}, {sum(f.stat().st_size for f in made) / 1e6:.1f} MB")
