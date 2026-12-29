# BUILD-LOG — Cloud9 x JetBrains "Sky's The Limit 2026" / DraftDesk

## 2026-11-18 — scaffold (prior pass)
- Lane discovered and scaffolded: `src/draft.py` Fearless Draft engine (20-step order, per-game duplicate rejection, series-wide Fearless exclusion) + `tests/test_flow.py` PASS. README/SUBMIT-PACKET outlines written. Nothing submitted.

## 2026-11-18 — build-out pass (this run)
- **Requirements extracted** from the official Devpost pages (overview, /rules, /details/dates, fetched as text) into `REQUIREMENTS.md`: theme, all 3 categories, Category 2 blueprints, eligibility (Michigan eligible; Brazil/Quebec/Russia/Cuba/Iran/North Korea etc. excluded), submission requirements (public repo + OSS license, text description demonstrating JetBrains use, working demo link, YouTube video < 3 min public, methodology write-up, one category), judging (Stage One pass/fail JetBrains/theme gate; Stage Two five equally weighted criteria), prizes ($6k best / $2k runner-up per category, $1k AI-workflow bonus, $25k pool), deadline **Jan 12, 2027, 11:00 AM PT**. The JS-rendered "Submission Specifics" tab could not be captured as text; flagged in REQUIREMENTS.md for re-verification at submission.
- **Data layer:** `data/roster.json` — 40 original-name champions, 8 per role, with flex roles and tags (Riot IP rule: original names/assets). `src/roster.py` — validated loading, role queries, remaining-pool-by-role.
- **Engine extended** (`src/draft.py`, original API unchanged): undo, team names / best-of / winners / series score / series-decided guard, `act_current()` (series applies Fearless automatically), JSON `to_dict`/`from_dict`/`to_json`/`from_json` round-trip.
- **Scouting layer** (`src/scouting.py`): TeamProfile comfort records with validation; deterministic, evidence-carrying `suggest_bans` / `suggest_picks` that automatically drop Fearless-excluded and used champions; `prep_report()` markdown prep sheet (games, exclusions, pool by role, both teams' priorities).
- **CLI** (`src/cli.py`): `demo` (scripted 2-game series + prep sheet with sample profiles) and `repl` (series/newgame/act/undo/winner/status/report/save/load).
- **Web board** (`web/index.html`, generated from `web/index.template.html` + roster JSON): full draft flow, step/phase banner, side panels, Fearless lock visuals + error line, score/winner/next-game flow, live prep sheet, JSON export/import, role filter + search. JS syntax-checked with node; logic mirrors the tested Python engine.
- **Tests:** suite grew from 1 file to 4 — `test_flow.py` (original, still PASS), `test_roster.py`, `test_series.py`, `test_scouting.py` (incl. CLI demo subprocess end-to-end). One test assumption failed during development (a "ban shortlist" champion had actually been picked in the fill draft and was correctly Fearless-excluded); the test was corrected to assert the right behavior — engine unchanged.
- **Packet:** `SUBMIT-PACKET.md` rewritten as the full submission packet — ordered submission-day checklist, project name/tagline, complete Devpost story sections, built-with list, field-by-field form text (incl. methodology write-up and testing instructions), timed < 3:00 demo video script (screen-only), screenshot list, and consistency rules. `AI_SHOWCASE.md` written with the bonus-prize structure; its JetBrains section is an explicitly marked to-complete, because no JetBrains tool has been used yet. `README.md` rewritten with quickstart, layout, and the same honest JetBrains note.

## Final state
- **Build: complete and submittable in structure.** All 4 test files PASS; CLI demo and REPL verified end-to-end; web board generated and syntax-checked.
- **Not done (by design — later verified pass, per the honest gate):** hackathon registration, JetBrains IDE/Air/Junie evidence step + `.idea`/`.junie`/`.air` commit, repo publication, demo hosting, video recording/upload, Devpost submission itself. Exact ordered steps: `SUBMIT-PACKET.md` section A. Internal submit buffer: **Jan 9, 2027** (deadline Jan 12, 2027, 11:00 AM PT).
- $0 spent. No accounts created or signed into; no browser task used; nothing submitted.
- 2026-11-18 ~03:10 EST: added tests/test_web.mjs — web-board parity vs src/draft.py (ORDER built from the four Python phase lists, roster vs data/roster.json, full 20-step game driven through the page's own act(), Fearless-excluded pick rejected in game 2, game-1 ban reusable). ALL PASS (8 checks). Remaining steps unchanged (JetBrains evidence gate, repo publish, hosted demo, video, Devpost submit — parent/browser).

## 2026-12-29 — repo + hosted demo LIVE (verified)
- Registered on Devpost as dakotamccall200 (Dec 28, "Thanks for registering!" per HUNT-LOG); JetBrains codes expected by email within ~5 business days.
- Public repo published: https://github.com/midnightmichigan/draftdesk (MIT license detected by GitHub).
- Hosted demo live, HTTP 200 verified Dec 29: https://midnightmichigan.github.io/draftdesk/ (redirects to web/index.html board).
- Tests re-run Dec 29: test_flow/test_roster/test_scouting/test_series ALL PASS; node tests/test_web.mjs ALL PASS (8 checks); CLI demo prep sheet verified.
- Remaining before Jan 12 11:00 AM PT (buffer Jan 9): JetBrains IDE/Air/Junie evidence step + .idea/.junie commit (honest gate, needs codes), demo video record/upload public YouTube, 5 screenshots, Devpost submit with packet section D, verify submitted.
