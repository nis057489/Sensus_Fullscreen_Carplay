#!/usr/bin/env python3
"""Drives the packaged page on a PC the way carplay-core/example/shell.cpp does on the unit.

  python carplay-core/build.py --app . && python tests/test_page.py [folder for screenshots]

Needs PySide6. A PC has Qt 6, the unit Qt 5.1. carplay-core/tests/test_unit.py runs the program itself."""
import os
import sys
import traceback

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
os.environ.setdefault("QT_QUICK_BACKEND", "software")
from PySide6.QtCore import QPoint, Qt, QUrl, qInstallMessageHandler  # noqa: E402
from PySide6.QtGui import QGuiApplication  # noqa: E402
from PySide6.QtQuick import QQuickItem, QQuickView  # noqa: E402
from PySide6.QtTest import QTest  # noqa: E402

PKG = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "build", "pkg")
SHOTS = sys.argv[1] if len(sys.argv) > 1 else None
warnings, failed, commands, full = [], [], [], []


def broken(*what):                                             # else Qt keeps the program alive after an error
    traceback.print_exception(*what); sys.stdout.flush(); os._exit(1)


sys.excepthook = broken


def check(what, ok, seen=""):
    print(("ok    " if ok else "FAILED") + " " + what + ("" if ok else "   " + str(seen)))
    if not ok:
        failed.append(what)


app = QGuiApplication(sys.argv[:1])
qInstallMessageHandler(lambda kind, where, text: warnings.append(text))
view = QQuickView()
view.setResizeMode(QQuickView.SizeRootObjectToView)
view.resize(768, 1024)
view.setSource(QUrl.fromLocalFile(os.path.join(PKG, "qml", "main.qml")))
view.show()
root = view.rootObject()


def part(name, among=None):
    """by its name, also inside a Repeater, which findChild does not see"""
    for item in [root] if among is None else among.childItems():
        found = item if item.objectName() == name else part(name, item)
        if found: return found


root.command.connect(lambda what, value: commands.append((what, value)))
root.fullScreenAsked.connect(lambda: full.append(1))


def tell(**values):
    for k, v in values.items():
        root.setProperty(k, v)
    QTest.qWait(60)


def place(state):
    """what the test car's unit said for the home screen and for full view"""
    x, y, w, h, free = (8, 320, 748, 576, 499) if state == 3 else (10, 56, 748, 856, 56)
    tell(safeX=x, safeY=y, safeWidth=w, safeHeight=h, freeY=free, layoutState=state)


def look(name):
    """a screenshot, and whether every visible text and button is inside the app's place and clear of the others"""
    box, areas = part("box"), []
    inside = box.mapRectToScene(box.boundingRect())

    def walk(item):
        if not item.isVisible():
            return
        text = item.property("text")
        if text or item.property("label"):
            r = item.mapRectToScene(item.boundingRect())
            r.setWidth(min(r.width(), item.property("contentWidth") or r.width()))
            check("%s: inside: %s" % (name, text or item.property("label")), inside.contains(r) and not item.property("truncated"), r)
            areas.append((r, text or item.property("label")))
        if not item.property("label"):
            for c in item.childItems():
                walk(c)
    walk(box)
    for i, (a, s) in enumerate(areas):
        for b, t in areas[i + 1:]:
            if a.intersects(b):
                check("%s: '%s' and '%s' are apart" % (name, s, t), False, (a, b))
    if SHOTS:
        os.makedirs(SHOTS, exist_ok=True)
        view.grabWindow().save(os.path.join(SHOTS, name + ".png"))


def tap(name):
    item = part(name)
    QTest.mouseClick(view, Qt.LeftButton, Qt.NoModifier, item.mapToScene(QPoint(int(item.width() / 2), int(item.height() / 2))).toPoint())
    QTest.qWait(30)


def over(name, change):
    """a finger comes down, the page changes, and the finger lets go at the same place"""
    item = part(name); at = item.mapToScene(QPoint(int(item.width() / 2), int(item.height() / 2))).toPoint()
    QTest.mousePress(view, Qt.LeftButton, Qt.NoModifier, at); QTest.qWait(30); change()
    QTest.mouseRelease(view, Qt.LeftButton, Qt.NoModifier, at); QTest.qWait(30)


def did(what, *expected):
    """the commands since the last time"""
    check(what, commands == list(expected), commands); commands.clear()


def asked(what, times):
    """how often full view was asked for since the last time"""
    check(what, len(full) == times, full); full.clear()


