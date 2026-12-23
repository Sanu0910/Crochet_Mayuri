"""Comment "LINK", get the link: auto-replies on the shop's Instagram posts.

  py tools/comment_replies.py            # check recent posts once, reply where needed
  py tools/comment_replies.py --dry-run  # show what it would do, send nothing

Runs every 10 minutes (tools/install-comment-replies.ps1). The reels and posts
say "Comment LINK and we'll DM you the order link"; this keeps that promise:

1. Looks at comments on the 12 newest Instagram posts/reels.
2. "PDF" or "pattern" on a tutorial post (caption has a
   mayurisyarntales.online/media/patterns/*.pdf link, tools/tutorial.py) gets
   that PDF by DM the same way.
   A comment containing the word "link" (any case, e.g. "Link pls") from
   someone other than the shop gets:
   - a private DM (Instagram "private reply") with the order link for the
     piece in that post (?order=<id>#order), or the shop link if no piece matches;
   - a short public reply under the comment ("Sent you a DM 💌").
   If Instagram refuses the DM (e.g. while the Meta app is unpublished), the
   public reply carries the link itself, and the team is told on Telegram.
3. Each comment is answered once (state: %LOCALAPPDATA%\\MayurizSocial\\comment_state.json).

Keys: META_IG_ID / META_IG_TOKEN (and META_PAGE_ID / META_PAGE_TOKEN for the
DM) in %USERPROFILE%\\.mayuriz\\meta.env. Never commit them.
"""
from __future__ import annotations

import json
import re
import sys
import urllib.error
import urllib.parse
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import social_daily as s  # noqa: E402  (http helpers, env files, products, telegram, log)

STATE = s.STATE_DIR / "comment_state.json"
WANTS_LINK = re.compile(r"\blinks?\b", re.IGNORECASE)
WANTS_PDF = re.compile(r"\b(pdf|patterns?)\b", re.IGNORECASE)
PDF_IN_CAPTION = re.compile(r"(?:https://)?(mayurisyarntales\.online/media/patterns/[\w-]+\.pdf)")
ORDER_IN_CAPTION = re.compile(r"mayurisyarntales\.online/\?order=([\w-]+)")
SHOP_USERNAME = "mayurisyarntales"


def graph_get(path: str, token: str, **params) -> dict:
    q = urllib.parse.urlencode({**params, "access_token": token})
    raw, _ = s.http(f"{s.GRAPH}{path}?{q}")
    return json.loads(raw)


def graph_post(path: str, token: str, body: dict) -> dict:
    try:
        raw, _ = s.post_json(s.GRAPH + path, {**body, "access_token": token})
        return json.loads(raw)
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"HTTP {e.code}: {e.read().decode('utf-8', 'replace')[:300]}") from None


NUMBERED_LINE = re.compile(r"^\s*([1-9])(?:️?⃣|[.):\-])\s*(.+?)\s*$")


def numbered_pieces(caption: str, items: list[dict]) -> dict[int, dict]:
    """{1: piece, 2: piece, ...} from caption lines like "1️⃣ Rose Claw Clip"
    (carousels and pick-one reels list their pieces this way)."""
    out = {}
    for line in (caption or "").splitlines():
        m = NUMBERED_LINE.match(line)
        if not m:
            continue
        name = m.group(2).lower()
        hit = [p for p in items if p["name"] and p["name"].lower() == name] or \
              [p for p in items if p["name"] and p["name"].lower() in name]
        if hit:
            out[int(m.group(1))] = max(hit, key=lambda p: len(p["name"]))
    return out


def wanted_number(text: str) -> int | None:
    """A comment that is just a number ("2", "#3", "no 4", "2️⃣❤️", "1!!") -> that number."""
    t = re.sub(r"[^\w\s]", " ", (text or "").replace("⃣", "")).lower().split()
    t = [w for w in t if w not in ("no", "number", "num", "option", "pick", "please", "pls")]
    return int(t[0]) if len(t) == 1 and re.fullmatch(r"[1-9]", t[0]) else None


def link_for(caption: str, items: list[dict]) -> tuple[str, str | None]:
    """(order link, piece name) for the piece a post is about: an order link in the
    caption, or its name in the first line."""
    m = ORDER_IN_CAPTION.search(caption or "")   # tutorials name their piece by its order link
    for p in items:
        if m and p["id"] == m.group(1):
            return f"{s.SITE}?order={p['id']}#order", p["name"]
    lines = (caption or "").strip().splitlines()
    first = lines[0] if lines else ""
    best = None
    for p in items:
        if p["name"] and p["name"].lower() in first.lower():
            if best is None or len(p["name"]) > len(best["name"]):
                best = p
    if best:
        return f"{s.SITE}?order={best['id']}#order", best["name"]
    return s.SITE, None


