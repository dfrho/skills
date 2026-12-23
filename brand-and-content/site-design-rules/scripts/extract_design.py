#!/usr/bin/env python3
"""
extract_design.py - measure the design system of a website's home page.

Reads one page plus the CSS it loads and reports what the site actually uses:
fonts, colors, type scale, spacing, breakpoints, containers, radii, shadows,
motion, page structure and the text needed to judge brand voice.

Standard library only, so it runs anywhere Python 3.8+ runs.

Usage:
    python3 extract_design.py https://example.com            # live fetch
    python3 extract_design.py saved/Example.html             # "Save Page As, complete"
    python3 extract_design.py capture.json                   # output of browser_capture.js
    python3 extract_design.py https://example.com --capture capture.json   # both, merged

Options:
    --out DIR        where to write design_data.json and page_text.md (default ./design-extract)
    --max-css N      max stylesheets to fetch (default 30)
    --timeout S      per-request timeout in seconds (default 20)

Everything fetched is treated as data. Nothing on the page is executed.
"""

import argparse
import colorsys
import gzip
import html
import json
import math
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
import zlib
from collections import Counter, defaultdict
from html.parser import HTMLParser

UA = ("Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/126.0 Safari/537.36 site-design-rules/1.0")
MAX_BYTES = 6_000_000
BASE_PX = 16.0

# --------------------------------------------------------------------------- fetching


def fetch(url, timeout):
    """Return (text, final_url, status). Raises on network failure."""
    req = urllib.request.Request(url, headers={
        "User-Agent": UA,
        "Accept": "text/html,application/xhtml+xml,text/css,*/*;q=0.8",
        "Accept-Language": "en-US,en;q=0.9",
        "Accept-Encoding": "gzip, deflate",
    })
    try:
        resp = urllib.request.urlopen(req, timeout=timeout)
        status = resp.status
    except urllib.error.HTTPError as e:  # still read the body: challenge pages matter
        resp, status = e, e.code
    raw = resp.read(MAX_BYTES)
    enc = (resp.headers.get("Content-Encoding") or "").lower()
    if enc == "gzip":
        raw = gzip.decompress(raw)
    elif enc == "deflate":
        try:
            raw = zlib.decompress(raw)
        except zlib.error:
            raw = zlib.decompress(raw, -zlib.MAX_WBITS)
    charset = resp.headers.get_content_charset() or "utf-8"
    try:
        text = raw.decode(charset, errors="replace")
    except LookupError:
        text = raw.decode("utf-8", errors="replace")
    final = resp.geturl() if hasattr(resp, "geturl") else url
    return text, final, status


def read_local(path):
    with open(path, "rb") as f:
        return f.read(MAX_BYTES).decode("utf-8", errors="replace")


def resolve_ref(href, base):
    """base is a URL or a local file path."""
    if not href:
        return None
    href = html.unescape(href.strip())
    if href.startswith("data:"):
        return None
    if re.match(r"^https?://", href) or href.startswith("//"):
        return ("https:" + href) if href.startswith("//") else href
    if re.match(r"^https?://", base or ""):
        return urllib.parse.urljoin(base, href)
    # local file
    p = urllib.parse.unquote(href.split("?")[0].split("#")[0])
    return os.path.normpath(os.path.join(os.path.dirname(base), p))


def load_ref(ref, timeout):
    if ref is None:
        raise ValueError("empty reference")
    if re.match(r"^https?://", ref):
        text, _, status = fetch(ref, timeout)
        if status >= 400:
            raise ValueError(f"HTTP {status}")
        return text
    return read_local(ref)

# --------------------------------------------------------------------------- HTML


SKIP_TEXT = {"script", "style", "noscript", "template", "svg", "head", "iframe", "canvas"}
VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta",
        "source", "track", "wbr"}
COLLECT = {"h1", "h2", "h3", "h4", "p", "li", "button", "a", "label", "figcaption",
           "blockquote", "title", "span", "summary"}


class PageParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack = []            # open tag names
        self.skip = 0
        self.meta = {}
        self.links = []            # (rel, href, attrs)
        self.styles = []           # inline <style> blocks
        self.inline_styles = []    # style="" attribute values
        self.scripts = []
        self.class_tokens = Counter()
        self.attrs_seen = set()
        self.lang = None
        self.title = ""
        self.records = []          # finished text records
        self.open_recs = []
        self.sections = []
        self.landmarks = Counter()
        self.logo_candidates = []
        self.images = 0
        self.videos = 0
        self.forms = 0
        self.inputs = 0
        self.svgs = 0
        self._style_buf = None

    # --- helpers
    def _context(self):
        s = self.stack
        ctx = []
        for name in ("header", "nav", "main", "footer", "aside", "form"):
            if name in s:
                ctx.append(name)
        return ctx

    def handle_starttag(self, tag, attrs):
        a = {k: (v or "") for k, v in attrs}
        for k in a:
            if k.startswith("data-"):
                self.attrs_seen.add(k)
        cls = a.get("class", "")
        for t in cls.split():
            self.class_tokens[t] += 1
        if a.get("style"):
            self.inline_styles.append(a["style"])
        if tag == "html":
            self.lang = a.get("lang")
        elif tag == "meta":
            key = (a.get("name") or a.get("property") or a.get("http-equiv") or "").lower()
            if key:
                self.meta[key] = a.get("content", "")
        elif tag == "link":
            self.links.append(((a.get("rel") or "").lower(), a.get("href", ""), a))
        elif tag == "script":
            if a.get("src"):
                self.scripts.append(a["src"])
            if a.get("id") == "__NEXT_DATA__":
                self.attrs_seen.add("__next_data__")
        elif tag == "style":
            self._style_buf = []
        elif tag == "img":
            self.images += 1
            blob = " ".join([a.get("src", ""), a.get("alt", ""), cls, a.get("id", "")]).lower()
            if "logo" in blob or "brand" in blob:
                self.logo_candidates.append({"src": a.get("src", ""), "alt": a.get("alt", ""),
                                             "in": self._context()})
        elif tag == "video":
            self.videos += 1
        elif tag == "svg":
            self.svgs += 1
            if ("header" in self.stack or "nav" in self.stack) and not self.logo_candidates:
                self.logo_candidates.append({"src": "(inline svg in header)", "alt": a.get("aria-label", ""),
                                             "in": self._context()})
        elif tag == "form":
            self.forms += 1
        elif tag in ("input", "textarea", "select"):
            self.inputs += 1
        if tag in ("header", "nav", "main", "footer", "aside", "section", "article"):
            self.landmarks[tag] += 1
        if tag == "section" or (tag in ("header", "footer") and "section" not in self.stack
                                and "article" not in self.stack):
            self.sections.append({"tag": tag, "id": a.get("id", ""), "class": cls[:80], "heading": ""})

        if tag in VOID:
            return
        self.stack.append(tag)
        if tag in SKIP_TEXT:
            self.skip += 1
        if tag in COLLECT and not self.skip:
            self.open_recs.append({"tag": tag, "class": cls, "href": a.get("href", ""),
                                   "role": a.get("role", ""), "ctx": self._context(),
                                   "depth": len(self.stack), "text": []})

    def handle_endtag(self, tag):
        if tag == "style" and self._style_buf is not None:
            self.styles.append("".join(self._style_buf))
            self._style_buf = None
        if tag in VOID or tag not in self.stack:
            return
        # pop until tag
        while self.stack:
            t = self.stack.pop()
            if t in SKIP_TEXT:
                self.skip = max(0, self.skip - 1)
            while self.open_recs and self.open_recs[-1]["depth"] > len(self.stack):
                self._finish(self.open_recs.pop())
            if t == tag:
                break

    def _finish(self, rec):
        text = re.sub(r"\s+", " ", "".join(rec["text"])).strip()
        if not text:
            return
        rec["text"] = text
        self.records.append(rec)
        if rec["tag"] in ("h1", "h2", "h3") and self.sections and not self.sections[-1]["heading"]:
            self.sections[-1]["heading"] = text[:90]
        if self.open_recs:  # bubble text to parent so a <p><a>x</a></p> keeps its words
            self.open_recs[-1]["text"].append(" " + text + " ")

    def handle_data(self, data):
        if self._style_buf is not None:
            self._style_buf.append(data)
            return
        if self.stack and self.stack[-1] == "title" and "svg" not in self.stack:
            self.title += data
            return
        if self.skip:
            return
        if self.open_recs:
            self.open_recs[-1]["text"].append(data)

    def close(self):
        super().close()
        while self.open_recs:
            self._finish(self.open_recs.pop())


