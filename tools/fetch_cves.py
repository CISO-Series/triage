#!/usr/bin/env python3
"""Keep Triage's CVE pool and plan its runs. A new run starts every Tuesday and Friday at 12:00 AM Pacific.
Run from the repo root:

  1. python3 tools/fetch_cves.py fetch [--days 14] [--max-new 40]
       Pulls recent CVEs from NVD (and CISA's KEV list) and ADDS the best new ones to the standing pool in
       data/pool.json, which keeps growing across fetches (it is not replaced). New CVEs only fill score bands
       and vendors that are short of unused CVEs, so the pool stays balanced. Use --days 120 to reach further back.

  2. Write cards in data/bullets.json for every pool CVE that has none:
       {"CVE-…": {"vendor": "…", "affects": "…", "flaw": "…", "access": "…", "impact": "…"}}
     or, when no honest card can be written, record it in data/skipped.json as {"CVE-…": "reason"}, so it isn't
     judged again. `status` lists what still needs a card.

  3. python3 tools/fetch_cves.py plan --run N
       Drafts run N in data/runs.json. Questions 1-6 are picked automatically by score gap. For questions 7-10
       (the hardest) it prints shortlists of candidate pairs ranked by how misleading the cards look; a person
       (or Claude) chooses each one with:
     python3 tools/fetch_cves.py pick --run N --q 7 CVE-A CVE-B --why "why this pair is tough"

  4. python3 tools/fetch_cves.py build
       Checks every card and every run, then writes the current run, the next run and a practice archive (CVEs
       from past runs) into the CVE-DATA block in index.html. It refuses to build, leaving index.html untouched,
       on any problem.

data/runs.json is also the record of which CVEs have been used: a CVE in any run is never used again.

Source: NVD CVE API 2.0 (public, no key; requests are spaced for its rate limit).
"""
import argparse, json, random, re, sys, time, urllib.request
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

NVD = "https://services.nvd.nist.gov/rest/json/cves/2.0"
KEV = "https://www.cisa.gov/sites/default/files/feeds/known_exploited_vulnerabilities.json"
ROOT = Path(__file__).resolve().parent.parent
INDEX = ROOT / "index.html"
POOL, BULLETS = ROOT / "data" / "pool.json", ROOT / "data" / "bullets.json"
RUNS, SKIPPED = ROOT / "data" / "runs.json", ROOT / "data" / "skipped.json"
UA = {"User-Agent": "triage-game-cve-fetch"}
INDEX, POOL, BULLETS = ROOT / "index.html", ROOT / "data" / "pool.json", ROOT / "data" / "bullets.json"
UA = {"User-Agent": "triage-game-cve-fetch"}

