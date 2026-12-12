#!/usr/bin/env python3
"""check a .docx for colors, highlight, shading, non times new roman fonts, page size and margins."""
import re
import sys
import zipfile
import xml.etree.ElementTree as ET
from collections import Counter

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
A = "{http://schemas.openxmlformats.org/drawingml/2006/main}"
FONT = "Times New Roman"
BLACK = {"auto", "000000"}
PARTS = re.compile(r"word/(document|styles|footnotes|header\d*|footer\d*)\.xml$|word/theme/theme\d*\.xml$")
BORDERS = {"top", "left", "bottom", "right", "start", "end", "insideH", "insideV", "tl2br", "tr2bl", "between", "bar"}
# twips: a4 portrait and the margin ranges from report-style c1
A4 = (11906, 16838)
MARGINS = {"top": (1134, 1417), "bottom": (1134, 1417), "left": (1701, 1984), "right": (850, 1134)}
TOL = 30
# wording candidates from report-style c3, checked only with --text
WORDING = [
    (re.compile("\u2014"), "em dash"),
    (re.compile('"'), "straight quote, use \u201c \u201d"),
    (re.compile("[\U0001F300-\U0001FAFF\u2600-\u27BF\u2B50]"), "emoji"),
    (re.compile(r"\*\*|^#{1,6} |^\s*[-*] \*\*", re.M), "markdown mark"),
    (re.compile(r"trong bối cảnh|hãy cùng (tìm hiểu|khám phá)|đóng vai trò (quan trọng|then chốt|là)|"
                r"không chỉ\b.{0,80}\bmà còn|toàn diện|tối ưu hóa|^tóm lại,|cần lưu ý rằng|"
                r"các chuyên gia cho rằng|nhằm mục đích|bức tranh toàn cảnh|hệ sinh thái|hy vọng .{0,30}hữu ích", re.I | re.M),
     "ai phrase"),
    (re.compile(r"\b(delve|crucial|pivotal|seamless|leverage|utilize|testament|showcase|in today's|"
                r"it is important to note|not just .{1,40} but)\b", re.I), "ai phrase"),
]


def ThemeFonts(z):
    fonts = {}
    for name in z.namelist():
        if not re.match(r"word/theme/theme\d*\.xml$", name):
            continue
        root = ET.fromstring(z.read(name))
        for kind in ("major", "minor"):
            node = root.find(f".//{A}{kind}Font")
            if node is None:
                continue
            for slot in ("latin", "ea", "cs"):
                el = node.find(f"{A}{slot}")
                if el is not None:
                    fonts[f"{kind}{slot.capitalize()}"] = el.get("typeface", "")
    return fonts


def Where(el, parents, part):
    node = el
    while node is not None:
        tag = node.tag.replace(W, "")
        if tag == "style":
            return f"{part} style '{node.get(W + 'styleId')}'"
        if tag in ("docDefaults", "sectPr"):
            return f"{part} {tag}"
        if tag in ("p", "tc"):
            text = "".join(t.text or "" for t in node.iter(W + "t")).strip()
            return f"{part} {'paragraph' if tag == 'p' else 'table cell'} \"{text[:40]}\""
        node = parents.get(node)
    return part


def CheckPart(name, root, theme, used):
    errs = []
    part = name.split("/")[-1]
    parents = {c: p for p in root.iter() for c in p}

    def Add(el, msg):
        where = Where(el, parents, part)
        style = next((n for n in Ancestors(el, parents) if n.tag == W + "style"), None)
        if style is not None and style.get(W + "styleId") not in used:
            where += " (unused)"
        errs.append(f"{where}: {msg}")

    for el in root.iter():
        tag = el.tag.replace(W, "") if el.tag.startswith(W) else None
        if tag is None:
            continue
        if tag == "color":
            if el.get(W + "val", "auto").upper() not in {b.upper() for b in BLACK}:
                Add(el, f"text color {el.get(W + 'val')}")
            if el.get(W + "themeColor"):
                Add(el, f"theme color {el.get(W + 'themeColor')}")
        elif tag == "highlight" and el.get(W + "val", "none") != "none":
            Add(el, f"highlight {el.get(W + 'val')}")
        elif tag == "shd":
            fill, val = el.get(W + "fill", "auto"), el.get(W + "val", "clear")
            if fill.lower() not in ("auto", ""):
                Add(el, f"shading fill {fill}")
            if el.get(W + "themeFill"):
                Add(el, f"shading theme fill {el.get(W + 'themeFill')}")
            if val not in ("clear", "nil"):
                Add(el, f"shading pattern {val}")
        elif tag == "rFonts":
            for attr in ("ascii", "hAnsi", "cs", "eastAsia"):
                v = el.get(W + attr)
                if v is not None and v != FONT:
                    Add(el, f"font {attr}={v}")
            for attr in ("asciiTheme", "hAnsiTheme", "cstheme", "eastAsiaTheme"):
                v = el.get(W + attr)
                if v is not None:
                    real = theme.get(v.replace("HAnsi", "Latin").replace("Ascii", "Latin")
                                      .replace("Bidi", "Cs").replace("EastAsia", "Ea"), "")
                    if real != FONT:
                        Add(el, f"font {attr}={v} -> '{real or 'unset'}'")
        elif tag in BORDERS and el.get(W + "color", "auto").upper() not in ("AUTO", "000000"):
            Add(el, f"border color {el.get(W + 'color')}")
        elif tag == "pgSz":
            w, h = int(el.get(W + "w", 0)), int(el.get(W + "h", 0))
            if el.get(W + "orient") == "landscape" or abs(w - A4[0]) > TOL or abs(h - A4[1]) > TOL:
                Add(el, f"page {w}x{h} twips{' landscape' if el.get(W + 'orient') == 'landscape' else ''}, need A4 portrait {A4[0]}x{A4[1]}")
        elif tag == "pgMar":
            for side, (lo, hi) in MARGINS.items():
                v = abs(int(el.get(W + side, 0)))
                if not lo - 2 <= v <= hi + 2:
                    Add(el, f"margin {side} {v / 56.7:.1f} mm, need {lo / 56.7:.0f}-{hi / 56.7:.0f} mm")
    return errs


