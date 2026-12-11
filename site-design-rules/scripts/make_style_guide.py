#!/usr/bin/env python3
"""
make_style_guide.py - render design-tokens.json as a one-page visual style guide.

    python3 make_style_guide.py design-tokens.json style-guide.html

The page shows swatches with contrast ratios, type specimens, the spacing
scale, radii, shadows, sample buttons and the voice rules, so a person can
compare the extraction with the live site at a glance. Missing sections are
skipped. Fonts on Google Fonts are loaded from Google; other fonts use the
"substitute" named in the tokens file and are labelled as such.
"""
import html
import json
import sys
import urllib.parse

E = html.escape


def lum(hexv):
    h = hexv.lstrip("#")[:6]
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    try:
        rgb = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    except ValueError:
        return 1.0
    lin = [c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4 for c in rgb]
    return 0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2]


def contrast(a, b):
    la, lb = lum(a), lum(b)
    return (max(la, lb) + 0.05) / (min(la, lb) + 0.05)


def fam_css(f):
    """CSS font stack for a family entry: real family first, then substitute."""
    parts = [f.get("family", "")]
    if f.get("substitute"):
        parts.append(f["substitute"])
    parts.append(f.get("generic", "sans-serif"))
    return ", ".join(f"'{p}'" if " " in p and p not in ("sans-serif", "serif", "monospace") else p for p in parts if p)


