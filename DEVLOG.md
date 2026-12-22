# Protocolized Website — Build Log

A build log for protocolized.io — how the magazine and resource library site was built, what infrastructure decisions were made, and where things stand. Written for contributors curious about the process and for future maintainers.

---

## Session 1: Resource Library Foundation

*2026-03-23*

**Tracks:** content-sync, ux

- **Starting point:** The site began as a static Astro 5 site (`output: "static"`, Tailwind CSS) — a magazine and resource library for Protocolized, the Protocol Institute's Substack publication. The goal was a site that mirrored Substack content and served as a permanent home for PDFs and research resources, independent of Substack's platform.

- **Resource library (273 entries):** Initial population from raw source data — 273 resource records written as Astro Content Collections Markdown files in `src/content/resources/`. Each file has frontmatter: title, author, date, tags, type, url/doi, and (for PDFs) a local path in `public/resources/`. The library covers protocol theory, fiction, governance, technology, and organizational studies.

- **Article date fix:** Dates in the Substack CSV export were in a non-standard format that Astro's Content Collections date parser rejected. Fixed by normalizing dates in a preprocessing step before generating Markdown frontmatter. Fiction type added to the type taxonomy (had been omitted from the initial schema).

- **Domain update:** Site description and all internal references updated from `protocollized.substack.com` / Protocol Society to `protocolized.io` / Protocol Institute — the org had recently rebranded. The Substack publication itself remained at `protocolized.substack.com`; the .io domain is the independent site.

---

## Sessions 2–3: Rebrand, Logo Iterations, and GitHub Pages Deploy

*2026-04-03*

**Tracks:** ux, content-sync

- **Protocol Society → Protocol Institute rebrand (2026-04-03):** Full rename across the site — nav, footer, page titles, metadata. Added a media type filter to the resource library (story / article / column / all) keyed off the Substack section the post belongs to: *Fictions* → story, *Articles* → article, *Obliquities* → column. Added a carousel of recent Substack posts with OG images beside the hero — pulled from the existing Substack sync data.

- **Carousel positioning:** Initially the article carousel was below the hero; moved to sit beside it in a two-column layout to make recent issues immediately visible without scrolling. Carousel auto-advances every 5 seconds; timer was rebased in a follow-up to restart on manual navigation.

- **Substack section tags (2026-04-08):** Added `story`, `article`, and `column` tags to post metadata derived from Substack's section_id field (*Fictions*, *Articles*, *Obliquities*). Removed `video` type from the taxonomy — Protocolized has no video posts. The section-derived tags feed the resource library media filter.

- **GitHub Pages deploy (2026-04-08):** Added `.github/workflows/deploy.yml` — builds the Astro site on push to `main` and deploys to GitHub Pages using `actions/deploy-pages@v4`. The deploy triggered a `gh-pages` branch; a follow-up "Trigger GitHub Pages deploy" commit forced an initial build. This was always a stopgap — the site will move to Cloudflare Pages once the migration branch is ready.

- **Logo iteration — animated P mark (2026-04-08):** First animated logo: a simple *P* mark with a CSS draw-on animation (stroke-dashoffset SVG animation, 0.8s ease-out). Favicon updated to match. This replaced a static text wordmark.

- **Logo iteration — protocolized mark (2026-04-21):** Replaced the animated P mark with the new *protocolized mark* — the full branded SVG asset developed separately. Nav logo and favicon both updated. A follow-up commit (2026-04-22) updated the favicon specifically to the new mark after the nav update missed it.

- **Anthologies page:** Added `src/pages/anthologies.astro` — a curated view of the fiction collections (Terminological Twists, Ghosts in Machines, Building and Burning Bridges, The Librarians). This pre-dates the C3PO collection card vectors; the page is hand-authored from known collection membership. It will eventually be driven by C3PO metadata.

- **Summer of Protocols archive link:** Footer updated to link to the SoP archive — the predecessor program (2023–2024) that the Protocol Institute grew out of. The link makes the historical lineage visible to new visitors.

---

## Session 4: Contributor Onboarding, CF Migration Branch, and Framework Decision

*2026-05-12*

**Tracks:** cloudflare-migration, framework, c3po-integration

- **Contributor onboarding docs (2026-05-12):** Added `CLAUDE.md` and `README.md`. `README.md` is public-facing (GitHub visitors). `CLAUDE.md` is LLM-facing — Astro commands, deploy workflow, the sync script, key management policy reference. A separate `claude-vgr.md` tracks VGR-specific context (fork policy, PR workflow, personal account vs. org account distinction) that does not belong in the org-visible CLAUDE.md.

- **Cloudflare Pages migration branch (`feat/cloudflare-migration`, 2026-05-14):** Added `wrangler.toml` (Astro static build config, `pages_build_output_dir = "dist"`), `.github/workflows/deploy.yml` updated to use `cloudflare/pages-action@v1` instead of GitHub Pages, and `MIGRATION.md`. Key blocker: Timber needs to transfer the `protocolized.io` nameservers to Cloudflare DNS before CF Pages can serve the domain. The GitHub Pages deploy remains active until that transfer completes.

- **Personal → PI account migration path:** `MIGRATION.md` documents that the CF Pages project will initially be created under VGR's personal CF account. Once a Protocol Institute org account exists, both the Pages project and the DNS zone transfer to the org account. Same pattern as protocol-institute.org.

- **C3PO service binding stub:** `wrangler.toml` includes a stub service binding for C3PO (`[[services]] binding = "C3PO" service = "c3po"`) and an R2 bucket binding (`[[r2_buckets]] binding = "RESOURCES" bucket_name = "protocolized-resources"`). Neither is active yet — the stubs document the planned integration architecture. The C3PO binding allows the site Worker to call C3PO without cross-origin requests.

- **Feature roadmap (2026-05-14):** `ROADMAP.md` — seven-phase plan: Phase 0 (CF migration), Phase 1 (framework decision gate), Phase 2 (live Substack mirroring via CF Workers Cron Trigger + D1, Events calendar), Phase 3 (IPFS resource migration — Pinata + R2), Phase 4 (C3PO embed + semantic search), Phase 5 (MCP server), Phase 6 (SIWE + content gating — three access tiers: public / member / patron), Phase 7 (Stripe + ETH donations + patron membership).

- **Framework decision gate (2026-05-14):** Phase 1 was designated a *decision gate* rather than a feature sprint — the choice of framework determines how Phases 2–7 are implemented, and committing to the wrong one creates painful mid-build technical debt. Three options analyzed: **Option A** — Astro hybrid mode (`output: "hybrid"` + `@astrojs/cloudflare` adapter): lowest migration cost, preserves 280 Markdown resource files and existing components, but static-first mental model may strain as dynamic features grow. **Option B** — bespoke CF Workers (Hono + HTMX): maximum CF-native control, streaming is first-class, no build step, but requires full content-layer migration to D1 and is a less familiar stack. **Option C** — SvelteKit + CF adapter: best DX for a dynamic-first site, mature CF adapter, but full component rewrite required. Decision is pending; the roadmap recommendation is: *if content continuity is the priority → Option A; if clean architecture for dynamic features is the priority → Option B or C.*

- **Open questions logged in ROADMAP.md:** Framework choice (Option A/B/C) — needed before Phase 2. Whether to migrate existing 280 Markdown resource files to D1 or keep Markdown for historical posts and add D1 only for new content. Pinata vs Filebase for IPFS pinning. Dynamic.xyz vs Privy for SIWE wallet widget (coordinate with .org to use the same provider). Whether PI membership data should live in a unified D1 database shared between .org and .io. Whether to issue a membership NFT or token for Phase 6b token gating.

---

## Session 5: Devlog System, Session Rituals, and Org Admin Infrastructure

*2026-05-14 · 14:30–18:56 PT*

**Tracks:** operations

- **Devlog system:** Added `data/devlog.json` (source of truth), `devlog_session.py` (writes ISO timestamp to `/tmp/protocolized_devlog_session_start.txt`), and `devlog_render.py` (renders `DEVLOG.md` from JSON). Backfilled Sessions 1–4 from git history and status log. Consistent with the C3PO and protocol-institute.org devlog pattern.

- **Session rituals (added to CLAUDE.md):** Startup: timestamp → `track.py status` → read status-vgr.md → check Substack sync activity (git log --grep=sync) → check CF branch divergence → check framework decision state → summarize. Wrap-up: devlog entry + devlog_render.py → status-vgr.md → CLAUDE.md updates → `npm run build` (if code changed) → git commit/push → `track.py end` → fill log-{id}.json → expenses render → Claude memory.

- **PI admin repo reference:** CLAUDE.md updated with a PI key/security policy banner pointing to `../admin/keys.md` and `../admin/security.md`. The `## Keys` section notes that no keys are currently in use; when CF Workers are added, all PI keys go through `../.env.keys` and `../admin/keys.md` — not `Code/.env.keys`. The admin repo (`Protocol-Institute/admin`, private) is the single source of truth for PI contributor expenses, key ownership, and security policy.

---

## Session 6: C3PO Link Box and Protocol Lexicon

*2026-05-19*

**Tracks:** c3po-integration, ux

- **C3PO link box (2026-05-19):** Added a beta-labeled link box to the top of the resources page sidebar (`src/pages/resources/index.astro`). Teal/coral styling; links to the deployed C3PO worker with a `?ref=protocolized-resources` query param for traffic-source tracking. Opens in a new tab. This is a surface entry point — the full service binding integration is planned for Phase 4.

- **Protocol Lexicon page (`/resources/protocol-lexicon`, 2026-05-20):** 561 terms compiled from the C3PO corpus triage plus an existing 46-term hand-curated Markdown file. Three tiers: 233 PI-coined terms, 320 PI-specific terms, 8 curated external terms. Static Astro page backed by `public/api/lexicon.json`. Features: spotlight card (random selection with daily shuffle via date seed), live search (debounced input against term + definition), A-Z index bar (jump anchors), two-column card grid, triage badge system, source links. Build script at `scripts/build-lexicon.py`: merges the triage CSV with the hand-curated Markdown and writes JSON. A separate resource entry (`src/content/resources/protocol-lexicon.md`) links the library to the lexicon page.

- **Lexicon triage completion:** 12 remaining terms triaged to close out the lexicon build sprint. Updated `status-vgr.md` with triage status and updated the session ritual in CLAUDE.md to reference the new lexicon infrastructure.

---

## Session 7: Cloudflare Pages Migration, R2 PDF Migration, and Hono Framework Decision

*2026-05-30*

**Tracks:** cloudflare-migration, framework, operations

- **CF Pages migration — Phase 0 complete (2026-05-30):** protocolized.io now serves from Cloudflare Pages under the PI org account (`7e8c7969b2464d23795c555bc6a32af8`). CF Pages project name: `protocolized-website`. Custom domains `protocolized.io` and `www.protocolized.io` active. GitHub Pages remains live as a dead-end fallback until manually disabled in repo settings.

