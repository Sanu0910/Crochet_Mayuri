"""Mayuri'z swipe carousels: multi-slide posts for Instagram + Facebook.

  py tools/carousel.py                 # make the next carousel and post it now
  py tools/carousel.py --dry-run       # make the slides only (saved under carousels/)
  py tools/carousel.py --style pick    # force a style: pick | closeup | gift

Called by tools/social_daily.py for the evening slot (20:00). Three styles
rotate, each built to get comments, saves and shares:

- pick:    "Which one's your vibe?"  4 pieces, numbered; comment 1-4.
- closeup: one piece: the photo, two close-ups, its story, then the ask.
- gift:    "A gift for every kind of friend": 5 pieces, a line each; tag a friend.

Numbered pieces are listed in the caption as "1️⃣ Name", so
tools/comment_replies.py can DM the link for the number someone comments.
Products and photos come from the live site; photos are used as given (fitted
on a blurred copy of themselves, close-ups are crops, never edits).

State: %LOCALAPPDATA%\\MayurizSocial\\carousel_state.json; slides: carousels\\<date>-<style>\\
"""
from __future__ import annotations

import datetime as dt
import json
import sys
import time
import urllib.error
import urllib.parse
from io import BytesIO
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageOps

sys.path.insert(0, str(Path(__file__).resolve().parent))
import social_daily as s  # noqa: E402

W, H = 1080, 1350
REPO = s.HERE.parent
STATE = s.STATE_DIR / "carousel_state.json"
FOCUS_OVERRIDES = s.HERE / "video_focus.json"
STYLES = ["pick", "closeup", "gift"]
INK, RED, CREAM, GREY = s.INK, s.ACCENT, s.CREAM, s.GREY
WHITE = (255, 255, 255)
KEYCAP = "️⃣"

# One line per kind of friend, by product type (gift style).
PERSONAS = {
    "Scrunchies": "For the one with a scrunchie on their wrist, always",
    "Bows": "For the friend who never skips the finishing touch",
    "Claw Clips": "For the friend whose hair is always up",
    "Hair Clips": "For the one who loves a little detail",
    "Hair Pins": "For the bride-to-be and her squad",
    "Hair Bands": "For the friend with the best hair days",
    "Roses": "For the one who'd never buy flowers for themselves",
    "Flowers": "For the friend who loves flowers that last",
    "Garlands": "For the one who decorates for every festival",
    "Keychains": "For the one who loses their keys daily",
    "Charms": "For the friend whose bag says it all",
    "Hearts": "For the one who deserves a little love note",
    "Bookmarks": "For the bookworm who dog-ears every page",
    "Coasters": "For the chai lover with a 4 pm ritual",
    "Bangles": "For the friend who stacks bangles high",
    "Bags": "For the one who never leaves home without the essentials",
}


# ---------------------------------------------------------------- drawing helpers
def font(name: str, size: int, weight: str = "Bold"):
    return s.font(name, size, weight)


def photo_of(p: dict, cache: dict) -> Image.Image:
    if p["id"] not in cache:
        raw, _ = s.http(s.SITE + p["image"])
        cache[p["id"]] = Image.open(BytesIO(raw)).convert("RGB")
    return cache[p["id"]]


