"""Pictures for the guessing and quiz videos: Microsoft Fluent Emoji (MIT license, free for commercial use).

  python3 pics.py      downloads the pinned package from npm and draws every picture once into pics/ (setup.sh runs it)
"""
import math
import json
import os
import subprocess
import sys
import tempfile
import time

import cairocffi as cairo

HERE = os.path.dirname(os.path.abspath(__file__))
DIR = os.path.join(HERE, "pics")
SIZE = 640
TOPICS = {
    "fruit": ("FRUIT", "🍓", "banana strawberry watermelon grapes pineapple red-apple=apple tangerine=orange pear cherries lemon mango kiwi-fruit=kiwi coconut blueberries peach"),
    "wild": ("ANIMAL", "🦁", "lion elephant monkey giraffe zebra tiger-face=tiger panda koala kangaroo hippopotamus=hippo rhinoceros=rhino camel crocodile gorilla"),
    "vehicle": ("VEHICLE", "🚗", "automobile=car bus fire-engine=fire+truck airplane helicopter bicycle=bike tractor rocket sailboat ambulance locomotive=train police-car motorcycle delivery-truck=truck"),
    "food": ("FOOD", "🍕", "pizza hamburger=burger ice-cream doughnut=donut cookie sandwich hot-dog french-fries bread cheese-wedge=cheese pancakes popcorn cupcake taco"),
    "sea": ("SEA ANIMAL", "🐙", "octopus dolphin spouting-whale=whale crab turtle shark lobster squid shrimp seal tropical-fish=fish penguin jellyfish"),
    "home": ("HOME ITEM", "🏠", "bed chair couch-and-lamp=couch television=tv telephone=phone key umbrella door bathtub light-bulb broom basket alarm-clock mirror"),
    "veg": ("VEGETABLE", "🥕", "carrot broccoli ear-of-corn=corn tomato eggplant potato cucumber onion garlic bell-pepper=pepper avocado"),
    "farm": ("FARM ANIMAL", "🐮", "cow pig ewe=sheep horse goat rooster duck dog cat rabbit donkey turkey llama mouse"),
    "music": ("INSTRUMENT", "🎸", "guitar drum trumpet violin saxophone musical-keyboard=piano accordion bell microphone banjo flute maracas"),
    "clothes": ("CLOTHES", "👕", "t-shirt jeans socks dress coat scarf gloves billed-cap=cap running-shoe=shoe top-hat=hat glasses crown shorts womans-boot=boot"),
    "bird": ("BIRD", "🦉", "owl penguin parrot flamingo eagle swan peacock duck rooster baby-chick=chick dove goose"),
    "school": ("SCHOOL ITEM", "✏️", "pencil books scissors backpack crayon straight-ruler=ruler globe-showing-americas=globe paintbrush open-book=book paperclip notebook"),
    "toy": ("TOY", "🧸", "teddy-bear kite yo-yo balloon basketball soccer-ball puzzle-piece robot magic-wand nesting-dolls game-die=dice"),
    "nature": ("NATURE THING", "🌈", "sun crescent-moon=moon star cloud rainbow snowflake sunflower cactus palm-tree evergreen-tree=tree tulip rose maple-leaf=leaf volcano"),
    "bug": ("BUG", "🦋", "honeybee=bee butterfly ant spider snail bug=caterpillar lady-beetle=ladybug beetle cricket fly mosquito"),
}
# round things that all have the same shadow
ROUND = set("apple orange lemon mango kiwi coconut peach blueberries cookie donut potato onion tomato globe basketball soccer-ball sun moon balloon piano door notebook mirror".split()) | {"soccer ball"}
EXTRA = """honey-pot bone glass-of-milk egg spider-web nest-with-eggs droplet=water mushroom
toothbrush soap sponge bubbles wastebasket cup-with-straw adhesive-bandage wrapped-gift potted-plant sparkles candy lollipop
chocolate-bar pot-of-food rescue-workers-helmet cooking dog-face droplet leafy-green speech-balloon drum books"""


def _parse(s):
    out = {}
    for w in s.split():
        a, _, b = w.partition("=")
        out[a] = (b or a).replace("+", " ").replace("-", " ") if a != "ice-cream" else "ice cream"
    for k in ("t-shirt", "yo-yo"):
        if k in out:
            out[k] = k
    return out


