#!/usr/bin/env python3
"""Generates technology-stack.drawio and technology-stack.svg from technology-stack.json.

Usage: ./generate-technology-stack.py (needs only the Python standard library)
"""
import json, os
from xml.sax.saxutils import escape, quoteattr

os.chdir(os.path.dirname(os.path.abspath(__file__)))
spec = json.load(open("technology-stack.json"))
kinds = spec["kinds"]

W = 1800                 # width of the drawing
PAD = 20                 # padding inside a layer
LABEL_W = 170            # width of the layer name column
GAP = 16                 # gap between cards
ARROW_H = 56             # vertical space between layers that holds the arrow
TITLE_H, SUB_H, LINE_H = 26, 18, 20
FONT = "Helvetica"

shapes = []  # (type, dict)

def card_height(layer):
    return max(16 + TITLE_H + (SUB_H if any("sub" in c for c in layer["cards"]) else 0)
               + 6 + LINE_H * len(c["lines"]) + 12 for c in layer["cards"])

y = 20
shapes.append(("text", dict(x=0, y=y, w=W, h=40, text=spec["title"], size=26, bold=True, align="center")))
y += 60
for i, layer in enumerate(spec["layers"]):
    ch = card_height(layer)
    lh = ch + 2 * PAD
    shapes.append(("rect", dict(x=0, y=y, w=W, h=lh, fill="#F7F8FA", stroke="#B8BEC8", rounded=False)))
    shapes.append(("text", dict(x=PAD, y=y, w=LABEL_W - PAD, h=lh, text=layer["name"], size=16, bold=True, align="left", wrap=True)))
    n = len(layer["cards"])
    cw = (W - LABEL_W - PAD - GAP * (n - 1)) / n
    has_sub = any("sub" in c for c in layer["cards"])
    for j, c in enumerate(layer["cards"]):
        k = kinds[c["kind"]]
        x = LABEL_W + j * (cw + GAP)
        shapes.append(("rect", dict(x=x, y=y + PAD, w=cw, h=ch, fill=k["fill"], stroke=k["stroke"], rounded=k.get("rounded", False))))
        ty = y + PAD + 10
        shapes.append(("text", dict(x=x, y=ty, w=cw, h=TITLE_H, text=c["name"], size=15, bold=True, align="center")))
        ty += TITLE_H
        if has_sub:
            if "sub" in c:
                shapes.append(("text", dict(x=x, y=ty, w=cw, h=SUB_H, text=c["sub"], size=11, italic=True, align="center", color="#555555")))
            ty += SUB_H
        ty += 6
        for line in c["lines"]:
            shapes.append(("text", dict(x=x, y=ty, w=cw, h=LINE_H, text=line, size=12, align="center")))
            ty += LINE_H
    y += lh
    if i < len(spec["layers"]) - 1:
        if "down" in layer:
            ax = LABEL_W + (W - LABEL_W - PAD) / 2
            shapes.append(("arrow", dict(x=ax, y1=y + 4, y2=y + ARROW_H - 4)))
            shapes.append(("text", dict(x=ax + 14, y=y, w=700, h=ARROW_H, text=layer["down"], size=12, italic=True, align="left", color="#333333")))
            y += ARROW_H
        else:
            y += 20

# Footer and legend
y += 20
lx = 0
for k in kinds.values():
    shapes.append(("rect", dict(x=lx, y=y, w=26, h=18, fill=k["fill"], stroke=k["stroke"], rounded=k.get("rounded", False))))
    shapes.append(("text", dict(x=lx + 34, y=y - 1, w=200, h=20, text=k["label"], size=12, align="left")))
    lx += 60 + 7.2 * len(k["label"])
H = y + 30

# ---------- draw.io ----------
cells = ['<mxCell id="0"/>', '<mxCell id="1" parent="0"/>']
def cell(value, style, x, y, w, h, extra='vertex="1"'):
    cells.append(f'<mxCell id="c{len(cells)}" value={quoteattr(value)} style="{style}" {extra} parent="1">'
                 f'<mxGeometry x="{x:.0f}" y="{y:.0f}" width="{w:.0f}" height="{h:.0f}" as="geometry"/></mxCell>')
