"""Mayuri'z "how to make" posts: step-by-step swipe carousel + free printable PDF.

  py tools/tutorial.py                         # post the next tutorial not yet posted
  py tools/tutorial.py ruffle-scrunchie        # post this one (again)
  py tools/tutorial.py ruffle-scrunchie --dry-run   # slides + PDF only, post nothing
  py tools/tutorial.py --pdf                   # rebuild every PDF in media/patterns/

Tutorials get saved and shared far more than product posts: that is what shows
the account to new people. Each one is:
- a carousel (Instagram + Facebook): cover, what you need, stitch key, one
  drawn slide per step (tools/tutorial_figures.py), tips, and a last slide:
  comment PDF for the pattern, or LINK to buy the piece;
- a printable A4 PDF in media/patterns/<slug>.pdf (committed, so it is served
  by the website). The caption carries its link, and tools/comment_replies.py
  DMs it to anyone who comments "PDF" or "pattern".

To add a tutorial, add an entry to TUTORIALS (use real, tested steps from
Mayuri; US crochet terms) with a drawing for each step, run with --pdf, commit the PDF, then post it.
Thursdays 16:00 post the next unposted one (tools/install-tutorials.ps1).
State: %LOCALAPPDATA%\\MayurizSocial\\tutorial_state.json
"""
from __future__ import annotations

import datetime as dt
import json
import sys
from pathlib import Path

from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
import social_daily as s  # noqa: E402
import carousel as c  # noqa: E402
import tutorial_figures as figs  # noqa: E402

W, H = c.W, c.H
PDF_DIR = c.REPO / "media" / "patterns"
STATE = s.STATE_DIR / "tutorial_state.json"
SITE_HOST = s.SITE.split("//")[1].rstrip("/")

TUTORIALS = {
    "ruffle-scrunchie": {
        "title": "How to crochet a ruffle scrunchie",
        "short": "Ruffle Scrunchie",
        "level": "Beginner · about 1 hour",
        "photo": "black-red-ruffle-scrunchie",
        "need": ["1 hair elastic (hair tie), about 5 cm across",
                 "About 30 g DK or light worsted yarn (cotton or acrylic)",
                 "A second colour for the edge (optional)",
                 "4 mm crochet hook",
                 "Scissors and a yarn needle"],
        "steps": [
            ("Start with a slip knot", "Make a slip knot and put it on your hook. Leave a 10 cm tail.", "slip_knot"),
            ("Cover the hair elastic",
             "Put the hook through the elastic, yarn over, pull up a loop, yarn over and pull through "
             "both loops: that's 1 sc. Keep working sc around the elastic, pushing the stitches together, "
             "until it is fully covered (about 80 to 100 sc). Sl st into the first sc to join.", "cover_elastic"),
            ("Make the ruffle",
             "Ch 3 (counts as the first dc) and work 2 more dc in the same stitch. Now work 3 dc in "
             "every sc around. Sl st into the top of the ch-3. The ruffle twists and curls: that's right!", "ruffle"),
            ("Add a contrast edge (optional)",
             "Fasten off the first colour. Join the second colour with a sl st in any stitch, ch 1, "
             "then sc in each stitch around. Sl st into the first sc. This gives the two-colour look.", "contrast_edge"),
            ("Finish",
             "Cut the yarn leaving a 10 cm tail and pull it through the loop on your hook. Weave in "
             "both tails with the yarn needle. Fluff up the ruffles and it's ready to wear!", "weave_in"),
        ],
        "tips": ["Want it fuller? Work 4 dc in each stitch in step 3.",
                 "Keep your tension relaxed so the ruffle stays soft.",
                 "Don't pack the stitches too tightly on the elastic, or it won't stretch.",
                 "Cotton gives crisp ruffles; acrylic is softer and stretchier."],
        "tags": "#crochet #crochetpattern #crochetscrunchie #crochetforbeginners #handmadeinindia",
    },
    "beginner-stitches": {
        "title": "5 crochet stitches every beginner needs",
        "short": "Crochet Basics",
        "level": "Absolute beginner · 20 minutes of practice",
        "photo": "marigold-ruffle-scrunchie",
        "need": ["A 4 to 5 mm crochet hook",
                 "Smooth, light-coloured yarn (your stitches are easier to see)",
                 "Scissors"],
        "steps": [
            ("Slip knot",
             "Make a loop with the yarn, pull the working yarn through it to form a second loop, put that "
             "loop on your hook and pull gently to tighten. Every project starts here.", "slip_knot"),
            ("Chain (ch)",
             "Yarn over and pull it through the loop on your hook. That's 1 chain. Repeat to make a "
             "row of chains; this is the base most patterns begin with.", "chain"),
            ("Slip stitch (sl st)",
             "Put the hook into the stitch, yarn over, and pull through the stitch AND the loop on your "
             "hook in one go. It's used to join rounds and to move along without adding height.", "slip_stitch"),
            ("Single crochet (sc)",
             "Put the hook into the stitch, yarn over, pull up a loop (2 loops on hook). Yarn over and "
             "pull through both loops. A short, firm stitch.", "single_crochet"),
            ("Double crochet (dc)",
             "Yarn over, put the hook into the stitch, yarn over, pull up a loop (3 loops on hook). "
             "Yarn over, pull through 2 loops. Yarn over, pull through the last 2 loops. A tall stitch.", "double_crochet"),
        ],
        "tips": ["Practise each stitch on a row of 15 chains before moving on.",
                 "Hold the yarn loosely: tight tension is the most common beginner struggle.",
                 "UK patterns use other names: US sc = UK dc, and US dc = UK tr.",
                 "Next step: our ruffle scrunchie pattern uses just these stitches!"],
        "tags": "#crochet #crochetforbeginners #learntocrochet #crochettutorial #handmadeinindia",
    },
}
KEY = [("ch", "chain"), ("sl st", "slip stitch"), ("sc", "single crochet"),
       ("dc", "double crochet"), ("st", "stitch"), ("yo", "yarn over")]