def main() -> int:
    dry = "--dry-run" in sys.argv
    meta = s.env_file("meta.env")
    ig_id, ig_tok = meta["META_IG_ID"], meta["META_IG_TOKEN"]
    page_id, page_tok = meta.get("META_PAGE_ID"), meta.get("META_PAGE_TOKEN") or ig_tok
    state = json.loads(STATE.read_text(encoding="utf-8")) if STATE.exists() else {"answered": {}}
    items = s.products()

    media = graph_get(f"{ig_id}/media", ig_tok, fields="id,caption,permalink,comments_count", limit=12).get("data", [])
    notes = []
    for m in media:
        if not m.get("comments_count"):
            continue
        comments = graph_get(f"{m['id']}/comments", ig_tok, fields="id,text,username,timestamp", limit=50).get("data", [])
        for c in comments:
            if c["id"] in state["answered"] or c.get("username") == SHOP_USERNAME:
                continue
            listed = numbered_pieces(m.get("caption", ""), items)
            n = wanted_number(c.get("text") or "")
            pdf = PDF_IN_CAPTION.search(m.get("caption") or "")
            pdf_url = f"https://{pdf.group(1)}" if pdf else None
            if pdf_url and WANTS_PDF.search(c.get("text") or ""):   # tutorial post: "PDF" -> the pattern
                url, piece = pdf_url, None
            elif n in listed:                    # "2" on a carousel / pick-one reel
                p = listed[n]
                url, piece = f"{s.SITE}?order={p['id']}#order", p["name"]
            elif WANTS_LINK.search(c.get("text") or ""):
                url, piece = link_for(m.get("caption", ""), items)
            else:
                continue
            what = f"the {piece}" if piece else "our handmade pieces"
            if url == pdf_url:
                dm = (f"Hi! 🧶 Here's your free printable pattern:\n{url}\n\n"
                      "Happy crocheting! Tag @mayurisyarntales when you make one, we'd love to see it. 💌")
            elif piece is None and listed:       # "LINK" on a numbered post: all its pieces
                dm = ("Hi! 🧶 Here are the links:\n" +
                      "\n".join(f"{k}. {p['name']}: {s.SITE}?order={p['id']}#order" for k, p in sorted(listed.items())) +
                      "\n\nEvery piece is crocheted by hand by Mayuri and made to order. 💌")
            else:
                dm = (f"Hi! 🧶 Here's the link for {what}:\n{url}\n\n"
                      "Every piece is crocheted by hand by Mayuri and made to order. "
                      "Tell us your colour and we'll take it from there. 💌")
            if dry:
                print(f"[dry-run] @{c.get('username')}: {c.get('text')!r} -> DM {url}")
                continue
            how = "dm"
            try:
                # Instagram private reply: one DM to the commenter, tied to the comment.
                graph_post(f"{page_id or 'me'}/messages", page_tok,
                           {"recipient": {"comment_id": c["id"]}, "message": {"text": dm}})
                public = f"@{c.get('username')} Sent you a DM 💌"
            except Exception as exc:
                how = f"public ({exc})"
                public = (f"@{c.get('username')} Here's the free pattern 💌 {url.replace('https://', '')}"
                          if url == pdf_url else
                          f"@{c.get('username')} Here's the link 💌 {url.replace('https://', '')}")
            try:
                graph_post(f"{c['id']}/replies", ig_tok, {"message": public})
            except Exception as exc:
                how += f"; public reply failed ({exc})"
            state["answered"][c["id"]] = {"user": c.get("username"), "post": m.get("permalink"), "how": how[:200]}
            s.log(f"comment LINK from @{c.get('username')} on {m.get('permalink')}: {how[:160]}")
            notes.append(f"@{s.esc(c.get('username') or '?')}: {'DM sent' if how == 'dm' else 'link replied publicly'}"
                         f" ({s.esc(piece or ('free PDF pattern' if url == pdf_url else 'shop link'))})")

    if not dry:
        STATE.parent.mkdir(parents=True, exist_ok=True)
        STATE.write_text(json.dumps(state, indent=1), encoding="utf-8")
    if notes:
        s.telegram("💬 <b>Comment LINK replies</b>\n" + "\n".join(notes[:15]) +
                   ("\n\nSome DMs couldn't be sent automatically: the link went in a public reply. "
                    "You can also DM them yourself." if any("publicly" in n for n in notes) else ""))
    print(f"checked {len(media)} posts, answered {len(notes)} comment(s)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
