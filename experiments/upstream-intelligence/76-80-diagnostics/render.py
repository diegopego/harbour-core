"""Render an installed response without changing its evidence."""
import json
import sys


def render(page):
    lines = ["perfil | local | regra | primeiro elo | alternativas | evidência | ação"]
    profile = page["profile"]
    if page["schema"] == "hbci.rename":
        lines.append(" | ".join(map(str, (profile, page.get("location", page.get("unit")),
            page.get("rule", page["decision"]), page["first_missing"], page.get("alternatives", []),
            page.get("evidence", page.get("declaration")), page.get("action", "Recompile")))))
        return "\n".join(lines)
    events = {}
    for row in page["rows"]:
        fact = row["evidence"]
        if row["kind"] != "observed":
            continue
        events[fact["sequence"]] = fact
        lines.append(" | ".join(map(str, (profile, fact["line"], "dispatch." + fact["selector"],
            row["first_missing"], [row["occurrence_candidates"], row["declaration_candidates"]],
            (fact["sequence"], fact["site"], fact["frame"], fact["body"]),
            "Confira o vínculo físico e o produto"))))
    lines.append("Árvore da sessão " + str(page["entry"].get("scope", {}).get("session")))
    levels = {}
    for seq, fact in sorted(events.items()):
        parent = fact["parent"]
        levels[seq] = levels.get(parent, -1) + 1
        prefix = f"[pai {parent} fora da página] " if parent and parent not in events else ""
        lines.append("  " * levels[seq] + prefix + f"{seq} {fact['frame']} → {fact['body']}")
    if page["next_offset"] is not None:
        lines.append("Página incompleta")
    return "\n".join(lines)


if __name__ == "__main__":
    print(render(json.load(sys.stdin)))
