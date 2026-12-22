"""Writes the two Mega Mart stories: python stories/megamart.py"""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__))
def shot(f, t, look, to=None, lens=32, **k):
    d = {"from": f, "to": t, "look": look, "lens": lens, **k}
    if to: d["look_to"] = to
    return d
def P(lines, hl, reveal=None, **k): return dict({"type": "panel", "lines": lines, "highlight": hl, **({"reveal": reveal} if reveal else {})}, **k)
def B(text, set_, sh, cast=(), props=(), extras=None, opts=None, **k):
    b = {"text": text, "set": set_, "shot": sh, **k}
    if cast: b["cast"] = list(cast)
    if props: b["props"] = list(props)
    if extras: b["extras"] = extras
    if opts: b["set_opts"] = opts
    return b
def C(who, pos, action="idle", emotion="neutral", face=0, **k): return {"who": who, "pos": pos, "action": action, "emotion": emotion, "face": face, **k}
NIGHT = {"night": True, "snow": True, "tents": 12}
DAY = {"tents": 6}
CASHIER = C("cashier", [2.1, 4.1], "idle", "neutral", 15)
Q = {"screen": {"lines": ["RED BIKE $100", "TOTAL: ?"], "highlight": "TOTAL: ?"}}
P25 = {"screen": {"lines": ["RED BIKE $100", "TOTAL: $25"], "highlight": "TOTAL: $25"}}
BILLS = {"type": "bills", "pos": [0, -1.05, 1.75]}
STARE = {"n": 8, "rows": 2, "area": [-4.6, 4.6, 5.6, 7.6], "face": 0, "action": "idle", "emotion": "shock"}

