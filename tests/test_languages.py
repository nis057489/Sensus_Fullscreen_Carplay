#!/usr/bin/env python3
"""The page in each language, in the Qt that the unit has: that the right one is chosen, that its words are used, and that every text has room.
What has no translation is found by tools/translations.py.

  python carplay-core/build.py --app . && python tests/test_languages.py [folder for screenshots]

The fonts are those of the PC, so a text that just fits may still be too long on the unit."""
import json
import os
import shutil
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor

sys.dont_write_bytecode = True
import qt51  # noqa: E402
from room import room  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SHOTS = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else None
LANG = os.path.join(ROOT, "build", "pkg", "qml", "lang")
SAME = {"Zoom", "Normal", "CarPlay"}                   # may be the same in another language


def go_through(unit, name):
    """gives (what was checked, what is wrong)"""
    words = {} if name == "en" else json.load(open(os.path.join(LANG, name + ".json"), encoding="utf-8"))["words"]
    page, wrong, looks, shown = qt51.Page(os.path.join(unit, "0x000000DB", "app", "qml", "main.qml")), [], 0, set()

    def choose(to):
        """in Homebrew, and then this app is opened again"""
        with open(os.path.join(unit, "0x000000C1", "data", "language"), "w", encoding="utf-8") as f: f.write(to)
        page.set(layoutState=2); page.wait(30); page.set(layoutState=4); page.wait(150)
        return page.get("language")

    def look(what):
        nonlocal looks
        looks += 1
        page.wait(40)
        texts, bad = room(page.part("box").tree())
        wrong.extend("%s, %s: %s" % (name, what, b) for b in bad)
        english = [t for t in texts if t in words and t not in SAME and words[t] != t]
        if english: wrong.append("%s, %s: in English: %s" % (name, what, english))
        shown.update(texts)
        if SHOTS: page.ask("grab", file=os.path.join(SHOTS, "%s, %s.png" % (name, what)))

    def place(state):
        x, y, w, h, free = (8, 320, 748, 576, 499) if state == 3 else (10, 56, 748, 856, 56)
        page.set(safeX=x, safeY=y, safeWidth=w, safeHeight=h, freeY=free, layoutState=state)

    def both(what):
        for state in (3, 4): place(state); look("%s, %s" % (what, "tile" if state == 3 else "full"))

    place(4); page.wait(150)
    for said, expected in (("", "en"), ("fr", "en"), ("pl", "pl"), ("zh-CN", "zh-Hans"), (name, name)):      # the PC's own is C, which is none
        if choose(said) != expected: wrong.append("%s: %r was chosen in Homebrew, and the page is in %s" % (name, said, page.get("language")))
    for car in (0, -1, -2, -3): page.set(car=car, sum=0x59E75D0D, like=0x4971FD1F, moved=-16, ui=0xBF124, code=0x31B2C3D4); both("car %d" % car)
    page.set(car=1, size=2, question="open"); both("the question")
    page.set(question="steps"); look("steps"); page.set(car=2, question="steps"); look("steps, connected")
    page.set(question="done", car=2, live=1); page.wait(1600)
    for live in (3, 1, -1, -2, -3, -4, -5): page.set(live=live); both("live %d" % live)
    page.set(live=0, car=1, dim=1); page.wait(1100); both("no iPhone")
    page.set(size=0); both("the size left alone"); page.set(size=2); place(4)
    for dim in range(-5, 6): page.set(dim=dim); look("map %d" % dim)
    page.set(dim=1, route=2); look("the car guides"); page.set(route=0, dim=0, under=1); look("map, 3.0"); page.set(under=0, dim=1)
    for pinch in (-2, -1, 0, 1, 2): page.set(pinch=pinch); look("fingers %d" % pinch)
    page.set(device="", sum=0x4971FD1F)
    for dim, under in ((0, 0), (1, 0), (0, 1)): page.set(page="report", dim=dim, under=under); look("report %d %d" % (dim, under))
    page.set(under=0, dim=1, device='adapter, model "%s", build "%s", version "%s"' % (("W" * 47,) * 3)); look("report, as long as it can be"); page.set(page="", dim=0); look("the way to the report"); page.set(dim=1)
    page.set(page="look")
    for show in (0, 1, 2): page.set(mapShow=show); look("map look %d" % show)
    page.set(page="", car=2, live=2, pictureHeight=480); look("small"); page.set(pictureHeight=0, live=0, under=1); place(3); page.wait(1100); look("3.0, home")
    if page.warnings: wrong.append("%s: Qt said %s" % (name, page.warnings))
    page.close()
    return looks, wrong, shown


def one(name):
    unit = tempfile.mkdtemp(prefix="carplay-lang-")
    try:
        shutil.copytree(os.path.join(ROOT, "build", "pkg"), os.path.join(unit, "0x000000DB", "app"))
        os.makedirs(os.path.join(unit, "0x000000C1", "data"))
        return go_through(unit, name)
    finally:
        shutil.rmtree(unit)


if SHOTS: os.makedirs(SHOTS, exist_ok=True)
qt51.fetch(); qt51.build()                             # once, before several pages want it
names = ["en"] + sorted(f[:-5] for f in os.listdir(LANG))
with ThreadPoolExecutor(min(4, os.cpu_count() or 1)) as pool: done = list(pool.map(one, names))
for name, (looks, wrong, shown) in zip(names, done):
    print("%s %s: %d looks, %d texts" % ("FAILED" if wrong else "ok    ", name, looks, len(shown)))
    for w in wrong: print("       " + w)
sys.exit(any(wrong for _, wrong, _ in done))