says = lambda: part("says").property("text") if part("says").isVisible() else ""
button = lambda: part("again").property("label") if part("again").isVisible() else ""
wait = QTest.qWait

shown = lambda name: part(name).isVisible()
# the first start. Everything after this is with the answer that is remembered: off, and the video chip
place(3); wait(700); did("the first start: CarPlay is not asked for, also while the car's program is looked for"); asked("nor full view", 0)
tell(car=1, size=1); wait(600); asked("the question needs the room of full view, with or without an iPhone", 1); look("first, tile")
check("until that is there, it leads on", says() == "One question before the first start." and shown("toDim") and part("toDim").property("label") == "Continue" and not button(), says()); tap("toDim"); asked("by a tap too", 1)
place(4); wait(700); look("first, question"); check("then it asks", shown("ask") and not shown("steps") and not shown("dimPart") and not says() and not button()); did("and nothing goes on by itself")
tell(car=2); wait(1700); did("not with an iPhone either"); check("it still asks", shown("ask")); full.clear()
place(3); wait(1200); did("home without an answer: it waits"); check("and leads back", shown("toDim")); tap("toDim"); asked("to the question", 1); place(4); check("which is there", shown("ask"))
tap("askYes"); did("yes: the processor, and 60 a second", (5, 0), (4, 60)); tell(dimRate=60, dim=2); look("first, steps"); check("what is left to do", shown("steps") and not shown("ask") and "Unplug" in part("step2").property("text"))
wait(1700); did("CarPlay waits for that")
place(2); commands.clear(); place(3); wait(600); asked("back from the car's settings: full view again", 1); place(4); check("with the steps", shown("steps")); did("and nothing asked for")
tell(car=1, dim=1); look("first, unplugged"); check("now it is to be connected", part("step2").property("text").endswith("Connect the iPhone.")); tell(car=2); wait(700); did("it comes: CarPlay by itself", (2, 1)); check("and the steps are gone", not shown("steps"))
tell(live=0); wait(1100); tell(dim=0, dimRate=0); place(2); commands.clear(); place(3); wait(700); did("turned off in the same run: not asked again", (2, 1)); wait(1100)
root.setProperty("answered", False); tell(dimChip=0); place(4); check("another first start", shown("ask")); commands.clear(); tap("askNo"); check("no: remembered, as off and the video chip", commands == [(5, 1), (4, 0)], commands); commands.clear()
wait(700); did("and CarPlay comes", (2, 1)); tell(dimChip=1); root.setProperty("answered", False); wait(1100); check("not asked at the next start", not shown("ask") and not root.property("waits"))
root.setProperty("answered", False); tell(dimChip=0, dimRate=60, dim=1); check("nor where the map is on already, from an older version", not shown("ask"))
tell(dimRate=0, dim=-1); did("a map that was given up counts as an answer", (5, 1)); tell(dimChip=1, dim=0); check("so it is not asked about", not shown("ask"))
for car in (0, -1, -2, -3): tell(dimChip=0, car=car); check("car %d: no question" % car, not shown("ask") and not root.property("setup"))
tell(car=1, dimChip=1); place(2); wait(1200); commands.clear(); full.clear()

