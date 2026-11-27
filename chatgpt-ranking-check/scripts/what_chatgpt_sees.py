#!/usr/bin/env python3
"""What ChatGPT sees: an optional helper for the chatgpt-ranking-check skill.

Fetches one URL (or reads a saved HTML file), converts the main content to plain
Markdown-ish text the way an html2text pipeline would, and prints:
  1. the first 200 words (roughly what one prompt slot holds)
  2. the page split into chunks at headings, lists and tables, with word counts
  3. quick facts: title, H1, canonical, dates found, JSON-LD types, tables, word count

Uses html2text if installed, otherwise a standard-library fallback. Never required:
the skill works without it (the AI reads the page itself).

Usage:
  python3 -I what_chatgpt_sees.py https://example.com/page
  python3 -I what_chatgpt_sees.py saved_page.html --json
"""
import json
import re
import sys
import urllib.request
from html.parser import HTMLParser

UA = "Mozilla/5.0 (compatible; chatgpt-ranking-check/1.0)"
SKIP = {"script", "style", "noscript", "svg", "template", "iframe", "head"}
CHROME = {"nav", "header", "footer", "aside", "form"}
BLOCK_BREAK = {"p", "div", "section", "article", "main", "br", "tr", "table",
               "ul", "ol", "dl", "blockquote", "figure", "figcaption"}


def fetch(src):
    if src.startswith("http"):
        req = urllib.request.Request(src, headers={"User-Agent": UA})
        with urllib.request.urlopen(req, timeout=30) as r:
            return r.read().decode(r.headers.get_content_charset() or "utf-8", "replace")
    with open(src, encoding="utf-8", errors="replace") as f:
        return f.read()


