"""Load KEY=value lines from the repo's .env (git-ignored) into os.environ, without overriding."""
import os, pathlib

f = pathlib.Path(__file__).resolve().parent.parent / ".env"
if f.exists():
    for line in f.read_text().splitlines():
        k, sep, v = line.partition("=")
        if sep and not k.startswith("#"):
            os.environ.setdefault(k.strip(), v.strip().strip('"'))