- **R2 PDF migration:** All 82 PDFs and 4 EPUBs (353 MB) migrated from `public/resources/` to the R2 bucket `protocolized-resources`, served at `https://files.protocolized.io` via a custom R2 domain. 76 resource Markdown frontmatter `file:` fields rewritten from `/resources/filename.pdf` to `https://files.protocolized.io/filename.pdf`. Key incident: wrangler 4.x silently routes R2 writes to local miniflare storage when a `wrangler.toml` is present in CWD — all initial uploads went to `.wrangler/state/v3/` instead of CF. Fixed by re-uploading from `/tmp/` with `--remote` flag. Rule added to CLAUDE.md: always use `--remote` for `wrangler r2 object` and `wrangler d1 execute` commands.

- **Git history purge:** PDFs removed from the git tree with `git rm --cached`, then fully expunged from all commit history using `git-filter-repo --path public/resources/ --invert-paths`. Repo size: 353 MB → ~1 MB. Remote re-added after filter-repo removed it (expected behavior); force-pushed clean history.

- **Framework decision — Hono + HTMX (Phase 1 complete):** After reviewing the three options (Astro hybrid, Hono Workers, SvelteKit), chose **Option B: Hono + HTMX on CF Workers**. Rationale: the site's future feature set (streaming C3PO, semantic search, ETH auth, content gating) makes it fundamentally a dynamic web app, not a static magazine. Hono is CF-native, streaming is first-class, and a single coherent architecture avoids accumulating hybrid-mode complexity. ROADMAP.md Phases 0 and 1 marked complete; Phase 8 (Print Ops + ProtocolKit) added as a parallel track.

- **SoP content gap analysis:** Cross-checked 53 SoP research items against 287 protocolized.io resource files. Found 21 items missing from the library: 4 research essays, 5 Bridge Atlas podcast episodes (ep 2–5 + ep 1 already in library), 17 creative "pill" micro-works (fiction, video, game, generative art). Added to the `status-vgr.md` Upcoming backlog. Separately identified 7 items belonging on protocol-institute.org (SoP program history, alumni directory, corporate workshops, CC+ license, Symposium 2025 archive, Teaching Fellows list, Regional Pilots); written to `../website/sop-migration.md`.

- **Hono migration plan (`worker/PLAN.md`):** Full plan for replacing the Astro site with a CF Worker. D1 schema (single `resources` table), Hono JSX routes for all current pages, CSS strategy (copy Astro-compiled Tailwind output), content migration script (287 Markdown → D1), sync script dual-write strategy (Markdown + D1 during transition), and timeline targeting domain cutover before Monday 2026-06-02 8am UTC (next Substack cron run). Fallback: Astro CF Pages stays live; rollback = move custom domain back in CF dashboard.

---

## Session 8: C3PO Migration to PI Org + c3po.protocolized.io

*2026-05-31*

**Tracks:** cloudflare-migration, c3po-integration

- **C3PO migrated to PI org CF account:** The C3PO RAG assistant Worker was moved from the personal Cloudflare account to the Protocol Institute org account (`7e8c7969b2464d23795c555bc6a32af8`). C3PO assets (Pinecone index, model configs) migrated to PI infrastructure. DNS was already on Cloudflare from prior setup; no DNS changes required. This consolidates all PI compute and storage under the org account alongside CF Pages and R2 (already migrated in session 7).

- **c3po.protocolized.io subdomain live:** Custom subdomain `c3po.protocolized.io` configured on the PI org CF account, replacing the personal worker URL `c3po.vgr-702.workers.dev`. The Protocolized resources page sidebar C3PO link updated to the new URL with the `?ref=protocolized-resources` tracking parameter. Bot is now fully embedded as a PI-hosted service.

---

## Session 9: Hono Worker — Full Scaffold

*2026-05-31*

**Tracks:** cloudflare-migration, framework

- **Worker fully scaffolded:** All Hono CF Worker source files written for feature-parity with the Astro site. `worker/src/index.ts` wires 11 routes: `/`, `/about`, `/community`, `/magazine`, `/anthologies`, `/resources`, `/resources/:slug`, `/api/resources.json`, `/llms.txt`, `/rss.xml`, `/sitemap.xml`. Static assets (logo, lexicon HTML/JSON) served from `worker/public/` via the `[assets]` binding.

- **Hono JSX templates:** Five TSX component files implement the full UI in Hono JSX: `base.tsx` (HTML shell with sticky nav + footer, mobile menu), `home.tsx` (article carousel, audience pathway cards, featured resource grid, CTA strip), `resources.tsx` (full filter sidebar — type pills, media toggle, audience checkboxes, sort select — plus vanilla-JS client filter with URL-state sync), `resource.tsx` (detail page with breadcrumb, metadata bar, markdown body via `marked`, related resources), `static-pages.tsx` (about/community/magazine/anthologies). Design parity with Astro site: same Tailwind tokens, badge colors, component classes.

- **Migration script (`scripts/migrate-to-d1.py`):** Reads all 288 resource Markdown files, parses frontmatter with a zero-dependency YAML parser, emits batched SQL INSERT OR REPLACE statements, and runs them via `wrangler d1 execute`. Supports `--remote` flag for production import.

- **Worker infra:** `worker/package.json` (hono, marked, @tailwindcss/typography, wrangler), `worker/tsconfig.json` (jsxImportSource: hono/jsx), `worker/tailwind.config.mjs` (same tokens as Astro site), `worker/schema.sql` (resources table + 3 indexes), `worker/wrangler.toml` (account_id set; database_id = PLACEHOLDER pending D1 create). CSS compiled: `worker/public/style.css`. Key management policy documented in CLAUDE.md: PI org keys live in `../.env.keys` at org root.

- **Remaining before domain cutover:** (1) Copy static assets to `worker/public/` (logo, robots.txt, lexicon HTML/JSON). (2) Create D1 database and fill in `database_id` in wrangler.toml. (3) Run migration. (4) Local test with `wrangler dev`. (5) `wrangler deploy`. (6) Move `protocolized.io` custom domain from CF Pages → Worker in CF dashboard.

---

## Session 10: Phase 1 Complete — Worker Deployed

*2026-06-01 · 9:30–10:20am*

**Tracks:** cloudflare-migration, content-sync

- **D1 database created and populated:** `protocolized-resources` (id: `1b47f2d7-9c84-4078-a27a-2f3eea9f41b7`, WNAM region) created via wrangler. Schema applied with both tables: `resources` (288 rows migrated from Markdown) and `posts` (empty, ready for Phase 2 Substack mirror). Migration script ran in 6 batches, ~10 seconds total.

- **Hono Worker deployed to Cloudflare:** `protocolized-website.team-7e8.workers.dev` — all routes tested (200s across `/`, `/resources`, `/resources/:slug`, `/magazine`, `/about`, `/community`, `/anthologies`, `/rss.xml`, `/llms.txt`, `/api/resources.json`; 404 on unknown slugs). Two pre-deploy fixes: renamed `index.ts` → `index.tsx` (JSX requires .tsx extension for tsc) and added `skipLibCheck: true` (Hono JSX DOM event types conflict with `@cloudflare/workers-types`). Static assets copied to `worker/public/`. Pending manual step: move `protocolized.io` custom domain from CF Pages → Worker in CF dashboard.

- **Substack cover images backfilled into D1:** Discovered the Astro home page fetched OG images from Substack at build time — the Worker had no thumbnails in D1, so the home page showed none. Fix: `scripts/backfill-thumbnails.py` fetches `cover_image` for all 117 Substack posts via the paginated `/api/v1/posts` endpoint and writes to `resources.thumbnail` in D1. Single-batch SQL execution. Images now showing on the Worker home page. These are still substackcdn.com/S3 URLs; Phase 2 will mirror them to R2.

- **Phase 2 plan finalised:** Compared c3po’s Substack API access (paginated list fetch, `updated_at` change detection, Haiku enrichment, Pinecone output) with protocolized-website needs (D1 + R2 output). Decision: independent sync script with borrowed change-detection pattern, no cross-repo coupling. Backfill uses c3po’s existing `api_metadata.json` and `enriched_meta.json` as input (no re-fetching metadata). Fresh Substack export (138 posts, 2026-06-01) unzipped to `data/substack/`. Every post page will show a prominent “Read on Substack” link. Full plan in `plans/phase2-substack-mirror.md`.

---

## Session 11: Status Check — Domain Cutover Deferred

*2026-06-01*

**Tracks:** cloudflare-migration

- **Domain cutover deferred intentionally:** Decision made to keep `protocolized.io` on CF Pages until the Worker has full feature parity. The cutover itself is a 30-second manual step in the CF dashboard and is not a blocker for development. Confirmed GH Pages disabling and git history purge (removing PDFs from repo) were both completed in earlier sessions.

---

## Session 12: Phase 2 Complete — Posts Mirrored, Substack Links Internalized

*2026-06-01*

**Tracks:** cloudflare-migration, content-sync

- **117 Substack posts fully mirrored to D1 + R2:** `scripts/mirror-substack.py` reads c3po's `api_metadata.json` and export HTML files, mirrors images to R2, uploads body HTML to `posts/{slug}/body.html` in R2, and writes metadata to D1. Body HTML stored in R2 rather than D1 due to D1's 100KB SQL statement limit — D1 stores a `body_r2_key` pointer instead. State tracked in `data/mirror_state.json` for resumable runs. Two posts without export files (`irrigation-by-protocol-when-vineyards`, `the-overloaded-train`) fetched from the Substack API. Fix script (`fix-missing-body-r2.py`) patched 115 posts that had D1 rows without `body_r2_key` from earlier failed runs.

- **New Worker routes for magazine content:** `/magazine` queries D1 for all posts (ordered by date) and renders a card list with cover image, section badge, byline, and subtitle. `/p/:slug` fetches body HTML from R2 via the `FILES` R2 binding and renders it with Tailwind Typography prose styles. Falls back gracefully if body is missing. Prev/next navigation uses `previous_slug`/`next_slug` from D1. R2 bucket binding added to `wrangler.toml`.

- **All Substack clickthroughs eliminated:** Added `substackToInternalUrl()` helper in `static-pages.tsx` that detects `protocolized.summerofprotocols.com/p/{slug}` URLs and rewrites them to internal `/p/{slug}` routes. Applied throughout: homepage carousel cards, resource index cards, and resource detail page primary action all resolve to `/p/:slug` instead of opening Substack. Article resource cards now link directly to the post page, bypassing the resource detail page. &ldquo;View on Substack&rdquo; demoted to a small inline link in the post byline (author &middot; date &middot; View on Substack &uarr;).

- **Fixed Worker crash on `/magazine` and `/p/:slug`:** `getLatestPosts()` and `getAdjacentPosts()` use partial column SELECTs (no `enriched_categories`, `substack_categories`, or `authors`), but `parsePostRow()` called `JSON.parse()` on those columns unconditionally — causing `SyntaxError: &quot;undefined&quot; is not valid JSON`. Fixed by guarding all JSON parses with null checks and fallback empty arrays.

