# Triage

A twice-weekly higher-or-lower game for the Super Cyber Friday (SCF) live chat, played with real, recent CVEs that are never reused from one run to the next. Players see two CVEs with both CVSS scores hidden and tap the one they think scores higher. Both scores are revealed, right or wrong, then the next pair comes up. Every run is 10 pairs, getting harder as it goes, and the result is how many the player got right. They paste a spoiler-free result into the chat.

Live version: https://claude.ai/artifact/5uQCPWFWQWrd8q6gsmpaHF

## How it works

- **One file.** The game is `index.html`. The CVE data for the current run, the next run and a practice archive sits in a JSON block between the `<!--CVE-DATA-->` markers. No server.
- **Two runs a week.** A new run starts at **12:00 AM Pacific every Tuesday and Friday**. Everyone gets the same 10 pairs, in the same order. Runs #1 (Fri 2026-11-20) and #2 (Fri 11-27) were weekly; run #3 is Tue 2026-12-01, and the numbering goes up by one at every Tuesday and Friday after that. Before run #1 the page serves practice runs. A player's first try at a run is the official one; after finishing it they can play unlimited practice runs.
- **Pairs are picked ahead of time.** Each run's pairs are chosen with `tools/fetch_cves.py plan` and stored in `data/runs.json`. The page carries the current run and the next one, so it switches at midnight on its own even if the refresh runs late. If a run is ever missing, the page offers practice runs only and says the run isn't out yet.
- **No repeats.** `data/runs.json` is also the record of used CVEs: a CVE that has been in any run is never put in another. Practice runs draw only from past runs and the current run, never the next one.
- **Accuracy, not a streak.** A wrong pick doesn't end the run: both scores are shown, the higher card is marked, and the player taps **Next question**. Every run is all 10.
- **Difficulty.** The priority rises and the score gap between the two cards narrows as the run goes:

  | Priority | Questions | Score gap |
  |---|---|---|
  | P5 | 1–2 | 3.0+ |
  | P4 | 3–4 | 2.0–2.9 |
  | P3 | 5–6 | 1.2–1.9 |
  | P2 | 7–8 | 0.6–1.1 |
  | P1 | 9 | 0.3–0.5 |
  | P0 | 10 | 0.1–0.2 |

  Ties never come up. When a run's 10 pairs are complete, the higher card is put on the left in 4–6 of them, at random positions, so neither side is a safe guess. Questions 1–6 are picked by score gap alone. Questions 7–10 (P2, P1, P0) are also picked by judgment: from the pairs whose gap fits, the planner shortlists the ones whose cards are most misleading (for example, the lower-scored CVE sounds like code execution, is more remote or needs less access; or the two cards look alike), and a person or Claude chooses the toughest honest pair and records why in `data/runs.json`.
- **What's shown before a pick.** The 🔥 Known Exploited flag appears only after the player picks, so it can't be used as a hint. From P2 on (questions 7–10) the Impact line starts hidden; the player gets one reveal per run, which shows both cards' Impact on the question where it's used. It's saved with an official run, so a reload doesn't give it back.
- **Sharing.** "Copy result for chat" gives the score out of 10, one ✅/❌ per question in order (so position shows difficulty) and the game link. It never names the CVEs. The results screen also lists each pair with both scores and a rank.
- **Social sharing.** The results screen previews the score card with LinkedIn, X, Bluesky and Facebook buttons, plus "Download image". Networks can't receive an image from a share link, but they all show a link's preview image, so every possible result has its own page, `r/<pattern>` (e.g. `r/1011011011`, 1 = right), whose preview is that result's card in `img/<pattern>.png`. On a computer each button opens a new post with the score, that result link and the next Super Cyber Friday link filled in; the post then shows the card as the link preview. On a phone each button opens the share menu with the image and the text together. The pages and cards are built by `python3 tools/make_cards.py` (1,024 results, IBM Plex fonts in `tools/fonts`, OFL); rebuild them only if the card design, ranks or difficulty plan change.
- **Saved locally.** Official-run answers live in the player's browser (`localStorage`), so a reload mid-run picks up at the next question.

## The cards

Each CVE card shows four one-sentence bullets, so nothing is ever cut off:

- **Affects:** the product, plus a component or configuration only when it matters (e.g. "only on 32-bit systems"). No version numbers.
- **Flaw:** the nature of the vulnerability, from NVD's description.
- **Access:** what an attacker needs, written from the CVE's CVSS vector.
- **Impact:** what a successful attacker can do, also written from the vector.

The goal is that a reasonably informed security practitioner can reason toward the score from the card. So Access and Impact always state, in plain words, the facts the CVSS score is built from. Players never see the score, the vector or a severity word. `fetch_cves.py build` enforces this with fixed phrases and refuses to build any card that disagrees with its vector:

| Vector | Card must say |
|---|---|
| Attack vector N / A / L / P | Access starts "Remote" / "Adjacent network" / "Local" / "Physical access" |
| Privileges N / L / H | "no login" / "low-privilege" / "high-privilege" |
| User interaction R / N | "a user must …" / "no user action" |
| Attack complexity H | "hard to exploit" (and only then) |
| Scope changed | Impact says it reaches "beyond" the product (and only then) |
| C / I / A scored H or L | Impact describes the read / change / outage. "run code" or "take over" covers any that are H |
| C / I / A scored N | Impact rules it out: "No data is read" / "Nothing is changed" / "No outage" |
| Any L | Impact uses a limiting word: some, limited, partial |

