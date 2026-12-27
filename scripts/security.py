"""Adds the security panel and icons on top of the github-profile-alive build.

Usage (after build.py): python3 scripts/security.py <skill-dir>
Reads "security" from profile.json. Not used by the daily workflow.
"""
import json
import pathlib
import sys

sys.path.insert(0, sys.argv[1])
import build as b  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parent.parent
CODE = "&lt;/&gt;</text>"
SHIELD = ('<path d="M0 -15 L12 -10 V-1 C12 7 7 12 0 16 C-7 12 -12 7 -12 -1 V-10 Z" fill="#111"/>'
          '<path d="M-5 0 L-1 4 L6 -4" fill="none" stroke="{c}" stroke-width="2.8" stroke-linecap="round" stroke-linejoin="round"/>')
MAIL = ('<rect x="-14" y="-10" width="28" height="20" rx="4" fill="none" stroke="{c}" stroke-width="2.4"/>'
        '<path d="M-12 -7 L0 3 L12 -7" fill="none" stroke="{c}" stroke-width="2.4" stroke-linejoin="round"/>')


def swap_code_icon(path, icon):
    svg = path.read_text()
    end = svg.index(CODE) + len(CODE)
    start = svg.rindex("<text", 0, end)
    path.write_text(svg[:start] + icon + svg[end:])


def panel(groups, A):
    W, half, ch, gap = 1200, 556, 132, 20
    H = 66 + ((len(groups) + 1) // 2) * (ch + gap) + 14
    body = f'<text x="{W - 34}" y="44" class="in" font-size="15" fill="#9aa0c4" text-anchor="end">frameworks, tools and controls</text>'
    for i, g in enumerate(groups):
        c = [A, b.CYAN, b.VIOLET, b.ORANGE, "#ff5c8a"][i % 5]
        cw = W - 68 if i == len(groups) - 1 and i % 2 == 0 else half  # an odd last group spans the row
        x, y = 34 + (i % 2) * (half + gap), 66 + (i // 2) * (ch + gap)
        body += (f'<g transform="translate({x} {y})"><rect width="{cw}" height="{ch}" rx="14" fill="#ffffff" fill-opacity=".04" stroke="#ffffff" stroke-opacity=".1"/>'
                 f'<circle cx="28" cy="35" r="6" fill="{c}"><animate attributeName="opacity" values="1;.35;1" dur="2.4s" begin="{i * .5}s" repeatCount="indefinite"/></circle>'
                 f'<text x="46" y="43" class="sg" font-size="24" fill="#ffffff">{b.esc(g["title"])}</text>'
                 f'<text x="{cw - 22}" y="41" class="in" font-size="16" fill="#9aa0c4" text-anchor="end">{b.esc(g["sub"])}</text>')
        cx = 22
        for item in g["items"]:
            w = round(len(item) * 9.8 + 30)
            body += (f'<rect x="{cx}" y="72" width="{w}" height="38" rx="19" fill="{c}" fill-opacity=".12" stroke="{c}" stroke-opacity=".5"/>'
                     f'<text x="{cx + w / 2}" y="97" class="in" font-size="17" fill="#f0f0f6" text-anchor="middle">{b.esc(item)}</text>')
            cx += w + 10
        assert cx <= cw, f'{g["title"]}: too many items for one row'
        body += "</g>"
    label = "Security skills. " + " ".join(f'{g["title"]}: {", ".join(g["items"])}.' for g in groups)
    return b.panel(W, H, "~/security", body, label, A), label


p = json.loads((ROOT / "profile.json").read_text())
A = p["accent"]
swap_code_icon(ROOT / "assets/hero.svg", SHIELD.format(c=A))
for i, link in enumerate(p["links"]):
    if link["kind"] == "email":
        swap_code_icon(ROOT / f"assets/link-{i + 1}.svg", MAIL.format(c=A))
svg, label = panel(p["security"], A)
(ROOT / "assets/security.svg").write_text(svg)
readme = ROOT / "README.md"
md = readme.read_text()
block = f'<p align="center">\n  <img src="assets/security.svg" width="100%" alt="{b.esc(label)}">\n</p>\n\n'
anchor = '<p align="center">\n  <img src="assets/tools.svg"'
assert md.count(anchor) == 1
readme.write_text(md.replace(anchor, block + anchor))
print("added security panel")
