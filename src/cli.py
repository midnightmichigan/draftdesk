"""DraftDesk command-line interface.

Two ways to run it (from the repository root):

  python3 src/cli.py demo   -- scripted best-of-3: two full drafts,
                               a recorded winner, and the prep sheet a
                               coach would print before game 2.
  python3 src/cli.py repl   -- interactive prep session; commands:
                               series <blue name> | <red name> | <best of>
                               newgame
                               act <champion id>
                               undo
                               winner blue|red
                               status
                               report
                               export <path>  (prep sheet as markdown)
                               save <path> / load <path>
                               quit

Everything is offline and deterministic. The demo roster ships with
original champion names (data/roster.json); swap that file for any
roster in the same schema and the CLI uses it unchanged.
"""
import sys

sys.path.insert(0, "src")
from draft import FearlessSeries, DraftError  # noqa: E402
from roster import Roster  # noqa: E402
from scouting import TeamProfile, prep_report  # noqa: E402


def demo_profiles():
    blue = TeamProfile("Cloud9")
    blue.add_comfort("amara", 6, 5)
    blue.add_comfort("kessa", 5, 4)
    blue.add_comfort("tarn", 4, 3)
    blue.add_comfort("iona", 3, 3)
    red = TeamProfile("Rivals")
    red.add_comfort("dalia", 7, 5)
    red.add_comfort("sorrel", 5, 3)
    red.add_comfort("marrow", 4, 4)
    red.add_comfort("zolt", 4, 2)
    return blue, red


def run_demo():
    roster = Roster.load()
    blue_profile, red_profile = demo_profiles()
    s = FearlessSeries(pool=roster.ids(), blue_name="Cloud9",
                       red_name="Rivals", best_of=3)
    for game_no in (1, 2):
        g = s.new_game()
        while not g.complete():
            s.act_current(s.available()[0])
        s.record_winner("blue" if game_no == 1 else "red")
        print(f"Game {game_no} drafted: "
              f"{s.team_name('blue')} {g.team_picks('blue')} vs "
              f"{s.team_name('red')} {g.team_picks('red')}")
    print()
    print(prep_report(s, roster, blue_profile, red_profile))
    return 0


class Session:
    def __init__(self):
        self.roster = Roster.load()
        self.series = None
        self.blue_profile = None
        self.red_profile = None

    def cmd(self, line):
        parts = line.strip().split()
        if not parts:
            return ""
        cmd, args = parts[0].lower(), parts[1:]
        try:
            if cmd == "quit":
                return None
            if cmd == "series":
                text = line.strip()[len("series"):].strip()
                blue, red, bo = [p.strip() for p in text.split("|")]
                self.series = FearlessSeries(
                    pool=self.roster.ids(), blue_name=blue,
                    red_name=red, best_of=int(bo))
                self.blue_profile = TeamProfile(blue)
                self.red_profile = TeamProfile(red)
                return f"Series created: {blue} vs {red}, best of {bo}."
            if self.series is None:
                return "No series yet -- start with: series <blue> | <red> | <best of>"
            if cmd == "newgame":
                self.series.new_game()
                return f"Game {len(self.series.games)} started."
            if cmd == "act":
                r = self.series.act_current(args[0])
                return f"{r['kind']} ({r['side']}): {self.roster.name(r['champion'])}"
            if cmd == "undo":
                r = self.series.undo_current()
                return "Nothing to undo." if r is None else \
                    f"Undid {r['kind']} ({r['side']}): {self.roster.name(r['champion'])}"
            if cmd == "winner":
                sc = self.series.record_winner(args[0])
                return f"Score: blue {sc['blue']} : {sc['red']} red."
            if cmd == "status":
                s = self.series
                cur = s.current_game()
                step = cur.next_step() if cur else None
                return (f"Games: {len(s.games)} | score {s.score()} | "
                        f"fearless-excluded: {len(s.fearless_used())} | "
                        f"next step: {step}")
            if cmd == "report":
                return prep_report(self.series, self.roster,
                                   self.blue_profile, self.red_profile)
            if cmd == "export":
                with open(args[0], "w", encoding="utf-8") as f:
                    f.write(prep_report(self.series, self.roster,
                                        self.blue_profile,
                                        self.red_profile) + "\n")
                return f"Prep sheet exported to {args[0]}."
            if cmd == "save":
                with open(args[0], "w", encoding="utf-8") as f:
                    f.write(self.series.to_json())
                return f"Saved to {args[0]}."
            if cmd == "load":
                with open(args[0], "r", encoding="utf-8") as f:
                    self.series = FearlessSeries.from_json(f.read())
                return "Series loaded."
            return f"Unknown command: {cmd}"
        except (DraftError, ValueError, IndexError, KeyError) as e:
            return f"Error: {e}"


def run_repl():
    sess = Session()
    print("DraftDesk REPL. Commands: series, newgame, act, undo, winner, "
          "status, report, export, save, load, quit")
    for line in sys.stdin:
        out = sess.cmd(line)
        if out is None:
            break
        if out:
            print(out)
    return 0


def main(argv):
    if len(argv) > 1 and argv[1] == "demo":
        return run_demo()
    if len(argv) > 1 and argv[1] == "repl":
        return run_repl()
    print(__doc__)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