# Vendors/products people will recognize. Matched only at the start of a description.
VENDORS = [
    "Microsoft", "Windows", "Exchange", "SharePoint", "Azure", "Apple", "macOS", "iOS", "Google", "Chrome",
    "Android", "Cisco", "Fortinet", "FortiOS", "FortiGate", "Palo Alto Networks", "PAN-OS", "Ivanti", "VMware",
    "Citrix", "NetScaler", "Juniper", "F5", "BIG-IP", "SonicWall", "Check Point", "Zyxel", "TP-Link", "D-Link",
    "Netgear", "ASUS", "Synology", "QNAP", "Oracle", "SAP", "Adobe", "Atlassian", "Confluence", "Jira",
    "GitLab", "GitHub", "Jenkins", "Apache", "Tomcat", "Kafka", "Struts", "nginx", "OpenSSL", "OpenSSH",
    "Linux kernel", "Mozilla", "Firefox", "Thunderbird", "WordPress", "Drupal", "Joomla", "IBM", "HPE",
    "Dell", "Lenovo", "Intel", "AMD", "NVIDIA", "Qualcomm", "Samsung", "Siemens", "Schneider Electric",
    "Rockwell", "Veeam", "SolarWinds", "Zoom", "Slack", "Salesforce", "ServiceNow", "Splunk", "Elastic",
    "Kubernetes", "Docker", "Redis", "PostgreSQL", "MySQL", "MongoDB", "Grafana", "Moodle", "Roundcube",
    "Zimbra", "Progress", "MOVEit", "WS_FTP", "Kemp", "Sophos", "Trend Micro", "ESET", "Bitdefender",
    "CrowdStrike", "SentinelOne", "Okta", "Cloudflare", "AWS", "Amazon", "Node.js", "PHP", "Python",
    "Go ", "Rust", "curl", "libxml2", "Ghostscript", "ImageMagick", "FFmpeg", "Vim", "Git ", "Erlang",
    "Langflow", "Ollama", "ComfyUI", "n8n", "Next.js", "React", "Django", "Spring", "WatchGuard", "Ubiquiti",
    "MikroTik", "Hikvision", "Dahua", "Commvault", "Veritas", "CyberArk", "BeyondTrust", "SysAid",
    "ManageEngine", "Zoho", "Craft CMS", "Magento", "Adobe Commerce", "Microsoft Edge", "Office", "Outlook",
]
CANON = {"Windows": "Microsoft", "Exchange": "Microsoft", "SharePoint": "Microsoft", "Azure": "Microsoft",
         "Office": "Microsoft", "Outlook": "Microsoft", "Microsoft Edge": "Microsoft", "macOS": "Apple",
         "iOS": "Apple", "Chrome": "Google", "Android": "Google", "FortiOS": "Fortinet", "FortiGate": "Fortinet",
         "PAN-OS": "Palo Alto Networks", "NetScaler": "Citrix", "BIG-IP": "F5", "Confluence": "Atlassian",
         "Jira": "Atlassian", "Tomcat": "Apache", "Kafka": "Apache", "Struts": "Apache", "Firefox": "Mozilla",
         "Thunderbird": "Mozilla", "MOVEit": "Progress", "WS_FTP": "Progress", "Magento": "Adobe",
         "Adobe Commerce": "Adobe", "ManageEngine": "Zoho", "Go ": "Go", "Git ": "Git"}
GENERIC = {"PHP", "Python", "Go", "Rust", "Node.js", "Git", "React", "Erlang"}


# The standing pool is balanced on its UNUSED CVEs: a fetch only adds CVEs to score bands and vendors below these.
AVAIL_PER_BUCKET = 24   # per 1.0-wide score band, so "higher" isn't always the safe call
AVAIL_PER_VENDOR = 12   # variety: no vendor floods the pool
ARCHIVE_MAX = 200       # past-run CVEs carried in the page for practice runs (newest runs first)
WP_PLUGIN = re.compile(r"plugin for WordPress", re.I)

# ---- Runs: must match ROTATE/LEVELS/PLAN in index.html ----
TZ = ZoneInfo("America/Los_Angeles")
FIRST_RUN = date(2026, 11, 20)    # Fri: run #1. Runs #1 and #2 were weekly (Fridays).
TWICE_FROM = date(2026, 12, 1)    # Tue: run #3. From here a run starts every Tuesday and Friday.
LEVELS = [("P5", 30, 99), ("P4", 20, 29), ("P3", 12, 19), ("P2", 6, 11), ("P1", 3, 5), ("P0", 1, 2)]  # gap in tenths
PLAN = [0, 0, 1, 1, 2, 2, 3, 3, 4, 5]   # level for each of the 10 questions
AUTO_QS = 6                              # questions 1-6 are picked by gap alone; 7-10 by judgment


