// CarPlay Full - the words of another language, as in Homebrew. The page is written in English, and a text is only translated where it is drawn
// (tr() in main.qml). So the English text is the key in lang/<id>.json, see docs/translating.md. What has no translation is shown in English.
.pragma library

var LANGUAGES = ["de", "es", "ko", "pl", "ro", "zh-Hans", "zh-Hant"]       // the files in lang/, as the page cannot list a folder

function say(file, text) {
    if (file.words.hasOwnProperty(text)) return file.words[text]
    function part(t) { return say(file, t) }
    var lines = text.split("\n")
    if (lines.length > 1) return lines.map(part).join("\n")
    var sentences = text.replace(/([.!?]) +(?=[A-Z])/g, "$1\n").split("\n")
    return sentences.length > 1 ? sentences.map(part).join(file.join !== undefined ? file.join : " ") : text
}

// which one to show; names: what the user or the unit calls it, the most wanted first, like pl, pl_PL or zh-Hans-CN
function pick(names) {
    for (var i = 0; i < names.length; i++) {
        var name = String(names[i]).trim().replace(/_/g, "-").toLowerCase(), first = name.split("-")[0]
        if (first === "en") return "en"
        if (first === "zh") first = /^zh-(hant|tw|hk|mo)/.test(name) ? "zh-hant" : "zh-hans"       // two ways of writing
        for (var k = 0; k < LANGUAGES.length; k++) if (LANGUAGES[k].toLowerCase() === first) return LANGUAGES[k]
    }
    return "en"
}
