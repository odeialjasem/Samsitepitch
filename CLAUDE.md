# CLAUDE.md: samsitepitch (demo sites)

GitHub Pages repo for samsitepitch.co.uk. Every demo is a preview built for a UK heating or plumbing limited company, served at `/demo/<slug>/` with `noindex`. Business rules (who counts as a lead, sending, email wording) live in the workspace CLAUDE.md; this file covers the tools here.

## Pipeline for a new demo
1. **Facts first.** Create `demo/<slug>/facts.json` (copy `tools/samples/trust-boiler-care-limited.json`). Every claim needs a `source` URL; Gas Safe, Which?, years, 24-hour, guarantees and similar are refused without one. `reviews` and `proof` may be `null`.
2. `python3 tools/check_facts.py` must show `ok` for the slug.
3. `python3 tools/build.py demo/<slug>/facts.json` writes the page, `og.jpg` and `favicon.svg`. It refuses a design used in the last 3 demos (`--allow-repeat` overrides). Designs: `tools/designs/README.md`.
4. `python3 tools/images.py <slug>` if the page has photos (WebP, sizes, deletes unused).
5. `python3 tools/qa.py <slug> --shots <dir>` and look at the 390 and 1440 screenshots.
6. Email: `SAM_MOBILE=... python3 tools/write_email.py <slug> --angle trust|searcher|own-words`, then `python3 tools/lint_email.py <drafts.json>`. Zero errors before O sees it.
7. **Clear it to send:** `python3 tools/send_checks.py <drafts.json> <slug>` runs every website and email check, plus whether the badge covers a call link. Add its output as new rows in the n8n table `send_checks`. n8n emails a firm only if the live page and email are exactly the ones that passed, so run it again after changing the page, `assets/badge.js` or the wording.

## Rules
- Never edit a generated page by hand: change `facts.json` or the design, then rebuild.
- Never claim anything about a business that isn't in its own sources. A false Gas Safe claim is illegal.
- No `ld+json` schema, no business's own photos, no Tailwind CDN, no stock-photo-behind-overlay heroes.
- Every page keeps the call bar, the "Preview by Sam Site Pitch" badge (above the call bar) and the "Not the official website" note. `pagecheck.static()` enforces this.
- Phone first load stays under 500 KB (`qa.py` fails it).
- Keys only from env (`UNSPLASH_ACCESS_KEY`, `SAM_MOBILE`), never committed.
- Private files (tools, TODO.md, facts.json, this file) are kept off the live site by `tools/write_config.py`; re-run it after adding a top-level file.

## Checks
- `.githooks/pre-push` runs `check_facts.py` and `qa.py` (`git config core.hooksPath .githooks`).
- `.github/workflows/checks.yml` runs facts, HTML well-formedness and email lint on every push.
- Pushing from the codespace: `env -u GITHUB_TOKEN git -c credential.helper= -c 'credential.https://github.com.helper=!gh auth git-credential' push origin main`.
- Nothing is pushed live until O says so.

## Other tools
`og.py` (link previews), `analytics.py add samsitepitch` (GoatCounter, cookieless), `photos.py` (photo library), `followup_shot.py` (screenshot for a follow-up), `migrate/` (one-off fixes for the older hand-built demos).

**Speed (22 Dec 2026):** fonts live in `assets/fonts` and are added by `tools/fonts.py`, and `base.css` is written into each page, so a page waits for nothing outside our site. Test with `tools/speed.py`. After editing `assets/base.css`, rebuild every page.

**Privacy and accessibility (22 Dec 2026):** every demo footer links to `/#privacy`, which has a "Don't count my visits" button. Visit counting (`assets/views.js`) relies on the UK statistics exception, so keep that notice and button, and use the totals only to improve the previews, never to chase someone for opening one. New third parties, forms or cookies need the notice updated first. The audit is in the private `claude-workspace/docs/compliance-check-2026-12-22.md`.
