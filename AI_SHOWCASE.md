# AI_SHOWCASE — DraftDesk workflow story (Bonus Prize: Best AI-Powered Workflow Story)

> **Status: draft — complete the JetBrains section during the submission pass.**
> The bonus is judged on how clearly and completely it shows the team's use of
> JetBrains IDEs, AI Coding Agent Junie, or JetBrains Air. Those tools have not
> been used on this project yet, and this file will not pretend otherwise. The
> section below marked **[TO COMPLETE]** is filled in — with specifics, not
> adjectives — immediately after the JetBrains evidence step in
> `SUBMIT-PACKET.md` is actually performed (project opened in a JetBrains IDE /
> Air / Junie, tests run there, `.idea` / `.junie` / `.air` folder committed).
> Everything outside that section is true today.

## The problem we gave the workflow

One developer, one evening-scale build window, and a ruleset (Fearless Draft)
where a single logic slip — letting a locked champion through in game 3 —
silently invalidates the whole tool. The workflow had to produce a rules
engine, a data layer, a scouting layer, a CLI, and a web board that all agree
with each other, plus a test suite strong enough to prove they do.

## How the build was structured

- **Rules first, interfaces second.** The draft engine (`src/draft.py`) was
  written and test-locked before any UI existed: the 20-step order, per-game
  duplicate rejection, and series-wide Fearless exclusion are asserted by
  `tests/test_flow.py`. Every later layer (roster, scouting, CLI, web board)
  was built against that verified core instead of re-implementing the rules.
- **Tests grew with the code.** Each new module landed with its own test file
  in the same plain-assert style (`test_roster.py`, `test_series.py`,
  `test_scouting.py`), including an end-to-end check that runs the CLI demo
  as a subprocess — the same command a judge can run.
- **One honest failure, caught by the suite.** The first scouting test assumed
  a champion would still be ban-worthy after game 1; the fill-draft had
  actually picked her, making her Fearless-excluded. The test failed, the
  assumption — not the engine — was wrong, and the test now documents the
  correct behavior. That is the suite doing its job.
- **The web board mirrors the engine, it does not fork it.** The board's
  JavaScript implements the same ORDER table and the same exclusion rule, and
  its champion data is injected from the same `data/roster.json` the Python
  side loads, so the two front ends cannot drift apart on data.

## [TO COMPLETE] The JetBrains part of the workflow

Fill in after the evidence step, answering concretely:

1. Which JetBrains tool(s) were used (IDE / Air / Junie), and for which parts
   of this project?
2. One specific moment the tool changed the outcome — a refactor, a caught
   bug, a generated test — with the file and the before/after.
3. What the committed `.idea` / `.junie` / `.air` folder shows a judge who
   opens the repository.
4. What we would do differently with the tool on the next project.

## What this workflow is worth stealing

Keep the rules engine boring, verified, and UI-free; let every interface be a
thin skin over it; and let the test suite — not optimism — decide when a
feature is done. DraftDesk's board, CLI, and prep sheet all stay correct for
the same reason: there is exactly one place where the rules live.
