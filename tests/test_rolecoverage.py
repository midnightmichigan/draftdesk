import sys
sys.path.insert(0, "src")
from draft import FearlessSeries
from roster import Roster
from scouting import role_coverage, prep_report

roster = Roster.load()
pool = roster.ids()
s = FearlessSeries(pool=pool, best_of=5)
s.new_game()
# game 1: 6 bans, then picks blue/red/red/blue/blue/red ...
for c in pool[20:26]:
    s.act_current(c)  # bans
s.act_current("aldric")   # blue pick: top
s.act_current("bruna")    # red pick: top/support flex
rc = role_coverage(s, roster)
assert rc["blue"]["covered"] == ["top"], rc
assert rc["blue"]["flex_picks"] == 0
assert "mid" in rc["blue"]["uncovered"]
assert rc["red"]["covered"] == ["top", "support"], rc
assert rc["red"]["flex_picks"] == 1
assert role_coverage(s, None) is None
assert "Role coverage --" in prep_report(s, roster=roster)
print("ALL PASS (rolecoverage: covered/uncovered/flex per side, prep-sheet lines)")
