"""Voices a lesson of Nicole Elfas with free voices and packs it into a ZIP.

    python voice.py lesson.json --zip lesson.zip

No API key is needed. A second run continues: files that are ready are not made again.
"""
import argparse
import asyncio
import hashlib
import json
import sys
import zipfile
from pathlib import Path

EDGE_VOICE = "en-US-AriaNeural"
TRIES = 3
# Anything smaller is an error page or silence, not speech.
MIN_BYTES = 512


def texts_of(lesson: dict) -> list[str]:
    """Terms, examples and paragraphs of the retelling, each text once."""
    texts = []
    for item in lesson.get("items") or []:
        texts += [item.get("term"), item.get("example")]
    texts += [paragraph.get("s") for paragraph in lesson.get("summary") or []]
    return list(dict.fromkeys(t.strip() for t in texts if isinstance(t, str) and t.strip()))


async def edge(text: str, path: Path, voice: str, rate: str) -> None:
    import edge_tts

    await asyncio.wait_for(edge_tts.Communicate(text, voice, rate=rate).save(str(path)), 60)


async def google(text: str, path: Path, voice: str, rate: str) -> None:
    from gtts import gTTS

    await asyncio.to_thread(lambda: gTTS(text=text, lang="en", tld="com", timeout=30).save(str(path)))


PROVIDERS = {"edge": edge, "gtts": google}


async def make(provider: str, text: str, path: Path, voice: str, rate: str) -> str:
    """Makes one file; returns the reason when it did not work."""
    if path.exists() and path.stat().st_size >= MIN_BYTES:
        return ""
    draft = path.with_suffix(".part")
    reason = ""
    for attempt in range(TRIES):
        try:
            await PROVIDERS[provider](text, draft, voice, rate)
            if draft.stat().st_size >= MIN_BYTES:
                draft.replace(path)
                return ""
            reason = "empty sound"
        except ImportError as error:
            reason = f"{error}. Run: pip install -r requirements.txt"
            break
        except Exception as error:  # the network and the services fail in many ways
            reason = f"{type(error).__name__}: {error}"
        if attempt + 1 < TRIES:
            await asyncio.sleep(2**attempt)
    draft.unlink(missing_ok=True)
    return reason


async def run(args: argparse.Namespace) -> int:
    source = Path(args.lesson)
    # utf-8-sig: Windows editors like to add a mark at the start.
    raw = source.read_text(encoding="utf-8-sig")
    lesson = json.loads(raw)
    texts = texts_of(lesson)
    if not texts:
        print("Nothing to voice: no items and no summary in the lesson.")
        return 1
    audio = source.resolve().parent / "audio"
    audio.mkdir(exist_ok=True)

    def path_of(provider: str, text: str) -> Path:
        voice = f"{args.voice}{args.rate}" if provider == "edge" else "gtts"
        return audio / (hashlib.sha256(f"{voice}|{text}".encode()).hexdigest()[:16] + ".mp3")

    provider = args.provider
    if provider == "auto":
        # One voice for the whole lesson: the first text decides which service works here.
        provider = "edge"
        reason = await make(provider, texts[0], path_of(provider, texts[0]), args.voice, args.rate)
        if reason:
            print(f"Edge TTS does not work here ({reason}). Taking Google TTS.")
            provider = "gtts"

    gate = asyncio.Semaphore(args.jobs)
    ready = 0

    async def one(text: str) -> str:
        nonlocal ready
        async with gate:
            reason = await make(provider, text, path_of(provider, text), args.voice, args.rate)
        ready += not reason
        print(f"{ready}/{len(texts)} {'FAILED ' + reason + ' | ' if reason else ''}{text[:60]}", flush=True)
        return reason

    reasons = await asyncio.gather(*(one(text) for text in texts))
    index = [
        {"file": "audio/" + path_of(provider, text).name, "text": text}
        for text, reason in zip(texts, reasons)
        if not reason
    ]
    index_text = json.dumps(index, ensure_ascii=False, indent=1)
    (audio / "index.json").write_text(index_text, encoding="utf-8")
    target = Path(args.zip)
    with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as archive:
        archive.writestr("lesson.json", raw)
        archive.writestr("audio/index.json", index_text)
        for row in index:
            # mp3 is already packed.
            archive.write(audio / Path(row["file"]).name, row["file"], zipfile.ZIP_STORED)
    lost = len(texts) - len(index)
    print(f"{target}: {len(index)} of {len(texts)} texts, voice {args.voice if provider == 'edge' else 'Google'}.")
    if lost:
        print(f"Not voiced: {lost}. Run the same command again: ready files stay.")
    return 1 if lost else 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Voice a Nicole Elfas lesson with free voices.")
    parser.add_argument("lesson", help="lesson.json")
    parser.add_argument("--zip", default="lesson.zip", help="where to write the archive")
    parser.add_argument("--provider", choices=["auto", "edge", "gtts"], default="auto")
    parser.add_argument("--voice", default=EDGE_VOICE, help="Edge voice, see: edge-tts --list-voices")
    parser.add_argument("--rate", default="+0%", help="speed of the Edge voice, for example --rate=-10%%")
    parser.add_argument("--jobs", type=int, default=4, choices=range(1, 9), help="files made at a time")
    args = parser.parse_args()
    try:
        return asyncio.run(run(args))
    except (OSError, ValueError) as error:
        print(f"Error: {error}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
