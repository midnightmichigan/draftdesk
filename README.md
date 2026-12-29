# DraftDesk — Fearless Draft Organizer & Prep System

**Cloud9 x JetBrains: Sky's The Limit Hackathon 2026 — Category 2 (LoL): Macro Scouting & Draft Management System**, following the featured **Modular Draft Organizer** blueprint.

Pro League of Legends is played under Fearless Draft: any champion picked in one game of a series is locked for *both* teams for the rest of that series. By game 5 of a best-of-5, 50 champions are gone before bans even start. Coaching staffs track this in spreadsheets — and spreadsheets don't stop you from prepping a champion who was locked two games ago.

DraftDesk replaces the spreadsheet with a draft board that **cannot break the rules**:

- **Full 20-step draft order** (Ban 1 → Pick 1 → Ban 2 → Pick 2) with the acting side enforced at every step.
- **Hard Fearless enforcement, automatic:** a champion picked in any earlier game is rejected as a pick *and* is visually locked on the board for the rest of the series. Bans never carry over.
- **Series management:** team names, best-of-1/3/5, game winners and series score, undo for prep mis-clicks, and JSON save/load so prep survives closing the laptop.
- **Scouting layer:** team comfort profiles (games/wins per champion from scouted matches) drive deterministic, explainable shortlists — *ban their comfort, draft ours* — each suggestion carrying its evidence line.
- **One-click prep sheet:** every game's bans/picks, the Fearless-excluded list for the next game, the pool remaining by role, and both teams' priorities. The artifact the spreadsheet workflow never produced.

Two front ends, one rules engine: a **static web draft board** (no server, no account — open one file) and a **Python CLI**, both driven by the same tested draft logic.

## Quickstart

Requires Python 3.10+ for the CLI/tests. The web board needs only a browser. Everything is offline; there are no dependencies to install.

```bash
# Run the full test suite (4 files, plain asserts, no framework needed)
for t in tests/test_*.py; do python3 "$t"; done

# Scripted demo: two full drafts, winners recorded, prep sheet printed
python3 src/cli.py demo

# Interactive prep session (type 'series Cloud9 | Rivals | 3' to begin)
python3 src/cli.py repl

# Web draft board: open this file in any browser
web/index.html
```

## Repository layout

| Path | What it is |
|---|---|
| `src/draft.py` | The Fearless Draft engine: draft order, exclusion rules, series/score state, undo, JSON serialization. |
| `src/roster.py` | Roster data layer: loads/validates a roster JSON, answers role and remaining-pool questions. |
| `src/scouting.py` | Team comfort profiles, ban/pick suggestion ranking, and the prep-sheet renderer. |
| `src/cli.py` | Command-line front end (`demo` and `repl` modes). |
| `data/roster.json` | The shipped demo roster (schema documented in the file). |
| `web/index.html` | The single-file web draft board (generated from `web/index.template.html` + `data/roster.json`). |
| `tests/` | `test_flow.py` (core rules), `test_roster.py`, `test_series.py`, `test_scouting.py` (incl. a CLI end-to-end check). |
| `REQUIREMENTS.md` | The hackathon's official requirements, extracted from the Devpost rules/overview pages. |
| `SUBMIT-PACKET.md` | The complete Devpost submission packet (field-by-field text, video script, submission-day checklist). |
| `AI_SHOWCASE.md` | Bonus-prize workflow write-up (completed after the JetBrains evidence step — see below). |
| `LICENSE` | MIT. |

## The roster and Riot IP

The hackathon rules require projects inspired by Riot titles to use original names and assets rather than recreating Riot content. The shipped roster therefore uses **40 original champion names and archetypes** across the five roles. The engine is deliberately data-agnostic: it works on champion IDs, so a staff can drop in any roster in the same JSON schema — for example one built from GRID data or a Data Dragon export they are entitled to use — without touching a line of logic.

## JetBrains usage — stated honestly

Hackathon entries must use at least one JetBrains tool and say what it did. This scaffold's code was **not** written inside a JetBrains IDE, and nothing in this repository claims otherwise. The submission workflow (see `SUBMIT-PACKET.md`) includes the real step: register for the hackathon (which issues free JetBrains All Products Pack + AI Ultimate codes), open this project in a JetBrains IDE / JetBrains Air / Junie, run the test suite there, and commit the resulting `.idea` / `.junie` / `.air` folder as evidence. Only then does the submission text describe that usage — describing exactly what was done, nothing more.

## Hackathon facts

- Event: Cloud9 x JetBrains: Sky's The Limit Hackathon 2026 — https://cloud9.devpost.com/
- Category 2 prize: Best of Category $6,000 cash (+ Cloud9 gift card, JetBrains All Products Pack, GDC ticket and trip); runner-up $2,000. Bonus: Best AI-Powered Workflow Story, $1,000. Total pool $25,000.
- Submission deadline: **January 12, 2027, 11:00 AM PT** (internal buffer: January 9).
- Eligibility: individuals of majority age, teams, organizations; excluded residencies include Brazil, Quebec, Russia, Cuba, Iran, North Korea. Michigan, USA is eligible. Full extraction in `REQUIREMENTS.md`.