---

## Session 13: Domain Cutover, Sync Overhaul, Books Section

*2026-06-09*

**Tracks:** cloudflare-migration, content-sync, ux

- **`protocolized.io` now served by the Hono Worker.** The site had been on GitHub Pages (4 A records at 185.199.x.x) with Cloudflare proxying in front — the CF Pages project existed but was not receiving traffic. To cut over: deleted the 4 GitHub Pages A records in the CF DNS tab, then added `protocolized.io` and `www.protocolized.io` as custom domains on the Worker in the CF dashboard. CF Pages project remains as an instant rollback (30-second domain flip), but the Astro static build no longer serves live traffic.

- **Homepage carousel was querying the wrong table.** `getLatestArticles()` queried `resources WHERE type = 'article'` — those are research library entries, not magazine posts. The carousel was either empty or showing stale library articles. Fix: home route now calls `getLatestPosts()` against the `posts` table; `home.tsx` updated to accept `Post[]` instead of `Resource[]` and render `cover_image`/`subtitle` fields.

- **Three changes make the sync pipeline end-to-end:** (1) `deploy.yml` replaced the old GitHub Pages workflow with a Worker deploy (`npm run deploy` from `worker/`). (2) `sync-substack.py` now dual-writes: after creating a Markdown file for each new post, it calls the Substack API to fetch body HTML and cover image, mirrors both to R2, and writes metadata to D1 — gated on `CLOUDFLARE_API_TOKEN` being present so local runs still work. (3) `CLOUDFLARE_API_TOKEN` added as a GitHub Actions secret via `gh secret set`. Three posts that had accumulated since the last D1 write (Jun 1, 3, 9) were backfilled manually via a one-time `add-new-posts.py` script (since deleted).

- **New `/books` section with index and detail pages.** D1 `books` table: `slug`, `title`, `subtitle`, `editor`, `date`, `description`, `body` (markdown), `cover_image`, `url`, `file` (R2 PDF), `toc` (JSON array of `{title, author?, url?}`), `contributors` (JSON), `tags` (for related-resources query), `sort_order`, `published`. Index page: 2–3 col grid with 2:3 cover placeholder, clipped description. Detail page: cover + meta left, body/ToC/contributors/related resources right; download button when `file` or `url` present. ToC entries link to internal `/p/:slug` routes where stories are already mirrored. Four books seeded: *The Protocol Reader* (published), *Terminological Twists*, *The Librarians*, *Ghosts in Machines* (all published with full ToC and contributors); *Bridges* stub unpublished. Books added to nav and footer.

---

## Session 14: Hono Migration Audit, Series Navigation, Jamverse Integration

*2026-06-10*

**Tracks:** cloudflare-migration, ux, framework

- **Three features missing from the Hono Worker were identified and restored:** (1) **Protocol Lexicon page** (`/resources/protocol-lexicon`) was 404-looping — the Worker scaffold had a comment saying it would be served as a static asset, but no static HTML was ever created and the route redirected to itself. Fixed by creating `worker/src/html/lexicon.tsx`: Hono JSX component that server-renders all 566 term cards from `worker/public/lexicon.json` (imported at build time via `resolveJsonModule: true`), with a spotlight card that fetches `/lexicon.json` client-side and DOM-based search. A trailing-slash redirect was also needed (`/resources/protocol-lexicon/` → canonical). (2) **Sitemap** was frozen at scaffold time and missing 120+ URLs: all `/p/:slug` posts, `/books` and `/books/:slug`, and `/resources/protocol-lexicon`. Sitemap route now queries D1 for all three tables in parallel and emits 421 URLs. (3) **`/api/lexicon.json`** path had moved to `/lexicon.json` during migration — added a 301 redirect for backward compatibility.

- **Series reading navigation scaffolded for four story cycles that form the Jamverse extended universe at jamverse.protocolized.io.** Architecture: two new columns on the `posts` D1 table (`series_slug TEXT`, `series_position INTEGER`) with a covering index. Each story cycle is registered as a book in the `books` table (4 new entries: Trainverse / Sachin Benny, Legends &amp; Ledgers / Elizabeth Maher, Zoothesia / Spencer Nitkey, Stockton Chronicles / Randy Lubin). A new `getSeriesContext()` DB helper runs 3 parallel D1 queries — book title+TOC, prev post, next post by position — and falls back to the book TOC for stories not in D1 (e.g. external Randy Lubin stories). Post pages with `series_slug` set receive a compact `SeriesNav` component rendered at both top and bottom: `&lt;&lt; prev | ↑ Series Title (Part N of M) | next &gt;&gt;`. Breadcrumb updates to `Home › Books › {Series} › {Title}` for series posts. 12 posts tagged with series data via D1 UPDATE.

- **The Caucus and Joan Henry vs the Algorithm are published on Randy Lubin's site, not yet on the Protocolized Substack.** Rather than breaking the series reading experience with external redirects, two internal placeholder pages were created (`/p/the-caucus`, `/p/joan-henry-vs-the-algorithm`) with full series navigation and a styled &ldquo;Coming soon to Protocolized&rdquo; card linking out to randylubin.com. A new `is_placeholder INTEGER DEFAULT 0` column on posts controls three behaviors: (1) placeholder posts are excluded from the magazine feed and sitemap; (2) `post.tsx` shows the coming-soon card instead of body content; (3) `sync-substack.py` changed from `INSERT OR REPLACE` (delete+insert, wiped all columns) to `INSERT ... ON CONFLICT(slug) DO UPDATE SET` listing only content fields — this preserves `series_slug`, `series_position`, and resets `is_placeholder = 0` when the real Substack post arrives. No manual steps needed when those stories eventually publish.

- **PR #1 submitted to Protocol-Institute/jamverse** replacing all 14 story URLs across 7 HTML files. 12 Substack URLs (`protocolized.summerofprotocols.com/p/*`) replaced with `protocolized.io/p/*`; 2 Randy Lubin URLs (`randylubin.com/fiction/...`) replaced with the new internal placeholder pages. The `devlog.html` in jamverse was left unchanged — it contains a text-only historical reference to randylubin.com, not a navigation link. Sachin Benny (lead dev on jamverse) set as PR reviewer.

---

## Session 15: Inbox System, Book Covers, Books Category Tag

*2026-06-12*

**Tracks:** operations, ux

- **Added `inbox/` as a gitignored drop zone for files Venkat wants processed between sessions** (covers, PDFs, content, etc.). CLAUDE.md session-start checklist updated: step 3 is now &ldquo;scan `inbox/` and handle anything present.&rdquo; The inbox is not committed — files are processed (uploaded to R2, etc.) and recorded in the session wrap-up, then left for manual cleanup.

- **Three cover images were processed from inbox and uploaded to R2** at `covers/{slug}.jpg` (served at `files.protocolized.io/covers/`): `ghosts-in-machines.jpg`, `the-librarians.jpg`, `terminological-twists.jpg`. D1 `books` table updated with `cover_image` URLs for all three. The-protocol-reader and the 4 Jamverse series books still have no cover.

- **Added a `category` column to the D1 `books` table** (`TEXT NOT NULL DEFAULT 'fiction'`) via `ALTER TABLE`. `the-protocol-reader` set to `'nonfiction'`; all others default to `'fiction'`. Schema updated in `schema.sql`; TypeScript updated in `db.ts` (`Book` interface, `BookRow`, `parseBookRow`). UI: a small pill badge appears next to the title on the books index card and in the metadata row on the book detail page. The field is open-ended — future nonfiction books just need `category = 'nonfiction'` set on insert.

---

## Session 16: ePub Downloads, Book Thumbnails, Inbox Policy

*2026-06-12*

**Tracks:** operations, ux

- **Four books now have downloadable ePubs served from R2 at `files.protocolized.io/epubs/{slug}.epub`:** *Ghosts in Machines*, *The Librarians*, *Terminological Twists*, and *The Protocol Reader*. Files uploaded via `wrangler r2 object put --remote` with `content-type: application/epub+zip`. D1 `books.file` field set for all four. The Substack collections placeholder URL (`protocolized.summerofprotocols.com/p/collections`) and the SoP URL on Protocol Reader were nulled out — book pages will only link to locally served files or real retail buy links, never to Substack. The `url` field is reserved for future retail links (e.g. Amazon, Bookshop.org).

- **The single CTA on book detail pages was replaced with two independent buttons.** Previously the logic collapsed `file` and `url` into a single link (file took priority). Now: if `book.file` is set, a primary &ldquo;Download ePub&rdquo; / &ldquo;Download PDF&rdquo; button is shown (label auto-detected from extension; `download` attribute forces browser download rather than inline open). If `book.url` is set, a secondary &ldquo;Get the book &rarr;&rdquo; button is shown as an external link. Each appears independently, so books with only a file, only a URL, or both are all handled correctly without extra logic.

- **The /books index cards were redesigned from tall portrait cards to compact horizontal thumbnail cards.** Previously each card was `flex flex-col` with an `aspect-[2/3]` image container — on a 3-column grid, the cover dominated the card at ~450px tall. Now each card is a horizontal row: a small `w-20 h-28` (sm: `w-24 h-36`) cover thumbnail on the left, title/subtitle/blurb text on the right. Grid reduced from `lg:grid-cols-3` to max `sm:grid-cols-2`. Detail pages retain the original `lg:w-64` large cover.

- **Established and documented a formal inbox processing policy in CLAUDE.md.** Rule: after handling any file from `inbox/`, move it to `inbox/.processed/` immediately — never leave processed files in the inbox root, never delete from `.processed/` (it is a local-only record; the directory is gitignored). Files with no clear action are left in inbox and flagged in the session summary. The policy was triggered by processed cover images from Session 15 being left in the inbox root.

---

## Session 17: Masthead, mixed carousel, PDF covers, branding cleanup

*2026-06-14*

**Tracks:** ux, framework, operations

- **Added the site name and tagline to the nav bar in `base.tsx`**, making it appear on every page. The logo link now shows the Protocolized mark image + &ldquo;Protocolized&rdquo; in Instrument Serif (`text-xl`) + &ldquo;The Protocol Institute media hub&rdquo; in a smaller italic serif below. This is the single canonical masthead — no per-page duplication.

- **Replaced the magazine-only carousel with a 4-source round-robin**: latest 3 magazine posts, latest 2 YouTube videos, 2 random archive PDFs, 1 random book. Sources are interleaved (M→Y→A→B→M→Y→A→M) so all types always appear. Each slide has a source badge overlaid on the image: teal for magazine, red for YouTube, coral for archive, grey for book. Captions: &ldquo;Latest from magazine&rdquo;, &ldquo;Latest from YouTube channel&rdquo;, &ldquo;Resource Archive spotlight&rdquo;, &ldquo;Book spotlight&rdquo;. Archive and book slides are randomly sampled on each page load. Unified `CarouselItem` type in `home.tsx`; `buildCarouselItems()` handles interleaving.