tell(car=2, size=2); commands.clear()
place(3); wait(150); asked("the unit is left to finish its move first", 0)
wait(500); asked("opened with an iPhone connected: full view, without a tap", 1); did("and CarPlay already starts", (2, 1))
tell(live=1); place(4); wait(700); wait(400); look("asking"); check("it says so, and there is no button", says() == "Opening CarPlay." and not button(), (says(), button()))
did("it is not asked for twice")
tell(live=2, pictureHeight=856); look("live"); check("the page makes room", not says() and not button() and not part("small").isVisible())
tap("touch"); did("a finger on the picture is told", (3, 1)); asked("and is nothing else", 0)
place(3); wait(1000); look("tile, live"); did("the home button: CarPlay goes on in the tile"); asked("and it stays there", 0)
check("with nothing of the page over it", not says() and not button())
tap("touch"); asked("a tap on the small picture leads to full view", 1); did("and is not passed on")
place(4); over("touch", lambda: place(3)); did("a finger that is down as full view is left was down there", (3, 1)); asked("and is no tap on the small picture as it lets go", 0)
tap("touch"); asked("the next tap is one", 1)
place(4); place(3); wait(700); asked("and home again", 0)
place(4); full.clear(); tell(lent=1); wait(300); place(3); wait(200); tell(lent=2); wait(600); asked("after the camera the app is on the home screen: full view by itself", 1)
place(4); full.clear(); tell(lent=1); tell(lent=2); place(3); wait(600); asked("the same if the end is known first", 1); tell(lent=0)
place(3); full.clear(); tell(lent=1); wait(100); tell(lent=2); wait(700); asked("on the home screen before the camera: it stays there", 0); tell(lent=0)
place(4); full.clear(); tell(lent=1); place(3); wait(1700); tell(lent=2); wait(700); asked("home was pressed during a call: it stays there", 0); tell(lent=0); full.clear(); commands.clear()
place(2); did("closing the tile ends it", (2, 0)); tell(live=0, pictureHeight=0)
place(3); wait(600); asked("the next opening leads to full view again", 1); did("with CarPlay", (2, 1))
place(4); tell(live=2, pictureHeight=480, size=1); look("live, small"); check("a small picture says how it gets large", part("small").isVisible())
place(3); check("but not in the tile", not part("small").isVisible())
place(4); tell(size=2, live=0, pictureHeight=0); wait(1100); look("given back"); check("the iPhone gave the screen back: a button, and nothing by itself", button() == "CarPlay" and not commands, (button(), commands))
tap("again"); did("which opens it", (2, 1)); check("and goes", not button(), button())
for live, why in ((-1, "not found"), (-2, "did not answer"), (-3, "sent no picture"), (-4, "no second video decoder")):
    tell(live=live); wait(1000); look("ended %d" % live); check("why it ended: " + why, why in says() and button() == "Try again", (says(), button()))
tell(size=0); tap("again"); did("a tap sets the size too, if it is not", (1, 1), (2, 1))
place(3); wait(1100); look("tile, ended"); check("the same in the tile", button() == "Try again"); commands.clear(); full.clear()

