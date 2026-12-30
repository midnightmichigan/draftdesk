"""Scouting layer for DraftDesk: team comfort profiles, draft
suggestions, and the pre-match prep sheet.

Category 2 is a *Macro Scouting & Draft Management* system, so the
draft board alone is not enough: coaches prep against a specific
opponent. A TeamProfile captures what a staff already tracks in
spreadsheets -- the champions each team leans on (comfort picks), how
often they play them, and how those games went. Suggestions are
deterministic and explainable on purpose: a coach must be able to see
*why* a ban is suggested (games played + win rate on the champion),
never a black-box score.

The prep sheet is the artifact the spreadsheet workflow never
produced in one click: series state, every game's draft, the
Fearless-excluded list for the next game, what is left in each role,
and the ban/pick priorities that follow from the two profiles.
"""
from dataclasses import dataclass, field


@dataclass
class TeamProfile:
    name: str
    # champ_id -> {"games": int, "wins": int} from scouted matches
    comfort: dict = field(default_factory=dict)

    def add_comfort(self, champ_id, games, wins):
        if games < 0 or wins < 0 or wins > games:
            raise ValueError("comfort record needs 0 <= wins <= games")
        cur = self.comfort.get(champ_id, {"games": 0, "wins": 0})
        cur["games"] += games
        cur["wins"] += wins
        self.comfort[champ_id] = cur
        return cur

    def winrate(self, champ_id):
        rec = self.comfort.get(champ_id)
        if not rec or rec["games"] == 0:
            return None
        return rec["wins"] / rec["games"]

    def to_dict(self):
        return {"name": self.name, "comfort": self.comfort}

    @classmethod
    def from_dict(cls, data):
        p = cls(name=data["name"])
        for champ, rec in data.get("comfort", {}).items():
            p.comfort[champ] = {"games": int(rec["games"]), "wins": int(rec["wins"])}
        return p


def _rank(profile, champ_ids):
    """Rank champion ids by scouted threat: games played first (a
    one-game wonder is not a comfort pick), then win rate."""
    def key(cid):
        rec = profile.comfort.get(cid, {"games": 0, "wins": 0})
        wr = rec["wins"] / rec["games"] if rec["games"] else 0.0
        return (-rec["games"], -wr, cid)
    return sorted(champ_ids, key=key)


def suggest_bans(series, opponent, limit=5):
    """Opponent comfort picks that are still available -- the ban
    shortlist for the next game, with the evidence attached."""
    avail = set(series.available())
    threats = [c for c in opponent.comfort if c in avail]
    out = []
    for cid in _rank(opponent, threats)[:limit]:
        rec = opponent.comfort[cid]
        out.append({
            "champion": cid,
            "games": rec["games"],
            "wins": rec["wins"],
            "reason": f"{opponent.name} comfort pick: {rec['wins']}W-{rec['games'] - rec['wins']}L in scouted games",
        })
    return out


def suggest_picks(series, team, limit=5):
    """Our own comfort picks that are still available -- the priority
    shortlist to build the next draft around."""
    avail = set(series.available())
    ours = [c for c in team.comfort if c in avail]
    out = []
    for cid in _rank(team, ours)[:limit]:
        rec = team.comfort[cid]
        out.append({
            "champion": cid,
            "games": rec["games"],
            "wins": rec["wins"],
            "reason": f"{team.name} comfort pick: {rec['wins']}W-{rec['games'] - rec['wins']}L in scouted games",
        })
    return out


def role_gaps(series, roster, threshold=2):
    """Roles running dry: remaining pool at or below `threshold` once
    Fearless exclusions (and the live game's used champions) are
    removed. Late in a Fearless series a role can quietly empty out;
    flagging it on the prep sheet lets staff flex a pick early instead
    of discovering it mid-draft. Returns [{role, remaining, names}]
    sorted thinnest-first."""
    unavailable = series.fearless_used()
    cur = series.current_game()
    if cur is not None:
        unavailable = unavailable | cur.used()
    gaps = []
    for role, names in roster.remaining_by_role(unavailable).items():
        if len(names) <= threshold:
            gaps.append({"role": role, "remaining": len(names), "names": names})
    return sorted(gaps, key=lambda g: (g["remaining"], g["role"]))


def comfort_burned(series, profile, limit=5):
    """A team's comfort picks already denied by Fearless exclusions.

    The mirror image of suggest_bans: these champions are gone for the
    rest of the series, so spending a ban on them is wasted. Listing
    them on the prep sheet stops staff re-scouting a threat the series
    state already removed. Ranked by scouted threat, evidence attached.
    """
    if profile is None:
        return []
    burned = [c for c in profile.comfort if c in series.fearless_used()]
    out = []
    for cid in _rank(profile, burned)[:limit]:
        rec = profile.comfort[cid]
        out.append({
            "champion": cid,
            "games": rec["games"],
            "wins": rec["wins"],
            "reason": f"{profile.name} comfort pick already denied by Fearless: {rec['wins']}W-{rec['games'] - rec['wins']}L in scouted games -- no ban needed",
        })
    return out


