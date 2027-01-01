# For contributors and coding agents

## These rules are binding

[CarPlay Core's rules](https://github.com/nis057489/Sensus-CarPlay-Core/blob/main/AGENTS.md) hold here too, with those below. Read both before you write
anything. **A change that breaks one of them is not merged, even if it works and all tests pass.** Only the maintainer makes an exception, before the code is
written. If the code already there breaks a rule somewhere, that does not allow it a second time. If you cannot keep to a rule, stop and ask.

## What belongs here

- **Only the page and the app's settings.** What talks to the iPhone, the screen or `DiPO.exe` belongs in CarPlay Core, in a pull request of its own there.
- **Never change files in `carplay-core/` from here.** Only the commit that it points to changes, and that commit has to be on the core's `main`.
- **Settings are made on the car's screen,** never only in a file on a USB stick.

## Patterns

| For | Do it like this | Copy from |
|---|---|---|
| How things stand | The core tells it through the properties at the top of `main.qml`. The page never works out from times or places what the core knows | `live`, `dim`, `lent` |
| Something that follows from that | A binding, not a property that several handlers set | `large`, `shown`, `showing` |
| Telling the core something | `command(what, value)`, with its number explained at the signal | `command` in `main.qml` |
| What the page says | One list of cases, the most important first, each with one plain sentence that says what to do | `says` in `main.qml` |
| A text | In English, with `tr()` where it is drawn. `Key`, `Pick` and `Choice` do that themselves. See [docs/translating.md](docs/translating.md) | `says` in `main.qml` |
| On or off | `Choice` | `qml/Choice.qml` |
| One of a few | `Pick`, with its names in a list | `qml/Pick.qml` |
| A button | `Key` | `qml/Key.qml` |
| A colour | By the role it plays | `qml/Theme.js` |

- **Something with more than two stages is one property with named or listed values.** Do not add another `bool` beside those that are there.
- **A `Timer` runs once** and has a comment that says what it waits for and how long that took in a car. None that repeats, and none to win a race.
- **Lists are plain arrays given to a `Repeater`.** No copy of a part for each entry.
- **Nothing moves or is drawn while nothing has changed.** The page lies over 60 pictures a second. No effects, no shaders, no endless animations.
- **A page that is not seen does no work.**
- **The unit has Qt 5.1.0:** `import QtQuick 2.0`, and JavaScript as it was then, with `var` and `function`. No `let`, no `=>`, no Qt Quick Controls.
- **A finger in a moving car:** what can be tapped is at least 60 dots high.
- Whatever is tapped or read by a test has an `objectName`.

## Before you push

All of this is required:

1. `python carplay-core/build.py --app .` and the same with `--fake30` build.
2. `python tests/test_page.py` and `python tests/test_languages.py` pass, without a warning from Qt. A fix comes with a check that fails without it.
3. You have looked at the page in a screenshot (`python tests/test_page.py folder`) if it looks different now.
4. You have read your whole diff once more against each rule, and put right what did not hold.
5. One change for each commit. A pull request that needs one in CarPlay Core says so in its first line, and says what was tried in a car, or that nothing was.