def backdrop(photo: Image.Image, tint=CREAM, amount=0.45) -> Image.Image:
    bg = ImageOps.fit(photo, (W // 4, H // 4), Image.LANCZOS).filter(ImageFilter.GaussianBlur(10))
    bg = bg.resize((W, H), Image.LANCZOS)
    return Image.blend(bg, Image.new("RGB", (W, H), tint), amount)


def cream() -> Image.Image:
    """Warm cream with a soft centre glow (the CTA template's background)."""
    small = Image.new("RGB", (54, 68), CREAM)
    d = ImageDraw.Draw(small)
    for r in range(40, 0, -1):
        t = r / 40
        c = tuple(round(a * (1 - t) + b * t) for a, b in zip((255, 250, 246), CREAM))
        d.ellipse((27 - r, 27 - r, 27 + r, 27 + r), fill=c)
    return small.resize((W, H), Image.BICUBIC)


def rounded(im: Image.Image, radius: int) -> Image.Image:
    mask = Image.new("L", im.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, im.width - 1, im.height - 1), radius=radius, fill=255)
    out = im.convert("RGBA")
    out.putalpha(mask)
    return out


def paste_card(canvas: Image.Image, card: Image.Image, xy: tuple[int, int], shadow: int = 28) -> None:
    """Photo card with a soft drop shadow (follows the card's own shape)."""
    x, y = xy
    pad = shadow * 2
    sh = Image.new("RGBA", (card.width + pad * 2, card.height + pad * 2), (0, 0, 0, 0))
    alpha = card.getchannel("A").point(lambda a: a * 70 // 255)
    sh.paste(Image.new("RGBA", card.size, (60, 30, 20, 255)), (pad, pad + 14), alpha)
    sh = sh.filter(ImageFilter.GaussianBlur(shadow))
    canvas.paste(sh, (x - pad, y - pad), sh)
    canvas.paste(card, (x, y), card)


def fit_photo(photo: Image.Image, box: tuple[int, int]) -> Image.Image:
    """The whole photo inside `box` (its own lettering never cut), as a rounded card."""
    im = photo.copy()
    im.thumbnail(box, Image.LANCZOS)
    return rounded(im, 34)


def fill_photo(photo: Image.Image, box: tuple[int, int], focus=(0.5, 0.5)) -> Image.Image:
    return rounded(ImageOps.fit(photo, box, Image.LANCZOS, centering=focus), 34)


def badge(d: ImageDraw.ImageDraw, cx: int, cy: int, n: int, r: int = 62) -> None:
    d.ellipse((cx - r - 6, cy - r - 6, cx + r + 6, cy + r + 6), fill=WHITE)
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=RED)
    d.text((cx, cy + 2), str(n), font=font("Inter.ttf", round(r * 1.2), "Bold"), fill=WHITE, anchor="mm")


def pill(d: ImageDraw.ImageDraw, cx: int, cy: int, text: str, size: int = 34, bg=RED, fg=WHITE) -> None:
    f = font("Inter.ttf", size, "Bold")
    tw = f.getlength(text)
    h = size * 1.9
    d.rounded_rectangle((cx - tw / 2 - size, cy - h / 2, cx + tw / 2 + size, cy + h / 2), radius=h / 2, fill=bg)
    d.text((cx, cy), text, font=f, fill=fg, anchor="mm")


def wrap(text: str, f, max_w: int) -> list[str]:
    lines, cur = [], ""
    for w in text.split():
        t = (cur + " " + w).strip()
        if f.getlength(t) <= max_w or not cur:
            cur = t
        else:
            lines.append(cur)
            cur = w
    return lines + ([cur] if cur else [])


def headline(d: ImageDraw.ImageDraw, text: str, cy: int, size: int = 104, fill=INK, max_w: int = W - 140) -> int:
    """Centred Caveat headline, wrapped to at most 2 lines; returns the y below it."""
    f = font("Caveat.ttf", size, "Bold")
    lines = wrap(text, f, max_w)
    while len(lines) > 2 and size > 60:
        size -= 8
        f = font("Caveat.ttf", size, "Bold")
        lines = wrap(text, f, max_w)
    lh = round(size * 1.02)
    y = cy - lh * (len(lines) - 1) / 2
    for line in lines:
        d.text((W / 2, y), line, font=f, fill=fill, anchor="mm")
        y += lh
    return round(y - lh / 2)


def swipe_hint(d: ImageDraw.ImageDraw, text: str = "Swipe", y: int = H - 60) -> None:
    f = font("Inter.ttf", 30, "SemiBold")
    tw = f.getlength(text) if text else 0
    x = W - 70 - tw - 52
    if text:
        d.text((x, y), text, font=f, fill=INK, anchor="lm")
    ax = x + tw + 14
    d.line((ax, y, ax + 34, y), fill=RED, width=5)
    d.polygon([(ax + 44, y), (ax + 28, y - 12), (ax + 28, y + 12)], fill=RED)


def mark(canvas: Image.Image, y: int = 46) -> None:
    """Small Mayuri'z logo, top centre."""
    logo = Image.open(REPO / "media" / "brand" / "logo-short-400w.png").convert("RGBA")
    logo.thumbnail((220, 96), Image.LANCZOS)
    canvas.paste(logo, ((W - logo.width) // 2, y), logo)


def focus_points(p: dict, photo: Image.Image) -> list[tuple[float, float]]:
    """Where the crochet is (most saturated, away from edges where lettering lives).
    Most photos are finished posters (title on top, "Shop Now" + website at the
    bottom), so only the middle band is searched. tools/video_focus.json overrides."""
    over = json.loads(FOCUS_OVERRIDES.read_text(encoding="utf-8")) if FOCUS_OVERRIDES.exists() else {}
    if over.get(p["id"]):
        return [(f["x"], f["y"]) for f in over[p["id"]]][:2]
    sw, sh = 48, max(8, round(48 * photo.height / photo.width))
    hsv = photo.resize((sw, sh)).convert("HSV").load()
    weight = [[0.0] * sw for _ in range(sh)]
    for y in range(int(sh * 0.3), int(sh * 0.76)):
        for x in range(int(sw * 0.15), int(sw * 0.85)):
            _, sat, val = hsv[x, y]
            weight[y][x] = (sat / 255) ** 2 * min(1, val / 255 * 1.4)
    pts = []
    for _ in range(2):
        best, by, bx = -1.0, sh // 2, sw // 2
        for y in range(2, sh - 2):
            for x in range(2, sw - 2):
                v = sum(weight[yy][xx] for yy in range(y - 2, y + 3) for xx in range(x - 2, x + 3))
                if v > best:
                    best, by, bx = v, y, x
        pts.append((round(bx / sw, 3), round(by / sh, 3)))
        for y in range(sh):
            for x in range(sw):
                if ((y - by) / sh) ** 2 + ((x - bx) / sw) ** 2 < 0.22 ** 2:
                    weight[y][x] = 0
    return pts


def closeup(photo: Image.Image, focus: tuple[float, float], zoom: float = 2.0) -> Image.Image:
    """Full-bleed crop around a focus point (a crop, never an edit)."""
    cw = photo.width / zoom
    ch = cw * H / W
    if ch > photo.height:
        ch = photo.height
        cw = ch * W / H
    x = min(max(0, focus[0] * photo.width - cw / 2), photo.width - cw)
    y = min(max(0, focus[1] * photo.height - ch / 2), photo.height - ch)
    return photo.crop((round(x), round(y), round(x + cw), round(y + ch))).resize((W, H), Image.LANCZOS)


def cta_slide(lines: list[str], sub: str) -> Image.Image:
    c = cream()
    mark(c, 220)
    d = ImageDraw.Draw(c)
    y = headline(d, lines[0], 540, 118)
    if len(lines) > 1:
        f = font("Inter.ttf", 40, "SemiBold")
        for line in wrap(lines[1], f, W - 200):
            d.text((W / 2, y + 50), line, font=f, fill=INK, anchor="mm")
            y += 56
    pill(d, W // 2, y + 150, s.SITE.split("//")[1].rstrip("/"), 44)
    d.text((W / 2, y + 270), sub, font=font("Inter.ttf", 32, "Medium"), fill=GREY, anchor="mm")
    d.text((W / 2, y + 326), s.EMAIL, font=font("Inter.ttf", 36, "Bold"), fill=RED, anchor="mm")
    return c


# ---------------------------------------------------------------- the three styles
def style_pick(items: list[dict], cache: dict) -> tuple[list[Image.Image], list[str]]:
    slides, alts = [], []
    c = cream()
    mark(c)
    d = ImageDraw.Draw(c)
    headline(d, "Which one's your vibe?", 235, 112)
    tile = 400
    for i, p in enumerate(items):
        ph = photo_of(p, cache)
        x = 110 + (i % 2) * (tile + 60)
        y = 330 + (i // 2) * (tile + 50)
        paste_card(c, fill_photo(ph, (tile, tile), focus_points(p, ph)[0]), (x, y), 18)
        badge(d, x + 54, y + 54, i + 1, 42)
    d.text((W / 2, H - 105), "Swipe, then comment your number", font=font("Inter.ttf", 36, "SemiBold"),
           fill=INK, anchor="mm")
    swipe_hint(d, "")
    slides.append(c)
    alts.append("Which one's your vibe? Four handmade crochet pieces, numbered 1 to 4: " +
                ", ".join(f"{i + 1} {p['name']}" for i, p in enumerate(items)) + ".")
    for i, p in enumerate(items):
        ph = photo_of(p, cache)
        c = backdrop(ph)
        card = fit_photo(ph, (920, 1000))
        cx, cy = (W - card.width) // 2, 80 + (1000 - card.height) // 2
        paste_card(c, card, (cx, cy))
        d = ImageDraw.Draw(c)
        badge(d, cx + 30, cy + 30, i + 1, 70)
        ny = headline(d, p["name"], 1170, 84)
        pill(d, W // 2, min(ny + 60, H - 60), p["tag"], 28, WHITE, RED)
        if i < len(items) - 1:
            swipe_hint(d, "", H - 60)
        slides.append(c)
        alts.append(f"Number {i + 1}: {p['name']}. {p['desc']}")
    slides.append(cta_slide(["Comment 1, 2, 3 or 4", "and we'll DM you the order link"],
                            "Handmade by Mayuri, made to order in India"))
    alts.append("Comment your number and we'll DM you the order link. mayurisyarntales.online, hello@mayurisyarntales.online")
    return slides, alts


def style_closeup(p: dict, cache: dict) -> tuple[list[Image.Image], list[str]]:
    ph = photo_of(p, cache)
    pts = focus_points(p, ph)
    slides, alts = [], []
    c = backdrop(ph)
    card = fit_photo(ph, (900, 960))
    paste_card(c, card, ((W - card.width) // 2, 70 + (960 - card.height) // 2))
    d = ImageDraw.Draw(c)
    headline(d, p["name"], 1140, 92)
    swipe_hint(d, "Swipe for the close-up", H - 70)
    slides.append(c)
    alts.append(f"{p['name']}: {p['desc']}")
    for i, (line, sub) in enumerate([("Every stitch by hand", "Look closer"), ("Made to order", "Just for you")]):
        c = closeup(ph, pts[min(i, len(pts) - 1)], 1.7 if i == 0 else 1.35)
        d = ImageDraw.Draw(c, "RGBA")
        # solid strip: covers the poster's own "Shop Now"/website lettering at the bottom
        for k in range(40):
            d.line((0, H - 300 + k, W, H - 300 + k), fill=(249, 236, 228, round(250 * k / 40)))
        d.rectangle((0, H - 260, W, H), fill=(249, 236, 228, 250))
        d.text((W / 2, H - 172), line, font=font("Caveat.ttf", 80, "Bold"), fill=INK, anchor="mm")
        d.text((W / 2, H - 96), sub, font=font("Inter.ttf", 32, "SemiBold"), fill=RED, anchor="mm")
        slides.append(c)
        alts.append(f"Close-up of the {p['name']}: {line.lower()}.")
    c = cream()
    mark(c)
    d = ImageDraw.Draw(c)
    paste_card(c, fill_photo(ph, (300, 300), pts[0]), ((W - 300) // 2, 190), 16)
    y = headline(d, p["name"], 600, 92)
    f = font("Inter.ttf", 40, "Medium")
    for line in wrap(p["desc"], f, W - 200)[:6]:
        d.text((W / 2, y + 50), line, font=f, fill=INK, anchor="mm")
        y += 58
    for k, line in enumerate(["Crocheted by hand by Mayuri", "Made to order in India", "No two exactly alike"]):
        d.text((W / 2, y + 150 + k * 62), line, font=font("Inter.ttf", 34, "SemiBold"), fill=RED, anchor="mm")
    slides.append(c)
    alts.append(f"About the {p['name']}: {p['desc']} Crocheted by hand by Mayuri, made to order in India.")
    slides.append(cta_slide(["Want this one?", "Comment LINK and we'll DM you the order link"],
                            "Save this post for later"))
    alts.append("Comment LINK and we'll DM you the order link. mayurisyarntales.online, hello@mayurisyarntales.online")
    return slides, alts


def style_gift(items: list[dict], cache: dict) -> tuple[list[Image.Image], list[str]]:
    slides, alts = [], []
    c = cream()
    mark(c)
    d = ImageDraw.Draw(c)
    headline(d, "A gift for every kind of friend", 270, 112)
    for k, (i, ang, x) in enumerate([(1, 8, 570), (2, -8, 110), (0, 0, 340)]):   # middle card on top
        p = items[i]
        ph = photo_of(p, cache)
        card = fill_photo(ph, (400, 500), focus_points(p, ph)[0]).rotate(ang, Image.BICUBIC, expand=True)
        paste_card(c, card, (x, 480 + (0 if k == 2 else 50)), 18)
    d.text((W / 2, H - 120), "Swipe and tag the friend you'd gift", font=font("Inter.ttf", 36, "SemiBold"),
           fill=INK, anchor="mm")
    slides.append(c)
    alts.append("A gift for every kind of friend: handmade crochet gift guide, " + ", ".join(p["name"] for p in items) + ".")
    for i, p in enumerate(items):
        ph = photo_of(p, cache)
        c = backdrop(ph, CREAM, 0.6)
        d = ImageDraw.Draw(c)
        line = PERSONAS.get(p["tag"], "For the one who loves something handmade")
        headline(d, line, 165, 82)
        card = fit_photo(ph, (860, 860))
        cx, cy = (W - card.width) // 2, 310 + (860 - card.height) // 2
        paste_card(c, card, (cx, cy))
        badge(d, cx + 26, cy + 26, i + 1, 54)
        d.text((W / 2, 1255), p["name"], font=s.fit_text(p["name"], "Inter.ttf", "Bold", 46, W - 160),
               fill=INK, anchor="mm")
        slides.append(c)
        alts.append(f"{line}: {p['name']}. {p['desc']}")
    slides.append(cta_slide(["Tag the friend you'd gift", "Comment a number and we'll DM you the order link"],
                            "Handmade by Mayuri, made to order in India"))
    alts.append("Tag the friend you'd gift and comment a number for the order link. mayurisyarntales.online")
    return slides, alts


# ---------------------------------------------------------------- picking + captions
def eligible(items: list[dict]) -> list[dict]:
    return [p for p in items if not p["name"].lower().startswith("new piece") and "-NEW-" not in p["sku"]]


def least_used(items: list[dict], state: dict) -> list[dict]:
    """Never-carouselled first (newest first), then the ones shown longest ago."""
    used = state.get("used", {})
    return sorted(items, key=lambda p: (p["id"] in used, used.get(p["id"], "")))


def spread(pool: list[dict], n: int) -> list[dict]:
    """n pieces, one per category where possible."""
    out, tags = [], set()
    for p in pool:
        if p["tag"] not in tags:
            out.append(p)
            tags.add(p["tag"])
        if len(out) == n:
            return out
    return (out + [p for p in pool if p not in out])[:n]


def numbered(items: list[dict]) -> str:
    return "\n".join(f"{i + 1}{KEYCAP} {p['name']}" for i, p in enumerate(items))


def hashtags(extra: str) -> str:
    return f"#crochet #handmadeinindia #mayuriz {extra}"   # brand sheet: max 5


def captions(style: str, items: list[dict]) -> tuple[str, str]:
    site, mail = s.SITE.split("//")[1].rstrip("/"), s.EMAIL
    links = "\n".join(f"{i + 1}. {p['name']}: {s.SITE}?order={p['id']}#order" for i, p in enumerate(items))
    if style == "pick":
        ig = (f"Which one's your vibe? 1, 2, 3 or 4? 👇\n\n{numbered(items)}\n\n"
              f"💬 Comment your number and we'll DM you the order link.\n"
              f"🔖 Save this for later, and send it to the friend who'd pick the same one.\n\n"
              f"All crocheted by hand by Mayuri, made to order in India.\n{site}\n📩 {mail}\n\n"
              + hashtags("#giftideas #hairaccessories"))
        fb = (f"Which one's your vibe? 1, 2, 3 or 4? 👇\n\n{numbered(items)}\n\n"
              f"Tell us your number in the comments!\n\nOrder links:\n{links}\n\n"
              f"Crocheted by hand by Mayuri, made to order in India.\n📩 {mail}")
    elif style == "closeup":
        p = items[0]
        tag = s.TAG_HASHTAGS.get(p["tag"], "#crochetlove #giftideas")
        # The name must open the caption: tools/comment_replies.py uses it to DM the right link.
        ig = (f"{p['name']} 🧶 swipe for the close-up 🔍\n\n{p['desc'].strip()}\n\n"
              f"Every stitch is done by hand by Mayuri, and every piece is made to order, so no two are exactly alike.\n\n"
              f"💬 Comment LINK and we'll DM you the order link.\n🔖 Save it for later.\n\n"
              f"{site}\n📩 {mail}\n\n" + hashtags(tag))
        fb = (f"{p['name']} 🧶 swipe for the close-up 🔍\n\n{p['desc'].strip()}\n\n"
              f"Crocheted by hand by Mayuri, made to order in India.\n"
              f"Order this piece: {s.SITE}?order={p['id']}#order\n📩 {mail}")
    else:
        ig = (f"A gift for every kind of friend 🎁🧶\n\n{numbered(items)}\n\n"
              f"👯 Tag the friend you'd gift (or the one who'd gift you!).\n"
              f"💬 Comment a number and we'll DM you the order link.\n\n"
              f"Each piece is crocheted by hand by Mayuri and made to order in India.\n{site}\n📩 {mail}\n\n"
              + hashtags("#handmadegifts #giftideas"))
        fb = (f"A gift for every kind of friend 🎁🧶\n\n{numbered(items)}\n\n"
              f"Tag the friend you'd gift!\n\nOrder links:\n{links}\n\n"
              f"Crocheted by hand by Mayuri, made to order in India.\n📩 {mail}")
    return ig, fb


def build(style: str, all_items: list[dict], state: dict, cache: dict):
    pool = least_used(eligible(all_items), state)
    if style == "pick":
        items = spread(pool, 4)
        slides, alts = style_pick(items, cache)
    elif style == "closeup":
        items = [pool[0]]
        slides, alts = style_closeup(items[0], cache)
    else:
        items = spread([p for p in pool if p["tag"] in PERSONAS] or pool, 5)
        slides, alts = style_gift(items, cache)
    return items, slides, alts


# ---------------------------------------------------------------- posting
def post_instagram_carousel(ig_id: str, token: str, urls: list[str], caption: str) -> str:
    def call(path, params):
        for attempt in (1, 2):
            try:
                raw, _ = s.post_json(s.GRAPH + path, {**params, "access_token": token})
                return json.loads(raw)
            except urllib.error.HTTPError as e:
                reason = e.read().decode("utf-8", "replace")[:300]
                if attempt == 2:
                    raise RuntimeError(f"HTTP {e.code}: {reason}") from None
                s.log(f"Instagram {path.rsplit('/', 1)[-1]}: HTTP {e.code}, retrying in 30 s ({reason})")
                time.sleep(30)

    def wait(cid):
        for _ in range(40):
            raw, _ = s.http(f"{s.GRAPH}{cid}?fields=status_code&access_token={urllib.parse.quote(token)}")
            st = json.loads(raw).get("status_code")
            if st == "FINISHED":
                return
            if st == "ERROR":
                raise RuntimeError(f"Instagram could not process {cid}")
            time.sleep(3)
        raise RuntimeError(f"Instagram still processing {cid}")

    children = []
    for u in urls:
        cid = call(f"{ig_id}/media", {"image_url": u, "is_carousel_item": True})["id"]
        wait(cid)
        children.append(cid)
    parent = s.with_collab(lambda q: call(f"{ig_id}/media", q),
                          {"media_type": "CAROUSEL", "children": ",".join(children), "caption": caption})["id"]
    wait(parent)
    pub = call(f"{ig_id}/media_publish", {"creation_id": parent})["id"]
    raw, _ = s.http(f"{s.GRAPH}{pub}?fields=permalink&access_token={urllib.parse.quote(token)}")
    return json.loads(raw).get("permalink", pub)


def facebook_request(media_ids: list[str], text: str, alts: list[str]) -> dict:
    return {"content": [{"text": text, "media": [{"type": "MEDIA_LIBRARY", "mediaId": m, "altText": a[:900]}
                                                 for m, a in zip(media_ids, alts)]}],
            "schedule": {"type": "PUBLISH_NOW"},
            "socialAccounts": [{"platform": "FACEBOOK", "socialAccountId": s.FB_ACCOUNT, "postType": "IMAGE"}]}


def post_facebook_album(woop: s.Woop, media_ids: list[str], text: str, alts: list[str]) -> str:
    req = facebook_request(media_ids, text, alts)
    v = woop.tool("posts_validate_simple", {"requestJson": json.dumps(req)})
    if isinstance(v, dict) and not v.get("isValid", True):
        raise RuntimeError(f"WoopSocial rejected the post: {v.get('errors')}")
    p = woop.tool("posts_create_simple", {"requestJson": json.dumps(req)})
    for _ in range(36):
        time.sleep(5)
        g = woop.tool("posts_get", {"postId": p["id"]})
        st = [a.get("deliveryStatus") for a in g.get("socialAccountPosts", [])]
        if st and all(x in ("PUBLISHED", "FAILED") for x in st):
            if "FAILED" in st:
                raise RuntimeError(f"Facebook delivery failed: {json.dumps(g.get('socialAccountPosts'))[:400]}")
            return p["id"]
    raise RuntimeError("Facebook delivery still pending after 3 minutes")


def jpeg(im: Image.Image) -> bytes:
    out = BytesIO()
    im.convert("RGB").save(out, "JPEG", quality=90)
    return out.getvalue()


# ---------------------------------------------------------------- main
def main(argv: list[str] | None = None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    dry = "--dry-run" in argv
    force = argv[argv.index("--style") + 1] if "--style" in argv else None
    state = json.loads(STATE.read_text(encoding="utf-8")) if STATE.exists() else {"n": 0, "used": {}}
    style = force or STYLES[state["n"] % len(STYLES)]
    today = dt.datetime.now(s.IST).date().isoformat()

    cache: dict = {}
    items, slides, alts = build(style, s.products(), state, cache)
    ig_text, fb_text = captions(style, items)
    out = s.STATE_DIR / "carousels" / f"{today}-{style}"
    out.mkdir(parents=True, exist_ok=True)
    data = [jpeg(im) for im in slides]
    for i, b in enumerate(data, 1):
        (out / f"{i:02d}.jpg").write_bytes(b)
    (out / "instagram.txt").write_text(ig_text, encoding="utf-8")
    (out / "facebook.txt").write_text(fb_text, encoding="utf-8")
    s.log(f"carousel {style}: {len(slides)} slides, {', '.join(p['name'] for p in items)} -> {out}")
    if dry:
        print("\n--- Instagram caption ---\n" + ig_text + "\n\n--- Facebook caption ---\n" + fb_text)
        return 0

    meta, woop_env = s.env_file("meta.env"), s.env_file("woopsocial.env")
    woop = s.Woop(woop_env["WOOPSOCIAL_API_KEY"])
    media_ids = [woop.upload(b) for b in data]
    urls = [f"https://cdn.woopsocial.com/IMAGE/{m}/original" for m in media_ids]
    result, errors = {"at": dt.datetime.now(s.IST).isoformat(timespec="seconds"), "style": style}, []
    try:
        result["ig"] = post_instagram_carousel(meta["META_IG_ID"], meta["META_IG_TOKEN"], urls, ig_text)
    except Exception as e:
        errors.append(f"Instagram: {e}")
    try:
        result["fb"] = post_facebook_album(woop, media_ids, fb_text, alts)
    except Exception as e:
        errors.append(f"Facebook: {e}")

    if "ig" in result or "fb" in result:
        state["n"] += 1
        for p in items:
            state["used"][p["id"]] = today
        state.setdefault("history", []).append({**result, "items": [p["id"] for p in items]})
        state["history"] = state["history"][-60:]
    STATE.write_text(json.dumps(state, indent=1), encoding="utf-8")

    done = " + ".join(n for n, k in (("Instagram", "ig"), ("Facebook", "fb")) if k in result)
    label = {"pick": "Which one's your vibe?", "closeup": f"Close-up: {items[0]['name']}",
             "gift": "Gift for every kind of friend"}[style]
    lines = [f"🎠 <b>Carousel:</b> {s.esc(label)} ({len(slides)} slides)"]
    if done:
        lines.append(f"{done} ✅")
    if "ig" in result:
        lines.append(result["ig"])
    lines += [f"⚠️ {s.esc(e)[:300]}" for e in errors]
    s.telegram("\n".join(lines))
    s.log(f"carousel {style}: {done or 'nothing posted'}" + (f" | {'; '.join(errors)}" if errors else ""))
    return 0 if not errors else 1


if __name__ == "__main__":
    sys.exit(main())
