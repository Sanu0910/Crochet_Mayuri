"""Weekly Instagram numbers for the team: what brought people in this week.

  py tools/weekly_insights.py            # send the note to the team Telegram group
  py tools/weekly_insights.py --dry-run  # print it only

Runs Sundays 19:00 (tools/install-weekly-insights.ps1). Sends:
- followers now and the change since last week,
- posts this week, split by kind (poster / carousel / reel),
- the top 3 posts by likes + comments (x2) + saves + shares (where readable),
- which kind did best on average.

Reach, saves, shares and follows-per-post need the Meta permission
"instagram_manage_insights". Without it the note uses likes and comments only
and says so. Follower history: %LOCALAPPDATA%\\MayurizSocial\\insights.json
"""
from __future__ import annotations

import datetime as dt
import json
import sys
import urllib.error
import urllib.parse
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import social_daily as s  # noqa: E402

HISTORY = s.STATE_DIR / "insights.json"


def get(path: str, token: str, **q) -> dict:
    raw, _ = s.http(f"{s.GRAPH}{path}?{urllib.parse.urlencode({**q, 'access_token': token})}")
    return json.loads(raw)


def kind(m: dict) -> str:
    if m.get("media_product_type") == "REELS":
        return "reel"
    return "carousel" if m.get("media_type") == "CAROUSEL_ALBUM" else "poster"


def extra_metrics(mid: str, token: str) -> dict | None:
    """reach/saved/shares/follows, or None when the token lacks the insights permission."""
    for metric in ("reach,saved,shares,follows", "reach,saved,shares"):
        try:
            d = get(f"{mid}/insights", token, metric=metric)
            return {x["name"]: (x.get("values") or [{}])[0].get("value", 0) for x in d.get("data", [])}
        except urllib.error.HTTPError:
            continue
    return None


def main() -> int:
    dry = "--dry-run" in sys.argv
    meta = s.env_file("meta.env")
    ig, tok = meta["META_IG_ID"], meta["META_IG_TOKEN"]
    acct = get(ig, tok, fields="followers_count,media_count")
    since = dt.datetime.now(dt.timezone.utc) - dt.timedelta(days=7)
    page = get(f"{ig}/media", tok, limit="50",
               fields="id,caption,media_type,media_product_type,timestamp,permalink,like_count,comments_count")
    media = [m for m in page.get("data", [])
             if dt.datetime.strptime(m["timestamp"], "%Y-%m-%dT%H:%M:%S%z") >= since]

    insights_ok = True
    for m in media:
        x = extra_metrics(m["id"], tok) if insights_ok else None
        if x is None:
            insights_ok, x = False, {}
        m.update(x)
        m["score"] = (m.get("like_count", 0) + 2 * m.get("comments_count", 0)
                      + 2 * m.get("saved", 0) + 3 * m.get("shares", 0))

    hist = json.loads(HISTORY.read_text(encoding="utf-8")) if HISTORY.exists() else []
    now = acct["followers_count"]
    change = f" ({now - hist[-1]['followers']:+d} this week)" if hist else ""

    kinds: dict[str, list[int]] = {}
    for m in media:
        kinds.setdefault(kind(m), []).append(m["score"])
    lines = ["📊 <b>Instagram this week</b>", f"Followers: {now}{change}",
             f"Posts: {len(media)} (" + ", ".join(f"{len(v)} {k}" for k, v in sorted(kinds.items())) + ")"]
    if insights_ok and media:
        lines.append(f"Reach: {sum(m.get('reach', 0) for m in media)} accounts · "
                     f"follows from posts: {sum(m.get('follows', 0) for m in media)}")
    top = sorted(media, key=lambda m: m["score"], reverse=True)[:3]
    if top:
        lines.append("Best posts:")
        for m in top:
            cap = (m.get("caption") or "").strip()
            first = cap.splitlines()[0][:50] if cap else kind(m)
            bits = f"❤️{m.get('like_count', 0)} 💬{m.get('comments_count', 0)}"
            if insights_ok:
                bits += f" 🔖{m.get('saved', 0)} ↗️{m.get('shares', 0)} 👀{m.get('reach', 0)}"
            lines.append(f"• {s.esc(first)} ({kind(m)}) {bits}\n  {m['permalink']}")
    if len(kinds) > 1:
        lines.append("Best kind on average: " + max(kinds, key=lambda k: sum(kinds[k]) / len(kinds[k])))
    if not insights_ok:
        lines.append("(Reach and saves not shown yet: the Meta token needs the instagram_manage_insights permission.)")

    text = "\n".join(lines)
    sys.stdout.reconfigure(encoding="utf-8")
    print(text)
    if dry:
        return 0
    hist.append({"date": dt.date.today().isoformat(), "followers": now, "posts": len(media)})
    HISTORY.write_text(json.dumps(hist[-104:], indent=1), encoding="utf-8")
    s.telegram(text)
    s.log(f"weekly insights sent: {now} followers, {len(media)} posts")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
