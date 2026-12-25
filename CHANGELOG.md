# Changelog

All notable changes to the CISO Series Triage repo are logged here.

## 2026-11-16
- Created Triage, a weekly CVSS higher-or-lower game for the Super Cyber Friday chat, as a single `index.html`.
- Uses 233 real CVEs published 2026-10-17 to 2026-11-16, pulled from NVD with CVSS v3.1 base scores. They're balanced across the score range, and the 9 on CISA's KEV list get a 🔥 badge.
- Difficulty ramps from P5 (gap 3.0+) to P0 (gap 0.1–0.2), one level per 3 correct calls.
- Everyone gets the same queue each week. It rotates Friday 12:00 AM Pacific, and run #1 is 2026-11-20. Unlimited practice runs after the official one.
- Spoiler-free "Copy result for chat" share: one emoji line per priority level, plus a rank (Alert Fatigue up to CVSS Whisperer).
- Added `tools/fetch_cves.py` to refresh the CVE pool from NVD and CISA KEV, plus this README and changelog. — Rich

## 2026-11-16 (2)
- Replaced the truncated NVD description on each card with three complete bullets: **Affects**, **Flaw** and **Impact**. Nothing on a card is cut off anymore; all 110 cards were checked at phone width.
- Bullets are written per CVE in `data/bullets.json` from NVD's full description. They never include the score or a severity word. Cards now also name the actual product (e.g. Pillow, Wagtail, Apache Kafka) instead of the language or a parent vendor.
- Trimmed the pool to 110 CVEs (6 per vendor, 14 per score band) so each gets a careful summary. Dropped 2 CVEs whose NVD entries had no usable detail.
- `fetch_cves.py` is now three steps: `fetch` writes `data/pool.json` with full descriptions, bullets go in `data/bullets.json`, and `build` merges them into `index.html`. — Rich

## 2026-11-16 (3)
- New mechanic: each round shows two CVEs with **both scores hidden**, and the player taps the one they think scores higher. Both scores are revealed, then a fresh pair comes up. This replaces higher-or-lower against a shown score, which made it unclear which CVE you were judging.
- Layout: the two cards are the answer buttons, side by side with a VS marker (stacked on phones). The separate Higher/Lower buttons are gone, so the cards take about 93% of the game width. The picked card is marked ✓ or ✗ after the reveal, and CVE IDs link to NVD once scored.
- Bullets rewritten for all 110 CVEs. **Affects** now names only the product (plus a component or configuration when it matters, never version numbers). A new **Access** bullet says what an attacker needs, and **Flaw** and **Impact** are fuller sentences. `fetch_cves.py build` now requires all four.
- Difficulty is tighter: every pair is chosen fresh for its level, so P0 pairs land at 0.1–0.2 consistently. Saved progress uses a new key, so test runs under the old mechanic don't carry over. — Rich

## 2026-11-16 (4)
- Set up the weekly CVE refresh as a Claude Code scheduled task: Fridays at 3:10 AM Eastern (12:10 AM Pacific, right after the rotation). It fetches from NVD, writes the bullets, builds, republishes the live game, logs here and pushes.
- `fetch_cves.py build` now refuses to build if an Affects bullet contains a version number or any bullet hints at the score (critical, severity, CVSS, etc.).
- Added `tools/make_artifact.py`, which writes the publishable copy to `.artifact/index.html` (git-ignored). — Rich

## 2026-11-16 (5)
- Weekly CVE refresh: the game now uses 106 CVEs published 2026-10-19 to 2026-11-16, pulled fresh from NVD. 9 are on CISA's KEV list.
- Wrote new Affects/Flaw/Access/Impact bullets for 84 CVEs and kept the existing bullets for 22 that stayed in the pool. Entries for CVEs no longer in the pool were dropped.
- Skipped 1 CVE with a description too thin to summarize: CVE-2026-76302 (Cisco software hardening release, no product or impact named). — Rich