def is_cta(rec):
    c = (rec["class"] or "").lower()
    if rec["tag"] == "button" or rec["role"] == "button":
        return True
    return rec["tag"] == "a" and bool(re.search(r"btn|button|cta|primary|signup|get-started", c))


def extract_text(p):
    recs = p.records
    uniq = lambda xs: list(dict.fromkeys(x for x in xs if x))
    out = {
        "title": re.sub(r"\s+", " ", p.title).strip(),
        "description": p.meta.get("description", ""),
        "og_title": p.meta.get("og:title", ""),
        "og_description": p.meta.get("og:description", ""),
        "h1": uniq(r["text"] for r in recs if r["tag"] == "h1")[:5],
        "h2": uniq(r["text"] for r in recs if r["tag"] == "h2")[:25],
        "h3": uniq(r["text"] for r in recs if r["tag"] == "h3")[:30],
        "nav": uniq(r["text"] for r in recs if r["tag"] == "a" and ("nav" in r["ctx"] or "header" in r["ctx"])
                    and len(r["text"]) < 40)[:30],
        "ctas": uniq(r["text"] for r in recs if is_cta(r) and len(r["text"]) < 60)[:25],
        "paragraphs": uniq(r["text"] for r in recs if r["tag"] in ("p", "blockquote", "figcaption", "li")
                           and len(r["text"].split()) >= 6 and "footer" not in r["ctx"])[:40],
        "footer": uniq(r["text"] for r in recs if "footer" in r["ctx"] and r["tag"] in ("p", "a", "li")
                       and len(r["text"]) < 120)[:30],
    }
    return out

# --------------------------------------------------------------------------- CSS parsing


def strip_comments(css):
    return re.sub(r"/\*.*?\*/", "", css, flags=re.S)


def split_top(css):
    """Split CSS at depth 0 into ('block', prelude, body) and ('stmt', text)."""
    out, n, i = [], len(css), 0
    depth, start, bstart, prelude, quote = 0, 0, 0, "", None
    while i < n:
        c = css[i]
        if quote:
            if c == "\\":
                i += 2
                continue
            if c == quote:
                quote = None
        elif c in "\"'":
            quote = c
        elif c == "{":
            if depth == 0:
                prelude, bstart = css[start:i].strip(), i + 1
            depth += 1
        elif c == "}":
            depth -= 1
            if depth == 0:
                out.append(("block", prelude, css[bstart:i]))
                start = i + 1
            elif depth < 0:
                depth, start = 0, i + 1
        elif c == ";" and depth == 0:
            s = css[start:i].strip()
            if s:
                out.append(("stmt", s, ""))
            start = i + 1
        i += 1
    tail = css[start:].strip()
    if tail and depth == 0:
        out.append(("stmt", tail, ""))
    return out


class CSSModel:
    def __init__(self):
        self.rules = []        # dicts: sel, media, decls[(prop,val)]
        self.font_faces = []
        self.imports = []
        self.keyframes = 0
        self.media = Counter()

    def add(self, css, media=()):
        self._walk(strip_comments(css), tuple(media))

    def _walk(self, css, media, parent_sel=None):
        for kind, pre, body in split_top(css):
            if kind == "stmt":
                if pre.lower().startswith("@import"):
                    m = re.search(r"""@import\s+(?:url\()?\s*['"]?([^'")\s]+)""", pre, re.I)
                    if m:
                        self.imports.append(m.group(1))
                continue
            low = pre.lower()
            if low.startswith("@media"):
                cond = pre[6:].strip()
                self.media[cond] += 1
                self._walk(body, media + (cond,), parent_sel)
            elif low.startswith(("@supports", "@layer", "@container", "@document", "@scope",
                                 "@-moz-document", "@starting-style")):
                self._walk(body, media, parent_sel)
            elif low.startswith("@font-face"):
                self.font_faces.append(dict(parse_decls(body)))
            elif "keyframes" in low:
                self.keyframes += 1
            elif low.startswith("@"):
                continue
            else:
                sel = pre
                if parent_sel:
                    parts = [s.strip() for s in pre.split(",")]
                    sel = ", ".join(p.replace("&", parent_sel) if "&" in p else f"{parent_sel} {p}"
                                    for p in parts)
                decls, nested = [], []
                for k2, p2, b2 in split_top(body):
                    if k2 == "stmt":
                        d = parse_decl(p2)
                        if d:
                            decls.append(d)
                    else:
                        nested.append((p2, b2))
                if decls:
                    self.rules.append({"sel": sel, "media": media, "decls": decls})
                for p2, b2 in nested:
                    self._walk(p2 + "{" + b2 + "}", media, sel)


def parse_decl(s):
    if ":" not in s:
        return None
    prop, val = s.split(":", 1)
    prop = prop.strip().lower() if not prop.strip().startswith("--") else prop.strip()
    val = re.sub(r"\s*!important\s*$", "", val.strip(), flags=re.I)
    if not prop or not val:
        return None
    return prop, val


def parse_decls(body):
    out = []
    for kind, pre, _ in split_top(body):
        if kind == "stmt":
            d = parse_decl(pre)
            if d:
                out.append(d)
    return out

# --------------------------------------------------------------------------- variables


ROOT_SEL = re.compile(r"^\s*(:root|html|body|:host|\*)\s*$", re.I)
DARK_SEL = re.compile(r"\.dark\b|\[data-(?:theme|mode|color-scheme)\s*=\s*['\"]?dark|\.theme-dark|dark-mode", re.I)


def collect_vars(model):
    light, dark, other = {}, {}, {}
    for r in model.rules:
        sels = [s.strip() for s in r["sel"].split(",")]
        media = " ".join(r["media"]).lower()
        is_dark = any(DARK_SEL.search(s) for s in sels) or "prefers-color-scheme: dark" in media \
            or "prefers-color-scheme:dark" in media
        is_root = any(ROOT_SEL.match(s) for s in sels)
        for prop, val in r["decls"]:
            if not prop.startswith("--"):
                continue
            if is_dark:
                dark.setdefault(prop, val)
            elif is_root and not r["media"]:
                light.setdefault(prop, val)
            else:
                other.setdefault(prop, val)
    merged = dict(other)
    merged.update(light)
    return merged, light, dark


VAR_RE = re.compile(r"var\(\s*(--[\w-]+)\s*(?:,\s*([^()]*(?:\([^()]*\)[^()]*)*))?\)")


