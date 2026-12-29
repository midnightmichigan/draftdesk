import sys
sys.path.insert(0, "src")
from roster import Roster, RosterError, ROLES

def main():
    r = Roster.load()
    assert len(r) == 40, f"demo roster has 40 champions, got {len(r)}"
    for role in ROLES:
        assert len(r.by_role(role)) >= 8, f"role {role} needs >= 8 champions"
    assert r.name("amara") == "Amara"
    assert "amara" in r and "nope" not in r
    # flex picks appear in both roles
    assert "bruna" in r.by_role("top") and "bruna" in r.by_role("support")
    # remaining_by_role removes fearless-excluded and used ids
    rem = r.remaining_by_role({"amara", "dalia"})
    assert "Amara" not in rem["adc"] and "Dalia" not in rem["adc"]
    assert len(rem["adc"]) == len(r.by_role("adc")) - 2
    # validation: duplicate id and unknown role are rejected
    try:
        Roster([{"id": "x", "roles": ["top"]}, {"id": "x", "roles": ["mid"]}])
        raise AssertionError("duplicate id not rejected")
    except RosterError:
        pass
    try:
        Roster([{"id": "y", "roles": ["carry"]}])
        raise AssertionError("unknown role not rejected")
    except RosterError:
        pass
    print("ALL PASS (roster: load, roles, flex, remaining-by-role, validation)")

if __name__ == "__main__":
    main()
