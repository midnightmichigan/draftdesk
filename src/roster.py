"""Champion roster loading for DraftDesk.

The draft engine (draft.py) works on plain champion IDs. This module is
the data layer around it: it loads a roster JSON file (see
data/roster.json for the schema), validates it, and answers the
questions a coaching staff asks while prepping a series -- which
champions fill a role, what tags a champion carries, and what is left
in each role once Fearless exclusions and the current game bite.

The shipped roster uses original names (see the note in
data/roster.json). Any roster in the same schema -- for example an
export built from GRID or Data Dragon data the user is entitled to --
can be dropped in without touching the engine.
"""
import json
import os

ROLES = ["top", "jungle", "mid", "adc", "support"]
DEFAULT_PATH = os.path.join(os.path.dirname(__file__), "..", "data", "roster.json")


class RosterError(ValueError):
    pass


class Roster:
    def __init__(self, champions):
        self._by_id = {}
        for c in champions:
            cid = c["id"]
            if cid in self._by_id:
                raise RosterError(f"duplicate champion id: {cid}")
            if not c.get("roles"):
                raise RosterError(f"champion {cid} has no roles")
            for r in c["roles"]:
                if r not in ROLES:
                    raise RosterError(f"champion {cid} has unknown role: {r}")
            self._by_id[cid] = {
                "id": cid,
                "name": c.get("name", cid),
                "roles": list(c["roles"]),
                "tags": list(c.get("tags", [])),
            }

    @classmethod
    def from_dict(cls, data):
        return cls(data["champions"])

    @classmethod
    def load(cls, path=None):
        with open(path or DEFAULT_PATH, "r", encoding="utf-8") as f:
            return cls.from_dict(json.load(f))

    def __len__(self):
        return len(self._by_id)

    def __contains__(self, champ_id):
        return champ_id in self._by_id

    def ids(self):
        return list(self._by_id)

    def get(self, champ_id):
        if champ_id not in self._by_id:
            raise RosterError(f"unknown champion id: {champ_id}")
        return self._by_id[champ_id]

    def name(self, champ_id):
        return self.get(champ_id)["name"]

    def by_role(self, role, pool=None):
        """Champion ids whose roles include `role`, optionally restricted
        to the ids in `pool` (defaults to the whole roster)."""
        if role not in ROLES:
            raise RosterError(f"unknown role: {role}")
        ids = pool if pool is not None else self.ids()
        return [c for c in ids if role in self._by_id[c]["roles"]]

    def remaining_by_role(self, unavailable):
        """Map role -> sorted list of champion names still available
        once `unavailable` ids (fearless-excluded + used this game)
        are removed."""
        out = {}
        for role in ROLES:
            left = [c for c in self.by_role(role) if c not in unavailable]
            out[role] = sorted(self._by_id[c]["name"] for c in left)
        return out
