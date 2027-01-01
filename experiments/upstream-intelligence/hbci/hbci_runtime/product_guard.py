"""Re-query a single site with the externally verified release before automation."""
import json
from pathlib import Path
import subprocess
import sys

from guard import unique, require


def validate(page, project, state, profile, build, location):
    require(page["schema"] == "hbci.product-provider" and (page["version"], page["origin"]) in (
            (3, "hbmk2_elf_v3"), (4, "hbmk2_archive_v4"))
            and page["state"] == "current"
            and page["build"] == build and page["profile"] == profile
            and page["project"] == str(Path(project).resolve()) and page["observed"] == 1
            and page["resolution"] == "observed" and not page["diagnostics_observed"])
    row, = page["rows"]
    require(row["decision"] == "link-proven" and row["execution"] == "not-observed"
            and row["dispatch"] is None and row["installation"] is None)
    selection, entry = row["product_selection"], row["entry"]
    if selection.get("kind") == "archive":
        definition = selection["definition"]
        mark = selection["anchor"]
        require(page["version"] == 4 and selection["extracted"] is True and not selection["alias"]
                and definition["bind"] == 1 and definition["size"] == entry["final"]["size"]
                and mark["size"] == selection["member"]["tag"] and row["provider_source"] is None)
        address = mark["value"] + definition["value"]
    else:
        address = selection["marker"]["value"]
    require(entry["relative"]["addend"] == entry["final"]["value"] == selection["address"]
            == address and entry["relative"]["offset"] == entry["location"]
            and entry["slot"] == row["symbol"]["slot"] and entry["relocation"]["kind"] == 1
            and selection["definition"]["name"] == selection["symbol"] == entry["elf_symbol"]["name"])
    require(len(location) in (1, 3) and (len(location) == 3 or location[0] == row["id"]))
    argv = [Path(__file__).resolve().with_name("run"), "--project", project, "--state-dir", state,
            "--profile", profile, "product-provider", "--build", build,
            "--id" if len(location) == 1 else "--at", *location]
    actual = json.loads(subprocess.check_output(argv, timeout=90), object_pairs_hook=unique)
    require(json.dumps(actual, sort_keys=True, allow_nan=False) == json.dumps(page, sort_keys=True, allow_nan=False))
    return row["id"]


if __name__ == "__main__":
    try:
        project, state, profile, build, *where = sys.argv[1:]
        print(validate(json.load(sys.stdin.buffer, object_pairs_hook=unique), project, state, profile, build, where))
    except (ValueError, KeyError, TypeError, OSError, RecursionError, subprocess.SubprocessError):
        sys.exit(1)
