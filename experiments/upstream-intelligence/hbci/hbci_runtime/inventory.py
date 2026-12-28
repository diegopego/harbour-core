"""Passive inventory. File classification does not establish project membership."""
from collections import Counter, defaultdict
import os
from pathlib import Path
import subprocess

EXTENSIONS = {".prg", ".ch", ".hbp", ".hbc", ".hbm", ".c", ".h"}
DESCRIPTORS = {".hbp", ".hbc", ".hbm"}
GENERATED = {".hbmk", "__pycache__", "obj", "build", "dist"}
AUXILIARY = {"test", "tests", "example", "examples", "demo", "demos", "samples"}


def source_paths(root):
    if (root / ".git").exists():
        result = subprocess.run(["git", "-C", str(root), "ls-files", "-z", "--cached",
                                 "--others", "--exclude-standard"], check=True,
                                capture_output=True, timeout=30)
        return sorted({Path(os.fsdecode(p)) for p in result.stdout.split(b"\0") if p}), "git"
    paths = []
    for folder, dirs, files in os.walk(root, followlinks=False):
        dirs[:] = sorted(name for name in dirs if name != ".git")
        paths.extend((Path(folder) / name).relative_to(root) for name in files)
    return sorted(paths), "filesystem"


def classify(parts):
    top, *rest = parts
    parents = set(rest[:-1])
    if top == "MAPA-HARBOUR":
        return None, "mapa de documentação"
    if top == "experiments":
        return None, "experimentos"
    if parents & GENERATED or parts in (("include", "hbverbld.h"),):
        return None, "gerados"
    if top == "3rd" or parents & {"3rd", "vendor", "vendored", "third_party"}:
        return None, "dependências vendorizadas"
    if top in ("contrib", "utils", "extras") and parents & AUXILIARY:
        return top + "/testes-e-exemplos", None
    return top if rest else "(raiz)", None


def scan(root, details=False):
    if not root.is_dir():
        raise ValueError("diretório do projeto indisponível")
    paths, basis = source_paths(root)
    families, excluded = defaultdict(Counter), defaultdict(Counter)
    descriptors, omissions = [], []
    total = Counter()
    for path in paths:
        suffix = path.suffix.lower()
        if suffix not in EXTENSIONS:
            continue
        target = root / path
        family, reason = classify(path.parts)
        if not reason and (target.is_symlink() or not target.resolve().is_relative_to(root)):
            reason = "link simbólico ou caminho externo"
        if not reason and not target.is_file():
            reason = "arquivo ausente"
        total[suffix] += 1
        if reason:
            excluded[reason][suffix] += 1
            if details:
                omissions.append(dict(path=str(path), reason=reason))
            continue
        families[family][suffix] += 1
        if suffix in DESCRIPTORS:
            descriptors.append(dict(path=str(path), family=family, type=suffix[1:]))
    return dict(basis=basis, discovered=dict(total), families=dict(families), excluded=dict(excluded),
                descriptors=descriptors, **(dict(omissions=omissions) if details else {}))
