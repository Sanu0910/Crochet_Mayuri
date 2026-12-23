# Changelog

A short, dated record of updates to this site. Newest first.

## 2026-12-23

- **Free "how to make" patterns:** step-by-step tutorial carousels with a free
  printable PDF (`media/patterns/`). First up: "How to crochet a ruffle scrunchie"
  (posted today) and "5 crochet stitches every beginner needs" (Thursday). A new
  one goes out every Thursday at 16:00. Commenting **PDF** or **pattern** on a
  tutorial gets the PDF by DM. Every step has its own drawing (slip knot, hook
  positions, stitch charts), and the last slide and the PDF also offer
  "or buy it handmade" with the order link (comment **LINK**).
- **Collab invites:** every auto-post (poster, carousel, reel) now invites
  @mystery_maygh as collaborator, so it can also show to their followers once they
  accept the invite in the Instagram app.
- **Weekly Instagram numbers** to the team group every Sunday 19:00: follower
  change, best posts and which kind of post does best.

## 2026-12-22

- **New interactive posts for more reach (same approved music):**
  - **Swipe carousels** every evening at 20:00 instead of the second poster, in three
    rotating styles: "Which one's your vibe? 1-4", a close-up story of one piece, and
    "A gift for every kind of friend".
  - **"Pick one" reels:** 3 numbered pieces, a line-up with a tapping pointer and
    "Comment your number". They alternate daily with the one-piece reel, which gets
    new hooks ("Wait for it… the close-up.", "POV: your gift is handmade.").
  - **Weekly ads in the new look:** Video 1 in the motion-first style with "Comment
    LINK", Video 2 a 4-piece "Which one would you gift?". Both now post themselves
    (Wednesday and Saturday, 11:00).
  - **Comment a number, get the link:** commenting "2" on a numbered post gets a DM with
    piece 2's order link.

## 2026-12-01

- **Google Search Console:** the site is verified and the sitemap (13 pages + product
  photos) is submitted, so Google indexes the shop and its category pages faster.

## 2026-11-29

- **New reel style:** daily reels now use a motion-first edit (3D card flip with motion
  trail, drifting yarn dust, a thread that draws through the reel, sparkle bursts,
  iris/diagonal wipes, big product code). Built with Remotion's own animation add-ons.

## 2026-11-22