def _names(roster, ids):
    if roster is None:
        return list(ids)
    return [roster.name(c) for c in ids]


def prep_report(series, roster=None, blue_profile=None, red_profile=None):
    """Render the one-page pre-match prep sheet as markdown."""
    blue = series.team_name("blue")
    red = series.team_name("red")
    sc = series.score()
    lines = [
        f"# DraftDesk Prep Sheet -- {blue} vs {red}",
        "",
        f"Best of {series.best_of} -- series score: {blue} {sc['blue']} : {sc['red']} {red}",
    ]
    winner = series.series_winner()
    if winner:
        lines.append(f"Series decided: {series.team_name(winner)} wins.")
    else:
        st = series_state(series)
        if st["match_point"]:
            mp = ", ".join(series.team_name(s) for s in st["match_point"])
            lines.append(f"Match point: {mp} -- one win from taking the series.")
        lines.append(f"Wins still needed: {blue} {st['needed']['blue']}, "
                     f"{red} {st['needed']['red']}.")
    pp = pool_pressure(series)
    lines.append(f"Pool pressure: {pp['available']} champions available, "
                 f"{pp['picks_needed']} picks needed if the series goes "
                 f"{pp['games_left']} more game(s) "
                 f"(surplus {pp['surplus']:+d}).")
    rc = role_coverage(series, roster)
    if rc:
        for side in ("blue", "red"):
            r = rc[side]
            lines.append(f"Role coverage -- {series.team_name(side)}: "
                         f"covered {', '.join(r['covered']) or 'none yet'}; "
                         f"uncovered {', '.join(r['uncovered']) or 'none'}; "
                         f"{r['flex_picks']} flex pick(s).")
    lines.append("")

    for i, game in enumerate(series.games, start=1):
        w = ""
        if i - 1 < len(series.winners):
            w = f" -- won by {series.team_name(series.winners[i - 1])}"
        lines.append(f"## Game {i}{w}")
        lines.append(f"- {blue} bans: {', '.join(_names(roster, game.team_bans('blue'))) or '-'}")
        lines.append(f"- {red} bans: {', '.join(_names(roster, game.team_bans('red'))) or '-'}")
        lines.append(f"- {blue} picks: {', '.join(_names(roster, game.team_picks('blue'))) or '-'}")
        lines.append(f"- {red} picks: {', '.join(_names(roster, game.team_picks('red'))) or '-'}")
        lines.append("")

    excluded = sorted(series.fearless_used())
    lines.append(f"## Fearless-excluded for the next game ({len(excluded)})")
    lines.append(", ".join(_names(roster, excluded)) if excluded else "None yet -- game 1 of the series.")
    lines.append("")

    if roster is not None:
        unavailable = series.fearless_used()
        cur = series.current_game()
        if cur is not None:
            unavailable = unavailable | cur.used()
        lines.append("## Pool remaining by role")
        for role, names in roster.remaining_by_role(unavailable).items():
            lines.append(f"- {role}: {', '.join(names) if names else '(none left)'}")
        gaps = role_gaps(series, roster)
        if gaps:
            lines.append("Role gaps (pool running dry -- flex early):")
            for g in gaps:
                lines.append(f"- {g['role']}: only {g['remaining']} left")
        lines.append("")

    contested = contested_picks(series, blue_profile, red_profile)
    if contested:
        lines.append("## Contested comfort picks (first-pick or ban)")
        for c in contested:
            nm = roster.name(c["champion"]) if roster else c["champion"]
            lines.append(f"- {nm} -- {c['reason']}")
        lines.append("")

    for side, us, them in (("blue", blue_profile, red_profile), ("red", red_profile, blue_profile)):
        if us is None and them is None:
            continue
        lines.append(f"## Priorities -- {series.team_name(side)}")
        for label, prof in (("Our", us), ("Opponent", them)):
            cs = comfort_share(series, prof)
            if cs:
                pct = round(cs["share"] * 100)
                lines.append(f"{label} comfort pool still draftable: "
                             f"{cs['available']}/{cs['total']} ({pct}%)")
        if them is not None:
            bans = suggest_bans(series, them)
            lines.append("Ban shortlist (opponent comfort still open):")
            if bans:
                for b in bans:
                    nm = roster.name(b["champion"]) if roster else b["champion"]
                    lines.append(f"- {nm} -- {b['reason']}")
            else:
                lines.append("- (no scouted opponent comfort picks still available)")
            burned = comfort_burned(series, them)
            if burned:
                lines.append("Already denied (opponent comfort burned by Fearless -- save the ban):")
                for b in burned:
                    nm = roster.name(b["champion"]) if roster else b["champion"]
                    lines.append(f"- {nm} -- {b['reason']}")
        if us is not None:
            picks = suggest_picks(series, us)
            lines.append("Pick priorities (our comfort still open):")
            if picks:
                for p in picks:
                    nm = roster.name(p["champion"]) if roster else p["champion"]
                    lines.append(f"- {nm} -- {p['reason']}")
            else:
                lines.append("- (none of our scouted comfort picks still available)")
        lines.append("")

    return "\n".join(lines).rstrip() + "\n"


