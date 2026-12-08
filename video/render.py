"""Build the offline MP4s, poster frames and WebVTT captions using local takes."""
import math
import subprocess
import wave
from functools import lru_cache
from pathlib import Path
from tempfile import TemporaryDirectory

from PIL import Image, ImageDraw, ImageFont

from voice import SCRIPTS, HERE, clip

OUT = HERE.parent / "static" / "briefings"
FPS = 24
SIZE = (1280, 720)
FONTS = Path("/System/Library/Fonts/Supplemental")
CREAM, GOLD, MINT = "#fffaf0", "#ffbf84", "#bee6ce"


@lru_cache(None)
def font(name, size):
    return ImageFont.truetype(str(FONTS / f"{name}.ttf"), size)


def frame(month, scene, index, progress):
    heading, value, note, _ = scene
    image = Image.new("RGB", SIZE, "#103e36")
    d = ImageDraw.Draw(image)
    # Moving sunrise and contour lines echo the report's farm illustration.
    y = int(420 - progress * 110)
    d.ellipse((972, y - 104, 1180, y + 104), GOLD)
    for layer, color in enumerate(["#31705c", "#24594c", "#19483d"]):
        ridge = [(x, 470 + layer * 77 + int(69 * math.sin(x / 170 + layer * 2 + progress * .6)))
                 for x in range(0, 1281, 4)]
        d.polygon(ridge + [(1280, 720), (0, 720)], fill=color)
        for offset in range(0, 210, 22):
            d.line([(x, h + offset) for x, h in ridge], "#548974", 2)
    d.text((70, 53), "NORTHWIND COFFEE ROASTERS", MINT, font("Arial Bold", 24))
    d.text((1210, 53), f"{month.upper()} 2026    /    0{index + 1}", MINT,
           font("Arial Bold", 24), anchor="ra")
    d.line((70, 108, 1210, 108), "#548974", 2)
    d.text((70, 163), heading, GOLD, font("Arial Bold", 37))
    size = 90
    while d.textlength(value, font("Georgia", size)) > 860:
        size -= 2
    d.text((66, 215), value, CREAM, font("Georgia", size))
    assert d.textlength(note, font("Arial", 32)) < 1120, note
    d.text((70, 347), note, CREAM, font("Arial", 32))
    for n in range(4):
        x = 70 + n * 287
        d.rounded_rectangle((x, 639, x + 275, 647), 4, "#487566")
        fraction = 1 if n < index else progress if n == index else 0
        if fraction:
            d.rounded_rectangle((x, 639, x + 275 * fraction, 647), 4, GOLD)
    return image


def stamp(seconds):
    minutes, ms = divmod(round(seconds * 1000), 60000)
    return f"00:{minutes:02}:{ms // 1000:02}.{ms % 1000:03}"


def render(month, scenes, tmp):
    name = month.lower()
    sound = tmp / "audio.wav"
    frames, captions = [], ["WEBVTT\n"]
    with wave.open(str(sound), "wb") as wav:
        wav.setparams((1, 2, 24000, 0, "NONE", "none"))
        for *_, text in scenes:
            pcm = subprocess.check_output(["ffmpeg", "-v", "error", "-i", str(clip(text)),
                                           "-f", "s16le", "-ar", "24000", "-ac", "1", "-"])
            duration = len(pcm) / 48000
            start = sum(frames) / FPS
            count = math.ceil((duration + .32) * FPS)
            wav.writeframes(pcm + bytes(count * 48000 // FPS - len(pcm)))
            frames.append(count)
            # Split at natural word boundaries and estimate timing from text length.
            words = text.split()
            chunks = []
            while words:
                chunk = words.pop(0)
                while words and len(chunk) + len(words[0]) < 66 and not chunk.endswith("."):
                    chunk += " " + words.pop(0)
                chunks.append(chunk)
            total = sum(map(len, chunks))
            for chunk in chunks:
                end = start + duration * len(chunk) / total
                captions.append(f"{stamp(start)} --> {stamp(end)}\n{chunk}\n")
                start = end

    frame(month, scenes[0], 0, .5).save(OUT / f"{name}.jpg", quality=90)
    (OUT / f"{name}.vtt").write_text("\n".join(captions))
    command = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
               "-s", "1280x720", "-r", str(FPS), "-i", "-", "-i", str(sound),
               "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p",
               "-c:a", "aac", "-b:a", "96k", "-movflags", "+faststart", str(OUT / f"{name}.mp4")]
    with subprocess.Popen(command, stdin=subprocess.PIPE) as process:
        for i, count in enumerate(frames):
            for n in range(count):
                process.stdin.write(frame(month, scenes[i], i, n / count).tobytes())
        process.stdin.close()
        if process.wait():
            raise RuntimeError("FFmpeg failed")
    print(month, round(sum(frames) / FPS, 1), "seconds", flush=True)


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    with TemporaryDirectory() as directory:
        for month, scenes in SCRIPTS.items():
            render(month, scenes, Path(directory))
