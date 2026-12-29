import sys
sys.path.insert(0, "src")
from draft import FearlessSeries, placeholder_pool
from scouting import pool_pressure, prep_report

s = FearlessSeries(pool=placeholder_pool(40), best_of=5)
pp = pool_pressure(s)
assert pp == {"games_left": 5, "picks_needed": 50, "available": 40, "surplus": -10}, pp
assert "Pool pressure: 40 champions available, 50 picks needed" in prep_report(s)
s2 = FearlessSeries(pool=placeholder_pool(40), best_of=3)
assert pool_pressure(s2)["surplus"] == 10
print("ALL PASS (poolpressure: full-distance need vs pool, prep-sheet line)")
