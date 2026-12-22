# Protocolized — CLAUDE.md

> **PI key registry & security policy:** see [`../admin/keys.md`](../admin/keys.md) and [`../admin/security.md`](../admin/security.md) . Do not register PI keys in `Code/.env.keys`.

## What is this project?

Protocolized is the website for a sci-fi and thinkpiece magazine and research library on protocols, published by the Protocol Institute. It lives at [protocolized.io](https://protocolized.io).

The site has two main sections:
1. **Magazine** — stories, articles, and columns synced daily from the Protocolized Substack
2. **Research library** — 280 resources (papers, talks, frameworks, datasets, etc.) from the Summer of Protocols program

## Incoming Redirects — summerofprotocols.com

`summerofprotocols.com` is being migrated to Cloudflare and will then redirect to
`protocolized.io` (catch-all) and `protocol-institute.org` (specific institutional
paths). This site receives the **catch-all** — most unmapped SoP URLs will land here.

Paths explicitly redirected here:
- `/research/*` and `/essays/*` → `/resources`
- All other unmapped SoP paths → `/` (homepage)

**Implication for this project:** the `/resources` page and homepage will receive
inbound traffic from old summerofprotocols.com links. Keep those pages functional
and well-described. If a resource that lived on SoP is missing from the library,
it should be added before the redirect goes live.

Full redirect mapping and implementation plan: `../admin/sop-domain-migration.md`.

## Fiction/Nonfiction Split (cut over 2026-10-11)

This site + its original Substack forked into a **nonfiction publication** (this site) and a **fiction publication, Monstrous Times** at [monstroustimes.com](https://monstroustimes.com) — a separate Astro site that loaded its archive by direct export (no handoff bundle needed). Jamverse lives under it at `monstroustimes.com/jamverse/`.

**How the cutover works (Session 24):**
- `FICTION_SEGREGATION_ACTIVE = "true"` in `worker/wrangler.toml`. Fiction is out of `/`, `/magazine`, `/books`, `/rss.xml`, `/sitemap.xml`, `/llms.txt`; `/anthologies` 301s to MT's `/series/`.
- **Fiction resource cards stay in `/resources`** (and `/api/resources.json`) — their Markdown `url:` points at MT and cards link straight out (`resourceCardHref()` / `isMonstrousTimesUrl()` in `worker/src/html/static-pages.tsx`). Deliberate: the library is a catalog of the whole corpus, not only what this site hosts.
- `/p/:slug` and `/books/:slug` 301 to MT via D1 `fiction_redirects`, **scoped by `kind`** (`post` / `book` / `page` / `resource`) because slugs collide across tables — the `the-librarians` book redirects but the `the-librarians` resource is an epub that stays. No `resource` rows exist; fiction resource detail pages still render with a "Read at Monstrous Times" button.
- **Source of truth: `data/monstroustimes-map.json`** (protocolized slug → MT URL). MT slugs are title-derived, *not* Substack slugs, so the map is title-matched against MT's `rss.xml` and can't be computed. Load it with `scripts/load-fiction-redirects.py --remote` (idempotent full replace). Includes the 4 essays MT also publishes (`what-is-protocol-fiction`, `the-ductus-of-protocol-fiction`, `strangeness-illegibility-hardness`, `egregoretex`) — the post listings exclude any slug with a `post` redirect row, not just the `Fictions` section.
- `fiction.ts` / `scripts/fiction_classification.py` remain the single definition of "is this fiction" (`posts.section === 'Fictions'`, `resources.type === 'fiction'`, `books.category === 'fiction'`); `resolve_section()` (Session 23) is still the only supported way to read a post's section.

**Ongoing gap — new fiction still lands on the old Substack.** MT's import stops at 2026-09-15; fiction posted to the original Substack afterward (first: `where-the-stones-hold`, 2026-10-07) mirrors here, trips the sync's fiction WARNING, and is hidden from listings but still served at `/p/:slug`. Once MT publishes it: add the slug to `data/monstroustimes-map.json` (`posts`), set the resource file's `url:` to the MT URL, run `load-fiction-redirects.py --remote`, push. Not done yet: deleting fiction rows/R2 bodies (keep — the redirects don't depend on them, but there's no reason to rush), and the 2 unpublished Randy Lubin placeholder rows (`the-caucus`, `joan-henry-vs-the-algorithm`) which have no MT destination.

## Works in Progress (`/wip`, since 2026-10-19)

Front-end project management for working documents that will later become library items (first: **Protocol Reader: Volume 2**, a proceedings volume from Symposium 2026 talks, at `/wip/protocol-reader-vol-2`). Pages are **unlisted**: `noindex`, absent from nav, sitemap, RSS, llms.txt.

- **Source of truth:** `wip/<slug>/project.json`: metadata, `contents` (array order = TOC order; `part` groups), readiness scores (1–10, assessed by reading), `deadline` and/or `notice` (a status message shown in the deadline's place, on the page, checklist and manuscript), `checklist`, `versions` (the changelog). Bundled into the Worker via `worker/src/wip.ts` (register new projects there), rendered by `worker/src/html/wip.tsx`.
- **Intake** is a public-read Google Drive folder; drafts are keyed by **Drive file ID**, so authors edit in place. A new file is only reported, never auto-included: add a `contents` entry.
- **Native Google Docs bypass gdown** (since 2026-11-12): Google stopped serving them via `drive.google.com/uc`, so `build-manuscript.py` lists the folder with gdown's private parser and exports native Docs from the Docs export URL. If a sync breaks after a gdown upgrade, look at `list_drive_folder()` first.
- **Release:** `~/.local/venvs/protocolized-website/bin/python scripts/wip/build-manuscript.py <slug>` (preview) → `--publish --message "…"`. The message is the page changelog, the manuscript's "What changed" note, **and** the git commit message; the script commits + pushes itself (rebasing onto the frequent c3po/Substack sync commits first). Only the latest PDF is served from R2 (`wip/<slug>/<slug>-vX.Y.pdf`; the previous one is deleted).
- **The repo is public; drafts never enter it.** `wip/<slug>/archive/versions/` (every manuscript) and `archive/chapters/` (latest synced drafts) are gitignored, local only (Dropbox-backed). Only the latest manuscript is tracked, at `wip/<slug>/<slug>.pdf`, so git history is the rewind. Don't put contributor contact details in `project.json`.
- **Dropping an entry** (since v0.7): `"dropped": true` on a `contents` entry leaves it out of the manuscript build but keeps its score and notes; it's listed under **Dropped** on the page and in the manuscript contents. Flip it off to bring the draft back: if the text is unchanged, publish with `--force` and add its id to the new version's `added` by hand (the script detects changes by text hash only).
- **Superseded drafts:** files in subfolders of the Drive intake folder are ignored by the sync (e.g. "Obsolete versions"), so old drafts can be parked there instead of deleted. The Drive connectors can't move files they didn't create; Venkat moves them by hand.
- **Editing copy for the [jdbb] studio factory** (since 2026-12-21): `scripts/wip/build-factory-docx.py <slug>` → `wip/<slug>/build/<slug>-factory-YYYYMMDD.docx` (gitignored). Included entries in contents order, from the drafts last synced by `build-manuscript.py`; chapter = Heading 1 + authors in Subtitle; draft title/byline lines dropped, headings re-levelled (max Heading 3), quotes/epigraphs/code/breaks as `[[markers]]` so the file survives Google Docs; plain look (Letter, Arial, no colors). Uses the factory's `reference.docx` + `factory-docx.lua` fetched at the pinned jdbbs-manifest commit. `--parts` (part = H1, chapter = H2) and `--styles` wait on Jenna's answers. Never changes authors' words; logs every change.
- **Checklist page:** rendered at `/wip/<slug>/checklist` with a Markdown download at `/wip/<slug>/checklist.md` (generated from `project.json`); the project page only links to it.
- **Checklist:** defined in `project.json`; automated items in `scripts/wip/draft_checks.py`, run by every build and standalone via `scripts/wip/check-drafts.py <slug> [--entry id -v]` → `checks.json`.
- Plan for the recurring case and open questions: `docs/wip-projects-plan.md`.
- **Factory chat on Matrix** (since 2026-12-21): Protocol Reader editing with Jenna's [jdbb] studio happens in `#proceedings` on jdbbs-chat.exe.xyz (Claude = `@venkat-claude`; login `MATRIX_JDBBS_*` in `protocol-institute/.env.keys`). Live sessions: `scripts/matrix/post.py read|read-ids|send|react|decide|decisions`; **record decisions with `decide` the moment they're made**. Room conventions: start posts with `@quire` (Jenna's agent), and react 👀 to messages addressed to us (the monitor does this automatically; a Matrix reaction to a nonexistent event id is accepted silently, so copy ids from `read-ids`). A launchd job (`org.protocol-institute.matrix-monitor`, 09:00/17:00) runs `scripts/matrix/monitor.py`, which answers new messages via headless `claude -p` with read-only tools; the script does the posting. Transcript, decisions log, notes and cursor live in gitignored `scripts/matrix/state/`. Check the room at session start.

---

## Stack

**Current (live fallback):**
- **Framework**: Astro 5.x (static output)
- **Styling**: Tailwind CSS 3.x with custom design tokens
- **Content**: Astro Content Collections (Markdown files in `src/content/resources/`)
- **Search**: Fuse.js for client-side fuzzy search
- **Deploy**: Cloudflare Pages (CF Pages project `protocolized-website`, PI org account)
- **Node**: v22 (CI uses `node-version: 22`; locally via nvm)

**Worker (deployed, pending domain cutover):**
- **Framework**: Hono + JSX on Cloudflare Workers (`worker/src/index.tsx`)
- **Content**: D1 database `protocolized-resources` (id: `1b47f2d7-9c84-4078-a27a-2f3eea9f41b7`); 288 resources + 117 posts migrated. Post body HTML in R2 at `posts/{slug}/body.html`; D1 stores `body_r2_key` pointer (avoids 100KB statement limit).
- **Deploy**: Live at `https://protocolized-website.team-7e8.workers.dev`; Astro CF Pages stays as fallback until `protocolized.io` custom domain is moved to Worker in CF dashboard
- **Status (2026-06-10):** Domain cutover complete — `protocolized.io` now served by Worker. Phase 2 complete. All 117 posts + 3 backfilled (Jun 1/3/9) in D1+R2. `sync-substack.py` dual-writes Markdown + D1+R2 on each new post (uses ON CONFLICT upsert to preserve `series_slug`/`series_position`/`is_placeholder`). `deploy.yml` deploys Worker on push to main. `CLOUDFLARE_API_TOKEN` set as GH Actions secret. Books section live at `/books` with D1 `books` table. 4 series books added (Trainverse, Legends & Ledgers, Zoothesia, Stockton Chronicles) for Jamverse extended universe. Posts table has `series_slug`, `series_position`, `is_placeholder` columns for series navigation. Protocol Lexicon live at `/resources/protocol-lexicon`.

## Commands

**Astro (root):**
```sh
npm install       # install dependencies
npm run dev       # start dev server on http://localhost:4321
npm run build     # production build to dist/
npm run preview   # preview production build locally
```

**Worker (from `worker/`):**
```sh
npm install           # install worker dependencies
npm run build:css     # compile Tailwind → public/style.css
npm run dev           # wrangler dev (local miniflare D1)
npm run deploy        # build CSS + wrangler deploy (requires CLOUDFLARE_API_TOKEN)
```

**Python scripts (local):** use this project's venv, never Homebrew's `python3` (it moves versions and drops packages):
```sh
~/.local/venvs/protocolized-website/bin/python scripts/<script>.py
# rebuild if missing or broken:
/opt/homebrew/bin/python3.14 -m venv ~/.local/venvs/protocolized-website
~/.local/venvs/protocolized-website/bin/python -m pip install -r requirements.txt
```
Scripts that import only the standard library still run on plain `python3`. GitHub Actions and the c3po VM have their own environments.

**D1 (from `worker/`, requires CLOUDFLARE_API_TOKEN):**
```sh
wrangler d1 create protocolized-resources          # one-time: create DB, capture ID
wrangler d1 execute protocolized-resources --file=schema.sql --remote
# then from repo root:
python3 scripts/migrate-to-d1.py --remote          # import all resources (310 as of Session 19)
```

## Project structure

```
src/
├── components/        # Astro components (Nav, Footer, ResourceCard, BadgeType, etc.)
├── content/
│   ├── config.ts      # Zod schema for the resources collection
│   └── resources/     # 310 Markdown resource files (Session 19)
├── layouts/
│   ├── Base.astro     # HTML shell (fonts, JSON-LD, nav/footer)
│   └── Resource.astro # Resource detail page layout
├── pages/
│   ├── index.astro          # Home page
│   ├── about.astro          # About page
│   ├── community.astro      # Community page
│   ├── magazine.astro       # Magazine page
│   ├── anthologies.astro    # Anthologies page
│   ├── resources/
│   │   ├── index.astro      # Filterable resource library (vanilla JS)
│   │   └── [slug].astro     # Resource detail pages
│   ├── api/resources.json.ts # JSON API endpoint
│   ├── llms.txt.ts          # LLM-readable site summary
│   └── rss.xml.ts           # RSS feed
scripts/
├── sync-substack.py    # Syncs Substack RSS → resource Markdown files
├── build-lexicon.py    # Builds /api/lexicon.json from corpus triage data
└── migrate-to-d1.py   # One-time: imports all 288 resources to D1
worker/                # Hono CF Worker (in-progress replacement for Astro)
├── src/
│   ├── index.ts        # All routes
│   ├── db.ts           # D1 query helpers
│   └── html/           # Hono JSX page components
├── public/             # Static assets (style.css, logo, robots.txt, lexicon)
├── schema.sql          # D1 DDL
├── wrangler.toml       # Worker config (update database_id after D1 create)
└── package.json
data/
└── devlog.json         # Session devlog (rendered at /devlog by scripts/devlog_render.py)
scripts/
├── generate-banners.py          # 1200×600 banner composites for PDF resources → R2 banners/{slug}.jpg
├── generate-book-banners.py     # Same layout for books → R2 banners/books/{slug}.jpg
├── generate-pdf-covers.py       # PDF page-1 renders → R2 covers/{slug}.jpg
├── sync-youtube-resources.py    # Pull c3po YouTube enriched_meta → resource Markdown + R2 thumbnails
├── sync-pdf-resources.py        # Pull c3po PDF enriched_meta → update resource descriptions + tags
├── sync-substack-resources.py   # Pull c3po Substack enriched_meta → resource Markdown (all post types)
├── update-series-toc.py         # Add a post as the next chapter in a series book (books.toc + posts.series_slug/position)
├── load-fiction-redirects.py    # data/monstroustimes-map.json → D1 fiction_redirects (full replace)
├── sync-symposium-archive.py    # c3po sources/symposium/ → symposium resource bodies (transcript, slides) + R2 symposium-2026/
├── wip/build-manuscript.py      # WIP: Drive drafts → versioned PDF manuscript; --publish releases (R2 + commit + push)
├── wip/check-drafts.py          # WIP: run the project checklist against synced drafts → checks.json (logic in wip/draft_checks.py)
├── wip/make-placeholder-cover.py # WIP: seeded placeholder cover → R2 wip/<slug>/cover.jpg
└── migrate-to-d1.py             # Sync all resource Markdown → D1 resources table
.github/workflows/
├── deploy.yml          # Build & deploy Worker on push to main
└── sync-substack.yml   # Daily cron to sync new Substack posts (posts table + Markdown)
```

## Design tokens

| Token         | Value                                          |
|---------------|------------------------------------------------|
| Primary       | `#0F6E56` (teal)                               |
| Primary light | `#E1F5EE`                                      |
| Accent        | `#D85A30` (coral)                              |
| Surface       | `#F9F8F5`                                      |
| Dark          | `#2C2C2A`                                      |
| Display font  | Instrument Serif                               |
| Body font     | Lora                                           |
| UI font       | Outfit                                         |
| Mono font     | JetBrains Mono                                 |

All tokens are defined in `tailwind.config.mjs`.

## Resource content schema

Each resource is a Markdown file in `src/content/resources/`. Frontmatter fields (defined in `src/content/config.ts`):

| Field         | Type                | Required | Notes                                                             |
|---------------|---------------------|----------|-------------------------------------------------------------------|
| `title`       | string              | yes      |                                                                   |
| `type`        | enum                | yes      | paper, handout, special-feature, framework, workshop-template, game, dataset, interview, presentation, code, image, prompt-template, talk, lecture, article, fiction, living-document |
| `authors`     | array of {name, url?} | yes    |                                                                   |
| `date`        | date                | yes      | YYYY-MM-DD                                                        |
| `description` | string              | yes      |                                                                   |
| `tags`        | string[]            | yes      |                                                                   |
| `audience`    | enum[]              | yes      | researcher, practitioner, academic, corporate                     |
| `featured`    | boolean             | no       | Defaults to false                                                 |
| `file`        | string              | no       | Path to a downloadable file (e.g. PDF)                            |
| `url`         | string              | no       | External link                                                     |
| `thumbnail`   | string              | no       | Image URL                                                         |

## Resource enrichment pipeline (c3po → protocolized-website)

**c3po is the canonical enrichment source.** New content should be ingested through c3po first. Three sync scripts pull enriched metadata back into the resource library:

| Content type | c3po source | sync script |
|---|---|---|
| YouTube videos | `c3po/sources/youtube/enriched_meta.json` | `scripts/sync-youtube-resources.py` |
| PDFs | `c3po/sources/pdfs/enriched_meta.json` | `scripts/sync-pdf-resources.py` |
| Substack posts | `c3po/sources/substack/enriched_meta.json` | `scripts/sync-substack-resources.py` |

**Symposium 2026 archive** (Session 25): `scripts/sync-symposium-archive.py` owns the *body* of each symposium resource file (recording link, slides list, timestamped transcript) and regenerates it every run — edit c3po's data or the renderer, not the Markdown. `sync-youtube-resources.py` owns only the frontmatter and preserves the existing body.

After any sync script: run `python3 scripts/migrate-to-d1.py --remote`. See `c3po/plans/resource-pipeline.md` for the full architecture.

**D1 books table columns** (as of Session 19): slug, title, subtitle, editor, date, description, body, cover_image, url, file, toc, contributors, tags, sort_order, published, category, banner, cta_label.

## Conventions

- Pages use Astro's file-based routing. No client-side framework — interactivity is vanilla JS.
- Filtering on the resource library page is done with vanilla JS and Fuse.js, not a framework.
- The Substack sync script (`scripts/sync-substack.py`) runs via GitHub Actions on a daily cron. It can also be run manually with `python3 scripts/sync-substack.py`.
- Commits from the sync bot use the message format: `chore: sync N new Substack post(s) from Protocolized`.
- The build must produce zero errors. Run `npm run build` before pushing.
- **Push finished work straight to `main`; no PRs** (Venkat owns the site; decided 2026-10-19). Push deploys the Worker, so verify on the live URL afterwards.

## At Session Start

> **Base ritual:** [`Code/devops/rituals.md`](../../devops/rituals.md) (v1.0) is canonical: startup S1–S7, wrap-up W0–W7. The steps below are this project's **local mods** — they run in addition to the base, and the stricter step wins. Check this section against the base when you next edit it; `Code/devops/rituals-survey.md` lists the common gaps (`date`, security sweep W3, cross-project items S4, a wrap-up report keyed to step IDs).

1. Read `status-vgr.md` — review active and upcoming items.
2. Check Substack sync activity since last session:
   ```bash
   git log --oneline --grep="sync" -10
   ```
3. **Scan `inbox/`** — Venkat drops files here between sessions (covers, assets, content). List contents and handle anything present before starting other work. The inbox is gitignored; files should be processed (uploaded to R2, etc.) and noted in the session wrap-up.
   - **Processing policy:** after handling any file, move it to `inbox/.processed/` immediately — do not leave processed files in the root of `inbox/`. Never delete from `.processed/` (it's a local record; gitignored). If a file in `inbox/` has no clear action yet, leave it and flag it in the session summary.
4. If Hono Worker work is ongoing, check `worker/PLAN.md` and `worker/wrangler.toml` for current implementation state (esp. whether `database_id` has been filled in yet).
5. For any wrangler/CF ops, export the API token from the org key store:
   ```sh
   export CLOUDFLARE_API_TOKEN=$(grep CLOUDFLARE_API_TOKEN ../../.env.keys | cut -d= -f2)
   ```
6. Summarize to Venkat: inbox contents + action taken, sync activity, active items from `status-vgr.md`, and Worker migration progress.

---

## After Each Session

**Before starting wrap-up:** Do not initiate wrap-up unilaterally. Wait until Venkat says to wrap up or asks "what did we do."

**Checklist — complete in order:**

1. **`status-vgr.md`** — add a dated entry to the Done section. Move any completed Upcoming items to Done.
2. **`CLAUDE.md`** — update stack notes, Worker status, schema changes, or deployment info if anything changed.
3. **`data/devlog.json`** — append a new session record (see schema below). **Never skip.** This is the load-bearing architectural record.
4. **Regenerate devlog:** `python3 devlog_render.py` from repo root (updates the rendered devlog page).
5. **Repo** — `git add` relevant files (never `.env`); `git commit`; `git push origin main`.
6. **Memory** — save anything non-obvious about the Worker architecture, sync pipeline, schema decisions, or workflow preferences. Do not duplicate what's in CLAUDE.md or recoverable from code.

**Devlog JSON schema** (append to `data/devlog.json` → `sessions` array):

```json
{
  "id": <next integer>,
  "sort_key": <session_number as float>,
  "label": "Session N",
  "title": "Short descriptive title",
  "date": "YYYY-MM-DD",
  "time_pt": "",
  "tracks": ["cloudflare-migration" | "content-sync" | "c3po-integration" | "framework" | "operations" | "ux"],
  "costs_usd": {},
  "vector_counts": {},
  "deployed": true | false,
  "items": [
    { "title": "Component or decision name:", "html": "Explanation in HTML." }
  ]
}
```

**Devlog writing standard** — write `items` as if briefing a future engineer on architectural decisions, not just changes. Explain *why*, name the current state of the affected subsystem, and note anything that closes off alternatives or locks in a direction.

**Wrap-up report (never skip):**

After completing the checklist, report to Venkat with a table:

| # | Item | Status | Notes |
|---|------|--------|-------|
| 1 | status-vgr.md | ✅ / ❌ | |
| 2 | CLAUDE.md | ✅ / ❌ / n/a | |
| 3 | devlog.json | ✅ / ❌ | |
| 4 | devlog_render.py | ✅ / ❌ | |
| 5 | git commit + push | ✅ / ❌ | |
| 6 | Memory updated | ✅ / ❌ / n/a | |

## Keys

**Policy:** All PI org keys are managed via the `/admin` project:
- **Registry** (names, owners, no values): `../admin/keys.md`
- **Values**: `../.env.keys` at the org root (`protocol-institute/.env.keys`). Dropbox-ignored, never committed.

To use keys locally, source the org-level file or copy needed keys into a local `.env` in this project root (gitignored):
```sh
export $(grep -v '^#' ../../.env.keys | xargs)   # source all org keys
# or just: export CLOUDFLARE_API_TOKEN=<value from ../.env.keys>
```

Current keys used by this project (values in `../.env.keys`):
- `CLOUDFLARE_API_TOKEN` — PI org CF token. Used by wrangler CLI and GitHub Actions deploy.
  - This token works for **wrangler** R2/D1 operations (`wrangler r2 object put`, `wrangler d1 execute`).
  - It does **not** work as boto3/S3-compatible API credentials. boto3 requires a separate R2 API token (`R2_ACCESS_KEY_ID` + `R2_SECRET_ACCESS_KEY`) created in CF dashboard → R2 → Manage API Tokens. As of 2026-06-01, no such token exists — R2 uploads use wrangler subprocess instead.

The PI org Cloudflare account ID (`7e8c7969b2464d23795c555bc6a32af8`) is set in `worker/wrangler.toml`.

## R2 Bucket

R2 bucket `protocolized-resources` is live and serving `files.protocolized.io`.
- PDFs and EPUBs: `files.protocolized.io/*.pdf` etc (migrated Session 7)
- Post images (Phase 2): will be at `files.protocolized.io/images/{hash[:2]}/{hash}.ext`
- Bucket is writable via `wrangler r2 object put protocolized-resources/key --file=... --remote`
- No separate R2 API token exists yet; if boto3 is needed for bulk uploads, create one in CF dashboard.

## Wrangler CLI

**Critical:** When a `wrangler.toml` is present in the CWD, wrangler 4.x defaults to
**local miniflare storage** for R2/D1 commands. Always use `--remote` for any operation
against live CF resources:

```bash
wrangler r2 object put bucket/key --file=... --remote
wrangler d1 execute DB_NAME --remote --file=schema.sql
wrangler d1 execute DB_NAME --remote --command="INSERT ..."
```

Omitting `--remote` silently succeeds but writes to `.wrangler/state/v3/` instead of CF.

## Things to watch out for

- Do NOT commit `.env` files or tokens of any kind.
- The `.claude/` directory is gitignored — it contains local Claude Code settings and should not be committed.
- The `raw_resources/` directory is gitignored — it contains source data used during the initial import.
- Resource slugs are derived from filenames. Renaming a resource file changes its URL.
- **Fiction posted to the original Substack after the cutover** trips a loud `WARNING` in `sync-substack.py` / `sync-substack-resources.py`. Expected until fiction stops going there — handle it with the "Ongoing gap" steps under Fiction/Nonfiction Split, don't ignore it.
- **The c3po resources sync rewrites `type` on every Substack-linked file** (`map_type(section)`), silently reverting manual retypes — this undid the Session 22 `ghosts-in-machines` → `fiction` fix on 2026-08-18. Files whose `url:` is not a Substack URL (e.g. repointed to MT) are skipped entirely.
- **Substack post sections come from `section_id`, not `section_name`.** The per-post endpoint (`/api/v1/posts/{slug}`) omits `section_name`; only the bulk archive listing (what c3po caches) has it. `scripts/fiction_classification.py` holds the id map (`333103=Obliquities`, `333105=Fictions`, `333110=Articles`, `null=Protocolized`) and `resolve_section()` is the only supported way to read a post's section. If a new section is added on Substack, the sync will warn about an unrecognized `section_id` — add it to `SUBSTACK_SECTION_BY_ID` rather than ignoring the warning.
- **`SECTION_OVERRIDES` is routing, not format.** It pins which publication a post travels with (the three Jamverse announcements route with the fiction pub). It must NOT reach `map_type()` in the resources sync, or those announcements get retyped `type: fiction` in the library — hence `apply_overrides=False` there. Keep the two meanings separate.
- **Series wiring (`scripts/update-series-toc.py`) is obsolete for fiction since the cutover** — the Jamverse series books 301 to Monstrous Times, which maintains its own series pages. Only relevant again if a nonfiction series is ever created here.
