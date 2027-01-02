// CarPlay Full - the page: how things stand, one button, and the place for the iPhone's picture. From Lysview, with all else taken out.
//
// The window covers all 768 x 1024 pixels, see-through; carplay-core/example/shell.cpp sets the properties below. 748 x 856 of it are the app's in
// full view. The core draws the iPhone's picture over this page.
//
// Opening the app is all there is to do: it asks for full view by itself, and so it does when the first iPhone since then connects while the app is
// open on the home screen. After the home button the lower part of CarPlay goes on in the app's place there; a tap on it leads back to full view, and
// an iPhone or a wireless adapter that only comes back does not.
// Only the first start is different: it asks once whether the map is wanted on the driver display, as nobody would find that otherwise.
//
// On an IHU 3.0 (`under`) the picture lies under this page and only in full view. So the page is see-through there, the tile leads to full view, and
// the map for the driver display is not asked about, as it is new there: it can be chosen like the two fingers.
import QtQuick 2.0
import "Theme.js" as T
import "Words.js" as Words

Item {
    id: plane
    width: 768; height: 1024

    property int safeX: 0
    property int safeY: 0
    property int safeWidth: 0
    property int safeHeight: 0
    property int freeY: 0                         // on the home screen the unit takes the touches above this
    property int layoutState: 0                   // 2: closed on the home screen, 3: open there, 4: full view
    property int car: 0                           // the car's CarPlay program. -3: another app shows CarPlay already, -2: another one than we know, -1: out of reach, 0: not found yet, 1: there, 2: with an iPhone
    property int sum: 0                           // the checksum of the car's CarPlay program, to be reported
    property string device: ""                    // what was connected last, and what it said of itself: carplay_device
    property int like: 0                          // with sum, what a new version needs to know that program
    property int moved: 0
    property int ui: 0
    property int code: 0
    property int under: 0                         // 1: an IHU 3.0. It is told before `car` is
    property int size: 0                          // 0: the car's own, 1: full once the iPhone is unplugged, 2: full
    property int live: 0                          // 0: no, 1: the iPhone is asked, 2: its picture is there, 3: it connects once more for the full size (an IHU 3.0), below 0: why it ended
    property int pictureHeight: 0                 // of the iPhone's picture while it is on the screen
    property int dim: 0                           // the iPhone's map on the driver display: 0 off, 1 waits for the iPhone, 2 it has to be connected again, 3 it is asked, 4 it sends none, 5 there; below 0: why not (DIM_ in carplay_core.h)
    property int dimRate: 0                       // pictures a second that were chosen, 0: never
    property int dimChip: 0                       // 1: the car's video chip decodes the map, 0: the processor
    property int mapShow: 0                       // what the map shows: 0 the map and the next turn, 1 the map, 2 the next turn (LOOK_ in carplay_core.h)
    property int mapCard: 0                       // where the next turn is on the map: 0 top, 1 left, 2 right, 3 the iPhone decides
    property int mapArrival: 0                    // 1: without the time of arrival
    property int mapZoom: 0                       // steps closer, or below 0 further away
    property int mapSize: 0                       // the border around the turns: 0 as ever, 1 thinner, 2 thinnest. The iPhone draws all it writes there smaller with it
    property int route: 0                         // who guides a route: 0 nobody, 1 the iPhone, 2 the car's own navigation, which ends the iPhone's
    property int pinch: 0                         // two fingers on CarPlay: 0 off, 1 waits for the iPhone, 2 it has to be connected again, 3 on; -1: not on this unit, -2: not with this iPhone (PINCH_ in carplay_core.h)
    property int lent: 0                          // 1: the reversing camera, a call or a dark screen has the screen, 2: for three seconds after that
    signal fullScreenAsked()
    signal command(int what, int value)           // 1: the full size, from the iPhone's next connection on; 2: show CarPlay, 0 ends it; 3: a finger comes down on it; 4: the map on the driver display, 30 or 60 a second, 0 off; 5: 1 the video chip decodes it, 0 the processor; 6: 2 or 1 fingers; 7 to 11: mapShow to mapSize
    property bool large: size === 1 || size === 2 // what is wanted
    property bool full: layoutState === 4
    property bool shown: layoutState === 3 || layoutState === 4      // not by way of `full`, which may be a moment behind
    property bool showing: shown && live === 2 && (full || !under)
    property bool away: under === 1 && !full && way !== "opening"      // on the home screen of an IHU 3.0, where there is no picture

    // ---- the language: the one that was chosen in Homebrew, else the unit's, else English ----
    // The page can read a file but not keep a choice of its own: writing one from here hangs Qt 5.1.0. 0x000000C1 is Homebrew's folder, beside this
    // app's, and `language` there is empty or missing for "Automatic". NOT seen in a car yet
    property string language: "en"
    property var dictionary: null                 // its file, null for English
    property var spoken: { var q = Qt.locale(); return [].slice.call(q.uiLanguages || []).concat(q.name) }
    function tr(text) { return dictionary ? Words.say(dictionary, text) : text }
    function read(file, then) {                   // then("") if it is not there
        var x = new XMLHttpRequest()
        x.onreadystatechange = function () { if (x.readyState === 4) then(x.responseText) }
        x.open("GET", Qt.resolvedUrl(file)); x.send()
    }
    function findLanguage() {
        read("../../../0x000000C1/data/language", function (chosen) {
            var id = Words.pick(chosen ? [chosen] : spoken)
            if (id === language) return
            language = id
            if (id === "en") dictionary = null
            else read("lang/" + id + ".json", function (text) { if (language === id) dictionary = text ? JSON.parse(text) : null })
        })
    }
    Component.onCompleted: findLanguage()

    // ---- the first start: CarPlay waits for the answer, as this page is not to be seen beside it ----
    // That it was answered has to outlast the app, and only the core can keep something: dimChip, which means nothing while the map is off. So "off,
    // and the video chip" is an answer, and "off, and the processor" is how it is when nobody has been asked. dimBest() sets it right again.
    // "open": not answered since the program started, and only `dimChip` and the like say whether it ever was. "steps": the answer was yes, and what is
    // left to do is shown. "done": answered, which the core tells of a moment later
    property string question: "open"
    property bool steps: question === "steps"
    property bool unasked: !under && question === "open" && dim === 0 && dimRate === 0 && dimChip === 0
    property bool waits: unasked || steps
    property bool setup: waits && car > 0 && live < 1
    function dimOff() { question = "done"; command(5, 1); command(4, 0) }
    function goOn() { question = "done"; if (shown) goLive.restart() }

    // ---- by itself: CarPlay in the tile and in full view, and the way from one to the other ----
    property bool fresh: true                     // not in full view since the app was opened
    // "": it stays where it is. "opening": on its way to full view by itself. "returning": the car took full view away for the camera or a call, and has
    // put the app on the home screen after it: it goes back once that is over
    property string way: ""
    property int asks: 0                          // how often the unit has been asked for that
    property bool met: false                      // an iPhone has been there since the app was opened
    property int was: 0                           // layoutState before this one
    onLayoutStateChanged: {
        if (layoutState === 3 && was === 4 && lent > 0) way = "returning"; else if (way === "returning" || layoutState !== 3) way = ""
        was = layoutState
        if (way === "returning") { if (lent === 2) goBack.restart(); else if (!justLent.running) stays.restart() }
        if (layoutState === 2) { fresh = true; met = false } else if (car === 2) met = true
        if (layoutState === 4) fresh = false
        else if (layoutState === 3 && fresh) open()
    }
    onShownChanged: if (shown) { goLive.restart(); findLanguage() } else { goLive.stop(); command(2, 0) }
    onCarChanged: {
        if (car !== 2) return
        if (steps) question = "done"              // the iPhone has just come: that was the last step
        if (shown) goLive.restart()
        if (layoutState === 3 && (fresh || !met)) open()      // as the car's own page does it, but one that comes back leaves the home screen alone
        if (layoutState !== 2) met = true
    }
    function open() { way = "opening"; asks = 0; goFull.interval = 400; goFull.restart() }      // the unit is still moving the tile
    Timer {
        id: goFull
        onTriggered: {
            if (plane.way !== "opening" || plane.lent === 1) return      // the camera comes first: onLentChanged goes on with it
            if (plane.asks >= 3) { plane.way = ""; return }
            plane.asks++; plane.fullScreenAsked()
            interval = 1500; restart()            // in the log of a car the unit was there within 0.3 seconds, 31 times of 31. If it is not, it is asked again
        }
    }
    onLentChanged: {
        if (lent === 1) { justLent.restart(); return }
        if (way === "opening" && !goFull.running) { goFull.interval = 400; goFull.restart() }
        if (way !== "returning") return
        if (lent === 0) way = ""
        else goBack.restart()      // whichever comes last
    }
    Timer { id: justLent; interval: 2500 }        // the unit leaves full view by itself 1.3 to 2 seconds after a message has come. Later than this it was the home button
    Timer { id: goBack; interval: 400; onTriggered: if (plane.way === "returning" && plane.layoutState === 3 && plane.lent !== 1) plane.toFull() }
    Timer { id: stays; interval: 1500; onTriggered: if (plane.lent === 1 && plane.way === "returning") plane.way = "" }      // home was pressed during a call: it stays there
    Timer { id: goLive; interval: 500; onTriggered: if (plane.shown && plane.live < 1 && !plane.waits) plane.show() }
    Timer { id: asked; interval: 1000 }           // until the answer is here, there is no button to press
    function toFull() { way = ""; fullScreenAsked() }
    function show() { asked.restart(); command(2, 1) }

    function hex(n) { return (n >>> 0).toString(16).toUpperCase() }
    property string report: [hex(sum), like ? hex(like) + (moved < 0 ? "" : "+") + moved : "NONE", hex(ui), hex(code)].join(" ")

    // Only an IHU 3.2 can read what an adapter says of itself, and only with the map turned on
    property string reportSays: device.indexOf("model") >= 0 ? "" : under ? "An IHU 3.0 cannot read what the adapter is. So the logs are what helps."
        : "It is not known yet what the adapter is. Turn on the map on the driver display, connect through the adapter, and come back here."

    property string says: {
        if (car === -3) return "Another CarPlay app is running, and only one can. Uninstall Lysview if you have it, then restart the screen."
        if (car === -2) return "This car's CarPlay program is not known yet, so nothing was changed. Please report your IHU version and this, or a photo of it:\n" + report
        if (car === -1) return "The car's CarPlay program is out of reach. Nothing was changed."
        if (car === 0) return "Looking for the car's CarPlay program."
        if (setup) return "One question before the first start."
        if (live === 3) return "The iPhone connects once more, for the full view. This takes about 10 seconds."
        if (live === -5) return "The iPhone did not come back. Unplug it and connect it again."
        if (car === 1) return "Connect the iPhone."
        if (live === -1) return "The car's CarPlay picture was not found."
        if (live === -2) return "The car's CarPlay program did not answer."
        if (live === -3) return "The iPhone sent no picture."
        if (live === -4) return "The car has no second video decoder free."
        if (away) return "CarPlay is shown in full view."
        if (live === 1 || goLive.running || asked.running) return "Opening CarPlay."
        return "The iPhone is connected."
    }

    // 60 a second, decoded by the processor: in the car an iPhone sent about half of what it was asked for, and the video chip is CarPlay's.
    // 0.3.0 let one choose; what was chosen there is changed once. If the processor's decoder ends the app, the core takes the video chip by itself.
    function dimBest() { command(5, 0); command(4, 60) }
    onDimRateChanged: if (dimRate === 30 && dim === 1) dimBest()
    onDimChanged: {
        if (dimRate === 30 && dim === 1) dimBest()
        if (dim === -1) command(5, 1)             // it was on and did no good: not asked about at the next start
    }

    // The iPhone learns of the map when it connects, so it is chosen while CarPlay is not on the screen.
    property string dimSays: {
        if (dim === -5) return "It was turned off, as CarPlay fell behind. It is tried again when the iPhone connects."
        if (dim === -4) return "No decoder could be had for it."
        if (dim === -3) return "This car has another CarPlay program. There is no map for it yet."
        if (dim === -2) return "The car's CarPlay program is out of reach."
        if (dim === -1) return "The iPhone did not connect with it, so it was turned off."
        if (dim > 0 && route === 2) return "The car's own navigation is guiding, which ends the iPhone's route. Cancel it there."
        if (dim === 0 && under) return "New on this unit: try it while parked. It may stutter, freeze or stop CarPlay. If it does, turn it off here."
        if (dim === 0) return "An experiment: it may stutter, freeze or stop CarPlay. If it does, turn it off here."
        if (dim === 1) return "Show the car's own map on the driver display, but start no route in it. Then connect the iPhone."
        if (dim === 3) return "Asking the iPhone for its map."
        if (dim === 4) return "This iPhone sends no map."
        if (dim === 5) return "The map is there."
        return "Unplug the iPhone and connect it again."
    }

    // The iPhone learns of the second finger when it connects too.
    property string pinchSays: {
        if (pinch === -2) return "This iPhone could not be told of it. One finger works as before."
        if (pinch === -1) return "This car's CarPlay library is not known yet, so nothing was changed."
        if (pinch === 0) return "New. Zooming works in a car with an IHU 3.2. If CarPlay takes no touches with it, turn it off here."
        if (pinch === 2) return "Unplug the iPhone and connect it again."
        return "Zoom with two fingers. Apple Maps needs iOS 26 for it."
    }

    // what can be chosen: in full view, while CarPlay is not on the screen
    property string page: ""                      // what is open of it: "" the choices themselves, "look" what the map shows, "report" what somebody needs who reports an adapter
    onChoicesChanged: if (!choices) page = ""
    property bool choices: full && !showing && !setup && car > 0 && live !== 1 && live !== 3 && !goLive.running && !asked.running

    Rectangle {
        id: box
        objectName: "box"
        visible: plane.safeWidth > 0
        x: plane.safeX; y: plane.safeY
        width: plane.safeWidth; height: plane.safeHeight
        clip: true
        color: plane.showing && plane.under ? "transparent" : T.surface

        Column {
            id: middle
            visible: !plane.showing && !(plane.setup && plane.full) && plane.page === ""
            anchors.centerIn: parent; anchors.verticalCenterOffset: (plane.freeY - plane.safeY) / 2 - (plane.choices ? choice.height / 2 + 18 : 0)
            width: parent.width - 72
            spacing: 32
            Image { anchors.horizontalCenter: parent.horizontalCenter; width: 64; height: 64; source: "phone.png"; opacity: plane.car === 2 ? 1 : 0.5 }
            Text {
                objectName: "says"
                width: parent.width; horizontalAlignment: Text.AlignHCenter
                text: plane.tr(plane.says); color: T.text; font.pixelSize: 32; wrapMode: Text.WordWrap
            }
            Key {                                  // only where it does not go on by itself
                objectName: "again"
                visible: plane.shown && !plane.setup && (plane.away || !asked.running && !goLive.running) && (plane.car === 2 ? plane.live < 1 || plane.away : plane.car === 1 && !plane.large)
                width: parent.width; height: 120
                label: plane.car === 1 ? "Use the full size" : plane.live < 0 ? "Try again" : "CarPlay"
                onTapped: {
                    if (!plane.large) plane.command(1, 1)
                    if (plane.car === 2) plane.show()
                    if (plane.car === 2 && plane.away) plane.toFull()
                }
            }
        }

        Column {
            id: ask
            objectName: "ask"
            visible: plane.setup && plane.full && !plane.steps
            anchors.centerIn: parent
            width: parent.width - 96
            spacing: 32
            Text { width: parent.width; text: plane.tr("Show the iPhone's map on the driver display?"); color: T.text; font.pixelSize: 40; wrapMode: Text.WordWrap }
            Text { width: parent.width; text: plane.tr("It appears between the gauges, behind the steering wheel, while CarPlay stays on this screen."); color: T.text; font.pixelSize: 28; wrapMode: Text.WordWrap }
            Text { width: parent.width; text: plane.tr("This is still an experiment. It may stutter, freeze or stop CarPlay, and this screen may restart."); color: T.text2; font.pixelSize: 28; wrapMode: Text.WordWrap }
            Key { objectName: "askYes"; width: parent.width; height: 110; size: 36; label: "Turn it on"; onTapped: { plane.question = "steps"; plane.dimBest() } }
            Key { objectName: "askNo"; width: parent.width; height: 110; size: 36; on: false; label: "Leave it off"; onTapped: { plane.dimOff(); plane.goOn() } }
            Text { width: parent.width; text: plane.tr("To change it later, unplug the iPhone and open this app."); color: T.text2; font.pixelSize: 24; wrapMode: Text.WordWrap }
        }

        Column {
            objectName: "steps"
            visible: plane.setup && plane.full && plane.steps
            anchors.centerIn: parent
            width: parent.width - 96
            spacing: 32
            Text { width: parent.width; text: plane.tr("It is on. Two things are left to do:"); color: T.text; font.pixelSize: 40; wrapMode: Text.WordWrap }
            Text { width: parent.width; text: plane.tr("1.  In the car's Settings, open My Car, Displays, Driver Display Information, and choose Show Map."); color: T.text; font.pixelSize: 30; wrapMode: Text.WordWrap }
            Text { objectName: "step2"; width: parent.width; text: plane.tr(plane.car === 2 ? "2.  Unplug the iPhone and connect it again." : "2.  Connect the iPhone."); color: T.text; font.pixelSize: 30; wrapMode: Text.WordWrap }
            Text { width: parent.width; text: plane.tr("Start no route in the car's own navigation: that ends the iPhone's."); color: T.text2; font.pixelSize: 28; wrapMode: Text.WordWrap }
            Key { objectName: "stepsDone"; width: parent.width; height: 110; size: 36; label: "Done"; onTapped: plane.goOn() }
        }

        Column {
            id: choice
            visible: plane.choices && plane.page === ""
            x: 36; width: parent.width - 72
            anchors.bottom: parent.bottom; anchors.bottomMargin: 36
            spacing: 24
            Choice {
                objectName: "dimPart"
                width: parent.width
                name: "dim"; label: "Map on the driver display"; says: plane.dimSays
                on: plane.dim > 0 || plane.dim < -3
                onChosen: if (yes) plane.dimBest(); else plane.dimOff()
            }
            Row {
                width: parent.width
                spacing: 12
                Key { objectName: "toLook"; visible: plane.dim > 0; width: (parent.width - 12) / 2; height: 72; size: 26; label: "What the map shows"; onTapped: plane.page = "look" }
                Key { objectName: "toReport"; width: plane.dim > 0 ? (parent.width - 12) / 2 : parent.width; height: 72; size: 26; label: "Report an adapter"; onTapped: plane.page = "report" }
            }
            Choice {
                objectName: "pinchPart"
                width: parent.width
                name: "pinch"; label: "Two fingers on CarPlay"; says: plane.pinchSays
                on: plane.pinch > 0 || plane.pinch === -2
                onChosen: plane.command(6, yes ? 2 : 1)
            }
        }

        Column {
            objectName: "look"
            visible: plane.choices && plane.page === "look"
            anchors.centerIn: parent
            width: parent.width - 72
            spacing: 24
            Pick { width: parent.width; name: "show"; label: "On the driver display"; names: ["Map and turns", "Map only", "Turns only"]; now: plane.mapShow; onChosen: plane.command(7, which) }
            Pick { width: parent.width; name: "card"; visible: plane.mapShow === 0; label: "Next turn"; names: ["Top", "Left", "Right", "Automatic"]; now: plane.mapCard; onChosen: plane.command(8, which) }
            Pick { width: parent.width; name: "border"; label: "Border around the turns and text"; names: ["Normal", "Thinner", "Thinnest"]; now: plane.mapSize; onChosen: plane.command(11, which) }
            Row {
                width: parent.width
                spacing: 24
                Pick { width: (parent.width - 24) / 2; name: "arrival"; label: "Time of arrival"; names: ["Show", "Hide"]; now: plane.mapArrival; onChosen: plane.command(9, which) }
                Column {
                    visible: plane.mapShow !== 2
                    width: (parent.width - 24) / 2
                    spacing: 8
                    Text { text: plane.tr("Zoom"); color: T.text; font.pixelSize: 28 }
                    Item {
                        width: parent.width; height: 72
                        Key { objectName: "further"; width: 100; height: 72; label: "\u2212"; on: plane.mapZoom > -5; onTapped: if (on) plane.command(10, plane.mapZoom - 1) }
                        Text {
                            objectName: "zoomSays"
                            anchors.centerIn: parent; color: T.text; font.pixelSize: 32
                            text: plane.mapZoom > 0 ? "+" + plane.mapZoom : plane.mapZoom < 0 ? "\u2212" + -plane.mapZoom : "0"
                        }
                        Key { objectName: "closer"; width: 100; height: 72; anchors.right: parent.right; label: "+"; on: plane.mapZoom < 5; onTapped: if (on) plane.command(10, plane.mapZoom + 1) }
                    }
                }
            }
            Text { width: parent.width; text: plane.tr("A thinner border makes the turns and their text smaller too, from the next time the iPhone connects. Made for Apple Maps. Google Maps may ignore all but the zoom, Waze has no zoom."); color: T.text2; font.pixelSize: 24; wrapMode: Text.WordWrap }
            Key { objectName: "lookDone"; width: parent.width; height: 96; size: 32; label: "Done"; onTapped: plane.page = "" }
        }

        Column {
            objectName: "report"
            visible: plane.choices && plane.page === "report"
            anchors.centerIn: parent
            width: parent.width - 72
            spacing: 18
            Text { width: parent.width; text: plane.tr("Report an adapter"); color: T.text; font.pixelSize: 40; wrapMode: Text.WordWrap }
            Text { width: parent.width; text: plane.tr("Take a photo of this page. Then scan the code, which opens a form, and put the photo there."); color: T.text; font.pixelSize: 26; wrapMode: Text.WordWrap }
            Text { objectName: "reportLine"; width: parent.width; text: plane.hex(plane.sum) + (plane.device ? "\n" + plane.device : ""); color: T.text; font.pixelSize: text.length > 100 ? 18 : 26; wrapMode: Text.Wrap }
            Text { objectName: "reportSays"; visible: text !== ""; width: parent.width; text: plane.tr(plane.reportSays); color: T.text2; font.pixelSize: 24; wrapMode: Text.WordWrap }
            Image { anchors.horizontalCenter: parent.horizontalCenter; width: 246; height: 246; source: "report.png"; smooth: false }
            Text { width: parent.width; text: plane.tr("Please add the logs too. Make a folder named CarPlay-logs on a USB stick, and plug it in."); color: T.text2; font.pixelSize: 24; wrapMode: Text.WordWrap }
            Key { objectName: "reportDone"; width: parent.width; height: 72; size: 32; label: "Done"; onTapped: plane.page = "" }
        }

        Key {                                      // the way there from the home screen, where there is no room for it
            objectName: "toDim"
            visible: plane.layoutState === 3 && !plane.showing && (plane.setup || plane.car === 1 && plane.large && !goLive.running && !asked.running)
            x: 36; width: parent.width - 72; height: 72; size: 28
            anchors.bottom: parent.bottom; anchors.bottomMargin: 24
            on: plane.setup
            label: plane.setup ? "Continue" : "Map and two fingers"
            onTapped: plane.toFull()
        }

        Text {
            objectName: "small"
            x: 40; width: parent.width - 80
            anchors.bottom: parent.bottom; anchors.bottomMargin: 36
            visible: plane.full && plane.showing && plane.pictureHeight > 0 && plane.pictureHeight < 600
            color: T.text2; font.pixelSize: 24; wrapMode: Text.WordWrap
            text: plane.tr("For the full size, unplug the iPhone and connect it again. If it stays small, restart the screen without the iPhone.")
        }
        MouseArea {
            objectName: "touch"
            anchors.fill: parent; enabled: plane.showing
            property bool inFull: false               // a finger that came down in full view and lets go on the home screen is no tap there
            onPressed: { inFull = plane.full; if (inFull) plane.command(3, 1) }
            onClicked: if (!inFull && !plane.full) plane.toFull()
        }
    }
}
