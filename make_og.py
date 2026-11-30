#!/usr/bin/env python3
"""Deterministic og.png for Dead Letter Bar (1200x630, dark night theme).
Stamp/postmark brand motif: dashed stamp frame left, cancellation ring right.
Geometry asserts: nothing overlaps or leaves the canvas, left block stays
clear of the postmark (2026-11-29 rrm og-text-clip lesson generalized)."""
from PIL import Image, ImageDraw, ImageFont
import os, re

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "public", "og.png")
W, H = 1200, 630

INK = (20, 17, 26, 255)
INK3 = (15, 12, 21, 255)
CREAM = (242, 234, 217, 255)
BODY = (212, 202, 184, 255)
DIM = (163, 153, 137, 255)
AMBER = (217, 164, 65, 255)
SEA = (143, 188, 174, 255)

def load(cands, px):
    for p in cands:
        if os.path.exists(p):
            try:
                return ImageFont.truetype(p, px)
            except Exception:
                continue
    return ImageFont.load_default()

SERIF = load(["/System/Library/Fonts/Supplemental/Times New Roman Bold.ttf",
              "/System/Library/Fonts/Supplemental/Times New Roman.ttf",
              "/System/Library/Fonts/Times.ttc",
              "/Library/Fonts/Georgia Bold.ttf",
              "/System/Library/Fonts/Supplemental/Georgia Bold.ttf",
              "/System/Library/Fonts/Helvetica.ttc"], 96)
BODYF = load(["/System/Library/Fonts/Helvetica.ttc",
              "/System/Library/Fonts/Supplemental/Arial.ttf"], 30)
BODYL = load(["/System/Library/Fonts/Helvetica.ttc",
              "/System/Library/Fonts/Supplemental/Arial.ttf"], 24)
MONO = load(["/System/Library/Fonts/Menlo.ttc",
             "/Library/Frameworks/Mono.framework/Versions/Current/Fonts/TTF/OpenSource/Menlo Regular.ttf",
             "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"], 22)

img = Image.new("RGBA", (W, H), INK)
d = ImageDraw.Draw(img)

# outer perforation frame (dashed stamp edge)
for seg in range(22, W - 35, 26):
    d.rectangle((seg, 22, min(seg + 13, W - 22), 29), fill=(217, 164, 65, 130))
    d.rectangle((seg, H - 29, min(seg + 13, W - 22), H - 22), fill=(217, 164, 65, 130))
for seg in range(22, H - 35, 26):
    d.rectangle((22, seg, 29, min(seg + 13, H - 22)), fill=(217, 164, 65, 130))
    d.rectangle((W - 29, seg, W - 22, min(seg + 13, H - 22)), fill=(217, 164, 65, 130))

# left block — max_x tracked for the overlap assert against the postmark ring
LEFT_MAX = [0]

def put(pt, text, font, fill):
    x, y = pt
    d.text((x, y), text, font=font, fill=fill)
    bb = d.textbbox((x, y), text, font=font)
    LEFT_MAX[0] = max(LEFT_MAX[0], bb[2])
    return bb

k = put((70, 96), "PACIFIC-INSPIRED BARFARE - MODERN COCKTAILS", MONO, AMBER)
t = put((70, 132), "Dead Letter Bar", SERIF, CREAM)
r1 = put((70, 268), "in a building that used to be a morgue.", BODYL, SEA)
l1 = put((70, 330), "Chili-crisp wings. A calamari banh mi.", BODYF, CREAM)
l2 = put((70, 372), "Drunken noodles. Black Letter cocktails.", BODYF, CREAM)
addr = put((70, 522), "544 Main St  -  Downtown Middletown, CT 06457", BODYL, BODY)
hrs = put((70, 560), "Open Tuesday-Saturday, 5 PM till midnight", BODYL, DIM)

# horizontal rule under title
rule_y = 240
d.line((70, rule_y, 640, rule_y), fill=AMBER, width=2)

# right postmark: double ring + cancellation squiggles + bars
cx, cy = 985, 250
R1, R2 = 168, 148
d.ellipse((cx - R1, cy - R1, cx + R1, cy + R1), outline=AMBER, width=4)
d.ellipse((cx - R2, cy - R2, cx + R2, cy + R2), outline=(217, 164, 65, 150), width=2)
for off in (-26, 14):
    pts = []
    for i in range(121):
        fx = cx - 105 + i * 1.75
        fy = cy + off + 12 * __import__("math").sin(i * 0.35)
        pts.append((fx, fy))
    d.line(pts, fill=(242, 234, 217, 200), width=3)
d.rectangle((cx - 170 - 40, cy - 3, cx - 170 - 40 + 34, cy + 3), fill=AMBER)
d.rectangle((cx + 170 + 6, cy - 3, cx + 170 + 6 + 34, cy + 3), fill=AMBER)
# star in ring
sx, sy, s = cx, cy - 95, 20
star = []
for i in range(10):
    ang = -3.14159 / 2 + i * 3.14159 / 5
    rad = s if i % 2 == 0 else s * 0.45
    star.append((sx + rad * __import__("math").cos(ang), sy + rad * __import__("math").sin(ang)))
d.polygon(star, fill=AMBER)

# geometry asserts — overlap/off-canvas abort with nonzero exit (2026-11-29 lesson)
errs = []
for name, bb, nxt in [("kicker", k, t), ("title", t, None), ("rule-tagline", r1, l1),
                      ("lede1", l1, l2), ("lede2", l2, None), ("addr", addr, hrs)]:
    if bb[1] >= 22 and bb[3] > H - 22:
        errs.append(f"{name} exits bottom canvas")
if t[3] > rule_y - 4:
    errs.append(f"title descenders hit rule: title_bottom={t[3]} rule_y={rule_y}")
if r1[1] < rule_y + 4:
    errs.append("tagline too close to rule")
if l1[1] <= r1[3] + 6:
    errs.append("lede overlaps tagline")
if l2[3] > addr[1] - 10:
    errs.append("lede2 collides address block")
if addr[3] > hrs[1] - 4:
    errs.append("address collides hours line")
if hrs[3] > H - 22:
    errs.append(f"hours line exits canvas ({hrs[3]})")
ring_left = cx - R1 - 74
if LEFT_MAX[0] > ring_left:
    errs.append(f"left block reaches postmark: max_x={LEFT_MAX[0]} ring_left={ring_left}")
for name, bb in [("title", t), ("addr", addr), ("hrs", hrs)]:
    if bb[0] < 22 or bb[2] > W - 22:
        errs.append(f"{name} outside frame width")
if errs:
    for e in errs:
        print("assert FAIL:", e)
    raise SystemExit(1)

img.save(OUT)
print(f"wrote {OUT} {W}x{H}")
print("left block max_x:", LEFT_MAX[0], "ring left edge:", ring_left)
