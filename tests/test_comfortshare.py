import sys
sys.path.insert(0, "src")
from draft import FearlessSeries, placeholder_pool
from scouting import TeamProfile, comfort_share

s = FearlessSeries(pool=placeholder_pool(40))
red = TeamProfile("Red")
assert comfort_share(s, None) is None
assert comfort_share(s, red) is None  # empty profile
for c in placeholder_pool(40)[:4]:
    red.add_comfort(c, 5, 3)
r = comfort_share(s, red)
assert r == {"team": "Red", "total": 4, "available": 4, "share": 1.0}, r
g = s.new_game()
avail = list(s.available()); i = 0
while not g.complete():
    g.act(avail[i], fearless_used=s.fearless_used() - g.picked()); i += 1
r = comfort_share(s, red)
assert r["available"] < 4 and 0 <= r["share"] < 1.0, r
print("ALL PASS (comfortshare: None/empty-safe, full share, drops after game 1)", r)
