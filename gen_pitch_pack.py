#!/usr/bin/env python3
# Generates the staged pitch pack for Dead Letter Bar (Middletown CT):
# _pitch_<slug>.md, .envelope.json, _pitch_<slug>.send.py (clone of the proven
# cafe-hazeltree lineage), plus PITCH.md / PAYMENT.md / DEPLOY.md mirrors.
# All numeric ground truth (ids, prices, address, email, FB url) is read from
# disk files, never hand-typed, per the display-masking pitfall.
import json, re, os, sqlite3, datetime, subprocess, sys
import datetime as DT

P = "/Users/rleon/.hermes/projects/websites"
SLUG = "dead-letter-bar-middletown-ct"
SD = P + "/sites/" + SLUG
V7 = "Website demo for Dead Letter Bar"

def atomic(path, text):
    tmp = path + ".tmp"
    open(tmp, "w", encoding="utf-8").write(text)
    os.replace(tmp, path)
    print("wrote", path, os.path.getsize(path), "bytes")

def die(msg):
    print("GENFAIL:", msg); sys.exit(1)

# ---------- disk ground truth ----------
cafe = open(P + "/_pitch_cafe-hazeltree.md", encoding="utf-8").read().splitlines()
if len(cafe) != 15: die("cafe draft line count moved: %d" % len(cafe))
sig_line, footer_line = cafe[10], cafe[12]
assert sig_line.startswith("— Jarvis") and footer_line.startswith("OnSmalltalk Media ·")
m = re.search(r"https://buy\.stripe\.com/[^?)\s]+", cafe[8])
pay_base = m.group(0)  # regex already stops at '?'

lane = sqlite3.connect(P + "/lane.db"); lane.row_factory = sqlite3.Row
# CANON founder bundle = PAYMENT.md §35 (plink_1Ub6jJLvO6Vx44saHD4Vb037, Ramon GO 11-12 UID 3031,
# "quoted first in every T1 opening-week pitch", used by all four 11-28/29 sent envelopes).
# The 11-24 'founder_bundle'-tier row plink_1UfHjNLvO6Vx44saQoPtWrFV is a litchi-era one-off
# (pitch utm baked into its stored URL) — kept only as the billing-text cross-check source.
row = lane.execute("select * from links where env='live' and link_id='plink_1Ub6jJLvO6Vx44saHD4Vb037'").fetchone()
db_url = dict(row)["url"]; db_base = db_url.split("?")[0]
if db_base != pay_base: die("lane.db founder url != cafe draft pay base\n db=%s\n draft=%s" % (db_base, pay_base))
cents = dict(row)["cents"]; once = cents // 100
comp = lane.execute("select * from links where env='live' and link_id='plink_1UfHjNLvO6Vx44saQoPtWrFV'").fetchone()
mo = int(re.search(r"\$(\d+)/mo", dict(comp)["billing"]).group(1))
trial = int(dict(comp)["trial_period_days"])
if [once, mo, trial] != [249, 39, 31]: die("offer canon drift: once=%s mo=%s trial=%s" % (once, mo, trial))
fprint = dict(row)["link_id"][-12:]

gd = json.load(open(SD + "/grounding.json", encoding="utf-8"))
gtxt = json.dumps(gd, ensure_ascii=False)
fbset = set(re.findall(r"https://www\.facebook\.com/people/[^\s\"']+", gtxt))
if len(fbset) != 1: die("grounding FB url count %d" % len(fbset))
fb_url = fbset.pop()
m_fb = fb_url.replace("facebook.com/", "m.facebook.com/")
mail = re.findall(r"mailto:([\w.+-]+@[\w.-]+)", open(SD + "/public/contact.html", encoding="utf-8").read())
if not mail or "@" not in mail[0] or not mail[0].endswith("gmail.com"): die("mailto email bad: %r" % mail)
email = mail[0]
html = open(SD + "/public/contact.html", encoding="utf-8").read()
addr = re.search(r"<b>Address</b><span>([^<]+)</span>", html).group(1)
hrs = re.search(r"<b>Hours</b><span>([^<]+)</span>", html).group(1)
zip5 = re.search(r"\b(\d{5})\b", addr).group(1)
if not re.fullmatch(r"\d{5}", zip5): die("zip not 5 digits")

