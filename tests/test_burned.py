import sys
sys.path.insert(0, "src")
from draft import FearlessSeries, placeholder_pool
from scouting import TeamProfile, comfort_burned, prep_report, suggest_bans

def run_game(series):
    g = series.new_game()
    avail = list(series.available())
    i = 0
    while not g.complete():
        g.act(avail[i], fearless_used=series.fearless_used() - g.picked())
        i += 1
    return g

def main():
    pool = placeholder_pool(40)
    s = FearlessSeries(pool=pool)
    red = TeamProfile("Red")
    # game 1 fills from pool order: bans CH001-010ish, picks follow;
    # whatever was picked is Fearless-burned for the rest of the series
    g1 = run_game(s)
    picked = sorted(s.fearless_used())
    assert len(picked) == 10
    red.add_comfort(picked[0], 8, 6)   # burned, biggest threat
    red.add_comfort(picked[1], 4, 1)   # burned, smaller
    still_open = s.available()[0]
    red.add_comfort(still_open, 9, 9)  # available -- a ban target, not burned
    out = comfort_burned(s, red)
    assert [b["champion"] for b in out] == [picked[0], picked[1]], out
    assert "no ban needed" in out[0]["reason"]
    assert comfort_burned(s, None) == []
    # burned picks must never appear on the ban shortlist
    ban_ids = [b["champion"] for b in suggest_bans(s, red)]
    assert picked[0] not in ban_ids and still_open in ban_ids
    sheet = prep_report(s, blue_profile=TeamProfile("Blue"), red_profile=red)
    assert "Already denied" in sheet and picked[0] in sheet
    print("ALL PASS (burned: ranking, None-safe, ban-list exclusion, prep sheet)")

if __name__ == "__main__":
    main()
