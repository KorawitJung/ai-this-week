"""The Thai voice since 2026-12-27 (owner): Long An Lu Feng, one reading of the whole script per clip.

The reading is made in chat with the owner's Qwen plan (/qwen-voice). The plan forbids calls from scripts, so nothing here calls
Qwen or knows a key: `sheet` gives the text to read, `split` cuts the finished file into one voice file per line and finds when
each word is said."""
import difflib
import hashlib
import json
import re
import subprocess
from pathlib import Path

import thai_accent

VOICE = "longanlufeng"
PER_SECOND = 10.8         # letters and spaces a second, from the 2026-12-27 reading; for `fit` before there is a reading
TAGS = {"excited", "amazed", "curious", "serious", "sad"}   # moods the voice takes that suit news
BY_MOOD = {"excited": "excited", "asking": "curious", "serious": "serious", "bright": "excited", "gentle": "serious"}

# Names this voice gets wrong in Latin letters (owner, 2026-12-27). Only the text it is given changes: `say`, the subtitles and the
# voice files' names keep the English spelling.
SAID_AS = {"anthropic": "แอนโทรปิก", "claude": "คล็อด"}


def out_loud(text: str) -> str:
    """Names stay in Latin letters, which this voice reads well; figures are spelled out in Thai, joined to the Thai around them."""
    text = re.sub(r"(?<=\d),(?=\d{3})", "", " ".join(text.split()))
    text = re.sub(r"(\d)\s*%", r"\1 เปอร์เซ็นต์", text)

    def swap(m: re.Match) -> str:
        return thai_accent.accent(m.group(2)) if re.fullmatch(r"\d+(\.\d+)?", m.group(2)) else m.group()
    return re.sub(rf"((?<=[\u0e00-\u0e7f]) )?({thai_accent.TOKEN.pattern})( (?=[\u0e00-\u0e7f]))?", swap, text)


def file_for(folder: Path, line: str) -> Path:
    """Named by the words alone, so a changed line has no file until it is read again."""
    return folder / "voice" / f"lf{hashlib.sha1((VOICE + ''.join(line.split())).encode()).hexdigest()[:12]}.mp3"


def sheet(lines: list[tuple[str, str]], feels: dict[str, str]) -> str:
    """What to give the voice: one line each, with its mood tag, and the names in SAID_AS spelled the Thai way."""
    names = re.compile(rf"(?<![A-Za-z0-9])({'|'.join(SAID_AS)})(?![A-Za-z0-9])", re.I)
    return "\n\n".join(f"[{feels[key]}] {names.sub(lambda m: SAID_AS[m.group().lower()], line)}" for key, line in lines)


def letter_times(script: str, heard: list) -> tuple[list[float], list[bool]]:
    """The second of every letter of the script, by lining it up with what was heard; and which letters were found."""
    ears = []
    for start, end, word in heard:
        # figures come back as digits, so they are spelled out before lining up
        word = "".join(thai_accent.accent(word).split()) if re.search(r"\d", word) else "".join(word.split())
        ears += [(c.lower(), start + (end - start) * i / len(word)) for i, c in enumerate(word)]
    at: list[float | None] = [None] * len(script)
    for m in difflib.SequenceMatcher(None, script.lower(), "".join(c for c, _ in ears), autojunk=False).get_matching_blocks():
        for i in range(m.size if m.size > 1 else 0):   # one letter alone is chance
            at[m.a + i] = ears[m.b + i][1]
    found = [i for i, x in enumerate(at) if x is not None]
    if not found:
        raise SystemExit("the reading does not match the script at all; is it the right file?")
    out = []
    for i in range(len(script)):
        a = max((k for k in found if k <= i), default=found[0])
        b = min((k for k in found if k >= i), default=found[-1])
        out.append(at[a] if a == b else at[a] + (at[b] - at[a]) * (i - a) / (b - a))
    return out, [x is not None for x in at]


def _pauses(reading: Path) -> list[tuple[float, float]]:
    log = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(reading), "-af", "silencedetect=n=-40dB:d=0.25", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    return [(float(a), float(b)) for a, b in re.findall(r"silence_start: ([\d.]+).*?silence_end: ([\d.]+)", log, re.S)]


def places(lines: list[tuple[str, str]], heard: list, pauses: list, total: float) -> list[dict]:
    """Where each line starts and stops in the reading, when its words are said (seconds from its own start), and how much of it was heard."""
    tight = ["".join(line.split()) for _, line in lines]
    at, found = letter_times("".join(tight), heard)
    out, pos, start = [], 0, 0.0
    for n, (key, line) in enumerate(lines):
        end, stop, following = pos + len(tight[n]), total, total
        if n + 1 < len(lines):
            stop, following = min(pauses, key=lambda p: abs(p[1] - at[end]), default=(0, -9))
            if abs(following - at[end]) > 0.9 or stop <= start:
                raise SystemExit(f"{key}: no pause found after this line, near {at[end]:.1f} s; listen there, or read the script again")
        a, b = max(0.0, start - 0.05), min(total, stop + 0.08)
        words, i = [], pos
        for chunk in re.findall(r"\s*\S{1,3}", line):   # small pieces: a word on screen takes the time of the piece it starts in
            words.append([round(max(0.0, at[i] - a), 3), chunk])
            i += len(chunk.strip())
        out.append({"key": key, "from": round(a, 3), "to": round(b, 3), "words": words, "heard": sum(found[pos:end]) / len(tight[n])})
        pos, start = end, following
    return out


def split(folder: Path, lines: list[tuple[str, str]], reading: Path, heard: list) -> list[dict]:
    """Cut the reading into the clip's voice files, each with its word times beside it."""
    (folder / "voice").mkdir(parents=True, exist_ok=True)
    total = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(reading)],
                                 capture_output=True, text=True, check=True).stdout)
    rows, level = places(lines, heard, _pauses(reading), total), folder / "voice" / "_level.wav"
    try:   # one loudness pass over the whole reading, so its rise and fall is kept
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(reading), "-af", "loudnorm=I=-16:TP=-1.5:LRA=11", "-ar", "44100", str(level)], check=True)
        for row, (_, line) in zip(rows, lines):
            dest = file_for(folder, line)
            for old in dest.parent.glob(f"{dest.stem}-x*"):   # a copy at some speed of an earlier reading of this line
                old.unlink()
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", str(row["from"]), "-to", str(row["to"]), "-i", str(level), "-af",
                            f"afade=t=in:d=0.03,afade=t=out:st={row['to'] - row['from'] - 0.06:.2f}:d=0.06", "-c:a", "libmp3lame", "-q:a", "2", str(dest)], check=True)
            dest.with_suffix(".json").write_text(json.dumps(row["words"], ensure_ascii=False), encoding="utf-8")
    finally:
        level.unlink(missing_ok=True)
    return rows