cfg = json.load(open(os.path.expanduser("~/.railway/config.json")))["projects"][SD]
pid, sid = cfg["project"], cfg["service"]
sv = json.load(open("/tmp/shell_svcs.json"))
svc_ids = [e["node"]["id"] for e in sv["data"]["project"]["services"]["edges"] if e["node"]["name"] == SLUG]
if svc_ids != [sid]: die("shell svc mismatch %r vs %r" % (svc_ids, sid))

card = os.environ.get("HERMES_KANBAN_TASK", "")
if not re.fullmatch(r"t_[0-9a-f]{8}", card or ""):
    r = sqlite3.connect(os.path.expanduser("~/.hermes/kanban/boards/websites/kanban.db")).execute(
        "select id from tasks where title like 'Site: Dead Letter Bar%'").fetchone()
    card = r[0] if r else ""
if not re.fullmatch(r"t_[0-9a-f]{8}", card or ""): die("card id unavailable")

REG = os.path.expanduser("~/.hermes/projects/websites/pitch_registry.jsonl")
def norm(s): return re.sub(r"[^a-z0-9]", "", str(s).lower())
tgt = {norm(x) for x in [SLUG, "Dead Letter Bar", "Dead Letter LLC", email]}
hits = 0
for ln in open(REG, encoding="utf-8"):
    try: d = json.loads(ln)
    except Exception: continue
    if d.get("type") != "pitch": continue
    em = norm(d.get("email") or "")
    if em and {x for x in (d.get("name_aliases") or []) + [d.get("business")] if norm(x)} & tgt:
        die("registry guard: %s already pitched (%s)" % (email, d.get("business")))
    if em == norm(email): hits += 1
if hits >= 2: die("inbox cap: %d businesses on %s" % (hits, email))

DEMO_ORIGIN = "https://" + SLUG + "-demo.up.railway.app"
TRIO = "?utm_medium=email&utm_campaign=websites&utm_content="
token = SLUG + "-t1"
demo_url = DEMO_ORIGIN + "/" + TRIO + token
pay_url = pay_base + TRIO + token + "&client_reference_id=" + token
pixel_url = DEMO_ORIGIN + "/open?t=" + token

def add_business_days(d, n):
    while n:
        d += DT.timedelta(days=1)
        if d.weekday() < 5: n -= 1
    return d
SEND_DATE = DT.date(2026, 11, 30)
DUE = add_business_days(SEND_DATE, 5).isoformat()      # 2026-12-07
MATURE = (DT.date.fromisoformat(DUE) + DT.timedelta(days=7)).isoformat()  # 2026-12-14
REG_DATE = "2026-10-23"
age_days = (SEND_DATE - DT.date.fromisoformat(REG_DATE)).days
if not (0 < age_days < 90): die("reg_date scramble guard: age %d" % age_days)

# ---------- draft ----------
body1 = ("ctbites and Chilichili both covered your opening — Pacific-inspired barfare, modern cocktails, "
         "in a building that used to be a morgue. Searching your Main Street address finds press but no "
         "website, so I built the finished one: [See your demo site]({d}) — menu story, hours, and a working contact form.".format(d=demo_url))
body2 = ('Claim it for ${o}, and ${m}/mo after the free {t} days keeps it hosted and edited — cancel anytime: '
         '[Claim it for ${o}]({p}). Want changes? Reply — edits are free. Not interested? Reply "no thanks" and I\'ll stop.'.format(o=once, m=mo, t=trial, p=pay_url))
draft = ["Subject: " + V7, "", "Hi Brendon,", "",
         "**A finished website for Dead Letter Bar is live.**", "", body1, "", body2, "",
         sig_line, "", footer_line, "",
         '<img src="%s" width="1" height="1" alt="" border="0" style="display:block">' % pixel_url]
