"""Inspect official expansion events independently per recipe."""
from pathlib import Path


def check(open_profile):
    units = ["LeftSide.prg", "RightSide.prg"]
    profiles = {}
    for profile in ("direct", "alternate", "subset"):
        files = units[:1] if profile == "subset" else units
        ask = open_profile(profile, files, profile == "alternate")
        rules = ask("rules", "--name", "ROUTE")
        impact = ask("pp-impact", "--header", "shared.ch", "--line", "13")
        assert not impact["next_offset"] and not rules["next_offset"]
        records = {}
        for module, meta in impact["modules"].items():
            unit = Path(meta["unit"]).name
            actions = [r["action"] for r in rules["rows"] if r["module"] == int(module)]
            assert actions == ["install", "remove", "install", "expand", "release"], actions
            include, event, call = [r for r in impact["rows"] if r["module"] == int(module)]
            assert include["kind"] == "include" and call["position"] == "composite"
            assert event["rule_site"]["line"] == 13 and event["trigger"]["line"] == (4 if unit == units[0] else 5)
            expected = "FIXED" if unit == units[1] else "OTHER" if profile == "alternate" else "TWICE"
            assert call["name"] == expected
            records[unit] = dict(actions=actions, trigger=event["trigger"]["interval"],
                                 rule=event["rule_site"]["interval"], target=call["name"],
                                 origin=call["origin"], module=module)
        assert set(records) == set(files)
        for site in (["shared.ch", "13", "13"], [units[0], "4", "11"], [units[0], "3", "10"]):
            result = ask("rename", "--at", *site, "--to", "nResult")
            assert result["decision"] == "refused" and not result["rows"]
        profiles[profile] = dict(snapshot=impact["snapshot"], records=records,
                                 missing=sorted(set(units) - records.keys()))
    return profiles
