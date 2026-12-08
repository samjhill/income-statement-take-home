"""Generate one Ava narration clip per scene. Reuse unchanged takes on reruns."""
import asyncio
import hashlib
import json
from pathlib import Path

import edge_tts

HERE = Path(__file__).resolve().parent
SCRIPTS = json.loads((HERE / "scripts.json").read_text())
CACHE = HERE / ".cache"
VOICE = "en-US-AvaMultilingualNeural"
RATE = "+4%"


def clip(text):
    key = hashlib.sha256((VOICE + RATE + text).encode()).hexdigest()[:16]
    return CACHE / f"{key}.mp3"


async def generate(text, limit):
    path = clip(text)
    if path.exists():
        return
    async with limit:
        for attempt in range(3):
            try:
                temp = path.with_suffix(".part")
                await edge_tts.Communicate(text, VOICE, rate=RATE).save(str(temp))
                temp.replace(path)
                print("Recorded", text[:30], flush=True)
                return
            except Exception:
                if attempt == 2:
                    raise
                await asyncio.sleep(2 ** attempt)


async def main():
    CACHE.mkdir(exist_ok=True)
    limit = asyncio.Semaphore(3)
    await asyncio.gather(*(generate(scene[-1], limit)
                           for scenes in SCRIPTS.values() for scene in scenes))


if __name__ == "__main__":
    asyncio.run(main())
