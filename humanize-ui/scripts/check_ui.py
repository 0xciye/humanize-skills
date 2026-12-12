#!/usr/bin/env python3
"""scan ui files for mechanical ai-slop tells. findings are candidates: confirm each by reading."""
import argparse
import colorsys
import re
import sys
from pathlib import Path

MARKUP = {".html", ".htm", ".jsx", ".tsx", ".vue", ".svelte"}
STYLE = {".css", ".scss"}
SKIP_DIRS = {".git", "node_modules", "dist", "build", ".next", "out", "coverage", "vendor"}
RANK = {"HIGH": 0, "MEDIUM": 1, "LOW": 2}

EMDASH = "\u2014"
EMOJI = re.compile("[\U0001F300-\U0001FAFF\u2600-\u27BF\u2B50\u2705\u274C]")
CTA = re.compile(r"^\s*(get started|learn more|try now|try it now|explore|discover|start now)\s*[\u2192\u2197>]?\s*$", re.I)
BUZZ = re.compile(r"\b(ai[- ]powered|next[- ]generation|revolutionary|seamless(ly)?|cutting[- ]edge|"
                  r"effortless(ly)?|ultimate|powerful|game[- ]changing|supercharge|unleash|elevate)\b", re.I)
STATS = re.compile(r"(?<![\w.])\d[\d,.]*\s*[KMB]?\+(?!\w)|\b99\.9+\s*%|\b\d+\s*%\s+(faster|more|less|uptime)\b|"
                   r"\b\d+x\s+faster\b|[+-]\d+(\.\d+)?\s*%\s+(this|last|vs|from)\b", re.I)
EMPTY = re.compile(r"^\s*(no data( available| found)?|nothing (here|to show)|no results( found)?|no items)\.?\s*$", re.I)
CLAIMS = re.compile(r"\b(soc ?2|iso ?27001|hipaa[- ]compliant|gdpr[- ]compliant|enterprise[- ]grade|bank[- ]level|military[- ]grade)\b", re.I)
FILLER = re.compile(r"\b(john doe|jane doe|johndoe@|janedoe@|lorem ipsum|acme (inc|corp)|let's build something)\b", re.I)
SECTIONS = re.compile(r"^\s*(how it works|trusted by[\w ]*|most popular|what our (customers|users) say|loved by[\w ]*)\s*$", re.I)
DEFAULT_FONTS = re.compile(r"\b(Inter|Geist(?: Mono)?|Space Grotesk|JetBrains Mono|Fira Code)\b")
AI_ICONS = re.compile(r"\b(Sparkles?|Wand2?|WandSparkles|Zap|Gem|Bot|BrainCircuit|Stars?)\b")


def ListFiles(paths):
    for p in map(Path, paths):
        if p.is_file():
            yield p
        elif p.is_dir():
            for f in sorted(p.rglob("*")):
                if f.is_file() and f.suffix in MARKUP | STYLE and not SKIP_DIRS & set(f.parts):
                    yield f


def Blank(src, pattern, flags=re.S | re.I):
    # replace matches with spaces but keep newlines so line numbers stay right
    return re.sub(pattern, lambda m: re.sub(r"[^\n]", " ", m.group()), src, flags=flags)


def LineOf(src, pos):
    return src.count("\n", 0, pos) + 1


def Hex(value):
    v = value.strip().lstrip("#")
    if len(v) in (3, 4):
        v = "".join(c * 2 for c in v[:3])
    if len(v) not in (6, 8) or not re.fullmatch(r"[0-9a-fA-F]+", v):
        return None
    return tuple(int(v[i:i + 2], 16) for i in (0, 2, 4))


def Color(value):
    value = value.strip().lower()
    if value.startswith("#"):
        return Hex(value)
    m = re.match(r"rgba?\(\s*(\d+)[ ,]+(\d+)[ ,]+(\d+)\s*(?:[,/]\s*([\d.]+%?))?\)", value)
    if m and (m.group(4) is None or m.group(4) in ("1", "1.0", "100%")):
        return tuple(int(m.group(i)) for i in (1, 2, 3))
    return {"white": (255, 255, 255), "black": (0, 0, 0)}.get(value)


