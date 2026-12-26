# CLAUDE.md

Guidance for working in this repo.

## ⚠️ Versioning — bump it every change

**Always bump `version` in `package.json` for any change before committing.**
Semver: patch (`0.11.1 → 0.11.2`) for fixes/tweaks, minor (`0.11.x → 0.12.0`) for
features. The footer shows `v<version> · <git short SHA>` (the `BUILD` constant in
`scripts/generate-pages.mjs`, read from `package.json` + git at build time).
`ASSET_VER` (version + SHA) is also the `?v=` cache-buster on every CSS/JS link.

> **Footgun:** because `ASSET_VER` embeds the git SHA, *every commit changes the
> SHA*, so the next `build:pages` rewrites the `?v=` query on all ~600 pages with
> no real content change. That's why the tree looks "dirty" right after a commit.
> It's cosmetic — discard it (`git checkout -- .`) before committing if needed.

> **Analytics:** GA4 loads only through the owner-switch loader in `GA_HEAD`. Read
> "Owner switch (GA4)" under "Analytics & consent" before touching any page head,
> template or tag.

## What this is

**UnwindMap** (formerly GA.Spas; code name **spas**) — a zero-backend, **SEO-first static directory**
of **spas across Georgia + South Carolina** (day spas, med spas, massage — *not* salons/nails),
on a **freemium model**. Deploys to **`https://unwindmap.com`** (formerly `ga.spas.artivicolab.com`) via
GitHub Pages (repo `directory-master/ga-spas`). Made by **Artivicolab**.

The product is **the card** — there are no per-spa detail pages. Each card links
out to the spa's own site / Google Maps. Free listings make the directory rank;
the paid tiers unlock the commercial layer (photos, prices, booking, contact).

## Stack & constraints

- **Pure HTML / CSS / vanilla JS (ES modules).** No framework, no runtime deps.
- **One build step:** a Node static generator (`scripts/generate-pages.mjs`) that
  stamps out the whole site as static HTML at the **repo root** (clean-URL folders
  like `/atlanta/`, `/zip/30305/`). Crawlers get real, static content.
