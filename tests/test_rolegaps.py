import sys
sys.path.insert(0, "src")
from draft import FearlessSeries
from roster import Roster
from scouting import role_gaps, prep_report

def main():
    roster = Roster.load()
    ids = roster.ids()
    s = FearlessSeries(pool=ids)
    # fresh series: no role is at/below 2 with the full 40-champ roster
    assert role_gaps(s, roster) == [], role_gaps(s, roster)
    # exhaust most of one role via fearless picks in completed games:
    # simulate by marking picks through real games is slow; instead
    # shrink threshold check with a high threshold to prove sorting
    gaps = role_gaps(s, roster, threshold=100)
    assert gaps and gaps == sorted(gaps, key=lambda g: (g["remaining"], g["role"]))
    assert all(g["remaining"] == len(g["names"]) for g in gaps)
    # prep sheet renders and includes pool section without gaps at start
    sheet = prep_report(s, roster=roster)
    assert "Pool remaining by role" in sheet
    print("ALL PASS (rolegaps: fresh-empty, thinnest-first sort, counts, prep sheet)")

if __name__ == "__main__":
    main()
