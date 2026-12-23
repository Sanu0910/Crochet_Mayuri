# Mayuri'z — handmade crochet shop website

Live at https://mayurisyarntales.online/ (GitHub Pages, custom domain via `CNAME`).
Owner: Sanu Roy. The maker is Mayuri. Plain static site: one `index.html`, photos
in `images/`, no build step.

## How changes go live

- **`main` is the live site.** Whatever lands on `main` is published by GitHub
  Pages within a minute or two.
- The Telegram bot (GitHub Actions, `.github/workflows/telegram-uploader.yml`)
  also commits uploads straight to `main`. **Always `git pull origin main`
  before starting and again before pushing.**
- Preview locally: `py -m http.server 8000` (Windows) or
  `python3 -m http.server 8000`, then open http://localhost:8000.
- After a change: check the page at phone width (390px) and desktop, then
  commit with a clear message and push to `main`.

## What lives where

| On GitHub (public) | Only on the PC (never commit) |
|---|---|
| the site: `index.html`, `images/`, `media/`, `CNAME`, `robots.txt`; generated `sitemap.xml` + category pages `crochet-*/` (from `bot/sitemap.py` / `bot/category_pages.py`, rebuilt by the bot, never edit by hand) | Telegram token: `%USERPROFILE%\.mayuriz\bot.env` |
| bot code `bot/`, film `video/`, Android app `app/` (Flutter, see `app/README.md`), scripts `tools/`, docs | GitHub login: Windows Credential Manager |
| workflows `.github/` (film render; Telegram uploader is **disabled** while the PC runs the bot) | filled price list `*.xlsx` (costs, profit), kept outside the repo |
| | bot's working clone + log: `%LOCALAPPDATA%\MayurizBot\` |
| | `video/node_modules`, rendered `video/out/` |
| | Flutter SDK `E:\dev\flutter`, Android SDK `E:\dev\android-sdk`, `app/build/` |
| daily posts `tools/social_daily.py` + `tools/install-social.ps1` (13:00 poster, 20:00 swipe carousel from `tools/carousel.py`; Instagram via Graph API, Facebook via WoopSocial; brand sheet `media/social/brand.md`) | WoopSocial key `%USERPROFILE%\.mayuriz\woopsocial.env`; state/log `%LOCALAPPDATA%\MayurizSocial\` |
| weekly promo videos `tools/weekly_video.py` + `video/src/ads/` (2 × 9:16 ads + covers + captions, rendered Sundays, posted Wed + Sat 11:00 via `tools/install-weekly-video.ps1`; approved music `tools/video_music.json`; see `video/README.md`) | music `%USERPROFILE%\Music\Copyright Free Music` (never commit); output `%USERPROFILE%\Videos\Mayuriz Weekly\`; venv + state `%LOCALAPPDATA%\MayurizVideo\` |
| daily product reel `tools/daily_reel.py` (~17 s animated 9:16 reel; alternates "Pick one" 1-2-3 (`video/src/ads/Pick.tsx`) and one-piece showcase, Instagram + Facebook at 18:00 via `tools/install-daily-reel.ps1`; reuses the weekly ad + `post_video.py`) | output `%USERPROFILE%\Videos\Mayuriz Weekly\daily\`; state + log `%LOCALAPPDATA%\MayurizVideo\daily_state.json`, `daily.log` |
| how-to tutorials `tools/tutorial.py` (step-by-step carousel with a drawing per step from `tools/tutorial_figures.py` + free PDF in `media/patterns/`, Thursdays 16:00 via `tools/install-tutorials.ps1`; add new patterns to `TUTORIALS`, real steps from Mayuri only; "PDF" comments get the PDF by DM, "LINK" the order link) | state `%LOCALAPPDATA%\MayurizSocial	utorial_state.json`, slides `tutorials\` |
| weekly Instagram numbers `tools/weekly_insights.py` (Sundays 19:00 via `tools/install-weekly-insights.ps1`; reach/saves need the `instagram_manage_insights` permission). Auto-posts invite `META_IG_COLLABORATORS` (default mystery_maygh) as Collab | history `%LOCALAPPDATA%\MayurizSocial\insights.json` |
| comment-to-get-the-link `tools/comment_replies.py` (every 10 min via `tools/install-comment-replies.ps1`: "LINK" comments, or a number on numbered posts, on Instagram get a DM with the piece's order link + a public reply) | state `%LOCALAPPDATA%\MayurizSocial\comment_state.json`, log `social.log` |
| one-off video Reels `tools/post_video.py` (Instagram + Facebook, scheduled) | videos the team sends to the bot: `%LOCALAPPDATA%\MayurizBot\inbox\` |
| auto-post workflow `tools/n8n/` (PAUSED: replaced by social_daily.py) | Meta keys: `%USERPROFILE%\.mayuriz\meta.env`; n8n `E:\dev\n8n` + Node 24 `E:\dev\node24`; n8n data `%USERPROFILE%\.n8n` |

The Telegram bot runs on this PC (`tools/run-bot.ps1`, started at logon by
`tools/install-bot.ps1`), not on GitHub. See `bot/README.md`.

## Products

All products live in the `PRODUCTS` array in `index.html`, between the
`/* PRODUCTS:START */` and `/* PRODUCTS:END */` markers. **Never remove or
rename those markers**: the bot edits between them. `video/src/theme.ts` holds a
matching list (same markers) for the promo film; keep both in step. The app
(`app/`) reads this list from the live site, so it needs no edits.

Each entry:

```js
{
  id: 'white-daisy-bookmark',          // url-safe, unique, never changes
  sku: 'MZ-BMK-002',                   // product code, see below
  name: 'White Daisy Bookmark',
  cat: 'bookmarks', tag: 'Bookmarks', badge: 'Just in', fresh: true,
  desc: 'One or two short, warm sentences.',
  image: 'images/white-daisy-bookmark.jpg'
},
```

- **New pieces go at the top** of the list with `badge: 'Just in', fresh: true`.
  The "Just in" row under the hero shows the first 10 `fresh` items.
- **One photo per product.** Use the photo exactly as given (no edits, no
  slideshows). Name the file after the product, lowercase-with-dashes.
- **No duplicates:** if two photos show the same piece, list it once.
- `cat` is the gallery filter key (must exist in the `CATEGORIES` list in
  `index.html`); `tag` is the type printed on the card ("shows under").
- Every photo in `images/` must have exactly one card; delete the photo when a
  product is removed. `bot/test_publish.py` checks this.

## Product codes (SKU)

`MZ-<group>-<number>`, e.g. `MZ-SCR-007`. The group comes from `tag`
(`GROUP_CODES` in `bot/catalogue.py`): SCR Scrunchies, BOW Bows, CLW Claw Clips,
HCL Hair Clips, HPN Hair Pins, HBD Hair Bands, ROS Roses, FLW Flowers,
GAR Garlands, KEY Keychains, CHM Charms, HRT Hearts, BMK Bookmarks,
CST Coasters, BNG Bangles, BAG Bags, NEW (no category yet).

- A new product gets the **next unused number in its group**. Codes never
  change and are never reused.
- A new kind of product needs: a `CATEGORIES` entry and an order-form
  `<option>` + `CATEGORY_MAP` entry in `index.html`, a `Category` and a
  `GROUP_CODES` entry (and a keyword) in `bot/catalogue.py`, and a row in
  `GROUPS` in `bot/price_list.py`.

## Prices and the price list

- Prices are **not on the site yet**. The plan: fill the price list, then add
  prices, a cart and Razorpay checkout.
- `py bot/price_list.py index.html <path outside the repo>.xlsx` builds the
  price list workbook from the site.
- **Never commit spreadsheets** (`*.xlsx` is in `.gitignore`). The repository
  is public and the filled sheet holds costs and profit.
- Mayuri'z is **not GST registered**: never add GST to prices or show a GSTIN.
- Razorpay's **secret key must never go in the website code**. It belongs in
  GitHub/Cloudflare secrets and is used only by a server-side function.

## Tests

```
cd bot
py test_site_edit.py
py test_publish.py
```

Both must print `all passed` before pushing changes to `bot/` or to the
`PRODUCTS` list.

## Also

- `CHANGELOG.md`: add a short dated entry, newest first, for visible changes.
- `STATUS.md`: latest health check (site, tests, bot); update it after each check.
- **Telegram notes:** after every pushed change, health check, or other notable
  event (setup, problem found/fixed, something the owner must do), post a
  short plain-language note to the team group:
  `pwsh tools/telegram-note.ps1 "first point" "second point"` (one bullet per
  argument, 1–4 bullets). Never put secrets, keys or costs in a note.
- `bot/README.md`: how the Telegram bot works (captions, `#category`
  hashtags, `/rename`, `/caption`, `/remove`, `/film`).
- `SETUP.md`: domain DNS and EmailJS. Don't delete `CNAME`.
- `tools/setup-windows.ps1`: sets up a Windows PC to work on the site.
