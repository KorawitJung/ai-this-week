"""Speak one line with edge-tts and keep when each word is said. Run by make_clip.py through uvx, which brings edge-tts:

    uvx --from edge-tts python pipeline/edge_words.py VOICE RATE PITCH TEXT OUT.mp3 [plain]

Writes OUT.mp3 and OUT.mp3.json, a list of [seconds, word]. The edge-tts command line gives sentences only. The service drops a
request for words more often (2 of 5 on 2026-12-27, against 0 of 5), so `plain` asks for the sound alone and leaves the list empty."""

import asyncio
import json
import sys

import edge_tts


async def main(voice: str, rate: str, pitch: str, text: str, dest: str, plain: str = "") -> None:
    words = []
    with open(dest, "wb") as f:
        async for part in edge_tts.Communicate(text, voice, rate=rate, pitch=pitch, boundary="SentenceBoundary" if plain else "WordBoundary").stream():
            if part["type"] == "audio":
                f.write(part["data"])
            elif part["type"] == "WordBoundary":
                words.append([part["offset"] / 1e7, part["text"]])
    with open(dest + ".json", "w", encoding="utf-8") as f:
        json.dump(words, f, ensure_ascii=False)


asyncio.run(main(*sys.argv[1:]))
