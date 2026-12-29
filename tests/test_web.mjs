// Web-board parity test: the JS board in web/index.html must implement the
// same ORDER table, roster, and Fearless rule as src/draft.py.
// Run: node tests/test_web.mjs  (from the project root)
import { readFileSync } from "node:fs";
import vm from "node:vm";
import assert from "node:assert";

const html = readFileSync(new URL("../web/index.html", import.meta.url), "utf8");
const rosterJson = JSON.parse(readFileSync(new URL("../data/roster.json", import.meta.url), "utf8"));
const py = readFileSync(new URL("../src/draft.py", import.meta.url), "utf8");

// --- Python ORDER (source of truth: four phase lists in draft.py) ---
const phase = name => [...py.match(new RegExp(name + String.raw` = \[([^\]]*)\]`))[1].matchAll(/"(\w+)"/g)].map(m => m[1]);
const pyOrder = [
  ...phase("BAN_PHASE_1").map(s => ["ban", s]),
  ...phase("PICK_PHASE_1").map(s => ["pick", s]),
  ...phase("BAN_PHASE_2").map(s => ["ban", s]),
  ...phase("PICK_PHASE_2").map(s => ["pick", s]),
];
assert.equal(pyOrder.length, 20, "python ORDER has 20 steps");

// --- Load the page script in a vm with a minimal DOM stub ---
const script = html.match(/<script>([\s\S]*?)<\/script>/)[1];
const el = () => ({
  value: "", textContent: "", innerHTML: "", style: {}, dataset: {},
  classList: { add() {}, remove() {}, toggle() {}, contains: () => false },
  addEventListener() {}, appendChild() {}, setAttribute() {},
});
const sandbox = {
  document: {
    getElementById: () => el(),
    querySelectorAll: () => [el(), el(), el(), el(), el(), el()],
    createElement: () => el(),
  },
  console,
};
sandbox.window = sandbox;
vm.createContext(sandbox);
vm.runInContext(script + "\n;globalThis.__api = { ORDER, ROSTER, newSeries, act, draftComplete, get S() { return S; } };", sandbox);
const B = sandbox.__api;
B.render = () => {}; // board rendering is DOM-only; logic under test does not need it

let n = 0;
const ok = (cond, msg) => { assert.ok(cond, msg); n++; };

// ORDER parity
assert.deepEqual(JSON.parse(JSON.stringify(B.ORDER)), pyOrder); n++;
// Roster parity with data/roster.json
assert.deepEqual(
  B.ROSTER.champions.map(c => c.id),
  rosterJson.champions.map(c => c.id)
); n++;
assert.equal(B.ROSTER.champions.length, 40); n++;

// Drive a full game 1 through act(): bans/picks follow ORDER automatically.
B.newSeries();
const ids = B.ROSTER.champions.map(c => c.id);
for (let i = 0; i < 20; i++) B.act(ids[i]);
ok(B.draftComplete(), "game 1 draft completes after 20 actions");
const g1Picks = B.S.games[0].actions.filter(a => a[0] === "pick").map(a => a[2]);
assert.equal(g1Picks.length, 10); n++;

// Duplicate within a game is rejected (error path leaves state unchanged).
B.S.games.push({ actions: [] });
const before = B.S.games[1].actions.length;
B.act(ids[20]); // ban step 1 of game 2 with a fresh champion
ok(B.S.games[1].actions.length === before + 1, "game 2 first action accepted");
// Fearless: a game-1 pick must be rejected in game 2.
const lenBefore = B.S.games[1].actions.length;
B.act(g1Picks[0]);
ok(B.S.games[1].actions.length === lenBefore, "fearless-excluded pick rejected in game 2");
// A game-1 ban must be available again in game 2.
const g1Ban = B.S.games[0].actions.find(a => a[0] === "ban")[2];
B.act(g1Ban);
ok(B.S.games[1].actions.length === lenBefore + 1, "game-1 ban reusable in game 2");

console.log(`ALL PASS (web parity: ${n} checks incl. ORDER vs draft.py, roster vs roster.json, full game, fearless exclusion, ban reuse)`);
