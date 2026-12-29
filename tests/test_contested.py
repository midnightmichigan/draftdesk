import sys
sys.path.insert(0, "src")
from draft import FearlessSeries
from roster import Roster
from scouting import TeamProfile, contested_picks, prep_report

def main():
    roster = Roster.load(); ids = roster.ids()
    s = FearlessSeries(pool=ids)
    blue, red = TeamProfile("Blue"), TeamProfile("Red")
    blue.add_comfort(ids[0], 7, 5); red.add_comfort(ids[0], 6, 4)   # contested, 13 games
    blue.add_comfort(ids[1], 3, 1); red.add_comfort(ids[1], 2, 2)   # contested, 5 games
    blue.add_comfort(ids[2], 9, 9)                                  # blue only
    out = contested_picks(s, blue, red)
    assert [c["champion"] for c in out] == [ids[0], ids[1]], out
    assert out[0]["blue"] == {"games": 7, "wins": 5}
    assert "first-pick or ban" in out[0]["reason"]
    assert contested_picks(s, blue, None) == []
    assert contested_picks(s, None, red) == []
    sheet = prep_report(s, roster=roster, blue_profile=blue, red_profile=red)
    assert "Contested comfort picks" in sheet
    print("ALL PASS (contested: ranking, records, None-safe, prep sheet)")

if __name__ == "__main__":
    main()