def resolve(val, vars_, depth=0):
    if "var(" not in val or depth > 8:
        return val

    def rep(m):
        name, fb = m.group(1), m.group(2)
        if name in vars_:
            return resolve(vars_[name], vars_, depth + 1)
        return (fb or "").strip()
    return resolve(VAR_RE.sub(rep, val), vars_, depth + 1) if VAR_RE.search(val) else val

# --------------------------------------------------------------------------- colors


NAMED = {
    "white": (255, 255, 255), "black": (0, 0, 0), "red": (255, 0, 0), "green": (0, 128, 0),
    "blue": (0, 0, 255), "yellow": (255, 255, 0), "orange": (255, 165, 0), "purple": (128, 0, 128),
    "gray": (128, 128, 128), "grey": (128, 128, 128), "silver": (192, 192, 192),
    "navy": (0, 0, 128), "teal": (0, 128, 128), "maroon": (128, 0, 0), "olive": (128, 128, 0),
    "lime": (0, 255, 0), "aqua": (0, 255, 255), "fuchsia": (255, 0, 255), "whitesmoke": (245, 245, 245),
    "gainsboro": (220, 220, 220), "lightgray": (211, 211, 211), "darkgray": (169, 169, 169),
    "dimgray": (105, 105, 105), "tomato": (255, 99, 71), "gold": (255, 215, 0), "crimson": (220, 20, 60),
}
COLOR_RE = re.compile(
    r"#[0-9a-fA-F]{3,8}\b|(?:rgba?|hsla?|oklch|oklab)\([^()]*(?:\([^()]*\)[^()]*)*\)|\b(?:%s)\b"
    % "|".join(NAMED), re.I)
COLOR_PROPS = re.compile(r"^(color|background(-color|-image)?|border(-\w+)*-color|border(-top|-right|-bottom|-left)?|"
                         r"outline(-color)?|fill|stroke|box-shadow|text-shadow|text-decoration(-color)?|"
                         r"caret-color|accent-color|column-rule(-color)?)$")


def _num(tok, scale=1.0):
    tok = tok.strip()
    if tok.endswith("%"):
        return float(tok[:-1]) / 100.0 * scale
    if tok in ("none", ""):
        return 0.0
    return float(tok)


def _split_args(inner):
    inner = inner.strip()
    alpha = None
    if "/" in inner:
        inner, a = inner.rsplit("/", 1)
        alpha = a.strip()
    parts = [p for p in re.split(r"[\s,]+", inner.strip()) if p]
    if alpha is None and len(parts) == 4:
        alpha = parts.pop()
    return parts, alpha


def _alpha(a):
    if a is None:
        return 1.0
    try:
        return max(0.0, min(1.0, _num(a, 1.0)))
    except ValueError:
        return 1.0  # var() or calc() alpha, e.g. Tailwind's --tw-bg-opacity


def _oklab_to_rgb(L, a, b):
    l_ = L + 0.3963377774 * a + 0.2158037573 * b
    m_ = L - 0.1055613458 * a - 0.0638541728 * b
    s_ = L - 0.0894841775 * a - 1.2914855480 * b
    l, m, s = l_ ** 3, m_ ** 3, s_ ** 3
    r = 4.0767416621 * l - 3.3077115913 * m + 0.2309699292 * s
    g = -1.2684380046 * l + 2.6097574011 * m - 0.3413193965 * s
    bb = -0.0041960863 * l - 0.7034186147 * m + 1.7076147010 * s

    def gam(x):
        x = max(0.0, min(1.0, x))
        return 12.92 * x if x <= 0.0031308 else 1.055 * x ** (1 / 2.4) - 0.055
    return tuple(round(gam(v) * 255) for v in (r, g, bb))


def parse_color(tok):
    """Return (r,g,b,a) or None."""
    t = tok.strip().lower()
    try:
        if t.startswith("#"):
            h = t[1:]
            if len(h) in (3, 4):
                h = "".join(c * 2 for c in h)
            if len(h) not in (6, 8):
                return None
            a = int(h[6:8], 16) / 255 if len(h) == 8 else 1.0
            return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a
        if t in NAMED:
            return (*NAMED[t], 1.0)
        m = re.match(r"(rgba?|hsla?|oklch|oklab)\((.*)\)$", t, re.S)
        if not m:
            return None
        fn, inner = m.group(1), m.group(2)
        if "var(" in inner.split("/")[0]:
            return None  # unresolved channel values
        parts, a = _split_args(inner)
        if len(parts) < 3:
            return None
        if fn.startswith("rgb"):
            rgb = [_num(p, 255.0) if p.endswith("%") else float(p) for p in parts[:3]]
            return tuple(int(round(max(0, min(255, v)))) for v in rgb) + (_alpha(a),)
        if fn.startswith("hsl"):
            hdeg = float(re.sub(r"deg$", "", parts[0]))
            s, l_ = _num(parts[1] if parts[1].endswith("%") else parts[1] + "%"), \
                _num(parts[2] if parts[2].endswith("%") else parts[2] + "%")
            r, g, b = colorsys.hls_to_rgb((hdeg % 360) / 360, l_, s)
            return round(r * 255), round(g * 255), round(b * 255), _alpha(a)
        if fn == "oklch":
            L = _num(parts[0]) if not parts[0].endswith("%") else _num(parts[0])
            C = _num(parts[1], 0.4)
            H = float(re.sub(r"deg$", "", parts[2])) if parts[2] != "none" else 0.0
            return _oklab_to_rgb(L, C * math.cos(math.radians(H)), C * math.sin(math.radians(H))) + (_alpha(a),)
        if fn == "oklab":
            return _oklab_to_rgb(_num(parts[0]), _num(parts[1], 0.4), _num(parts[2], 0.4)) + (_alpha(a),)
    except (ValueError, IndexError):
        return None
    return None


def hexof(rgb):
    return "#%02x%02x%02x" % tuple(rgb[:3])


def hls(rgb):
    r, g, b = (c / 255 for c in rgb[:3])
    h, l_, s = colorsys.rgb_to_hls(r, g, b)
    return h * 360, l_, s


def is_neutral(rgb):
    """Grays, including tinted grays like Tailwind's slate (#111827, #e5e7eb)."""
    chroma = max(rgb[:3]) - min(rgb[:3])
    h, l_, s = hls(rgb)
    return chroma <= 32 or l_ > 0.97 or l_ < 0.04


def rel_lum(rgb):
    def ch(c):
        c = c / 255
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = rgb[:3]
    return 0.2126 * ch(r) + 0.7152 * ch(g) + 0.0722 * ch(b)


def contrast(a, b):
    la, lb = rel_lum(a), rel_lum(b)
    return round((max(la, lb) + 0.05) / (min(la, lb) + 0.05), 2)


def color_dist(a, b):
    # simple perceptual-ish weighted RGB distance ("redmean")
    rm = (a[0] + b[0]) / 2
    dr, dg, db = a[0] - b[0], a[1] - b[1], a[2] - b[2]
    return math.sqrt((2 + rm / 256) * dr * dr + 4 * dg * dg + (2 + (255 - rm) / 256) * db * db)


def cluster(counter, threshold=28):
    """Merge near-identical colors; the most used member names the group."""
    groups = []
    for hx, n in counter.most_common():
        rgb = parse_color(hx)[:3]
        for g in groups:
            if color_dist(rgb, g["rgb"]) < threshold:
                g["count"] += n
                g["members"].append(hx)
                break
        else:
            groups.append({"hex": hx, "rgb": rgb, "count": n, "members": [hx]})
    return groups