draft_txt = "\n".join(draft) + "\n"

def core_words(lines):
    body = "\n".join(l for l in lines[1:] if not (l.startswith("<img") or l.startswith("OnSmalltalk Media ·") or l.startswith("— Jarvis") or re.match(r"^Hi [\w'', and]+,$", l)))
    body = re.sub(r"\*\*", "", body)
    body = re.sub(r"\[([^\]]+)\]\((?:https?://)?[^)]+\)", r"\1", body)
    return [w for w in body.split() if w]
words = core_words(draft)
if len(words) > 110: die("word assert FAIL: %d core words" % len(words))
links = draft_txt.count("](" + "http")
if links != 2: die("links=%d" % links)
if draft_txt.count("<img ") != 1 or draft_txt.count("data:") != 0: die("pixel img assert")
if "$" + str(once) not in draft_txt or "$" + str(mo) + "/mo" not in draft_txt or str(trial) + " days" not in draft_txt: die("price canon mismatch in draft")
if re.search(r"[\u2026\ufffd]", draft_txt): die("char corruption in draft")

# ---------- envelope ----------
env = {
  "slug": SLUG,
  "business": "Dead Letter Bar (Middletown CT)",
  "name_aliases": ["Dead Letter Bar", "dead letter bar", "Dead Letter LLC", "deadletterbar", "deadletterllc", "Dead Letter Bar Middletown"],
  "to": email,
  "email_provenance": "self-published by the shop on its OWN Facebook Page intro block (logged-out read 2026-11-29): " + fb_url + " — intro block carries " + email + ". Instagram bio has no email; GBP place card website field EMPTY; email never invented.",
  "greeting_first_name": "Brendon Savoy (chef/barman-operator, ctbites article Nov 2026; story page of built site)",
  "card": card, "board": "websites",
  "token": token,
  "subject": V7, "subject_arm": "v7", "cohort": "brand_new", "shot": False,
  "tier": "founder bundle $" + str(once) + " + $" + str(mo) + "/mo (" + str(trial) + "-day trial)",
  "demo_url": demo_url, "pay_url": pay_url, "pixel_url": pixel_url,
  "followup_due": DUE, "mature_on": MATURE,
  "age_tag": "brand_new",
  "age_reg_source": "press proxy: opened Oct 2026 per ctbites December 2026 openings list + FB event posts dated Oct 23-30 2026; every own-brand domain RDAP-404/unregistered (no domain anchor) — opening date is the age anchor.",
  "reg_date": REG_DATE,
  "feed_id": "press-ct-openings",
  "shop_tz": "America/New_York",
  "email_source_url": fb_url,
  "seat_card": "SENDSEATPLACEHOLDER",
  "staged_note": "staged 2026-11-30 on " + card + "; send duty = seat SENDSEATPLACEHOLDER wake SEATSTAMPPLACEHOLDER (America/New_York window). All build+gates closed 11-29/30 (see card). Nothing sent at staging.",
}
env_txt = json.dumps(env, indent=2, ensure_ascii=False) + "\n"
json.loads(env_txt)
if re.search(r"[\u2026]", env_txt): die("char corruption in envelope")

# ---------- clone the send script ----------
src = open(P + "/_pitch_cafe-hazeltree.send.py", encoding="utf-8").read()

def rep(old, new, n=1):
    global src
    c = src.count(old)
    if c != n: die("anchor count %d != %d for %r" % (c, n, old[:40]))
    src = src.replace(old, new)