ITEMS = {t: _parse(v[2]) for t, v in TOPICS.items()}
NAME = {k: n for d in ITEMS.values() for k, n in d.items()}
_c, _d = {}, {}


def get():
    names = sorted(set(NAME) | {w.partition("=")[0] for w in EXTRA.split()})
    os.makedirs(DIR, exist_ok=True)
    if all(os.path.exists(os.path.join(DIR, n + ".png")) for n in names):
        print("pictures ready"); return
    js = """const {Resvg}=require("@resvg/resvg-js"),fs=require("fs"),j=require("@iconify-json/fluent-emoji/icons.json");
const a=JSON.parse(process.argv[2]),out=process.argv[3];const w=j.width||32,h=j.height||32;
for(const n of a){let i=j.icons[n]||(j.aliases&&j.aliases[n]&&j.icons[j.aliases[n].parent]);if(!i){console.log("missing",n);continue}
const s=`<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 ${i.width||w} ${i.height||h}">${i.body}</svg>`;
fs.writeFileSync(out+"/"+n+".png",new Resvg(s,{fitTo:{mode:"width",value:%d}}).render().asPng())}""" % SIZE
    with tempfile.TemporaryDirectory() as d:
        for i in range(4):
            r = subprocess.run(["npm", "install", "--silent", "--no-audit", "--no-fund", "--prefix", d,
                                "@iconify-json/fluent-emoji@1.2.7", "@resvg/resvg-js@2.6.2"])
            if r.returncode == 0:
                break
            time.sleep(10)
        with open(os.path.join(d, "draw.js"), "w") as f:
            f.write(js)
        subprocess.run(["node", os.path.join(d, "draw.js"), json.dumps(names), DIR], check=True)
    bad = [n for n in NAME if not os.path.exists(os.path.join(DIR, n + ".png"))]
    if bad:
        sys.exit("missing pictures: " + " ".join(bad))
    print(len(names), "pictures drawn")


def _load(name):
    if name not in _c:
        _c[name] = cairo.ImageSurface.create_from_png(os.path.join(DIR, name + ".png"))


def _tiny(cr, s):
    """Still growing from nothing: too small to see, and cairo runs out of memory shrinking a picture that far."""
    m = cr.get_matrix()
    return s * math.hypot(m[0], m[1]) < 6


def draw(cr, name, s, x=0, y=0, rot=0.0):
    """Picture centred on (x, y), s wide."""
    if _tiny(cr, s):
        return
    _load(name)
    k = s / SIZE
    cr.save(); cr.translate(x, y); cr.rotate(rot); cr.scale(k, k)
    cr.set_source_surface(_c[name], -SIZE / 2, -SIZE / 2); cr.get_source().set_filter(cairo.FILTER_GOOD); cr.paint(); cr.restore()


def detail(name, part):
    """Centre of the most telling close-up `part` of the picture wide, as fractions from its middle."""
    if (name, part) not in _d:
        import cv2
        import numpy as np
        im = cv2.resize(cv2.imread(os.path.join(DIR, name + ".png"), cv2.IMREAD_UNCHANGED), (96, 96), interpolation=cv2.INTER_AREA).astype(float)
        a = im[..., 3:] / 255
        rgb = im[..., :3] * a + np.array([255, 244, 234.0]) * (1 - a)
        w, best = int(96 * part), (-1, 0, 0)
        for y in range(0, 97 - w, 4):
            for x in range(0, 97 - w, 4):
                c, full = rgb[y:y + w, x:x + w], a[y:y + w, x:x + w].mean()
                if full > .55:
                    best = max(best, (c.std(axis=(0, 1)).mean() * min(1, full + .25), (x + w / 2) / 96 - .5, (y + w / 2) / 96 - .5))
        _d[name, part] = best[1:]
    return _d[name, part]


def shadow(cr, name, s, x=0, y=0, col=(0.15, 0.21, 0.29)):
    if _tiny(cr, s):
        return
    _load(name)
    k = s / SIZE
    cr.save(); cr.translate(x, y); cr.scale(k, k); cr.set_source_rgb(*col); cr.mask_surface(_c[name], -SIZE / 2, -SIZE / 2); cr.restore()


if __name__ == "__main__":
    get()