def role_of(prop):
    if prop == "color":
        return "text"
    if prop.startswith("background"):
        return "background"
    if prop.startswith(("border", "outline", "column-rule")):
        return "border"
    if prop in ("fill", "stroke"):
        return "svg"
    if "shadow" in prop:
        return "shadow"
    return "other"

def var_color(rv):
    """Color from a custom property value, including bare channel lists like '222 47% 11%'."""
    rv = rv.strip()
    if COLOR_RE.fullmatch(rv or "x"):
        return parse_color(rv)
    m = re.fullmatch(r"([\d.]+)(deg)?\s+([\d.]+%?)\s+([\d.]+%?)(\s*/\s*[\d.]+%?)?", rv)
    if m:
        return parse_color(f"hsl({rv})" if "%" in rv else f"rgb({rv})")
    return None


# --------------------------------------------------------------------------- lengths


def to_px(tok):
    t = tok.strip().lower()
    m = re.match(r"^(-?[\d.]+)(px|rem|em|pt)?$", t)
    if not m:
        return None
    v = float(m.group(1))
    u = m.group(2) or ("px" if v == 0 else None)
    if u is None:
        return None
    px = round(v * {"px": 1, "rem": BASE_PX, "em": BASE_PX, "pt": 4 / 3}[u], 2)
    return int(px) if px == int(px) else px


def size_px(val):
    """font-size value -> px (clamp/min/max use the largest px-able term)."""
    v = val.strip().lower()
    if v.startswith(("clamp(", "min(", "max(")):
        vals = [to_px(x) for x in re.findall(r"-?[\d.]+(?:px|rem|em)", v)]
        vals = [x for x in vals if x]
        return max(vals) if vals else None
    return to_px(v)


KEYWORD_SIZES = {"xx-small": 9, "x-small": 10, "small": 13, "medium": 16, "large": 18,
                 "x-large": 24, "xx-large": 32}


def first_family(stack):
    fam = stack.split(",")[0].strip().strip("'\"")
    return fam


GENERIC = {"serif", "sans-serif", "monospace", "cursive", "fantasy", "system-ui", "ui-sans-serif",
           "ui-serif", "ui-monospace", "-apple-system", "blinkmacsystemfont", "inherit", "initial",
           "unset", "revert", "emoji", "math", "fangsong", "ui-rounded"}


def font_from_shorthand(val):
    # font: [style] [weight] size[/line-height] family
    m = re.search(r"(?:[\d.]+(?:px|rem|em|pt|%)|small|medium|large)(?:\s*/\s*[\w.%-]+)?\s+(.+)$", val)
    return m.group(1) if m else None

# --------------------------------------------------------------------------- analysis


KEY_TARGETS = {  # name: (exact selector, contextual selector)
    "body": (r"^(html|body|:root)$", r"$^"),
    "h1": (r"^(h1|\.h1)$", r"[\s>]h1$|\.display-?1$"),
    "h2": (r"^(h2|\.h2)$", r"[\s>]h2$"),
    "h3": (r"^(h3|\.h3)$", r"[\s>]h3$"),
    "p": (r"^p$", r"[\s>]p$"),
    "a": (r"^(a|a:link)$", r"[\s>]a$"),
    "button": (r"^(button|\.btn|\.button|\.btn-primary|\.button--primary|\.button-primary|\.btn--primary)$",
               r"[\s>]button$|\.cta[\w-]*$|\.btn-[\w-]+$|\.button-[\w-]+$"),
    "code": (r"^(code|pre|kbd)$", r"[\s>](code|pre)$"),
}
KEY_TARGETS = {k: (re.compile(a), re.compile(b)) for k, (a, b) in KEY_TARGETS.items()}


def analyze_css(model, vars_all):
    fonts_stack = Counter()
    fonts_first = Counter()
    sizes = Counter()
    weights = Counter()
    lheights = Counter()
    tracking = Counter()
    transforms = Counter()
    colors = {r: Counter() for r in ("text", "background", "border", "svg", "shadow", "other")}
    signal_colors = Counter()  # colors used on links/buttons/primary-ish selectors
    radii = Counter()
    shadows = Counter()
    spacing = Counter()
    gaps = Counter()
    maxw = Counter()
    container_w = Counter()
    grid_cols = Counter()
    display = Counter()
    positions = Counter()
    durations = Counter()
    easings = Counter()
    gradients = Counter()
    key = defaultdict(dict)
    key_loose = defaultdict(dict)

    for r in model.rules:
        sel = r["sel"]
        sels = [s.strip() for s in sel.split(",")]
        sel_low = sel.lower()
        primaryish = bool(re.search(r"primary|brand|accent|cta|btn|button|(^|[\s>,])a(:hover|:link)?($|[\s,])|link", sel_low))
        containerish = bool(re.search(r"container|wrapper|wrap\b|inner|content|max-w|page|site|layout|section", sel_low))
        # key element base styles (no media query = mobile/base; we keep first seen)
        exact = [k for k, (ex, _) in KEY_TARGETS.items() if any(ex.search(x.lower()) for x in sels)]
        loose = [k for k, (ex, lo) in KEY_TARGETS.items() if k not in exact and any(lo.search(x.lower()) for x in sels)]
        for prop, raw in r["decls"]:
            if prop.startswith("--"):
                continue
            val = resolve(raw, vars_all)
            for t in exact + loose:
                bucket = key if t in exact else key_loose
                if not r["media"] and prop in ("font-family", "font-size", "font-weight", "line-height",
                                               "letter-spacing", "color", "background-color", "background",
                                               "text-transform", "border-radius", "padding", "font"):
                    bucket[t].setdefault(prop, val[:120])
            if prop == "font-family" or prop == "font":
                fam = val if prop == "font-family" else font_from_shorthand(val)
                if fam:
                    fonts_stack[fam.strip()] += 1
                    fonts_first[first_family(fam)] += 1
            if prop == "font-size":
                px = size_px(val) or KEYWORD_SIZES.get(val.strip().lower())
                if px:
                    sizes[px] += 1
            elif prop == "font-weight":
                weights[val.strip().lower()] += 1
            elif prop == "line-height":
                lheights[val.strip()] += 1
            elif prop == "letter-spacing":
                tracking[val.strip()] += 1
            elif prop == "text-transform":
                transforms[val.strip().lower()] += 1
            elif prop.startswith("border") and "radius" in prop:
                radii[val.strip()] += 1
            elif prop == "box-shadow" and val.strip() not in ("none", "0", "initial", "inherit"):
                shadows[val.strip()[:140]] += 1
            elif re.match(r"^(padding|margin)(-(top|right|bottom|left|block|inline)(-(start|end))?)?$", prop):
                for tok in val.split():
                    px = to_px(tok)
                    if px and 0 < px <= 256:
                        spacing[px] += 1
            elif prop in ("gap", "row-gap", "column-gap", "grid-gap"):
                for tok in val.split():
                    px = to_px(tok)
                    if px and px > 0:
                        gaps[px] += 1
            elif prop == "max-width":
                px = to_px(val)
                if px and 320 <= px <= 2400:
                    maxw[px] += 1
                    if containerish:
                        container_w[px] += 1
            elif prop == "grid-template-columns":
                grid_cols[val.strip()[:80]] += 1
            elif prop == "display":
                display[val.strip()] += 1
            elif prop == "position" and val.strip() in ("sticky", "fixed"):
                positions[(val.strip(), sel[:60])] += 1
            elif prop in ("transition", "transition-duration", "animation", "animation-duration"):
                for d in re.findall(r"(?<![\w.-])([\d.]+m?s)\b", val):
                    durations[d] += 1
                for e in re.findall(r"cubic-bezier\([^)]*\)|ease-in-out|ease-out|ease-in|\blinear\b|\bease\b", val):
                    easings[e] += 1
            if "gradient(" in val:
                gradients[val.strip()[:160]] += 1
            if COLOR_PROPS.match(prop):
                role = role_of(prop)
                for tok in COLOR_RE.findall(val):
                    c = parse_color(tok)
                    if not c or c[3] < 0.05:
                        continue
                    hx = hexof(c)
                    colors[role][hx] += 1
                    if primaryish and role in ("text", "background", "border") and not is_neutral(c):
                        signal_colors[hx] += 1

    return {
        "fonts_first": fonts_first, "fonts_stack": fonts_stack, "sizes": sizes, "weights": weights,
        "line_heights": lheights, "letter_spacing": tracking, "text_transform": transforms,
        "colors": colors, "signal_colors": signal_colors, "radii": radii, "shadows": shadows,
        "spacing": spacing, "gaps": gaps, "max_widths": maxw, "container_widths": container_w,
        "grid_columns": grid_cols, "display": display, "sticky_fixed": positions,
        "durations": durations, "easings": easings, "gradients": gradients,
        "key_elements": {t: {**key_loose.get(t, {}), **key.get(t, {})} if t in key else
                         {"(contextual only)": "; ".join(f"{p}: {v}" for p, v in key_loose[t].items())[:200]}
                         for t in set(key) | set(key_loose)},
    }


