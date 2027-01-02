# Translating CarPlay Full

It works as in [Homebrew](https://github.com/aaayd/SPAppstore/blob/main/docs/translating.md): the app is written in English, and each other language is
one file, `qml/lang/<id>.json`. A text that a file does not have is shown in English. All the files come with the app, as it has no connection of its own.

German, Polish, Romanian and Chinese (simplified and traditional) are AI-generated drafts that no native speaker has reviewed yet, and so is the page **Report an adapter** in Spanish and Korean. Corrections are welcome.

## Which language is shown

1. The one that was chosen in Homebrew, under *Settings > Language*. CarPlay Full looks there each time it is opened. If it does not have that
   language, it is in English.
2. With **Automatic** there, or without Homebrew, the one that the unit reports.
3. English, if there is no file for that.

There is no choice in CarPlay Full itself: its page can read a file but not write one, as that hangs Qt 5.1.0. To keep a choice, CarPlay Core would
have to store it.

## The file

```json
{
 "id": "pl",
 "title": "Polski",
 "words": {
  "Connect the iPhone.": "Podłącz iPhone'a."
 }
}
```

* `id`: the name of the file. `title`: what the language calls itself.
* `words`: the English text, exactly as it is in the program, and its translation. A text of several sentences is looked for as a whole first and then
  sentence by sentence: one line for each sentence is enough.
* `join`: what goes between two sentences, `""` for Chinese. Without it: a space.

Homebrew's placeholders and plurals are not there, as no text here needs them.

The names in the car's own menu (My Car, Displays, Driver Display Information, Show Map) are still in English. If you know what your car calls them
in your language, please put that in.

For a new language, add its file, and its id to `LANGUAGES` in `qml/Words.js`.

## Checking it

```sh
python tools/translations.py
python carplay-core/build.py --app . && python tests/test_languages.py pictures
```

The first lists what is missing, and fails only if a file is broken. The second goes through the page in each language, and fails if a text has no room. It
puts a picture of each state in `pictures`. Keep the texts under the two switches to two lines, and those on buttons short.

After a push to main, the [translations](../.github/workflows/translations.yml) workflow writes what is missing into an issue, and closes it when all is there.

## For those who change the page

Write texts in English. `Key`, `Pick` and `Choice` translate what they are given. Around the text of any other `Text` goes `tr()`. A name that is never
translated goes into `tools/not-translated.txt`.
