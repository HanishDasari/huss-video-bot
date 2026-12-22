"""Directed scenes: real locations, props and staging, so each beat SHOWS what the narration says.

Used by render_scene.py when a beat has "set". See README "Directed scenes".
A beat then looks like:
  {"text": "...", "set": "tent", "cast": [{"who": "me", "pos": [0,0], "action": "sit_work"}],
   "props": [{"type": "notebook", "pos": [0,-1,0.1]}], "shot": {"from": [0,-6,2], "to": [0,-4,2], "look": [0,0,1.2]}}
Coordinates are metres; the camera usually sits at negative Y looking toward +Y.
"face" is in degrees: 0 = toward the camera, 180 = away, 90 = to the right, -90 = to the left.
"""
import math
import os
import random

import bpy

WHO = {
    "me": {},
    "jay": dict(skin="#d9a273", hat=None, top="#2e7d5b", pants="#2a2a30", hair="#1a1110"),
    "sister": dict(skin="#d9a273", hat=None, top="#e27aa4", pants="#7b4fa8", hair="#1a1110", long_hair=True, scale=0.62),
    "mayor": dict(skin="#f0c39b", hat=None, top="#4a2d6b", pants="#22222a", hair="#d9d9d9"),
    "cashier": dict(skin="#a8704a", hat=None, top="#e0a33a", pants="#2a2a30", hair="#3a2618", long_hair=True),
    "ana": dict(skin="#a8704a", hat=None, top="#e0a33a", pants="#3d4f6e", hair="#1c1c1c", long_hair=True),
    "nina": dict(skin="#f5d2b0", hat=None, top="#7b4fa8", pants="#2a2a30", hair="#7a4a26", long_hair=True),
    "mia": dict(skin="#f0c39b", hat=None, top="#d6455a", pants="#3d4f6e", hair="#2b1a12", long_hair=True),
    "dev": dict(skin="#a8704a", hat=None, top="#3b8fd6", pants="#4a4f58", hair="#15100d"),
    "zoe": dict(skin="#7a4e30", hat=None, top="#f2c84b", pants="#2f6f9c", hair="#15100d", long_hair=True),
    "tony": dict(skin="#f0c39b", hat="#f4f1ea", top="#f4f1ea", pants="#3a3f49"),
    "teacher": dict(skin="#d9a273", hat=None, top="#2f9c9c", pants="#3a3f49", hair="#4a2f1f", long_hair=True, scale=1.12),
    "principal": dict(skin="#7a4e30", hat=None, top="#55606e", pants="#22222a", hair="#8d939c", long_hair=True, scale=1.12),
    "coat": dict(skin="#d9b89a", hat=None, top="#1d2027", pants="#1d2027", hair="#c9ced6", long_hair=True, scale=1.12),
    "worker": dict(skin="#7a4e30", hat=None, top="#e0a33a", pants="#3d4f6e", hair="#1c1c1c"),
}