def run_number(d):
    if d < FIRST_RUN:
        return 0
    if d < TWICE_FROM:
        return (d - FIRST_RUN).days // 7 + 1
    off = (d - TWICE_FROM).days
    return 3 + 2 * (off // 7) + (1 if off % 7 >= 3 else 0)


def run_date(n):
    if n <= 2:
        return FIRST_RUN + timedelta(days=7 * (n - 1))
    return TWICE_FROM + timedelta(days=7 * ((n - 3) // 2) + 3 * ((n - 3) % 2))


def today_pt():
    return datetime.now(TZ).date()


def get(url, tries=4):
    for i in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=120) as r:
                return json.load(r)
        except Exception:  # NVD rate-limits with 403/503; back off and retry
            if i == tries - 1:
                raise
            time.sleep(10 * (i + 1))


def fetch_nvd(days):
    # NVD allows at most 120 days per query, so walk back in 30-day windows.
    end = datetime.now(timezone.utc).replace(microsecond=0)
    start = end - timedelta(days=days)
    fmt = lambda d: d.strftime("%Y-%m-%dT%H:%M:%S.000Z")
    out = []
    while start < end:
        w_end = min(start + timedelta(days=30), end)
        idx = 0
        while True:
            d = get(f"{NVD}?pubStartDate={fmt(start)}&pubEndDate={fmt(w_end)}&resultsPerPage=2000&startIndex={idx}")
            out += d["vulnerabilities"]
            idx += d["resultsPerPage"]
            print(f"  NVD {start:%Y-%m-%d}..{w_end:%Y-%m-%d}: {idx}/{d['totalResults']}", file=sys.stderr)
            time.sleep(7)
            if idx >= d["totalResults"] or not d["resultsPerPage"]:
                break
        start = w_end
    return out


def pick_vendor(desc):
    # Only the opening of a description names the affected product; later mentions are often
    # dependencies or examples ("...via curl") that would mislabel the card.
    head = desc[:70]
    hits = [(m.start(), v) for v in VENDORS
            for m in [re.search(r"(?<![\w-])" + re.escape(v.strip()) + r"(?![\w-])", head)] if m]
    if not hits:
        return None
    # Language names often describe the bug class ("PHP Object Injection in <product>").
    specific = [h for h in hits if h[1].strip() not in GENERIC]
    v = min(specific or hits)[1]
    return CANON.get(v, v).strip()


# ---- Data files ----
def load(path, default):
    return json.loads(path.read_text()) if path.exists() else default


def save(path, obj):
    path.write_text(json.dumps(obj, indent=1, ensure_ascii=False) + "\n")


def state():
    pool = {c["id"]: c for c in load(POOL, {"cves": []})["cves"]}
    return pool, load(BULLETS, {}), load(RUNS, {}), load(SKIPPED, {})


def used_ids(runs, except_run=None):
    return {i for n, r in runs.items() if n != str(except_run) for p in r["pairs"] if p for i in p}


def card(pool, bullets, cid):
    x, b = pool[cid], bullets[cid]
    return {k: x[k] for k in ("id", "score", "sev", "cwe", "pub", "kev")} | {
        "vendor": b.get("vendor") or x["vendor"],   # optional override for a better label
        "affects": b["affects"], "flaw": b["flaw"], "access": b["access"], "impact": b["impact"]}


def card_problems(c, vector):
    out = []
    if re.search(r"\b\d+\.\d+", c["affects"]):
        out.append(f"affects has a version number: {c['affects']}")
    for k in ("affects", "flaw", "access", "impact"):
        if re.search(r"\b(critical|severe|severity|cvss|base score)\b|\b\d+\.\d\s*/\s*10\b", c[k], re.I):
            out.append(f"{k} hints at the score: {c[k]}")
    return out + vector_problems(c, vector)


def has_card(bullets, cid):
    b = bullets.get(cid)
    return bool(b and all(b.get(k) for k in ("affects", "flaw", "access", "impact")))


def eligible(pool, bullets, runs, skipped, except_run=None):
    """Unused, carded, not skipped, and passing every card rule: CVEs that can go into a new run."""
    used = used_ids(runs, except_run)
    return [cid for cid in pool if cid not in used and cid not in skipped and has_card(bullets, cid)
            and not card_problems(card(pool, bullets, cid), pool[cid].get("vector", ""))]


def tenths(x):
    return round(x["score"] * 10)


def fits(level, a, b):
    _, lo, hi = LEVELS[level]
    return lo <= abs(tenths(a) - tenths(b)) <= hi


# ---- fetch: grow the standing pool ----
def cmd_fetch(a):
    kev = set()
    try:
        kev = {v["cveID"] for v in get(KEV)["vulnerabilities"]}
    except Exception as e:
        print(f"  KEV fetch failed ({e}); continuing without it", file=sys.stderr)
    pool, bullets, runs, skipped = state()
    used = used_ids(runs)
    for cid in pool:                                   # refresh KEV flags on CVEs already in the pool
        if cid in kev:
            pool[cid]["kev"] = True

    cands = []
    for item in fetch_nvd(a.days):
        c = item["cve"]
        if c["id"] in pool or c["id"] in skipped or c.get("vulnStatus") == "Rejected":
            continue
        m = c.get("metrics", {}).get("cvssMetricV31") or []
        if not m:
            continue
        m = next((x for x in m if x.get("type") == "Primary"), m[0])
        desc = re.sub(r"\s+", " ", next((d["value"] for d in c.get("descriptions", []) if d["lang"] == "en"), "")).strip()
        if not desc or "DISPUTED" in desc or WP_PLUGIN.search(desc):
            continue
        vendor = pick_vendor(desc)
        if not vendor:
            continue
        cwe = next((d["value"] for w in c.get("weaknesses", []) for d in w.get("description", [])
                    if d["value"].startswith("CWE-")), "")
        cands.append({"id": c["id"], "score": m["cvssData"]["baseScore"], "sev": m["cvssData"]["baseSeverity"],
                      "vendor": vendor, "cwe": cwe, "pub": c["published"][:10], "kev": c["id"] in kev,
                      "vector": m["cvssData"]["vectorString"],   # for writing/checking cards; never shown
                      "description": desc})

    # Balance on what's still available (unused, not skipped), counting CVEs still waiting for a card.
    avail = [x for cid, x in pool.items() if cid not in used and cid not in skipped]
    per_bucket, per_vendor = {}, {}
    for x in avail:
        b = min(int(x["score"]), 9)
        per_bucket[b] = per_bucket.get(b, 0) + 1
        per_vendor[x["vendor"]] = per_vendor.get(x["vendor"], 0) + 1
    rng = random.Random(a.seed)
    rng.shuffle(cands)
    cands.sort(key=lambda x: not x["kev"])            # exploited-in-the-wild first
    seen = {x["description"][:60] for x in pool.values()}
    added, today = [], datetime.now(timezone.utc).strftime("%Y-%m-%d")
    for x in cands:
        if len(added) >= a.max_new:
            break
        b = min(int(x["score"]), 9)
        if per_bucket.get(b, 0) >= AVAIL_PER_BUCKET or per_vendor.get(x["vendor"], 0) >= AVAIL_PER_VENDOR \
                or x["description"][:60] in seen:
            continue
        per_bucket[b] = per_bucket.get(b, 0) + 1
        per_vendor[x["vendor"]] = per_vendor.get(x["vendor"], 0) + 1
        seen.add(x["description"][:60])
        pool[x["id"]] = x | {"added": today}
        added.append(x["id"])
    save(POOL, {"updated": today, "cves": sorted(pool.values(), key=lambda x: x["id"])})
    print(f"Added {len(added)} CVEs ({sum(pool[i]['kev'] for i in added)} KEV) to {POOL.relative_to(ROOT)}; "
          f"the pool now holds {len(pool)}. Unused by score band: " + " ".join(f"{b}:{per_bucket.get(b,0)}" for b in range(10)))
    if added:
        print("Need a card in data/bullets.json (or a reason in data/skipped.json):\n  " + "\n  ".join(sorted(added)))


# ---- status ----
def cmd_status(a):
    pool, bullets, runs, skipped = state()
    used = used_ids(runs)
    need = sorted(c for c in pool if c not in used and c not in skipped and not has_card(bullets, c))
    el = eligible(pool, bullets, runs, skipped)
    bands = {}
    for c in el:
        b = min(int(pool[c]["score"]), 9)
        bands[b] = bands.get(b, 0) + 1
    cur = run_number(today_pt())
    print(f"Today is in run #{cur} (started {run_date(cur)}); next run #{cur+1} starts {run_date(cur+1)}.")
    print(f"Pool: {len(pool)} CVEs; {len(used)} used in runs; {len(skipped)} skipped; {len(el)} ready for new runs "
          f"(by band: " + " ".join(f"{b}:{bands.get(b,0)}" for b in range(10)) + ").")
    for n in sorted(runs, key=int):
        r = runs[n]
        print(f"  run #{n} {r['date']}: " + ("DRAFT, " + str(sum(1 for p in r['pairs'] if p)) + "/10 pairs" if r.get("draft") else "ready"))
    if need:
        print(f"{len(need)} pool CVEs need a card or a skip reason:\n  " + "\n  ".join(need))


# ---- plan / pick: build a run's 10 pairs ----
AV_RANK, PR_RANK = {"N": 3, "A": 2, "L": 1, "P": 0}, {"N": 2, "L": 1, "H": 0}
TOTAL_RE = re.compile(r"run (any )?code|run commands|execute code|take over|takeover|full control", re.I)


def vec(x):
    return dict(p.split(":") for p in x.get("vector", "").split("/")[1:])


def trap(pool, bullets, a, b):
    """How misleading a pair looks: points when the LOWER-scored card carries the scarier-looking signals,
    or when the two cards look alike. Only a shortlist aid; the final pick is a judgment call."""
    hi, lo = (a, b) if pool[a]["score"] > pool[b]["score"] else (b, a)
    H, L = pool[hi], pool[lo]
    vh, vl = vec(H), vec(L)
    pts, why = 0, []
    def add(n, s): nonlocal pts; pts += n; why.append(s)
    # KEV isn't a cue: the page shows the 🔥 flag only after a pick. On P2+ the Impact line starts hidden but
    # can be revealed once, so Impact cues still count.
    nh, nl = sum(vh.get(k) == "H" for k in "CIA"), sum(vl.get(k) == "H" for k in "CIA")
    if nl > nh: add(2, "lower one has more full-impact areas")
    if TOTAL_RE.search(bullets[lo]["impact"]) and not TOTAL_RE.search(bullets[hi]["impact"]): add(2, "lower one says run code/take over")
    if AV_RANK.get(vl.get("AV"), 0) > AV_RANK.get(vh.get("AV"), 0): add(2, "lower one is more remote")
    if PR_RANK.get(vl.get("PR"), 0) > PR_RANK.get(vh.get("PR"), 0): add(1, "lower one needs less access")
    if vl.get("UI") == "N" and vh.get("UI") == "R": add(1, "higher one needs a user action")
    if vh.get("AC") == "H" and vl.get("AC") == "L": add(1, "higher one is hard to exploit")
    if all(vh.get(k) == vl.get(k) for k in ("AV", "PR", "UI")): add(1, "same access profile")
    if (bullets[a].get("vendor") or pool[a]["vendor"]) == (bullets[b].get("vendor") or pool[b]["vendor"]): add(1, "same vendor")
    if H["cwe"] and H["cwe"] == L["cwe"]: add(1, "same weakness type")
    return pts, why


def sided(pair, seed):
    return list(pair) if random.Random(seed).random() < .5 else [pair[1], pair[0]]


def balance_sides(pool, run_no, pairs):
    """Once a run is complete, put the higher card on the left in 4-6 of its questions, at random positions,
    so neither side is a safe guess. Independent coin flips often give 8-2 splits over just 10 questions."""
    R = random.Random(f"triage-sides|{run_no}")
    left_hi = set(R.sample(range(len(pairs)), R.choice([4, 5, 6])))
    out = []
    for k, (a, b) in enumerate(pairs):
        hi, lo = (a, b) if pool[a]["score"] > pool[b]["score"] else (b, a)
        out.append([hi, lo] if k in left_hi else [lo, hi])
    return out


def cmd_plan(a):
    pool, bullets, runs, skipped = state()
    n = str(a.run)
    if n in runs and not runs[n].get("draft") and not a.replace:
        sys.exit(f"Run #{n} is already planned. Use --replace to plan it again.")
    runs.pop(n, None)
    el = eligible(pool, bullets, runs, skipped)
    if len(el) < 2 * len(PLAN):
        sys.exit(f"Only {len(el)} CVEs are ready; a run needs {2*len(PLAN)}. Fetch more and write cards first.")
    R = random.Random(f"triage|{n}")
    left = set(el)
    pairs, notes = [None] * len(PLAN), [None] * len(PLAN)
    for k in range(AUTO_QS):
        pair = None
        for a_id in R.sample(sorted(left), len(left)):
            ok = sorted(b for b in left if b != a_id and fits(PLAN[k], pool[a_id], pool[b]))
            if ok:
                pair = (a_id, R.choice(ok)); break
        if not pair:
            sys.exit(f"No pair fits question {k+1} ({LEVELS[PLAN[k]][0]}). Fetch more CVEs and write cards.")
        left -= set(pair)
        pairs[k] = sided(pair, f"{n}|{k}|{pair}")
        notes[k] = f"auto: gap {abs(tenths(pool[pair[0]]) - tenths(pool[pair[1]]))/10:.1f}"
    runs[n] = {"date": str(run_date(int(n))), "pairs": pairs, "notes": notes, "draft": True}
    save(RUNS, dict(sorted(runs.items(), key=lambda kv: int(kv[0]))))
    print(f"Drafted run #{n} ({run_date(int(n))}): questions 1-{AUTO_QS} picked by gap. "
          f"{len(left)} CVEs are left for questions {AUTO_QS+1}-{len(PLAN)}.\n")
    ids = sorted(left)
    for level in sorted(set(PLAN[AUTO_QS:]), reverse=False):
        qs = [k + 1 for k in range(AUTO_QS, len(PLAN)) if PLAN[k] == level]
        cand = []
        for i, x in enumerate(ids):
            for y in ids[i+1:]:
                if fits(level, pool[x], pool[y]):
                    cand.append((*trap(pool, bullets, x, y), x, y))
        cand.sort(key=lambda t: (-t[0], t[2], t[3]))
        print(f"=== {LEVELS[level][0]} (questions {', '.join(map(str, qs))}): {len(cand)} possible pairs; top {min(a.top, len(cand))} by trap score ===")
        for pts, why, x, y in cand[:a.top]:
            print(f"\n[{pts}] {x} vs {y}: " + "; ".join(why))
            for cid in (x, y):
                b, p = bullets[cid], pool[cid]
                print(f"   {cid} {p['score']} {'KEV ' if p['kev'] else ''}{b.get('vendor') or p['vendor']} | {b['affects']}\n"
                      f"     Flaw: {b['flaw']}\n     Access: {b['access']}\n     Impact: {b['impact']}")
        print()
    print(f"Choose each with: python3 tools/fetch_cves.py pick --run {n} --q <7-10> CVE-A CVE-B --why \"...\"")


def cmd_pick(a):
    pool, bullets, runs, skipped = state()
    n, k = str(a.run), a.q - 1
    if n not in runs:
        sys.exit(f"Run #{n} isn't drafted yet. Run `plan --run {n}` first.")
    if not 0 <= k < len(PLAN):
        sys.exit("--q must be 1-10.")
    x, y = a.ids
    r = runs[n]
    others = {i for j, p in enumerate(r["pairs"]) if p and j != k for i in p}
    el = set(eligible(pool, bullets, runs, skipped, except_run=n))
    for cid in (x, y):
        if cid not in el:
            sys.exit(f"{cid} can't be used: it's used in another run, skipped, missing a card or fails a card rule.")
        if cid in others:
            sys.exit(f"{cid} is already in run #{n}.")
    if x == y or not fits(PLAN[k], pool[x], pool[y]):
        _, lo, hi = LEVELS[PLAN[k]]
        sys.exit(f"Question {a.q} is {LEVELS[PLAN[k]][0]}: the score gap must be {lo/10:.1f}-{hi/10:.1f}.")
    r["pairs"][k] = sided((x, y), f"{n}|{k}|{x}|{y}")
    r["notes"][k] = a.why
    if all(r["pairs"]):
        r["pairs"] = balance_sides(pool, n, r["pairs"])
        r.pop("draft", None)
    save(RUNS, runs)
    print(f"Run #{n} question {a.q}: {x} vs {y}. " + ("Run complete." if all(r["pairs"]) else
          f"Still to pick: questions {', '.join(str(j+1) for j, p in enumerate(r['pairs']) if not p)}."))


# ---- build: write the current and next runs plus the practice archive into index.html ----
def cmd_build(a):
    pool, bullets, runs, skipped = state()
    problems, warnings = [], []
    for cid in pool:
        if has_card(bullets, cid):
            problems += [f"{cid} {p}" for p in card_problems(card(pool, bullets, cid), pool[cid].get("vector", ""))]
            long = [k for k in ("affects", "flaw", "access", "impact") if len(bullets[cid][k]) > 140]
            if long:
                warnings.append(f"{cid} runs over 140 chars in: {', '.join(long)}")
    seen = {}
    for n, r in runs.items():
        if r.get("draft"):
            warnings.append(f"run #{n} is still a draft and won't be published")
            continue
        if len(r["pairs"]) != len(PLAN):
            problems.append(f"run #{n} has {len(r['pairs'])} pairs, not {len(PLAN)}")
        for k, p in enumerate(r["pairs"]):
            for cid in p:
                if not has_card(bullets, cid) or cid not in pool:
                    problems.append(f"run #{n} uses {cid}, which has no card")
                elif cid in seen:
                    problems.append(f"{cid} is used twice: runs #{seen[cid]} and #{n}")
                seen[cid] = n
            if all(c in pool for c in p) and not fits(PLAN[k], pool[p[0]], pool[p[1]]) and not r.get("legacy"):
                problems.append(f"run #{n} question {k+1}: score gap doesn't fit {LEVELS[PLAN[k]][0]}")
    if problems:
        print("PROBLEMS (fix the data files and run build again; index.html was not changed):\n  " + "\n  ".join(problems))
        sys.exit(1)

    cur = run_number(today_pt())
    ready = {int(n): r for n, r in runs.items() if not r.get("draft")}
    live = {n: r for n, r in ready.items() if n >= cur}
    if cur not in ready:
        warnings.append(f"the current run #{cur} isn't planned: the page will offer practice runs only until it is")
    if cur + 1 not in ready:
        warnings.append(f"the next run #{cur+1} (starts {run_date(cur+1)}) isn't planned yet")
    archive = []
    for n in sorted((n for n in ready if n < cur), reverse=True):
        archive += [cid for p in ready[n]["pairs"] for cid in p]
    archive = archive[:ARCHIVE_MAX]
    ids = sorted(set(archive) | {cid for r in live.values() for p in r["pairs"] for cid in p})
    data = {"built": str(today_pt()),
            "runs": {str(n): {"date": r["date"], "pairs": r["pairs"]} for n, r in sorted(live.items())},
            "practice": archive, "cves": [card(pool, bullets, cid) for cid in ids]}
    block = "<!--CVE-DATA-->\n<script type=\"application/json\" id=\"cve-data\">" + \
            json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/") + \
            "</script>\n<!--/CVE-DATA-->"
    html, k = re.subn(r"<!--CVE-DATA-->.*?<!--/CVE-DATA-->", lambda _: block, INDEX.read_text(), flags=re.S)
    if k != 1:
        sys.exit("Couldn't find the CVE-DATA markers in index.html.")
    INDEX.write_text(html)
    print(f"Built runs {', '.join('#'+str(n) for n in sorted(live)) or '(none)'} and a practice archive of "
          f"{len(archive)} CVEs into index.html ({len(ids)} cards). Today is in run #{cur}.")
    for w in warnings:
        print("  note: " + w)




# ---- Card grammar: the Access and Impact bullets must say, in plain words, what the CVSS vector says ----
# Players never see the vector or score, but these phrases give them the facts the score is built from.
AV_LEAD = {"N": "Remote", "A": "Adjacent network", "L": "Local", "P": "Physical access"}
PR_PHRASE = {"N": "no login", "L": "low-privilege", "H": "high-privilege"}
READ = r"read|expos|leak|disclos|steal|learn|obtain|captur|view|see"          # word stems, so any form matches
WRITE = r"chang|modif|writ|delet|tamper|forg|plant|inject|creat|overwrit|corrupt|alter|replac|add|spoof|bypass|log in|act as|sign"
DOWN = r"crash|outage|offline|hang|slow|exhaust|disrupt|unavailable|take .* down|knock|stall|reload|deny|denial"
TOTAL = r"run (any )?code|run commands|execute code|take over|takeover|full control"
NONE_PHRASE = {"C": r"no data is read|nothing is read|nothing is exposed|no data exposure",
               "I": r"nothing is changed|no data is changed|no changes",
               "A": r"no outage|stays up|stays available"}


def vector_problems(card, vector):
    """Return the ways a card's Access/Impact wording disagrees with its CVSS v3.1 vector."""
    if not vector.startswith("CVSS:3"):
        return ["has no CVSS v3 vector to check against"]
    m = dict(p.split(":") for p in vector.split("/")[1:])
    acc, imp, out = card["access"], card["impact"], []
    low_acc, low_imp = acc.lower(), imp.lower()
    if not acc.startswith(AV_LEAD[m["AV"]]):
        out.append(f'access must start with "{AV_LEAD[m["AV"]]}" (attack vector {m["AV"]})')
    if PR_PHRASE[m["PR"]] not in low_acc:
        out.append(f'access must say "{PR_PHRASE[m["PR"]]}" (privileges {m["PR"]})')
    for k, phrase in PR_PHRASE.items():
        if k != m["PR"] and phrase in low_acc:
            out.append(f'access says "{phrase}" but privileges are {m["PR"]}')
    if m["UI"] == "R" and "a user must" not in low_acc:
        out.append('access must say "a user must ..." (user interaction required)')
    if m["UI"] == "N" and "no user action" not in low_acc:
        out.append('access must say "no user action" (no user interaction)')
    if (m["AC"] == "H") != ("hard to exploit" in low_acc):
        out.append('access must say "hard to exploit" only when attack complexity is high (AC ' + m["AC"] + ")")
    if (m["S"] == "C") != ("beyond" in low_imp):
        out.append('impact must say it reaches "beyond" the product only when scope changes (S ' + m["S"] + ")")
    total = re.search(TOTAL, low_imp)
    for k, words in (("C", READ), ("I", WRITE), ("A", DOWN)):
        if m[k] in ("H", "L") and not re.search(words, low_imp) and not (total and m[k] == "H"):
            out.append(f"impact must describe {k} impact ({m[k]})")
        if m[k] == "N" and not re.search(NONE_PHRASE[k], low_imp):
            out.append(f'impact must rule out {k} impact, e.g. "{NONE_PHRASE[k].split("|")[0]}"')
    if any(m[k] == "L" for k in "CIA") and not re.search(r"\b(some|limited|partial|subset|certain|small|minor|slice)\b", low_imp):
        out.append("impact must signal the limited part (some / limited / partial)")
    return out

def main():
    ap = argparse.ArgumentParser(description="Keep Triage's CVE pool and plan its runs (see the top of this file).")
    sub = ap.add_subparsers(dest="cmd", required=True)
    f = sub.add_parser("fetch", help="add recent CVEs from NVD to the standing pool")
    f.add_argument("--days", type=int, default=14); f.add_argument("--max-new", type=int, default=40)
    f.add_argument("--seed", type=int)
    sub.add_parser("status", help="pool, runs, and what still needs a card")
    p = sub.add_parser("plan", help="draft a run: questions 1-6 automatically, shortlists for 7-10")
    p.add_argument("--run", type=int, required=True); p.add_argument("--replace", action="store_true")
    p.add_argument("--top", type=int, default=12, help="candidates to show per level")
    k = sub.add_parser("pick", help="set one question's pair in a run")
    k.add_argument("--run", type=int, required=True); k.add_argument("--q", type=int, required=True)
    k.add_argument("ids", nargs=2); k.add_argument("--why", required=True)
    sub.add_parser("build", help="check everything and write index.html")
    a = ap.parse_args()
    {"fetch": cmd_fetch, "status": cmd_status, "plan": cmd_plan, "pick": cmd_pick, "build": cmd_build}[a.cmd](a)


if __name__ == "__main__":
    main()
