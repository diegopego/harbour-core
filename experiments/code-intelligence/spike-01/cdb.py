import collections
import json
import pathlib
import shlex
import sys

root, listing, raw, log, output, stats = map(pathlib.Path, sys.argv[1:])
tracked = set(listing.read_text().splitlines())
items = json.loads(raw.read_text())
normalize = lambda args: tuple(arg for arg in args[1:] if arg != "-c")
recipes = collections.Counter()
for line in log.read_text(errors="replace").splitlines():
    if line.startswith("gcc ") and " -c " in line:
        recipes[normalize(shlex.split(line))] += 1

groups = collections.defaultdict(set)
generated = []
missing = []
includes = set()
definitions = collections.Counter()
drivers = collections.Counter()
mismatches = []
commands = []
for item in items:
    path = pathlib.Path(item["file"]).relative_to(root).as_posix()
    directory = pathlib.Path(item["directory"])
    argv = shlex.split(item["command"])
    drivers[argv[0]] += 1
    if recipes[normalize(argv)]:
        recipes[normalize(argv)] -= 1
    else:
        mismatches.append(path)
    argv[0] = "/usr/bin/gcc"
    commands.append(dict(file=item["file"], directory=item["directory"], arguments=argv))
    group = "/".join(path.split("/")[:2])
    groups[group].add(path)
    if path not in tracked:
        generated.append(path)
    for target in (directory, root / path):
        if not target.exists():
            missing.append(str(target))
    args = iter(argv[1:])
    for arg in args:
        if arg.startswith("-I"):
            include = arg[2:] or next(args)
            includes.add(str((directory / include).resolve()))
        if arg.startswith("-D"):
            define = arg[2:] or next(args)
            definitions[define] += 1

tracked_c = collections.Counter("/".join(x.split("/")[:2]) for x in tracked if x.endswith(".c"))
counts = collections.Counter(item["file"] for item in items)
products = {k: [s for s in sorted(v) if s not in tracked] for k,v in groups.items()}
stats.write_text(json.dumps(dict(entries=len(items), unique_files=len(counts),
    observed_drivers=drivers, duplicated_paths={str(pathlib.Path(k).relative_to(root)):v for k,v in counts.items() if v>1},
    checked_recipes=sum(1 for _ in items) - len(mismatches), unmatched_intercept=mismatches,
    unmatched_log=[(r,c) for r,c in recipes.items() if c], missing=missing,
    missing_includes=[i for i in sorted(includes) if not pathlib.Path(i).is_dir()],
    include_directories=sorted(includes), defines=definitions, generated=sorted(set(generated)),
    tracked_c=dict(sorted(tracked_c.items())),
    captured_by_group={k:dict(all=len(v), tracked=len(v)-len(products[k])) for k,v in sorted(groups.items())}),
    indent=2))
output.write_text(json.dumps(commands, indent=2))
