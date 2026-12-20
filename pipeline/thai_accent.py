"""The Thai voice says English names and figures the way a Thai speaker does (owner, 2026-12-18).

`accent(text)` returns the line with every digit run spelled out in Thai, every glossary word (pipeline/say_th.json)
and every acronym (spelled by letter) in Thai letters. `unknown(text)` lists the English words it could not turn
into Thai, which `check` reports so they can be added to the glossary. The subtitles keep the original spelling.
"""
import json
import re
from pathlib import Path

GLOSSARY = {k: v for k, v in json.loads((Path(__file__).with_name("say_th.json")).read_text(encoding="utf-8")).items()
            if not k.startswith("_")}
LETTERS = dict(zip("ABCDEFGHIJKLMNOPQRSTUVWXYZ", "เอ บี ซี ดี อี เอฟ จี เอช ไอ เจ เค แอล เอ็ม เอ็น โอ พี คิว อาร์ เอส ที ยู วี ดับเบิลยู เอ็กซ์ วาย แซด".split()))
DIGITS = "ศูนย์ หนึ่ง สอง สาม สี่ ห้า หก เจ็ด แปด เก้า".split()
PLACES = ["", "สิบ", "ร้อย", "พัน", "หมื่น", "แสน"]
TOKEN = re.compile(r"[A-Za-z0-9]+(?:[.\-'][A-Za-z0-9]+)*")


def _below_million(n: int) -> str:
    out = ""
    digits = str(n)
    for i, ch in enumerate(digits):
        d, place = int(ch), len(digits) - i - 1
        if d == 0:
            continue
        if place == 1:
            out += ("" if d == 1 else "ยี่" if d == 2 else DIGITS[d]) + "สิบ"
        elif place == 0:
            out += "เอ็ด" if d == 1 and n > 10 else DIGITS[d]
        else:
            out += DIGITS[d] + PLACES[place]
    return out


def number(n: int) -> str:
    """A whole number in Thai words: 422 is สี่ร้อยยี่สิบสอง, 2026 is สองพันยี่สิบหก."""
    if n == 0:
        return DIGITS[0]
    out, groups = "", []
    while n:
        groups.append(n % 1_000_000)
        n //= 1_000_000
    for i, g in enumerate(reversed(groups)):
        if g:
            out += _below_million(g) + "ล้าน" * (len(groups) - 1 - i)
    return out


def _num_token(t: str) -> str:
    whole, _, frac = t.partition(".")
    return number(int(whole)) + (("จุด" + "".join(DIGITS[int(c)] for c in frac)) if frac else "")


def _word(w: str) -> str | None:
    if w.isdigit() or re.fullmatch(r"\d+\.\d+", w):
        return _num_token(w)
    if w.lower() in GLOSSARY:
        return GLOSSARY[w.lower()]
    if w.isalpha() and w.isupper() and len(w) <= 5:
        return "".join(LETTERS[c] for c in w)
    if w.isalpha() and len(w) == 1:
        return LETTERS[w.upper()]
    parts = re.findall(r"[A-Za-z]+|\d+(?:\.\d+)?", w)
    if len(parts) > 1 and "".join(parts) == w:
        spoken = [_word(p) for p in parts]
        return "".join(spoken) if all(spoken) else None
    return None


def _token(tok: str) -> tuple[str, bool]:
    words = [_word(w) for w in re.split(r"[-']", tok) if w]
    return " ".join(x or "" for x in words), all(words)


def accent(text: str) -> str:
    def swap(m: re.Match) -> str:
        said, ok = _token(m.group())
        return said if ok else m.group()
    text = TOKEN.sub(swap, text)
    text = re.sub(r"(\d)\s*%", r"\1 เปอร์เซ็นต์", text).replace("%", "เปอร์เซ็นต์")
    return " ".join(text.split())


def unknown(text: str) -> list[str]:
    """English words still in the line after `accent`, so the voice would say them in English."""
    return sorted(set(re.findall(r"[A-Za-z]+", accent(text))))
