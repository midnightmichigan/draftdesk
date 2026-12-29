import sys
sys.path.insert(0, "src")
from draft import FearlessSeries, DraftError, placeholder_pool

def fill_game(s):
    g = s.current_game()
    while not g.complete():
        s.act_current(s.available()[0])
    return g

def main():
    pool = placeholder_pool(60)
    s = FearlessSeries(pool=pool, blue_name="Cloud9", red_name="Rivals", best_of=3)
    assert s.wins_needed() == 2 and s.series_winner() is None

    # act_current applies Fearless automatically: fill game 1, record winner
    s.new_game()
    g1 = fill_game(s)
    assert len(g1.actions) == 20
    sc = s.record_winner("blue")
    assert sc == {"blue": 1, "red": 0}
    try:
        s.record_winner("red")
        raise AssertionError("double winner recording not rejected")
    except DraftError:
        pass

    # game 2: a game-1 pick is rejected without the caller passing anything
    s.new_game()
    g1_pick = sorted(g1.picked())[0]
    try:
        s.act_current(g1_pick)
        raise AssertionError("act_current did not enforce fearless exclusion")
    except DraftError:
        pass

    # undo returns the action and frees the champion again
    first = s.available()[0]
    s.act_current(first)
    undone = s.undo_current()
    assert undone["champion"] == first
    assert first in s.available()
    assert s.undo_current() is None  # nothing left to undo in this game yet
    s.act_current(first)  # redo so the game can be filled below

    # finish the series: blue wins game 2 -> series decided, no game 3
    fill_game(s)
    s.record_winner("blue")
    assert s.series_winner() == "blue"
    try:
        s.new_game()
        raise AssertionError("new game allowed after series was decided")
    except DraftError:
        pass

    # JSON round-trip preserves everything that matters
    s2 = FearlessSeries.from_json(s.to_json())
    assert s2.to_dict() == s.to_dict()
    assert s2.blue_name == "Cloud9" and s2.best_of == 3
    assert s2.fearless_used() == s.fearless_used()
    assert s2.score() == {"blue": 2, "red": 0}
    assert s2.games[0].team_picks("blue") == s.games[0].team_picks("blue")
    print("ALL PASS (series: act_current fearless, undo, winner/score, decided guard, JSON round-trip)")

if __name__ == "__main__":
    main()
