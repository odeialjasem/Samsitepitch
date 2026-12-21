# TODO: site-wide improvements

From an audit of every demo, the live domain and the outreach pipeline on 21 Dec 2026. Each item is a change to the **system** (the template, the tools and the rules), so it improves every site built from now on, not just one page.

## Foundations and code cleanup
- [x] **1. Bring the site generator into this repo.** *(Done 21 Dec: `tools/build.py` and a `designs/` module now build pages from a facts file. The original `template-v2.py` lives outside this repo and wasn't available here, so the generator was rewritten from the v4 design. Copy the old one in if anything from it is still needed.)* Put `template-v2.py` and `add_badge.py` under `/tools`. Right now the repo holds only finished HTML, so the template's history lives somewhere else and fixes never come back here. Every demo should be built by one versioned script.
- [x] **2. Move shared code into `/assets`.** *(Done: `assets/base.css` holds the reset, focus ring, call bar and badge styles, and `assets/badge.js` the badge, now with Escape to close. Generated pages link to them. The 9 older hand-built demos still have inline copies, and those go when they're rebuilt with the generator.)* That's the preview badge script, a CSS reset and the call-bar styles. Each demo currently has 4 or 5 inline `<script>` blocks copied from page to page, so a badge fix means editing 10 files.
- [x] **3. Give every demo a `facts.json`** as the single source of truth. It holds the name, contact first name, towns, services, accreditations (each with a source URL), and the review score with its source and date. Both the page and the email are generated from it. Today 5 demos claim Gas Safe and Genie's claims 24-hour cover, with no source recorded anywhere, and a false Gas Safe claim is illegal. *(Done: all 10 demos have one. Trust's is complete. The other 9 were extracted from their pages with `"source": null` on every claim. `tools/check_facts.py` lints them, and `build.py` refuses to build a page with an empty field or an unsourced claim. Still to do: O or the research step adds sources, starting with Genie's Gas Safe and 24-hour claims.)*

## UI/UX polish
- [x] **4. Replace the single template with a set of concepts.** *(Done: there are 2 designs, `livery` and `jobsheet`, each with its own palette, fonts and section order, plus a registry in `tools/designs/README.md`. `build.py` refuses a design used in the last N demos. Add a third and fourth design to reach the full "last 3" rule.)* Add a `designs/` registry where each entry has a concept, palette, type pair and section order. The generator should refuse a palette, font or section order used in the last 3 demos. All 9 Tailwind demos have the same headings in the same order (About → Our services → Why customers choose → Reviews → Area → Simple from start to finish), so they read as a mail merge.
- [ ] **5. Build a photo library and stop reusing the same 7 stock photos.** **BLOCKED, waiting on O:** *the tooling is done. `assets/photos/` holds the 7 photos deduplicated, with a tagged `manifest.json` and usage counts. `tools/photos.py report|pick|fetch` picks the least-used photo and fetches more from Unsplash. Unsplash blocks fetching without a key, and the open-licence sources returned unusable photos. To finish: get a free key at unsplash.com/developers, then run `UNSPLASH_ACCESS_KEY=... python3 tools/photos.py fetch "plumber" engineer 10` for each tag until there are 40 or more.)* The repo has 50 image files but only 7 distinct images, and one photo appears in 9 demos. Prospects in the same town will spot it. Build a tagged library of at least 40 photos (boilers, bathrooms, radiators, vans, tools) and never repeat a hero photo. Drop the "stock photo behind dark overlay" hero altogether, since it's the strongest AI-template tell.
- [ ] **6. Replace the dead quote form.** All 9 older demos have a form that says "doesn't send anything yet", and a broken-looking form undercuts the pitch. Put a "Text a photo" button (an `sms:` link with a pre-filled message) and the tap-to-call button there instead. Only Trust has these now.
- [ ] **7. Make the sticky mobile call bar and the preview badge fixed parts of the template,** with the badge always above the bar. Add a rule to the generator that a call action must appear in the first 600px at a 360px width.

## Mobile responsiveness
- [ ] **8. Add `tools/qa.py`, a Playwright check at 360, 390, 768 and 1440px.** It should fail on sideways scroll, the badge overlapping the call bar, button text wrapping, tap targets under 44px, or a missing call link in the first screen. Run it from a pre-push hook or a GitHub Action so a broken demo can't go live. It also replaces the "check the real render on a phone" step in CLAUDE.md.

## SEO and metadata
- [ ] **9. Build a real homepage at samsitepitch.co.uk.** Right now the bare domain shows GitHub's default rendering of the README: just the word "Samsitepitch". The first thing a wary plumber does is check the sender's domain. The page needs: who Sam is, a mobile number, an email address, what a preview is, a privacy notice (where you got their details, and how to opt out, as UK GDPR requires), and a "remove my preview" contact.
- [ ] **10. Add a custom `404.html` and a `robots.txt`.** Today a wrong demo link shows "Page not found · GitHub Pages", and `/robots.txt` returns 404. Make the 404 page link to the homepage and Sam's contact details. In robots.txt, disallow `/demo/`. The pages already have `noindex`, and this adds a second guard.
- [ ] **11. Add Open Graph tags, an OG image and a favicon to every demo.** None of the 10 have any. When a prospect forwards the link on WhatsApp or text, it shows a bare URL instead of a preview card of their own site. Have `qa.py` take a 1200×630 screenshot of each demo as `og.png`, and add a simple monogram SVG favicon.
- [ ] **12. Remove the `LocalBusiness` and `AggregateRating` schema from preview pages.** Those 9 demos publish structured data about businesses we don't represent, and self-published rating markup is exactly what Google penalises. It does nothing on a noindex page anyway. Add it only when a client goes live and confirms the details.

## Accessibility
- [ ] **13. Build accessibility into the template.** Add a "Skip to main content" link, a visible `:focus-visible` ring on every link and button (the Trust v3 page has none), and `aria-expanded` on the badge. Also run axe-core inside `qa.py`, so missing contrast or labels fail the build.

## Page speed
- [ ] **14. Remove the Tailwind CDN from the 9 demos that still use it.** It downloads a large script and compiles CSS in the visitor's browser, which causes a flash of unstyled page on slow phones, and Tailwind itself says not to use it in production. Have the generator write plain static CSS, as on the Trust page (11 KB against 30-37 KB of HTML, plus the CDN script).
- [ ] **15. Convert images to WebP with `srcset` and explicit dimensions.** Each demo ships 400-540 KB of JPEGs, and 45 of the 50 `<img>` tags have no width or height, which makes the layout jump. Also delete unused files: Trust ships 5 photos but uses 2. Aim for the main content appearing in under 1.5 s on 4G.
- [ ] **16. Cut font weight.** Load at most 2 families and 3 weights, with `font-display: swap` and a preconnect, and preload only the display font. Stop using Inter: it's on the overused list and is in all 9 Tailwind demos.

## Cold messaging
- [ ] **17. Add `tools/lint_email.py` and run it before any draft can be marked `approved`.** It checks:
  - 50-90 words, and a subject of 2-6 words in sentence case
  - no `[placeholder]` or `{field}` left in
  - exactly one link, and it must be this lead's own demo
  - nothing from the banned-word list, no long dashes, no lists of three
  - the opening line isn't reused from another email in the same batch
  - every claim also appears in that demo's `facts.json`

  n8n now blocks placeholders. This catches everything else earlier.
- [ ] **18. Generate each email from the same `facts.json` as the demo,** with the angle (trust, searchers or their own words) chosen and recorded per lead. The email then can't promise something the demo doesn't show. Recording the angle also makes it possible to A/B test angles across batches.
- [ ] **19. Add cookieless view counts to demo pages,** such as GoatCounter, with one counter per slug and no cookies or personal data. The emails stay plain text with tracking off, which keeps deliverability high. Knowing a demo was opened lets you send the follow-up to warm leads first. This was growth idea 4.
- [ ] **20. Auto-make a phone screenshot of each demo for the follow-up email.** The research says a follow-up should add something new, and a picture of their own site on a phone is the strongest new thing. Have `qa.py` save `followup.png` at 390px, and use it in the 3-working-day follow-up, sent in the same thread using the stored `message_id`.
