# tools

- `build.py <facts.json> [--out file]`: builds a demo page from a facts file. If you don't pass `--out`, it writes `demo/<slug>/index.html`.
- `designs/<name>.py` + `.css`: one module per design concept. Each one exposes `render(facts) -> html`.
- `samples/`: example facts files.

Every demo is built from these tools. Don't hand-edit generated HTML: change the facts file or the design, then rebuild.
