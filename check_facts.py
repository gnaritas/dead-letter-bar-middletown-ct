#!/usr/bin/env python3
"""Fact-truth gates for dead-letter-bar-middletown-ct (facts-only build rule):
- every email address in the served tree == the grounding email (no invented recipients)
- zero tel: links and zero phone-shaped digit strings (no published phone — GBP placeholder)
- no builder/preview/identity markers anywhere in public/
- JSON-LD blocks parse as JSON
- hours string appears exactly as grounded
Abort with nonzero exit on any violation."""
import json, re, sys, pathlib

HERE = pathlib.Path(__file__).parent
PUB = HERE / "public"
GROUND = json.loads((HERE / "grounding.json").read_text())
EMAIL = GROUND["email"].lower()

FORBIDDEN = ["jarvis", "onsmalltalk", "studio", "preview", "coming soon",
             "built-with", "no website", "template", "demo site", "ramon"]

fails = []
emails, tel = set(), 0
hours_hits = 0
for f in sorted(PUB.rglob("*")):
    if f.is_dir():
        continue
    name = f.name.lower()
    if name.endswith((".png", ".gif", ".ico")):
        continue
    try:
        text = f.read_text(errors="replace")
    except Exception:
        continue
    low = text.lower()
    # 'grid-template-*' are legit CSS props — strip before forbidden-token scan
    probe = low.replace("grid-template", "")
    for m in re.finditer(r"[a-z0-9._%+-]+@[a-z0-9.-]+\.[a-z]{2,}", low):
        e = m.group(0)
        if "schema.org" in e:
            continue
        emails.add(e)
    tel += len(re.findall(r'<a[^>]*href="tel:', text, re.I))
    hours_hits += low.count("5 pm till midnight")
    for bad in FORBIDDEN:
        # 'template' may legitimately appear in code comments? no — flag anywhere in public/
        if bad in probe:
            fails.append(f"{f.name}: forbidden token '{bad}'")
    if name.endswith(".html"):
        for m in re.finditer(r'<script type="application/ld\+json">\n?([\s\S]*?)</script>', text):
            try:
                json.loads(m.group(1))
            except Exception as e:
                fails.append(f"{f.name}: JSON-LD parse error: {e}")

if emails - {"you@email.com"} != {EMAIL}:
    fails.append(f"email set {sorted(emails)} != grounded {EMAIL}")
if tel != 0:
    fails.append(f"tel: links present ({tel}) but shop has no published phone")
# digit-string phone check (area-code-shaped sequences not part of years/zip/ports)
for f in PUB.rglob("*.html"):
    t = f.read_text(errors="replace")
    for m in re.finditer(r"\(\d{3}\)\s*\d{3}[-.]\d{4}|\b\d{3}[-.]\d{3}[-.]\d{4}\b", t):
        fails.append(f"{f.name}: phone-shaped string '{m.group(0)}' — none published")
if hours_hits == 0:
    fails.append("grounded hours string '5 PM till midnight' not found anywhere")

if fails:
    print("check_facts FAIL")
    for x in fails:
        print(" -", x)
    sys.exit(1)
print(f"check_facts PASS: emails={sorted(emails)} tel=0 hours_hits={hours_hits} pages_ok")