# header block: replace lines 1..16 span
i = src.index("# _pitch_cafe-hazeltree.send.py")
jend = "# Envelope carries sent_msg_id after send: re-run after a crash = resume, NEVER re-send."
j = src.index(jend) + len(jend) + 1
header = """# _pitch_dead-letter-bar-middletown-ct.send.py — staged pitch send for Dead Letter Bar
# (544 Main St, Middletown CT; opened Oct 2026; Pacific-inspired barfare + modern cocktails).
# Staged 2026-11-30 on t_CARD at end of build card — the build ran while the recipient
# window (America/New_York) was closed; recipient-local afternoon = 2026-11-30 07:30 ET seat wake.
# Nothing here sends at staging; run with --check-only first, then bare to send.
# Clone of _pitch_cafe-hazeltree.send.py (proven 2026-11-29, itself =
# amateur-denver/award-painting envelope-resume + ASCII-imap-read-back + coercion-guard lineage).
# Subject arm: pilot coin sha256(slug)%2 == 1 ODD -> v7 'Website demo for Dead Letter Bar'.
# No phone anywhere (email-only shop). Liveness = HAS-SITE re-check: own-brand domain matrix
# (RDAP/DNS + HTTP, no-redirect, Chrome UA) must STILL not serve brand+Middletown NAP content,
# and the owner FB intro must STILL render the published email (gated != gone).
# Draft links carry utm trio + client_reference_id + exactly 1 <img> pixel (gated != no-email rule)
# Envelope carries sent_msg_id after send: re-run after a crash = resume, NEVER re-send.
""".replace("t_CARD", card)
src = src[:i] + header + src[j:]

rep("slug = 'cafe-hazeltree'", "slug = '" + SLUG + "'")
i = src.index("stems = [")
j = src.index("]", i) + 1
stems = ["deadletterbar.com", "deadletterbar.net", "deadletterbar.org", "deadletterbar.shop",
         "deadletterbar.us", "deadletterbarct.com", "deadletterct.com", "dead-letter-bar.com",
         "thedeadletterbar.com", "deadletterllc.com", "deadletterbarllc.com",
         "deadletterconsultation.com", "deadletter.bar", "deadletter.pub", "thedeadletter.pub"]
src = src[:i] + "stems = [" + ", ".join(repr(s) for s in stems) + "]" + src[j:]
rep("nap_toks = ('bellingham', '98225', 'railroad')",
    "nap_toks = ('middletown', " + repr(zip5) + ", 'main st')")
rep("brand_toks = ('cafe hazeltree', 'cafehazeltree', 'cafe-hazeltree')",
    "brand_toks = ('dead letter bar', 'deadletterbar', 'dead-letter-bar', 'dead letter')")
rep("_cafehazeltree_lv.html'", "_deadletterbar_lv.html'")
rep("('https://www.facebook.com/p/Cafe-Hazeltree-61591866449764/',\n                                 'https://m.facebook.com/p/Cafe-Hazeltree-61591866449764/')",
    "(" + repr(fb_url) + ",\n                                 " + repr(m_fb) + ")")
rep("'SUBJECT', '\"Your new website is live\"'", "'SUBJECT', '\"Website demo for\"'")
rep("# v6 ASCII stem", "# v7 ASCII stem")
rep("brand + Bellingham markers present", "brand + Middletown markers present")
rep("brand-title AND Bellingham-NAP-body aborts", "brand-title AND Middletown-NAP-body aborts")
rep("('Cafe', 'Hazeltree')", "('Dead', 'Letter', 'Bar')")
rep("'cafe hazeltree' not in body_demo or 'bellingham' not in body_demo",
    "'dead letter bar' not in body_demo or 'middletown' not in body_demo")
rep("live Bellingham-titled site", "live Middletown-titled site")

