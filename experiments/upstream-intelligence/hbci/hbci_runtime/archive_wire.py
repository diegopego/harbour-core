"""Explicit transport for singular v4 archive pages. Validate on BOTH sides."""
import json
import sys

from guard import unique, require
from product_guard import validate


def convert(page, encode):
    row, = page["rows"]
    s = row["product_selection"]
    require(page["version"] == 4 and s["kind"] == "archive")
    for selection in (s, *row["archive_candidates"]):
        for obj, key in ((selection["member"], "tag"), (selection.get("anchor"), "size")):
            if obj is None:
                continue
            value = obj[key]
            if encode:
                require(type(value) is int)
                obj[key] = str(value)
            else:
                require(type(value) is str and str(int(value)) == value)
                obj[key] = int(value)
    return page


if __name__ == "__main__":
    mode, project, state, profile, build, *where = sys.argv[1:]
    data = json.load(sys.stdin, object_pairs_hook=unique)
    if mode == "unpack":
        require(set(data) == {"contract", "page"} and data["contract"] == "archive-decimal/1")
        data = convert(data["page"], False)
    else:
        require(mode == "pack")
    validate(data, project, state, profile, build, where)
    if mode == "pack":
        data = dict(contract="archive-decimal/1", page=convert(data, True))
    print(json.dumps(data, allow_nan=False))