- Hosts on GitHub Pages. ES modules need a real HTTP server (won't load `file://`).

## Run / build locally

```bash
cd ~/spas
npm run build:pages   # regenerate the static site at the repo root
npm run serve         # python3 -m http.server 8000  → http://localhost:8000
npm run dev           # build:pages + serve
```

The generated pages are committed (GitHub Pages serves them). Always rebuild
after changing data, templates, or assets.

## Layout

| Path | Role |
|------|------|
| [scripts/generate-pages.mjs](scripts/generate-pages.mjs) | The generator. Builds home, city, category, zip, neighborhood, `/areas/`, `/pricing/`, `/privacy/`, `/terms/`, `/cities/`, `/liked/`, blog, plus `sitemap.xml`, `robots.txt`, `CNAME`, the GSC verification file, `404.html`. |
| [scripts/import-csv.mjs](scripts/import-csv.mjs) | Bing Maps scraper CSV → durable store → `js/data/spas-imported.js`. |
| [js/card.js](js/card.js) | `renderCard(spa, opts)` — the ONE shared card renderer (free / standard / premium / example). Run at build time → static HTML. |
| [js/data/spas.js](js/data/spas.js) | Curated demo **seeds**, all flagged `example: true` (previews shown on the pricing/marketing surfaces — never real businesses). |
| [js/data/spas-imported.js](js/data/spas-imported.js) | **AUTO-GENERATED** real listings (all `tier: 'free'`). Don't hand-edit. |
| [data/cities/](data/cities/) | Durable **spas-only** per-city JSON store (one file per city). The importer filters at ingest (`isSpaRow`) and MERGES; non-spa rows are **never** stored. Spa rows survive `~/Downloads` cleanup. |
| [js/home.js](js/home.js) | Home/city page client JS: hero crossfade, "Near me" (watchPosition), sort, Show-more, claim modal. |
| [js/analytics.js](js/analytics.js) | GA4 event tracking (every spa interaction + every button/link click). |
| [js/consent.js](js/consent.js) | GDPR cookie-consent banner (pairs with Consent Mode v2). |
| [js/pwa.js](js/pwa.js) | Reusable PWA: service worker + install button + app-feel CSS. |
| [css/home.css](css/home.css) | Home/city/zip/etc. styles. [css/style.css](css/style.css) — shell pages (pricing, legal, cities, 404). |

## The freemium gate (core concept)

Every spa has `tier: 'free' | 'standard' | 'premium'`. `renderCard` gates by tier;
**nothing gets more than its tier earns.** Pricing lives at **`/pricing/`** (Free
$0 / Standard **$9/mo** / Premium **$20/mo** — discounted from $49/$149, shown
struck-through on `/pricing/`).

| Feature | Free | Standard $9 | Premium $20 |
|---|:--:|:--:|:--:|
| Name, type, city, rating, distance | ✓ | ✓ | ✓ |
| Photo | — | 1 | up to 6 (gallery) |
| Hours, website link, price line | — | ✓ | ✓ |
| Booking / "Request Appointment" | — | — | ✓ |
| Pinned above free in results | — | ✓ | ✓ (top) |

- **Black-owned badge is free for all tiers** (verify by emailing from a business
  email — not a paid perk).
- Free cards show a **"Own this spa? …"** claim CTA; city/zip pages also show
  **Premium + Standard "claim this spot"** cards (open an in-page modal → `mailto`).
- Claim / lead emails go to **`hello@unwindmap.com`** (owner 2026-12-25; it replaced the old ArtivicoLab Gmail
  address and the "never render" rule). Always `mailto:` links (`generate-pages.mjs`, `js/card.js`, `js/home.js`);
  the footer's Company column shows the address as a link under "Contact us", and the privacy page shows it.
  Use no other address: `grep -rlE "artivicolab[@]gmail" .` prints nothing.

## Adding listings

**Don't hand-edit `spas-imported.js`.** Import real spas from Bing Maps scraper
CSVs **or Maps-Scraper-net (Google Maps) CSVs** (`Maps-Scraper-net_*.csv` — both
are picked up from `~/Downloads` by default; Google rows are normalized by
`fromGoogle()` into the same Bing-shaped store schema, `ID = cid:<Cid>`):

```bash
node scripts/import-csv.mjs ~/Downloads/Bing_Maps_Scraper_*.csv   # or specific files
python3 scripts/fetch-photos.py   # save new spas' Bing photos as WebP (skips existing)
node scripts/import-csv.mjs       # no args = rebuild from store → picks up the local photos
npm run build:pages
```

**Spa photos are self-hosted WebP**, not hotlinked: `fetch-photos.py` saves each
Bing "Featured image" to `images/spas/<sha1(url)[:16]>.webp` (q78, ≤640px wide),
and the importer's `localPhoto()` swaps the Bing URL for that path when the file
exists (else keeps the Bing URL as a fallback). Cards still show the
"Photo: Bing" credit for these.

The importer keeps only listed states (`STATES` in the importer: GA + SC) + spa
categories (Day Spa / Med Spa / Massage; for Google rows only the **primary**
category counts; excludes nail/hair/brow/pool/etc.), dedupes by ID then
name+address, MERGES into `data/cities/*.json`, and regenerates
`spas-imported.js`. Google rows that duplicate an existing Bing spa (same name
within ~0.3 mi, or same phone in the same town) are dropped — the Bing row wins.
Google rows get **no photo** (their thumbnails are tiny hotlinks). Curated seeds
in `spas.js` must stay `example: true`.

## Multi-state (GA + SC)

- Each spa has `state` (`'GA'` default). **GA keeps bare city slugs** (`/atlanta/`);
  **other states get suffixed slugs** (`/columbia-sc/`, store file
  `data/cities/columbia-sc.json`) so city names never collide across states.
- Generator: `STATE_INFO` + `stOf(spa)`; city/zip pages take copy, schema
  (`addressRegion`, `containedInPlace`, breadcrumb) and `geo.region` from the
  page's state. `homeStylePage({ st })` scopes the browse-by-city block to that state.
- **Home `/` is multi-state** and built from `STATE_INFO`: a "Spas by state" card
  per state (→ its hub), a cross-state Top 10, top cities from every state, and
  the site-level `WebSite`/`Organization` schema. A new state shows up there
  automatically (`st: 'ALL'` pseudo-state = no `geo.region`).
- **Each state has a hub**: **`/georgia/`** (the former Georgia home — Top 10 +
  superlative spots, counties, Black-owned band) and **`/south-carolina/`**.
  Breadcrumbs on city pages point at the state hub (`STATE_INFO[st].hub`).
- **Georgia-wide surfaces stay GA-only** (`GA_ACTIVE`/`liveGA`): `/georgia/`,
  `/category/*`, counties, Black-owned, Atlanta neighborhoods.
- `/cities/` has a grid per state; footers link both hubs.
- To add a state: add it to `STATES` (importer) and `STATE_INFO` (generator),
  then a hub page like the SC one.

**Spas-only store — never warehouse non-spa raw scraps.** The single `isSpaRow`
gate (GA address + spa category + spa-name rules, with a tight `med spa` rescue)
runs **at ingest**, so nail/hair/barber/lash/salon-supply rows are filtered out
*before* anything is written to `data/cities/` — they are not kept "for a future
nail/hair directory." Don't reintroduce a keep-everything raw store; if a salon/
nail directory is ever wanted, re-scrape for it separately.

## SEO surface

- **City pages** `/atlanta/`, plus per-type `/atlanta/day-spas/`, `/atlanta/black-owned/`.
- **Zip pages** `/zip/<code>/` — data-driven: one per GA zip with ≥3 spas; lists
  spas within 5 mi of the zip centroid, **sorted by distance**; <5 → `noindex`.
- **Atlanta neighborhood pages** `/atlanta/buckhead/` etc.
- **`/areas/` hub** links all zip (grouped by city) + neighborhood pages; also
  linked from every footer. Keep these **static** (each must be its own indexable
  URL — that's the whole SEO point; a single dynamic `?zip=` page can't rank).
- Every page: `LocalBusiness`/`DaySpa` JSON-LD (+ `BreadcrumbList`, `WebPage`
  `areaServed`), canonical, OG/Twitter, geo meta, `<h3>` card names.
- **CTR-tuned titles/descriptions — rotated as a 10×10 variant experiment.**
  City + city-category card-list pages don't repeat one template; `titleDesc()` in
  the generator picks from **`TITLE_VARIANTS` (10)** and **`DESC_VARIANTS` (10)** so
  we can read CTR per phrasing in GSC and find the winner. All variants keep the
  `Best {industry} in {place}, GA …` shape with the `{YEAR}` freshness hook
  (`new Date().getFullYear()`) and a benefit-led description; keep descriptions
  **≤ ~155 rendered chars** (`&amp;` is 1 char; the build warns on overflow).
  - **TITLE is systematic, DESC is hashed — on purpose.** Title index =
    `(3 · slot) % 10` where `slot = cityGeoRank + per-page-kind offset`
    (`cityGeoRank` orders cities by lat/lng). The 3-step means **the closest
    cities never share a title** (otherwise neighbors compete in one local SERP
    with identical copy and teach us nothing) and a city's own `/`, `/day-spas/`,
    `/med-spas/`, `/massage/` pages each differ. DESC index = `fnv1a(path) % 10`,
    independent of the title so the two levers don't confound.
  - **APPEND new variants, never reorder/remove** — the modulo assignment is
    index-based, so a reorder reshuffles every page and resets the experiment.
  - Assignment is **deterministic & stable** across rebuilds (no diff churn).
    Title variants are **sticky**: a page that already appears in
    `data/copy-variants.json` keeps its `t`; the geo-rank formula only assigns
    NEW pages (else every new town shifts later ranks and resets the
    experiment). GA cities rank before other states for the same reason.
    Don't delete that file.
    The build writes **`data/copy-variants.json`** (`{path,t,d}`, not in the
    sitemap) — join the GSC Pages export on `path` to aggregate CTR per variant.
  - Black-owned pages stay **out of the rotation** (bespoke "support" copy).
  - Don't revert to the old flat "Spas in {City} — Directory" / "Browse …" copy.
- **Site name is `UnwindMap`** (renamed from "Georgia Spa Directory" / "GA.Spas"
  with the move to `unwindmap.com`) — must stay identical across `<title>`
  suffix (`| UnwindMap`), `og:site_name`, `apple-mobile-web-app-title`, the PWA
  manifest `short_name`, and the home-page `WebSite` + `Organization` schema
  `name` (with `alternateName: "Unwind Map"`). Google derives the SERP site name
  from these; if they disagree it falls back to the bare domain. Keep them in
  lockstep. App icons, favicons and the `og-default`/`og-cover` share images are
  generated by `python3 scripts/make-icons.py` (UnwindMap wordmark). Email-subject
  prefixes and `localStorage` keys (`unwindmap:*`) use the name too.
- **Carousel `ItemList` needs a UNIQUE `item.url` per entry** (Google rejects
  duplicates with "identical property values"). Two distinct spas can share a
  website → the builder dedupes by falling back to the per-spa maps link, then an
  id-stamped one. Don't reintroduce a raw `s.website || maps` without the guard.
- **Every static card-list page carries an `areaIntro()` paragraph** (`.area-intro`)
  right under the hero — real reader-facing prose so Google quotes it instead of
  scraping card `name · address` lines into a semicolon "address dump" snippet.
  Returns `''` for example-only pools (e.g. Black-owned pages with no real spas).
- **Thin-town orphans** (`< THIN_CITY = 3` own listings): the town page +
  sub-pages are `noindex,follow` (stop competing, stay crawlable), AND each spa is
  surfaced on the nearest indexed city (`>= THIN_CITY`) within `NEARBY_RADIUS = 25`
  mi as a **"Spas near {City}"** section. Real cities keep every category facet
  indexed. `aggregateRating` is only emitted when `reviews > 0`.
- Build also emits `sitemap.xml` (indexable URLs only), `robots.txt` (→ sitemap),
  `CNAME`, the Google Search Console verification file, and `404.html`.
- **Generator writes but doesn't prune** removed pages — after an import, diff
  `zip/*/` on disk vs the freshly-built `/areas/` links and `rm -rf` orphans.

## Analytics & consent

- **GA4** `G-Y842GGLJVN`, injected into every page `<head>` (`GA_HEAD`).
- **Consent Mode v2**: storage **denied by default in EEA/UK/CH**, granted
  elsewhere; `js/consent.js` shows the opt-in banner and stores the choice.
- GA only collects on the **live domain**: the loader adds gtag.js only on
  `unwindmap.com` or `www.unwindmap.com` (see below).

### Owner switch (GA4)

Standing rule (owner 2026-12-25), same switch as every other live site of the owner.

- **What it does:** opening any page with `?owner-gradi-7429` saves localStorage
  `owner-gradi-7429` = `1` in that browser; from then on gtag.js is never added on
  that device (no request to googletagmanager.com or google-analytics.com, nothing
  counted). `?owner-gradi-7429=off` removes the flag. Nothing is shown to anyone.
  Links: https://unwindmap.com/?owner-gradi-7429 and
  https://unwindmap.com/?owner-gradi-7429=off
- **Where:** `GA_LOADER` (constants `OWNER_PARAM`, `OWNER_KEY`) in
  `scripts/generate-pages.mjs`, the first script of `GA_HEAD`, which every generated
  page carries. It runs before the tag would load and appends the gtag.js script
  only when the browser is not flagged and the host is live. The inline
  `dataLayer`/`gtag()` stub, Consent Mode defaults, `js/consent.js` banner and
  `js/analytics.js` events are unchanged and still run, so calls never throw (they
  only fill `dataLayer`).
- **Live host only:** GA loads only when `location.hostname` is `unwindmap.com` or
  `www.unwindmap.com`. Localhost, previews and copies never load it.
- **Test opt-in:** a browser test that needs GA hits on another host sets
  localStorage `ga-local` = `1` first.
- **Rule for future work:** any new page, template, hand-written page, 404 or embed,
  and any GA/tag change, must use `GA_HEAD` (or copy `GA_LOADER` verbatim) so the
  inline check runs before the tag loads. Never add a plain
  `<script src="https://www.googletagmanager.com/...">`, a GTM container or a
  second GA sender that skips it. `sw.js` serves cached HTML first, so after a
  change to the loader bump its `CACHE` name to purge pages cached without it.
  Pages the generator no longer writes (orphans
  like `zip/31005/`) are not rebuilt: patch or delete them.
- **Verify:** after `npm run build:pages`,
  `grep -rl 'async src="https://www.googletagmanager' --include='*.html' .` must
  print nothing and `grep -rL owner-gradi-7429 --include='*.html' .` only the
  Search Console file. Then headless Chrome, counting requests to
  googletagmanager.com/google-analytics.com: live host (or `page.route` emulating
  it) loads the tag; `?owner-gradi-7429` then two more pages: 0; `?owner-gradi-7429=off`:
  loads again; localhost: 0.

## Conventions

- `id` is a stable URL/key — never change an existing one. `city` must match a
  city slug.
- Site text is **selectable/copyable** (good for sharing + SEO) — don't re-add
  copy/selection blocking.
- Footer credits **Artivicolab** (`artivicolab.com`); the contact address is `hello@unwindmap.com` (see above).
- Deploy = `git push` to `main` → GitHub Pages rebuilds. Verification, sitemap
  submission, and indexing all require the live deploy.