# registry note span
i = src.index('note=("new_prospect pitch v6 arm ')
jend = '"follow-up seat card t_424e7c92."))'
j = src.index(jend) + len(jend)
new_note = f'''note=("new_prospect pitch v7 arm (subject Website demo for this shop, coin sha256%2 odd); co-hosted service {sid} inside the-plain-bar shell; demo {SLUG}-demo.up.railway.app noindex, 18-route live walk, render sweeps v1+v2 clean, vision claims adjudicated zero; contact = the shop-published FB business email ({email} self-published on its own FB Page intro {fb_url}); {len(words)} core words, 2 utm'd links + open-pixel, client_reference_id=" + token + "; founder bundle ${once}+${mo}/mo {trial}d trial, live checkout object (lane.db live row); inbox fresh: 0 registry businesses on {email}; owner-local tz America/New_York; liveness: own-brand domain matrix still serves no NAP site (RDAP-404/HTTP re-check at send) + m.facebook + desktop FB render email still live (gated != no-email rule); v7 subject no-question-mark; t1 msg_id=" + msg_id + "; sent-copy read-back uid=" + (hit['uid'] if hit else '?') + "; t2 nudge due {DUE} via "
              "follow-up seat card SENDSEATPLACEHOLDER"))'''
src = src[:i] + new_note + src[j:]

# events mirror expression
i = src.index("'new_prospect v6 pitch (origin card ")
jend = "+ (hit['uid'] if hit else '?')))"
j = src.index(jend, i) + len(jend)
new_ev = ("'new_prospect v7 pitch (origin card t_CARD, seat card SEATPH): 11-30 build+deploy+gates clean; co-host the-plain-bar shell service; ' + subject + ' -> ' + env['to'] + '; msg_id=' + msg_id + '; token=' + token + ' (utm+client_reference_id+pixel); ' + str(len(words)) + ' core words; demo live ' + demo_url.split('?')[0] + ' + Stripe checkout 200 + pixel 200; ' + ' FB-published email live ' + env['to'] + ' (owner-local America/New_York); relay lane-mailbox-proven at build (drill token DLB-RESUME-1130), sent-copy read-back uid=' + (hit['uid'] if hit else '?')))").replace("t_CARD", card).replace("SEATPH", "SENDSEATPLACEHOLDER")
src = src[:i] + new_ev + src[j:]

rep(r'''new_prospect v6 (pilot coin sha256(slug)%2 even); brand_new storefront cohort (opened 2026-10-03 per press, Black Drop successor inside Emmaquatics, Bellingham); inbox = shop\'s own FB-published business email (self-published intro block); t2 seat card drives 12-07; teardown after ladder completes''',
    r'''new_prospect v7 (pilot coin sha256(slug)%2 odd); brand_new cohort (opened ~Oct 2026 per ctbites December-2026 openings list + FB event posts 10-23 to 10-30; age anchor = opening date not domain reg); inbox = the shop-published FB business email; t2 seat card drives 2026-12-07; teardown after ladder completes''')
rep("'America/Los_Angeles',", "'America/New_York',")
rep("'1135 Railroad Ave, Bellingham WA 98225 (press + FB intro)'", repr(addr + " (verified card facts: press + FB intro)"))
c = src.count("Bellingham") + src.count("bellingham") + src.count("azeltree") + src.count("Cafe") - src.count("_pitch_cafe-hazeltree.send.py")
if c: print("residual old tokens:", c); die("residuals remain")

open("/tmp/clone_probe.py", "w", encoding="utf-8").write(src)
if re.search(r"[\u2026\ufffd]", src): die("char corruption in clone")
subprocess.run([sys.executable, "-c", "import ast; ast.parse(open('/tmp/clone_probe.py').read())"], check=True)

atomic(P + "/_pitch_" + SLUG + ".md", draft_txt)
atomic(P + "/_pitch_" + SLUG + ".envelope.json", env_txt)
atomic(P + "/_pitch_" + SLUG + ".send.py", src)
os.chmod(P + "/_pitch_" + SLUG + ".send.py", 0o755)

