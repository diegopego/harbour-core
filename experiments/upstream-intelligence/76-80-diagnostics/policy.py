"""Optional post-build gate for one physical call rule per project/profile."""
import argparse
import json
from pathlib import Path
import subprocess
import sys

from migration import compare


def evaluate(args):
    project = args.project.resolve()
    config = json.loads(args.config.read_text())
    if not isinstance(config, list):
        raise ValueError("expected a list of settings")
    settings = {}
    for row in config:
        if not isinstance(row, dict) or set(row) - {
                "project","profile","level","unit","name","require_coverage","existing","baseline","exceptions"}:
            raise ValueError("unknown option")
        key = (row["project"], row["profile"])
        if (not isinstance(key[0], str) or str(Path(key[0]).resolve()) != key[0]
                or not isinstance(key[1], str) or not key[1] or key in settings
                or row["level"] not in ("off","audit","warn","block")
                or row.get("existing", "allow") not in ("allow", "check")
                or type(row.get("require_coverage", False)) is not bool):
            raise ValueError("invalid or duplicate setting")
        settings[key] = row
    rule = settings.get((str(project), args.profile), {"level":"off"})
    level = rule["level"]
    if level == "off":
        return 0, dict(level=level)
    name, unit = rule["name"], rule["unit"]
    if not (isinstance(name, str) and name
            and isinstance(unit, str) and (project/unit).resolve().is_relative_to(project)
            and Path(unit).suffix.lower() == ".prg"):
        raise ValueError("invalid rule")
    command = [args.cli, "--project", project, "--profile", args.profile, "--state-dir", args.state,
               "audit", "--unit", unit, "--name="+name]
    try:
        result = subprocess.run(command, capture_output=True, check=True)
        page = json.loads(result.stdout)
        if (page["schema"] != "hbci.audit" or page["version"] != 1 or page["profile"] != args.profile
                or page["project"] != str(project) or not isinstance(page["gaps"], list)
                or page.get("observed", 0) != len(page["rows"])
                or (page.get("scope") and (page.get("requested_name") != name or page["rule"] != page["scope"]["rule"]
                    or page["scope"]["unit"] != str((project/unit).resolve().relative_to(project))))):
            raise ValueError("incompatible response")
    except (OSError, subprocess.SubprocessError, ValueError, TypeError, KeyError) as error:
        detail = error.stderr.decode(errors="replace") if isinstance(error, subprocess.CalledProcessError) else str(error)
        return 5, dict(error="tool", detail=detail)
    delta = compare(page, rule.get("baseline"), rule.get("exceptions", []))
    denied = {"new"}
    if rule.get("existing") == "check":
        denied.add("existing")
    violations = [r["site"] for r in delta["changes"] if r["status"] in denied]
    review = [r["site"] for r in delta["changes"] if r["status"] == "review"]
    unavailable = bool(page["gaps"] or delta["invalid"] or review or page.get("coverage") == "partial")
    # A never certifies the complete program. Coverage here is limited to
    # the named physical call inventory of one generation.
    code = 0
    if level == "block":
        if delta["invalid"] or review or (rule.get("require_coverage") and unavailable):
            code = 3
        elif violations:
            code = 1
    return code, dict(level=level, audit=page, migration=delta, violations=violations, review=review,
                      certification="unavailable" if unavailable else "physical_inventory_only")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("config", type=Path)
    parser.add_argument("project", type=Path)
    parser.add_argument("profile")
    parser.add_argument("state")
    parser.add_argument("--cli", default="hbci")
    try:
        code, response = evaluate(parser.parse_args())
    except (ValueError, OSError, KeyError, TypeError, AttributeError) as error:
        code, response = 2, dict(error="configuration", detail=str(error))
    if response.get("level") == "warn":
        print("HBCI", len(response["violations"]), "novas ocorrências", response["certification"], file=sys.stderr)
    print(json.dumps(response, ensure_ascii=False))
    sys.exit(code)
