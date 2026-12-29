import sys
sys.path.insert(0, "src")
from draft import FearlessSeries, placeholder_pool
from scouting import TeamProfile, prep_report

s = FearlessSeries(pool=placeholder_pool(40))
blue, red = TeamProfile("Blue"), TeamProfile("Red")
for c in placeholder_pool(40)[:4]:
    blue.add_comfort(c, 5, 3)
    red.add_comfort(c, 4, 2)
report = prep_report(s, blue_profile=blue, red_profile=red)
assert "Our comfort pool still draftable: 4/4 (100%)" in report, report
assert "Opponent comfort pool still draftable: 4/4 (100%)" in report, report
# No profiles -> no share lines, report still renders.
plain = prep_report(s)
assert "comfort pool still draftable" not in plain, plain
print("ALL PASS (prepshare: both sides surfaced, absent without profiles)")