## 2026-11-16 (6)
- Reviewed every card against NVD's CVSS vector. About a quarter didn't give a practitioner enough to reason toward the score: "not published" bullets, file bugs that read as network attacks, and missing attack difficulty, scope change, or which kind of harm.
- Rewrote all bullets so **Access** and **Impact** state, in plain words, what each CVE's CVSS vector says: how it's reached, login level, user interaction, whether it's hard to exploit, what can be read, changed or taken down (and what can't), and whether it reaches beyond the product. The score, vector and severity words are never shown.
- `fetch_cves.py fetch` now saves each CVE's vector in `data/pool.json` (for writing and checking only; it never enters the game).
- `fetch_cves.py build` now checks every card against its vector with fixed phrases and refuses to build on any mismatch. It also now checks before writing, so a failed build never touches `index.html`.
- Dropped 6 CVEs whose description contradicts NVD's scoring or is too thin: CVE-2026-113032 (Chrome address bar, described local / scored remote), CVE-2026-113061 (Chrome Remote Desktop, nothing in the description backs the full-compromise scoring), CVE-2026-123218 (IBM Aspera, described as an authorized user / scored no login), CVE-2026-125120 (Mongoose, "skews counts" / scored full compromise), CVE-2026-99030 (Linux kernel leak the description says receivers drop / scored high leak), CVE-2026-76302 (Cisco hardening note). The game now has 101 CVEs.
- Updated the weekly refresh task to write cards the same way. — Rich

## 2026-11-18
- Made the repo public and turned on GitHub Pages (`main`, root), so the game is playable at https://ciso-series.github.io/triage/ for outside testing.
- The share link now points at whichever page is being played: the GitHub Pages URL when played there, the claude.ai artifact everywhere else. — Rich

## 2026-11-18 (2)
- Game-over screen now promotes the next Super Cyber Friday: "If you enjoyed this game, you might also enjoy <event>, live on Super Cyber Friday, <date>, 1 PM ET", linked to its Crowdcast page. The event lives in the `scf-event` block in `index.html` and starts on Hacking Managed Services (2026-11-20).
- Added `tools/set_event.py` to set or clear that block (crowdcast.io links only). A scheduled task runs it every Friday at 3 PM ET from ClickUp's Super Cyber Friday list (Episode Title before the colon, plus Event Link), skipping no-show weeks.
- The promo hides itself after 3 PM ET on the event's day, so a missed update never promotes a past show. — Rich

## 2026-11-19
- Changed Triage from a streak game to a 10-question accuracy game. Every run is 10 pairs; a wrong pick shows both scores, marks the higher card and moves on with **Next question** instead of ending the run.
- Difficulty still climbs through the same gap bands: P5 for Q1–2, P4 for Q3–4, P3 for Q5–6, P2 for Q7–8, P1 for Q9, P0 for Q10 (`PLAN`). Checked over 2,000 simulated weeks: every pair lands in its band.
- New share: "🩺 SCF Triage #N · 7/10" plus one ✅/❌ per question in order, and the link. The results screen lists all 10 pairs with both scores, plus a rank out of 10.
- The top strip shows question number, correct so far, priority and a dot per question. Official progress saves per answer (`triage3:` key), so a reload resumes at the next question. — Rich

## 2026-11-20
- Weekly CVE refresh: pulled CVEs published 2026-10-21 to 2026-11-20 from NVD. The game now has 102 CVEs, 8 of them on CISA KEV, rebuilt into `index.html` and republished to the live link.
- Wrote new Affects/Flaw/Access/Impact cards for 86 CVEs from each description and CVSS vector, and kept the existing cards for 16 that stayed in the pool. Every card passed the build's vector check.
- Skipped 7 CVEs. Description too thin: CVE-2026-54859 (Preservation) and CVE-2026-62005 (Muzicon), one-line "PHP object injection" notes that don't say what the product is; CVE-2026-76300 (Cisco hardening release, no product or impact named). Description contradicts the scoring: CVE-2026-101031 (Apache Airflow example Dag, needs a user who can trigger the Dag / scored no login), CVE-2026-123218 (IBM Aspera Faspex, KEV, described as an authorized user / scored no login), CVE-2026-121906 (Adobe Connect path traversal, described as file read only / scored full compromise), CVE-2026-133193 (JetBrains Junie GitHub Action, described as code execution / scored limited impact). — Rich

## 2026-11-20 (2)
- Phone layout (screens 700px wide or less): the two cards now sit side by side so both are on screen at once, with smaller type, bullet labels above their text and "Tap to pick". The Question/Correct/Priority strip moves below the cards, the subtitle and the "Tap a card" line are hidden, and the header is one compact row. Measured across all 102 CVEs: the tallest pair ends about 565px down the page at 360–390px wide, so the cards, verdict and Next button fit a typical phone screen without scrolling.
- Layout only: this week's pairs and saved runs are unchanged. — Rich