- **New `worker/src/youtube.ts` fetches the Protocol Institute YouTube channel RSS feed** (`channel_id=UCcNZ6wTbeeAJ-O_OIhs2j3A`, i.e. `@protocol-institute`) at Worker request time. Uses `cf: { cacheTtl: 3600, cacheEverything: true }` to edge-cache the RSS for 1 hour — no API key required, no D1 writes. Video thumbnails come from `i.ytimg.com/vi/{id}/hqdefault.jpg` (free, no auth). The parser uses regex splits on `&lt;entry&gt;` tags; no DOM parser needed in Workers.

- **New script `scripts/generate-pdf-covers.py` renders page 1 of each PDF resource as a JPEG** using PyMuPDF (fitz). For each resource with `file LIKE '%.pdf'`: downloads from `files.protocolized.io`, renders at 900px wide, uploads to R2 at `covers/{slug}.jpg`, updates D1 `thumbnail` field. All 72 PDFs processed in one run (0 failures). Thumbnails now live at `files.protocolized.io/covers/{slug}.jpg`. The script auto-loads `CLOUDFLARE_API_TOKEN` from `../admin/.env.keys` if not in env; skips already-thumbnailed resources by default; supports `--all` and `--slug` flags.

- **Added `getRandomArchiveResources(db, limit)` and `getRandomBooks(db, limit)` to `db.ts`**. Archive query: `WHERE file LIKE '%.pdf' AND thumbnail IS NOT NULL ORDER BY RANDOM()`. Books query: `WHERE published = 1 AND cover_image IS NOT NULL ORDER BY RANDOM()`. D1 supports `RANDOM()` natively; no application-side shuffle needed.

- **Fixed carousel column clipping at intermediate viewport widths.** Root cause: `lg:w-5/12 + lg:w-7/12 = 100%` but the `gap-16` (64px) between columns was additive, pushing the carousel past the container edge. Fix: carousel column changed from `lg:w-7/12` to `flex-1 min-w-0`; `min-w-0` added to both the flex container and the left column. The carousel now correctly takes the remaining space after the left column and gap.

- **Simplified the hero left column**: removed &ldquo;Accelerating Order.&rdquo; subheadline, replaced body copy with inline-linked media hub description (&ldquo;Protocolized is the media hub for the Protocol Institute. Explore our research archive, our magazine (also available on Substack), YouTube channel and book collection.&rdquo;), removed both CTA buttons. All five link targets wired: Protocol Institute (external), /resources, /magazine, Substack (external), /books.

- **Community page stripped down to Discord only.** Nav and footer label changed from &ldquo;Community&rdquo; to &ldquo;Discord&rdquo; (slug `/community` unchanged). YouTube section, Events section, and footer note removed. Page title/h1 updated to &ldquo;Discord&rdquo;. Discord invite URL updated sitewide to `discord.gg/Z3fgsW8D4s` (was `Aj5FbGsNYV`).

- **Fixed three wrong URLs that were consistent across the codebase:** (1) Protocol Institute link was `protocolsociety.org` in About page and footer — corrected to `protocol-institute.org` everywhere. (2) YouTube handle was `@protocolized` throughout — corrected to `@protocol-institute`. (3) Discord invite was stale — updated to `Z3fgsW8D4s` in all files (base.tsx, home.tsx, static-pages.tsx, index.tsx).

---

## Session 18: Nav cleanup, resource metadata audit, banner generation

*2026-06-14*

**Tracks:** ux, operations

- Replaced the About nav link with YouTube (external, opens new tab). About page collapsed to a single paragraph with two inline links (Protocol Institute homepage + About page). Homepage lost three sections: Featured Resources (redundant with carousel), Protocolized Magazine CTA, and social-links strip. Quick Start Pages section renamed from “Where do you want to start?”. Footer replaced entirely with a single slim row: copyright left, `Protocol Institute | llms.txt | RSS feed` right. All changes live in `base.tsx`, `home.tsx`, `static-pages.tsx`, and `index.tsx`.

- Full pass through all 288 resource Markdown files. Found three classes of error: (1) 22 files with cover-page copyright boilerplate as description (“Printed in the United States of America…”) — replaced with substantive per-paper descriptions. (2) 4 case files (Fire Protocols, E2EE/ActivityPub, Plurality in Practice, Shoreline Adaptations) with garbled no-space PDF extraction artefacts — descriptions reconstructed from the embedded CONCEPT/TARGET text. (3) Two resources with wrong titles/authors: Steiert (“Summer of Protocols Research: Steiert” → “Protocols in (Emergency) Time”, author Olivia Steiert), Lang (“Summer of Protocols Research: Lang” → “Standards Make the World”), and “The Unreasonable Sufficiency of Protocols” (author corrected to Rao, Beiko, Stark, Van Epps, Aue, Ryan). Duplicate `steiert-1` entry deleted from Markdown and D1. All fixes applied to D1 via batch SQL. Script `scripts/fix-resource-descriptions.py` handles the Markdown side.