for t, s in shapes:
    if t == "rect":
        cell("", f'rounded={1 if s["rounded"] else 0};arcSize=30;whiteSpace=wrap;html=1;fillColor={s["fill"]};strokeColor={s["stroke"]};', s["x"], s["y"], s["w"], s["h"])
    elif t == "text":
        fs = (1 if s.get("bold") else 0) + (2 if s.get("italic") else 0)
        cell(escape(s["text"]), f'text;html=1;align={s["align"]};verticalAlign=middle;whiteSpace={"wrap" if s.get("wrap") else "nowrap"};'
             f'fontFamily={FONT};fontSize={s["size"]};fontStyle={fs};fontColor={s.get("color", "#1A1A1A")};strokeColor=none;fillColor=none;',
             s["x"], s["y"], s["w"], s["h"])
    else:
        cells.append(f'<mxCell id="c{len(cells)}" style="endArrow=block;endFill=1;html=1;strokeWidth=2;strokeColor=#333333;" edge="1" parent="1">'
                     f'<mxGeometry relative="1" as="geometry"><mxPoint x="{s["x"]:.0f}" y="{s["y1"]:.0f}" as="sourcePoint"/>'
                     f'<mxPoint x="{s["x"]:.0f}" y="{s["y2"]:.0f}" as="targetPoint"/></mxGeometry></mxCell>')
open("technology-stack.drawio", "w").write(
    '<mxfile host="app.diagrams.net"><diagram name="Technology Stack" id="technology-stack">'
    f'<mxGraphModel dx="{W}" dy="{H:.0f}" grid="0" page="0" math="0" shadow="0"><root>' + "".join(cells) +
    '</root></mxGraphModel></diagram></mxfile>\n')

# ---------- SVG preview with the same geometry ----------
out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-20 0 {W + 40} {H:.0f}" width="{W + 40}" height="{H:.0f}" font-family="{FONT}, Arial, sans-serif">',
       f'<rect x="-20" y="0" width="{W + 40}" height="{H:.0f}" fill="#FFFFFF"/>']
for t, s in shapes:
    if t == "rect":
        r = min(s["h"], s["w"]) * 0.15 if s["rounded"] else 0
        out.append(f'<rect x="{s["x"]:.1f}" y="{s["y"]:.1f}" width="{s["w"]:.1f}" height="{s["h"]:.1f}" rx="{r:.1f}" fill="{s["fill"]}" stroke="{s["stroke"]}"/>')
    elif t == "text":
        anchor = {"left": "start", "center": "middle"}[s["align"]]
        tx = s["x"] + (s["w"] / 2 if s["align"] == "center" else 0)
        words, lines = s["text"].split(" "), [s["text"]]
        if s.get("wrap"):
            lines, cur = [], ""
            for w_ in words:
                if cur and (len(cur) + 1 + len(w_)) * s["size"] * 0.6 > s["w"]:
                    lines.append(cur); cur = w_
                else:
                    cur = (cur + " " + w_).strip()
            lines.append(cur)
        lh = s["size"] * 1.25
        y0 = s["y"] + s["h"] / 2 - lh * (len(lines) - 1) / 2
        for n_, l in enumerate(lines):
            out.append(f'<text x="{tx:.1f}" y="{y0 + n_ * lh:.1f}" dominant-baseline="central" text-anchor="{anchor}" font-size="{s["size"]}" '
                       f'font-weight="{"bold" if s.get("bold") else "normal"}" font-style="{"italic" if s.get("italic") else "normal"}" fill="{s.get("color", "#1A1A1A")}">{escape(l)}</text>')
    else:
        out.append(f'<line x1="{s["x"]}" y1="{s["y1"]}" x2="{s["x"]}" y2="{s["y2"] - 8}" stroke="#333333" stroke-width="2"/>'
                   f'<path d="M{s["x"] - 6},{s["y2"] - 10} L{s["x"] + 6},{s["y2"] - 10} L{s["x"]},{s["y2"]} Z" fill="#333333"/>')
out.append("</svg>")
open("technology-stack.svg", "w").write("\n".join(out))
print("wrote technology-stack.drawio and technology-stack.svg", W, round(H))
