# SUBMIT-PACKET — DraftDesk → Cloud9 x JetBrains: Sky's The Limit 2026

**Deadline: January 12, 2027, 11:00 AM PT. Internal buffer: submit by January 9, 2027.**
Category: **2 (LoL) — Macro Scouting & Draft Management System**, featured blueprint: Modular Draft Organizer (Fearless Draft).
Requirements source: `REQUIREMENTS.md` in this directory (extracted from the official Devpost rules/overview, 2026-11-18).

Everything below is paste-ready except fields marked `<LIKE_THIS>`, which the submission pass fills with real URLs/values, and one paragraph marked **[JETBRAINS — INSERT AFTER THE IDE STEP]** that must only be pasted once that step has genuinely been done.

---

## A. Submission-day checklist (in order — do not reorder)

1. **Register** on https://cloud9.devpost.com/ (Join Hackathon; Devpost account sign-in/creation happens in this step). Registration triggers the free JetBrains All Products Pack + AI Ultimate codes (email, within ~5 business days — register early enough that the codes have arrived before step 2).
2. **JetBrains evidence step (the honest gate).** Using the trial codes, open this project in a JetBrains IDE (PyCharm or WebStorm) or JetBrains Air / Junie. Run the full test suite inside it. Commit the resulting `.idea/` (or `.junie/` / `.air/`) folder to the repository. Then — and only then — complete the **[JETBRAINS]** paragraph in section C and the marked section of `AI_SHOWCASE.md`, describing exactly what was done.
3. **Publish the repository** (GitHub, GitLab, or Bitbucket) from this directory: all source, `web/`, `data/`, `tests/`, MIT `LICENSE` at root (verify it shows in the repo's About section), README run instructions, and the JetBrains evidence folder from step 2.
4. **Host the demo:** publish `web/index.html` (e.g. GitHub Pages from the repo) so judges get a working-demo link; verify it loads and a full draft can be played.
5. **Record the demo video** from the script in section E (screen recording only, nobody on camera, < 3:00), upload to YouTube as **public**, and confirm it plays while logged out.
6. **Capture gallery screenshots:** (1) board mid-draft in game 1, (2) game 2 with the Fearless-excluded panel populated and a locked champion visible, (3) the prep sheet panel, (4) terminal showing the CLI demo prep sheet with ban/pick shortlists, (5) test suite ALL PASS output.
7. **Submit on Devpost** using the field text in section D. Select Category 2. Paste the methodology write-up (section D.8) and the bonus link (D.9, the repo's `AI_SHOWCASE.md` URL).
8. **Verify** the submission shows as submitted (not draft) on the hackathon page, open every link from a logged-out browser, and log the confirmation + submission URL in `~/workspace/bounty-hunts/HUNT-LOG.md` and `BUILD-LOG.md` here.

---

## B. Project name and tagline

- **Project name:** DraftDesk
- **Tagline (elevator pitch):** The Fearless Draft board that can't break the rules — full series draft management, automatic Fearless exclusions, scouting-driven ban/pick shortlists, and a one-click prep sheet for LoL coaching staffs.

## C. Project story (Devpost story sections)

### Inspiration

Fearless Draft changed what a League of Legends coaching staff has to track. A champion picked in game 1 is gone for the whole series — by a game 5, fifty champions are unavailable before the first ban. Staffs still run this out of spreadsheets: a grid of names, updated by hand, one tired analyst away from prepping a champion who was locked two games ago. We built the tool we wished that spreadsheet was: a draft board that knows the rules cold, so the staff can spend prep time on strategy instead of bookkeeping.

### What it does

DraftDesk is a modular draft organizer and prep system for best-of series played under Fearless Draft rules:

- **Regulation drafts, enforced by the tool.** The full 20-step order (Ban Phase 1, Pick Phase 1, Ban Phase 2, Pick Phase 2) with the acting side shown at every step. Duplicate picks/bans within a game are impossible.
- **Hard Fearless, automatic.** The moment a champion is picked, it locks for both teams for the rest of the series. Locked champions are greyed out with a lock marker on the board, listed in a running Fearless-excluded panel, and rejected with a plain-language error if anyone tries to draft one. Bans never carry over, exactly as the format requires.
- **Series management.** Team names, best-of-1/3/5, per-game winners, live series score, a "series decided" state that stops further games, undo for mis-clicks, and JSON export/import so a prepared series can be saved, shared with the rest of the staff, and reloaded on another machine.
- **A scouting layer, not just a board.** Coaching staffs record each team's comfort picks (games played and wins, from scouted matches). DraftDesk turns those profiles into deterministic, explainable shortlists for the next game — the opponent's comfort picks that are still open are your ban shortlist; your own are your pick priorities — and every suggestion carries its evidence ("7 scouted games, 5W–2L"), never a black-box score.
- **The one-click prep sheet.** Series score, every game's bans and picks, the Fearless-excluded list for the next game, the champion pool remaining by role, and both teams' ban/pick priorities — the page a head coach actually reads before walking on stage.

DraftDesk ships in two forms over one rules engine: a single-file web board (no server, no account — open it and draft) and a Python CLI for staff who live in a terminal, both covered by an automated test suite.

### How we built it

The rules engine came first and the interfaces second. `src/draft.py` is a dependency-free Python implementation of the draft: the ORDER table for the 20 steps, per-game state, and the series object that accumulates Fearless exclusions, winners, and score. It was test-locked before any UI existed (`tests/test_flow.py` asserts the order, the exclusion rule, and duplicate/unknown rejection). Around it we built a roster data layer (`src/roster.py`, validated JSON schema, role and remaining-pool queries), the scouting layer (`src/scouting.py`, comfort profiles, suggestion ranking, prep-sheet rendering), a CLI (`src/cli.py`, scripted demo + interactive REPL), and the web board (`web/index.html`), whose JavaScript implements the same ORDER table and exclusion rule and whose champion data is injected from the same `data/roster.json` the Python side loads — the two front ends cannot drift apart on data. Every module landed with its own test file; the scouting tests include an end-to-end run of the CLI demo as a subprocess, the same command a judge can run.

Two deliberate choices are worth naming. First, suggestions are deterministic and evidence-carrying rather than ML-driven: a coach must be able to defend a ban in the booth, so "their most-played comfort pick, 5W–2L" beats a confidence score. Second, the shipped roster uses 40 original champion names and archetypes — the hackathon's Riot IP rules require original names and assets — while the engine itself works purely on champion IDs, so a staff can drop in any roster they're entitled to use (for example a GRID or Data Dragon export) in the same schema.

**[JETBRAINS — INSERT AFTER THE IDE STEP, replacing this bracket with one truthful paragraph: which JetBrains tool was used (IDE / Air / Junie), what was done with it on this project (e.g. project opened and test suite run in PyCharm, specific refactors or inspections used), and where the committed `.idea` / `.junie` / `.air` evidence folder sits in the repo. Do not paste any JetBrains claim that the step did not actually perform.]**

### Challenges we ran into

The subtle bug class in Fearless software is state leakage between games: a champion banned in game 1 must be fully available in game 2, while a champion *picked* in game 1 must be untouchable — and the current game's own picks must not trip the series exclusion check while the draft is still running. We solved it by keeping three distinct sets (used this game, picked this game, picked in earlier games) and having the series object — never the caller — compute the exclusion set for each action. Our own test suite caught the mirror-image mistake in a test assumption (a champion we expected on the ban shortlist had actually been picked during the fill draft, so she was correctly Fearless-excluded), which is exactly the kind of error the tool exists to prevent for coaches. The second challenge was scope discipline: Category 2 invites a full analytics platform, and we chose depth in the draft room — rules correctness, series state, scouting shortlists, prep sheet — over a shallow version of everything.

### Accomplishments that we're proud of

- A rules engine that makes an illegal Fearless draft **unrepresentable**, not just warned-about — verified by tests, usable identically from a browser board and a terminal.
- The prep sheet: one click turns a whole series of drafts and two scouting profiles into the single page a coach reads before the next game.
- Zero dependencies and fully offline: the board is one HTML file, the CLI is stock Python. A judge can run everything in this repo in under a minute.
- Honest IP posture: original roster names shipped by default, real data supported by design.

### What we learned

Formalizing a format you have watched for years exposes how much of it you only *mostly* knew — the exact interaction between per-game bans and series locks, and the 2026 First Selection wrinkle, both had to be pinned down before the ORDER table could be written. We also learned that for coaching tools, explainability is a feature, not a limitation: deterministic suggestions with evidence lines are more useful in a draft room than any model output.

### What's next for DraftDesk

- **GRID data import:** build rosters and comfort profiles directly from official match data instead of manual scouting entry.
- **First Selection support:** model the 2026 rule where a team chooses side *or* draft order, and let staff prep both branches of a game.
- **Draft branching:** fork a series at any game to rehearse "what if they take game 2" scenarios without disturbing the main prep.
- **Opponent tendency reports:** extend the scouting layer from comfort picks to ban patterns and first-pick priorities across a split.

## D. Devpost submission form — field by field

1. **Project name:** `DraftDesk`
2. **Tagline / elevator pitch:** the tagline in section B.
3. **Category:** Category 2 (LoL): Macro Scouting & Draft Management System.
4. **Project story:** paste section C in full (Inspiration / What it does / How we built it / Challenges / Accomplishments / What we learned / What's next), with the **[JETBRAINS]** paragraph completed per checklist step 2.
5. **Built with:** `python` · `javascript` · `html5` · `css3` · `json` · plus, after the IDE step, the JetBrains tool actually used (e.g. `pycharm` / `jetbrains-air` / `junie`) — only what was genuinely used.
6. **Code repository URL:** `https://github.com/midnightmichigan/draftdesk` (public; MIT LICENSE visible at root; includes the `.idea` / `.junie` / `.air` evidence folder).
7. **Try it out / demo link:** `https://midnightmichigan.github.io/draftdesk/` (hosted `web/index.html`). Testing instructions: "Open the demo link in any modern browser — no account or install needed. Click **Start series**, then click champions to play out the 20-step draft; record a winner and start game 2 to see game 1's picks locked as Fearless-excluded. To run the engine locally instead: clone the repo, run `for t in tests/test_*.py; do python3 $t; done` (all should print ALL PASS), then `python3 src/cli.py demo` for a scripted two-game series with the full prep sheet."
8. **Methodology write-up (hackathon field):** "Approach: rules first, interfaces second. We implemented Fearless Draft as a small, dependency-free engine with the 20-step order and the series-wide exclusion as explicit, test-locked state, then built two thin front ends (web board, CLI) and a scouting layer on top of it — so the rule a coach depends on lives in exactly one place and is verified by an automated suite. How it solves the category problem: Category 2 asks for draft management that eliminates spreadsheet chaos and accelerates pre-match prep. DraftDesk removes the spreadsheet's two failure modes — it makes an illegal Fearless draft impossible to record, and it collapses the post-game scramble (what's locked, what's left by role, what to ban) into a one-click prep sheet driven by scouted comfort profiles, with every suggestion carrying its evidence. GRID data is optional in this category; the engine is data-agnostic and can load a GRID-derived roster without code changes."
9. **Bonus prize link (Best AI-Powered Workflow Story):** `https://github.com/midnightmichigan/draftdesk/blob/master/AI_SHOWCASE.md` — paste only after `AI_SHOWCASE.md`'s marked section is completed truthfully in checklist step 2.
10. **Demo video URL:** `<YOUTUBE_URL>` (public, < 3:00; script in section E).
11. **Image gallery:** the five screenshots from checklist step 6, in that order.

## E. Demo video script (< 3:00, screen recording only)

No people on camera. No copyrighted music (use silence or a royalty-free track). The board's original roster names stay on screen — no Riot assets. Record at 1080p; narration below can be voiceover or burned-in captions.

| Time | On screen | Narration |
|---|---|---|
| 0:00–0:15 | DraftDesk board, empty setup panel. | "Game five of a Fearless Draft series starts with fifty champions already gone. Coaching staffs track that in spreadsheets — and spreadsheets don't stop you prepping a champion who was locked two games ago. This is DraftDesk." |
| 0:15–0:35 | Type team names (Cloud9 / Rivals), Best of 3, click **Start series**. Step banner shows "Step 1 of 20 — Cloud9 to BAN". | "Set up the series — teams, best-of — and the board runs a regulation twenty-step draft: ban phase, pick phase, ban phase, pick phase, with the acting side enforced at every step." |
| 0:35–1:15 | Play out game 1 at brisk pace: clicks alternate, side panels fill with bans and picks, step banner advances. | "Every click is validated. Duplicate picks and bans are impossible, and the board tracks both teams' compositions as the draft develops." |
| 1:15–1:35 | Click **Blue won the game**, then **Start next game**. Game 1's picks are now greyed with lock markers; the Fearless-excluded panel lists them. Click one locked champion — the error line reads that it is Fearless-excluded. | "Game one ends, and here is the whole point: every champion picked in game one is now locked — for both teams, for the rest of the series. Try to draft one and DraftDesk refuses, in plain language. Bans, correctly, do not carry over." |
| 1:35–1:55 | Play several steps of game 2; scroll to the prep sheet panel showing series score, game summaries, the excluded list, and pool remaining by role. | "The prep sheet builds itself as you go: series score, every game's draft, what's locked for the next game, and exactly what is left in each role." |
| 1:55–2:25 | Cut to terminal: run `python3 src/cli.py demo`. Scroll the printed prep sheet to the Priorities sections with ban/pick shortlists and evidence lines. | "The same engine runs in a terminal. Feed it scouting profiles — each team's comfort picks with games and wins — and the prep sheet adds a ban shortlist and pick priorities for the next game, every suggestion carrying its evidence. No black box; a coach can defend every line in the booth." |
| 2:25–2:45 | Back on the board: click **Export series JSON**, show the JSON; then terminal: run the four test files, ALL PASS lines visible. | "Series export to JSON, so prep can be shared and reloaded. And the rules are test-locked — the full suite passes in seconds, with no dependencies to install." |
| 2:45–2:55 | Board, game 2 in progress, title card text overlay: "DraftDesk — Category 2: Macro Scouting & Draft Management". | "DraftDesk: the Fearless Draft board that can't break the rules. Built for the Cloud9 x JetBrains Sky's The Limit Hackathon, Category 2." |

## F. Facts to keep consistent everywhere

- Prize framing: Category 2 Best = $6,000; total pool $25,000. Never claim the project has won anything.
- JetBrains usage is claimed **only** as performed in checklist step 2 — nowhere else, in no other words.
- The demo roster is original-named by design (Riot IP rule); say so if asked, never present the archetypes as real champions.
- GRID data: optional and not currently integrated; described only as a supported data source / next step.
