"""One low-res still per beat, joined into a contact sheet, to check staging before the full render.

pip install bpy==5.3.1 pillow
python tools/preview.py story.json sheet.png [beat numbers...]
The yellow line marks where captions sit: keep faces and writing above it.
"""
import json
import os
import subprocess
import sys
import tempfile

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
story, out, *only = sys.argv[1:]
s = json.load(open(story))
beats = s["beats"] + ([s["end_card"]["scene"]] if s.get("end_card", {}).get("scene") else [])
ids = [int(i) for i in only] or list(range(len(beats)))
tmp, ims, failed = tempfile.mkdtemp(), [], []
env = dict(os.environ, RENDER_SCALE="30", CYCLES_SAMPLES="8")
for i in ids:
    b = {k: v for k, v in beats[i].items() if k != "text"}
    b.setdefault("seed", i + 1)
    b.setdefault("town_seed", s.get("town_seed", 7))
    bf, d = os.path.join(tmp, f"{i}.json"), os.path.join(tmp, str(i))
    json.dump(b, open(bf, "w"))
    r = subprocess.run([sys.executable, os.path.join(HERE, "render_scene.py"), "--beat", bf, "--duration", "2.5",
                        "--out", d, "--still"], capture_output=True, text=True, env=env)
    f = os.path.join(d, "still.jpg")
    if "RENDER_SCENE_DONE" in r.stdout and os.path.exists(f):
        ims.append((i, Image.open(f)))
    else:
        failed.append(i)
        print("beat", i, "FAILED:", r.stderr[-500:])
if ims:
    w, h = ims[0][1].size
    c = min(7, len(ims))
    sheet = Image.new("RGB", (c * w, -(-len(ims) // c) * h))
    dr = ImageDraw.Draw(sheet)
    for k, (i, m) in enumerate(ims):
        x, y = k % c * w, k // c * h
        sheet.paste(m, (x, y))
        dr.text((x + 6, y + 6), str(i), fill="red")
        dr.line([(x, y + int(h * .72)), (x + w, y + int(h * .72))], fill="yellow")
    sheet.save(out)
print("PREVIEW", len(ims), "ok,", len(failed), "failed")
sys.exit(1 if failed else 0)