def direct(G):
    """Build the beat's set, props, cast and camera. G = render_scene.py globals."""
    BEAT, FPS, N = G["BEAT"], G["FPS"], G["NFRAMES"]
    scene, box, mat, srgb, empty, key = (G[k] for k in ("scene", "box", "mat", "srgb", "empty", "key"))
    ease, make_character, animate = G["ease"], G["make_character"], G["animate"]
    rnd = random.Random(int(BEAT.get("seed", 1)) * 17 + 3)
    opts = BEAT.get("set_opts", {})
    night, snow = bool(opts.get("night")), bool(opts.get("snow"))

    def M(c, rough=0.75, emit=0.0):
        return mat("c" + c, srgb(c), rough, emit)

    def link(ob, parent=None):
        scene.collection.objects.link(ob)
        if parent:
            ob.parent = parent
        return ob

    def cyl(r, h, loc, m, rot=(0, 0, 0), parent=None, n=20, r2=None):
        r2 = r if r2 is None else r2
        v, f = [], []
        for i in range(n):
            a = 2 * math.pi * i / n
            v += [(r * math.cos(a), r * math.sin(a), -h / 2), (r2 * math.cos(a), r2 * math.sin(a), h / 2)]
        for i in range(n):
            j = (i + 1) % n
            f.append((2 * i, 2 * j, 2 * j + 1, 2 * i + 1))
        f.append(tuple(2 * i for i in reversed(range(n))))
        f.append(tuple(2 * i + 1 for i in range(n)))
        me = bpy.data.meshes.new("cyl")
        me.from_pydata(v, [], f)
        me.materials.append(m)
        ob = bpy.data.objects.new("cyl", me)
        ob.location, ob.rotation_euler = loc, rot
        return link(ob, parent)

    def rod(a, b, r, m, parent=None):
        d = [q - p for p, q in zip(a, b)]
        L = math.sqrt(sum(x * x for x in d))
        ob = cyl(r, L, [(p + q) / 2 for p, q in zip(a, b)], m, parent=parent, n=10)
        ob.rotation_euler = (0, math.acos(max(-1, min(1, d[2] / L))), math.atan2(d[1], d[0]))
        return ob

    def ring(R, r, loc, m, parent=None, rot=(math.pi / 2, 0, 0)):
        A, B = 28, 8
        v = [((R + r * math.cos(2 * math.pi * j / B)) * math.cos(2 * math.pi * i / A),
              (R + r * math.cos(2 * math.pi * j / B)) * math.sin(2 * math.pi * i / A),
              r * math.sin(2 * math.pi * j / B)) for i in range(A) for j in range(B)]
        f = [(i * B + j, ((i + 1) % A) * B + j, ((i + 1) % A) * B + (j + 1) % B, i * B + (j + 1) % B)
             for i in range(A) for j in range(B)]
        me = bpy.data.meshes.new("ring")
        me.from_pydata(v, [], f)
        me.materials.append(m)
        ob = bpy.data.objects.new("ring", me)
        ob.location, ob.rotation_euler = loc, rot
        return link(ob, parent)

    def poly(verts, faces, m, parent=None):
        me = bpy.data.meshes.new("poly")
        me.from_pydata(verts, [], faces)
        me.materials.append(m)
        return link(bpy.data.objects.new("poly", me), parent)

    fp = os.path.join(G["HERE"], "fonts", "Poppins-Bold.ttf")
    font = bpy.data.fonts.load(fp) if os.path.exists(fp) else None

    def text(s, size, loc, m, rot=(math.pi / 2, 0, 0), parent=None, align="CENTER"):
        cu = bpy.data.curves.new("t", "FONT")
        cu.body, cu.size, cu.align_x, cu.align_y, cu.extrude = s, size, align, "CENTER", 0.006
        if font:
            cu.font = font
        cu.materials.append(m)
        ob = bpy.data.objects.new("t", cu)
        ob.location, ob.rotation_euler = loc, rot
        return link(ob, parent)

    def light(kind, loc, energy, color="#ffffff", size=1.0, rot=(0, 0, 0)):
        d = bpy.data.lights.new("l", kind)
        d.energy, d.color = energy, srgb(color)
        if kind == "AREA":
            d.size = size
        elif kind == "POINT":
            d.shadow_soft_size = size
        ob = bpy.data.objects.new("l", d)
        ob.location, ob.rotation_euler = loc, rot
        return link(ob)

    def ambient(color, strength, sun=0.0, sun_color="#ffffff"):
        nt = G["nt"]
        for l in list(G["bg"].inputs["Color"].links):
            nt.links.remove(l)
        G["bg"].inputs["Color"].default_value = (*srgb(color), 1)
        G["bg"].inputs["Strength"].default_value = strength
        G["sun_data"].energy, G["sun_data"].color = sun, srgb(sun_color)

    # ------------------------------------------------------------ props
    def panel(p, parent=None):
        """Something with writing on it. style: paper | cardboard | screen | chalk"""
        style = p.get("style", "paper")
        lines, hl = p.get("lines", []), p.get("highlight")
        w = p.get("w", 3.2)
        sz = p.get("size", 0.42)
        h = p.get("h", 0.5 + sz * 1.5 * len(lines))
        root = empty("panel", p.get("pos", (0, 0, 1.5)), parent)
        root.rotation_euler = [math.radians(a) for a in p.get("tilt", (0, 0, 0))]
        bgc, ink, hi = {"paper": ("#f7f2df", "#23304f", "#d6312f"), "cardboard": ("#b98a55", "#22180f", "#c4201f"),
                        "screen": ("#0f2a1c", "#6df79a", "#ffe04d"),
                        "chalk": (None, "#f6f3e8", "#ffd34d"), "wood": ("#7a5133", "#fff3d6", "#ffd34d"),
                        "sign": ("#f4f1ea", "#22242a", "#c4201f")}[style]
        glow = 1.2 if style == "screen" else 0.0
        if bgc:
            box("panel", (w, 0.06, h), (0, 0, 0), M(bgc, 0.9), parent=root)
        if style == "paper":
            for i in range(int(h / 0.24)):
                box("rule", (w * 0.96, 0.01, 0.012), (0, -0.034, h / 2 - 0.2 - 0.24 * i), M("#a9c3df"), parent=root)
            box("margin", (0.015, 0.01, h), (-w / 2 + 0.28, -0.035, 0), M("#e39a9a"), parent=root)
        if style == "screen":
            box("bezel", (w + 0.24, 0.1, h + 0.24), (0, 0.06, 0), M("#20242c", 0.5), parent=root)
        reveal = p.get("reveal")  # fractions of the beat when each line pops in
        for i, ln in enumerate(lines):
            z = (len(lines) - 1) * sz * 0.72 - i * sz * 1.44
            t = text(ln, sz, (0, -0.05, z), M(hi if ln == hl else ink, 0.6, glow), parent=root)
            if reveal and reveal[i] > 0:
                f0 = max(2, int(reveal[i] * N))
                for f, s in ((1, 0), (f0, 0), (f0 + 3, 1.15), (f0 + 5, 1)):
                    key(t, f, scl=(s, s, s))
        return root

    def bike(root):
        RED, BLK, SIL = M("#e0201c", 0.3), M("#17181c", 0.6), M("#c9ced6", 0.3)
        for x in (-0.85, 0.85):
            ring(0.52, 0.07, (x, 0, 0.6), BLK, root)
            ring(0.43, 0.02, (x, 0, 0.6), SIL, root)
            for a in range(3):
                c, s = math.cos(a * math.pi / 3) * 0.44, math.sin(a * math.pi / 3) * 0.44
                rod((x - c, 0, 0.6 - s), (x + c, 0, 0.6 + s), 0.012, SIL, root)
        R, C, S, H = (-0.85, 0, 0.6), (-0.1, 0, 0.55), (-0.35, 0, 1.3), (0.6, 0, 1.35)
        for a, b in ((R, C), (R, S), (C, S), (C, H), (S, H), (H, (0.85, 0, 0.6))):
            rod(a, b, 0.055, RED, root)
        rod(S, (-0.4, 0, 1.45), 0.035, SIL, root)
        box("seat", (0.5, 0.24, 0.1), (-0.42, 0, 1.5), BLK, parent=root, bevel=0.03)
        rod(H, (0.55, 0, 1.68), 0.035, SIL, root)
        rod((0.5, -0.36, 1.7), (0.5, 0.36, 1.7), 0.035, SIL, root)
        for y in (-0.36, 0.36):
            box("grip", (0.09, 0.2, 0.09), (0.5, y, 1.7), BLK, parent=root)
        cyl(0.08, 0.06, (0.52, -0.16, 1.77), M("#f2c84b", 0.25), parent=root)
        cyl(0.13, 0.05, C, SIL, (math.pi / 2, 0, 0), root)

    def jar(root, fill=1.0):
        cyl(0.3, 0.62, (0, 0, 0.31), M("#bcdcea", 0.15), parent=root)
        if fill > 0:
            cyl(0.31, 0.55 * fill, (0, 0, 0.03 + 0.275 * fill), M("#e8b12f", 0.35), parent=root)
            for i in range(14):
                a = i * 2.4
                cyl(0.07, 0.02, (0.315 * math.cos(a), 0.315 * math.sin(a), 0.08 + 0.45 * fill * (i / 14)),
                    M("#ffd65a", 0.3), (math.pi / 2, 0, a + math.pi / 2), root, n=12)
        cyl(0.31, 0.1, (0, 0, 0.67), M("#8d939c", 0.4), parent=root)
        lab = box("label", (0.4, 0.02, 0.2), (0, -0.33, 0.36), M("#f7f2df"), parent=root)
        text("BIKE", 0.14, (0, -0.02, 0), M("#d6312f"), parent=lab)

    def bills(root, n=5):
        for i in range(n):
            b = box("bill", (0.62, 0.012, 0.28), ((i - (n - 1) / 2) * 0.12, -0.02 * i, 0.02 * i), M("#6fae6a"), parent=root)
            b.rotation_euler = (0, (i - (n - 1) / 2) * 0.22, 0)
            box("bill2", (0.5, 0.014, 0.18), (0, -0.002, 0), M("#8fcb88"), parent=b)
            text("$5", 0.16, (0, -0.012, 0), M("#24512a"), parent=b)

    def receipt(root, L=1.1):
        box("rc", (0.42, 0.015, L), (0, 0, 0.35 - L / 2), M("#fbfaf5", 0.9), parent=root)
        for i in range(int(L / 0.09) - 1):
            box("ln", (0.3 if i % 3 else 0.2, 0.01, 0.022), (0, -0.012, 0.28 - i * 0.09), M("#5b5f68"), parent=root)

    def tvbox(root):
        box("tv", (1.9, 0.4, 1.2), (0, 0, 0.6), M("#b98a55"), parent=root)
        box("tvs", (1.3, 0.02, 0.75), (0, -0.21, 0.62), M("#1b2230", 0.2), parent=root)
        text("TV", 0.5, (0, -0.23, 0.62), M("#7eb4ea", 0.4, 0.8), parent=root)

    def cart(root):
        S = M("#aeb5bf", 0.35)
        for x in (-0.55, 0.55):
            for z in (0.7, 0.95, 1.2):
                rod((x, -0.7, z), (x, 0.7, z), 0.025, S, root)
            for y in (-0.7, -0.35, 0, 0.35, 0.7):
                rod((x, y, 0.65), (x, y, 1.22), 0.02, S, root)
            for y in (-0.6, 0.6):
                cyl(0.12, 0.08, (x, y, 0.12), M("#17181c"), (0, math.pi / 2, 0), root)
                rod((x, y, 0.15), (x, y, 0.65), 0.025, S, root)
        for y in (-0.7, 0.7):
            for z in (0.7, 0.95, 1.2):
                rod((-0.55, y, z), (0.55, y, z), 0.025, S, root)
        box("cb", (1.1, 1.4, 0.03), (0, 0, 0.66), S, parent=root)
        rod((-0.55, 0.85, 1.35), (0.55, 0.85, 1.35), 0.05, M("#d6312f"), root)

    def tent(root, color="#e2762f", lit=False):
        m = mat("tent%s%d" % (color, lit), srgb(color), 0.9, 0.9 if lit else 0.0)
        dk = mat("tentd%s%d" % (color, lit), [c * 0.55 for c in srgb(color)], 0.9, 0.5 if lit else 0.0)
        w, d, h = 1.35, 1.5, 2.1
        poly([(-w, -d, 0), (w, -d, 0), (0, -d, h), (-w, d, 0), (w, d, 0), (0, d, h)],
             [(0, 3, 5, 2), (1, 2, 5, 4), (3, 4, 5)], m, root)
        poly([(-w, -d + .02, 0), (0, -d + .02, h), (-0.45, -d + .02, 0)], [(0, 1, 2)], m, root)
        poly([(w, -d + .02, 0), (0, -d + .02, h), (0.45, -d + .02, 0)], [(0, 1, 2)], m, root)
        poly([(-.6, -d + .06, 0), (.6, -d + .06, 0), (0, -d + .06, h * .97)], [(0, 1, 2)], dk, root)

    def campfire(root):
        for a in range(3):
            rod((math.cos(a * 2.1) * .5, math.sin(a * 2.1) * .5, .08), (-math.cos(a * 2.1) * .3, -math.sin(a * 2.1) * .3, .25),
                .08, M("#5a3a22"), root)
        for c, s, z in (("#ff6a1f", .32, .45), ("#ffb52e", .2, .6)):
            fl = cyl(s, s * 3, (0, 0, z), M(c, .5, 1.6), parent=root, n=8, r2=0.02)
            for f in range(1, N + 1, 3):
                k = 1 + 0.18 * math.sin(f * 1.3 + z * 9)
                key(fl, f, scl=(1, 1, k))
        x, y, z = root.location
        light("POINT", (x, y - 0.4, z + 1.2), 160, "#ff9a4a", 0.4)

    def backpack(root):
        box("bp", (0.9, 0.5, 1.1), (0, 0, 0.55), M("#3b6fb6"), parent=root, bevel=0.1)
        box("bpp", (0.65, 0.18, 0.45), (0, -0.3, 0.35), M("#2d5690"), parent=root, bevel=0.05)
        box("bph", (0.3, 0.06, 0.12), (0, 0, 1.15), M("#22252c"), parent=root)

    def candy(root):
        cs = ["#e8344a", "#ffd34d", "#5fd0e6", "#8d5fd3", "#6fdc6f", "#ff8ac0"]
        for i in range(26):
            x, y = rnd.uniform(-1.5, 1.5), rnd.uniform(-0.9, 0.5)
            c = M(cs[i % 6], .3)
            if i % 3:
                box("cd", (.22, .16, .14), (x, y, .07), c, parent=root, bevel=.03).rotation_euler = (0, 0, i)
            else:
                rod((x, y, 0), (x + .1, y, .55), .02, M("#ffffff"), root)
                cyl(.2, .07, (x + .12, y, .7), c, (math.pi / 2, 0, 0), root)

    def ladder(root):
        for x in (-.35, .35):
            rod((x, 0, 0), (x, .8, 4.2), .05, M("#d9b13b"), root)
        for i in range(9):
            t = (i + .7) / 9.5
            rod((-.35, .8 * t, 4.2 * t), (.35, .8 * t, 4.2 * t), .035, M("#d9b13b"), root)

    def flashlight(root):
        cyl(.07, .4, (0, 0, 0), M("#2b2f38"), parent=root)
        cyl(.08, .14, (0, 0, .26), M("#ffd34d"), parent=root, r2=.13)
        cyl(.12, .02, (0, 0, .34), M("#fff6d0", .3, 6), parent=root)

    def pencil(root):
        cyl(.035, .5, (0, 0, .2), M("#f2b92f"), parent=root, n=6)
        cyl(.005, .1, (0, 0, -.1), M("#e8c99a"), parent=root, r2=.035)

    def tag(root, s="$100"):
        box("tg", (1.0, .05, .5), (0, 0, 0), M("#ffd34d"), parent=root, bevel=.03)
        text(s, .32, (0, -.04, 0), M("#b3201d"), parent=root)

    # ---- more props (batch 1)
    def pizza(root, r=.9, cut=True):
        cyl(r, .09, (0, 0, .05), M("#c98a45"), parent=root, n=32)
        cyl(r * .88, .1, (0, 0, .06), M("#f3c552"), parent=root, n=32)
        for i in range(max(4, int(r * 11))):
            a, d = i * 2.4, r * .74 * math.sqrt((i + .5) / max(4, int(r * 11)))
            cyl(.1, .03, (d * math.cos(a), d * math.sin(a), .12), M("#c4342b"), parent=root, n=12)
        if cut:
            for i in range(4):
                box("cut", (r * 1.95, .02, .02), (0, 0, .11), M("#b5722e"), parent=root).rotation_euler = (0, 0, i * math.pi / 4)

    def table(root, w=2.6, d=1.2, h=1.1, color="#8a5a33"):
        box("tt", (w, d, .1), (0, 0, h), M(color), parent=root, bevel=.02)
        for x in (-1, 1):
            for y in (-1, 1):
                box("tl", (.1, .1, h), (x * (w / 2 - .12), y * (d / 2 - .12), h / 2), M("#4a3423"), parent=root)

    def block(root, size=(1, 1, 1), color="#888888", emit=0, bevel=0):
        box("bk", size, (0, 0, size[2] / 2), M(color, .8, emit), parent=root, bevel=bevel)

    def tree(root, h=3.0, r=2.6, color="#4f9a3c"):
        box("tk", (.6, .6, h), (0, 0, h / 2), M("#6b4630"), parent=root)
        box("lf", (r, r, r * .85), (0, 0, h + r * .3), M(color), parent=root, bevel=.1)
        box("lf", (r * .65, r * .65, r * .6), (.2, 0, h + r * .95), M(color), parent=root, bevel=.1)

    def treehouse(root):
        box("tk", (1.3, 1.3, 7), (0, .6, 3.5), M("#6b4630"), parent=root)
        for x, y, z, r in ((0, 1, 8.2, 4.4), (-2.3, 1.2, 7, 2.8), (2.3, 1.2, 7.2, 2.8)):
            box("lf", (r, r * .8, r * .7), (x, y, z), M("#4f9a3c"), parent=root, bevel=.15)
        box("dk", (4.2, 3, .2), (0, -.3, 3.1), M("#8a5a33"), parent=root)
        box("hs", (3.2, 2.1, 2), (0, 0, 4.2), M("#c08a52"), parent=root)
        for z in (3.6, 4.1, 4.6):
            box("pl", (3.24, 2.14, .03), (0, 0, z), M("#8a5a33"), parent=root)
        box("dr", (.8, .06, 1.4), (-.7, -1.08, 3.9), M("#5a3a22"), parent=root)
        box("wn", (.8, .06, .7), (.75, -1.08, 4.4), M("#ffe9a8", .4, 1.0), parent=root)
        rf = G["prism_roof"]("rf", 3.8, 2.7, 1.1, (0, 0, 5.2), M("#b4473b"))
        rf.parent = root
        for x in (-.95, -.45):
            rod((x, -2.6, 0), (x, -1.7, 3.2), .05, M("#d9b13b"), root)
        for i in range(8):
            t = (i + .6) / 8
            rod((-.95, -2.6 + .9 * t, 3.2 * t), (-.45, -2.6 + .9 * t, 3.2 * t), .035, M("#d9b13b"), root)

    def bulldozer(root):
        Y, K = M("#f2b41f", .5), M("#22242a")
        box("bd", (2.2, 3, 1.2), (0, .6, 1.3), Y, parent=root, bevel=.08)
        box("cab", (1.7, 1.4, 1.5), (0, 1.3, 2.6), Y, parent=root, bevel=.06)
        box("gl", (1.4, .05, .9), (0, .58, 2.7), M("#8fc3dd", .15), parent=root)
        for x in (-1.25, 1.25):
            box("tr", (.6, 3.4, 1), (x, .6, .5), K, parent=root, bevel=.2)
        box("bl", (3.6, .25, 1.4), (0, -1.6, .8), M("#c9ced6", .35), parent=root, bevel=.05)
        for x in (-.7, .7):
            box("ey", (.3, .06, .3), (x, -.93, 1.5), M("#fff2c6", .4, 2), parent=root)
            rod((x, -.9, .8), (x, -1.6, .8), .1, K, root)

    def coin(root, face="H", r=.5):
        cyl(r, .1, (0, 0, 0), M("#e8b12f", .3), (math.pi / 2, 0, 0), root, n=32)
        ring(r * .9, .03, (0, -.06, 0), M("#b8841a", .4), root)
        text(face, r * 1.1, (0, -.06, 0), M("#7a5510"), parent=root)
        text(face, r * 1.1, (0, .06, 0), M("#7a5510"), rot=(math.pi / 2, 0, math.pi), parent=root)

    def cake(root, splat=False):
        if splat:
            cyl(.9, .06, (0, 0, .04), M("#5a3420"), parent=root, n=14)
            for i in range(9):
                box("cr", (.25, .22, .16), (rnd.uniform(-.8, .8), rnd.uniform(-.7, .7), .1), M(rnd.choice(["#5a3420", "#ff9ec4", "#f7e6d0"])), parent=root, bevel=.04)
            return
        cyl(.55, .4, (0, 0, .2), M("#5a3420"), parent=root)
        cyl(.57, .12, (0, 0, .42), M("#ff9ec4"), parent=root)
        for i in range(5):
            a = i * 2 * math.pi / 5
            cyl(.035, .25, (.35 * math.cos(a), .35 * math.sin(a), .58), M("#7ec8ea"), parent=root, n=8)
            cyl(.04, .1, (.35 * math.cos(a), .35 * math.sin(a), .75), M("#ffb52e", .5, 3), parent=root, n=8, r2=.01)

    def goat(root, hat=False, color="#f1eee6"):
        W, D = M(color), M("#3a3230")
        b = box("gb", (.62, 1.15, .6), (0, .1, .85), W, parent=root, bevel=.08)
        for x in (-.2, .2):
            for y in (-.3, .5):
                box("gl", (.15, .15, .6), (x, y, .3), D, parent=root)
        h = empty("gh", (0, -.6, 1.3), root)
        box("hd", (.42, .5, .45), (0, 0, 0), W, parent=h, bevel=.06)
        box("sn", (.28, .2, .25), (0, -.32, -.08), M("#e3b9a6"), parent=h, bevel=.04)
        box("bdg", (.12, .1, .28), (0, -.22, -.34), D, parent=h)
        for x in (-1, 1):
            box("ear", (.28, .08, .12), (x * .32, .05, .1), D, parent=h)
            rod((x * .1, 0, .2), (x * .2, .18, .55), .045, M("#8d7f6a"), h)
            box("ge", (.09, .03, .13), (x * .13, -.26, .08), M("#16181d", .3), parent=h)
        box("tl", (.1, .2, .1), (0, .75, 1.1), D, parent=root)
        if hat:
            cyl(.36, .05, (0, .05, .27), M("#17181c"), parent=h)
            cyl(.24, .45, (0, .05, .5), M("#17181c"), parent=h)
            cyl(.25, .09, (0, .05, .34), M("#d6312f"), parent=h)
        ph = rnd.uniform(0, 6)
        for f in range(1, N + 1, 3):
            key(h, f, rot=(.12 * math.sin(f * .5 + ph), 0, .15 * math.sin(f * .13 + ph)))

    def fence(root, w=6, d=6, color="#c08a52"):
        m = M(color)
        for i in range(int(w) + 1):
            for y in (-d / 2, d / 2):
                box("fp", (.12, .12, 1.0), (-w / 2 + w * i / int(w), y, .5), m, parent=root)
        for i in range(1, max(1, int(d))):
            for x in (-w / 2, w / 2):
                box("fp", (.12, .12, 1.0), (x, -d / 2 + d * i / int(d), .5), m, parent=root)
        for z in (.45, .85):
            for y in (-d / 2, d / 2):
                box("fr", (w, .06, .1), (0, y, z), m, parent=root)
            for x in (-w / 2, w / 2):
                box("fr", (.06, d, .1), (x, 0, z), m, parent=root)

    def robot(root, cake_on=False, eyes="#5fe0ff"):
        S, D = M("#aeb5bf", .4), M("#5b6370", .5)
        for x in (-.4, .4):
            cyl(.22, .16, (x, 0, .22), M("#17181c"), (0, math.pi / 2, 0), root)
        cyl(.52, 1.15, (0, 0, .95), S, parent=root, r2=.6)
        for z in (.55, .95, 1.35):
            ring(.58, .03, (0, 0, z), D, root, (0, 0, 0))
        cyl(.64, .1, (0, 0, 1.57), D, parent=root)
        hd = box("rh", (.85, .65, .55), (0, 0, 1.98), S, parent=root, bevel=.08)
        for x in (-.2, .2):
            box("re", (.2, .05, .2), (x, -.33, .04), M(eyes, .4, 2.5), parent=hd)
        box("rm", (.4, .04, .05), (0, -.33, -.16), D, parent=hd)
        rod((0, 0, .27), (0, 0, .6), .02, D, hd)
        cyl(.07, .1, (0, 0, .62), M("#d6312f", .4, 1.5), parent=hd)
        for x in (-.72, .72):
            rod((x, 0, 1.35), (x * .75, -.85, 1.2), .07, D, root)
        text("GARY", .22, (0, -.6, 1.12), M("#22242a"), parent=root)
        if cake_on:
            box("ty", (1.2, .8, .06), (0, -1.05, 1.24), M("#eef0f3"), parent=root)
            c2 = empty("ck", (0, -1.05, 1.27), root)
            cake(c2)

    def chest(root, open_=True, gold=False):
        W = M("#7a4b2c")
        box("cb", (1.5, .95, .7), (0, 0, .35), W, parent=root, bevel=.03)
        for x in (-.6, .6):
            box("cs", (.14, .98, .72), (x, 0, .35), M("#d9b13b", .35), parent=root)
        l = box("cl", (1.5, .14, .95), (0, .5, 1.1), W, parent=root, bevel=.03) if open_ else box("cl", (1.52, .97, .3), (0, 0, .85), W, parent=root, bevel=.08)
        if open_:
            box("in", (1.3, .75, .02), (0, 0, .71), M("#2a1a10"), parent=root)
        if gold:
            box("gd", (1.2, .7, .25), (0, 0, .75), M("#f2b01e", .35), parent=root, bevel=.1)

    def lantern(root, energy=130):
        box("lb", (.3, .3, .06), (0, 0, .03), M("#22242a"), parent=root)
        box("lg", (.22, .22, .36), (0, 0, .24), M("#ffd88a", .4, 5), parent=root)
        box("lt", (.32, .32, .08), (0, 0, .46), M("#22242a"), parent=root)
        d = bpy.data.lights.new("l", "POINT")
        d.energy, d.color, d.shadow_soft_size = energy, srgb("#ffbf6a"), .25
        o = bpy.data.objects.new("l", d)
        o.location = (0, -.45, .5)
        link(o, root)

    def shovel(root):
        rod((0, 0, .5), (0, 0, 1.8), .045, M("#8a5a33"), root)
        box("sb", (.4, .06, .55), (0, 0, .3), M("#9aa2ad", .4), parent=root, bevel=.02)

    def mound(root):
        cyl(.9, .5, (0, 0, .25), M("#6b4a30"), parent=root, n=12, r2=.25)
        cyl(.7, .03, (1.3, -.3, .02), M("#2e1d12"), parent=root, n=16)

    def house(root, color="#cfe0ee", door="#6b4430"):
        box("hw", (6, 4, 4.4), (0, 2, 2.2), M(color), parent=root)
        rf = G["prism_roof"]("rf", 6.8, 4.8, 2.4, (0, 2, 4.4), M("#55606e"))
        rf.parent = root
        box("hd", (1.5, .1, 2.7), (0, -.03, 1.35), M(door), parent=root)
        cyl(.08, .1, (.55, -.12, 1.3), M("#e8b12f", .3), (math.pi / 2, 0, 0), root)
        for x in (-2, 2):
            box("hn", (1.1, .08, 1.2), (x, -.03, 2.3), M("#ffe9a8", .4, .8 if night else .1), parent=root)

    def book(root, color="#8a2f2f"):
        box("bk", (.9, .22, 1.2), (0, 0, .6), M(color), parent=root, bevel=.02)
        box("pg", (.82, .16, 1.1), (.05, 0, .6), M("#f7f2df"), parent=root)

    def helmet(root):
        n = 9
        for i in range(n):
            a0, a1 = i / n * math.pi / 2, (i + 1) / n * math.pi / 2
            h = .62 * (math.sin(a1) - math.sin(a0))
            cyl(.55 * math.cos(a0), h, (0, 0, .62 * math.sin(a0) + h / 2), M("#f0b020", .3), parent=root, n=28, r2=max(.01, .55 * math.cos(a1)))
        for x in (-.2, 0, .2):
            box("vt", (.07, .75, .5), (x, 0, .34 - abs(x) * .3), M("#c4801a", .4), parent=root, bevel=.02)
        cyl(.57, .09, (0, 0, .05), M("#22242a"), parent=root, n=28)
        box("vz", (.7, .35, .06), (0, -.5, .08), M("#c98a1c", .3), parent=root, bevel=.02)

    def balloons(root):
        for i, c in enumerate(("#e8344a", "#3b8fd6", "#ffd34d", "#6fdc6f")):
            x = (i - 1.5) * .4
            rod((0, 0, 0), (x, 0, 1.6 + .2 * (i % 2)), .012, M("#ffffff"), root)
            box("bl", (.4, .4, .48), (x, 0, 1.85 + .2 * (i % 2)), M(c, .3), parent=root, bevel=.16)

    def donut(root):
        ring(.28, .14, (0, 0, .14), M("#d9a05a"), root, (0, 0, 0))
        ring(.28, .125, (0, 0, .19), M("#ff8ac0"), root, (0, 0, 0))

    def pool(root, w=7, d=5):
        box("pe", (w + .6, d + .6, .08), (0, 0, .04), M("#e9eef0"), parent=root)
        box("pw", (w, d, .04), (0, 0, .09), M("#2f9fd6", .1, .15), parent=root)

    def statue(root):
        box("sb", (2.2, 2.2, 1.4), (0, 0, .7), M("#a8a39a"), parent=root)
        cyl(1.1, .25, (0, 0, 2.6), M("#c9a23a", .35), (math.pi / 2, 0, 0), root, n=32)
        text("H", 1.3, (0, -.14, 2.6), M("#7a5510"), parent=root)

    def apostrophe(root):
        cyl(.04, .5, (0, 0, .25), M("#f2b01e", .3, .5), (0, math.radians(12), 0), root, r2=.17)

    PROPS = {"apostrophe": apostrophe, "pizza": pizza, "table": table, "block": block, "tree": tree, "treehouse": treehouse, "bulldozer": bulldozer,
             "coin": coin, "cake": cake, "goat": goat, "fence": fence, "robot": robot, "chest": chest, "lantern": lantern,
             "shovel": shovel, "mound": mound, "house": house, "book": book, "helmet": helmet, "balloons": balloons,
             "donut": donut, "pool": pool, "statue": statue, "shelf": lambda root, w=3: setattr(shelves(0, 0, w), "parent", root),
             "bike": bike, "jar": jar, "bills": bills, "receipt": receipt, "tvbox": tvbox, "cart": cart, "tent": tent,
             "campfire": campfire, "backpack": backpack, "candy": candy, "ladder": ladder, "flashlight": flashlight,
             "pencil": pencil, "tag": tag}

    def put(p, parent=None):
        p = dict(p) if isinstance(p, dict) else {"type": p}
        k = p.pop("type")
        if k == "panel":
            return panel(p, parent)
        pos, rot, s, drop = p.pop("pos", (0, 0, 0)), p.pop("rot", 0), p.pop("scale", 1), p.pop("drop", None)
        tilt = p.pop("tilt", (0, 0))
        move, spin, hop = p.pop("move", None), p.pop("spin", 0), p.pop("hop", 0)   # metres over the beat, turns/s, height
        root = empty(k, pos, parent)
        root.rotation_euler = (math.radians(tilt[0]), math.radians(tilt[1]), math.radians(rot))
        root.scale = (s, s, s)
        PROPS[k](root, **p)
        if move or spin or hop:
            r0 = tuple(root.rotation_euler)
            for f in range(1, N + 1):
                u, t = (f - 1) / max(1, N - 1), (f - 1) / FPS
                m = [q * u for q in (move or (0, 0, 0))]
                key(root, f, loc=(pos[0] + m[0], pos[1] + m[1], pos[2] + m[2] + hop * abs(math.sin(math.pi * 2.2 * t + pos[0]))),
                    rot=(r0[0] + (2 * math.pi * spin * t if k == "coin" else 0), r0[1],
                         r0[2] + (0 if k == "coin" else 2 * math.pi * spin * t)))
        if drop is not None:  # falls to the floor at this fraction of the beat
            f0 = max(2, int(drop * N))
            key(root, 1, loc=pos)
            key(root, f0, loc=pos, rot=tuple(root.rotation_euler))
            key(root, f0 + 6, loc=(pos[0], pos[1] - .3, .1), rot=(math.radians(-14), math.radians(12), 0))
        return root

    # ------------------------------------------------------------ sets
    def shelves(x, y, w, rot=0):
        r = empty("shelf", (x, y, 0))
        r.rotation_euler = (0, 0, math.radians(rot))
        box("sb", (w, .1, 3.4), (0, .45, 1.7), M("#d5d8dd"), parent=r)
        cs = ["#c44b3d", "#3b6fb6", "#e0a33a", "#3f8f5a", "#7b4fa8", "#2f9c9c", "#e27aa4", "#f1e6cf"]
        for z in (.15, 1.15, 2.15, 3.1):
            box("sh", (w, .9, .08), (0, 0, z), M("#eef0f3"), parent=r)
            if z < 3:
                xx = -w / 2 + .35
                while xx < w / 2 - .25:
                    bw, bh = rnd.uniform(.35, .65), rnd.uniform(.4, .8)
                    box("pr", (bw, .55, bh), (xx, -.05, z + .04 + bh / 2), M(rnd.choice(cs)), parent=r)
                    xx += bw + .08
        return r

    def store_room():
        ambient("#fff4e2", .75)
        box("floor", (26, 34, .1), (0, 6, -.05), M("#e4e1d8", .5))
        for i in range(-6, 7):
            box("t", (.03, 34, .005), (i * 2, 6, .003), M("#c8c4b8"))
        for i in range(-5, 12):
            box("t", (26, .03, .005), (0, i * 2, .003), M("#c8c4b8"))
        box("back", (26, .2, 8), (0, 15, 4), M("#cfe0ee"))
        box("stripe", (26, .1, .9), (0, 14.85, 6), M("#d6312f"))
        for s in (-1, 1):
            box("side", (.2, 34, 8), (s * 11, 6, 4), M("#e9eef0"))
        light("AREA", (0, 0, 9), 900, "#fff3dd", 9)
        light("AREA", (0, 9, 9), 600, "#fff3dd", 9)

    BAN = opts.get("banner", ["50% OFF", "+ EXTRA 50% OFF", "at the register"])

    def banner(loc, w=9.0, rot=0):
        r = empty("ban", loc)
        r.rotation_euler = (0, 0, math.radians(rot))
        h = .5 + .95 * len(BAN)
        box("bn", (w, .08, h), (0, 0, 0), M("#ffd34d", .8, .25 if night else 0), parent=r)
        for z in (-h / 2, h / 2):
            box("be", (w, .1, .12), (0, -.01, z), M("#d6312f"), parent=r)
        for i, l in enumerate(BAN):
            text(l, min(1.05, (w - .7) / (.68 * len(l))), (0, -.06, h / 2 - .72 - .95 * i),
                 M("#b3201d", .7, .3 if night else 0), parent=r)
        return r

    def storefront():
        if night:
            ambient("#1c2a55", .75, .5, "#9db8ff")
        ground = "#e9eef5" if snow else "#74777d"
        box("lot", (90, 80, .1), (0, 0, -.05), M(ground, .95))
        if not snow:
            for x in range(-12, 13, 4):
                box("ln", (.14, 5, .01), (x, -6, .005), M("#f4f1ea"))
        box("wk", (30, 3, .14), (0, 7.5, .07), M("#c9c4ba"))
        box("wallL", (10.4, 1, 8), (-8.2, 9.6, 4), M("#efe7d6"))
        box("wallR", (10.4, 1, 8), (8.2, 9.6, 4), M("#efe7d6"))
        box("wallT", (6.2, 1, 4.6), (0, 9.6, 5.7), M("#efe7d6"))
        box("top", (27.4, 1.6, .7), (0, 9.4, 8.2), M("#d6312f"))
        box("inside", (6.0, .1, 3.6), (0, 11.5, 1.8), M("#fff0c9", .6, .9))
        box("name", (14, .3, 1.7), (0, 9.0, 9.4), M("#d6312f", .6))
        text("MEGA MART", 1.55, (0, 8.8, 9.4), M("#ffffff", .5, .8 if night else .2))
        # sliding doors
        f0 = int(opts["doors_open"] * N) if "doors_open" in opts else None
        for s in (-1, 1):
            d = empty("door", (s * 1.5, 9.2, 0))
            box("dg", (2.9, .1, 3.3), (0, 0, 1.68), M("#8fc3dd", .15, .25 if night else 0), parent=d)
            for x in (-1.42, 1.42):
                box("df", (.12, .16, 3.4), (x, 0, 1.7), M("#30343c"), parent=d)
            if f0 is not None:
                key(d, max(1, f0), loc=(s * 1.5, 9.2, 0))
                key(d, f0 + 12, loc=(s * 4.3, 9.2, 0))
        # display windows, the red bike on the right
        for s in (-1, 1):
            box("wn", (5.2, .1, 3.0), (s * 7.6, 9.05, 2.1), M("#fff0c9", .6, .5 if night else .1))
            for x in (-2.6, 0, 2.6) if s < 0 else (-2.6, 2.6):
                box("wf", (.14, .24, 3.2), (s * 7.6 + x, 8.98, 2.1), M("#30343c"))
            for z in (.55, 3.65):
                box("wf", (5.4, .24, .14), (s * 7.6, 8.98, z), M("#30343c"))
        put({"type": "bike", "pos": (7.6, 8.75, .75), "scale": 1.15})
        put({"type": "tag", "pos": (9.0, 8.5, 3.1)})
        banner((0, 8.9, 5.7), 10.5)
        for i in range(3):
            put({"type": "tvbox", "pos": (-9.2 + i * 1.7, 8.8, .7), "scale": .7})
        for x in (-13, 13, -17, 17):
            box("tr", (.6, .6, 3), (x, 8, 1.5), M("#7a5133"))
            box("lf", (3, 3, 3), (x, 8, 4.2), M("#e9eef5" if snow else "#4f9a3c"))
        if opts.get("tents"):
            cs = ["#e2762f", "#3b6fb6", "#3f8f5a", "#b0408f", "#d9b13b", "#2f9c9c"]
            for i in range(int(opts["tents"])):
                put({"type": "tent", "pos": (-7.2 + 2.95 * (i % 6), 4.6 - 4.4 * (i // 6), 0), "color": cs[i % 6], "lit": night})
        if night:
            light("AREA", (0, 5, 8), 420, "#ffd9a0", 6, (math.radians(-15), 0, 0))
            light("AREA", (2, -8, 7), 330, "#a9c0ff", 5, (math.radians(35), 0, 0))

    def do_snow():
        W = M("#ffffff", .9, .5)
        for i in range(110):
            x, y, z = rnd.uniform(-9, 9), rnd.uniform(-9, 8), rnd.uniform(0, 9)
            s = rnd.uniform(.05, .1)
            o = box("sn", (s, s, s), (x, y, z), W)
            key(o, 1, loc=(x, y, z))
            key(o, N, loc=(x + .5, y, z - 1.5 * N / FPS))

    def tent_inside():
        ambient("#131a35", .35)
        c, d = mat("fab", srgb("#e2762f"), .9), mat("fab2", srgb("#b9551c"), .9)
        w, h, y0, y1 = 3.1, 4.6, -3.2, 3.4
        poly([(-w, y0, 0), (0, y0, h), (0, y1, h), (-w, y1, 0)], [(0, 1, 2, 3)], c)
        poly([(w, y0, 0), (0, y0, h), (0, y1, h), (w, y1, 0)], [(0, 1, 2, 3)], c)
        poly([(-w, y1, 0), (w, y1, 0), (0, y1, h)], [(0, 1, 2)], d)
        box("zip", (.05, .03, h * .95), (0, y1 - .03, h * .47), M("#5b2a10"))
        for s in (-1, 1):  # seams + poles
            for y in (-2.4, .2, 2.8):
                rod((s * (w - .06), y, 0), (s * .04, y, h - .08), .035, M("#8a3f15"))
        rod((0, y0, h - .08), (0, y1, h - .08), .04, M("#8a3f15"))
        box("fl", (7, 8, .06), (0, 0, -.03), M("#4b5563", .95))
        box("bag", (1.5, 3.6, .3), (-1.5, 1.2, .15), M("#2f6f9c"), bevel=.1)
        box("pil", (1.2, .7, .32), (-1.5, 2.6, .4), M("#f1efe8"), bevel=.1)
        put({"type": "backpack", "pos": (1.7, 2.0, 0), "scale": .85, "rot": -15})
        cyl(.13, .35, (0, .8, 3.5), M("#ffe9b0", .4, 7))
        rod((0, .8, 3.65), (0, .8, 4.5), .012, M("#222222"))
        box("clk", (.95, .25, .45), (1.75, .9, .23), M("#1b1d24"))
        text("2:00 AM", .19, (1.75, .76, .24), M("#ff4a3a", .5, 4))
        light("POINT", (0, .3, 3.0), 120, "#ffc56e", .3)
        light("POINT", (0, -1.7, .7), 28, "#fff1c4", .2)

    def bedroom():
        ambient("#fff1dc", .6)
        box("fl", (12, 12, .1), (0, 1, -.05), M("#b98a5e"))
        box("rug", (4.6, 3.2, .03), (0, -.4, .015), M("#3b6fb6", .95))
        box("wl", (12, .2, 7), (0, 4, 3.5), M("#a9cfd6"))
        for s in (-1, 1):
            box("ws", (.2, 12, 7), (s * 4.6, 1, 3.5), M("#9cc3cb"))
        box("bed", (2.4, 3.6, .7), (-3.1, 2.0, .35), M("#e9eef0"), bevel=.08)
        box("blk", (2.45, 2.4, .2), (-3.1, 1.4, .75), M("#2e7d5b"), bevel=.08)
        box("plw", (1.6, .7, .3), (-3.1, 3.2, .85), M("#ffffff"), bevel=.1)
        box("dsk", (2.3, 1.2, .14), (3.0, 3.1, 1.5), M("#8a5a33"))
        for x in (2.0, 4.0):
            box("dl", (.14, 1.0, 1.45), (x, 3.1, .72), M("#6d4526"))
        box("pst", (3.0, .05, 2.5), (.1, 3.86, 4.0), M("#fdf6e3"))
        put({"type": "bike", "pos": (.1, 3.72, 3.05), "scale": .85})
        text("MY BIKE", .42, (.1, 3.8, 4.95), M("#d6312f"))
        box("win", (1.5, .06, 1.7), (3.2, 3.87, 4.2), M("#bfe3ff", .3, .8))
        light("AREA", (0, -2, 7), 420, "#ffe9c8", 5)

    def bus():
        ambient("#eaf3ff", .8)
        box("fl", (4.6, 16, .1), (0, 4, -.05), M("#4b4f57"))
        for s in (-1, 1):
            box("lw", (.15, 16, 1.7), (s * 2.3, 4, .85), M("#f2b92f"))
            box("uw", (.15, 16, .7), (s * 2.3, 4, 3.55), M("#f2b92f"))
            for y in range(-3, 13, 2):
                box("pw", (.17, .2, 1.6), (s * 2.3, y, 2.5), M("#2c2f36"))
        box("cl", (4.6, 16, .1), (0, 4, 3.9), M("#f4f1ea"))
        box("bk", (4.6, .1, 3.9), (0, 11, 1.95), M("#f2b92f"))
        box("bw", (2.6, .05, 1.1), (0, 10.9, 2.6), M("#bfe3ff", .3, .6))
        for y in (.55, 3.0, 5.4, 7.8):
            for x, w in ((-1.0, 2.1), (1.65, 1.0)) if y == .55 else ((-1.35, 1.5), (1.35, 1.5)):
                box("sc", (w, .9, .25), (x, y - .5, .62), M("#2f5d46"), bevel=.05)
                box("sb", (w, .2, 1.5), (x, y, 1.35), M("#37704f"), bevel=.05)
        for i in range(14):  # trees rushing by outside
            for s in (-1, 1):
                x, y = s * rnd.uniform(5, 8), i * 2.4 - 8
                t = box("tr", (1.6, 1.6, 4), (x, y, 2), M(rnd.choice(["#4f9a3c", "#5fae46", "#3f8a35"])))
                key(t, 1, loc=(x, y, 2))
                key(t, N, loc=(x, y + 6 * N / FPS, 2))
        light("AREA", (0, -3, 3.4), 130, "#fff6e4", 2.5, (math.radians(40), 0, 0))

    def aisle():
        store_room()
        for y in (0, 5, 10):
            shelves(-4.6, y, 4.6, 90)
            shelves(4.6, y, 4.6, -90)
        banner((0, 14.6, 5.2), 9)
        if opts.get("bike", True):
            cyl(1.5, .35, (0, 9.5, .17), M("#d6312f"))
            put({"type": "bike", "pos": (0, 9.5, .35), "scale": 1.1})
            put({"type": "tag", "pos": (0, 9.0, 3.0), "scale": 1.3})

    def register():
        store_room()
        for x in (-7, -2.4, 2.4, 7):
            shelves(x, 9, 4.2)
        banner((0, 14.6, 5.6), 9)
        # counter runs left-right behind the customers, screen above it faces the camera
        box("ct", (6.4, 1.2, 1.25), (0, 2.6, .62), M("#f1efe8"), bevel=.04)
        box("ctt", (6.6, 1.35, .12), (0, 2.6, 1.3), M("#3a3f49", .4))
        box("ctr", (6.4, .05, .3), (0, 1.97, .8), M("#d6312f"))
        box("pole", (.16, .16, 2.4), (0, 2.9, 2.5), M("#30343c"))
        sc = dict({"style": "screen", "pos": (0, 2.7, 4.05), "w": 3.5, "size": .5, "lines": ["RED BIKE $100", "TOTAL: ?"],
                   "highlight": "TOTAL: ?"}, **opts.get("screen", {}))
        panel(sc)
        if opts.get("counter_bike", True):
            put({"type": "bike", "pos": (0, 1.3, 0), "scale": 1.0})

    def room():
        """Any indoor place: set_opts wall, floor, accent (colours), dim (0-1), depth. Furnish it with props."""
        dim, yb = opts.get("dim", 0), opts.get("depth", 4.5)
        ambient("#fff1dc", .75 * (1 - dim) + .06)
        W, F = opts.get("wall", "#a9cfd6"), opts.get("floor", "#b98a5e")
        box("fl", (18, 24, .1), (0, 0, -.05), M(F))
        for i in range(-8, 9):
            box("fp", (.03, 24, .004), (i * 1.05, 0, .003), mat("fp" + F, [c * .8 for c in srgb(F)], .9))
        box("wb", (18, .2, 14), (0, yb, 7), M(W))
        for s in (-1, 1):
            box("ws", (.2, 24, 14), (s * 6, 0, 7), mat("ws" + W, [c * .88 for c in srgb(W)], .9))
        box("bb", (18, .06, .35), (0, yb - .13, .18), M(opts.get("accent", "#f4f1ea")))
        if dim < .9:
            light("AREA", (0, -2, 7.5), 480 * (1 - dim), "#ffe9c8", 5)

    def outdoor():
        """Any outdoor place: set_opts ground (colour), night, snow, rain, dusk, trees (count), woods."""
        if night:
            ambient("#1c2a55", .6, .45, "#9db8ff")
            light("AREA", (2, -8, 8), 260, "#a9c0ff", 5, (math.radians(35), 0, 0))
        elif opts.get("rain"):
            ambient("#8d9bb0", .8, .5, "#c9d6ea")
        elif opts.get("dusk"):
            ambient("#f2a27a", .6, 2.2, "#ffb27a")
        box("gr", (160, 160, .1), (0, 20, -.05), M("#e9eef5" if snow else opts.get("ground", "#6fb04a"), .95))
        cs = ["#4f9a3c", "#5fae46", "#3f8a35"]
        rt = random.Random(5)
        for i in range(int(opts.get("trees", 12))):
            x = rt.choice((-1, 1)) * rt.uniform(6, 16)
            y = rt.uniform(4, 24)
            if opts.get("woods"):
                x, y = rt.uniform(-11, 11), rt.uniform(3.2, 18)
            put({"type": "tree", "pos": (x, y, 0), "h": rt.uniform(2.4, 4.2), "r": rt.uniform(2.2, 3.2), "color": rt.choice(cs)})
        if opts.get("town"):
            for x, c in ((-13, "#f1e6cf"), (-5.5, "#efd2c4"), (5.5, "#cfe0ee"), (13, "#f3e3a6")):
                put({"type": "house", "pos": (x, 13, 0), "color": c})
        if opts.get("rain"):
            R = M("#cfe3ff", .3, .3)
            for i in range(130):
                x, y, z = rnd.uniform(-5, 5), rnd.uniform(-6, 5), rnd.uniform(0, 7)
                o = box("rn", (.02, .02, .45), (x, y, z + 3), R)
                key(o, 1, loc=(x, y, z + 3))
                key(o, N, loc=(x, y, z + 3 - 5 * N / FPS))

    S = {"room": room, "outdoor": outdoor, "storefront": storefront, "tent": tent_inside, "bedroom": bedroom, "bus": bus, "aisle": aisle,
         "register": register, "street": lambda: None}
    if not night and BEAT["set"] in ("storefront", "street", "outdoor"):   # clear blue daytime sky
        G["ramp"].color_ramp.elements[0].position, G["ramp"].color_ramp.elements[1].position = 0.0, .30
    G["EXPOSURE"] = opts.get("exposure", {"tent": .75, "street": .55, "room": .7}.get(BEAT["set"], .85 if night else .6))
    S[BEAT["set"]]()
    if snow:
        do_snow()

    # ------------------------------------------------------------ cast
    paths = {}

    def rig_for(c, i=0):
        who = c.get("who", "npc")
        look = dict(WHO.get(who, {}))
        if who == "npc":
            look = dict(skin=rnd.choice(["#f0c39b", "#d9a273", "#a8704a", "#7a4e30", "#f5d2b0"]), hat=None,
                        top=rnd.choice(["#3f8f5a", "#c44b3d", "#3b6fb6", "#e0a33a", "#7b4fa8", "#2f9c9c", "#d66a8f"]),
                        pants=rnd.choice(["#3d4f6e", "#2a2a30", "#6b5a45"]), long_hair=rnd.random() < .4,
                        hair=rnd.choice(["#3a2618", "#1c1c1c", "#7a4a26", "#b88a4a"]))
        look.update(c.get("look", {}))
        if "scale" in c:
            look["scale"] = c["scale"]
        pos = list(c.get("pos", (0, 0))) + [0]
        pos = pos[:3]
        th = math.radians(c.get("face", 0))
        r = make_character("%s%d" % (who, i), pos, face_dir=th, **look)
        act = c.get("action", "idle")
        paths[who if who != "npc" else "npc%d" % i] = animate(
            r, act, c.get("emotion", "happy" if act == "celebrate" else "focused" if "work" in act else "neutral"),
            tuple(pos), speed=c.get("speed", 1.2), phase=c.get("phase", rnd.uniform(0, 6) if who == "npc" else 0),
            heading=th)
        if who == "mayor":
            HB = M("#17181c", .5)
            cyl(.5, .06, (0, 0, .7), HB, parent=r.head)
            cyl(.33, .6, (0, 0, 1.0), HB, parent=r.head)
            cyl(.34, .12, (0, 0, .8), M("#d6312f"), parent=r.head)
            sash = box("sash", (.2, .5, 1.15), (0, 0, .48), M("#f2c84b"), parent=r.torso)
            sash.rotation_euler = (0, math.radians(38), 0)
            text("MAYOR", .17, (0, -.27, .52), M("#22222a"), rot=(math.pi / 2, math.radians(-52), 0), parent=r.torso)
        h = c.get("hold")
        if h:
            h = dict(h) if isinstance(h, dict) else {"type": h}
            low = act.startswith("sit")
            dflt = {"panel": (0, -1.02, 1.75), "jar": (0, -1.0, 1.35), "tvbox": (0, -1.05, 1.2), "backpack": (0, -1, 1.1)}
            h.setdefault("pos", dflt.get(h["type"], (0, -1.0, 1.72 if not low else 1.6)))
            put(h, r.root)
        return r

    for i, c in enumerate(BEAT.get("cast", [])):
        rig_for(c, i)
    cr = BEAT.get("extras")  # background people: {"n": 8, "area": [x0, x1, y0, y1], "face": 180, "action": "celebrate"}
    for g in (cr if isinstance(cr, list) else [cr] if cr else []):
        x0, x1, y0, y1 = g.get("area", (-6, 6, 2, 6))
        n = int(g.get("n", 8))
        cols = max(1, math.ceil(n / g.get("rows", 2)))
        for i in range(n):
            cx, cy = i % cols, i // cols
            x = x0 + (x1 - x0) * (cx + .5 + (.25 if cy % 2 else -.15)) / cols + rnd.uniform(-.15, .15)
            y = y0 + (y1 - y0) * (cy + .5) / max(1, math.ceil(n / cols)) + rnd.uniform(-.25, .25)
            rig_for(dict({k: v for k, v in g.items() if k in ("action", "emotion", "speed")},
                         who="npc", pos=(x, y), face=g.get("face", 180) + rnd.uniform(-12, 12)), 100 + i)
    for p in BEAT.get("props", []):
        put(p)

    # ------------------------------------------------------------ camera
    sh = BEAT.get("shot", {})
    a = sh.get("from", (0, -9, 2.6))
    b = sh.get("to", a)
    la = sh.get("look", (0, 0, 1.6))
    lb = sh.get("look_to", la)
    path = paths.get(sh.get("follow"))
    cam, target, cam_data = G["cam"], G["target"], G["cam_data"]
    for f in range(1, N + 1):
        u = ease((f - 1) / max(1, N - 1))
        off = [p - q for p, q in zip(path[f - 1], path[0])] if path else (0, 0, 0)
        off = (off[0], off[1], 0)
        s = sh.get("shake", 0)
        jig = [s * math.sin(f * .9 + i * 2.1) for i in range(3)]
        key(cam, f, loc=[p + (q - p) * u + o + j for p, q, o, j in zip(a, b, off, jig)])
        key(target, f, loc=[p + (q - p) * u + o for p, q, o in zip(la, lb, off)])
    cam_data.lens = sh.get("lens", 32)
    cam_data.clip_end = 400
