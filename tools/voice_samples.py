"""Render the same story line in several edge-tts voices, each followed by huss.mp3.
Writes samples/<voice>.mp3 and samples/all_voices.mp3 (each one introduced by its name)."""
import asyncio, os, subprocess, sys
import edge_tts

TEXT = sys.argv[1] if len(sys.argv) > 1 else (
    "In this town, everyone does math left to right. Three plus four times two? Fourteen. "
    "Everyone says fourteen. Except me.")
RATE = sys.argv[2] if len(sys.argv) > 2 else "+18%"
VOICES = [("en-US-ChristopherNeural", "Christopher"), ("en-US-AndrewNeural", "Andrew"),
          ("en-US-BrianNeural", "Brian"), ("en-US-GuyNeural", "Guy"), ("en-US-EricNeural", "Eric"),
          ("en-US-SteffanNeural", "Steffan"), ("en-US-RogerNeural", "Roger")]
os.makedirs("samples", exist_ok=True)


async def _say(text, voice, rate, path):
    await edge_tts.Communicate(text, voice, rate=rate).save(path)


def say(text, voice, rate, path):
    import time
    for attempt in range(6):
        try:
            asyncio.run(_say(text, voice, rate, path))
            if os.path.getsize(path) > 1000:
                return True
        except Exception as e:
            print("retry", voice, attempt + 1, e, flush=True)
        time.sleep(4 * (attempt + 1))
    return False


parts = []
for i, (v, name) in enumerate(VOICES, 1):
    intro, line = f"samples/_intro_{i}.mp3", f"samples/_line_{i}.mp3"
    if not (say(f"Voice {i}. {name}.", v, "+0%", intro) and say(TEXT, v, RATE, line)):
        print("skipping", name, flush=True)
        continue
    out = f"samples/{i}-{name}.mp3"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", line, "-i", "huss.mp3", "-filter_complex",
                    "[0:a]aresample=48000,aformat=channel_layouts=stereo,apad=pad_dur=0.12[a];"
                    "[1:a]aresample=48000,aformat=channel_layouts=stereo[b];[a][b]concat=n=2:v=0:a=1",
                    "-b:a", "160k", out], check=True)
    parts += [intro, out]
lst = "samples/_list.txt"
with open(lst, "w") as f:
    for p in parts:
        f.write(f"file '{os.path.basename(p)}'\n")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-af",
                "aresample=48000", "-b:a", "160k", "samples/all_voices.mp3"], check=True)
print("done")