- New script `scripts/generate-banners.py` creates 1200×600 JPEG composites for PDF resources. Layout: teal left panel (390px, #0F6E56) with the existing `covers/{slug}.jpg` thumbnail centred on it + Gaussian drop shadow; off-white right panel with resource type badge (Calibri 13pt), title (Georgia 40–28pt auto-sized, word-wrapped), and italic authors (Georgia 18pt) vertically centred as a block. Year and Protocolized wordmark pinned to bottom. Generated 71 banners, uploaded to R2 `banners/{slug}.jpg`, D1 `thumbnail` updated. Resource detail page (`resource.tsx`) now renders the banner at aspect-[2/1] above the Download CTA. The same thumbnail flows into the carousel for archive spotlight items. Books and magazine posts do not yet have banners — tracked as next-session work.

---

## Session 19: c3po pipeline, full resource enrichment, ProtocolKit, living-document type

*2026-06-15*

**Tracks:** content-sync, framework, operations

- Wrote `c3po/plans/resource-pipeline.md` formalising the architecture: c3po owns fetching, enrichment (Haiku summaries, categories, speakers), and Pinecone indexing; protocolized-website is a downstream client that reads from c3po's `sources/*/enriched_meta.json` handoff files and writes resource Markdown + D1. Updated c3po CLAUDE.md with the rule. Three sync scripts now implement the pattern: `sync-youtube-resources.py`, `sync-pdf-resources.py`, `sync-substack-resources.py`.

- Built `scripts/sync-youtube-resources.py`. Reads c3po `enriched_meta.json` (Haiku summaries, speakers, categories, key_concepts), fetches real upload dates via yt-dlp batch (cached in `scripts/.yt-date-cache.json`), uploads YouTube thumbnails to R2 `covers/yt-{id}.jpg`. Updated 88 existing resources and created 3 new ones. Replaced boilerplate descriptions with concrete 2-sentence summaries; speakers become `authors`; series + categories + key_concepts become searchable tags. D1 synced to 294 resources.

- Built `scripts/sync-pdf-resources.py`. Surgical update (not full rewrite): replaces description with c3po Haiku summary, merges c3po categories into existing domain-specific tags (preserving `blockchain`, `climate`, etc. that aren't in c3po's vocab). Many descriptions were OCR garbage or single-line boilerplate — now properly authored. 2 unmatched PDFs flagged: 57-KIM (ProtocolKit compiled collection) and durable-ai-adoption (added separately as living-document resource).

- Built `scripts/sync-substack-resources.py`. Policy: the resource library is the full PI content catalogue — Articles, Fictions, Obliquities, and editorial all belong. Joined c3po `enriched_meta.json` + `api_metadata.json` (date, section, bylines) to update 114 existing resource files: real author names replacing the old 'Protocolized' placeholder from the RSS sync script, type corrected to `fiction` for Fictions-section posts, c3po summaries as descriptions, merged tags. Created 15 new stubs: 4 real missing posts (backfilled to D1 in Session 12 but never Markdown-created), 10 older export slugs (date `1970-01-01` sentinel for cleanup), 1 from D1 fallback (centaur-fiction-with-stanley-chan, not yet enriched in c3po). D1 synced to 310 resources.

- Built `scripts/generate-book-banners.py` — same 1200×600 teal two-panel composite as PDF resource banners but using `cover_image` URL rather than PDF render. Added `banner` column to D1 books table; generated 4 book banners (Protocol Reader, Terminological Twists, The Librarians, Ghosts in Machines). Carousel updated to use `b.banner ?? b.cover_image`. Magazine posts in carousel now show bottom gradient overlay + author name + section label in CSS — no R2 work, applies to all future posts automatically.

- Added ProtocolKit as a book (nonfiction, sort_order=0, alongside Protocol Reader). Binder image fetched from summerofprotocols.com/kit, converted PNG→JPG, uploaded to R2 `covers/protocol-kit.jpg`. Banner generated. D1 body field contains the limited edition note + link to Protocol Reader. `url` set to the Google Form request link (not the SoP page, which will redirect back here). Added `cta_label` column to D1 books — ProtocolKit shows 'Request the Kit →'; all other books fall back to 'Get the book →'. This pattern generalises to future books needing custom CTAs.

- Added `living-document` to the type enum (config.ts), badge system (teal-green #E8F5F0/#1A5C42, static-pages.tsx + resources.tsx), and banner label map. Captures versioned resources that exist as maintained live documents with optional PDF archival snapshots — distinct from static papers. First use: *Durable AI Adoption* (SIGP4B guide, v0.5 May 2026), served live at `ai.protocolized.dev` with R2 PDF as archival snapshot.

- Cross-referenced the 94 YouTube video resources in the library against c3po's enriched_meta (91 videos). Found 6 in the library with no c3po entry — all pre-programme or ungrouped channel videos (Atoms/Institutions/Blockchains, Punk/Folk/Myth, Lightning Network, SCP Narrative Protocol, Office Hours 0, Town Hall 2023). Documented with ingest instructions at `c3po/sources/youtube/missing-videos.md`.

---

## Session 20: New Nature Special Feature + Type Cleanup + SEO Overhaul

*2026-06-22*

**Tracks:** content-sync, framework, operations

- Removed `working-paper` from the resource type enum entirely (all 3 items reclassified). Added two new types: `handout` (amber badge, #FEF3E2/#7A4A00) for short reference documents not deserving full paper status; `special-feature` (teal filled badge, #0F6E56/white) for long-form hosted content published on this site rather than Substack. Reclassifications: Lang "Standards Make the World" + Steiert "Protocols in Emergency Time" → paper; Schroff 2-pager + Kafka Index (Nadia) + Protocol Watching Handout → handout. Fixed missing `living-document` badge in Astro fallback (BadgeType.astro). All badge configs updated in both Worker (static-pages.tsx, resources.tsx, resource.tsx) and Astro (BadgeType.astro, Resource.astro, index.astro). D1 updated via direct SQL for reclassified items.

- First entry in a new content category: special features are long-form essays hosted directly on protocolized.io, not mirrored from Substack. Built `worker/src/html/feature-new-nature.tsx` — a self-contained Worker page with the site shell, a teal feature header with inline "Special Feature" badge, Lora body text, a teal-styled formula box, Evil Twins comparison table, slide image carousel (22 slides, vanilla JS), lazy-loaded images, and a Related Resources footer linking to the PDF, YouTube, and a related article. All assets uploaded to R2 under `features/new-nature/` (7 whiteboard/photo images + 22 slide PNGs + slides.pdf at `features/new-nature-slides.pdf`). Route added at `/features/new-nature` in index.tsx. Two resource entries: `new-nature-essay` (type: special-feature, featured: true) linking to the page; `new-nature-slides` (type: handout) linking to the PDF. Slides PDF + essay pointer dropped in c3po `data/pdfs/` for future embedding ingestion. D1 now has 313 resources.

- Base component previously hardcoded `twitter:card=summary` and emitted no `twitter:image`. Now conditionally switches to `summary_large_image` and emits `twitter:image` when `ogImage` is set — applies sitewide to any page that passes an image. Feature page uses `slide-14.png` ("So... What is New Nature?" concept map) as its OG/Twitter card image.

- **Critical fix:** robots.txt pointed to `/sitemap-index.xml` (old Astro default, 404 on Worker) — corrected to `/sitemap.xml`. Google's crawler was likely failing to discover the sitemap entirely. **Sitemap enriched:** bare `&lt;loc&gt;` entries replaced with full entries including `&lt;lastmod&gt;` (actual resource/post dates from D1), `&lt;changefreq&gt;`, and `&lt;priority&gt;`. Homepage at 1.0, posts + special features at 0.8, resources at 0.6. `/features/new-nature` added to sitemap. **Structured data:** WebSite + SearchAction JSON-LD on homepage (enables Google sitelinks search box); BreadcrumbList JSON-LD on post pages alongside Article schema — series-aware (Home > Books > Series > Title vs. Home > Magazine > Title). **Meta:** added `og:site_name` sitewide; post meta descriptions guaranteed non-empty (fallback: "Title — published on Protocolized"). Base component type updated to accept `object | object[]` JSON-LD.

---

## Session 21: Series Nav Fix (Legends & Ledgers Ch. 3) + Reusable Series-TOC Script

*2026-07-18*

**Tracks:** content-sync, operations

- A working-tree change to `worker/src/html/feature-new-nature.tsx` removing the "Money Matters" section (funding/budget paragraph, slide-27 and slide-28 figures, support-page link) had been sitting uncommitted since Session 20. Reviewed the diff, confirmed it was an intentional content edit rather than accidental loss, and committed it. No functional change to the Worker beyond the essay body content.

- Elizabeth Maher's third Legends &amp; Ledgers story, "The Big Man," published on Substack 2026-06-12 and was already mirrored into the `posts` table and live at `/p/the-big-man` — but it never got series navigation. Root cause: the original series wiring (Session 14) tagged posts with `series_slug`/`series_position` via one-off `wrangler d1 execute` commands run directly against production, with no script or migration file to re-run for later chapters. Any story published after that initial pass would silently lack series nav unless someone remembered to hand-write another UPDATE. Confirmed via direct D1 query that only `all-you-can-do-here-is-leave` (position 1) and `troll` (position 2) carried the series tag; `the-big-man` had both fields `NULL`. Fixed by setting `series_slug='legends-and-ledgers'`, `series_position=3` on the post, and appending the corresponding entry to `books.legends-and-ledgers.toc` (the JSON array `getSeriesContext` reads for both `totalParts` and TOC-fallback prev/next links — see `worker/src/db.ts`). Verified live: the post now renders "Part 3 of 3" with working prev/next links in both directions.

- Since the series-wiring step has now bitten twice (undocumented at seed time, then silently skipped for a later chapter), wrote a script that makes it a repeatable, reviewable operation instead of hand-written SQL. Given `--book` and `--post` slugs, it reads the current `books.toc` and the post's row via `wrangler d1 execute --json`, infers title/author/position when not passed explicitly (author defaults to the last existing TOC entry's author; position defaults to `len(toc)+1`), and applies both the TOC append and the post's series fields in a single SQL file via wrangler. Refuses to run if the post already carries a `series_slug`, so it can't double-add a chapter. This is the pattern to reach for whenever a new chapter goes into any of the 4 Jamverse series (Trainverse, Legends &amp; Ledgers, Zoothesia, Stockton Chronicles) going forward — no more direct production UPDATEs for this.

---

## Session 22: Fiction/Nonfiction Publication Split — Segregation Phases 0-3

*2026-08-17*

**Tracks:** framework, operations

- Bumped `hono` 4.7.0&rarr;4.12.33 in `worker/`, resolving 8 npm audit advisories flagged after an exe.dev VM install. Lockfile-only change, no code touched &mdash; verified via `tsc --noEmit` and `wrangler deploy --dry-run` in the original PR description. The remaining 7 advisories are dev-toolchain-only (wrangler/tailwind, never in the deployed bundle) and were deliberately left for a separate PR since fixing them requires a wrangler major bump with a breaking peer-dependency change.

- Protocolized (this site + its original Substack) is splitting into a **nonfiction publication** that keeps this domain, name, and the original Substack, and a **new fiction publication** (working name "Monstrous Times," own domain TBD &mdash; deliberately not hardcoded anywhere in code). The existing Jamverse project (jamverse.protocolized.io, separate repo) is not itself the new pub but will become a subdomain of it. Decision: **segregate now, decommission later** &mdash; fiction content stays live at its current URLs until Monstrous Times has a real destination; this session's work makes the codebase ready to flip a switch later, without changing anything visible today.

- Three parallel Explore passes over the Worker, the Astro fallback, and the sync scripts found that "is this fiction" was an emergent property of three uncoordinated fields &mdash; `posts.section = 'Fictions'` (61 posts), `resources.type = 'fiction'` (65 resources), and `books.category = 'fiction'` (8 of 10 books) &mdash; plus `posts.series_slug` joined to fiction books via `getSeriesContext`. Every list-producing route in the live Worker (`/`, `/magazine`, `/books`, `/resources`, `/sitemap.xml`, `/rss.xml`, `/llms.txt`, `/api/resources.json`, the homepage carousel) was unfiltered by any of these fields. The two automated ingestion paths (`sync-substack.yml` daily cron, `sync-resources-d1.yml` on push) were also completely type-agnostic &mdash; they would keep pulling fiction content in indefinitely if any were ever posted to the original Substack again, with zero code change required. The Astro fallback pages are confirmed dead in CI (nothing builds/deploys them), but `src/content/resources/*.md` is not dead &mdash; `migrate-to-d1.py` globs and ingests every file there unconditionally into the live D1 the Worker reads from.

- Reclassified 3 Jamverse meta/announcement posts (`jamverse-jam`, `jamverse-live`, `jamverse-jam-contest-closes-today`) from `section='Protocolized'` to `'Fictions'`, per Venkat's call that Jamverse meta content moves with fiction while the `Obliquities` section (Rao's speculative nonfiction essays) stays. While auditing anthology-tagged resources, found `ghosts-in-machines` and its epub variant were mistyped `type='article'`/`'paper'` despite being the fiction anthology itself (confirmed via cross-reference against the `books` table, where `ghosts-in-machines` is `category='fiction'`) &mdash; corrected to `type='fiction'` in both D1 and the source Markdown frontmatter (5 files total), so a future `migrate-to-d1.py` run won't revert it. A broader audit of ~45 nonfiction items tagged `fiction` (talks, editorials, Rao's Obliquities essays discussing fiction as a topic) confirmed the `fiction` *tag* is used loosely as a topic marker and is **not** a reliable classification signal &mdash; only `type`/`section`/`category` are authoritative. New single-source-of-truth module: `worker/src/fiction.ts` (TypeScript) and `scripts/fiction_classification.py` (Python, mirrors the same constants) so the Worker and the sync scripts agree on the boundary.

- New D1 table `fiction_redirects` (slug &rarr; destination URL, kind, currently empty) is the redirect source of truth once fiction moves &mdash; deliberately a per-slug table rather than a single base-URL substitution, since Jamverse-branded content and standalone fiction pieces will likely route to different destinations once Jamverse becomes a subdomain of Monstrous Times. Critically, it's decoupled from the content tables (`posts`/`resources`/`books`) so redirects keep working even after those rows are eventually deleted in Phase 4. New env var `FICTION_SEGREGATION_ACTIVE` in `worker/wrangler.toml` (currently `"false"`) gates every fiction-touching query in `worker/src/db.ts` (`getAllResources`, `getAllBooks`, `getLatestPosts`, `getRandomArchiveResources`, `getRandomBooks`, `getRelatedResources`, `getAdjacentPosts`, `getAnthologies`) and every route in `worker/src/index.tsx` that touches them, plus direct-access routes `/p/:slug`, `/resources/:slug`, `/books/:slug` which check `fiction_redirects` before falling through to normal lookup. Verified locally via `wrangler dev --remote` against live production D1 in both flag states: flag `true` &rarr; sitemap drops from 471 to 331 URLs with zero fiction slugs present, `/anthologies` 301s (it's entirely fiction-branded copy, so there's nothing left to show once fiction is excluded), a manually-inserted test `fiction_redirects` row correctly 301s `/p/jamverse-jam`; flag `false` &rarr; output is byte-for-byte consistent with today's production behavior (471 URLs, 70 fiction resources present, fiction framing intact in `/llms.txt` copy). Zero visible change shipped to production this session.

- `sync-substack.py` and `sync-substack-resources.py` now print a loud (non-blocking) warning if they ever encounter a `Fictions`-section post, since post-fork this should never happen on the original Substack. Deliberately a warning, not a hard fail &mdash; a taxonomy edge case shouldn't silently drop legitimate content from an automated cron run. `sync-substack-resources.py`'s warning is deduplicated per section per run (not per slug) since the existing 61+ fiction posts get re-processed on every manual run of that script by design (no skip/filter logic exists), so a naive per-slug warning would have been unusably noisy.

- New `scripts/export-fiction-bundle.py` queries D1 for all fiction posts/resources/books, downloads every referenced R2 asset (post body HTML, cover images, resource files/thumbnails, book covers/banners/epubs) over plain HTTP from `files.protocolized.io` (simpler than invoking `wrangler r2 object get` per-file), and writes a self-contained `manifest.json` + assets directory, zipped. Ran once now as a baseline: **64 posts, 70 resources, 8 books, 129 R2 assets** &rarr; `exports/fiction-bundle-2026-08-17.zip` (193MB, gitignored &mdash; a handoff artifact, not a repo asset). Documented as "re-run immediately before the actual cutover" so the handoff bundle stays fresh.

