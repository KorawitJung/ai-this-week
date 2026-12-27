# /// script
# dependencies = ["faster-whisper"]
# ///
"""Write down what a voice file says and when, on this computer: uv run --script pipeline/hear.py IN.mp3 OUT.json
OUT.json is a list of [start, end, word]. About 3 minutes for a minute of speech; the model downloads once."""
import json
import subprocess
import sys

import numpy as np
from faster_whisper import WhisperModel

raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", sys.argv[1], "-ar", "16000", "-ac", "1", "-f", "f32le", "-"],
                     capture_output=True, check=True).stdout
parts, _ = WhisperModel("medium", device="cpu", compute_type="int8").transcribe(np.frombuffer(raw, np.float32), language="th", word_timestamps=True)
words = [[round(w.start, 2), round(w.end, 2), w.word] for part in parts for w in part.words]
with open(sys.argv[2], "w", encoding="utf-8") as f:
    json.dump(words, f, ensure_ascii=False)
