"""Small helpers for writing directed stories (see batch1.py)."""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__))

def S(f, t, look, look_to=None, lens=30, **k):
    d = {"from": f, "to": t, "look": look, "lens": lens, **k}
    if look_to: d["look_to"] = look_to
    return d
def CL(x=0, y=0, z=2.1): return S([x + .5, y - 5.2, z + .5], [x + .2, y - 4.0, z + .3], [x, y, z], lens=32)
def MD(x=0, y=0, z=1.75): return S([x + .4, y - 7.0, 2.7], [x + .1, y - 5.9, 2.5], [x, y, z])
def WD(x=0, y=0, z=2.0): return S([x - 2.5, y - 10.5, 3.8], [x + .8, y - 9, 3.2], [x, y, z], lens=28)
def LOW(x=0, y=0, z=2.2): return S([x - 1.6, y - 6.2, .7], [x - .8, y - 5.0, .9], [x, y, z], lens=26)
def TOP(x=0, y=0, h=8): return S([x + .4, y - 4.4, h], [x, y - 3.6, h - .9], [x, y - .6, 0], lens=30)
def T(who, x=0, y=0, action="idle", emotion="neutral", face=0, **k):
    return {"who": who, "pos": [x, y] if not isinstance(y, list) else [x] + y, "action": action, "emotion": emotion, "face": face, **k}
def pr(type_, x=0, y=0, z=0, **k): return {"type": type_, "pos": [x, y, z], **k}
def blk(x, y, z, size, color, **k): return pr("block", x, y, z, size=size, color=color, **k)
def panel(lines, hl="", style="paper", x=0, y=1, z=2.3, w=2.7, reveal=None, **k):
    size = min(.52, (w - .35) / (.68 * max(len(l) for l in lines)))
    p = {"type": "panel", "lines": lines, "highlight": hl, "style": style, "pos": [x, y, z], "w": w, "size": round(size, 3),
         "h": round(.5 + max(size, .36) * 1.5 * len(lines), 2), **k}
    if reveal: p["reveal"] = reveal
    return p
def BOARD(x=0, y=1, z=2.3): return S([x + .4, y - 5.4, z + .2], [x + .1, y - 4.8, z + .1], [x, y, z - .35])
def people(n, area, face=0, action="idle", emotion="neutral", rows=2, **k):
    return {"n": n, "rows": rows, "area": area, "face": face, "action": action, "emotion": emotion, **k}

class Story:
    def __init__(self, sid, title, part, last=False, end=None):
        self.sid, self.title, self.part, self.last, self.end, self.beats = sid, title, part, last, end, []
    def b(self, text, loc, shot, cast=(), props=(), extras=None, **k):
        """loc = (set, set_opts, props that always belong to the place)"""
        st, opts, base = loc
        o = dict(opts, **k.pop("opts", {}))
        beat = {"text": text, "set": st, "shot": shot, **k}
        if o: beat["set_opts"] = o
        if cast: beat["cast"] = list(cast)
        if base or props: beat["props"] = list(base) + list(props)
        if extras: beat["extras"] = extras
        self.beats.append(beat)
    def vote(self, name, me, them, loc, y=0, props=(), extras=None):
        who = name.lower()
        tail = "Comment your answer." if self.last else "Comment. Part %s, *coming soon*." % {2: "two", 3: "three"}[self.part + 1]
        self.b(f"So who's right? Me, or *{name}*? {tail}", loc, S([0, y - 7.6, 2.6], [0, y - 6.6, 2.5], [0, y, 1.75]),
               [T("me", -1.05, y, "idle", "focused"), T(who, 1.05, y, "idle", "focused")], props, extras,
               vote={"question": "Who's right?", "left": f"Me: {me}", "right": f"{name}: {them}"})
        self.end = {"loc": loc, "who": who, "y": y}
    def save(self):
        n, (st, opts, base) = self.part + 1, self.end["loc"]
        y = self.end["y"]
        card = {"head": "Free classes, grades 6–8", "sub": "Weekends · link in bio", "button": "Free · link in bio →"} if self.last else \
               {"head": f"Part {n} coming soon", "sub": "Free classes, grades 6–8", "button": f"Follow for Part {n} →"}
        card.update(duration=3, scene={"set": st, "set_opts": opts, "props": list(base), "shot": S([0, y - 9, 2.8], [0, y - 8, 2.7], [0, y, .9], lens=28),
                    "cast": [T("me", -1.1, y, "idle", "happy"), T(self.end["who"], 1.1, y, "celebrate", "happy")]})
        s = {"title": f"{self.title}, part {self.part}", "town_seed": 11, "huss": "clip", "beat_gap": .25, "beats": self.beats, "end_card": card}
        json.dump(s, open(os.path.join(HERE, f"{self.sid}_p{self.part}.json"), "w"), ensure_ascii=False, indent=1)
        print(self.sid, self.part, len(self.beats), "beats", sum(len(b["text"].split()) for b in self.beats), "words", len(json.dumps(s, ensure_ascii=False)), "chars")