class Facts(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.canonical = None
        self.title = ""
        self._in_title = False
        self._in_ld = False
        self._ld = []
        self.ld_blocks = []
        self.metas = {}
        self.tables = 0
        self.has_main = False
        self.times = []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "link" and "canonical" in (a.get("rel") or "").lower():
            self.canonical = a.get("href")
        elif tag == "title":
            self._in_title = True
        elif tag == "script" and (a.get("type") or "").lower() == "application/ld+json":
            self._in_ld = True
            self._ld = []
        elif tag == "meta":
            k = a.get("property") or a.get("name") or a.get("itemprop")
            if k and a.get("content"):
                self.metas[k.lower()] = a["content"]
        elif tag == "table":
            self.tables += 1
        elif tag == "main":
            self.has_main = True
        elif tag == "time" and a.get("datetime"):
            self.times.append(a["datetime"])

    def handle_endtag(self, tag):
        if tag == "title":
            self._in_title = False
        elif tag == "script" and self._in_ld:
            self._in_ld = False
            self.ld_blocks.append("".join(self._ld))

    def handle_data(self, data):
        if self._in_title:
            self.title += data
        if self._in_ld:
            self._ld.append(data)


class Text(HTMLParser):
    """Stdlib fallback for html2text. Keeps headings as #, list items as -, tables as |."""

    def __init__(self, main_only):
        super().__init__(convert_charrefs=True)
        self.out = []
        self.skip = 0
        self.chrome = 0
        self.main_only = main_only
        self.in_main = 0

    def _emit(self, s):
        if self.skip or self.chrome:
            return
        if self.main_only and not self.in_main:
            return
        self.out.append(s)

    def handle_starttag(self, tag, attrs):
        if tag in SKIP:
            self.skip += 1
        elif tag in CHROME and not self.in_main:
            self.chrome += 1
        elif tag == "main":
            self.in_main += 1
        if re.fullmatch(r"h[1-6]", tag):
            self._emit("\n\n" + "#" * int(tag[1]) + " ")
        elif tag == "li":
            self._emit("\n- ")
        elif tag in ("td", "th"):
            self._emit(" | ")
        elif tag in BLOCK_BREAK:
            self._emit("\n")

    def handle_endtag(self, tag):
        if tag in SKIP and self.skip:
            self.skip -= 1
        elif tag in CHROME and self.chrome:
            self.chrome -= 1
        elif tag == "main" and self.in_main:
            self.in_main -= 1
        if re.fullmatch(r"h[1-6]", tag) or tag in BLOCK_BREAK:
            self._emit("\n")

    def handle_data(self, data):
        t = re.sub(r"\s+", " ", data)
        if t.strip():
            self._emit(t)


def to_text(html, main_only):
    try:
        import html2text  # optional
        if main_only:
            m = re.search(r"<main[\s>].*?</main>", html, re.S | re.I)
            html = m.group(0) if m else html
        h = html2text.HTML2Text()
        h.ignore_links = True
        h.ignore_images = True
        h.body_width = 0
        return h.handle(html), "html2text"
    except ImportError:
        p = Text(main_only)
        p.feed(html)
        txt = "".join(p.out)
        txt = re.sub(r"[ \t]+", " ", txt)
        txt = re.sub(r"\n\s*\n\s*\n+", "\n\n", txt)
        return txt.strip(), "stdlib-fallback"


def chunks(txt):
    """Split at headings, like the leaked pipeline splits at headings, lists and tables."""
    parts, cur, head = [], [], "(before first heading)"
    for line in txt.splitlines():
        if line.lstrip().startswith("#"):
            if cur:
                parts.append((head, " ".join(cur)))
            head, cur = line.strip(), []
        elif line.strip():
            cur.append(line.strip())
    if cur:
        parts.append((head, " ".join(cur)))
    return [(h, len(b.split()), b) for h, b in parts]


def ld_types(blocks):
    types, dates = [], {}
    for b in blocks:
        try:
            data = json.loads(b)
        except Exception:
            types.append("(invalid JSON-LD)")
            continue
        stack = [data]
        while stack:
            x = stack.pop()
            if isinstance(x, list):
                stack.extend(x)
            elif isinstance(x, dict):
                t = x.get("@type")
                if t:
                    types.extend(t if isinstance(t, list) else [t])
                for k in ("datePublished", "dateModified"):
                    if k in x and k not in dates:
                        dates[k] = x[k]
                stack.extend(v for v in x.values() if isinstance(v, (dict, list)))
    return types, dates


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if not args:
        print(__doc__)
        sys.exit(1)
    html = fetch(args[0])
    f = Facts()
    f.feed(html)
    txt, engine = to_text(html, main_only=f.has_main)
    if len(txt.split()) < 50 and f.has_main:  # <main> was thin, fall back to whole body
        txt, engine = to_text(html, main_only=False)
    words = txt.split()
    first200 = " ".join(words[:200])
    ch = chunks(txt)
    types, lddates = ld_types(f.ld_blocks)
    visible_dates = re.findall(
        r"(?:updated|last updated|published|posted)[^\n]{0,40}?"
        r"(\d{1,2} \w+ \d{4}|\w+ \d{1,2},? \d{4}|\d{4}-\d{2}-\d{2})",
        txt[:3000], re.I)
    facts = {
        "engine": engine,
        "title": f.title.strip(),
        "canonical": f.canonical,
        "h1": [h for h, _, _ in ch if h.startswith("# ")][:3],
        "word_count": len(words),
        "html_tables": f.tables,
        "jsonld_types": sorted(set(types)),
        "jsonld_dates": lddates,
        "meta_dates": {k: v for k, v in f.metas.items() if "time" in k or "date" in k},
        "time_tags": f.times[:5],
        "visible_dates_near_top": visible_dates[:5],
        "chunks": [{"heading": h, "words": n} for h, n, _ in ch],
        "longest_chunk_words": max((n for _, n, _ in ch), default=0),
    }
    if "--json" in sys.argv:
        print(json.dumps({"first_200_words": first200, **facts}, indent=2))
        return
    print("=== WHAT CHATGPT SEES (first 200 words, %s) ===\n" % engine)
    print(first200)
    print("\n=== CHUNKS (split at headings) ===")
    for h, n, _ in ch:
        flag = "  <-- over 400 words" if n > 400 else ""
        print("%5d words  %s%s" % (n, h[:80], flag))
    print("\n=== FACTS ===")
    for k, v in facts.items():
        if k != "chunks":
            print("%s: %s" % (k, v))


if __name__ == "__main__":
    main()