def main():
    if len(sys.argv) < 3:
        print(__doc__)
        sys.exit(1)
    t = json.load(open(sys.argv[1]))
    site = t.get("site", {})
    typo = t.get("typography", {})
    fams = typo.get("families", [])
    by_role = {f.get("role", "").lower(): f for f in fams}
    body_f = next((f for f in fams if "body" in f.get("role", "").lower()), fams[0] if fams else {})
    head_f = next((f for f in fams if "head" in f.get("role", "").lower() or "display" in f.get("role", "").lower()), body_f)

    google = []
    for f in fams:
        for name in (f.get("family") if f.get("source", "").lower().startswith("google") else None, f.get("substitute_google")):
            if name:
                google.append("family=" + urllib.parse.quote_plus(name) + ":wght@300;400;500;600;700")
    font_link = (f'<link rel="stylesheet" href="https://fonts.googleapis.com/css2?{"&".join(google)}&display=swap">'
                 if google else "")

    colors = t.get("colors", [])
    def find(tests, default):
        for test in tests:
            for c in colors:
                if test(c.get("name", "").lower(), c.get("role", "").lower()):
                    return c["hex"]
        return default
    bg = find([lambda n, r: n in ("background", "page background"), lambda n, r: "page background" in r,
               lambda n, r: n.startswith("background")], "#ffffff")
    ink = find([lambda n, r: n.startswith(("heading text", "text", "ink")), lambda n, r: "heading" in r,
                lambda n, r: "text" in n or "body copy" in r], "#111111")

    out = []
    w = out.append
    w(f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{E(site.get('name', 'Site'))} design rules</title>{font_link}
<style>
:root{{--ink:{ink};--bg:{bg};--body:{fam_css(body_f)};--head:{fam_css(head_f)}}}
*{{box-sizing:border-box}}
body{{margin:0;background:#f6f6f4;color:#1d1d1f;font:15px/1.55 system-ui,-apple-system,Segoe UI,sans-serif}}
.wrap{{max-width:1080px;margin:0 auto;padding:40px 24px 80px}}
header.top h1{{font-size:28px;margin:0 0 4px}} header.top p{{margin:0;color:#666}}
section{{background:#fff;border:1px solid #e6e6e3;border-radius:12px;padding:24px;margin-top:20px}}
section h2{{font-size:13px;letter-spacing:.08em;text-transform:uppercase;color:#777;margin:0 0 16px}}
.sw{{display:grid;grid-template-columns:repeat(auto-fill,minmax(160px,1fr));gap:12px}}
.chip{{border:1px solid #e6e6e3;border-radius:10px;overflow:hidden}}
.chip .c{{height:84px;display:flex;align-items:flex-end;padding:8px;font-size:12px;font-weight:600}}
.chip .m{{padding:8px 10px;font-size:12px;color:#444}} .chip .m b{{display:block;font-size:13px;color:#111}}
.muted{{color:#777;font-size:12px}} code{{font:12px ui-monospace,Menlo,monospace;background:#f2f2ef;padding:1px 5px;border-radius:4px}}
.spec{{display:grid;grid-template-columns:150px 1fr;gap:16px;align-items:baseline;padding:12px 0;border-top:1px solid #f0f0ed}}
.spec:first-of-type{{border-top:0}}
.bar{{height:14px;background:#c9c9f5;border-radius:3px}}
.row{{display:flex;gap:16px;flex-wrap:wrap;align-items:center}}
.box{{width:96px;height:64px;background:#fff;border:1px solid #ddd;display:flex;align-items:center;justify-content:center;font-size:12px}}
table{{border-collapse:collapse;width:100%;font-size:13px}} td,th{{text-align:left;padding:6px 8px;border-top:1px solid #f0f0ed;vertical-align:top}}
.two{{display:grid;grid-template-columns:1fr 1fr;gap:20px}} @media(max-width:720px){{.two{{grid-template-columns:1fr}}}}
</style></head><body><div class="wrap">
<header class="top"><h1>{E(site.get('name', 'Site'))}: design rules</h1>
<p>{E(site.get('url', ''))} &middot; captured {E(site.get('captured', ''))} &middot; method: {E(site.get('method', ''))}</p></header>""")

    if colors:
        w('<section><h2>Color</h2><div class="sw">')
        for c in colors:
            hx = c.get("hex", "#000")
            on = "#ffffff" if contrast(hx, "#ffffff") >= contrast(hx, "#000000") else "#000000"
            cw, cb = contrast(hx, "#ffffff"), contrast(hx, "#000000")
            w(f'<div class="chip"><div class="c" style="background:{E(hx)};color:{on}">{E(hx)}</div>'
              f'<div class="m"><b>{E(c.get("name", ""))}</b>{E(c.get("role", ""))}'
              f'<div class="muted">vs white {cw:.1f}:1 &middot; vs black {cb:.1f}:1</div>'
              + (f'<div class="muted"><code>{E(c["source"])}</code></div>' if c.get("source") else "") + '</div></div>')
        w("</div></section>")

    if fams or typo.get("scale"):
        w('<section><h2>Typography</h2>')
        for f in fams:
            sub = f" (shown in {E(f['substitute'])})" if f.get("substitute") and not f.get("source", "").lower().startswith("google") else ""
            w(f'<p><b>{E(f.get("role", ""))}:</b> {E(f.get("family", ""))}{sub} &middot; '
              f'weights {E(", ".join(str(x) for x in f.get("weights", [])))} &middot; '
              f'<span class="muted">{E(f.get("source", ""))}</span></p>')
        for s in typo.get("scale", []):
            role = (s.get("family_role") or "").lower()
            fam = by_role.get(role) or (head_f if s.get("name", "").lower().startswith(("h", "display")) else body_f)
            style = (f"font-family:{fam_css(fam)};font-size:{E(str(s.get('size', '16px')))};"
                     f"font-weight:{E(str(s.get('weight', 400)))};line-height:{E(str(s.get('lineHeight', 1.4)))};"
                     f"letter-spacing:{E(str(s.get('tracking', 'normal')))};text-transform:{E(s.get('transform', 'none'))};"
                     f"color:{E(s.get('color', ink))}")
            sample = s.get("sample") or "The quick brown fox jumps over the lazy dog"
            w(f'<div class="spec"><div><b>{E(s.get("name", ""))}</b><div class="muted">{E(str(s.get("size", "")))} / '
              f'{E(str(s.get("weight", "")))} / {E(str(s.get("lineHeight", "")))}</div></div>'
              f'<div style="{style}">{E(sample)}</div></div>')
        w("</section>")

    comps = (t.get("components") or {}).get("buttons", [])
    if comps:
        w(f'<section><h2>Buttons</h2><div class="row" style="background:{E(bg)};padding:20px;border-radius:8px">')
        for b in comps:
            st = (f"background:{E(b.get('bg', 'transparent'))};color:{E(b.get('color', ink))};"
                  f"border-radius:{E(str(b.get('radius', '6px')))};padding:{E(b.get('padding', '12px 20px'))};"
                  f"border:{E(b.get('border', 'none'))};font-family:{fam_css(body_f)};"
                  f"font-weight:{E(str(b.get('weight', 600)))};font-size:{E(str(b.get('size', '15px')))};"
                  f"text-transform:{E(b.get('transform', 'none'))};box-shadow:{E(b.get('shadow', 'none'))}")
            w(f'<div><button style="{st}">{E(b.get("text", b.get("name", "Button")))}</button>'
              f'<div class="muted" style="margin-top:6px">{E(b.get("name", ""))}</div></div>')
        w("</div></section>")

    sp, rad, sh = t.get("spacing", {}), t.get("radii", []), t.get("shadows", [])
    if sp or rad or sh:
        w('<section><h2>Spacing, shape, depth</h2><div class="two"><div>')
        if sp:
            w(f'<p>Base unit: <b>{E(str(sp.get("base", "?")))}px</b></p>')
            for v in sp.get("scale", [])[:14]:
                w(f'<div class="row" style="margin:4px 0"><span class="muted" style="width:44px">{E(str(v))}</span>'
                  f'<div class="bar" style="width:{min(float(v), 400)}px"></div></div>')
        w('</div><div>')
        if rad:
            w('<div class="row">' + "".join(
                f'<div><div class="box" style="border-radius:{E(str(r.get("value")))}">{E(str(r.get("value")))}</div>'
                f'<div class="muted">{E(r.get("name", ""))}</div></div>' for r in rad) + "</div>")
        if sh:
            w('<div class="row" style="margin-top:20px">' + "".join(
                f'<div><div class="box" style="border:0;box-shadow:{E(s.get("value", ""))}"></div>'
                f'<div class="muted">{E(s.get("name", ""))}</div></div>' for s in sh) + "</div>")
        w("</div></div></section>")

    lay = t.get("layout", {})
    if lay:
        w('<section><h2>Layout</h2><table>')
        for k, v in lay.items():
            vv = ", ".join(str(x) for x in v) if isinstance(v, list) else str(v)
            w(f"<tr><th>{E(k.replace('_', ' '))}</th><td>{E(vv)}</td></tr>")
        w("</table></section>")

    voice = t.get("voice", {})
    if voice:
        w('<section><h2>Brand voice</h2>')
        if voice.get("summary"):
            w(f'<p>{E(voice["summary"])}</p>')
        if voice.get("traits"):
            w("<table><tr><th>Trait</th><th>What it means</th><th>From the site</th></tr>")
            for tr in voice["traits"]:
                w(f"<tr><td><b>{E(tr.get('trait', ''))}</b></td><td>{E(tr.get('description', ''))}</td>"
                  f"<td><i>{E(tr.get('example', ''))}</i></td></tr>")
            w("</table>")
        if voice.get("do") or voice.get("dont"):
            w('<div class="two" style="margin-top:16px"><div><b>Do</b><ul>' +
              "".join(f"<li>{E(x)}</li>" for x in voice.get("do", [])) + '</ul></div><div><b>Avoid</b><ul>' +
              "".join(f"<li>{E(x)}</li>" for x in voice.get("dont", [])) + "</ul></div></div>")
        w("</section>")

    notes = t.get("notes") or []
    if notes:
        w('<section><h2>Confidence notes</h2><ul>' + "".join(f"<li>{E(n)}</li>" for n in notes) + "</ul></section>")
    w("</div></body></html>")
    with open(sys.argv[2], "w") as f:
        f.write("\n".join(out))
    print(f"Wrote {sys.argv[2]}")


if __name__ == "__main__":
    main()