p1 = [
B("In this town, half off plus half off means *free*.", "storefront", shot([0, -11, 2.2], [0, -8, 2.4], [0, 4, 4.6], lens=24),
  [C("me", [0, -3.5], "idle")], extras={"n": 10, "rows": 2, "area": [-5.5, 5.5, 1, 4], "face": 180, "action": "celebrate"}),
B("Mega Mart put up a sign. *Fifty percent off*, plus an *extra fifty* at the register.", "storefront", shot([-1, -6, 2.6], [0, -2.5, 4.4], [0, 8.9, 5.6], lens=26),
  extras={"n": 5, "rows": 1, "area": [-3.6, 3.6, 3, 4], "face": 180, "action": "lookup"}),
B("People slept in *tents*. In December. For a *week*.", "storefront", shot([-5, -11, 4.6], [3, -10, 3.6], [-1, 3, 2.6], [1, 3, 2.6], lens=26),
  [C("npc", [-1.9, -2.2], "sit", "sad", 30), C("npc", [1.9, -2.2], "sit", "sad", -30)], [{"type": "campfire", "pos": [0, -3.4, 0]}], opts=NIGHT),
B("I wasn't there for the deal. I was there for *Jay*.", "storefront", shot([0.3, -8.6, 2.5], [0.1, -7.2, 2.4], [0, -3.4, 1.7]),
  [C("me", [-0.9, -3.4], "idle"), C("jay", [0.95, -3.2], "celebrate", "happy")], opts=NIGHT),
B("My best friend. Same bus seat since *first grade*.", "bus", shot([-0.5, -4.6, 2.8], [-0.75, -3.4, 2.6], [-0.95, 0.3, 1.9], lens=28),
  [C("me", [-1.5, -0.1, .88], "sit", "happy", 6, scale=.8), C("jay", [-0.4, -0.1, .88], "sit", "happy", -8, scale=.8)]),
B("For a whole year, he saved for *one thing*.", "bedroom", shot([1.6, -5.4, 2.9], [1.0, -4.0, 2.8], [0, 1.0, 2.35], lens=28),
  [C("jay", [0, 0.6], "hold", "happy", hold={"type": "jar", "fill": .8, "scale": 1.15, "pos": [0, -1.0, 1.0]})]),
B("The red bike in the window. *One hundred dollars*.", "storefront", shot([5.6, -0.5, 2.6], [6.8, 2.0, 2.4], [7.7, 8.8, 2.1], lens=28),
  [C("jay", [6.3, 5.9], "lookup", "love", 180)]),
B("Then he saw *that sign*. And he did something *huge*.", "storefront", shot([1.2, -4.0, 2.2], [0.5, -2.4, 2.3], [0, 1.5, 2.6], [0, 1.5, 2.5], lens=24),
  [C("jay", [0, 1.5], "celebrate", "love")]),
B("He gave his whole savings jar to his *little sister*.", "bedroom", shot([0, -5.6, 2.3], [0, -4.2, 2.1], [0, 0, 1.45], lens=30),
  [C("jay", [-1.05, 0], "give", "happy", 72, hold={"type": "jar", "scale": 1.1, "pos": [0, -1.05, 1.3]}), C("sister", [1.15, 0], "celebrate", "love", -35)]),
B("I won't need it, he said. The bike is *free*.", "bedroom", shot([0.6, -4.2, 2.6], [0.3, -2.9, 2.5], [0, 0.4, 2.3], lens=32),
  [C("jay", [0, 0.4], "celebrate", "happy")]),
B("I had a *bad feeling*.", "storefront", shot([0.5, -7.4, 2.7], [0.2, -6.2, 2.5], [0, -3.2, 2.2], lens=34),
  [C("me", [0, -3.2], "shock", "sad")], opts=NIGHT),
B("See, I'm the kid who checks *every receipt*.", "aisle", shot([0.7, -5.2, 2.3], [0.3, -4.0, 2.2], [0, 0, 1.6], lens=30),
  [C("me", [0, 0], "hold", "focused", hold={"type": "receipt", "L": 1.5, "pos": [0, -1.02, 1.42], "scale": 1.15})], opts={"bike": False}),
B("So at two in the morning, in my *tent*, with a flashlight, I *locked in*.", "tent", shot([1.0, -5.6, 2.5], [0.4, -4.1, 2.1], [0.05, 0, 1.45], lens=27),
  [C("me", [0, 0.2], "sit_work", "focused")],
  [P(["100"], "", style="paper", w=1.3, h=1.0, size=.3, pos=[0, -1.25, .3], tilt=[-62, 0, 0]), {"type": "flashlight", "pos": [-1.15, -1.3, .12], "tilt": [80, 0], "rot": 70}, {"type": "receipt", "pos": [1.0, -1.5, .05], "tilt": [-88, 0], "rot": 25}], huss=True),
B("Half off one hundred. That leaves *fifty*.", "tent", shot([0.4, -4.4, 2.3], [0.1, -3.7, 2.2], [0, -.2, 2.0], lens=30),
  props=[P(["$100", "- $50", "= $50"], "= $50", [0, .3, .6], pos=[0, 0, 2.2], w=2.5, size=.55, tilt=[-8, 0, 2]), {"type": "pencil", "pos": [1.0, -.25, 1.3], "tilt": [0, 35], "scale": 1.5}]),
B("But the extra half comes off the *new* price. Half of fifty is *twenty five*.", "tent", shot([-0.4, -4.4, 2.3], [-0.1, -3.7, 2.2], [0, -.2, 2.0], lens=30),
  props=[P(["$50", "- $25", "= $25"], "= $25", [0, .55, .8], pos=[0, 0, 2.2], w=2.5, size=.55, tilt=[-8, 0, -2]), {"type": "pencil", "pos": [1.0, -.25, 1.3], "tilt": [0, 35], "scale": 1.5}]),
B("Twenty five dollars. And Jay's jar was already *candy*.", "bedroom", shot([0.5, -5.2, 2.5], [0.2, -3.7, 2.0], [0, 0, .95], lens=30),
  [C("sister", [0, 0.2], "celebrate", "happy")], [{"type": "candy", "pos": [0, -.5, 0]}, {"type": "jar", "fill": 0, "pos": [1.15, .1, 0], "scale": 1.1}]),
B("I ran over and told him. He *laughed*.", "storefront", shot([0, -8.8, 2.4], [0.3, -7.2, 2.3], [0, -3.2, 1.7], lens=30),
  [C("me", [-1.05, -3.2], "talk", "shock", 35), C("jay", [1.0, -3.2], "laugh", "happy", -10)], opts=NIGHT),
B("Fifty plus fifty is a *hundred*, he said. A hundred percent off is *zero*.", "storefront", shot([0.3, -9.4, 2.8], [0.1, -8.0, 2.7], [0, -3.4, 2.35], lens=30),
  [C("jay", [0, -3.2], "holdup", "happy", hold=P(["50% + 50%", "= 100% OFF", "= $0"], "= $0", [0, .25, .7], style="cardboard", w=2.7, size=.4, pos=[0, -.3, 3.6]))], opts=NIGHT),
B("Even the *mayor* brought a cart for his *free TV*.", "storefront", shot([-1.6, -8.8, 2.4], [-0.6, -7.2, 2.3], [0, -3, 1.7], lens=28),
  [C("mayor", [0, -2.4], "hold", "happy")], [{"type": "cart", "pos": [0, -4.1, 0], "rot": 0}], opts=NIGHT),
B("Day seven. The doors *opened*.", "storefront", shot([0, -7.5, 3.4], [0, -4.5, 3.0], [0, 9, 3.6], lens=24),
  extras={"n": 10, "rows": 3, "area": [-3.4, 3.4, -1.5, 4.5], "face": 180, "action": "run", "speed": 3.6}, opts={"doors_open": .3}),
B("Jay ran straight for the *red bike*. I ran after *him*.", "aisle", shot([0.2, -8.6, 2.9], [0, -7.8, 2.7], [0, -1.5, 1.9], lens=26, follow="jay", shake=.03),
  [C("jay", [1.0, -1.6], "run", "happy", 180, speed=2.6), C("me", [-1.1, -2.6], "run", "shock", 180, speed=2.6, phase=1)]),
B("I counted my money. Lunch money. Birthday money. *Exactly twenty five dollars*.", "aisle", shot([0.7, -4.8, 2.5], [0.2, -3.5, 2.4], [0, 0, 2.0], lens=32),
  [C("me", [0, 0], "hold", "focused", hold=BILLS)], opts={"bike": False}),
B("We hit the register *together*.", "register", shot([-2.0, -7.6, 2.8], [-0.6, -6.0, 2.7], [0, 1.4, 2.3], lens=26),
  [C("me", [-1.9, .2], "idle", "focused", 150), C("jay", [1.9, .2], "celebrate", "happy", 200), CASHIER], opts=Q),
B("The cashier scanned it. The screen *blinked*.", "register", shot([0.6, -2.6, 3.5], [0.2, -1.2, 3.8], [0, 2.7, 3.7], lens=30), [C("cashier", [1.5, 4.1], "point", "neutral", 40)],
  opts={"screen": {"lines": ["RED BIKE $100", "TOTAL: ?"], "highlight": "TOTAL: ?", "reveal": [0, .45]}}),
B("Jay held out *empty hands*.", "register", shot([-0.5, -5.0, 2.6], [-0.2, -3.9, 2.5], [0, -.6, 1.95], lens=32),
  [C("jay", [0, -.6], "empty", "happy")], extras=STARE, opts=Q),
B("I held out *twenty five dollars*. The whole store went *silent*.", "register", shot([0.5, -5.0, 2.6], [0.2, -3.9, 2.5], [0, -.6, 1.95], lens=32),
  [C("me", [0, -.6], "hold", "focused", hold=BILLS)], extras=STARE, opts=Q),
B("So who's right? Me, or *Jay*? Comment. Part two, *coming soon*.", "register", shot([0, -7.4, 2.5], [0, -6.0, 2.4], [0, -.4, 1.75], lens=30),
  [C("me", [-1.0, -.6], "hold", "focused", hold=BILLS), C("jay", [1.0, -.6], "empty", "happy")], extras=STARE, opts=Q,
  vote={"question": "Who's right?", "left": "Me: $25", "right": "Jay: Free"}),
]
NEW = {"tents": 0, "banner": ["TODAY: UP 50%", "TOMORROW:", "50% OFF"]}
CURB = dict(lens=30)
p2 = [
B("In this town, everyone was sure this bike was *free*.", "register", shot([-1.6, -7.2, 2.9], [0, -5.6, 2.8], [0, 1.4, 2.3], lens=26),
  [C("me", [-2.0, .2], "idle", "focused", 25), C("jay", [2.0, .2], "celebrate", "happy", -15), CASHIER], opts=Q),
B("Jay gave away all his savings for it. I brought *twenty five dollars*.", "register", shot([0, -6.6, 2.5], [0, -5.4, 2.4], [0, -.4, 1.75], lens=30),
  [C("me", [-1.0, -.6], "hold", "focused", hold=BILLS), C("jay", [1.0, -.6], "empty", "happy")], extras=STARE, opts=Q),
B("Then the screen finally *loaded*.", "register", shot([0.3, -2.2, 3.6], [0, -.6, 3.9], [0, 2.7, 3.8], lens=30),
  opts={"screen": {"lines": ["RED BIKE $100", "TOTAL: $25"], "highlight": "TOTAL: $25", "reveal": [0, .55]}}),
B("Jay just *stared* at it.", "register", shot([0.4, -4.4, 2.6], [0.1, -3.2, 2.5], [0, -.4, 2.2], lens=34), [C("jay", [0, -.6], "shock", "sad")], extras=STARE, opts=P25),
B("Behind us, the mayor *dropped* his TV.", "aisle", shot([-0.8, -6.6, 2.5], [-0.3, -5.4, 2.3], [0, 0, 1.6], lens=28),
  [C("mayor", [0, 0], "shock", "sad")], [{"type": "tvbox", "pos": [0, -1.1, 1.3], "drop": .35}], extras={"n": 6, "rows": 1, "area": [-3.2, 3.2, 2.6, 3.4], "face": 0, "action": "shock", "emotion": "neutral"}, opts={"bike": False}),
B("So I put down my money. *All of it*.", "register", shot([-1.0, -3.0, 2.9], [-0.5, -1.7, 2.5], [0, 2.3, 1.75], lens=30), [C("cashier", [-1.0, 3.9], "idle", "happy")],
  [{"type": "bills", "pos": [0, 2.0, 1.72], "scale": 1.7, "tilt": [-15, 0]}], opts=dict(P25, counter_bike=False)),
B("Jay rode that bike home, ringing the bell the *whole way*.", "street", shot([4.6, -6.2, 2.0], [4.0, -5.4, 2.0], [0, 0, 1.75], lens=28, follow="jay"),
  [C("jay", [0, 0, .64], "ride", "happy", 0, speed=3.2, hold={"type": "bike", "pos": [0, -.42, -.6], "rot": -90})], extras={"n": 3, "rows": 3, "area": [-5.8, -4.9, -9, 3], "face": 0, "action": "celebrate"}),
B("I'll pay you back, he said. *Every cent*.", "street", shot([0.4, -6.4, 2.5], [0.2, -5.0, 2.4], [0.1, 0, 1.75], lens=30),
  [C("me", [-1.1, 0], "idle", "happy", 30), C("jay", [1.0, 0], "talk", "happy", -30)], [{"type": "bike", "pos": [.6, 1.1, 0]}]),
B("But the town was *not* okay. All those tents. *Zero* free TVs.", "storefront", shot([-3, -10, 3.2], [1.5, -8.6, 2.8], [0, 0, 2.2], lens=26),
  [C("mayor", [0, -3.2], "sad", "sad")], extras={"n": 8, "rows": 2, "area": [-5, 5, -2.2, 1], "face": 0, "action": "sad", "emotion": "sad"}, opts=DAY),
B("So the next morning, Mega Mart put up a *new sign*.", "storefront", shot([-3.5, -7, 2.4], [-1.5, -4.0, 3.0], [0, 8.9, 5.0], lens=26),
  [C("worker", [3.0, 6.2, 1.6], "celebrate", "happy", 180)], [{"type": "ladder", "pos": [3.0, 6.0, 0], "scale": 1.3}], opts=NEW),
B("Today, every price goes *up* fifty percent. Tomorrow, fifty percent *off*.", "storefront", shot([0, -3.6, 4.0], [0, -1.0, 4.9], [0, 8.9, 5.7], lens=28), opts=NEW),
B("Up fifty, down fifty. The whole town said, *back to normal*.", "storefront", shot([2.5, -9.6, 2.8], [0, -8.2, 2.6], [0, 0, 2.3], lens=26),
  [C("mayor", [0, -3], "celebrate", "happy")], extras={"n": 8, "rows": 2, "area": [-5, 5, -1.6, 1.5], "face": 0, "action": "celebrate"}, opts=NEW),
B("And honestly? I *agreed*. They cancel. *Easy*.", "storefront", shot([0.6, -7.6, 2.6], [0.3, -6.2, 2.5], [0, -3, 2.2], lens=32), [C("me", [0, -3], "talk", "happy")], opts=NEW),
B("Jay didn't say a word. He just pulled out my *old receipt*.", "street", shot([-0.6, -4.8, 2.5], [-0.2, -3.6, 2.4], [0, 0, 1.95], lens=32),
  [C("jay", [0, 0], "hold", "focused", hold={"type": "receipt", "L": 1.2, "pos": [0, -1.02, 1.42], "scale": 1.15})], [{"type": "bike", "pos": [.9, 1.3, 0]}]),
B("He sat on the curb with a pencil. And for the first time ever, Jay *locked in*.", "street", shot([2.0, -5.2, 1.9], [3.2, -4.0, 1.6], [4.3, .2, 1.25], lens=30),
  [C("jay", [4.3, .2, .2], "sit_work", "focused")], [P(["100"], "", w=1.2, h=.9, size=.28, pos=[4.3, -1.15, .5], tilt=[-62, 0, 0]), {"type": "bike", "pos": [5.6, 1.7, .16]}], huss=True),
B("His side. A hundred goes up to *one fifty*. Then you take half off *one fifty*.", "street", shot([0.5, -6.4, 2.8], [0.1, -5.2, 2.7], [0, 0, 2.35], lens=30),
  [C("jay", [0, 0], "holdup", "focused", hold=P(["$100 + $50", "= $150", "- $75 = $75"], "= $150", [0, .25, .7], w=2.7, size=.4, pos=[0, -.3, 3.6]))]),
B("My side. Plus fifty, minus fifty. That's *zero change*.", "street", shot([2.4, -5.6, 5.6], [2.1, -4.6, 5.0], [2.0, .3, .1], lens=34),
  [C("me", [2.0, 3.0, .04], "sit_work", "happy")], [P(["+50% - 50%", "= 0%", "STILL $100"], "= 0%", [0, .4, .7], style="chalk", pos=[2.0, .5, .1], tilt=[-86, 0, 0], size=.72)], town_seed=11),
B("But the percent comes off the *new* price, he said. *You* taught me that.", "street", shot([0.2, -6.0, 2.4], [0.5, -4.8, 2.4], [0, 0, 1.8], lens=30),
  [C("me", [-1.1, 0], "idle", "shock", 25), C("jay", [1.1, 0], "point", "focused", -62)]),
B("Yeah, but that time it went down *twice*. This is *different*.", "street", shot([0.6, -4.6, 2.6], [0.2, -3.4, 2.5], [0, 0, 2.2], lens=34), [C("me", [0, 0], "talk", "focused")]),
B("So we made a *bet*. Loser carries the winner's *backpack* for a month.", "storefront", shot([0, -9.8, 2.5], [0, -8.4, 2.4], [0, -3, 1.6], lens=30),
  [C("me", [-1.35, -3], "idle", "focused", 55), C("jay", [1.35, -3], "idle", "focused", -55)], [{"type": "backpack", "pos": [0, -3.2, 0], "scale": 1.4}], opts=NEW),
B("So who's right? Me, or *Jay*? Comment. Part three, *coming soon*.", "storefront", shot([0, -9.6, 2.5], [0, -8.4, 2.4], [0, -3, 1.9], lens=28),
  [C("me", [-1.1, -3], "idle", "focused"), C("jay", [1.1, -3], "idle", "focused")], extras={"n": 6, "rows": 1, "area": [-5, 5, 0, 1], "face": 0, "action": "idle"}, opts=NEW,
  vote={"question": "Who's right?", "left": "Me: $100", "right": "Jay: $75"}),
]
def card(n, opts): return {"head": f"Part {n} coming soon", "sub": "Free classes, grades 6–8", "button": "Follow for Part %d →" % n, "duration": 3,
  "scene": {"set": "storefront", "set_opts": opts, "shot": shot([0, -11, 2.6], [0, -9.5, 2.6], [0, 2, 3.6], lens=26),
            "cast": [C("me", [-1.1, -3], "idle", "happy"), C("jay", [1.1, -3], "celebrate", "happy")]}}
for n, beats, c in ((1, p1, card(2, {})), (2, p2, card(3, NEW))):
    s = {"title": f"The Mega Mart sale, part {n}", "town_seed": 11, "huss": "clip", "beats": beats, "end_card": c}
    json.dump(s, open(os.path.join(HERE, f"megamart_p{n}.json"), "w"), ensure_ascii=False, indent=1)
    print(n, len(beats), "beats", sum(len(b["text"].split()) for b in beats), "words", len(json.dumps(s, ensure_ascii=False)), "chars")