tell(live=0, car=1, size=2); wait(1000); look("no iPhone"); check("no iPhone", says() == "Connect the iPhone." and not button(), (says(), button()))
check("in the tile there is a way to the driver display's map", shown("toDim") and not shown("dimPart") and part("toDim").property("label") == "Settings"); full.clear(); commands.clear(); tap("toDim"); asked("it leads to full view", 1); did("and does nothing else")
place(4); look("map, off"); check("there it can be turned on, and is off", shown("dimPart") and part("dim0").property("on") and not part("dim1").property("on") and not shown("toDim"))
tap("dim1"); check("on: the processor, and 60 a second", commands == [(5, 0), (4, 60)], commands); commands.clear(); tell(dimRate=60, dim=1); look("map, on"); check("that is said", part("dim1").property("on") and not part("dim0").property("on") and "connect the iPhone" in part("dimSays").property("text"))
tell(dim=0, dimRate=0, dimChip=1); commands.clear(); tell(dim=1, dimRate=30); check("what 0.3.0 let one choose is changed once", commands == [(5, 0), (4, 60)], commands); commands.clear(); tell(dimRate=60, dimChip=0)
tell(route=2); look("map, the car guides"); check("a route in the car's own navigation: said what to do", "Cancel it" in part("dimSays").property("text")); tell(route=1); check("not for one of the iPhone's", "Cancel" not in part("dimSays").property("text"))
for dim in (-5, -4, -3, -2, -1, 0, 1, 2, 3, 4, 5): tell(dim=dim); look("map %d" % dim)
tell(dim=-5); check("turned off for this connection only: the choice stays", part("dim1").property("on"))
tell(dim=-3); check("not to be had: off", part("dim0").property("on"))
tell(dim=1); commands.clear(); tap("dim0"); did("off again, and remembered as an answer", (5, 1), (4, 0)); tell(dim=0, dimRate=0, dimChip=1); check("and that is said", part("dim0").property("on"))
check("two fingers: beside it, and off", shown("pinchPart") and part("pinch0").property("on") and not part("pinch1").property("on") and "Zooming works" in part("pinchSays").property("text"))
tap("pinch1"); did("on", (6, 2)); tell(pinch=1); look("fingers, on"); check("that is said", part("pinch1").property("on") and not part("pinch0").property("on") and "Zoom with two" in part("pinchSays").property("text"))
for pinch in (-2, -1, 0, 1, 2, 3): tell(pinch=pinch); look("fingers %d" % pinch); check("%d: %s" % (pinch, "on" if pinch in (-2, 1, 2, 3) else "off"), part("pinch1").property("on") == (pinch in (-2, 1, 2, 3)))
tell(pinch=2); check("connected before: said what to do", "Unplug" in part("pinchSays").property("text")); tap("pinch0"); did("off again", (6, 1)); tell(pinch=0)
for live in (-1, -2, -3, -4): tell(car=2, live=live); wait(1100); look("all of it, ended %d" % live)
tell(car=1, live=0); wait(1100); commands.clear(); full.clear()
# what the map shows
dim_, rate_ = root.property("dim"), root.property("dimRate")
tell(dim=0); check("without the map there is nothing to choose for it", not shown("toLook")); tell(dim=1, dimRate=60); commands.clear(); look("map look, the way there"); tap("toLook"); look("map look")
check("its page is there alone", shown("look") and not shown("dimPart") and not says() and part("show0").property("on") and part("card0").property("on") and part("zoomSays").property("text") == "0" and part("border0").property("on"))
tap("show1"); tap("card2"); tap("arrival1"); tap("border2"); tap("closer"); tap("further"); did("each choice is told", (7, 1), (8, 2), (9, 1), (11, 2), (10, 1), (10, -1))
tell(mapShow=1, mapArrival=1, mapZoom=-5); look("map look, map only"); check("the map alone has no turn to place", not shown("card0") and part("arrival1").property("on") and part("zoomSays").property("text") == "\u22125")
tap("further"); did("no further than five"); tell(mapZoom=1); check("one step", part("zoomSays").property("text") == "+1"); tell(mapSize=1); check("the thinner border is on", part("border1").property("on") and not part("border0").property("on"))
tell(mapShow=2); look("map look, turns only"); check("a turn alone has no zoom", not shown("closer")); tap("lookDone"); check("and back", shown("dimPart") and not shown("look"))
tap("toLook"); tell(car=2); wait(1300); check("an iPhone comes: the page goes", not shown("look")); tell(car=1); wait(1200); check("and is not there afterwards", not shown("look") and shown("dimPart"))
tell(mapShow=0, mapArrival=0, mapZoom=0, mapSize=0, dim=dim_, dimRate=rate_); commands.clear(); full.clear()
tell(car=2); wait(700); tell(live=1); check("while CarPlay opens it is not there", not shown("dimPart")); tell(live=2, pictureHeight=856); check("nor over the picture", not shown("dimPart"))
tell(live=0, pictureHeight=0, car=1); wait(1200); place(3); commands.clear(); full.clear()
tell(car=2); wait(600); did("the iPhone comes: CarPlay by itself", (2, 1)); asked("in the tile, if that was open for long", 0)
place(2); commands.clear(); tell(car=1); place(3); wait(600); did("opened without an iPhone: asked for all the same, it costs nothing", (2, 1)); asked("it stays on the home screen", 0)
look("tile, no iPhone"); tell(car=2); wait(600); asked("until the iPhone is there", 1)
commands.clear(); place(2); commands.clear(); place(3); place(2); wait(700); asked("closed at once: no full view", 0); did("and no CarPlay", (2, 0))
place(4); tell(car=1, size=0); wait(1700); look("size left alone"); commands.clear(); tap("again"); did("after a bad start the size is set by a tap", (1, 1))
for car, why in ((-1, "out of reach"), (-2, "not known yet"), (-3, "Another CarPlay app"), (0, "Looking for")):
    tell(car=car); look("car %d" % car); check(why, why in says() and not button(), (says(), button()))
place(3); look("tile, Lysview")
place(4); tell(car=-2, sum=0xD9E75D0D - (1 << 32)); look("unknown"); check("an unknown car: its number is there", "D9E75D0D" in says(), says()); place(3); look("tile, unknown"); check("in the tile too", "D9E75D0D" in says())