CVEs are left out when the description is too thin to name the product or flaw, or when it contradicts the scoring (e.g. described as a local attack but scored as remote), since no honest card could match the score.

## The pool and the runs

The data lives in four files under `data/`:

| File | What it holds |
|---|---|
| `pool.json` | The standing pool: every candidate CVE with its NVD description and CVSS vector. It grows with each fetch and isn't replaced, so runs can use CVEs from the last few months, not just the last few weeks. |
| `bullets.json` | The card for each pool CVE (vendor, Affects, Flaw, Access, Impact). |
| `skipped.json` | CVEs judged unusable, with the reason (too thin, or the description contradicts the scoring), so they aren't judged again. |
| `runs.json` | Each run's date, its 10 pairs (left card first) and a note per pair saying why it was chosen. Any CVE here counts as used. |

Steps, run from the repo root:

```bash
python3 tools/fetch_cves.py fetch --days 14
```

1. **Fetch.** Pulls CVEs published in the last N days from the [NVD API](https://nvd.nist.gov/developers/vulnerabilities), flags any on [CISA's KEV list](https://www.cisa.gov/known-exploited-vulnerabilities-catalog) and adds the best new ones to `pool.json`. It keeps CVEs with a CVSS v3.1 base score whose description opens with a recognizable vendor or product (the `VENDORS` list). It balances on the CVEs still unused: at most 24 per 1-point score band and 12 per vendor, and at most `--max-new` (40) per fetch. Use `--days 120` to reach further back. It takes a few minutes because NVD rate-limits requests without an API key. If NVD is down, skip this step: the pool usually holds enough for several runs.
2. **Write cards** in `bullets.json` for each new pool CVE, following the card rules above, or record it in `skipped.json` with a reason. `python3 tools/fetch_cves.py status` lists what still needs one, how many CVEs are ready per score band, and which runs are planned.
3. **Plan the next run:** `python3 tools/fetch_cves.py plan --run N`. It drafts questions 1–6 by score gap and prints shortlists for questions 7–10 with each candidate's cards and why it looks misleading. Choose each one:

   ```bash
   python3 tools/fetch_cves.py pick --run N --q 9 CVE-A CVE-B --why "Both are remote, no-login bugs; the lower one is on KEV and says take over"
   ```

   A pick must fit the question's score gap and use CVEs that are unused, carded and not skipped. `pick` also works on questions 1–6 to swap one out.
4. **Build:** `python3 tools/fetch_cves.py build`. It checks every card against its vector, checks that no CVE is in two runs and every pair fits its level, then writes the current run, the next run and the practice archive into `index.html`. On any problem it refuses to build and leaves `index.html` untouched. It notes when the next run isn't planned yet.
5. **Publish:** `python3 tools/make_artifact.py` writes the publishable copy to `.artifact/index.html` (git-ignored), which is then republished to the live link. Pushing to `main` updates the GitHub Pages copy.

### Automatic refresh

A Claude Code scheduled task, **Triage CVE refresh** (`triage-weekly-cve-refresh`), runs on Rich's Mac every **Tuesday and Friday at 3:10 AM Eastern** (12:10 AM Pacific, just after a run starts). It fetches, writes cards for the new CVEs, plans the *next* run (choosing questions 7–10 by judgment), builds, republishes the live link, logs the change here and pushes to GitHub. It runs while the Claude desktop app is open; if the app is closed at that time, it runs the next time the app opens. Because the page already holds the next run, a late or failed refresh doesn't hold up a run. A failed NVD fetch isn't fatal either: the task plans from the pool it has.

A run's pairs must not change once it has started, or players would get different pairs. So the task only plans runs that haven't started yet, and never replans the current one.

After refreshing, republish the artifact to the same URL. The artifact copy is `index.html` with the `<!doctype>`, `<html>`, `<head>`/`<body>` wrapper and the charset/viewport tags removed.

## Common edits

| To change | Edit in `index.html` |
|---|---|
| Difficulty curve | `LEVELS` (gap in tenths of a point) and `PLAN` (level for each question; its length is the number of questions), in both `index.html` and `tools/fetch_cves.py` |
| Rank titles | `RANKS` (minimum correct, title) |
| Rotation days, time zone, run #1 | `runNumber()`, `ROTATE_TZ`, `FIRST_RUN`, `TWICE_FROM` (and `run_number()` / `run_date()` in `tools/fetch_cves.py`, which must match) |
| Link included in every share and on the image | `PUBLIC_URL` |

## Next-event promo

When a game ends, the page promotes the next Super Cyber Friday with a link to its Crowdcast page. The event is stored in the `scf-event` block of `index.html`; update it with `python3 tools/set_event.py --name "Hacking ..." --url https://www.crowdcast.io/c/... --date YYYY-MM-DD` (or `--clear`). A local Claude scheduled task (`scf-games-event-promo`) does this every Friday at 3 PM ET from ClickUp, then republishes the artifact and pushes. The promo hides itself after 3 PM ET on the show day.
