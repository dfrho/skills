"""Render an audit JSON file as a standalone, printable HTML dashboard."""
import json
import sys
from collections import Counter
from html import escape
from pathlib import Path

COLORS = {"Pass": "#18705b", "Partial": "#9c630d", "Fail": "#ae373e", "Unverified": "#596687", "Not run": "#6c7276", "Optional": "#647764"}

def render(data):
    checks = data["checks"]
    counts = Counter(row["status"] for row in checks)
    if counts.keys() - COLORS.keys():
        raise ValueError("Unexpected check status")
    bars = []
    keys = []
    for status, color in COLORS.items():
        count = counts[status]
        if count:
            bars.append(f'<span style="flex:{count};background:{color}"></span>')
            keys.append(f'<span><i style="background:{color}"></i>{status} <b>{count}</b></span>')
    cards = []
    for number, action in enumerate(data["actions"], 1):
        cards.append(f'<article><small>Priority {number}</small><h3>{escape(action["title"])}</h3><p>{escape(action["finding"])}</p><p><strong>Action</strong> · {escape(action["fix"])}</p></article>')
    rows = []
    for check in checks:
        status = check["status"]
        rows.append(f'<tr><th>{escape(check["name"])}</th><td><b style="color:{COLORS[status]}">{status}</b></td><td>{escape(check["evidence"])}</td></tr>')
    return f"""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{escape(data['domain'])} | AI search audit</title><style>
*{{box-sizing:border-box}}body{{margin:0;background:#f5f4ee;color:#18372e;font:16px/1.5 system-ui,sans-serif}}main{{max-width:1100px;margin:auto;padding:clamp(16px,4vw,52px)}}header{{background:#153e32;color:#fff;padding:clamp(20px,4vw,45px);border-radius:18px}}h1{{font:clamp(26px,5vw,54px)/1.1 Georgia,serif;margin:.3em 0;overflow-wrap:anywhere}}header p{{max-width:78ch}}h2{{margin:32px 0 12px}}.bar{{display:flex;height:21px;gap:2px;border-radius:8px;overflow:hidden}}.legend,.cards{{display:flex;gap:14px;flex-wrap:wrap}}.legend{{margin-top:10px}}i{{display:inline-block;width:10px;height:10px;margin-right:5px;border-radius:50%}}article,details{{background:white;padding:20px;border:1px solid #d3dcd3;border-radius:12px}}article{{flex:1 1 240px}}small{{font-weight:700}}h3{{margin:.4em 0}}table{{border-collapse:collapse;width:100%;font-size:15px}}td,th{{padding:10px;text-align:left;vertical-align:top;border-bottom:1px solid #ddd}}td:nth-child(2){{white-space:nowrap}}summary{{cursor:pointer;font-weight:bold}}pre{{white-space:pre-wrap;overflow-wrap:anywhere;font:inherit}}details{{margin:14px 0;overflow:auto}}@media(max-width:600px){{td,th{{padding:5px;font-size:13px}}details{{padding:10px}}}}@media print{{body{{background:white}}article,tr{{break-inside:avoid}}details::details-content{{display:block;content-visibility:visible}}}}</style><main><header><small>AI search audit · {escape(data['date'])}</small><h1>{escape(data['domain'])}</h1><p>{escape(data['verdict'])}</p></header><h2>{len(checks)} audit checks</h2><div class="bar" aria-hidden="true">{''.join(bars)}</div><div class="legend">{''.join(keys)}</div><h2>What to fix first</h2><section class="cards">{''.join(cards)}</section><h2>Evidence</h2><details open><summary>Check-by-check results</summary><table><thead><tr><th>Check</th><th>Status</th><th>Evidence</th></tr></thead><tbody>{''.join(rows)}</tbody></table></details><details><summary>Page findings and technical detail</summary><pre>{escape(data['detail'])}</pre></details></main></html>"""

if __name__ == "__main__":
    source, target = map(Path, sys.argv[1:])
    target.write_text(render(json.loads(source.read_text(encoding="utf-8"))), encoding="utf-8")