def contested_picks(series, blue_profile, red_profile, limit=5):
    """Champions BOTH teams lean on that are still available.

    A contested comfort pick is the highest-leverage draft decision:
    first-pick it, or spend a ban denying it. Ranked by combined
    scouted games (then combined win rate), with each side's record
    attached so the call stays explainable.
    """
    if blue_profile is None or red_profile is None:
        return []
    avail = set(series.available())
    both = [c for c in blue_profile.comfort
            if c in red_profile.comfort and c in avail]
    def key(cid):
        b, r = blue_profile.comfort[cid], red_profile.comfort[cid]
        games = b["games"] + r["games"]
        wr = (b["wins"] + r["wins"]) / games if games else 0.0
        return (-games, -wr, cid)
    out = []
    for cid in sorted(both, key=key)[:limit]:
        b, r = blue_profile.comfort[cid], red_profile.comfort[cid]
        out.append({
            "champion": cid,
            "blue": dict(b), "red": dict(r),
            "reason": (f"contested: {blue_profile.name} {b['wins']}W-{b['games']-b['wins']}L, "
                       f"{red_profile.name} {r['wins']}W-{r['games']-r['wins']}L "
                       f"in scouted games -- first-pick or ban"),
        })
    return out


def comfort_share(series, profile):
    """Share of a team's scouted comfort pool still draftable.

    Fearless series are won by the staff whose comfort pool lasts:
    this condenses comfort_burned into one number per team for the
    prep sheet header -- e.g. 0.6 means 40% of their scouted comfort
    picks are already locked out for the rest of the series.
    Returns {team, total, available, share} or None without a profile.
    """
    if profile is None or not profile.comfort:
        return None
    locked = series.fearless_used()
    cur = series.current_game()
    if cur is not None:
        locked = locked | cur.used()
    total = len(profile.comfort)
    available = sum(1 for c in profile.comfort if c not in locked)
    return {"team": profile.name, "total": total, "available": available,
            "share": round(available / total, 3)}


def pool_pressure(series):
    """Champions still needed if the series goes the distance.

    Every remaining game locks 10 more picks under Fearless, so a
    best-of-5 can need 50 distinct champions. Comparing that worst
    case against the pool still available tells staff whether the
    roster is deep enough or late-series drafts will be forced onto
    off-role picks. Returns {games_left, picks_needed, available,
    surplus} where surplus < 0 means the pool cannot cover a
    full-distance series.
    """
    completed = len(series.winners)
    games_left = max(0, series.best_of - completed)
    cur = series.current_game()
    already_picked = len(cur.picked()) if cur is not None and completed < len(series.games) else 0
    picks_needed = max(0, games_left * 10 - already_picked)
    available = len(series.available())
    return {"games_left": games_left, "picks_needed": picks_needed,
            "available": available, "surplus": available - picks_needed}


def series_state(series):
    """Match-point / elimination state for the prep-sheet header.

    Staff draft differently on match point (protect the comfort pool)
    vs facing elimination (spend every ban now). Returns wins still
    needed per side, which sides are on match point, which face
    elimination next game, and whether a deciding game is still
    reachable. Decided series report the winner and no match point.
    """
    sc = series.score()
    need_total = series.best_of // 2 + 1
    winner = series.series_winner()
    needed = {side: max(0, need_total - sc[side]) for side in ("blue", "red")}
    if winner:
        return {"winner": winner, "needed": needed,
                "match_point": [], "elimination": [], "decider_possible": False}
    match_point = [s for s in ("blue", "red") if needed[s] == 1]
    # A side faces elimination when the opponent is on match point.
    elimination = [s for s in ("blue", "red")
                   if ("red" if s == "blue" else "blue") in match_point]
    games_left = series.best_of - len(series.winners)
    decider_possible = games_left > 1 or (games_left == 1 and len(match_point) == 2)
    return {"winner": None, "needed": needed,
            "match_point": match_point, "elimination": elimination,
            "decider_possible": decider_possible}


def role_coverage(series, roster):
    """Roles each side has actually fielded picks in across the series.

    A Fearless series punishes one-dimensional pools: if a side has
    only ever picked top/jungle champions, its mid/adc/support comfort
    is unproven and late-series bans can force it off-role. Flex picks
    (multi-role champions) count toward every role they can play.
    Returns {side: {covered, uncovered, flex_picks}} or None without
    a roster. Picks not in the roster are ignored, not guessed at.
    """
    if roster is None:
        return None
    from roster import ROLES
    out = {}
    for side in ("blue", "red"):
        covered, flex = set(), 0
        for game in series.games:
            for cid in game.team_picks(side):
                if cid not in roster:
                    continue
                roles = roster.get(cid)["roles"]
                covered.update(roles)
                if len(roles) > 1:
                    flex += 1
        out[side] = {
            "covered": [r for r in ROLES if r in covered],
            "uncovered": [r for r in ROLES if r not in covered],
            "flex_picks": flex,
        }
    return out
