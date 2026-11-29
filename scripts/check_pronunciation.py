"""Check voice texts against the pronunciation rule (app/pronunciation.py) before any ElevenLabs take.

    python scripts/check_pronunciation.py content/r032.json [content/r040_dialogue.json ...]

Exit 0 when every text is fine, 1 with one line per problem otherwise. Run it before recording: a take
spent on a misread word cannot be retried (one take per Reel).
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from app.pronunciation import problems, voice_texts  # noqa: E402


def main(paths: list[str]) -> int:
    bad = 0
    for p in paths:
        doc = json.loads(Path(p).read_text(encoding="utf-8"))
        for label, text in voice_texts(doc):
            for note in problems(text):
                print(f"{p} {label}: {note}")
                bad += 1
    print("OK" if not bad else f"{bad} problem(s)")
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
