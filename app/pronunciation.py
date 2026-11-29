"""Pronunciation rule for every text recorded with the ElevenLabs voices (owner, 2026-11-29).

Blanket (Jeddawi Echo) and Marah (Nora S), model eleven_v4, misread some words. The list is the owner's:

1. Always written with diacritics in the voice text: «مَرَحْ», «قَاعِدَتِي», «تَسْتَخْدِم», «يَقِلّ», «زِد», «قِف»,
   «وامشِ». Blanket's name is written in English («Blanket») so it is said «بلانكت» without a ي; the caption
   (`show`) writes «بلانكت».
2. Never used, because the voice reads them wrong: «العدّة» meaning one repetition (read as العِدّة, equipment)
   → «الحركة» or «التكرار»; «الرجل» meaning the leg (read as الرَّجُل, the man) → «الأرجل».
3. Any other word the voice could read two ways: pick an unambiguous word or add diacritics (a person's call;
   this module checks only the listed words).

    python scripts/check_pronunciation.py content/<id>.json            # a script's `say` sentences
    python scripts/check_pronunciation.py content/<id>_dialogue.json   # a dialogue spec's line texts
"""
from __future__ import annotations

import re

DIACRITICS = re.compile(r"[ً-ْٰـ]")   # harakat, shadda, sukun, dagger alef, tatweel
TAG = re.compile(r"\[[^\]]*\]")
PUNCT = re.compile(r"[^\w؀-ۿ]")
PREFIX = re.compile(r"^(?:و|ف)?(?:ب|ل|ك)?")

# bare form -> the written form the voice text must use
DIACRITISED = {
    "مرح": "مَرَحْ",
    "قاعدتي": "قَاعِدَتِي",
    "تستخدم": "تَسْتَخْدِم",
    "يقل": "يَقِلّ",
    "زد": "زِد",
    "قف": "قِف",
    "وامش": "وامشِ",
}
# bare form (with ال or لل) -> what to write instead
BANNED = {
    "عدة": "«الحركة» أو «التكرار» (العدّة تُقرأ العِدّة)",
    "رجل": "«الأرجل» (الرجل تُقرأ الرَّجُل)",
}
BLANKET_AR = {"بلانكت", "بلانكيت"}


def bare(word: str) -> str:
    return DIACRITICS.sub("", word)


def tokens(text: str) -> list[str]:
    text = TAG.sub(" ", text).replace("…", " ").replace("...", " ")
    return [t for t in (PUNCT.sub("", w) for w in text.split()) if t]


def problems(text: str) -> list[str]:
    """Every breach of the rule in one voice text, as short Arabic notes; empty when the text is fine."""
    out = []
    for tok in tokens(text):
        b = bare(tok)
        core = PREFIX.sub("", b, count=1)
        for word, written in DIACRITISED.items():
            # two-letter words are matched whole only, so «وقف» (stopped) is not taken for «قِف»
            hit = b == word or (len(word) > 2 and core == word)
            if hit and written not in tok:
                out.append(f"«{tok}»: اكتبها «{written}»")
        m = re.fullmatch(r"(?:و|ف)?(?:ب|ك)?(?:ال|لل)(عدة|رجل)", b)
        if m:
            out.append(f"«{tok}»: ممنوعة، استخدم {BANNED[m.group(1)]}")
        if re.sub(r"^(?:و|ف)?ل?", "", b) in BLANKET_AR or b in BLANKET_AR:
            out.append(f"«{tok}»: اكتب الاسم بالإنجليزي «Blanket» في نص الصوت")
    return out


def voice_texts(doc: dict) -> list[tuple[str, str]]:
    """(label, text) for every recorded text in a Reel script or a dialogue spec."""
    if "lines" in doc:
        return [(str(l.get("id", i)), l.get("text", "")) for i, l in enumerate(doc["lines"])]
    out = []
    for scene in doc.get("scenes", []):
        for k, s in enumerate(scene.get("sentences", [])):
            out.append((f"{scene.get('id', '?')}.{k + 1}", s.get("say", "")))
    return out
