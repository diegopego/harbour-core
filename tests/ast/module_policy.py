"""Classify explicit PRG roots using the compiler's effective module policy."""
from collections import defaultdict
import os

from bindings import resolve


def inventory(work, modules, defines, include, folders=(), private=False, functional=False):
    reports = []
    consumers = defaultdict(set)
    for module in dict.fromkeys(p.resolve(strict=True) for p in modules):
        if module.suffix.lower() != ".prg" or module.name.startswith(("-", "@")):
            raise ValueError("expected .prg root: " + str(module))
        policy = {}
        events = resolve(work, module.parent, module.name, defines, include, extra=folders,
                         policy=policy, private=private, functional=functional)
        report = dict(file=str(module), **policy)
        for source in report.pop("includes"):
            consumers[source].add(str(module))
        if report["mode"] == "ordinary":
            # Only local bindings whose entire observed group belongs to this
            # root. Never export edits into a header or a manual module.
            groups = defaultdict(list)
            for event in events:
                if event.symbol:
                    groups[event.symbol].append(event)
            candidates = []
            for group in groups.values():
                if not all(e.span and e.span[0] == module for e in group):
                    continue
                decl = next((e for e in group if e.kind == b"decl"), None)
                if decl and all(e.name == decl.name for e in group):
                    candidates.append(dict(routine=os.fsdecode(decl.owner), name=os.fsdecode(decl.name),
                                           declarationLine=decl.declaration, slot=decl.owner_slot,
                                           spans=sorted(set(e.span[1:] for e in group))))
            report["localCandidates"] = candidates
        reports.append(report)
    modes = {r["file"]: r["mode"] for r in reports}
    headers = []
    for path, users in sorted(consumers.items()):
        if path in modes:
            # Included PRG roots are shared source too.
            for report in reports:
                if report["file"] == path:
                    report.pop("localCandidates", None)
                    report["includedAsSource"] = True
        headers.append(dict(file=path, consumers=sorted(users),
                            manualConsumers=sorted(u for u in users if modes[u] == "manual")))
    flags = ["-knp" if private else "-kn", "-m"]
    if functional:
        flags.append("-kf3")
    return dict(defines=defines, flags=flags,
                incomplete=True, modules=reports, includes=headers)
