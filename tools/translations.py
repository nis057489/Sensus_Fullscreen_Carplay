#!/usr/bin/env python3
"""CarPlay Full - are the files in qml/lang sound, and which texts have no translation yet? See docs/translating.md. Made after Homebrew's.

  python tools/translations.py            what is missing; ends with an error only if a file is broken
  python tools/translations.py --issue F  also writes it to F, as the text of an issue; F is empty if nothing is missing

The texts are looked for in the source: all that is in quotes and reads like words. What is never drawn is in tools/not-translated.txt."""
import glob
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STRING = re.compile(r'"((?:[^"\\\n]|\\.)*)"')


def read(*path):
    with open(os.path.join(HERE, *path), encoding="utf-8") as f:
        return f.read()


def languages():
    return {os.path.basename(p)[:-5]: json.loads(read(p)) for p in sorted(glob.glob(os.path.join(HERE, "qml", "lang", "*.json")))}


def faults(langs):
    listed = json.loads(re.search(r"^var LANGUAGES = (\[.*?\])", read("qml", "Words.js"), re.M).group(1))
    bad = [] if sorted(listed) == sorted(langs) else ["LANGUAGES in qml/Words.js has %s, and qml/lang has %s" % (sorted(listed), sorted(langs))]
    for name, lang in langs.items():
        if lang.get("id") != name or not lang.get("title") or not isinstance(lang.get("words"), dict):
            bad.append("%s: it needs its id, a title and words" % name)
            continue
        bad += ["%s: %r is empty" % (name, key) for key, to in lang["words"].items() if not isinstance(to, str) or not to.strip()]
    return bad


def sentences(text):
    """as say() in Words.js takes a text apart"""
    return [p for line in text.split("\n") for p in re.split(r"(?<=[.!?]) +(?=[A-Z])", line) if p]


def drawn():
    """{text: where}"""
    out = {}
    for path in sorted(glob.glob(os.path.join(HERE, "qml", "*.qml"))):
        for number, line in enumerate(read(path).split("\n"), 1):
            line = re.sub(r"(^|\s)//.*", "", line)
            if line.startswith("import "):
                continue
            for found in STRING.findall(line):
                text = found.replace("\\n", "\n").replace('\\"', '"')
                if re.match(r"[A-Z][a-z]", text) or re.search(r"[a-z]{2,} [a-z]{2,}", text):
                    out.setdefault(text, "%s:%d" % (os.path.basename(path), number))
    return out


def missing(words, texts):
    out = {}
    for text, where in texts.items():
        for line in [text] if text in words else text.split("\n"):
            for part in [line] if line in words else sentences(line):
                if part not in words:
                    out[part] = where
    return out


def main():
    sys.stdout.reconfigure(encoding="utf-8")             # Windows would stop at the Chinese name of a language
    langs = languages()
    bad = faults(langs)
    for b in bad:
        print("BROKEN  " + b)
    if bad:
        return 1
    not_these = read("tools", "not-translated.txt").split("\n")
    texts = {t: where for t, where in drawn().items() if t not in not_these}
    parts = []
    for name, lang in langs.items():
        lacks = missing(lang["words"], texts)
        print("%s (%s): %d texts, %d missing" % (lang["title"], name, len(lang["words"]), len(lacks)))
        for text, where in lacks.items():
            print("  %s   [%s]" % (text, where))
        if lacks:
            parts.append("### %s (`qml/lang/%s.json`): %d\n\n" % (lang["title"], name, len(lacks)) + "\n".join("- [ ] `%s` (%s)" % x for x in lacks.items()))
    if "--issue" in sys.argv:
        with open(sys.argv[sys.argv.index("--issue") + 1], "w", encoding="utf-8", newline="\n") as f:
            if parts:
                f.write("These texts are shown in English, because the language files have no translation of them. How to add one: docs/translating.md.\n\n" + "\n\n".join(parts)
                        + "\n\nThis list is written by `.github/workflows/translations.yml` at each push to main, and the issue is closed when nothing is missing.\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
