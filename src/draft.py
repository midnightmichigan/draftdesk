"""Fearless Draft organizer for LoL coaching prep (Category 2 blueprint).

Offline, deterministic. Champion pool is supplied by the caller as IDs
(e.g. GRID/Data Dragon names plugged in at submit time) -- this module
ships only generic placeholder IDs so no Riot IP is bundled.

Fearless Draft rule implemented (hard Fearless, the pro standard): in a
multi-game series, any champion picked in an earlier game is unavailable
to BOTH teams for every later game in the series. Bans are per-game and
never carry over.

On top of the raw draft steps, a FearlessSeries tracks the things a
coaching staff manages around the draft itself: team names, series
length (best-of), game winners and score, undo for mis-clicks during
prep, and JSON save/load so a prepared series survives closing the
laptop -- the spreadsheet this replaces could not do any of that.
"""
import json
from dataclasses import dataclass, field

# Standard draft order: ban1 x3 each, pick1, ban2 x2 each, pick2
BAN_PHASE_1 = ["blue", "red", "blue", "red", "blue", "red"]
PICK_PHASE_1 = ["blue", "red", "red", "blue", "blue", "red"]
BAN_PHASE_2 = ["red", "blue", "red", "blue"]
PICK_PHASE_2 = ["red", "blue", "blue", "red"]
ORDER = (
    [("ban", s) for s in BAN_PHASE_1]
    + [("pick", s) for s in PICK_PHASE_1]
    + [("ban", s) for s in BAN_PHASE_2]
    + [("pick", s) for s in PICK_PHASE_2]
)
SIDES = ("blue", "red")


class DraftError(ValueError):
    pass


@dataclass
class GameDraft:
    pool: list
    actions: list = field(default_factory=list)  # (kind, side, champ)

    def used(self):
        return {c for _, _, c in self.actions}

    def picked(self):
        return {c for k, _, c in self.actions if k == "pick"}

    def banned(self):
        return {c for k, _, c in self.actions if k == "ban"}

    def next_step(self):
        if len(self.actions) >= len(ORDER):
            return None
        return ORDER[len(self.actions)]

    def act(self, champ, fearless_used=frozenset()):
        step = self.next_step()
        if step is None:
            raise DraftError("draft complete")
        kind, side = step
        if champ not in self.pool:
            raise DraftError(f"unknown champion: {champ}")
        if champ in self.used():
            raise DraftError(f"already used this game: {champ}")
        if champ in fearless_used:
            raise DraftError(f"fearless-excluded (picked in earlier game): {champ}")
        self.actions.append((kind, side, champ))
        return {"kind": kind, "side": side, "champion": champ}

    def undo(self):
        """Remove and return the last action (prep mis-clicks happen).
        Returns None when there is nothing to undo."""
        if not self.actions:
            return None
        kind, side, champ = self.actions.pop()
        return {"kind": kind, "side": side, "champion": champ}

    def team_picks(self, side):
        return [c for k, s, c in self.actions if k == "pick" and s == side]

    def team_bans(self, side):
        return [c for k, s, c in self.actions if k == "ban" and s == side]

    def complete(self):
        return len(self.actions) == len(ORDER)

    def to_dict(self):
        return {
            "pool": list(self.pool),
            "actions": [list(a) for a in self.actions],
        }

    @classmethod
    def from_dict(cls, data):
        g = cls(pool=list(data["pool"]))
        g.actions = [tuple(a) for a in data.get("actions", [])]
        return g


@dataclass
class FearlessSeries:
    pool: list
    games: list = field(default_factory=list)
    blue_name: str = "Blue"
    red_name: str = "Red"
    best_of: int = 3
    winners: list = field(default_factory=list)  # one side per finished game

    def fearless_used(self):
        out = set()
        for g in self.games:
            out |= g.picked()
        return out

    def new_game(self):
        if self.games and not self.games[-1].complete():
            raise DraftError("previous game draft is not complete")
        if self.series_winner() is not None:
            raise DraftError("series is already decided")
        if len(self.games) >= self.best_of:
            raise DraftError("series has no games left")
        g = GameDraft(pool=list(self.pool))
        self.games.append(g)
        return g

    def current_game(self):
        return self.games[-1] if self.games else None

    def act_current(self, champ):
        """Act on the current game with the series' Fearless exclusions
        applied automatically (the normal coaching workflow)."""
        g = self.current_game()
        if g is None:
            raise DraftError("no game in progress -- start one first")
        return g.act(champ, fearless_used=self.fearless_used() - g.picked())

    def undo_current(self):
        g = self.current_game()
        if g is None:
            raise DraftError("no game in progress -- nothing to undo")
        if g.complete() and len(self.winners) >= len(self.games):
            raise DraftError("cannot undo: winner already recorded for this game")
        return g.undo()

    def available(self):
        banned_by_fearless = self.fearless_used()
        cur = self.games[-1].used() if self.games else set()
        return [c for c in self.pool if c not in banned_by_fearless and c not in cur]

    def record_winner(self, side):
        if side not in SIDES:
            raise DraftError(f"unknown side: {side}")
        if not self.games or not self.games[-1].complete():
            raise DraftError("current game draft is not complete")
        if len(self.winners) >= len(self.games):
            raise DraftError("winner already recorded for the current game")
        self.winners.append(side)
        return self.score()

    def score(self):
        return {
            "blue": self.winners.count("blue"),
            "red": self.winners.count("red"),
        }

    def wins_needed(self):
        return self.best_of // 2 + 1

    def series_winner(self):
        s = self.score()
        if s["blue"] >= self.wins_needed():
            return "blue"
        if s["red"] >= self.wins_needed():
            return "red"
        return None

    def team_name(self, side):
        return self.blue_name if side == "blue" else self.red_name

    def summary(self):
        return {
            "games": len(self.games),
            "fearless_excluded": sorted(self.fearless_used()),
            "available_count": len(self.available()),
            "score": self.score(),
            "series_winner": self.series_winner(),
        }

    def to_dict(self):
        return {
            "pool": list(self.pool),
            "blue_name": self.blue_name,
            "red_name": self.red_name,
            "best_of": self.best_of,
            "winners": list(self.winners),
            "games": [g.to_dict() for g in self.games],
        }

    @classmethod
    def from_dict(cls, data):
        s = cls(
            pool=list(data["pool"]),
            blue_name=data.get("blue_name", "Blue"),
            red_name=data.get("red_name", "Red"),
            best_of=data.get("best_of", 3),
            winners=list(data.get("winners", [])),
        )
        s.games = [GameDraft.from_dict(g) for g in data.get("games", [])]
        return s

    def to_json(self):
        return json.dumps(self.to_dict(), indent=2)

    @classmethod
    def from_json(cls, text):
        return cls.from_dict(json.loads(text))


def placeholder_pool(n=30):
    return [f"CH{i:03d}" for i in range(1, n + 1)]
