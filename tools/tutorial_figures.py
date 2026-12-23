"""Drawn figures for the how-to tutorials (tools/tutorial.py): one per step.

  py tools/tutorial_figures.py <folder>    # save every figure as a PNG to look at

Each function in FIGURES returns a white 1800x960 drawing (shown at about half
size, so lines stay smooth). They are simplified teaching drawings: crochet
charts use the standard symbols (oval = ch, dot = sl st, X = sc, T with a
slash = dc) and show fewer stitches than the real piece.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
import carousel as c  # noqa: E402

FW, FH = 1800, 960
YARN, YARN_D = (232, 120, 128), (150, 52, 66)        # main yarn + its outline
NEW, NEW_D = (246, 190, 84), (158, 104, 20)          # the strand that moves in this step
DARK, DARK_D = (74, 60, 66), (30, 22, 26)            # second colour / elastic
STEEL, STEEL_D = (190, 198, 208), (104, 114, 128)
INK, GREY = c.INK, c.GREY


# ------------------------------------------------------------------ primitives
def canvas():
    im = Image.new("RGB", (FW, FH), (255, 255, 255))
    return im, ImageDraw.Draw(im)


def curve(pts, steps=26):
    """Smooth line through the points (Catmull-Rom)."""
    p = [pts[0], *pts, pts[-1]]
    out = []
    for i in range(1, len(p) - 2):
        a, b, e, g = p[i - 1], p[i], p[i + 1], p[i + 2]
        for k in range(steps):
            t = k / steps
            out.append(tuple(0.5 * (2 * b[j] + (e[j] - a[j]) * t + (2 * a[j] - 5 * b[j] + 4 * e[j] - g[j]) * t * t
                                    + (3 * b[j] - a[j] - 3 * e[j] + g[j]) * t ** 3) for j in (0, 1)))
    return out + [pts[-1]]


def arc(cx, cy, rx, ry, a0, a1, n=60):
    """Points on an ellipse, degrees, 0 = right, 90 = down."""
    return [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * k / n)),
             cy + ry * math.sin(math.radians(a0 + (a1 - a0) * k / n))) for k in range(n + 1)]


def thick(d, pts, w, fill):
    d.line(pts, fill=fill, width=w, joint="curve")
    r = w / 2
    for x, y in pts:
        d.ellipse((x - r, y - r, x + r, y + r), fill=fill)


def yarn(d, pts, col=YARN, edge=YARN_D, w=26):
    """A strand; drawn later = lies on top, its outline shows the crossing."""
    # The outline stops short of both ends so joined pieces read as one strand.
    thick(d, pts[2:-2] if len(pts) > 6 else pts, w + 10, edge)
    thick(d, pts, w, col)


def arrow(d, pts, col=INK, w=9, head=34):
    d.line(pts, fill=col, width=w, joint="curve")
    (x1, y1), (x0, y0) = pts[-1], pts[-min(6, len(pts))]
    a = math.atan2(y1 - y0, x1 - x0)
    tip = (x1 + head * 0.6 * math.cos(a), y1 + head * 0.6 * math.sin(a))
    d.polygon([tip] + [(tip[0] - head * math.cos(a + s), tip[1] - head * math.sin(a + s)) for s in (0.5, -0.5)],
              fill=col)


def label(d, text, cx, y, size=50, fill=INK, weight="SemiBold", max_w=540):
    f = c.font("Inter.ttf", size, weight)
    for line in c.wrap(text, f, max_w):
        d.text((cx, y), line, font=f, fill=fill, anchor="mm")
        y += round(size * 1.25)


def panels(d, texts):
    """Dividers + a numbered caption under each panel; returns panel centres."""
    w = FW / len(texts)
    for i, text in enumerate(texts):
        cx = w * (i + 0.5)
        if i:
            d.line((w * i, 70, w * i, FH - 70), fill=(238, 222, 214), width=5)
        d.ellipse((w * i + 34, 34, w * i + 106, 106), fill=c.RED)
        d.text((w * i + 70, 70), "abc"[i], font=c.font("Inter.ttf", 46, "Bold"), fill=(255, 255, 255), anchor="mm")
        label(d, text, cx, 800, max_w=int(w - 60))
    return [w * (i + 0.5) for i in range(len(texts))]


def hook(d, x, y, x_end, r=21):
    """Crochet hook lying flat: head at x (left), handle running to x_end."""
    for grow, col in ((5, STEEL_D), (0, STEEL)):
        q = r + grow
        d.rounded_rectangle((x + 70, y - q, x_end + grow, y + q), radius=q, fill=col)          # shaft
        d.polygon([(x - grow, y + 2), (x + 34, y - q), (x + 90, y - q), (x + 90, y + q),
                   (x + 74, y + q), (x + 62, y + 4 + grow), (x + 48, y + 4 + grow), (x + 34, y + q),
                   (x + 18, y + q - 4)], fill=col)                                               # head + throat
    d.line((x + 100, y - 8, x_end - 20, y - 8), fill=(228, 233, 240), width=6)


def loop_back(d, x, y, low, col=YARN, edge=YARN_D, w=24):
    """The half of a loop that passes behind the hook."""
    yarn(d, curve([(x + 8, low), (x + 40, y + 40), (x + 26, y - 38), (x, y - 48)]), col, edge, w)


def loop_front(d, x, y, low, col=YARN, edge=YARN_D, w=24):
    yarn(d, curve([(x, y - 48), (x - 26, y - 34), (x - 32, y + 40), (x + 8, low)]), col, edge, w)


def fabric(d, cx, y, n=5, step=92, mark=None, col=YARN, edge=YARN_D):
    """A row of stitch tops (the V shapes you work into)."""
    x0 = cx - (n - 1) * step / 2
    for row in (1, 0):
        for k in range(n):
            x = x0 + k * step
            hit = mark == k and row == 0
            a, b = (NEW, NEW_D) if hit else (col, edge)
            for side in (-1, 1):
                yarn(d, curve([(x + side * 36, y + row * 62 - 26), (x + side * 22, y + row * 62 + 6),
                               (x + side * 3, y + row * 62 + 30)]), a, b, 22)


def on_hook(d, cx, loops, insert=False, over=False, pull=0):
    """Hook with `loops` loops above a row of stitches.
    insert: hook tip is through the marked stitch; over: yarn wrapped at the tip;
    pull: arrow showing the hook drawing back through this many loops."""
    y, tip = 380, cx - 225
    low = 560
    xs = [cx + 40 + k * 74 for k in range(loops)]
    fabric(d, cx, 610, mark=1 if insert else None)
    for x in xs:
        loop_back(d, x, y, low)
    if over:
        yarn(d, curve([(tip + 40, y + 190), (tip + 88, y + 50), (tip + 82, y - 30), (tip + 58, y - 46)]), NEW, NEW_D, 24)
    hook(d, tip, y, cx + 270)
    if insert:                                   # stitch strand over the hook: it is *in* the stitch
        x = tip + 135
        yarn(d, curve([(x - 6, y - 44), (x + 24, y + 20), (x + 10, y + 120), (x - 4, 588)]), NEW, NEW_D, 22)
    for x in xs:
        loop_front(d, x, y, low)
    if over:
        yarn(d, curve([(tip + 58, y - 46), (tip + 36, y - 20), (tip + 54, y + 14), (tip + 10, y + 70),
                       (tip - 14, y + 170)]), NEW, NEW_D, 24)
    if pull:                                     # ends just past the last loop it goes through
        end = xs[pull - 1] + 28
        arrow(d, curve([(tip + 60, y - 110), ((tip + 60 + end) / 2, y - 150), (end, y - 112)]), c.RED, 11, 40)


def sym(d, kind, x, y, h=70, ang=0.0, col=INK, w=9):
    """Chart symbol with its foot at (x, y), growing in direction `ang` (0 = up)."""
    ca, sa = math.cos(ang), math.sin(ang)

    def P(u, v):                                 # u = right, v = up, turned by ang
        return (x + u * ca + v * sa, y + u * sa - v * ca)
    if kind == "sc":
        r = h * 0.34
        d.line([P(-r, 0), P(r, 2 * r)], fill=col, width=w)
        d.line([P(r, 0), P(-r, 2 * r)], fill=col, width=w)
    elif kind == "dc":
        t = h * 0.24
        d.line([P(0, 0), P(0, h)], fill=col, width=w)
        d.line([P(-t, h), P(t, h)], fill=col, width=w)
        d.line([P(-t * .8, h * 0.44), P(t * .8, h * 0.64)], fill=col, width=w)
    elif kind == "ch":
        pts = [P(h * 0.2 * math.cos(k / 20 * math.tau), h * 0.45 + h * 0.4 * math.sin(k / 20 * math.tau))
               for k in range(21)]
        d.line(pts, fill=col, width=w, joint="curve")
    else:                                        # sl st
        r = h * 0.17
        px, py = P(0, r)
        d.ellipse((px - r, py - r, px + r, py + r), fill=col)


def chart_note(d, kind, text):
    """Top-right corner: how this stitch looks on a crochet chart."""
    d.rounded_rectangle((FW - 420, 22, FW - 26, 128), radius=30, fill=(253, 242, 236))
    d.text((FW - 392, 75), text, font=c.font("Inter.ttf", 36, "SemiBold"), fill=GREY, anchor="lm")
    sym(d, kind, FW - 80, 75 + {"sc": 27, "dc": 40, "ch": 32, "sl": 14}[kind], 80, col=c.RED)


# ------------------------------------------------------------------ the figures
def slip_knot():
    im, d = canvas()
    a, b, e = panels(d, ["Make a loop, yarn end underneath", "Pull the yarn up through the loop",
                         "Put it on the hook and pull to tighten"])
    # a: the tail comes up, the yarn goes round and crosses over it
    yarn(d, curve([(a - 170, 700), (a - 60, 600), (a + 70, 500), (a + 150, 350), (a + 105, 230), (a, 185)]))
    yarn(d, curve([(a + 6, 185), (a, 185), (a - 105, 230), (a - 150, 350), (a - 70, 500), (a + 60, 600), (a + 170, 700)]))
    label(d, "tail", a - 215, 640, 40, GREY)
    label(d, "to ball", a + 205, 620, 40, GREY)
    # b: working yarn behind the loop, a new loop is drawn through to the front
    yarn(d, curve([(b + 40, 600), (b + 130, 650), (b + 170, 570), (b + 90, 470), (b + 50, 340), (b + 90, 190),
                   (b + 180, 90)]), NEW, NEW_D)
    yarn(d, curve([(b - 190, 700), (b - 90, 610), (b + 30, 540), (b + 150, 400), (b + 110, 260), (b, 215)]))
    yarn(d, curve([(b, 215), (b - 130, 270), (b - 150, 400), (b - 60, 530), (b + 40, 600)]))
    arrow(d, curve([(b + 30, 385), (b - 60, 350), (b - 190, 345), (b - 245, 300)]), c.RED, 12, 44)
    label(d, "tail", b - 215, 620, 40, GREY)
    label(d, "to ball", b + 190, 190, 40, GREY)
    # c: finished knot on the hook
    y = 300
    yarn(d, curve([(e + 5, 500), (e + 62, 400), (e + 44, y - 40), (e, y - 58)]))
    hook(d, e - 210, y, e + 265)
    yarn(d, curve([(e, y - 58), (e - 44, y - 40), (e - 56, 400), (e - 5, 500)]))
    yarn(d, curve([(e - 10, 530), (e - 50, 620), (e - 130, 700)]))
    yarn(d, curve([(e + 10, 530), (e + 50, 620), (e + 130, 700)]))
    d.ellipse((e - 36, 490, e + 36, 545), fill=YARN_D)
    yarn(d, curve([(e - 38, 500), (e, 482), (e + 38, 500)]), w=30)
    yarn(d, curve([(e - 38, 534), (e, 552), (e + 38, 530)]), w=30)
    label(d, "knot", e + 135, 515, 40, c.RED)
    label(d, "tail", e - 185, 640, 40, GREY)
    label(d, "to ball", e + 205, 640, 40, GREY)
    return im


def chain_row(d, x, y, n, step=86):
    """A length of chain stitches lying flat, seen from the front (a row of Vs)."""
    for k in range(n):
        cx = x + k * step
        for side in (-1, 1):
            yarn(d, curve([(cx, y + side * 5), (cx + 45, y + side * 33), (cx + step + 14, y + side * 20)]), w=22)


def chain():
    im, d = canvas()
    a, b, e = panels(d, ["Yarn over the hook", "Pull it through the loop", "Repeat: a row of chains"])
    chart_note(d, "ch", "On charts")
    for cx, over in ((a, True), (b, False)):
        y, tip = 330, cx - 225
        x = cx + 30
        loop_back(d, x, y, 520)
        if over:
            yarn(d, curve([(tip + 40, y + 200), (tip + 88, y + 50), (tip + 82, y - 30), (tip + 58, y - 46)]), NEW, NEW_D, 24)
        else:
            yarn(d, curve([(x + 8, 520), (x - 60, y + 70), (tip + 84, y - 20), (tip + 58, y - 46)]), NEW, NEW_D, 24)
        hook(d, tip, y, cx + 270)
        loop_front(d, x, y, 520)
        yarn(d, curve([(tip + 58, y - 46), (tip + 36, y - 20), (tip + 54, y + 14), (tip + 10, y + 80), (tip - 10, y + 210)]),
             NEW, NEW_D, 24)
        yarn(d, curve([(x - 28, 545), (x + 8, 528), (x + 44, 545)]), w=30)
        yarn(d, curve([(x + 8, 560), (x + 14, 630), (x + 60, 710)]))
        if over:
            arrow(d, arc(tip + 58, y - 20, 92, 92, 170, 330), c.RED, 11, 40)
        else:
            arrow(d, curve([(tip + 70, y - 110), (cx, y - 150), (cx + 215, y - 112)]), c.RED, 11, 40)
    chain_row(d, e - 235, 330, 5)
    for k in range(5):
        sym(d, "ch", e - 215 + k * 100, 560, 92, math.pi / 2, c.RED)
    label(d, "the same 5 chains on a chart", e, 660, 38, GREY)
    return im


def slip_stitch():
    im, d = canvas()
    a, b = panels(d, ["Hook into the stitch, yarn over", "Pull through the stitch AND the loop: 1 loop left"])
    chart_note(d, "sl", "On charts")
    on_hook(d, a, 1, insert=True, over=True)
    on_hook(d, b, 1, pull=1)
    return im


def single_crochet():
    im, d = canvas()
    a, b, e = panels(d, ["Hook into the stitch, yarn over", "Pull up a loop: 2 loops on hook",
                         "Yarn over, pull through both"])
    chart_note(d, "sc", "On charts")
    on_hook(d, a, 1, insert=True, over=True)
    on_hook(d, b, 2)
    on_hook(d, e, 2, over=True, pull=2)
    return im


def double_crochet():
    im, d = canvas()
    a, b, e = panels(d, ["Yarn over FIRST, then hook into the stitch", "Yarn over, pull up a loop: 3 loops on hook",
                         "Yarn over, pull through 2. Do it again"])
    chart_note(d, "dc", "On charts")
    on_hook(d, a, 2, insert=True)
    on_hook(d, b, 3)
    on_hook(d, e, 3, over=True, pull=2)
    return im


def ring(d, cx, cy, r, col=DARK, edge=DARK_D, w=30):
    pts = arc(cx, cy, r, r, 0, 360, 120)
    thick(d, pts, w + 10, edge)
    thick(d, pts, w, col)


def around(cx, cy, r, n):
    for k in range(n):
        a = k / n * math.tau
        yield k, cx + r * math.sin(a), cy - r * math.cos(a), a


def cover_elastic():
    im, d = canvas()
    a, b = panels(d, ["Bring the yarn up from under the elastic, finish the sc on top", "Go all the way round, close together"])
    chart_note(d, "sc", "= 1 sc")
    # a: close-up. The band lies flat, finished stitches wrap it, hook comes up from under it
    y = 500
    yarn(d, curve([(a - 120, 690), (a - 100, 600), (a - 190, 420), (a - 220, 290)]), NEW, NEW_D, 24)
    hook(d, a - 250, 300, a + 380)
    thick(d, [(a - 400, y), (a + 400, y)], 66, DARK_D)
    thick(d, [(a - 400, y), (a + 400, y)], 54, DARK)
    for k in range(5):
        x = a + 60 + k * 74
        yarn(d, curve([(x + 14, y - 62), (x - 16, y), (x + 14, y + 62)]), w=24)
        for side in (-1, 1):
            yarn(d, curve([(x + 4 + side * 32, y - 100), (x + 4 + side * 16, y - 76), (x + 4, y - 58)]), w=20)
    yarn(d, curve([(a + 60, y - 100), (a - 10, 380), (a - 26, 262), (a - 4, 250)]))
    yarn(d, curve([(a - 220, 290), (a - 196, 254), (a - 176, 300), (a - 196, 340)]), NEW, NEW_D, 24)
    label(d, "hair elastic", a - 280, 575, 40, GREY)
    label(d, "yarn", a - 30, 690, 40, GREY)
    # b: the whole ring on a chart
    ring(d, b, 430, 190)
    for _, x, yy, ang in around(b, 430, 214, 28):
        sym(d, "sc", x, yy, 64, ang, c.RED)
    label(d, "80 to 100 sc", b, 408, 40, INK)
    label(d, "in the real one", b, 456, 34, GREY, "Medium")
    return im


def ruffle():
    im, d = canvas()
    a, b = panels(d, ["3 dc in EVERY sc (first dc = ch 3)", "All round: too many stitches, so it ruffles"])
    chart_note(d, "dc", "= 1 dc")
    # a: fans on a straight piece of the round
    y = 640
    thick(d, [(a - 390, y + 62), (a + 390, y + 62)], 30, DARK)
    for k in range(4):
        x = a - 300 + k * 185
        sym(d, "sc", x, y + 36, 76, 0, INK, 10)
        for j, ang in enumerate((-0.42, 0, 0.42)):
            if k == 0 and j == 0:
                for q in range(3):
                    sym(d, "ch", x + math.sin(ang) * (8 + q * 78), y - 34 - math.cos(ang) * (8 + q * 78), 88, ang, c.RED)
            else:
                sym(d, "dc", x + math.sin(ang) * 14, y - 34 - math.cos(ang) * 14, 230, ang, c.RED, 11)
    label(d, "ch 3", a - 385, 300, 40, c.RED)
    label(d, "1 sc", a + 395, y + 4, 38, GREY)
    # b: ring with fans
    ring(d, b, 440, 118, w=22)
    for _, x, yy, ang in around(b, 440, 134, 14):
        sym(d, "sc", x, yy, 44, ang, INK, 7)
        fx, fy = x + 36 * math.sin(ang), yy - 36 * math.cos(ang)
        for t in (-0.2, 0, 0.2):
            sym(d, "dc", fx + 8 * math.sin(ang + t), fy - 8 * math.cos(ang + t), 108, ang + t, c.RED, 7)
    return im


def contrast_edge():
    im, d = canvas()
    a, b = panels(d, ["Join the new colour, ch 1, 1 sc in each dc", "The edge outlines every ruffle"])
    chart_note(d, "sc", "= 1 sc")
    y = 660
    for k in range(7):
        sym(d, "dc", a - 330 + k * 110, y, 230, 0, c.RED, 11)
        sym(d, "sc", a - 330 + k * 110, y - 312, 80, 0, INK, 14)
    x = a - 392
    sym(d, "sl", x, y - 256, 100, 0, INK)
    sym(d, "ch", x, y - 325, 80, 0, INK, 10)
    yarn(d, curve([(x, y - 215), (x - 14, y - 130), (x + 4, y - 30)]), DARK, DARK_D, 18)
    label(d, "new colour", a - 260, 700, 40, GREY)
    # b: ruffled ring, wavy outline in the second colour
    def wave(r, amp):
        return [(b + (r + amp * math.sin(12 * t)) * math.cos(t), 430 + (r + amp * math.sin(12 * t)) * math.sin(t))
                for t in (k / 360 * math.tau for k in range(361))]
    d.polygon(wave(262, 34), fill=YARN)
    for k in range(48):
        t = k / 48 * math.tau
        r = 238 + 30 * math.sin(12 * t)
        d.line((b + 120 * math.cos(t), 430 + 120 * math.sin(t), b + r * math.cos(t), 430 + r * math.sin(t)),
               fill=YARN_D, width=5)
    thick(d, wave(262, 34), 26, DARK)
    d.ellipse((b - 112, 318, b + 112, 542), fill=(255, 255, 255), outline=YARN_D, width=8)
    return im


def weave_in():
    im, d = canvas()
    a, b = panels(d, ["Cut the yarn, pull the end through the last loop", "Weave the tail under the stitches"])
    # a: the end goes through the loop
    fabric(d, a, 600)
    yarn(d, curve([(a + 60, 560), (a + 130, 420), (a + 60, 270)]))
    yarn(d, curve([(a + 230, 640), (a + 190, 480), (a + 60, 400), (a - 90, 380), (a - 220, 300)]), NEW, NEW_D)
    yarn(d, curve([(a + 60, 270), (a - 30, 290), (a - 10, 440), (a + 60, 560)]))
    arrow(d, curve([(a - 120, 300), (a - 180, 255), (a - 250, 225)]), c.RED, 11, 42)
    label(d, "10 cm tail", a - 270, 380, 40, GREY)
    # b: needle running under every other stitch, right to left
    y = 420
    xs = [b - 210 + k * 105 for k in range(5)]

    def stitch(x):
        for side in (-1, 1):
            yarn(d, curve([(x + side * 42, y - 80), (x + side * 26, y), (x + side * 3, y + 70)]), w=24)
    for x in xs[1::2]:
        stitch(x)
    yarn(d, curve([(b + 60, y), (b + 200, y), (b + 320, y + 50), (b + 350, y + 210)]), NEW, NEW_D, 18)
    d.polygon([(b - 370, y), (b - 290, y - 17), (b + 80, y - 17), (b + 96, y), (b + 80, y + 17), (b - 290, y + 17)],
              fill=STEEL, outline=STEEL_D)
    d.rounded_rectangle((b + 36, y - 7, b + 84, y + 7), radius=7, fill=STEEL_D)
    for x in xs[0::2]:
        stitch(x)
    arrow(d, [(b - 170, y - 160), (b - 230, y - 160), (b - 330, y - 160)], c.RED, 11, 42)
    label(d, "yarn needle", b - 270, y + 135, 40, GREY)
    label(d, "tail", b + 270, y + 190, 40, GREY)
    return im


FIGURES = {f.__name__: f for f in (slip_knot, chain, slip_stitch, single_crochet, double_crochet,
                                   cover_elastic, ruffle, contrast_edge, weave_in)}


def figure(name: str, width: int) -> Image.Image:
    """The drawing scaled to `width`, ready to paste on a slide or PDF page."""
    return FIGURES[name]().resize((width, round(width * FH / FW)), Image.LANCZOS)


if __name__ == "__main__":
    folder = Path(sys.argv[1])
    folder.mkdir(parents=True, exist_ok=True)
    for key in FIGURES:
        figure(key, 1000).save(folder / f"{key}.png")
    print(f"{len(FIGURES)} figures -> {folder}")