def Contrast(a, b):
    def Lum(rgb):
        c = [x / 255 for x in rgb]
        c = [x / 12.92 if x <= 0.03928 else ((x + 0.055) / 1.055) ** 2.4 for x in c]
        return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]
    hi, lo = sorted((Lum(a), Lum(b)), reverse=True)
    return (hi + 0.05) / (lo + 0.05)


def Hues(text):
    words = {"blue": 220, "indigo": 240, "violet": 270, "purple": 280, "fuchsia": 300, "pink": 330,
             "cyan": 190, "sky": 200, "magenta": 300}
    hues = [words[w] for w in re.findall(r"\b(" + "|".join(words) + r")\b", text.lower())]
    for h in re.findall(r"#[0-9a-fA-F]{3,8}\b", text):
        rgb = Hex(h)
        if rgb:
            hh, ll, ss = colorsys.rgb_to_hls(*(x / 255 for x in rgb))
            if ss > 0.25 and 0.15 < ll < 0.9:
                hues.append(hh * 360)
    return hues


def SlopGradient(text):
    hues = Hues(text)
    purple = any(255 <= h <= 300 for h in hues)
    other = any(180 <= h < 255 or 300 < h <= 345 for h in hues)
    return purple and other


def Check(path, src, out, project):
    ext = path.suffix.lower()
    is_markup = ext in MARKUP

    def Add(pos, prio, rule, msg):
        out.append((prio, str(path), LineOf(src, pos), rule, msg))

    code = Blank(src, r"<!--.*?-->|/\*.*?\*/")
    if ext == ".scss":
        code = Blank(code, r"(?<![:\"'])//[^\n]*", re.M)
    text_src = Blank(code, r"<(script|style)\b.*?</\1>") if is_markup else ""

    if is_markup:
        for m in re.finditer(EMDASH, text_src):
            Add(m.start(), "HIGH", "R-02", "em dash in ui text")
        arrows, markers = [], []
        for m in re.finditer(r">([^<>{}]+)<", text_src):
            t, pos = m.group(1), m.start(1)
            if not t.strip():
                continue
            if EMOJI.search(t):
                Add(pos, "MEDIUM", "R-04", f"emoji as decoration: {t.strip()[:50]!r}")
            if CTA.match(t):
                Add(pos, "LOW", "R-15", f"generic cta {t.strip()!r}: name the action")
            for b in BUZZ.finditer(t):
                Add(pos, "LOW", "R-16", f"buzzword {b.group()!r}")
            for s in STATS.finditer(t):
                Add(pos, "HIGH", "R-17", f"number {s.group().strip()!r}: needs a real source or remove")
            for c in CLAIMS.finditer(t):
                Add(pos, "HIGH", "R-36", f"claim {c.group()!r}: needs evidence or remove")
            if EMPTY.match(t):
                Add(pos, "HIGH", "R-27", f"empty state {t.strip()!r}: say why it is empty and the action that fills it")
            if SECTIONS.match(t):
                Add(pos, "LOW", "R-05", f"template section {t.strip()!r}: keep only if the content is real")
            if re.search(r"[\u2192\u2197]", t):
                arrows.append(pos)
            if '"' in t:
                Add(pos, "LOW", "CRAFT", f"straight quotes in ui text, use \u201c \u201d: {t.strip()[:40]!r}")
            if re.search(r"\w\.\.\.(\s|$)", t):
                Add(pos, "LOW", "CRAFT", f"'...' in ui text, use the ellipsis character: {t.strip()[:40]!r}")
            if t.count(" \u00b7 ") >= 2:
                Add(pos, "LOW", "CRAFT", f"meta string joined by middle dots: {t.strip()[:40]!r}")
            if re.fullmatch(r"\s*0[1-9]\s*[./]?\s*", t):
                markers.append(pos)
        for f in FILLER.finditer(code):
            Add(f.start(), "HIGH", "R-38", f"filler data {f.group()!r}: use an honest placeholder")
        # headings and buttons use sentence case, never title case
        for m in re.finditer(r"<(h[1-6]|button)\b[^>]*>(.*?)</\1>", text_src, re.S | re.I):
            label = re.sub(r"<[^>]*>|\{[^}]*\}", " ", m.group(2))
            words = re.findall(r"[^\W\d_]+", label)
            long = [w for w in words if len(w) > 3]
            if len(words) >= 3 and len(long) >= 2 and all(w[0].isupper() for w in long) \
                    and not all(w.isupper() for w in words):
                Add(m.start(), "LOW", "CRAFT", f"title case in <{m.group(1)}>, use sentence case: {' '.join(words)[:40]!r}")
        if len(markers) >= 2:
            Add(markers[0], "LOW", "CRAFT", "numbered markers 01/02/03: keep only for a real sequence")
        for m in re.finditer(r"<h([12])\b[^>]*>((?:(?!</h\1>).)*?)<(span|em|strong|i|mark|b)\b(?:(?!</h\1>).)*</h\1>", text_src, re.S | re.I):
            if re.sub(r"<[^>]*>", "", m.group(2)).strip():
                Add(m.start(), "MEDIUM", "CRAFT", "one word accented inside the headline: use size or weight of the whole line")
        for m in re.finditer(r"on[Pp]aste\s*=\s*[\"'{][^>]*preventDefault", code):
            Add(m.start(), "HIGH", "R-39", "paste is blocked")
        if len(arrows) >= 3:
            Add(arrows[0], "MEDIUM", "R-08", f"arrow glyph on {len(arrows)} labels: keep it only where direction helps")

        ids = set(re.findall(r"\bid=[\"']([^\"']+)[\"']", code))
        for m in re.finditer(r"\bhref=[\"'](#?|#!|javascript:[^\"']*)[\"']", code):
            Add(m.start(), "HIGH", "R-26", f"dead link href={m.group(1)!r}")
        if ext in (".html", ".htm"):
            for m in re.finditer(r"\bhref=[\"']#([\w-]+)[\"']", code):
                if m.group(1) not in ids:
                    Add(m.start(), "HIGH", "R-24", f"link to #{m.group(1)} but no element has that id")
        for m in re.finditer(r"<(div|span|li|img)\b[^>]*\son[Cc]lick\s*=", code):
            Add(m.start(), "HIGH", "R-39", f"clickable <{m.group(1)}>: use <button> or <a href>")
        # attribute text may hold jsx {...} with "=>" inside, so skip over braces
        for m in re.finditer(r"<button\b((?:\{(?:[^{}]|\{[^{}]*\})*\}|[^>{])*)>(.*?)</button>", code, re.S | re.I):
            inner_text = re.sub(r"<[^>]*>|\{[^}]*\}", "", m.group(2)).strip()
            named = re.search(r"aria-label|aria-labelledby|title=", m.group(1) + m.group(2))
            if not inner_text and not named and re.search(r"<(svg|i|img|span)\b|<[A-Z]\w*", m.group(2)):
                Add(m.start(), "HIGH", "R-39", "icon-only button without an accessible name")
        for m in re.finditer(r"\bon[Cc]lick\s*=\s*\{\s*\(\)\s*=>\s*\{\s*\}\s*\}", code):
            Add(m.start(), "HIGH", "R-26", "empty click handler: real behavior or remove the control")
        imgs = list(re.finditer(r"<img\b[^>]*>", code, re.I))
        for m in imgs:
            if not re.search(r"\balt\s*=", m.group()):
                Add(m.start(), "HIGH", "R-39", "<img> without alt")
        for m in re.finditer(r"<(img|video|iframe)\b[^>]*>", code, re.I):
            tag = m.group()
            sized = re.search(r"\bwidth\s*=", tag) and re.search(r"\bheight\s*=", tag)
            if not sized and not re.search(r"aspect-|aspect-ratio|\bfill\b", tag):
                Add(m.start(), "HIGH", "R-40", f"<{m.group(1)}> without width/height or aspect-ratio")
        if imgs and re.search(r"loading\s*=\s*[\"']lazy", imgs[0].group()):
            Add(imgs[0].start(), "HIGH", "R-40", "first image is lazy: if it is the hero, load it eagerly with fetchpriority=\"high\"")
        head = re.search(r"<head\b.*?</head>", code, re.S | re.I)
        if head:
            for m in re.finditer(r"<script\b[^>]*\bsrc=[^>]*>", head.group()):
                if not re.search(r"\b(async|defer)\b|type=[\"']module", m.group()):
                    Add(head.start() + m.start(), "HIGH", "R-40", "render-blocking script in <head>: defer or async")
        if re.search(r"<html\b", code, re.I):
            html = re.search(r"<html\b[^>]*>", code, re.I)
            if not re.search(r"\blang\s*=", html.group()):
                Add(html.start(), "HIGH", "R-39", "<html> without lang")
            if not re.search(r"<title\b", code, re.I):
                Add(html.start(), "HIGH", "R-39", "document without <title>")
            if not re.search(r"<main\b", code, re.I):
                Add(html.start(), "HIGH", "R-39", "document without <main> landmark")
            h1 = len(re.findall(r"<h1\b", code, re.I))
            if h1 != 1:
                Add(html.start(), "HIGH", "R-39", f"document has {h1} <h1>, needs exactly one")
        for m in re.finditer(r"from\s+[\"']lucide-react[\"']|<(Sparkles?|Wand2?|Zap|Gem|Bot)\b", code):
            line = code[code.rfind("\n", 0, m.start()) + 1:code.find("\n", m.end())]
            icons = AI_ICONS.findall(line)
            if icons:
                Add(m.start(), "MEDIUM", "R-04", f"generic ai icon {icons[0]!r}: use a relevant icon or none")

    for m in re.finditer(r"user-scalable\s*=\s*(no|0)|maximum-scale\s*=\s*1(\.0)?\b", code, re.I):
        Add(m.start(), "HIGH", "R-39", "viewport blocks zoom")
    for m in re.finditer(r"outline\s*:\s*(none|0)\b|\boutline-none\b", code):
        if not re.search(r"focus-visible", code):
            Add(m.start(), "HIGH", "R-32", "focus outline removed and no :focus-visible style in this file")
    for m in re.finditer(r"(linear|radial|conic)-gradient\(([^;{}]*)\)", code):
        if SlopGradient(m.group(2)):
            Add(m.start(), "MEDIUM", "R-01", "blue/purple/pink default gradient: brand or hierarchy reason, or drop")
    for m in re.finditer(r"class(Name)?\s*=\s*[\"'{`]([^\"'`]*)", code):
        cls = m.group(2)
        if re.search(r"\b(from|via|to)-(blue|indigo|violet|purple|fuchsia|pink|cyan|sky)-\d", cls) and \
                SlopGradient(" ".join(re.findall(r"(?:from|via|to)-(\w+)-\d", cls))):
            Add(m.start(), "MEDIUM", "R-01", "blue/purple/pink default gradient classes")
        if re.search(r"\buppercase\b", cls) and re.search(r"\btracking-(wider|widest|\[)", cls):
            Add(m.start(), "MEDIUM", "R-06", "uppercase label with wide tracking")
        if re.search(r"\btransition-all\b", cls):
            Add(m.start(), "MEDIUM", "R-19", "transition-all, list the properties")
        if re.search(r"\bbg-clip-text\b", cls):
            Add(m.start(), "MEDIUM", "R-01", "gradient text classes")
        if re.search(r"\bborder-l-(\[?[2-8])", cls) and re.search(r"\brounded", cls):
            Add(m.start(), "MEDIUM", "R-01", "colored bar down one side of a rounded box")
        if re.search(r"\banimate-(pulse|bounce|ping)\b", cls):
            Add(m.start(), "MEDIUM", "R-19", "endless animation class: needs a ux purpose")
    for m in re.finditer(r"\{([^{}]*)\}", code):
        block, pos = m.group(1), m.start()
        if re.search(r"text-transform\s*:\s*uppercase", block) and \
                re.search(r"letter-spacing\s*:\s*(0?\.(1[0-9]*|[2-9])\d*em|[2-9](\.\d+)?px|\d{2}px|0?\.[1-9]\d*rem)", block):
            Add(pos, "MEDIUM", "R-06", "uppercase label with wide letter-spacing")
        if re.search(r"transition\s*:\s*all\b", block):
            Add(pos, "MEDIUM", "R-19", "transition: all, list the properties (transform, opacity)")
        if re.search(r"\bease-in\b(?!-out)", block):
            Add(pos, "MEDIUM", "R-19", "ease-in on ui motion, use ease-out or a custom curve")
        if re.search(r"scale\(\s*0\s*\)", block):
            Add(pos, "MEDIUM", "R-19", "scale(0) entrance, start at scale(0.95) with opacity")
        if re.search(r"(-webkit-)?background-clip\s*:\s*text", block):
            Add(pos, "MEDIUM", "R-01", "gradient text, use size or weight instead")
        if re.search(r"border-(left|inline-start)\s*:\s*[2-9]px\s+solid", block) and re.search(r"border-radius", block):
            Add(pos, "MEDIUM", "R-01", "colored bar down one side of a rounded box")
        if re.search(r"box-shadow\s*:\s*-?[1-9]\d*px\s+-?[1-9]\d*px\s+0(px)?\s", block):
            Add(pos, "MEDIUM", "R-12", "hard offset shadow, only for a deliberate neobrutalist look")
        if re.search(r"animation[^;]*\binfinite\b", block) and not re.search(r"\bspin\b|rotate", block):
            Add(pos, "MEDIUM", "R-19", "endless animation: needs a ux purpose")
        fg = re.search(r"(?<![-\w])color\s*:\s*([^;!}]+)", block)
        bg = re.search(r"background(-color)?\s*:\s*([^;!}]+)", block)
        if fg and bg:
            a, b = Color(fg.group(1)), Color(bg.group(2))
            if a and b and Contrast(a, b) < 4.5:
                Add(pos, "HIGH", "R-25", f"contrast {Contrast(a, b):.2f}:1 ({fg.group(1).strip()} on {bg.group(2).strip()}), needs 4.5:1")
    for m in re.finditer(r"font-family\s*:[^;}]*|font-\['[^']*'\]|\b(Inter|Geist|Space_Grotesk|JetBrains_Mono)\s*\(", code):
        f = DEFAULT_FONTS.search(m.group().replace("_", " "))
        if f:
            Add(m.start(), "MEDIUM", "R-06", f"default font {f.group()!r}: write the brand reason")

    # one css rule can put glass on several selectors, so count selectors
    for m in re.finditer(r"([^{}]*)\{[^{}]*backdrop-filter[^{}]*\}|backdrop-blur", code):
        n = len(m.group(1).split(",")) if m.group(1) else 1
        project["glass"] += [(path, LineOf(src, m.end() - 1))] * n
    project["glow"] += [(path, LineOf(src, m.start())) for m in re.finditer(
        r"box-shadow\s*:\s*0(px)?\s+0(px)?\s+\d+px|shadow-\[0_0_|drop-shadow\(0 0|\bglow\b", code)]
    project["pill"] += [(path, LineOf(src, m.start())) for m in re.finditer(
        r"\brounded-full\b|border-radius\s*:\s*(999+|[5-9]\d)px", code)]
    if re.search(r"@keyframes|\banimation\s*:|\btransition\s*:|\banimate-|framer-motion|\bmotion\.", code):
        project["motion"].append(path)
    if re.search(r"prefers-reduced-motion|motion-reduce:|useReducedMotion", code):
        project["reduced"] = True


