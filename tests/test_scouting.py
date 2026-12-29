import subprocess
import sys
sys.path.insert(0, "src")
from draft import FearlessSeries
from roster import Roster
from scouting import TeamProfile, suggest_bans, suggest_picks, prep_report

def main():
    roster = Roster.load()
    s = FearlessSeries(pool=roster.ids(), blue_name="Cloud9", red_name="Rivals", best_of=3)

    us = TeamProfile("Cloud9")
    us.add_comfort("amara", 6, 5)
    us.add_comfort("kessa", 5, 4)
    them = TeamProfile("Rivals")
    them.add_comfort("dalia", 7, 5)
    them.add_comfort("sorrel", 5, 3)
    them.add_comfort("zolt", 4, 2)

    # before any draft: most-played comfort pick ranks first
    bans = suggest_bans(s, them)
    assert bans[0]["champion"] == "dalia" and bans[0]["games"] == 7
    assert "comfort pick" in bans[0]["reason"]
    picks = suggest_picks(s, us)
    assert picks[0]["champion"] == "amara"

    # play game 1 taking dalia off the board (picked -> fearless-excluded)
    s.new_game()
    g = s.current_game()
    while not g.complete():
        step = g.next_step()
        if step[0] == "pick" and "dalia" in s.available():
            s.act_current("dalia")
        else:
            s.act_current(s.available()[0])
    assert "dalia" in s.fearless_used()
    bans_after = suggest_bans(s, them)
    assert all(b["champion"] != "dalia" for b in bans_after), \
        "fearless-excluded champion must leave the ban shortlist"
    # sorrel was also picked during the game-1 fill, so zolt is the
    # only scouted comfort pick still on the board
    assert [b["champion"] for b in bans_after] == ["zolt"]

    # comfort records validate their numbers
    try:
        us.add_comfort("tarn", 2, 3)
        raise AssertionError("wins > games not rejected")
    except ValueError:
        pass

    # the prep sheet carries every section a coach needs
    report = prep_report(s, roster, us, them)
    for needle in ("Prep Sheet", "Game 1", "Fearless-excluded",
                   "Pool remaining by role", "Ban shortlist", "Pick priorities"):
        assert needle in report, f"prep report missing: {needle}"

    # CLI demo runs end to end and prints a two-game prep sheet
    out = subprocess.run([sys.executable, "src/cli.py", "demo"],
                         capture_output=True, text=True)
    assert out.returncode == 0, out.stderr
    assert "Game 2 drafted" in out.stdout and "Prep Sheet" in out.stdout
    print("ALL PASS (scouting: profiles, ban/pick ranking, fearless-aware shortlists, prep sheet, CLI demo)")

if __name__ == "__main__":
    main()
