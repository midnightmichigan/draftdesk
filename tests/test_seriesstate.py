import sys
sys.path.insert(0, "src")
from draft import FearlessSeries, placeholder_pool
from scouting import series_state, prep_report

# Fresh Bo5: nobody on match point, decider reachable.
s = FearlessSeries(pool=placeholder_pool(60), best_of=5)
st = series_state(s)
assert st == {"winner": None, "needed": {"blue": 3, "red": 3},
              "match_point": [], "elimination": [],
              "decider_possible": True}, st

# Blue up 2-0 in Bo5: blue match point, red facing elimination.
s.winners = ["blue", "blue"]
st = series_state(s)
assert st["match_point"] == ["blue"] and st["elimination"] == ["red"], st
assert st["needed"] == {"blue": 1, "red": 3}, st
assert "match point" in prep_report(s).lower(), prep_report(s)

# 2-2: both on match point, decider is the next game.
s.winners = ["blue", "red", "blue", "red"]
st = series_state(s)
assert st["match_point"] == ["blue", "red"], st
assert st["elimination"] == ["blue", "red"], st
assert st["decider_possible"] is True, st

# Decided 3-1: winner set, no match point.
s.winners = ["blue", "red", "blue", "blue"]
st = series_state(s)
assert st["winner"] == "blue" and st["match_point"] == [], st
print("ALL PASS (seriesstate: match point, elimination, decider, decided)")
