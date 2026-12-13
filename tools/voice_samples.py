"""Render the same story line in several edge-tts voices, each followed by the huss sound.
Env: TEXT, RATE (e.g. +18%), VOICES ("Label|voice-name|pitch;..."), HUSS ("file" = huss.mp3, "voice" = spoken).
Writes samples/<n>-<Label>.mp3 and samples/all_voices.mp3 (each introduced as "Option n")."""
import asyncio, os, subprocess, time
import edge_tts

TEXT = os.environ.get("TEXT") or ("In this town, everyone does math left to right. The bakery. The bus stop. "
                                  "Even the scoreboard at every game. Except me.")
RATE = os.environ.get("RATE") or "+18%"
HUSS = os.environ.get("HUSS") or "file"
SPEC = os.environ.get("VOICES") or ("Christopher|en-US-ChristopherNeural|+0Hz;Andrew|en-US-AndrewNeural|+0Hz;"
                                    "Brian|en-US-BrianNeural|+0Hz;Guy|en-US-GuyNeural|+0Hz;Eric|en-US-EricNeural|+0Hz;"
                                    "Steffan|en-US-SteffanNeural|+0Hz;Roger|en-US-RogerNeural|+0Hz")
VOICES = [tuple(x.strip().split("|")) for x in SPEC.split(";") if x.strip()]
os.makedirs("samples", exist_ok=True)


async def _say(text, voice, rate, pitch, path):
    await edge_tts.Communicate(text, voice, rate=rate, pitch=pitch).save(path)


def say(text, voice, rate, pitch, path):
    for attempt in range(6):
        try:
            asyncio.run(_say(text, voice, rate, pitch, path))
            if os.path.getsize(path) > 1000:
                return True
        except Exception as e:
            print("retry", voice, attempt + 1, e, flush=True)
        time.sleep(4 * (attempt + 1))
    return False


NUM = ["one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten"]
parts = []
for i, (label, v, pitch) in enumerate(VOICES, 1):
    intro, line = f"samples/_intro_{i}.mp3", f"samples/_line_{i}.mp3"
    if not (say(f"Option {NUM[i - 1]}.", v, "+0%", pitch, intro) and say(TEXT, v, RATE, pitch, line)):
        print("skipping", label, flush=True)
        continue
    hv = "huss.mp3"
    if HUSS == "voice":
        hv = f"samples/_huss_{i}.mp3"
        if not say("Huss. Huss. Huss.", v, "+15%", pitch, hv):
            hv = "huss.mp3"
    out = f"samples/{i}-{label}.mp3"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", line, "-i", hv, "-filter_complex",
                    "[0:a]aresample=48000,aformat=channel_layouts=stereo,apad=pad_dur=0.12[a];"
                    "[1:a]aresample=48000,aformat=channel_layouts=stereo,apad=pad_dur=0.5[b];[a][b]concat=n=2:v=0:a=1",
                    "-b:a", "160k", out], check=True)
    parts += [intro, out]
with open("samples/_list.txt", "w") as f:
    for p in parts:
        f.write(f"file '{os.path.basename(p)}'\n")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", "samples/_list.txt", "-af",
                "aresample=48000", "-b:a", "160k", "samples/all_voices.mp3"], check=True)
print("done")
