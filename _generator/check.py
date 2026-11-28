#!/usr/bin/env python3
"""Checks the built site in the repository root. Prints OK or a list of problems."""
import json, os, re, sys
root = sys.argv[1] if len(sys.argv) > 1 else "."
problems = []
banned = re.compile(r"hellaby|sandbeck|kimberworth|grange park|\btop play\b|\beyre\b|go2padel\.org", re.I)
pages = [f for f in os.listdir(root) if f.endswith(".html") and f != "index1.html"]
for f in pages + ["sitemap.xml", "style.css"]:
    s = open(os.path.join(root, f), encoding="utf-8").read()
    for h in re.findall(r'(?:href="|content="https://go2padel\.co\.uk|<loc>https://go2padel\.co\.uk|url\()(/[^"<)#]*)', s):
        if h != "/" and not os.path.isfile(os.path.join(root, h.lstrip("/"))):
            problems.append(f"{f}: broken link {h}")
    for m in re.findall(r'<script type="application/ld\+json">(.*?)</script>', s, re.S):
        try:
            json.loads(m)
        except ValueError:
            problems.append(f"{f}: invalid schema JSON")
    m = banned.search(re.sub(r"<[^>]+>", " ", s))
    if m:
        problems.append(f"{f}: banned term '{m.group(0)}'")
    if f.endswith(".html") and "<h1>" not in s:
        problems.append(f"{f}: no h1")
print("OK: %d pages" % len(pages) if not problems else "\n".join(problems))
sys.exit(1 if problems else 0)