def pdf_url(slug: str) -> str:
    return f"{s.SITE}media/patterns/{slug}.pdf"


def order_url(t: dict) -> str:
    """Order link for the piece in the photo: for people who'd rather buy it."""
    return f"{s.SITE}?order={t['photo']}#order"


# ---------------------------------------------------------------- carousel slides
def text_block(d: ImageDraw.ImageDraw, text: str, y: int, size: int = 44, fill=c.INK,
               weight: str = "Medium", max_w: int = W - 200, x: int | None = None) -> int:
    f = c.font("Inter.ttf", size, weight)
    for line in c.wrap(text, f, max_w):
        if x is None:
            d.text((W / 2, y), line, font=f, fill=fill, anchor="mm")
        else:
            d.text((x, y), line, font=f, fill=fill, anchor="lm")
        y += round(size * 1.42)
    return y


def slides_for(t: dict, photo: Image.Image) -> tuple[list[Image.Image], list[str]]:
    slides, alts = [], []
    n = len(t["steps"])

    # 1. cover: the finished piece + the promise
    im = c.backdrop(photo)
    card = c.fit_photo(photo, (860, 820))
    c.paste_card(im, card, ((W - card.width) // 2, 70 + (820 - card.height) // 2))
    d = ImageDraw.Draw(im, "RGBA")
    d.rectangle((0, 930, W, H), fill=(249, 236, 228, 238))
    y = c.headline(d, t["title"], 1040, 92)
    c.pill(d, W // 2, y + 70, f"Free pattern · {t['level']}", 30)
    c.swipe_hint(d, "Save & swipe", H - 52)
    slides.append(im)
    alts.append(f"{t['title']}: a free step-by-step crochet pattern from Mayuri's Yarn Tales ({t['level']}).")

    # 2. what you need
    im = c.cream()
    c.mark(im)
    d = ImageDraw.Draw(im)
    y = c.headline(d, "What you need", 250, 104) + 90
    for item in t["need"]:
        d.ellipse((120, y - 9, 138, y + 9), fill=c.RED)
        y = text_block(d, item, y, 42, max_w=W - 280, x=170) + 34
    c.swipe_hint(d, "")
    slides.append(im)
    alts.append("What you need: " + "; ".join(t["need"]) + ".")

    # 3. stitch key
    im = c.cream()
    c.mark(im)
    d = ImageDraw.Draw(im)
    y = c.headline(d, "Stitch key", 250, 104) + 40
    d.text((W / 2, y), "US crochet terms", font=c.font("Inter.ttf", 32, "SemiBold"), fill=c.GREY, anchor="mm")
    y += 110
    for ab, full in KEY:
        d.text((W / 2 - 30, y), ab, font=c.font("Inter.ttf", 52, "Bold"), fill=c.RED, anchor="rm")
        d.text((W / 2 + 10, y), "= " + full, font=c.font("Inter.ttf", 46, "Medium"), fill=c.INK, anchor="lm")
        y += 118
    c.swipe_hint(d, "")
    slides.append(im)
    alts.append("Stitch key, US terms: " + ", ".join(f"{a} = {b}" for a, b in KEY) + ".")

    # 4.. one slide per step
    for i, (head, body, fig) in enumerate(t["steps"], 1):
        im = c.cream()
        c.mark(im)
        d = ImageDraw.Draw(im)
        art = c.rounded(figs.figure(fig, W - 80), 36)
        c.paste_card(im, art, (40, 165))
        d = ImageDraw.Draw(im)
        y = c.headline(d, f"{i}. {head}", 165 + art.height + 85, 78)
        text_block(d, body, y + 45, 38, max_w=W - 130)
        # progress dots
        for k in range(n):
            x = W / 2 + (k - (n - 1) / 2) * 44
            d.ellipse((x - 10, H - 130, x + 10, H - 110), fill=c.RED if k < i else (225, 205, 196))
        d.text((W / 2, H - 70), f"Step {i} of {n}", font=c.font("Inter.ttf", 30, "SemiBold"),
               fill=c.GREY, anchor="mm")
        slides.append(im)
        alts.append(f"Step {i} of {n}, {head}: {body}")

    # tips
    im = c.cream()
    c.mark(im)
    d = ImageDraw.Draw(im)
    y = c.headline(d, "Handy tips", 250, 104) + 90
    for tip in t["tips"]:
        d.text((120, y), "♥", font=c.font("Inter.ttf", 40, "Bold"), fill=c.RED, anchor="lm")
        y = text_block(d, tip, y, 42, max_w=W - 290, x=180) + 40
    slides.append(im)
    alts.append("Handy tips: " + " ".join(t["tips"]))

    # the ask
    im = c.cream()
    c.mark(im, 200)
    d = ImageDraw.Draw(im)
    y = c.headline(d, "Make it yourself", 330, 92)
    c.pill(d, W // 2, y + 45, "Comment PDF", 44)
    text_block(d, "and we'll DM you the free printable pattern", y + 125, 38)
    y += 205
    d.line((W / 2 - 250, y, W / 2 - 50, y), fill=(225, 205, 196), width=4)
    d.line((W / 2 + 50, y, W / 2 + 250, y), fill=(225, 205, 196), width=4)
    d.text((W / 2, y), "or", font=c.font("Caveat.ttf", 60, "Bold"), fill=c.RED, anchor="mm")
    piece = c.fit_photo(photo, (400, 330))
    c.paste_card(im, piece, ((W - piece.width) // 2, y + 55))
    d = ImageDraw.Draw(im)
    y = c.headline(d, "Buy it handmade", y + 55 + 330 + 75, 92)
    c.pill(d, W // 2, y + 45, "Comment LINK", 44)
    text_block(d, "Mayuri will crochet one for you, made to order", y + 125, 38)
    d.text((W / 2, H - 60), "Save this post · Follow @mayurisyarntales", font=c.font("Inter.ttf", 32, "SemiBold"),
           fill=c.GREY, anchor="mm")
    slides.append(im)
    alts.append("Comment PDF and we'll DM you the free printable pattern, or comment LINK to buy one "
                "handmade by Mayuri, made to order. Follow @mayurisyarntales for more.")
    return slides, alts


def captions(slug: str, t: dict) -> tuple[str, str]:
    need = "; ".join(t["need"][:3])
    url = pdf_url(slug)
    ig = (f"{t['title']} 🧶 ({t['level']})\n\n"
          f"Swipe for all {len(t['steps'])} steps and save this for later 🔖\n\n"
          f"You'll need: {need}.\n\n"
          f"📄 Comment PDF and we'll DM you the free printable pattern.\n"
          f"Free PDF: {url.replace('https://', '')}\n\n"
          f"🛍️ Or buy it handmade: comment LINK, or order at {order_url(t).replace('https://', '')}\n\n"
          f"Made one? Tag @mayurisyarntales, we'd love to see it! Follow for more easy patterns.\n\n{t['tags']}")
    fb = (f"{t['title']} 🧶 ({t['level']})\n\n"
          f"A free step-by-step pattern from Mayuri's Yarn Tales. Swipe through the photos for every step.\n\n"
          f"📄 Free printable PDF: {url}\n\n"
          f"🛍️ Or buy it handmade, crocheted by Mayuri to order: {order_url(t)}\n📩 {s.EMAIL}")
    return ig, fb


# ---------------------------------------------------------------- printable PDF (A4, 150 dpi)
PW, PH, M = 1240, 1754, 110


def build_pdf(slug: str, t: dict, photo: Image.Image) -> Path:
    pages: list[Image.Image] = []
    page = d = None
    y = 0

    def new_page():
        nonlocal page, d, y
        page = Image.new("RGB", (PW, PH), (255, 252, 249))
        d = ImageDraw.Draw(page)
        logo = Image.open(c.REPO / "media" / "brand" / "logo-short-400w.png").convert("RGBA")
        logo.thumbnail((200, 90), Image.LANCZOS)
        page.paste(logo, (M, 60), logo)
        d.text((PW - M, 105), "Free pattern · Mayuri's Yarn Tales", font=c.font("Inter.ttf", 24, "SemiBold"),
               fill=c.GREY, anchor="rm")
        d.line((M, 170, PW - M, 170), fill=(235, 215, 206), width=3)
        d.text((PW / 2, PH - 60), f"{SITE_HOST} · {s.EMAIL} · @mayurisyarntales · page {len(pages) + 1}",
               font=c.font("Inter.ttf", 22, "Medium"), fill=c.GREY, anchor="mm")
        pages.append(page)
        y = 220

    def need(h):
        if y + h > PH - 130:
            new_page()

    def para(text, size=30, weight="Medium", fill=c.INK, indent=0, gap=14):
        nonlocal y
        f = c.font("Inter.ttf", size, weight)
        for line in c.wrap(text, f, PW - 2 * M - indent):
            need(size * 1.5)
            d.text((M + indent, y), line, font=f, fill=fill, anchor="la")
            y += round(size * 1.45)
        y += gap

    def heading(text, size=46):
        nonlocal y
        need(size * 3)
        y += 16
        d.text((M, y), text, font=c.font("Inter.ttf", size, "Bold"), fill=c.RED, anchor="la")
        y += round(size * 1.6)

    new_page()
    size = 84
    while c.font("Caveat.ttf", size, "Bold").getlength(t["title"]) > PW - 2 * M:
        size -= 2
    d.text((M, y), t["title"], font=c.font("Caveat.ttf", size, "Bold"), fill=c.INK, anchor="la")
    y += 120
    para(t["level"] + " · US crochet terms", 30, "SemiBold", c.GREY, gap=24)
    ph = c.fit_photo(photo, (PW - 2 * M, 400))
    page.paste(ph, ((PW - ph.width) // 2, y))
    y += ph.height + 40
    heading("What you need")
    for item in t["need"]:
        para("•  " + item, 30, gap=4)
    heading("Stitch key")
    para("  ·  ".join(f"{a} = {b}" for a, b in KEY), 28, gap=4)
    new_page()                                   # drawings start on a fresh page
    heading("Steps")
    for i, (head, body, fig) in enumerate(t["steps"], 1):
        art = figs.figure(fig, 760)
        need(art.height + 260)                   # keep a step and its drawing on one page
        para(f"{i}. {head}", 32, "Bold", gap=2)
        para(body, 30, indent=40, gap=10)
        page.paste(art, ((PW - art.width) // 2, y))
        d.rounded_rectangle(((PW - art.width) // 2, y, (PW + art.width) // 2, y + art.height), radius=20,
                            outline=(235, 215, 206), width=3)
        y += art.height + 34
    heading("Handy tips")
    for tip in t["tips"]:
        para("♥  " + tip, 30, gap=6)
    y += 30
    heading("Or buy it handmade")
    para("No time to make one? Mayuri will crochet it for you, made to order:", 30, gap=2)
    para(order_url(t).replace("https://", ""), 28, "SemiBold", c.RED, gap=20)
    para("Made one? Tag @mayurisyarntales on Instagram, we'd love to see it.", 28, "SemiBold")
    para("Free for personal use. Please don't sell or share this PDF as your own.", 22, "Medium", c.GREY)

    PDF_DIR.mkdir(parents=True, exist_ok=True)
    out = PDF_DIR / f"{slug}.pdf"
    pages[0].save(out, "PDF", resolution=150, save_all=True, append_images=pages[1:],
                  title=t["title"], author="Mayuri's Yarn Tales")
    return out


# ---------------------------------------------------------------- main
def main(argv: list[str]) -> int:
    dry = "--dry-run" in argv
    args = [a for a in argv if not a.startswith("--")]
    state = json.loads(STATE.read_text(encoding="utf-8")) if STATE.exists() else {"posted": {}}
    items = {p["id"]: p for p in s.products()}
    cache: dict = {}

    if "--pdf" in argv:
        for slug, t in TUTORIALS.items():
            print(build_pdf(slug, t, c.photo_of(items[t["photo"]], cache)))
        return 0

    slug = args[0] if args else next((k for k in TUTORIALS if k not in state["posted"]), None)
    if slug is None:
        s.log("tutorial: every tutorial has been posted, nothing to post")
        s.telegram("🧶 <b>Tutorial slot:</b> all tutorials are posted. Send Mayuri's next pattern "
                   "(steps + a photo) so we can add a new one.")
        return 0
    t = TUTORIALS[slug]
    photo = c.photo_of(items[t["photo"]], cache)
    slides, alts = slides_for(t, photo)
    ig_text, fb_text = captions(slug, t)
    pdf = build_pdf(slug, t, photo)
    out = s.STATE_DIR / "tutorials" / slug
    out.mkdir(parents=True, exist_ok=True)
    data = [c.jpeg(im) for im in slides]
    for i, b in enumerate(data, 1):
        (out / f"{i:02d}.jpg").write_bytes(b)
    (out / "instagram.txt").write_text(ig_text, encoding="utf-8")
    (out / "facebook.txt").write_text(fb_text, encoding="utf-8")
    s.log(f"tutorial {slug}: {len(slides)} slides -> {out}; PDF {pdf}")
    if dry:
        return 0

    meta, woop_env = s.env_file("meta.env"), s.env_file("woopsocial.env")
    woop = s.Woop(woop_env["WOOPSOCIAL_API_KEY"])
    media_ids = [woop.upload(b) for b in data]
    urls = [f"https://cdn.woopsocial.com/IMAGE/{m}/original" for m in media_ids]
    result, errors = {"at": dt.datetime.now(s.IST).isoformat(timespec="seconds")}, []
    try:
        result["ig"] = c.post_instagram_carousel(meta["META_IG_ID"], meta["META_IG_TOKEN"], urls, ig_text)
    except Exception as e:
        errors.append(f"Instagram: {e}")
    try:
        result["fb"] = c.post_facebook_album(woop, media_ids, fb_text, alts)
    except Exception as e:
        errors.append(f"Facebook: {e}")
    if "ig" in result or "fb" in result:
        state["posted"][slug] = result
    STATE.write_text(json.dumps(state, indent=1), encoding="utf-8")

    done = " + ".join(n for n, k in (("Instagram", "ig"), ("Facebook", "fb")) if k in result)
    lines = [f"🧶 <b>Tutorial posted:</b> {s.esc(t['title'])} ({len(slides)} slides)"]
    if done:
        lines.append(f"{done} ✅")
    if "ig" in result:
        lines.append(result["ig"])
    lines.append(f"Free PDF: {pdf_url(slug)}")
    lines += [f"⚠️ {s.esc(e)[:300]}" for e in errors]
    s.telegram("\n".join(lines))
    s.log(f"tutorial {slug}: {done or 'NOT posted'}" + (f"; {'; '.join(errors)}" if errors else ""))
    return 0 if done else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