## 2026-11-20 (3)
- Rewrote the How to Play card from review notes: it now says a higher CVSS score means a more severe vulnerability (more risk if exploited), asks players to tap the one they think is more severe, frames the final score as how many of the 10 more severe vulnerabilities they correctly picked (e.g. 7/10), and says the pairs get progressively harder, with closer scores, as the game advances.
- The results screen opens with "You picked the more severe vulnerability in N of 10 pairs." before the rank. Copy only; pairs, saved runs and the share are unchanged. — Rich

## 2026-11-20 (4)
- New "Share image" button on the results screen. It draws a 1080×1080 PNG score card in the game's style: the score out of 10, the rank, a ✓/✗ tile per question labeled P5→P0 (easier to harder), the next Super Cyber Friday (name, date, time and Crowdcast link, from the same `scf-event` block as the promo, or "Live every Friday, 1 PM ET · cisoseries.com" when none is set) and the public game link, ciso-series.github.io/triage (`PUBLIC_URL`).
- The image opens in a dialog with Share… (phones, using the system share sheet with the image plus a text version of the result, game link and event link), Copy image, and Download. Each button only shows where the browser supports it; pressing and holding the image also saves it on phones. On the claude.ai artifact, Download goes through the viewer's save prompt (the artifact now declares the `downloads` capability). — Rich

## 2026-11-20 (5)
- The share-image window now includes a caption with clickable links, since links inside an image can't be clicked: "I picked the more severe vulnerability in 7 of 10 CVE pairs on SCF Triage #N", the ✅/❌ row, "Play this week's Triage: https://ciso-series.github.io/triage/" and the next Super Cyber Friday with its Crowdcast link (or a general "every Friday at 1 PM ET" line with cisoseries.com when no event is set).
- Share… on phones sends the image and this caption together. A new Copy caption button copies it for pasting under the image on a computer. The caption is shown in the window, and the buttons stay pinned at the bottom on small screens. — Rich

## 2026-11-20 (6)
- Replaced the share-image window with a "Share your score card" section on the results screen: a preview of the score card plus LinkedIn, X, Bluesky and Facebook buttons, and "Download image".
- On a computer each button opens a new post with the text filled in and copies the image so it can be pasted in (Facebook takes only the game link). On a phone each button opens the share menu with the image and the text together, since that's the only way to hand an app an image. A "More…" button offers the share menu on computers that support it.
- Trimmed the post text to the result, "Play: <game link>" and "Next Super Cyber Friday: <name>, <date>: <Crowdcast link>". The "Copy result for chat" text stays short with no Super Cyber Friday line, and now always links the public GitHub Pages game (ciso-series.github.io/triage), since the claude.ai artifact link only opens for the organization. Removed `BASE`; `PUBLIC_URL` is the one share link. — Rich

## 2026-11-20 (7)
- Fixed social posts showing only links. Share links can't hand LinkedIn, X, Bluesky or Facebook an image, so every possible result now has its own page, `r/<pattern>` (1 = right, 0 = wrong, question 1 first), whose link preview is that result's 1200×630 score card (`img/<pattern>.png`: score, rank, a ✓/✗ tile per question P5→P0, the game link and "Live every Friday, 1 PM ET"). The page sends people straight on to the game.
- The social post's "Play:" link is now the result link, so the post shows the card as its preview (on X it goes last, since X previews the last link). Facebook shares the result link too. Dropped the clipboard image copy on computers.
- Added `tools/make_cards.py`, which builds all 1,024 cards and pages (about 14 MB), with IBM Plex fonts in `tools/fonts` (SIL Open Font License, licenses included). The game page itself now has preview tags and its own card, `img/game.png`. — Rich