def Main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("paths", nargs="+")
    ap.add_argument("--min", choices=list(RANK), default="LOW", help="lowest priority to show")
    args = ap.parse_args()

    out = []
    project = {"glass": [], "glow": [], "pill": [], "motion": [], "reduced": False}
    files = list(ListFiles(args.paths))
    for f in files:
        Check(f, f.read_text(encoding="utf-8", errors="replace"), out, project)

    def Spread(key, cap, prio, rule, msg):
        hits = project[key]
        if len(hits) > cap:
            where = ", ".join(f"{p}:{n}" for p, n in hits[:4])
            out.append((prio, str(hits[0][0]), hits[0][1], rule, f"{msg} on {len(hits)} places ({where}...)"))

    Spread("glass", 2, "MEDIUM", "R-10", "glass/backdrop blur")
    Spread("glow", 2, "MEDIUM", "R-13", "glow")
    Spread("pill", 5, "LOW", "R-11", "fully rounded pill shape")
    if project["motion"] and not project["reduced"]:
        out.append(("HIGH", str(project["motion"][0]), 1, "R-39", "animation found but no prefers-reduced-motion handling anywhere"))

    out = sorted({r for r in out if RANK[r[0]] <= RANK[args.min]}, key=lambda r: (RANK[r[0]], r[1], r[2], r[3]))
    for i, (prio, path, line, rule, msg) in enumerate(out, 1):
        print(f"{i}. {path}:{line}: {prio} {rule} {msg}")
    counts = {k: sum(r[0] == k for r in out) for k in RANK}
    print(f"\n{len(files)} files: " + ", ".join(f"{v} {k.lower()}" for k, v in counts.items()))
    return 1 if out else 0


if __name__ == "__main__":
    sys.exit(Main())