def Ancestors(el, parents):
    node = parents.get(el)
    while node is not None:
        yield node
        node = parents.get(node)


def UsedStyles(z):
    used = set()
    for name in z.namelist():
        if re.match(r"word/(document|header\d*|footer\d*|footnotes)\.xml$", name):
            data = z.read(name).decode("utf-8", "replace")
            used |= set(re.findall(r'<w:(?:pStyle|rStyle|tblStyle) w:val="([^"]+)"', data))
    styles = z.read("word/styles.xml").decode("utf-8", "replace") if "word/styles.xml" in z.namelist() else ""
    used |= set(re.findall(r'<w:style [^>]*w:default="1"[^>]*w:styleId="([^"]+)"', styles))
    used |= set(re.findall(r'<w:style [^>]*w:styleId="([^"]+)"[^>]*w:default="1"', styles))
    # a used style pulls in its base styles
    based = dict(re.findall(r'w:styleId="([^"]+)"(?:(?!</w:style>).)*?<w:basedOn w:val="([^"]+)"', styles, re.S))
    for s in list(used):
        while s in based and based[s] not in used:
            s = based[s]
            used.add(s)
    return used


def CheckText(z):
    errs = []
    for name in sorted(z.namelist()):
        if not re.match(r"word/(document|header\d*|footer\d*|footnotes)\.xml$", name):
            continue
        root = ET.fromstring(z.read(name))
        for p in root.iter(W + "p"):
            text = "".join(t.text or "" for t in p.iter(W + "t"))
            style = p.find(f"{W}pPr/{W}pStyle")
            words = re.findall(r"\w+", text)
            # vietnamese headings capitalize only the first word and proper names
            if style is not None and re.match(r"(Heading|Title)", style.get(W + "val", "")) \
                    and len(words) >= 3 and all(w[0].isupper() for w in words if w[0].isalpha()):
                errs.append(f"{name.split('/')[-1]} paragraph \"{text.strip()[:40]}\": title case heading")
            for pat, kind in WORDING:
                for m in pat.finditer(text):
                    errs.append(f"{name.split('/')[-1]} paragraph \"{text.strip()[:40]}\": {kind} '{m.group().strip()[:30]}'")
    return errs


def CheckDocx(path):
    errs = []
    with zipfile.ZipFile(path) as z:
        theme = ThemeFonts(z)
        for slot, face in sorted(theme.items()):
            if slot.endswith("Latin") and face != FONT or not slot.endswith("Latin") and face not in ("", FONT):
                errs.append(f"theme: {slot} font '{face}'")
        used = UsedStyles(z)
        for name in sorted(z.namelist()):
            if PARTS.search(name) and "/theme/" not in name:
                errs += CheckPart(name, ET.fromstring(z.read(name)), theme, used)
    return errs


def Main():
    args = [a for a in sys.argv[1:] if a not in ("--all", "--text")]
    show_all = "--all" in sys.argv
    text = "--text" in sys.argv
    if not args:
        print(__doc__)
        print("usage: check_docx.py <file.docx...> [--all] [--text]")
        return 2
    total = 0
    for path in args:
        try:
            errs = CheckDocx(path)
            if text:
                with zipfile.ZipFile(path) as z:
                    errs += CheckText(z)
        except (zipfile.BadZipFile, KeyError, ET.ParseError) as e:
            print(f"{path}: cannot read: {e}")
            return 2
        # unused template styles are noise next to real problems, so fold them unless --all
        unused = [e for e in errs if "(unused)" in e]
        shown = errs if show_all else [e for e in errs if "(unused)" not in e]
        for msg, n in Counter(shown).items():
            print(f"{path}: {msg}" + (f"  (x{n})" if n > 1 else ""))
        if unused and not show_all:
            names = sorted({re.search(r"style '([^']*)'", e).group(1) for e in unused})
            print(f"{path}: {len(unused)} problems in {len(names)} unused styles "
                  f"({', '.join(names[:5])}, ...): delete or override them, --all for details")
        print(f"{path}: {len(errs)} problems")
        total += len(errs)
    return 1 if total else 0


if __name__ == "__main__":
    sys.exit(Main())
