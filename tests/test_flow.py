import sys
sys.path.insert(0, "src")
from draft import FearlessSeries, DraftError, placeholder_pool, ORDER

def run_game(series):
    g = series.new_game()
    avail = series.available()
    # fill the whole draft from available pool in order
    picks_needed = list(avail)
    i = 0
    while not g.complete():
        g.act(picks_needed[i], fearless_used=series.fearless_used() - g.picked())
        i += 1
    return g

def main():
    pool = placeholder_pool(40)
    s = FearlessSeries(pool=pool)
    assert len(ORDER) == 20, "draft is 10 bans + 10 picks"
    g1 = run_game(s)
    assert g1.complete() and len(g1.team_picks("blue")) == 5 and len(g1.team_picks("red")) == 5
    excluded = s.fearless_used()
    assert len(excluded) == 10, f"10 picks fearless-excluded, got {len(excluded)}"
    # fearless pick must be rejected in game 2
    g2 = s.new_game()
    try:
        g2.act(sorted(excluded)[0], fearless_used=s.fearless_used())
        raise AssertionError("fearless pick was not rejected")
    except DraftError:
        pass
    # duplicate within a game rejected
    first = s.available()[0]
    g2.act(first, fearless_used=s.fearless_used())
    try:
        g2.act(first, fearless_used=s.fearless_used())
        raise AssertionError("duplicate was not rejected")
    except DraftError:
        pass
    # unknown champion rejected
    try:
        g2.act("NOPE", fearless_used=s.fearless_used())
        raise AssertionError("unknown champion was not rejected")
    except DraftError:
        pass
    summ = s.summary()
    assert summ["games"] == 2 and summ["fearless_excluded"] == sorted(excluded)
    print("ALL PASS (cloud9 draft: order, fearless exclusion, duplicate/unknown rejection, summary)")

if __name__ == "__main__":
    main()
