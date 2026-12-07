"""
Generate Korean .mp3 audio files from data/*.json using Microsoft Edge TTS.
Outputs:
  - web/public/audio/<hash>.mp3
  - web/public/audio/manifest.json  (maps Korean text -> relative audio filename)

Usage:
  pip install edge-tts
  python scripts/generate_audio.py
"""

from __future__ import annotations

import asyncio
import glob
import hashlib
import json
import os
import re
from pathlib import Path

import edge_tts

ROOT_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT_DIR / "data"
AUDIO_DIR = ROOT_DIR / "web" / "public" / "audio"
MANIFEST_PATH = AUDIO_DIR / "manifest.json"

VOICE_FEMALE = "ko-KR-SunHiNeural"
VOICE_MALE = "ko-KR-InJoonNeural"

# Map standalone consonants to natural +ㅏ syllables for clear beginner listening
CONSONANT_SYLLABLE = {
    "ㄱ": "가", "ㅋ": "카", "ㄲ": "까",
    "ㄷ": "다", "ㅌ": "타", "ㄸ": "따",
    "ㅂ": "바", "ㅍ": "파", "ㅃ": "빠",
    "ㅈ": "자", "ㅊ": "차", "ㅉ": "짜",
    "ㄴ": "나", "ㄹ": "라", "ㅁ": "마",
    "ㅅ": "사", "ㅆ": "싸", "ㅇ": "아", "ㅎ": "하",
}

MALE_SPEAKERS = {"마이클", "민수", "왕핑", "선생님", "아버지", "남자"}


def clean_korean_example(text: str) -> str:
    """Extract Korean portion before Vietnamese translation in parentheses."""
    return re.sub(r"\s*\([^)]*\)", "", text).strip()


def pick_voice(speaker: str | None) -> str:
    if speaker and any(name in speaker for name in MALE_SPEAKERS):
        return VOICE_MALE
    return VOICE_FEMALE


def collect_items() -> dict[str, tuple[str, str]]:
    """Return { lookup_key: (tts_text, voice) } from all data/*.json files."""
    items: dict[str, tuple[str, str]] = {}

    def add(key: str, tts_text: str | None = None, voice: str = VOICE_FEMALE):
        k = (key or "").strip()
        t = (tts_text if tts_text is not None else k).strip()
        if k and t and k not in items:
            items[k] = (t, voice)

    for json_file in sorted(glob.glob(str(DATA_DIR / "data_*.json"))):
        with open(json_file, encoding="utf-8") as f:
            data = json.load(f)

        # Alphabet (Hangeul)
        alpha = data.get("alphabet", {})
        for v in alpha.get("basic_vowels", []) + alpha.get("compound_vowels", []):
            add(v.get("syllable") or v.get("char"))
        for t in alpha.get("consonant_triplets", []):
            for k in ("plain", "aspirated", "tense"):
                ch = t.get(k)
                if ch:
                    add(ch, CONSONANT_SYLLABLE.get(ch, ch))
        for c in alpha.get("other_consonants", []):
            ch = c.get("char")
            if ch:
                add(ch, CONSONANT_SYLLABLE.get(ch, ch))

        # Batchim examples
        for b in data.get("batchim_rules", []):
            ex = clean_korean_example(b.get("example", ""))
            if ex:
                add(ex)

        # Vocabulary
        for v in data.get("vocabulary", []):
            add(v.get("korean"))

        # Grammar & grammar_summary examples
        for g in data.get("grammar", []) + data.get("grammar_summary", []):
            for ex in g.get("examples", []):
                add(ex.get("korean"))

        # Dialogue lines
        for d in data.get("dialogue", []):
            add(d.get("korean"), voice=pick_voice(d.get("speaker")))

        # Review pairs (Chapter 5)
        for p in data.get("review_pairs", []):
            if p.get("word_1"):
                add(clean_korean_example(p.get("word_1")))
            if p.get("word_2"):
                add(clean_korean_example(p.get("word_2")))
            if p.get("question"):
                add(p.get("question"), voice=VOICE_FEMALE)
            if p.get("answer"):
                add(p.get("answer"), voice=VOICE_MALE)

        # Quizzes with audioText (e.g. Mock Exam listening)
        for q in data.get("quizzes", []):
            if q.get("audioText"):
                v = VOICE_MALE if q.get("voice") == "male" else VOICE_FEMALE
                add(q.get("audioText"), voice=v)

    # Generate all 19x10 basic Hangul combiner syllables for HangeulPage combiner tab
    consonants = "ㄱㄲㄴㄷㄸㄹㅁㅂㅃㅅㅆㅇㅈㅉㅊㅋㅌㅍㅎ"
    basic_vowels_idx = [0, 2, 4, 6, 8, 12, 13, 17, 18, 20]
    for ci, _ in enumerate(consonants):
        for vi in basic_vowels_idx:
            syll = chr(0xAC00 + ci * 21 * 28 + vi * 28)
            add(syll)

    return items


async def generate_one(sem: asyncio.Semaphore, text: str, voice: str, out_path: Path) -> bool:
    if out_path.exists() and out_path.stat().st_size > 0:
        return False
    async with sem:
        communicate = edge_tts.Communicate(text, voice)
        await communicate.save(str(out_path))
        return True


async def main():
    AUDIO_DIR.mkdir(parents=True, exist_ok=True)
    items = collect_items()
    manifest: dict[str, str] = {}
    tasks = []
    sem = asyncio.Semaphore(5)

    for key, (tts_text, voice) in items.items():
        digest = hashlib.sha1(f"{tts_text}|{voice}".encode("utf-8")).hexdigest()[:12]
        filename = f"{digest}.mp3"
        manifest[key] = filename
        tasks.append(generate_one(sem, tts_text, voice, AUDIO_DIR / filename))

    results = await asyncio.gather(*tasks, return_exceptions=True)
    created = sum(1 for r in results if r is True)
    errors = [r for r in results if isinstance(r, Exception)]

    with open(MANIFEST_PATH, "w", encoding="utf-8") as f:
        json.dump(manifest, f, ensure_ascii=False, indent=2)

    print(f"Total audio entries: {len(manifest)} | Newly generated: {created} | Errors: {len(errors)}")
    if errors:
        print("Sample error:", errors[0])


if __name__ == "__main__":
    asyncio.run(main())
