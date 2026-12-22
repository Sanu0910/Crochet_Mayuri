# Health check

Last checked: **2026-11-16**. Overall: **everything working** ✅

| Check | Result |
|---|---|
| Live site https://mayurisyarntales.online/ | ✅ 200 OK (0.4 s) |
| Repo | ✅ `main` pulled (bot had added 11 pieces) |
| `bot/test_site_edit.py` | ✅ all passed |
| `bot/test_publish.py` | ✅ all passed (every photo has exactly one card) |
| Products | 99 products, 99 unique codes, none left as "New" |
| Sitemap | ✅ valid, 2 pages + 99 product images (`bot/sitemap.py`, refreshed on every bot commit) |
| Category pages | ✅ 11 `crochet-*/` pages, 99 pieces, valid JSON-LD; in sitemap (13 URLs) |
| Daily reel | ✅ `Mayuriz daily reel` task installed; first reel posts 18:00 today |

## Notes

- **29 Nov: "Comment LINK" auto-replies switched on** (task `Mayuriz comment replies`, every 10 min).
  DM untested until the first real comment; if Meta blocks DMs (unpublished app) the link goes in a public reply.
- **22 Nov: order form + sign-up connected to Web3Forms** (key in index.html, public by design;
  delivers to hello@). Test order sent and accepted. EmailJS placeholders left unused.
- **17 Nov: Facebook posting was down, fixed 22:25.** New WoopSocial key saved; Page CONNECTED again.
  Was: WoopSocial shows the Facebook Page as
  DISCONNECTED ("socialAccountId is not connected for publishing"). The owner
  must reconnect it at app.woopsocial.com (Facebook login). Instagram works.
  Today's reel was skipped because a Facebook error used to stop the Instagram
  reel too; fixed, so reels now still go to Instagram.
- 11 photos came in without a caption and were named by hand (10 flower hair
  ties, 1 gajra). Tip: add a name and `#category` to the photo caption.
- `new-piece-12` (Turquoise) and `new-piece-18` (Sky Blue) hair ties look
  alike; if they're the same piece, remove one with `/remove`.
- **1 Dec: Google Search Console set up** (URL-prefix property, Sanu's Google account,
  verified by the `google-site-verification` meta tag in `index.html`: never remove it).
  Sitemap submitted and read: 13 pages discovered. Check Pages/Performance there in a week or two.
- **22 Dec: new interactive posts live.** 20:00 = swipe carousel (`tools/carousel.py`), daily reel
  alternates "Pick one" / showcase, weekly ads post themselves Wed + Sat 11:00 (tasks installed),
  comment a number -> DM link. Tested: carousel slides (3 styles), Facebook multi-photo validated
  by WoopSocial, a pick reel rendered and passed all QC, bot tests pass. First real Instagram
  carousel goes out tonight 20:00: check it in the Telegram note.
- **12 Dec: search check.** Site, robots.txt, sitemap and category pages all load (200), nothing
  blocks Google, canonical + verification tag present. Not yet showing in web search results
  (normal ~11 days in). Only Search Console shows Google's real indexing status.

## How to re-run this check

```
git pull origin main
cd bot
py test_site_edit.py
py test_publish.py
```

Then open the live site at phone width and on desktop, and look at the end of
`%LOCALAPPDATA%\MayurizBot\bot.log` to see whether the bot is running.