# an IHU 3.0 at its first start: the picture is under the page and only in full view, and the map for the driver display is not asked about
clear = lambda: part("box").property("color").alpha() == 0
place(2); tell(car=0, live=0, size=0, pictureHeight=0, dim=0, dimRate=0, dimChip=0, route=0); root.setProperty("answered", False); wait(1200); commands.clear(); full.clear()
place(3); wait(600); commands.clear(); tell(under=1); tell(car=1, size=2); wait(700); look("3.0, tile, no iPhone"); check("a 3.0: no question, no map, no button", says() == "Connect the iPhone." and not shown("ask") and not button(), (says(), button())); check("but the way to the two fingers", shown("toDim") and part("toDim").property("label") == "Settings"); asked("and nothing leads anywhere by itself", 0)
tell(car=2); wait(700); asked("the iPhone comes: full view by itself", 1); did("and CarPlay, without a question", (2, 1)); place(4); check("no question in full view", not shown("ask"))
tell(live=1); wait(1100); look("3.0, asking"); check("it says so, on a page that is not see-through", says() == "Opening CarPlay." and not clear(), says())
tell(live=2, pictureHeight=856); look("3.0, live"); check("the page lets the picture through, with nothing over it", clear() and not says() and not button() and not shown("small") and not shown("dimPart") and not shown("pinchPart")); tap("touch"); did("a finger on it is told", (3, 1))
if SHOTS is None: view.setColor("#ff00ff"); wait(60); c = view.grabWindow().pixelColor(384, 500).name(); check("all the way, down to what is behind the window", c == "#ff00ff", c); view.setColor("#ffffff")
place(3); look("3.0, home"); check("home: nothing shows through, though the core has not ended it yet", not clear() and button() == "CarPlay" and says() == "CarPlay is shown in full view.", (says(), button())); tell(live=0, pictureHeight=0); check("nor after that", not clear() and button() == "CarPlay"); asked("and it stays there", 0)
check("the settings can be reached from there", shown("toDim") and part("toDim").property("label") == "Settings"); tap("toDim"); asked("they are in full view", 1); did("for which CarPlay is not wanted", (2, 0)); place(4); wait(1200); look("3.0, settings, connected")
check("there they are, with a way back to CarPlay", shown("dimPart") and shown("pinchPart") and button() == "CarPlay" and not clear(), button()); did("and CarPlay does not come by itself"); tell(dim=5, dimRate=60); tap("toLook"); check("what the map shows too", shown("look")); tap("lookDone"); tell(dim=0, dimRate=0)
tap("again"); did("the button brings CarPlay", (2, 1)); tell(live=1); tell(live=2, pictureHeight=856); check("and it is there", clear() and not shown("dimPart")); place(3); tell(live=0, pictureHeight=0); wait(700); commands.clear(); full.clear()
tap("toDim"); place(4); wait(600); commands.clear(); full.clear(); place(3); wait(700); did("home again from the settings: CarPlay is what full view is for once more", (2, 1)); asked("and it stays there", 0)
tap("toDim"); place(4); wait(600); tell(car=1); commands.clear(); tell(car=2); wait(700); did("an iPhone that connects anew meanwhile: CarPlay", (2, 1)); place(3); wait(1200); commands.clear(); full.clear()
tap("again"); asked("the button leads back", 1); did("and asks for CarPlay", (2, 1)); place(4); tell(live=1); tell(live=2, pictureHeight=480); wait(1100); look("3.0, small"); check("a small picture says how it gets large", shown("small") and clear())
tell(live=-3, pictureHeight=0); look("3.0, ended"); check("it ended: the page is back", not clear() and "sent no picture" in says() and button() == "Try again", says()); place(3); look("3.0, tile, ended"); tap("again"); asked("from the tile it is tried again in full view", 1); did("with CarPlay", (2, 1))
place(4); commands.clear(); tell(car=2, live=3); look("3.0, once more"); check("it connects once more: said, and nothing to press", "once more" in says() and not button(), (says(), button()))
tell(car=1); check("also while the iPhone is away", "once more" in says(), says()); tell(live=-5); look("3.0, not back"); check("it did not come back: what to do", "Unplug" in says(), says()); did("and nothing asked for meanwhile")
tell(car=2); wait(700); did("connected again: CarPlay by itself", (2, 1)); wait(1100); tell(live=-3); commands.clear(); full.clear()
place(4); tell(live=0, car=1); wait(1100); look("3.0, no iPhone"); check("no iPhone: the map can be chosen, is off, and is said to be new there", says() == "Connect the iPhone." and shown("dimPart") and part("dim0").property("on") and "try it while parked" in root.property("dimSays"), root.property("dimSays")); commands.clear(); tap("dim1"); did("a tap turns it on", (5, 0), (4, 60)); tap("dim0"); did("and off", (5, 1), (4, 0)); check("and two fingers too", shown("pinchPart")); commands.clear(); tap("pinch1"); did("which can be turned on", (6, 2)); tell(under=0); check("which a 3.2 has", shown("dimPart") or shown("ask"))
warnings = [w for w in warnings if "Injection of parameters" not in w]      # Qt 6 wants another way to write it, which Qt 5.1 does not know
check("no warnings from the page", not warnings, warnings)
sys.exit(1 if failed else 0)