## 2026-11-30
- Weekly CVE refresh, run late: Friday's scheduled run was interrupted after the NVD fetch, so the cards were written and published on Monday. Pulled CVEs published 2026-10-28 to 2026-11-26 from NVD (fetched 2026-11-27). The game now has 98 CVEs, 8 of them on CISA KEV, rebuilt into `index.html` and republished to the live link. Publishing mid-week changes this week's queue, so official runs played since Friday reset.
- Wrote new Affects/Flaw/Access/Impact cards for 83 CVEs from each description and CVSS vector, and kept the existing cards for 15 that stayed in the pool. Every card passed the build's vector check.
- Skipped 10 CVEs. Description too thin: CVE-2026-62002 (Meals & Wheels, a one-line "PHP object injection" note that doesn't say what the product is), CVE-2026-13594 (ManageEngine Log360, "an issue" allowing unauthorized access, no flaw named), CVE-2026-129337 and CVE-2026-13721 (Git over HTTP push permissions and Git Sync provisioning, product not named). Description contradicts the scoring: CVE-2026-123218 (IBM Aspera Faspex, KEV, described as an authorized user / scored no login), CVE-2026-116411 (Dell PowerStore SSRF, described as information disclosure / scored full compromise), CVE-2026-59263 (Apache OpenOffice, described as spoofed document content / scored as data exposure), CVE-2026-76024 (Chrome MediaStream, described as code execution / scored data exposure only), CVE-2026-124077 (Apache Commons Codec, described as identifier collisions / scored as data exposure), CVE-2026-135726 (FFmpeg RDT, described as a remote attack over RTSP / scored local). — Rich

## 2026-11-30 (2)
- Triage now has two runs a week: a new run starts every **Tuesday and Friday at 12:00 AM Pacific**. Runs #1 and #2 (Nov 20 and Nov 27) were weekly; run #3 is Tue Dec 1 and run #4 is Fri Dec 4. Labels say "Run #N" instead of "Week #N", and How to Play, the footer, the page description and the score image say so.
- Each run's 10 pairs are now picked ahead of time and stored in the new `data/runs.json`, instead of being drawn in the browser. That file is also the record of used CVEs: the build refuses any CVE that's in two runs. Runs #1 and #2 were rebuilt exactly as players saw them (same pairs, order and sides, same saved-run key), so runs in progress today carry over.
- The page carries the current run and the next one, so it switches at midnight on its own even when the refresh runs late. If a run is ever missing, the page offers practice runs and says the run isn't out yet. Practice runs now draw from past runs plus the current run (practice opens only after the official run is done), never from the next run.
- Longer pool: `fetch` now adds to a standing pool in `data/pool.json` instead of replacing it, balanced on unused CVEs (24 per score band, 12 per vendor, 40 new per fetch), and can reach back 120 days in 30-day windows. Rejected CVEs are kept in the new `data/skipped.json` with the reason, so they aren't judged again. Merged in the Nov 20 pool (93 already-carded CVEs) and fetched 120 days back, adding 47 CVEs from Aug 11 onward (15 on KEV). Wrote cards for 40 and skipped 7: CVE-2026-66384 (Docker cache path write, product not named) and CVE-2026-88772 (NetScaler "RCE or DoS", no flaw named) as too thin; CVE-2026-23793 (Exynos camera driver scored as a network attack), CVE-2023-37366 (Exynos modem bug triggered by a cellular message, scored local), CVE-2026-84905 (Eventin account creation described as privilege escalation, scored limited integrity only), CVE-2026-135717 and CVE-2026-135719 (FFmpeg bugs delivered over a network source, scored local) as contradicting the scoring. The pool now holds 248 CVEs: 80 used in runs #1–4, 23 skipped and 145 ready for future runs.
- Tougher late questions: questions 1–6 are still picked by score gap. For questions 7–10 (P2, P2, P1, P0), `fetch_cves.py plan` shortlists pairs whose cards look misleading (the lower-scored CVE is on KEV, says it runs code, is more remote or needs less access; or the two look alike), and each pair is chosen by judgment with `pick`, which records why. Once a run is complete, the higher card goes on the left in 4–6 questions at random positions; independent coin flips had put it on one side in 8 of 10.
- Run #3 (Tue Dec 1), questions 7–10: Chrome XML use-after-free (KEV) vs Splunk SOAR playbook hijack (SOAR: no user action, reaches beyond the product); Siemens Software Center DLL hijack (KEV) vs Oracle Java JGSS (Java: remote, no login); Ivanti Connect Secure root escalation (KEV) vs vCenter directory outage (vCenter: remote, no login); PHP use-after-free (KEV) vs Oracle Hyperion (Hyperion: PHP is hard to exploit).
- Run #4 (Fri Dec 4), questions 7–10: Outlook spoofing (KEV) vs Splunk SOAR debug token leak; GitPython hook planting vs Telepresence tunnel hijack (scope change, no user action); Dell PowerStore admin escalation vs GitLab Kubernetes Secrets read (scope change); Windows DHCP Server takeover vs Windows rasterization memory leak, a tenth apart (the takeover needs high privilege and is hard to exploit).
- New `fetch_cves.py` commands: `status`, `plan --run N`, `pick --run N --q Q CVE-A CVE-B --why "…"`. `build` checks every card and run, then writes the current and next runs and the practice archive. The scheduled refresh now runs Tuesdays and Fridays and plans the next run. — Rich

## 2026-11-30 (3)
- The 🔥 "Exploited in the wild" flag now appears only after the player picks, so being on CISA's KEV list can't be used as a hint.
- From P2 on (questions 7–10), each card's Impact line starts hidden. A "Reveal Impact for both cards" button under the cards shows both Impact lines at once, one time per question; the player can also pick without it. Both are shown once a pick is made. How to Play explains both changes.
- The run planner no longer counts KEV as a misleading cue for questions 7–10, since players can't see it before picking, and the refresh task now judges late pairs both with and without the Impact line. Runs #3 and #4 keep their pairs. — Rich

## 2026-11-30 (4)
- The Impact reveal on P2+ questions is now once per run instead of once per question. One click still shows both cards' Impact, on the question where it's used; on the other late questions the line says the run's reveal is used. The button reads "Reveal Impact for both cards (1 per run)", and How to Play says so.
- On an official run the reveal is saved with the picks, so a reload doesn't give it back. Each practice run gets its own reveal. The refresh task now plans questions 7–10 to be fair without Impact, since most of them will be played that way. — Rich

## 2026-12-01
- Twice-weekly CVE refresh (Tuesday). The NVD fetch (last 14 days) added 40 CVEs to the pool, which now holds 288: 80 used in runs #1–4, 29 skipped and 177 ready for future runs.
- Wrote cards for 34 of the new CVEs; every card passed the build's vector check. Among them: Oracle Hyperion, iStore, Access Manager and Financial Services; Dell PowerStore SDNAS TFTP; mod_perl (three crash bugs); VMware ESX VMkernel; Adobe Campaign Classic; Okta Privileged Access Gateway; AWS Private CA Connector for Kubernetes; Chrome PDFium and Picture-in-Picture; Splunk Enterprise, SOAR and App for Stream; pgjdbc; Pion DTLS; D-Link R32 and DI-8100; ALTCHA; Edwiser Bridge; Enfold; JSPWiki; Moodle; Serv-U; ImageMagick; FFmpeg; Dell SupportAssist OS Recovery; NVIDIA OpenShell.
- Skipped 6. Description too thin: CVE-2026-135746 (Samsung lwnode, a one-line off-by-one with no context on the product or how it's reached). Description contradicts the scoring: CVE-2026-105968 (Apache Camel Netty HTTP, caller must hold an authenticated role / scored no login), CVE-2026-111507 (Dell PowerStore, only stated impact is denial of service / scored full compromise), CVE-2026-130756 (pnpm's embedded Node.js, needs traffic interception with a recovered CA key / scored as an easy remote attack), CVE-2026-138346 (Y Soft SAFEQ PC Client, reading files with specific environment knowledge / scored easy with full integrity impact), CVE-2026-97330 (Team Members WordPress plugin, Contributor-level users / scored high privilege).
- No run planned this time: run #3 (Tue Dec 1) has started and run #4 (Fri Dec 4) was already planned on Nov 30, so questions 7–10 are unchanged. Run #5 (Tue Dec 8) will be planned by Friday's refresh.
- Rebuilt `index.html`, which now carries runs #3 and #4 (it had carried #2–#4), and republished the live link. — Rich

## 2026-12-04
- Twice-weekly CVE refresh (Friday). The NVD fetch (last 14 days) added 16 CVEs to the pool, which now holds 304: 100 used in runs #1–5, 33 skipped and 171 ready for future runs.
- Wrote cards for 12 of the new CVEs; every card passed the build's vector check: Apache Camel Google components (wrong-account client reuse), IBM AIX/VIOS heap overflow, Django admin pk enumeration, Drupal Simple OAuth forceful browsing, Spring Data Elasticsearch SpEL injection, ManageEngine ADManager Plus scope bypass, D-Link DIR-600L hedwig.cgi, ImageMagick pixel export overflow, filelock Windows oplock stall, Spring Boot Actuator locale sanitization, and two Apache JSPWiki bugs (page ACL bypass, CSRF).
- Skipped 4. Not a vulnerability: CVE-2026-104374 (informational note on a dormant SSA fork of GitHub's marketing site, scored 0.0). Description contradicts the scoring: CVE-2026-142608 (Mongoose BSON forgery that reads and changes documents / scored 0.0), CVE-2026-137855 (Zimbra sanitizer bypass by an email sender / scored 0.0 as a physical attack), CVE-2026-59405 (Spring Integration XMPP STARTTLS stripping by an on-path attacker with no account / scored high privilege, limited confidentiality only).
- Planned run #5 (Tue Dec 8). Questions 1–6 by score gap; questions 7–10 by judgment:
  - Q7 (P2): NVIDIA OpenShell path traversal vs Lightbox with PhotoSwipe stored XSS. The XSS is remote, no-login and says take over the site, but it's hard to exploit and needs a user to open the lightbox; the local traversal needs neither.
  - Q8 (P2): Oracle Hyperion Planning vs JetBrains TeamCity stored XSS. TeamCity promises full control of the server but needs a high-privilege account and a viewer; Hyperion is hard to exploit yet needs no login and no user action.
  - Q9 (P1): Windows Subsystem for Linux use-after-free vs Oracle Access Manager SAML. WSL takes over the whole system but is local; Access Manager needs high privilege, a user action and is hard to exploit, but being remote edges it ahead.
  - Q10 (P0): F5 BIG-IP token lifetime vs soapbar signature forgery, a tenth apart. F5 keeps full control of the management plane but is hard to exploit and needs an already-obtained token; soapbar is easy, remote and no-login.
- Rebuilt `index.html`, which now carries runs #4 and #5, and republished the live link. — Rich

## 2026-12-08
- Twice-weekly CVE refresh (Tuesday). The NVD fetch (last 14 days) added 20 CVEs to the pool, which now holds 324: 120 used in runs #1–6, 38 skipped and 166 ready for future runs.
- Wrote cards for 15 of the new CVEs; every card passed the build's vector check: Internet Download Manager Mark-of-the-Web bypass, NVIDIA Triton uncaught exception, Print Invoice & Delivery Notes for WooCommerce, Mori Chatbot site-wide CSRF, IBM Langflow SSRF, Apache TinkerPop gremlin-server deserialization, libxml2 reader double free, FFmpeg decoder buffer leak, HPE Networking Central On-Premises path traversal, undici retry crash, ImageMagick ASHLAR use-after-free, Crawl4AI shared browser contexts, Spring Cloud Gateway private-response caching, IBM InfoSphere cleartext credentials and Participants Database token oracle.
- Skipped 5. Description too thin: CVE-2026-136679 (Samsung Walrus, a one-line NULL pointer note that doesn't say what the product is). Description contradicts the scoring: CVE-2026-104640 (Gutenberg Block Editor Toolkit SSRF by Contributor-level users / scored high privilege), CVE-2026-124049 (WhatsUp Gold, unauthenticated remote code execution / scored low privilege with user action), CVE-2026-124055 (WhatsUp Gold web API authorization flaw / scored adjacent network with user action and a full outage), CVE-2026-90638 (Apache OpenOffice PDF export font bug, a desktop file-processing flaw / scored remote with no user action).
- Planned run #6 (Fri Dec 11). Questions 1–6 by score gap; questions 7–10 by judgment:
  - Q7 (P2): Fortinet FortiMail format string vs Splunk SOAR stored XSS. FortiMail needs no login and sounds like code execution but is hard to exploit; SOAR needs a login and a viewer yet is easy and reaches beyond the note.
  - Q8 (P2): Dell PowerStore cryptographic service underflow vs MySQL optimizer. MySQL promises a full takeover but needs a high-privilege database account; PowerStore only needs a low-privilege one.
  - Q9 (P1): Mori Chatbot CSRF vs Adobe Campaign Classic SQL injection. Mori needs no login and ends in site takeover but needs a signed-in admin to open a page; Campaign needs a login yet no user action and reaches beyond the app.
  - Q10 (P0): Oracle Agile PLM vs ImageMagick encoder code injection, two tenths apart. Agile PLM is remote, no-login and easy; the ImageMagick bug is local, hard and needs a user to run the conversion, but planting code in the output gives it full impact.
- Rebuilt `index.html`, which now carries runs #5 and #6, and republished the live link. — Rich

## 2026-12-11
- Twice-weekly CVE refresh (Friday). The NVD fetch failed: two attempts stalled partway through the download (the second after 4,000 of 12,028 results) and were stopped, so no CVEs were added. The pool still holds 324: 140 used in runs #1–7, 38 skipped and 146 ready for future runs.
- No new cards and no skips, since nothing new came in.
- Planned run #7 (Tue Dec 15). Questions 1–6 by score gap; questions 7–10 by judgment:
  - Q7 (P2): VMware Avi Load Balancer directory traversal vs FFmpeg Dolby Vision divide-by-zero. Avi is remote and can change files; FFmpeg is local, hard and needs a user to process a video, but it needs no login where Avi needs a high-privilege account.
  - Q8 (P2): IBM Langflow SSRF vs libxml2 DTD-validation use-after-free. The SSRF sounds like the bigger server-side bug but needs a login and only maps the network; libxml2 needs no login and both leaks memory and crashes.
  - Q9 (P1): Windows Kernel use-after-free vs Oracle Hyperion Financial Close Management. The famous kernel takeover is local and hard to exploit; Hyperion is remote and easy for any signed-in user, which outweighs the kernel's scope change.
  - Q10 (P0): Pion DTLS session-resumption auth bypass vs NVIDIA Triton uncaught exception, a tenth apart. Pion reads and changes connection data but is hard to exploit; Triton's easy remote, no-login outage scores just higher.
- Rebuilt `index.html`, which now carries runs #6 and #7, and republished the live link. — Rich

## 2026-12-15
- Twice-weekly CVE refresh (Tuesday). The NVD fetch failed again: the download stalled after 8,000 of 11,300 results and was stopped after about 30 minutes, so no CVEs were added. The pool still holds 324: 160 used in runs #1–8, 38 skipped and 126 ready for future runs.
- No new cards and no skips, since nothing new came in.
- Planned run #8 (Fri Dec 18). Questions 1–6 by score gap; questions 7–10 by judgment:
  - Q7 (P2): Moodle user-list filters vs FFmpeg GEM decoder memory leak. Moodle is remote and sounds like the bigger data leak, but it needs a high-privilege manager account; FFmpeg is local and needs a user to open a file, yet needs no login.
  - Q8 (P2): Django cache-key collision vs Dell Alienware Command Center spoofing. Django is remote with no login but hard to exploit, needs a victim's request and only leaks some cached data; the local Alienware bug needs a login and a user action yet both changes data and disrupts the app.
  - Q9 (P1): Splunk RapidDiag default key vs Dell Secure Connect Gateway hard-coded credentials. Splunk is remote with no login, which usually wins, but only reads diagnostic data; Dell is local and needs a login, yet hard-coded credentials hand over full control.
  - Q10 (P0): IBM Langflow missing authorization vs Zimbra SNMP command injection (KEV), a tenth apart. Both run code remotely; Langflow is easy but needs a signed-in user, while Zimbra is hard to exploit and only on SNMP setups but needs no login and reaches beyond the mail server.
- Rebuilt `index.html`, which now carries runs #7 and #8, and republished the live link. — Rich

## 2026-12-18
- Twice-weekly CVE refresh (Friday). The NVD fetch failed for the third run in a row: the download stalled after 8,000 of 11,586 results and was stopped after about 20 minutes, so no CVEs were added. The pool still holds 324: 180 used in runs #1–9, 38 skipped and 106 ready for future runs.
- No new cards and no skips, since nothing new came in.
- Planned run #9 (Tue Dec 22). Questions 1–6 by score gap; questions 7–10 by judgment:
  - Q7 (P2): Windows XWizard heap overflow vs Oracle AutoVue. AutoVue is remote, no-login and promises a full takeover, but it's hard to exploit; the local XWizard bug needs a login, yet it's easy and reaches beyond the component to the whole system.
  - Q8 (P2): Windows Projected File System race vs Adobe Experience Manager DOM XSS. The Windows bug sounds weightier but is local and hard to exploit; the AEM XSS needs a login and a victim's click, yet is remote, easy and reaches beyond AEM.
  - Q9 (P1): Apache Roller weblog search vs libxml2 closed-reader double free. Roller is remote, no-login and easy, while libxml2 is local, hard and needs a user to process XML; but the double free threatens memory and uptime, where Roller only leaks commenter emails.
  - Q10 (P0): NVIDIA OpenShell shared SSH secret vs Drupal Simple OAuth forceful browsing, a tenth apart. Near-identical cards: both remote, both need a high-privilege account, both read, change and disrupt; OpenShell edges it because the Drupal bug is hard to exploit.
- Rebuilt `index.html`, which now carries runs #8 and #9, and republished the live link. — Rich

## 2026-12-22
- Twice-weekly CVE refresh (Tuesday). The NVD fetch (last 14 days) worked this time, though it took over an hour. It added 40 CVEs to the pool, which now holds 364: 200 used in runs #1–10, 39 skipped and 125 ready for future runs.
- Wrote cards for 39 of the new CVEs; every card passed the build's vector check.
- Skipped 1. Description contradicts the scoring: CVE-2026-131530 (Cisco Secure Email Gateway anti-spam engine, unauthenticated root command execution / scored as only limited confidentiality and integrity impact).
- Planned run #10 (Fri Dec 25). Questions 1–6 by score gap; questions 7–10 by judgment:
  - Q7 (P2): Windows Remote Desktop use-after-free vs Oracle Universal Work Queue. Remote Desktop promises code execution with no login but is hard to exploit and needs a user action; the easy Oracle data flaw that only needs a low-privilege login scores higher.
  - Q8 (P2): Oracle Hyperion Financial Management vs FFmpeg 360-degree video filter. FFmpeg needs no login and can run code but is local, hard and user-driven; the remote, easy Hyperion flaw for any signed-in user scores higher.
  - Q9 (P1): Apache Camel Google components vs Windows Human Interface Devices. The full Windows takeover needs physical access and is hard; the quieter Camel account mix-up is remote and reads and changes data, so it edges ahead.
  - Q10 (P0): AWS Private CA issuer vs FFmpeg logo removal filter, a tenth apart. Both are hard to exploit; AWS is remote with a scope change but partial impact, FFmpeg is local and user-driven with full impact.
- Rebuilt `index.html`, which now carries runs #9 and #10, and republished the live link. — Rich

## 2026-12-25
- Twice-weekly CVE refresh (Friday). The NVD fetch (last 14 days) worked and added 40 CVEs to the pool, which now holds 404: 220 used in runs #1–11, 46 skipped and 138 ready for future runs.
- Wrote cards for 33 of the new CVEs; three were reworded after the build's vector check rejected them.
- Skipped 7, all because the description contradicts the scoring:
  - CVE-2026-102614 (Tcpreplay): stated result is a process crash, scored as full compromise.
  - CVE-2026-118851 (Dell Inventory Collector): unauthenticated local attacker, scored as needing a login.
  - CVE-2026-143895 (Dell Secure Connect Gateway): leads to denial of service, scored with no outage.
  - CVE-2026-147004 (Sizor size chart plugin): Contributor-level users can attack, scored as high privilege.
  - CVE-2026-149556 (VMware SVGA device): needs administrator rights on a VM, scored as needing no privileges.
  - CVE-2026-154751 (FFmpeg RTP/JPEG): attacker controls a network stream, scored as local.
  - CVE-2026-81471 (Dell iDRAC Service Module): described as denial of service only, scored with high integrity impact too.
- Planned run #11 (Tue Dec 29). Questions 1–6 by score gap; questions 7–10 by judgment:
  - Q7 (P2): Hotel Booking Lite WordPress theme vs Cluster API Provider Azure. Both are remote low-privilege bugs and the theme promises full takeover; the Kubernetes one scores higher because a tenant's reach extends beyond their own namespace.
  - Q8 (P2): Oracle BPM Suite vs HPE iLO 7. Control of a server management controller sounds bigger but needs an admin account; the Oracle bug needs no login, only a user action.
  - Q9 (P1): IBM ContextForge MCP Gateway vs Vim PowerShell plugin. Running commands sounds worse than cross-team agent tampering, but Vim is local and needs a user while the gateway bug is remote.
  - Q10 (P0): JetHost Total Care plugin vs Apache Traffic Server certificate check, two tenths apart. Network-wide PHP execution needs an administrator; the certificate flaw needs no login but is hard to exploit.
- Rebuilt `index.html`, which now carries runs #10 and #11, and republished the live link. — Rich
