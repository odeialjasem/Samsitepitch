# tools

- `build.py <facts.json> [--out file]`: builds a demo page from a facts file. If you don't pass `--out`, it writes `demo/<slug>/index.html`.
- `designs/<name>.py` + `.css`: one module per design concept. Each one exposes `render(facts) -> html`.
- `samples/`: example facts files and one made-up email. The real drafts live in the private `claude-workspace/data/`; `emails-2*.json` here is a link to them and never committed.

Every demo is built from these tools. Don't hand-edit generated HTML: change the facts file or the design, then rebuild.
- `check_facts.py`: lints every `facts.json`.
- `status.py`: one line per demo, with facts, page check, email, lead status and what to do next. It needs `.leads.json` (lead statuses copied from n8n) and the results `qa.py` saves in `.qa.json`; both are git-ignored.
- `golive.py <slug> <domain>`: turns a demo into the client's finished site in `clients/<slug>/` (git-ignored). `--practice` rehearses it.
- `qa.py [slug ...] [--shots DIR]`: browser QA at 360, 390, 768 and 1440px. It checks sideways scroll, the badge overlapping the call bar, wrapped buttons, tap targets (44px on touch, 24px on desktop), script errors, and that a call link is in the first screen.
- `send_checks.py <drafts.json> [slug ...]`: all of the above plus the email lint and a badge-over-call-link check, as records for the n8n table `send_checks`. The sender holds any firm without a matching pass.
- `.githooks/pre-push` runs both and blocks a bad push. Enable it with `git config core.hooksPath .githooks`.