# ---------- site-dir docs ----------
atomic(SD + "/PITCH.md", open(P + "/_pitch_" + SLUG + ".md", encoding="utf-8").read())
atomic(SD + "/PAYMENT.md", "\n".join([
  "# Payment — Dead Letter Bar (Middletown CT)",
  "",
  "Tier: T1, opening-week founder bundle. Price = lane.db live Stripe object:",
  "- $" + str(once) + " one-time for the finished site (demo " + DEMO_ORIGIN + ")",
  "- $" + str(mo) + "/mo care (hosting + edits) after a " + str(trial) + "-day free trial, month-to-month, cancel anytime",
  "- Pay page: " + pay_base + " (live founder checkout object; guarantee trio + anchors live there, not in the email)",
  "- Cannabis rule n/a (bar, not cannabis) — Stripe stands for this client",
  "- Quote discipline: never quote without a live Stripe object (lane rule); this object verified " + DT.date.today().isoformat(),
  "- After payment: paid-handoff runbook DELIVERY.md (trial-end/first-bill dates in writing, domain tree, go-live, day-25 note)",
  "", ""]) + "\n")
atomic(SD + "/DEPLOY.md", "\n".join([
  "# Deploy — Dead Letter Bar (Middletown CT)",
  "",
  "- Railway project (co-host shell): the-plain-bar " + pid + " (env production)",
  "- Service: " + sid + " (serviceCreate 2026-11-29; account project cap workaround per DEPLOY canon)",
  "- Preview host: " + DEMO_ORIGIN + " (-production renamed to -demo; X-Robots-Tag noindex live)",
  "- GH: https://github.com/gnaritas/" + SLUG + " (public, main; BUILT-2026-11-29 line)",
  "- Redeploy: railway up -d -y -s " + SLUG + " from sites/" + SLUG + " (multi-service shell needs -s; railway.json; ~/.railway/config.json entry present)",
  "- Form relay: Brevo HTTP v3 over 443 (BREVO_API_KEY service var, fingerprint cffe2fd403422f54; SMTP egress dead on Railway); to: lane mailbox jarvis+websites@ via MAIL_TO (canon), from: SITE sender so owner replies thread to the site address; end-to-end proven 11-30 (POST 303→/thanks, inbox hit token DLB-RESUME-1130, no MAILERR)",
  "- Funnel canon: OPEN only on /open pixel route; CLICK on any utm'd GET; node server.js (no req.query)",
  "- Hours on site: " + hrs,
  "- Address on site: " + addr,
  "- Gates: check_facts PASS | _verify FAIL[0] warn[0] | resume-run 11-30: redeploy b8c4eb9f, 17-route live walk + HEAD green, live==local md5 parity every file, X-Robots-Tag noindex per page, map iframes EAGER live (lazy gone; contact map paints in-capture), POST /contact 303→/thanks relay-proven to lane inbox (token DLB-RESUME-1130, zero MAILERR), OPEN funnel line canonical JSON, v3 render sweep PASS 0 fails (overflow 0px both viewports) + vision montages desktop+mobile 9/9 CLEAN each",
  "- lane.db: deploy+service rows set via sites_agency_state.py; export+verify IDENTICAL",
  "- Staged pitch: _pitch_" + SLUG + ".md + .envelope.json + .send.py at projects/websites root; send duty = seat card (wake 2026-11-30 07:30 America/New_York); nothing sent at staging",
  "", ""]) + "\n")

print(json.dumps({
  "slug_ok": SLUG in draft_txt and SLUG in src,
  "words_core": len(words), "links": links,
  "prices_canon": [once, mo, trial], "db_base_match": db_base == pay_base,
  "email": email, "fb": fb_url[:58], "addr": addr, "zip5": zip5,
  "age_days": age_days, "due": DUE, "mature": MATURE,
  "token": token, "card": card, "pid12": pid[:12], "sid12": sid[:12],
  "v7_in_clone": '"Website demo for"' in src,
  "readback_words": "('Dead', 'Letter', 'Bar')" in src,
  "tz_ny": src.count("'America/New_York',"),
  "clone_no_old": src.count("azeltree") + src.count("ellingham") - src.count("_pitch_cafe-hazeltree.send.py") == 0,
  "placeholders": src.count("SENDSEATPLACEHOLDER") + env_txt.count("PLACEHOLDER"),
}, indent=1))