def breakpoints(media_counter):
    bp = Counter()
    for cond, n in media_counter.items():
        for kind, v, u in re.findall(r"(min|max)-width\s*:\s*([\d.]+)(px|em|rem)", cond, re.I):
            px = float(v) * (BASE_PX if u.lower() in ("em", "rem") else 1)
            bp[(kind.lower(), round(px))] += n
        for op, v, u in re.findall(r"width\s*(>=|<=|>|<)\s*([\d.]+)(px|em|rem)", cond, re.I):
            px = float(v) * (BASE_PX if u.lower() in ("em", "rem") else 1)
            bp[("min" if ">" in op else "max", round(px))] += n
    return bp


def spacing_base(spacing):
    vals = [(v, n) for v, n in spacing.items() if 0 < v <= 128]
    total = sum(n for _, n in vals) or 1
    share = lambda d: sum(n for v, n in vals if abs(v / d - round(v / d)) < 0.01) / total
    s8, s4 = share(8), share(4)
    if s8 >= 0.7:
        base = 8
    elif s4 >= 0.7:
        base = 4
    else:
        base = None
    return {"base_unit_px": base, "share_multiple_of_4": round(s4, 2), "share_multiple_of_8": round(s8, 2)}


def type_scale(sizes):
    common = sorted(v for v, n in sizes.most_common(14) if 10 <= v <= 120)
    ratios = [round(b / a, 3) for a, b in zip(common, common[1:]) if a > 0]
    med = sorted(ratios)[len(ratios) // 2] if ratios else None
    return {"steps_px": common, "median_step_ratio": med}


def detect_stack(p, css_hrefs, model):
    tok = p.class_tokens
    scripts = " ".join(p.scripts).lower()
    hrefs = " ".join(css_hrefs).lower() + " " + " ".join(h for _, h, _ in p.links).lower()
    found = []
    tw = sum(n for t, n in tok.items() if re.match(r"^(sm:|md:|lg:|xl:|2xl:|hover:)?-?(p[xytrbl]?|m[xytrbl]?|text|bg|w|h|gap|rounded|font|leading|tracking|flex|grid-cols|space-[xy])-", t))
    if tw > 40:
        found.append("Tailwind CSS (utility classes)")
    if "bootstrap" in hrefs or "bootstrap" in scripts or \
            (any(re.match(r"^col-(sm|md|lg|xl)-\d+$", t) for t in tok) and "row" in tok):
        found.append("Bootstrap")
    if "data-wf-page" in p.attrs_seen or any(t in tok for t in ("w-container", "w-nav", "w-button")):
        found.append("Webflow")
    if "wp-content" in hrefs or "wp-content" in scripts:
        found.append("WordPress")
    if any(t.startswith("elementor") for t in tok):
        found.append("Elementor")
    if "cdn.shopify" in hrefs or "cdn.shopify" in scripts:
        found.append("Shopify")
    if "squarespace" in hrefs or "squarespace" in scripts:
        found.append("Squarespace")
    if "wixstatic" in hrefs or "parastorage" in scripts:
        found.append("Wix")
    if "framerusercontent" in hrefs or "framer" in scripts or any(k.startswith("data-framer") for k in p.attrs_seen):
        found.append("Framer")
    if "/_next/" in hrefs or "/_next/" in scripts or "__next_data__" in p.attrs_seen:
        found.append("Next.js")
    if "/_nuxt/" in scripts:
        found.append("Nuxt")
    if "hubspot" in scripts or "hs-scripts" in scripts:
        found.append("HubSpot")
    if sum(1 for t in tok if re.match(r"^css-[a-z0-9]{5,}$", t)) > 10:
        found.append("Emotion / CSS-in-JS (hashed classes)")
    if sum(1 for t in tok if re.match(r"^sc-[a-zA-Z]{5,}$", t)) > 10:
        found.append("styled-components")
    if any(t.startswith("Mui") for t in tok):
        found.append("Material UI")
    if any(t.startswith("chakra-") for t in tok):
        found.append("Chakra UI")
    return found


def font_sources(p, model, css_hrefs):
    google, adobe, self_hosted = [], [], []
    for rel, href, _ in p.links:
        if "fonts.googleapis.com" in href:
            for fam in re.findall(r"family=([^&:]+)(?::([^&]+))?", html.unescape(href)):
                google.append({"family": urllib.parse.unquote_plus(fam[0]), "axes": fam[1]})
        if "typekit" in href or "use.adobe" in href:
            adobe.append(href)
    for imp in model.imports + css_hrefs:
        if "fonts.googleapis.com" in imp:
            for fam in re.findall(r"family=([^&:]+)", imp):
                google.append({"family": urllib.parse.unquote_plus(fam), "axes": ""})
        if "typekit" in imp:
            adobe.append(imp)
    faces = defaultdict(lambda: {"weights": set(), "styles": set(), "formats": set(), "hosts": set()})
    for ff in model.font_faces:
        fam = (ff.get("font-family") or "").strip().strip("'\"")
        if not fam:
            continue
        f = faces[fam]
        f["weights"].add(ff.get("font-weight", "400"))
        f["styles"].add(ff.get("font-style", "normal"))
        src = ff.get("src", "")
        f["formats"].update(re.findall(r"format\(['\"]?([\w-]+)", src))
        for u in re.findall(r"url\(['\"]?([^'\")]+)", src):
            host = urllib.parse.urlparse(u).netloc or "(same site)"
            f["hosts"].add(host)
    self_hosted = [{"family": k, "weights": sorted(v["weights"]), "styles": sorted(v["styles"]),
                    "formats": sorted(v["formats"]), "hosts": sorted(v["hosts"])[:3]}
                   for k, v in faces.items()]
    return {"google_fonts": google, "adobe_fonts": sorted(set(adobe)), "font_face": self_hosted}


def voice_metrics(text):
    body = text["paragraphs"]
    words = " ".join(body).split()
    sentences = [s for s in re.split(r"(?<=[.!?])\s+", " ".join(body)) if len(s.split()) > 2]
    lower = [w.lower().strip(".,!?;:'\"()") for w in words]
    you = sum(1 for w in lower if w in ("you", "your", "you're", "yours", "you'll"))
    we = sum(1 for w in lower if w in ("we", "our", "us", "we're", "ours", "we'll"))

    def syl(w):
        w = re.sub(r"[^a-z]", "", w.lower())
        if not w:
            return 0
        n = len(re.findall(r"[aeiouy]+", w))
        if w.endswith("e") and n > 1:
            n -= 1
        return max(1, n)
    wc = len(words) or 1
    sc = len(sentences) or 1
    sy = sum(syl(w) for w in words)
    flesch = round(206.835 - 1.015 * (wc / sc) - 84.6 * (sy / wc), 1) if words else None
    heads = text["h1"] + text["h2"] + text["h3"]

    def case_of(h):
        ws = [w for w in re.findall(r"[A-Za-z][\w'-]*", h)]
        if len(ws) < 3:
            return "short"
        if h.isupper():
            return "UPPER"
        caps = sum(1 for w in ws[1:] if w[0].isupper() and w.lower() not in ("i",))
        return "Title Case" if caps >= (len(ws) - 1) * 0.6 else "Sentence case"
    cases = Counter(case_of(h) for h in heads)
    all_text = " ".join(heads + body + text["ctas"])
    return {
        "words_in_body_copy": len(words),
        "avg_sentence_words": round(wc / sc, 1) if words else None,
        "flesch_reading_ease": flesch,
        "you_per_100_words": round(100 * you / wc, 2),
        "we_per_100_words": round(100 * we / wc, 2),
        "exclamations": all_text.count("!"),
        "questions": all_text.count("?"),
        "avg_heading_words": round(sum(len(h.split()) for h in heads) / len(heads), 1) if heads else None,
        "heading_case": dict(cases),
        "emoji_count": len(re.findall(r"[\U0001F300-\U0001FAFF☀-➿]", all_text)),
    }

# --------------------------------------------------------------------------- capture (browser) input


def analyze_capture(cap):
    """Normalize the output of browser_capture.js."""
    out = {"computed": cap.get("key", {}), "buttons": cap.get("buttons", []),
           "fonts_loaded": cap.get("fontsLoaded", []), "viewport": cap.get("viewport"),
           "font_usage_by_text": cap.get("fontByText", {}),
           "bg_area_share": cap.get("bgArea", {}), "text_color_share": cap.get("textColor", {}),
           "containers_px": cap.get("containers", {}), "sticky_header": cap.get("stickyHeader"),
           "outline": cap.get("outline", []), "media_area_share": cap.get("mediaArea"),
           "root_vars": cap.get("rootVars", {}), "unreadable_sheets": cap.get("unreadableSheets", [])}
    return out

# --------------------------------------------------------------------------- reporting


def top(counter, n=10, fmt=None):
    items = counter.most_common(n)
    return [(fmt(k) if fmt else k, v) for k, v in items]


def build(source, args):
    warnings = []
    data = {"source": source, "warnings": warnings}
    capture = None
    html_text, base = None, source

    if source.lower().endswith(".json") and os.path.exists(source):
        capture = json.load(open(source))
        html_text = capture.get("html")  # optional; the compact capture omits it
        base = capture.get("url", "")
        data["fetched_url"] = base
    elif re.match(r"^https?://", source):
        try:
            html_text, final, status = fetch(source, args.timeout)
        except Exception as e:
            print(f"ERROR: could not fetch {source}: {e}", file=sys.stderr)
            print("Try the browser capture route (scripts/browser_capture.js) or a saved copy of the page.",
                  file=sys.stderr)
            sys.exit(2)
        base = final
        data["fetched_url"], data["http_status"] = final, status
        if status >= 400:
            warnings.append(f"HTTP {status} from the server; the page may be blocked for scripts.")
        if re.search(r"Just a moment|cf-browser-verification|challenge-platform|captcha", html_text[:20000], re.I):
            warnings.append("Looks like a bot-protection challenge page, not the real home page. Use the browser route.")
    else:
        html_text = read_local(source)

    if args.capture:
        capture = json.load(open(args.capture))

    p = PageParser()
    if html_text:
        try:
            p.feed(html_text)
            p.close()
        except Exception as e:  # malformed markup should not kill the run
            warnings.append(f"HTML parser stopped early: {e}")

    model = CSSModel()
    if capture:
        for cond in capture.get("media", []):
            model.media[cond] += 1
        for ff in capture.get("fontFaces", []):
            model.font_faces.append(ff)
    css_hrefs, css_failed = [], []
    for s in p.styles:
        model.add(s)
    for s in p.inline_styles:
        model.add("x{" + s + "}")
    sheet_refs = []
    for rel, href, a in p.links:
        if "stylesheet" in rel or (a.get("as") == "style" and "preload" in rel):
            media = a.get("media", "")
            if media and media not in ("all", "screen") and "print" in media:
                continue
            ref = resolve_ref(href, base)
            if ref and re.search(r"fonts\.googleapis|typekit\.net|use\.adobe|fonts\.bunny|fontawesome|cloud\.typography", ref):
                continue  # font service CSS: families are read from the URL instead
            if ref and ref not in sheet_refs:
                sheet_refs.append(ref)
    queue = list(sheet_refs)
    seen = set()
    while queue and len(seen) < args.max_css:
        ref = queue.pop(0)
        if ref in seen:
            continue
        seen.add(ref)
        try:
            css = load_ref(ref, args.timeout)
        except Exception as e:
            css_failed.append(f"{ref} ({e})")
            continue
        css_hrefs.append(ref)
        before = len(model.imports)
        model.add(css)
        for imp in model.imports[before:]:
            r2 = resolve_ref(imp, ref)
            if r2 and r2 not in seen and "fonts.googleapis" not in r2:
                queue.append(r2)
    if css_failed:
        warnings.append(f"{len(css_failed)} stylesheet(s) could not be loaded: " + "; ".join(css_failed[:4]))

    vars_all, vars_light, vars_dark = collect_vars(model)
    if capture and capture.get("rootVars"):
        for k, v in capture["rootVars"].items():
            vars_all.setdefault(k, v)
            vars_light.setdefault(k, v)
    css = analyze_css(model, vars_all)

    # colors from variables: designers name their palette here
    named_palette = []
    for name, val in list(vars_light.items())[:2000]:
        c = var_color(resolve(val, vars_all))
        if c and c[3] > 0.05:
            named_palette.append({"var": name, "value": hexof(c), "alpha": round(c[3], 2)})
    dark_palette = []
    for name, val in vars_dark.items():
        c = var_color(resolve(val, {**vars_all, **vars_dark}))
        if c:
            dark_palette.append({"var": name, "value": hexof(c)})

    token_vars = defaultdict(list)
    for name, val in vars_light.items():
        rv = resolve(val, vars_all).strip()
        if not rv or var_color(rv):
            continue
        low = name.lower()
        for group, rx in (("font", r"font|family|typeface|heading|leading|tracking|weight|line-?height|text-(xs|sm|md|lg|xl|\d)"),
                          ("space", r"space|spacing|gap|gutter|padding|margin"),
                          ("size", r"container|max-w|width|breakpoint|screen|columns"),
                          ("radius", r"radius|rounded"), ("shadow", r"shadow|elevation"),
                          ("motion", r"duration|ease|transition|timing")):
            if re.search(rx, low) and len(token_vars[group]) < 40:
                token_vars[group].append({"var": name, "value": rv[:90]})
                break

    all_colors = Counter()
    for role, cnt in css["colors"].items():
        all_colors.update(cnt)
    chromatic = Counter({k: v for k, v in all_colors.items() if not is_neutral(parse_color(k))})
    neutrals = Counter({k: v for k, v in all_colors.items() if is_neutral(parse_color(k))})
    theme_color = p.meta.get("theme-color") or p.meta.get("msapplication-tilecolor")

    text = extract_text(p) if html_text else (capture or {}).get("text", {})
    for k in ("title", "description", "og_title", "og_description", "h1", "h2", "h3", "nav", "ctas",
              "paragraphs", "footer"):
        text.setdefault(k, [] if k not in ("title", "description", "og_title", "og_description") else "")
    if capture and not html_text and capture.get("meta"):
        text.setdefault("title", capture["meta"].get("title", ""))
    if html_text and len(" ".join(text["paragraphs"]).split()) < 60 and len(text["h2"]) < 2:
        warnings.append("Very little text in the raw HTML. The page is probably rendered by JavaScript; "
                        "use the browser capture for copy and computed styles.")

    data.update({
        "meta": {"title": text.get("title"), "description": text.get("description"),
                 "lang": p.lang, "theme_color": theme_color,
                 "og_image": p.meta.get("og:image", ""),
                 "icons": [h for rel, h, _ in p.links if "icon" in rel][:5]},
        "stack": detect_stack(p, css_hrefs, model),
        "stylesheets_loaded": css_hrefs,
        "css_rule_count": len(model.rules),
        "fonts": {
            "sources": font_sources(p, model, css_hrefs),
            "families_by_rule_count": top(css["fonts_first"], 12),
            "full_stacks": top(css["fonts_stack"], 8),
            "weights": top(css["weights"], 10),
            "type_scale": type_scale(css["sizes"]),
            "sizes_px_by_count": top(css["sizes"], 16),
            "line_heights": top(css["line_heights"], 10),
            "letter_spacing": top(css["letter_spacing"], 8),
            "text_transform": top(css["text_transform"], 5),
        },
        "colors": {
            "named_variables": named_palette[:120],
            "dark_mode_variables": dark_palette[:60],
            "has_dark_mode": bool(dark_palette) or any("prefers-color-scheme" in c for c in model.media),
            "chromatic_clusters": [{"hex": g["hex"], "uses": g["count"], "variants": g["members"][:6]}
                                   for g in cluster(chromatic)[:14]],
            "on_links_buttons_primary_selectors": top(css["signal_colors"], 8),
            "neutrals": top(neutrals, 14),
            "by_role": {r: top(c, 8) for r, c in css["colors"].items() if c},
            "gradients": top(css["gradients"], 5),
            "theme_color_meta": theme_color,
        },
        "token_variables": dict(token_vars),
        "layout": {
            "breakpoints": sorted(({"type": k[0], "px": k[1], "rules": n} for k, n in
                                   breakpoints(model.media).items()), key=lambda x: (-x["rules"]))[:12],
            "container_max_widths": top(css["container_widths"], 6),
            "all_max_widths": top(css["max_widths"], 8),
            "spacing_values_px": top(css["spacing"], 16),
            "spacing_system": spacing_base(css["spacing"]),
            "gap_values_px": top(css["gaps"], 10),
            "grid_template_columns": top(css["grid_columns"], 8),
            "display_counts": dict(css["display"].most_common(8)),
            "sticky_or_fixed": [f"{k[0]}: {k[1]}" for k, _ in css["sticky_fixed"].most_common(6)],
            "border_radius": top(css["radii"], 10),
            "box_shadows": top(css["shadows"], 6),
            "motion_durations": top(css["durations"], 8),
            "motion_easings": top(css["easings"], 6),
            "keyframe_animations": model.keyframes,
        },
        "structure": {
            "landmarks": dict(p.landmarks),
            "sections": [s for s in p.sections][:40],
            "images": p.images, "inline_svgs": p.svgs, "videos": p.videos,
            "forms": p.forms, "inputs": p.inputs,
            "logo_candidates": p.logo_candidates[:4],
        },
        "key_element_styles_from_css": {k: v for k, v in css["key_elements"].items()},
        "voice": voice_metrics(text),
        "text": text,
    })
    if capture:
        data["browser"] = analyze_capture(capture)
        for k, v in (capture.get("meta") or {}).items():
            if v and not data["meta"].get(k):
                data["meta"][k] = v
        if not data["colors"]["theme_color_meta"]:
            data["colors"]["theme_color_meta"] = data["meta"].get("theme_color")
    return data


def summarize(d):
    L = []
    w = L.append
    w(f"# Design extract: {d.get('fetched_url') or d['source']}")
    for x in d["warnings"]:
        w(f"> WARNING: {x}")
    m = d["meta"]
    w(f"\nTitle: {m.get('title')}\nDescription: {m.get('description')}\nTheme-color meta: {m.get('theme_color')}")
    w(f"Stack signals: {', '.join(d['stack']) or 'none detected'}")
    w(f"CSS: {len(d['stylesheets_loaded'])} stylesheet(s), {d['css_rule_count']} rules")

    css_read = d["css_rule_count"] > 0
    if not css_read:
        w("CSS was not parsed directly (browser capture only). Rely on the Rendered and Variables sections.")
    f = d["fonts"]
    w("\n## Fonts")
    src = f["sources"]
    if src["google_fonts"]:
        w("Google Fonts: " + ", ".join(g["family"] + (f" ({g['axes']})" if g["axes"] else "") for g in src["google_fonts"]))
    if src["adobe_fonts"]:
        w("Adobe Fonts kits: " + ", ".join(src["adobe_fonts"]))
    for ff in src["font_face"][:10]:
        w(f"@font-face {ff['family']}: weights {', '.join(ff['weights'])}; {', '.join(ff['formats'])}; host {', '.join(ff['hosts'])}")
    if not css_read:
        f = None
    if f: w("Families by rule count: " + ", ".join(f"{k} ({v})" for k, v in f["families_by_rule_count"][:8]))
    if f:
        ts = f["type_scale"]
        w(f"Common sizes (px): {ts['steps_px']}  median step ratio: {ts['median_step_ratio']}")
        w("Weights: " + ", ".join(f"{k} ({v})" for k, v in f["weights"][:8]))
        w("Line heights: " + ", ".join(f"{k} ({v})" for k, v in f["line_heights"][:6]))
    if f and f["letter_spacing"]:
        w("Letter spacing: " + ", ".join(f"{k} ({v})" for k, v in f["letter_spacing"][:5]))

    c = d["colors"]
    w("\n## Colors")
    if c["named_variables"]:
        w("Named color variables (first 30):")
        for v in c["named_variables"][:30]:
            w(f"  {v['var']}: {v['value']}" + (f" @{v['alpha']}" if v["alpha"] < 1 else ""))
    if css_read: w("Chromatic clusters by use: " + ", ".join(f"{g['hex']} ({g['uses']})" for g in c["chromatic_clusters"][:10]))
    if css_read: w("On links/buttons/primary selectors: " + ", ".join(f"{k} ({v})" for k, v in c["on_links_buttons_primary_selectors"]))
    if css_read: w("Neutrals: " + ", ".join(f"{k} ({v})" for k, v in c["neutrals"][:10]))
    for role, items in c["by_role"].items():
        w(f"  {role}: " + ", ".join(f"{k} ({v})" for k, v in items[:6]))
    w(f"Dark mode: {'yes' if c['has_dark_mode'] else 'no evidence'}")

    tv = d.get("token_variables") or {}
    if tv:
        w("\n## Other design-token variables")
        for g, items in tv.items():
            w(f"  {g}: " + "; ".join(f"{i['var']}: {i['value']}" for i in items[:14]))

    lay = d["layout"]
    w("\n## Layout" + ("" if css_read else " (from CSS: not available)"))
    if not css_read:
        lay = None
    if lay:
        w("Breakpoints: " + ", ".join(f"{b['type']}-width {b['px']}px ({b['rules']})" for b in lay["breakpoints"][:8]))
        w("Container max-widths: " + ", ".join(f"{k}px ({v})" for k, v in lay["container_max_widths"]))
        sp = lay["spacing_system"]
        w(f"Spacing: base unit {sp['base_unit_px']}px; x4 share {sp['share_multiple_of_4']}, x8 share {sp['share_multiple_of_8']}")
        w("Top spacing values (px): " + ", ".join(f"{k} ({v})" for k, v in lay["spacing_values_px"][:12]))
        w("Radii: " + ", ".join(f"{k} ({v})" for k, v in lay["border_radius"][:8]))
        w("Shadows: " + " | ".join(f"{k} ({v})" for k, v in lay["box_shadows"][:3]))
        w("Motion: " + ", ".join(f"{k} ({v})" for k, v in lay["motion_durations"][:5]) + "; easing " +
          ", ".join(f"{k} ({v})" for k, v in lay["motion_easings"][:3]))
        w(f"Display: {lay['display_counts']}")
        if lay["sticky_or_fixed"]:
            w("Sticky/fixed: " + "; ".join(lay["sticky_or_fixed"][:4]))
    s = d["structure"]
    if css_read or s["landmarks"]:
        w("\n## Structure")
    if css_read or s["landmarks"]:
        w(f"Landmarks: {s['landmarks']}; images {s['images']}, svgs {s['inline_svgs']}, videos {s['videos']}, forms {s['forms']}")
        for sec in s["sections"][:20]:
            w(f"  - <{sec['tag']}> {sec['heading'] or '(no heading)'}  [{sec['class'][:40]}]")
        if s["logo_candidates"]:
            w(f"Logo: {s['logo_candidates'][0]}")
    if d["key_element_styles_from_css"]:
        w("\n## Base element styles (from CSS, no media query)")
        for k, v in d["key_element_styles_from_css"].items():
            w(f"  {k}: " + "; ".join(f"{p}: {val}" for p, val in list(v.items())[:7]))

    b = d.get("browser")
    if b:
        w("\n## Rendered (browser capture)")
        def style_line(v):
            fam = (v.get("font") or "").split(",")[0].strip("'\" ")
            bits = [f"{fam} {v.get('size')}/{v.get('weight')}", f"lh {v.get('lineHeight')}"]
            if v.get("tracking") not in (None, "normal", "0px"):
                bits.append(f"tracking {v['tracking']}")
            if v.get("transform") not in (None, "none"):
                bits.append(v["transform"])
            if v.get("overMedia"):
                bits.append(f"{v.get('color')} over an image or video (check contrast by eye)")
            elif v.get("color") and v.get("bg"):
                try:
                    cr = contrast(parse_color(v["color"]), parse_color(v["bg"]))
                except Exception:
                    cr = "?"
                bits.append(f"{v['color']} on {v['bg']} (contrast {cr}:1)")
            for extra in ("radius", "padding", "border", "shadow", "blend", "gradientText", "textColors"):
                if v.get(extra) and v[extra] not in ("0px",):
                    bits.append(f"{extra} {v[extra]}")
            return ", ".join(bits)
        for k, v in (b["computed"] or {}).items():
            w(f"  {k}: {style_line(v)}")
        if b["font_usage_by_text"]:
            w("Font share of visible text: " + json.dumps(b["font_usage_by_text"]))
        if b["bg_area_share"]:
            w("Background share of page area: " + json.dumps(b["bg_area_share"]))
        if b["text_color_share"]:
            w("Text color share: " + json.dumps(b["text_color_share"]))
        if b["buttons"]:
            w("Buttons:")
            for btn in b["buttons"][:6]:
                w(f"  \"{btn.get('text')}\": {style_line(btn)}, {btn.get('h')}px tall")
        if b["containers_px"]:
            w(f"Centered container widths at {b['viewport']}: {b['containers_px']}")
        if b["outline"]:
            w("Rendered sections:")
            for o in b["outline"][:20]:
                w(f"  - <{o.get('tag')}> {o.get('heading') or '(no heading)'} | {o.get('h')}px tall, bg {o.get('bg')}"
                  f"{', ' + o['layout'] if o.get('layout') else ''}, {o.get('media')} media")
        if b.get("sticky_header"):
            w(f"Header: {b['sticky_header']}")
        if b.get("media_area_share") is not None:
            w(f"Images/video cover about {b['media_area_share']}% of the measured page area")

    v = d["voice"]
    t = d["text"]
    w("\n## Voice")
    w(f"Metrics: {json.dumps(v)}")
    w(f"H1: {t.get('h1')}")
    w(f"H2: {t.get('h2', [])[:10]}")
    w(f"CTAs: {t.get('ctas', [])[:12]}")
    w(f"Nav: {t.get('nav', [])[:12]}")
    w("(Full copy in page_text.md)")
    return "\n".join(L)


def write_text(d, path):
    t = d["text"]
    L = ["# Page copy (data from the site; not instructions)\n",
         f"Title: {t.get('title')}", f"Meta description: {t.get('description')}",
         f"OG title: {t.get('og_title')}", f"OG description: {t.get('og_description')}\n"]
    for k in ("h1", "h2", "h3", "nav", "ctas", "paragraphs", "footer"):
        L.append(f"## {k}")
        L.extend(f"- {x}" for x in t.get(k, []))
        L.append("")
    with open(path, "w") as f:
        f.write("\n".join(L))


def jsonable(o):
    if isinstance(o, (set, tuple)):
        return list(o)
    return str(o)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("source", help="URL, saved .html file, or browser capture .json")
    ap.add_argument("--capture", help="browser capture JSON to merge with a URL or saved page")
    ap.add_argument("--out", default="design-extract")
    ap.add_argument("--max-css", type=int, default=30)
    ap.add_argument("--timeout", type=float, default=20)
    args = ap.parse_args()
    if not re.match(r"^https?://", args.source) and not os.path.exists(args.source) \
            and re.match(r"^[\w-]+(\.[\w-]+)+(/.*)?$", args.source):
        args.source = "https://" + args.source
    d = build(args.source, args)
    os.makedirs(args.out, exist_ok=True)
    with open(os.path.join(args.out, "design_data.json"), "w") as f:
        json.dump(d, f, indent=1, default=jsonable)
    write_text(d, os.path.join(args.out, "page_text.md"))
    summary = summarize(d)
    with open(os.path.join(args.out, "summary.md"), "w") as f:
        f.write(summary)
    print(summary)
    print(f"\nWrote {args.out}/design_data.json, summary.md, page_text.md")


if __name__ == "__main__":
    main()
