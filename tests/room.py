"""Whether every text that is to be seen has its place: for test_page.py and test_languages.py."""


def room(box):
    """box: the tree of the app's place (page51.cpp). Gives (the texts as they are drawn, what is wrong)"""
    areas, wrong = [], []
    x, y, w, h = box["rect"]

    def walk(item, key):
        text, (l, t, wide, high) = item.get("text"), item["rect"]
        if "size" in item: key = item["rect"]          # only a button (Key) has that: its text has to be inside it
        if text:
            r, b = l + min(wide, item["contentWidth"] or wide), t + max(high, item["contentHeight"])
            if l < x or t < y or r > x + w or b > y + h or item.get("truncated"): wrong.append("'%s' is not inside: %s" % (text, (l, t, r, b)))
            if item["contentWidth"] > wide + 1: wrong.append("'%s' is wider than its place" % text)
            if key and (l < key[0] + 4 or r > key[0] + key[2] - 4): wrong.append("'%s' is too wide for its button" % text)
            areas.append((l, t, r, b, text))
        for child in item["children"]: walk(child, key)
    walk(box, None)
    for i, a in enumerate(areas):
        for b in areas[i + 1:]:
            if a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]: wrong.append("'%s' and '%s' are not apart" % (a[4], b[4]))
    return [a[4] for a in areas], wrong