- **Orders now really send.** The order form and the new-arrivals sign-up deliver straight
  to hello@mayurisyarntales.online through Web3Forms (before, they only opened the
  visitor's email app, so many orders were likely lost). Spam trap added to the order form.
- **Product codes** shown as a big highlighted badge on every card and in the photo viewer.
- **Instagram & Facebook:** icons at the top (and in the phone menu), "Message us to order"
  buttons (Instagram DM, Messenger) under the order form, follow links in the footer and
  on the category pages. No phone number needed.

## 2026-11-18

- **Removed** Ocean Blue Flower Hair Tie (MZ-HBD-011) and the old Mogra Gajra photo
  (MZ-GAR-003); the new gajra photo is Mogra Gajra (MZ-GAR-004).
- **Telegram bot:** command Menu; remove/rename/caption by product code; plain
  "remove MZ-…" messages; editing a photo's caption (or replying to it) updates
  the piece. Fixed a bug where removing the top piece could wipe the product list.
- **Order form:** optional delivery PIN code; typing it shows the town and state
  (free India Post PIN API, Zippopotam backup) and adds it to the order message.
- **QR code** for packaging and cards: `media/brand/qr-website.png` / `.svg`
  (links to the site, tagged `utm_source=qr`).

## 2026-11-17

- **Shop-by-kind pages for Google:** 11 pages such as `/crochet-scrunchies/`,
  `/crochet-hair-ties/` and `/crochet-gajra-garlands/`, each with its own
  title and the pieces as plain HTML, linked from the footer and the sitemap.
  The bot rebuilds them whenever pieces change (`bot/category_pages.py`).

## 2026-11-16

- **11 new pieces named:** ten flower hair ties (Hair Bands) and a white
  jasmine gajra (Garlands).
- **SEO:** sitemap now lists all 99 product photos for Google Images (kept up
  to date by the bot); product photos get descriptive alt text; title and
  description mention hair ties and gajra.
- **Daily reels:** a short animated reel of one piece goes to Instagram and
  Facebook every day at 6 PM, with "Handmade · limited pieces" lines
  (`tools/daily_reel.py`).

## 2026-11-15

- **New shop email:** hello@mayurisyarntales.online on the site footer, privacy
  page, order form, app and film (it forwards to Mayuri's Gmail).
- **Daily posts:** a poster of one piece goes to Instagram and Facebook every
  day at 1 PM and 8 PM, newest pieces first (`tools/social_daily.py`).

## 2026-11-14

- **Privacy page:** a short privacy policy at `/privacy.html` (what the order
  form and sign-up collect, how to ask for deletion), linked in the footer.
  Facebook needs it before the shop's posting app can go Live.
- **Instagram + Facebook:** new pieces post themselves to both; first post (an
  intro carousel) is live.
- **"Just in" row slides by itself:** it glides to the next new piece every
  few seconds and loops, with a story-style progress bar underneath (tap a
  segment to jump). The front photo drifts slowly closer, and the cards spring
  in (anime.js) when the row first appears. It waits while you touch, hover or
  open a photo, and stays still for people who turn off animations.

## 2026-11-13

- **Visitor count** in the footer ("👀 1,234 visits"). Counts each visitor
  once per browser session, using the free Abacus counter. Hidden if the
  counter service is down.
- **Five new pieces named:** Puff Flower Key Rings (`MZ-KEY-008`), Lily Pad
  Key Ring (`MZ-KEY-009`), Flower Hair Bun Stick (`MZ-HPN-003`), Daisy Bouquet
  Key Ring (`MZ-KEY-010`), Mini Rose Bouquet (`MZ-ROS-009`). They came in from
  Telegram with no caption.

## 2026-11-09

- **Two new pieces named:** the Daisy Key Ring (`MZ-KEY-007`) and Flower
  Bookmarks (`MZ-BMK-004`). They came in from Telegram with no caption, so they
  showed as "New Piece". Codes `MZ-NEW-001`/`002` are retired.

## 2026-11-08

- **Mayuri'z Android app (first version):** shows the whole collection,
  "Just in" and categories, read live from the website so new products
  appear automatically. "Order this" opens the website's order form with the
  piece already filled in. Code in `app/`.

- **Order links:** `mayurisyarntales.online/?order=<product>` opens the
  order form with that piece filled in (used by the app).

- **The website shows the new logo:** the top of the page now has the yarn
  ball and crochet hook (animated), "Mayuri's Yarn Tales" and the line
  "handmade crochet · made to order in India". The header and footer say
  "Mayuri's Yarn Tales" too. Fixed the icons, which sat off-centre.

- **Logo now spells out "Mayuri's Yarn Tales"** (same as the web address),
  with the line "handmade crochet · made to order in India". The shorter
  "Mayuri'z" version stays for small spaces. Both are in `media/brand/`.

- **New Mayuri'z logo:** a crochet hook through a ball of pink yarn, with the
  name in handwriting. It now shows beside the name at the top and bottom of
  the page, in browser tabs and on phone home screens. Every version (light,
  dark, black-and-white, all sizes, social images) is in `media/brand/`, with
  colours and rules in `media/brand/BRAND.md`. Made with LogoLoom.

- **The shop is now an app:** on Android, Chrome offers "Install app"; on
  iPhone, tap Share then "Add to Home Screen". It opens full screen with the
  new icon, and the last-seen page still opens with no internet. New products
  still show up straight away.

- **A real site icon:** the pink flower from the top of the page now shows
  in browser tabs, on phone home screens and (once Google picks it up) next
  to the shop in Google results. Replaces the yarn emoji.

- **Clearer page title for Google:** "Handmade Crochet Scrunchies, Hair
  Clips, Bows & Roses | Mayuri'z". The line under the big heading now says
  "crochet" and "in India" too, so searches for those words find the shop.

- **Google now gets shop details in a form it reads directly** (structured
  data): the shop name, what it makes, the contact email and that it ships
  across India. Product prices join it once prices go on the site.

## 2026-11-07

- **A welcome popup with the two newest pieces** and a "Notify me" box so
  visitors can leave their email to hear about new arrivals. Shown once,
  then weekly or when something new is added; never after signing up.
  Sign-ups go to the shop inbox through Web3Forms (setup in `SETUP.md`).
- **A crochet hook for a mouse pointer.** On computers the cursor is now a
  small crochet hook in the brand red (with the usual hand over links and
  buttons). Text boxes keep the normal text cursor; phones are unchanged.
- **The Telegram bot can run on the shop's PC** instead of GitHub:
  `tools/install-bot.ps1` starts it at every logon (`tools/run-bot.ps1`), so
  replies come in seconds. The token stays on the PC, never in the repo.
- **The bot now works on Windows.** It read and wrote `index.html` in the
  PC's default encoding and crashed on the first ₹ or emoji; everything is
  UTF-8 now, and both bot tests pass on Windows.

## 2026-11-06

- **Bookmarks, a new kind of piece, at the top of "Just in":** a Flower
  Bookmark Set of 4 (`MZ-BMK-001`), a White Daisy Bookmark (`MZ-BMK-002`)
  and a Pink Flower Bookmark Pair (`MZ-BMK-003`), each a single photo as
  Mayuri styled it. They replace the four unnamed "New Piece" listings the
  Telegram bot made from the same photos sent without captions. A second photo of the white daisy was
  left out so it isn't listed twice. The gallery, order form, Telegram bot (`#bookmarks`)
  and price list all know the new type.

## 2026-11-05

- **Every product has a code**, like `MZ-SCR-007` (Mayuri'z · Scrunchies ·
  7th). It shows on each card next to the type, in the full-size view, and in
  order requests, so an order always names the exact piece. Codes never
  change or get reused; the Telegram bot gives each new upload the next
  code in its group. `bot/price_list.py` builds the price list workbook
  from the site (kept out of the repo, since it holds costs).
- **The order form lists Coasters and Bangles.**
- **Eight new pieces at the top of "Just in"**, each a single photo exactly
  as Mayuri styled it: Maroon & Yellow Bobble Coaster, Daisy Chain Hair Band,
  Sunflower Hair Band, Sunflower Coaster, Green & White Scalloped Bangles,
  Rose Hair Pins, Heart Coaster Pair and Lotus Hair Clip. A second photo of
  the bobble coaster was left out so it isn't listed twice.
- **Two new gallery filters: Coasters and Bangles.** The Telegram bot knows
  them too (`#coasters`, `#jewellery`).
- **The Telegram bot now puts every photo straight into "Just in"** on the
  live site, with or without a caption.

## 2026-11-01

- **Two pieces at the top of "Just in", with new styled photos:** the **Evil
  Eye Hanging Charm** (its old photo is replaced by the new one) and the
  **Black & Red Ruffle Scrunchie**, back on the site with a fresh photo.

## 2026-10-31

- **Removed the Black & Red Ruffle Scrunchie** from the site.
  The "Just in" row now shows the next newest piece in its place.
- **Three new blue pieces, put up exactly as Mayuri styled them:** a **Blue &
  White Bloom Claw Clip**, a pair of **Blue Puff Flower Snap Clips** and a
  **Royal Blue Petal Flower**. Each is a single photo under "Just in". Three
  other photos sent with them (the Black & Red and Azure & White Ruffle
  Scrunchies and the Pink Rose Bun Pin) are already on the site, so they
  were left out. The film doesn't include the new pieces until it's
  re-rendered (`/film` in Telegram).
- **New pieces now sit at the top of the page.** A "Just in" row right under
  the opening banner shows the six newest pieces, whole and uncropped. It
  swipes sideways on phones, and tapping a photo opens it full size. "See
  all new pieces" jumps to the gallery with the "Just in" filter on. The row
  fills itself from the newest entries, so later additions show up there too.
  The six pieces sent today also lead the gallery.

## 2026-10-27

- **Three new pieces, put up exactly as Mayuri styled them:** the **Black &
  Red Ruffle Scrunchie** (posted to the Telegram group), the **Azure & White
  Ruffle Scrunchie** and a **Pink Rose Bun Pin**. They sit under "Just in".
  A third photo sent with them was the Mixed Rose Bouquet, already on the
  site, so it was left out. The film doesn't include the new pieces until
  it's re-rendered (`/film` in Telegram).

## 2026-10-08

- **The new pieces now look like Mayuri's own styled photos.** Thirteen
  photos that were already styled go up exactly as she made them. The other
  21 are her own phone photos, kept as they were taken but edited: framed to
  3:4 around the piece, the background softened and warmed like a
  portrait-mode shot so the piece stands out, and the Mayuri'z heading and a
  handwritten line of their own added on soft fades. Gallery cards are now 3:4, the shape of those photos, so nothing is
  cropped; photos of any other shape show whole over a soft blur of
  themselves.
- **34 new pieces, edited into one studio look.** The photos posted to the
  Telegram group today were cut out, colour-corrected and set on the same warm
  cream backdrop with a soft shadow, so the new pieces sit together like a
  catalogue instead of 34 different tabletops. They open the gallery, marked
  "Just in", with their own filter. Nine photos were left out because they
  repeat pieces already on the site.
- **The launch-week offer is on the site.** A bar along the top, and a section
  under the opening with the code (one tap to copy), a live countdown, and a
  way straight to the new pieces. Every card wears a −20% tag, and an order
  started from the site mentions LAUNCH20 for you. All of it hides itself at
  midnight on Sunday 11 October (India time), so nothing needs taking down.

## 2026-10-07

- **The site now lives at mayurisyarntales.online.** Added the `CNAME` file
  GitHub Pages reads to answer for the domain, and the DNS records to set at
  Namecheap are in `SETUP.md`. The old github.io address redirects to it.
- **Link previews finally show a picture.** The preview image was a relative
  path, which WhatsApp, Instagram and Facebook quietly ignore, so every link
  shared until now appeared with no image. It's now an absolute URL to a
  purpose-made 1200×630 card (`media/social-preview.jpg`).
- Added a canonical URL, `robots.txt` and `sitemap.xml` so Google indexes the
  new address rather than the old one.
- The Telegram bot's confirmations now link to the new domain.

## 2026-08-21

- Added five new pieces from the latest photos: **Ocean Blue Ruffle
  Scrunchie**, **Blue Blossom Scrunchie**, **Tricolour Ruffle Scrunchie**,
  **Caramel & Cream Bow**, and a **Yellow Flower Vine Set** (three tasselled
  vines). The shop is now 23 pieces, each with its own photo and card.
- Added a **Garlands** category for the flower vines — it shows up in the
  gallery filters and in the project-type list on the order form, so an
  enquiry about one arrives labelled correctly.
- Re-rendered the film so it covers all 23 pieces (now 32 seconds) and
  refreshed its poster frame.

## 2026-08-20 (later, part 3)

- **Added a promo film to the site.** 27 seconds, portrait, silent: the yarn
  threads draw in and become the flower, the "Handmade." headline lands, then
  all 18 pieces play through one photo at a time with their names, and it
  closes on the order address. It sits in a new "The Film" panel above the
  product features, and there's a "Watch the film" link in the hero.
- The film never autoplays — the page ships a poster frame and a play button,
  and the 2.6MB video is only fetched once someone actually asks for it, so
  nobody on mobile data pays for it by accident.
- Built the film with [Remotion](https://remotion.dev), following the
  skills published at github.com/remotion-dev/remotion. The project lives in
  `video/` and renders from the same photos and palette as the site, so the
  catalogue and the film can't drift apart — see `video/README.md` for how to
  re-render it after adding a product.
- Corrected the "Adding more product photos" section of `SETUP.md`, which
  still described the old multi-photo `images: []` field that was replaced by
  a single `image:` per card back on 2026-08-20.

## 2026-08-20 (later, part 2)

- Audited the new design against the `apple-design` skill from github.com/emilkowalski/skills and closed the gaps it surfaced:
  - **Restored press feedback on every control.** The redesign had dropped it — buttons, filter pills, chevron links and photo tiles now respond on pointer-down with a 100ms `scale(0.97)`, rather than only reacting on release (which is what makes an interface read as laggy).
  - Added `font-optical-sizing: auto`.
  - Added `prefers-reduced-transparency` support — frosted surfaces become solid instead of just less blurred.
  - Added `prefers-contrast: more` support — solid fills, darker text, defined borders in place of hairlines.
  - Added the light inner top highlight to the nav bar, per the skill's translucent-toolbar recipe.

## 2026-08-20 (later)

- **Rebuilt the whole site in an Apple-style design language.** Near-monochrome interface (white / warm off-white panels, `#1d1d1f` text) so the product photos carry all the colour; very large tight-tracked headlines; full-width alternating panels with a lot of breathing room; thin 48px blurred nav; Apple's inline chevron links instead of heavy buttons; flat product tiles with no drop shadows.
- Typography moved to the system stack (SF Pro on Apple devices) with Inter as the web fallback. The Caveat script now appears only on the "Mayuri'z" brand mark, so the handmade character survives without fighting the clean layout.
- Added two full-width feature panels — Sunflower Clips and Roses — presenting one product each at large size, the way Apple leads with a hero product.
- The brand thread-red is retained as the accent/link colour, standing in for Apple's blue.
- All existing behaviour kept intact: category filters, gallery-wide photo viewer, "Order this" prefill, EmailJS order form, mobile drawer, scroll reveals, reduced-motion support.

## 2026-08-20

- Split every gallery item so **each card shows exactly one photo** — no more multi-photo sliders hidden behind a card. The gallery went from 13 cards to 18, and shots that were previously buried (gift-tagged keychain, hanging charm, bag charm, the bow's scallop detail, the sunflower clip's clip-back) are now visible on the page.
- Reworked the photo viewer to match: opening any photo now lets you arrow through the whole gallery instead of dead-ending on one image, and it respects whichever category filter is active (e.g. filtered to Bows, you browse 1/3).

## 2026-08-19

- Added a new product: **Sunflower Hair Clip Pair** (2 photos) — two golden sunflowers with maroon centres on alligator clips, filed under Claw Clips.
- Gave the gallery a more promotional look: product cards now carry factual badges ("New", "Set of 2", "Bouquet of 5", "Set of 4"), a "Made to order" note, and a stronger "Order this →" button. Card footers now line up across the row regardless of description length.
- Added a value-prop strip under the hero: Handmade to order · Any colour you like · Gift-ready · A personal reply.

## 2026-08-06

- Added yarn-thread flourish animations that draw in above the "Mayuri'z" name and the tagline, tying them into the flower animation below.
- Replaced the static hero heart with a new animation: two yarn threads sweep in from left/right, curl into a 6-petal flower, then the "Mayuri'z" name and tagline rise in. Fixed a bug where 5 of 6 petals were rendering on top of each other (CSS transform was overriding the SVG rotate positioning).
- Merged the full mobile redesign (see 2026-07-11 below) live to the main site.
- Added 8 new products from a fresh photo batch: Ruby Rose Scrunchie, Red Rose Stem, Red Rose Bouquet, Simple Cream Bow, Blush Rose Claw Clip, Rose Keychain, Sweetheart Mini Hearts Set — plus extra angle photos for the Sunflower Keychain and Classic Bow. Catalog is now 12 products across 6 categories (Scrunchies, Bows, Flowers & Roses, Claw Clips, Keychains, Hearts).
- Replaced the placeholder gallery photos with 5 new branded product photos (sunflower keychain, sage scrunchie, rose duo, coral rose, maroon bow) and updated the About section photo.

## 2026-07-11

- Rebuilt the gallery to render from a single product data list in code, so adding new items/photos no longer requires touching the page layout.
- Added a full-screen photo lightbox with next/prev navigation, swipe support, keyboard controls, and support for multiple photos per product.
- Added "Order this" buttons on each product that pre-fill the custom-order form with that item's details.
- Wired the order/enquiry form to email both mayurighoshblg@gmail.com and sanuroybhs@gmail.com automatically via EmailJS (falls back to opening the visitor's email app until EmailJS is configured — see SETUP.md).
- Redesigned the mobile experience: slide-in navigation drawer, floating "Order Now" button, fixed a bug where the drawer and its backdrop were being clipped by the header's blur effect.
- Added sitewide motion polish: staggered entrance animations, spring-style tap feedback on buttons, scroll-triggered gallery reveals, and a small celebration animation on successful order submission.
- Fixed several accessibility issues found in code review: keyboard access to the photo lightbox, focus trapping in the lightbox and mobile menu, and hiding decorative animations from screen readers.
- Added `SETUP.md` with EmailJS setup instructions and notes on adding new products/photos.

## 2026-06-21

- Original site created (static single-page layout with placeholder gallery content).