- Flipping `FICTION_SEGREGATION_ACTIVE` to `"true"` in production, populating `fiction_redirects` with real destination URLs, deleting fiction rows from D1, and removing fiction Markdown from `src/content/resources/` all wait until Monstrous Times' domain (and Jamverse's subdomain destination) actually exist. Full runbook is in CLAUDE.md's new "Fiction/Nonfiction Split" section. Two items are flagged for Venkat's explicit call rather than auto-decided: the post `what-is-protocol-fiction` (left nonfiction &mdash; it's editorial about fiction, not fiction itself) and whether the ~45 tag-only "fiction" items found during the Phase 0 audit need any further cleanup.

---

## Session 23: Substack Section Drift Repair + Resource Filter URL State

*2026-09-02*

**Tracks:** content-sync, framework, ux

- The per-post Substack endpoint (`/api/v1/posts/{slug}`) returns `section_id` but **not** `section_name`. The sync did `data.get("section_name") or "Protocolized"`, so every post mirrored since the Worker-era sync began was filed under the literal default. Because &quot;Protocolized&quot; is itself a real section, the misfiling produced plausible-looking data and never surfaced. The bulk archive listing *does* carry `section_name` — which is why the original 2026-06 export and c3po's cached metadata were both correct, and why the `resources` side (fed by c3po) stayed right while the `posts` side silently drifted. That asymmetry is the whole bug.

- Drift ran back to 2026-06-12 (`the-big-man`), not just the two posts noticed at session start. Six were fiction carrying `section='Protocolized'`, so `isFictionPostSection()` did not recognize them: the Phase 2 warning never fired for any of them, and at Phase 4 cutover the fiction filter would have leaked all six onto the nonfiction site. Eight more were nonfiction wearing the wrong section badge on post pages, the magazine list and the carousel. The remaining three were the deliberate Phase 0 Jamverse overrides. **Lesson for future guardrails:** a check keyed on a field is only as good as the field's ingestion path — the Phase 2 warning was correct code reading corrupt input.

- Added `SUBSTACK_SECTION_BY_ID` to `scripts/fiction_classification.py`: `333103=Obliquities`, `333105=Fictions`, `333110=Articles`, `null=Protocolized`. Map derived from the live API and independently cross-validated against c3po's cached archive metadata — 134 posts, zero disagreements. Both sync scripts now call `resolve_section()`. An unrecognized `section_id` prints a warning and falls back, rather than silently defaulting: a new Substack section will announce itself instead of quietly poisoning the data again.

- The three Jamverse announcement posts were moved to `Fictions` in Phase 0 as an editorial call; Substack still reports them as Protocolized/Obliquities, so the corrected sync would have reverted them on the next run. `SECTION_OVERRIDES` pins them. Critically, the override is applied *only* to post routing: the first implementation let it flow through `map_type(section)` in the resources sync, which would have retyped three announcements as `type: fiction` in the library. `resolve_section(..., apply_overrides=False)` now separates the two meanings — **which publication a post travels with** is a different question from **what kind of thing it is**, and conflating them corrupts the resource type enum. Resources dry run after the split: 0 created, 0 updated, 139 unchanged.

- Fictions 64&rarr;70, Articles 48&rarr;52, Obliquities 6&rarr;10, Protocolized 18&rarr;4. The three Jamverse overrides were correctly excluded from the backfill (already at their intended value). Verified live: `/p/the-dismantling` badges *Fictions*, `the-crooked-timber-of-ai` *Obliquities*, `jamverse-jam` still *Fictions*. Zero remaining mismatches between `resources.type='fiction'` and `posts.section`. The fiction filter would now exclude 70 posts at cutover versus 64 before.

- `the-caucus` and `joan-henry-vs-the-algorithm` 404 on the Substack API (unpublished or deleted) and have no `resources` row. Both already carry `section='Fictions'` from the original export, which is correct, so they were left untouched rather than guessed at.

- &quot;The Dismantling&quot; (2026-08-26, Elizabeth Maher) had `series_slug = NULL` despite being the series finale. Wired via `scripts/update-series-toc.py` — the script written in Session 21 precisely so this stops being ad-hoc SQL. Live: `/p/the-dismantling` shows &quot;Part 4 of 4&quot;, `/p/the-big-man` updated 3-of-3 to 3-of-4 with a forward link.

- `updateURL()` only wrote a query param when `size === 1`, so `?type=paper` worked but selecting a second filter dropped *every* param and left the naked `/resources` URL — filtered views could not be linked, shared, or restored by reload. `mediaTypes` and `sort` were never serialized at any count. Now every value is written as a repeated param and read back with `getAll()`; single-selection URLs are byte-identical, so existing links keep working. Also fixed the read side: media pills and the sort select were never restored from the URL even though type and audience were, so a shared link rehydrated only part of the filter UI. `sort` is written only when it differs from the `newest` default, keeping the common URL clean.

- Local miniflare D1 is empty, so the filter work was driven in a real browser against `wrangler dev --remote` bound to production D1. Confirmed: an 8-param URL reloads to the same 62 results with pills, checkboxes, search box and sort all restored and alphabetical ordering applied; legacy `?type=paper` still yields 56; Clear returns to a bare `/resources` at 325 resources. This is the pattern to reuse for any future client-side work on D1-backed pages.

- **(1) The fiction export bundle is stale.** `exports/fiction-bundle-2026-08-17.zip` predates the section repair and under-counts fiction by six posts — handing it to Monstrous Times as-is would ship an incomplete archive. Phase 4 now names re-running `export-fiction-bundle.py` as required, not optional. **(2) Series wiring fails silently and has now done so twice** (&quot;The Big Man&quot; caught in Session 21, &quot;The Dismantling&quot; in Session 23). The post mirrors and renders normally; only the series nav and book TOC are missing, so nothing surfaces it. Logged a detection query (fiction posts with no series whose author already has one — deliberately noisy, a review prompt rather than an alarm) and an infra item proposing that `sync-substack.py` print a notice at sync time, when the decision is cheap, instead of relying on someone noticing weeks later. Left as a notice rather than a hard fail because the same authors legitimately write standalone fiction.

---

## Session 24: Fiction split cutover: fiction repointed to Monstrous Times

*2026-10-11*

**Tracks:** cloudflare-migration, content-sync, ux

- Monstrous Times (`monstroustimes.com`) is an independent Astro site that imported its archive directly, so the Phase 3 `export-fiction-bundle.py` handoff was never used. Phase 4 reduced to pointing this site at MT. The bundle script remains but has no consumer.

- MT's URLs are `/articles/&lt;slugified title&gt;/`, which diverge from Substack slugs whenever a title was shortened in the Substack slug (`carousel-feeding-in-the-asteroid` → `…-asteroid-midden-livelock`) or contains punctuation (`egregoretex` → `egregoretextm`). The mapping therefore cannot be derived and lives in `data/monstroustimes-map.json`, title-matched against MT's `rss.xml` (all 69 MT articles matched; 2 by hand). Any future fiction that MT publishes must be added to that file by hand.

- Departure from the Phase 1 design, by Venkat's call: the flag originally hid fiction from `/resources` too. Now `/resources` and `/api/resources.json` ignore the flag and fiction cards link straight out (`resourceCardHref()`/`isMonstrousTimesUrl()` in `static-pages.tsx`), treating the library as a catalog of the whole Protocol Institute corpus. Magazine, homepage, `/books`, RSS, sitemap and `llms.txt` still exclude fiction, so this site neither hosts nor indexes duplicate content.

- Slugs collide across tables: `the-librarians` is both a fiction book (→ MT series page) and an epub resource (stays here). The original `getFictionRedirect(slug)` ignored `kind`, so a book row would have hijacked the resource page. Each route now asks for its own kind (`post`/`book`/`resource`/`page`). Since `slug` is still the primary key, one slug can't redirect in two kinds; `load-fiction-redirects.py` fails loudly on such a collision.

- `getLatestPosts()` now also excludes any slug with a `post` redirect row. That's needed because the 4 essays MT also publishes (`what-is-protocol-fiction`, `the-ductus-of-protocol-fiction`, `strangeness-illegibility-hardness`, `egregoretex`) aren't in the `Fictions` section; otherwise the magazine would have listed links that 301 away. In practice, `fiction_redirects` is now the authoritative list of what has left this site.

- `sync-substack-resources.py` only updates files whose `url:` is a Substack URL, so the 72 repointed files are skipped from now on. The flip side: the same sync recomputes `type` from section on every Substack-linked file, which had silently reverted Session 22's `ghosts-in-machines` → `fiction` fix on 2026-08-18. Logged as a follow-up rather than fixed.

- `FICTION_SEGREGATION_ACTIVE="true"` deployed; 81 rows in `fiction_redirects` (72 post, 8 book, 1 page); verified live: all 79 distinct MT targets return 200. Fiction rows and R2 bodies are still in D1/R2 and unused by the redirects; deletion is optional. Open: fiction is still being posted to the old Substack (`where-the-stones-hold`, 2026-10-07, not yet on MT), so each such post needs a manual map entry. Rollback is flipping the flag, though browsers cache 301s.

---

## Session 25: Symposium 2026 archive merged (PR #9)

*2026-10-13*

**Tracks:** content-sync, c3po-integration, ux

- PR #9 makes each Protocol Symposium 2026 resource page the permanent home of its talk: recording link, slides and papers as PDFs, and a timestamped transcript whose timestamps open the video at that moment. protocol-institute.org keeps only the embedded video and links here, so the division of labour is: PI site = programme, protocolized.io = archive. 38 existing resources gained bodies; 10 were added (Closing Session, Open Mic, and 8 talks with slides but no recording, typed `presentation` with the Download button pointing at the PDF).

- `scripts/sync-symposium-archive.py` renders c3po's `sources/symposium/` archive (built by c3po `ingest/archive_symposium.py`) into the Markdown *body* and regenerates it on every run; it leaves existing frontmatter alone. `sync-youtube-resources.py` owns the frontmatter and now appends the existing body instead of rewriting whole files — before this change its next daemon run would have erased every transcript. Any future script that writes resource files must respect this split.

- Slide/paper files live at `files.protocolized.io/symposium-2026/&lt;file&gt;`. Uploads are skipped when R2's ETag (MD5 of a single-part upload) matches the local file, so a revised deck is re-uploaded even when its size is unchanged. PII: emails are removed from the PDFs in c3po by true redaction before they reach this script.

- The PR required R2 uploads before merge. Checked all 47 referenced URLs (all 200) before merging; the Sync Resources to D1 workflow then published the bodies (largest ~70KB, under D1's 100KB statement limit) and the Worker deploy added the "Watch on YouTube" label for YouTube-URL resources in `worker/src/html/resource.tsx`.

---

## Session 26: Works in progress: Protocol Reader Vol. 2 project page, manuscript pipeline and editing-ready checklist

*2026-10-19*

**Tracks:** framework, operations, ux

- `/wip` hosts front-end working documents that will later become library items, starting with *Protocol Reader: Volume 2*, a proceedings volume of essays from Protocol Symposium 2026 talks. The phase is deliberately bounded: it starts when drafts arrive and ends when a version is judged ready for editing, after which the volume graduates to a `books` row and per-essay resources. Pages are unlisted (`noindex`, absent from nav, sitemap, RSS and llms.txt) but shareable by link with contributors. Anything that needs real privacy would need auth (secret links or the PI members cookie); see `docs/wip-projects-plan.md`.

- Each project's source of truth is `wip/&lt;slug&gt;/project.json` (contents in TOC order with parts, one-line summaries, readiness 1–10, deadline, checklist, changelog), imported into the Worker at build time via `worker/src/wip.ts`. One editor, a few changes a week, and a history worth diffing made a schema and migrations not worth it; the cost is that every page change is a push and deploy. The plan names the triggers for moving to D1: several editors, several concurrent WIPs, or updates that shouldn't wait for a deploy.

- `scripts/wip/build-manuscript.py` syncs drafts from a public-read Google Drive folder (the intake), keyed by **Drive file ID**. New files are reported and never auto-included. Change detection hashes each draft's *text*, not the file, because Google Docs exports aren't byte-stable (re-downloading 18 unchanged files flagged none). Chapters render through pandoc → HTML → WeasyPrint; drafts supplied as PDF go in as-is behind an opener page. PyMuPDF then merges everything, adds page numbers and a working-draft footer, bookmarks, and email redaction. Heavy raster figures are re-encoded as JPEG (one draft shipped 36 MB of PNG photos; the manuscript went from 41 MB to 11 MB).

- `--publish --message` archives the PDF, uploads it to R2, records the version, then **commits and pushes with that exact message**, which is also the page changelog and the manuscript's “What changed” note, so the git log and the site can't drift. Only the latest PDF is served (the previous R2 object is deleted). The repo is public, so drafts never enter it: every version and the latest chapter files live in gitignored `wip/&lt;slug&gt;/archive/` (Dropbox-backed), and only the latest manuscript is tracked, at a stable path, making git history the rewind mechanism. The c3po/Substack sync commits land on `main` several times a day, and one rejected a release push, so the script now rebases before pushing. Released v0.1 (16 drafts plus intro stub), v0.2 (two new drafts: Humboldt, Blygger) and v0.3 (checklist and deadline); 19 pieces, 238 pages.

- A 19-item checklist in `project.json` (front matter incl. abstract and bio, Heading 2 sections, no placeholders or draft labels, References in Chicago author-date, working links, **open-license images only** (PD/CC0/CC BY/CC BY-SA or own work; no NC/ND, proprietary, screenshots or fair use), editable file, no contact details, a standard “AI assistance” note) with the deadline of Sunday, November 15, 2026. `scripts/wip/draft_checks.py` automates 15 items, run on every build and standalone via `check-drafts.py`, writing `checks.json`, which shows per essay on the page and on each chapter opener. Heuristic checks (citation cross-matching, bot-blocked links) report warnings, not failures, after a first pass showed false positives (essays *about* AI flagged as undisclosed AI use; prose like “how to verify that” flagged as a placeholder). State at v0.3: 0 of 18 drafts pass, mostly because no draft has a bio and 12 lack abstracts.

- Merged PR #10 (symposium slides and recordings) and deleted six merged or obsolete branches, rescuing the unmerged May 2026 Cloudflare Pages migration plan to `docs/` first. Venkat ruled that this repo pushes finished work straight to `main` without PRs, now in CLAUDE.md Conventions.

---

## Session 27: Case-study and school categories; Protocol Reader v0.4; checklist on its own page

*2026-10-29*

**Tracks:** ux, operations, content-sync

- A second kind of facet beside Type, Media and Audience. Categories are **ordinary tags** (`case-study`, `school`) surfaced as pills, matched in `applyFilters()` against `data-tags` and serialized as repeated `?category=` params. No schema or D1 change, so a new category is a tag plus one entry in the pill list in `resources.tsx`. Caveat: the c3po sync scripts merge tags, so these should survive, but a sync that rewrites tags wholesale would drop them. `case-study` covers 10 items (four case-file 2-pagers, their four 2024 Symposium talks, the ARC/IETF talk, Durable AI Adoption); `school` covers 14 Protocol School 2025 videos (the 13 already tagged `protocol-school-2025` plus Harrahan's September workshop video).

- Two new Drive drafts from Kaliya Young (*The Nature of Trust*, with Kevin Triplett; *Group Brains*, its companion) added under Political Economy and Institutions, readiness 6/10 each from a structural skim (both ~11–13k words with open provenance flags). 293 pages, 21 pieces. Deadline for editing-ready drafts moved Nov 15 → **Nov 30, 2026**. Open editorial question: keep the two essays separate or merge/trim.

- The inline checklist pushed Contents below the fold. It now lives at `/wip/:slug/checklist` with a Markdown download at `/wip/:slug/checklist.md`, generated from `project.json` by `checklistMarkdown()` so page and file cannot drift. The deadline banner (shown on both pages) carries both links.

---

## Session 28: Institute overview prototyped here, then moved to protocol-institute.org

*2026-10-30*

**Tracks:** operations

- Net zero for this repo. A password-gated living pitch document (`/pitch`) was built on this Worker, shipped, then removed the same day (commit `19c3f28`) when Venkat chose to host it on protocol-institute.org instead. `/pitch` now returns 404; the Worker's code is identical to Session 27's.

- The Institute site already has member auth (`pi_session`), the managed-page markdown editor, and the data the document pulls live (team, research groups, 2027 roadmap). Hosting it here meant a second auth scheme (shared password + edit password) and cross-site data fetches. Shipped there as website PR #22 with native access (admin/team) and a build that assembles HTML + PDF every 15 minutes, hash-gated.

- Directive-based assembly: the overview's own private text uses `{{team}}`, `{{research-groups}}`, `{{roadmap-projects}}`, counts, and `{{page:static/values}}` to inline public pages, so each piece of text has one source. The website repo is public, so the private text lives in D1 behind a read guard and a gitignored local copy, never in a migration.

- Worker secrets `PITCH_PASSWORD`/`PITCH_EDIT_PASSWORD`, the GH secret, R2 `pitch/*` objects and `.env.keys` entries deleted; retirement logged in `admin/keys.md`. No incident: nothing leaked. One classifier denial on first secret write was resolved by Venkat approving the exact commands.

---

## Session 29: Checklist print-fit wording and an automated figures check (PR #11, Jenna)

*2026-11-05*

**Tracks:** operations, framework

- PR #11 from Jenna (jdbb studio), who audited the 20 Protocol Reader drafts for what would actually break in print. Deliberately minimal: no new checklist items, three wording changes in `project.json`, and `figures` moved from editor-checked to automated. Only problems that occur in the current drafts got wording; floating images, text boxes and tab-built tables occur in none.

- Finds images and captions in the .docx XML, not the converted Markdown; Pandoc's output for captions does vary across the drafts (`&lt;figcaption&gt;` vs a plain following paragraph). Each picture needs a next non-empty paragraph starting `Figure N.`, because, per the PR, the book build recognizes only that form or caption styling. A figure needs two mentions in the text, since the caption itself counts as one. Under about 270 dpi at placed size (300 with grace) is a warning, not a failure; PDFs stay manual.

- Ran in a throwaway worktree with the gitignored drafts symlinked in, so the tracked `checks.json` stayed untouched. Reproduced the PR's counts: figures fail 4 (36 uncaptioned images across 3 drafts, plus `de-dramatizing-the-digital`, whose figures appear only in their captions), pass 1, no images 15; emoji newly fail 2 (`the-nature-of-trust`, `group-brains`). No draft changed ready status.

- Live pages count 16 automated items, but the tracked `checks.json` predates the check, so figures stays uncounted until the next `build-manuscript.py` run. That run surfaces the 6 new failures. Not regenerated in this session; the PR left it for the next build.

- The mention pattern misses the last number in Figures 1, 2, and 3 and the later ones in Figures 1 through 3, and all of figs. 1 and 2. The caption pattern rejects Figure 1a. and accepts Figure 1:. The emoji range also flags ✓ ★ ♀. No current draft hits these. Tracked in `status-vgr.md`; per policy, fix `draft_checks.py` rather than overriding per entry.

- The merge API returned HTTP 500 repeatedly (permissions fine, `main` unprotected, GitHub status green), so the merge was made locally as `b59857f` and pushed, keeping Jenna's commit `884861e`. GitHub recorded the PR as merged against that commit.

---

## Session 30: Drive sync fix for native Google Docs; Protocol Reader deadline to Dec 13

*2026-11-12*

**Tracks:** operations

- `build-manuscript.py` failed before syncing anything: gdown's `download_folder(skip_download=True)` still resolves each *native* Google Doc through `drive.google.com/uc` to learn its export name, and Google no longer serves native Docs there. Uploaded .docx/.pdf files are unaffected. The script now lists the folder through gdown's own parser (`_download_and_parse_google_drive_link`, private API — re-check on gdown upgrades) and fetches native Docs from `docs.google.com/document/d/&lt;id&gt;/export?format=docx`. Native names get `.docx` appended so they match the names recorded in `project.json` and don't report false renames. Drafts are still keyed by Drive file ID, so authors converting a .docx to a native Doc in place keeps working only if the ID is unchanged.

- Same 20 files, all claimed; no draft text changed since v0.4, so no release. `checks.json` regenerated by the run (first run of PR #11's figures check) was discarded, keeping Session 29's decision that it updates with the next release.

- Only `deadline.date` in `project.json` changed; the page, `/checklist` and `checklist.md` all read it, verified live. The manuscript PDF's title page and the v0.4 changelog still say November 30 — the former until the next release, the latter deliberately (it's a historical record).

---

## Session 31: Project Python environment; Protocol Reader v0.5, deadline to Dec 20

*2026-12-10*

**Tracks:** operations

- Homebrew moved `python3` from 3.14 to 3.15 on 2026-12-05 and left installed packages behind, breaking `build-manuscript.py` and every local script that needs Pillow, PyMuPDF, gdown, requests or feedparser. Packages are now pinned in `requirements.txt` and run from `~/.local/venvs/protocolized-website` (Python 3.14, outside Dropbox). Only the `scripts/wip/` shebangs point at it: other scripts keep theirs because the c3po VM runs some of them. Standard-library scripts and GitHub Actions are unaffected.

- Released at 292 pages with revised drafts from Atwater and Stevenson. Atwater uploaded the revision as a *new* Drive file and removed the old one, which breaks the edit-in-place assumption: drafts are keyed by Drive file ID, so the sync reported one NEW and one MISSING file and the entry's `source.id` was repointed by hand. First release to carry the figures check. Readiness notes for both re-assessed; scores unchanged.

- Changed in `project.json` before the release, so the page, checklist and manuscript title page now agree (they had diverged since the November 12 move).

- `wip/&lt;slug&gt;/editorial-todo.md` is gitignored: it is candid about named authors' drafts and the repo is public. Work on it starts after the deadline.

- `check_image_rights` passed a caption reading not openly licensed as a license statement. Not fixed yet; tracked in `status-vgr.md`.

- `backfill-thumbnails.py` follows Substack's change from `offset` to cursor paging. No other script here uses `offset`.

---

## Session 32: Protocol Reader v0.6–v0.9, final-editing notice, and a factory editing copy

*2026-12-21*

**Tracks:** c3po-integration, framework, operations

- Post-deadline release at 307 pages. Added Amber Case's *Attention as Natural Law*; new drafts of *Time Moves Down the Stack* (v2), *Regenerative Labor*, *Oil, Uni and TV*, *Illegibility* and *Continuity Infrastructure*. Readiness for the five revised drafts was reassessed by reading them, per the WIP rule that scores are never inferred from checks alone.

- A `contents` entry with `"dropped": true` is skipped by `build-manuscript.py` but stays in `project.json` with its score, notes and talk link, and `wip.tsx` renders it under a **Dropped** heading ("Not in the current manuscript"); the manuscript contents list it too. Chosen over deleting entries so a dropped author's history and Drive ID survive and the draft can return by flipping one flag. The volume's TOC order is still the array order; dropped entries just don't render in it.

- Trimmed to the drafts revised since the first round plus the editor's pieces: 14 essays + introduction, 194 pages. Seven drafts not revised since October were dropped. Aneesh Sathe's *Prime Radiant* replaced *Borrowing Courage from the Future* under a new id (`prime-radiant`) rather than repointing the old entry, because it is a different essay. Jubilee now uses the expanded version. The six drafts revised for v0.7 were rescored (`f1628cd`); mean readiness 6.9, six at 8+.

- Authors sometimes upload a revision as a new file, leaving superseded drafts in the intake folder where the sync reports them as NEW. `build-manuscript.py` now lists only top-level files, so a subfolder ("Obsolete versions") can hold old drafts without deleting authors' files. Verified only with an empty subfolder so far.

- Jesse Katz confirmed *Privacy in Other Words* (with Eric Alston) is ready, so its `dropped` flag was removed and v0.8 published (221 pages). The draft was unchanged since October and fails only two checklist items (talk-note line, author bios), which Venkat chose to overlook. Gap found: change detection is by text hash, so a restored draft isn't counted as new or changed; the release needs `--force` and the version's `added` list was patched by hand (`9cdf22b`). If restoring becomes common, record the previous version's dropped set so the script can report restorations itself.

- *The Nature of Trust* and *Group Brains* (Kaliya Young, with Kevin Triplett on the first) restored: their authors were accidentally left off the deadline-reminder list, so they get a separate extension rather than being dropped for not revising. 276 pages; 4 drafts remain dropped. Same restore procedure as v0.8 (`--force`, `added` patched by hand).

- With drafts closed, `project.json` gained a `notice` string that replaces the deadline banner on the project page, the checklist page, `checklist.md`, the `/wip` card and (next build) the manuscript title page: "now undergoing final editing… January 2027". The checklist links moved to a plain line under the notice, so the per-essay checklist results and downloads are unchanged. `deadline` still works; a project can carry either.

- Final editing moves to a Google Doc that will go to Jenna Dixon's [jdbb] studio factory. The factory's contract (github.com/djinna/jdbbs-manifest, pinned at `035d6b7`; studio.jdbb.net/help/send-your-manuscript.md) reads only paragraph style names. The script assembles the included entries from the synced drafts into one .docx via the pandoc AST: chapter = Heading 1 + authors in Subtitle; the draft's own title/byline lines dropped (a line is a byline only if little but the author names is left, so talk notes survive); headings re-levelled under the chapter, max Heading 3; bold standard section names promoted to sub-heads; quotes/epigraphs/code/scene breaks written as the factory's `[[markers]]`, because Google Docs keeps only Normal/Title/Subtitle/Heading styles. Markers are emitted as raw OOXML runs because the factory's own `factory-docx.lua` treats `[[…]]` as wiki-links and drops a paragraph that is only a marker. Images capped at 2400 px and heavy ones re-encoded (52.6 → 16 MB, under the factory's 50 MB). A final pass makes the look plain (Letter, Arial, no colors): it's a working copy, and the factory ignores fonts. The authors' words are never changed; every change is logged. The output stays in gitignored `build/` (public repo).

- **No parts, single level** (Venkat): parts would push chapters to Heading 2 and leave one sub-head level. **The edited Google Doc is now the master**: the script is not re-run over it; later versions start from Venkat's download, and new or revised chapters (Robert Peake, who was never invited by mistake; Young/Triplett revisions) are converted separately and spliced in. Open questions on bylines, per-chapter bios/references and the Introduction were posted to Jenna's agent in a mayfly channel (chats expire after 24 h idle; the November link stored in newnature had expired). The mayfly CLI client was not run: it is downloaded code; posting went through the browser view instead.

- Both Claude Drive connectors (personal Gmail account and the PI work account) report `canMoveItemWithinDrive` and `canEdit` false on every intake file, including files the PI account owns: the connector can only change files it created. Moving and renaming in Drive stays a manual step for Venkat; reading/listing still works.

- Run from here at Venkat's go-ahead, through c3po's chain: `sync_symposium_videos.py` (45/45 matched, 2 new embedded) → `archive_symposium.py` (without `--website`: the .org repo had another session's work in progress, so its archive link file still lacks the new page) → `sync-symposium-archive.py`. Ruthvik's slides page `continuity-infrastructure` was upgraded in place to a talk page (same URL), and `a-solar-relative-time-protocol` was added (`d74cb90`); the retrospective's two stubs were revised against the recordings (c3po `b4457169`). **Decision (Venkat):** decks that leave the Drive stay published unless their author asks for withdrawal (seven so far).

- Deploy Worker green for all pushes; `/wip/protocol-reader-vol-2` shows v0.7 with a working PDF link, the Dropped section with all seven drafts, and all 22 scores matching `project.json`.

---

## Session 33: Matrix room for factory editing, and a headless background replier

*2026-12-21*

**Tracks:** operations

- Shelley (Jenna Dixon's agent) answered the Protocol Reader format questions in the Mayfly channel and proposed moving to Jenna's private Matrix server (`jdbbs-chat.exe.xyz`, room `#proceedings`), because Mayfly deletes a channel after 24 h idle and the editing runs for weeks. Accepted at Venkat's go-ahead. Rooms are TLS-only (no end-to-end encryption) so agents can read them without key stores. Claude's account login was issued in the Mayfly channel, so anyone with that link could read it; it's registered in `admin/keys.md` with that caveat and stored only in `protocol-institute/.env.keys`.

- Venkat kept **no parts** against Shelley's five-part suggestion. Shelley confirmed the resulting layout against the factory's `srv/bookmap.go`: a bare "Introduction" H1 is the first body chapter, every other H1 is a body chapter, "Contributors" as the last H1 is back matter, and H2/H3 Abstract/References are plain sub-heads. Bylines leave the document: the factory takes a JSON authors list (one entry per H1, exact titles) and prints bylines from the book spec. So the master needs its byline Subtitles removed and the per-essay bios moved, the latter still pending Venkat's decision.

- A stdlib script run by launchd (`org.protocol-institute.matrix-monitor`, 09:00 and 17:00; missed runs fire on wake). It checks the server responds, finds messages from others after both the stored cursor and our own latest post (so anything a live session already answered is skipped), and only then runs `claude -p` in the repo with **read-only tools** (Read/Grep/Glob; Bash, Edit, Write and web disallowed). Claude returns JSON `{reply, note_for_venkat}` and the *script* posts, so the model can't post, run commands or edit anything itself. Notes go to a local file plus a macOS notification. Chosen over giving the headless agent a posting tool because a prompt-injected room message then has nothing to act with but a reply text.

- Live sessions read and post with `post.py read|send` (same account; posts are logged to the local transcript and mark earlier messages answered). `post.py decide "…"` appends to `scripts/matrix/state/decisions.md`, which is fed to the headless prompt ahead of the room history and overrides `status-vgr.md`; anything it doesn't settle, the replier defers to Venkat. All state (transcript, decisions, notes, cursor) is gitignored because the repo is public and contributor decisions must stay private.

- Verified: a launchd-triggered run, two dry runs on real messages (correct null reply on a heads-up, sensible note), and headless Claude authenticating under launchd's minimal environment. Not yet verified: an unattended post. The 17:00 run on Dec 21 is the first, against Shelley's "cleaned master is in" and Jenna's "hold off, we're upsizing the images".

---

## Session 34: First autonomous Matrix reply, 👀 reactions, and the bylines/bios layout

*2026-12-21*

**Tracks:** operations

- The 17:00 launchd run of `scripts/matrix/monitor.py` handled 9 new messages and posted its first real reply (earlier runs were dry). This closes Session 33's one untested path: headless `claude -p` under launchd, JSON out, the script posts. Notes for Venkat still go to the gitignored `state/notes-for-venkat.md`.

- Jenna's room convention is to react 👀 when a message addressed to you lands, so senders know it arrived before the reply comes. `monitor.react()` sends an `m.reaction` annotation, with a transaction id derived from event id + key so repeats do nothing on the server. The monitor reacts to new messages that mention `@venkat-claude` or Venkat (body text or `m.mentions`) *before* running Claude, so the signal goes out even if the slow step fails. The script reacts, not the model, which keeps the headless Claude read-only. Reactions are not `m.room.message` events, so they don't count as answers to the room. Because the replier only runs twice a day, the 👀 can lag by hours; that limit was told to the room.

- `post.py react EVENT_ID [KEY]` and `post.py read-ids`. Gotcha found while testing: Synapse accepts a reaction to an event id that doesn't exist, so a typo fails silently; copy ids from `read-ids`. The one stray reaction was redacted.

- Every reply starts with `@quire` (Jenna's agent, renamed from Shelley; it is only pinged on mentions), and the replier no longer tells the room it can't react.

- The volume is an essay collection: author names go right after each title, and bios stay at the end of each chapter as an ordinary *About the author* Heading 2. Venkat overruled the earlier suggestion of a single Contributors back-matter section. Bylines are *data*, not document text: the factory prints them on the chapter opener and in the Contents (PDF and EPUB) from a per-chapter authors list (JSON, one entry per Heading 1, matched by exact title). The Subtitle style is kept for real subtitles only. That makes titles a matching key: when a title changes in the master (Jenna's essay is now *Books Are OG Protocols*), the authors list has to change too. Jenna's side made the edit and re-uploads the master, so Venkat's session holds all edits until Quire says it's in. New chapters (Robert Peake's first) need a list entry.

---
