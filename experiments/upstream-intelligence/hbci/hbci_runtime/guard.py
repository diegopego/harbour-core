"""Wire contract for a single structural call. No authentication or value proof."""
import hashlib
import json
import re
import sys

VERSION = "call-relations/2"
CHILD = ("assigned", "argument", "left", "right")
COMPLETE = dict(destination=None, arguments=None, push=None, formal=None, receiver=None,
                execution="not-observed", returns=None, consumer=None, value="data-dependence")


def checksum(page):
    data = {k: v for k, v in page.items() if k != "checksum"}
    return hashlib.sha256(json.dumps(data, sort_keys=True, allow_nan=False).encode()).hexdigest()


def publish(page):
    page["contract"] = VERSION
    page["checksum"] = checksum(page)
    return page


def require(ok):
    if not ok:
        raise ValueError("inconsistent structural call")


def integer(value, minimum=1):
    require(type(value) is int and value >= minimum)
    return value


def string(value):
    require(isinstance(value, str) and value.strip())
    return value


def array(value, count=None):
    require(isinstance(value, list) and (count is None or len(value) == count))
    return value


def point(site):
    string(site["file"])
    integer(site["line"])
    integer(site["column"])
    require(integer(site["end"]) > integer(site["start"], 0))


def fields(obj, names, optional=""):
    required = set(names.split())
    require(isinstance(obj, dict) and required <= obj.keys() <= required.union(optional.split()))


def validate(page):
    fields(page, "project profile snapshot coverage observed rows next_offset state summary "
                 "diagnostics diagnostics_observed resolution first_missing contract checksum", "context")
    require(page["contract"] == VERSION and page["state"] == "current" and
            page["resolution"] == "observed" and page["coverage"] == "partial" and
            page["next_offset"] is None and page["first_missing"] is None and
            integer(page["diagnostics_observed"], 0) == 0 and page["diagnostics"] == [] and
            integer(page["observed"]) == 1)
    integer(page["snapshot"])
    string(page["project"])
    string(page["profile"])
    s = page["summary"]
    fields(s, "accepted selected eligible discovered excluded refused")
    for key in ("accepted", "selected", "eligible", "discovered", "excluded", "refused"):
        integer(s[key], 0)
    require(0 < s["accepted"] == s["selected"] <= s["eligible"] <= s["discovered"]
            and not s["refused"] and s["excluded"] == s["discovered"] - s["selected"])
    row, = array(page["rows"], 1)
    fields(row, "bindings decision expanded first_missing origin owner owner_id retired selections site "
                "steps token id unit generation recipe transport session execution kind result_use "
                "same_declaration_uses inputs provider consumer_links parameter_slots candidates arguments "
                "returns consumers emissions product_selection data_dependence static_value runtime_value",
                "origins invocation")
    require(row["retired"] is True)
    integer(row["token"])
    array(row["same_declaration_uses"])
    require(row["kind"] == "call" and integer(row["transport"]) in (15, 16) and
            row["execution"] == "not-observed" and row["first_missing"] == COMPLETE
            and row["candidates"] == [])
    for key in ("runtime_value", "static_value", "product_selection", "data_dependence"):
        require(row[key] is None)
    for key in ("session", "unit", "recipe"):
        string(row[key])
    namespace, gen, local = string(row["id"]).split(":")
    require(re.fullmatch("[0-9a-f]{12}", namespace) and gen == str(integer(row["generation"]))
            and re.fullmatch("e[1-9][0-9]*", local))
    prefix = namespace + ":" + gen + ":"
    owner = prefix + "s" + str(integer(row["owner_id"]))
    provider = row["provider"]
    fields(provider, "category identity name parent position static visibility id evidence")
    scope = prefix + "s" + str(integer(provider["identity"]))
    require(provider["id"] == scope and provider["visibility"] == "static"
            and provider["static"] is True and provider["evidence"] == "compiler-symbol-target")
    string(provider["name"])

    def expression(node, expected):
        require(set(node) == {"id", "site", "expanded", "owner", "origin", "decision", "type_code", "bindings"})
        array(node["bindings"])
        key = string(node["id"])
        require(node["owner"] == expected and key.startswith(prefix)
                and re.fullmatch("e[1-9][0-9]*", key[len(prefix):]))
        return key

    emission, = array(row["emissions"], 1)
    fields(emission, "arguments count macro use")
    count = integer(emission["count"])
    use = emission["use"]
    require(emission["macro"] is False and use in ("discard", "result") and use == row["result_use"])
    args = array(row["arguments"], count)
    inputs = array(row["inputs"], count)
    actual = array(emission["arguments"], count)
    slots = array(row["parameter_slots"], count)
    seen = set()
    for pos, (arg, parsed, push, slot) in enumerate(zip(args, inputs, actual, slots), 1):
        fields(parsed, "position role")
        fields(push, "ordinal role token")
        fields(arg, "position expression token formal evidence push_confirmed association first_missing")
        require(integer(parsed["position"]) == integer(push["ordinal"]) == integer(arg["position"]) == pos
                and parsed["role"] == push["role"] == "expression" and arg["push_confirmed"] is True
                and arg["evidence"] == "parser-argument" and arg["first_missing"] == "data-dependence"
                and arg["association"] == "native-push/local-parameter")
        require(integer(push["token"], 0) == integer(arg["token"], 0))
        expression(arg["expression"], owner)
        formal = arg["formal"]
        fields(formal, "category column end file identity initialization line name owner owner_id start id scope")
        point(formal)
        require(integer(formal["identity"]) == integer(slot) and slot not in seen
                and formal["id"] == prefix + str(slot) and formal["scope"] == scope
                and integer(formal["owner_id"]) == provider["identity"] and formal["category"] == "PARAMETER")
        string(formal["name"])
        seen.add(slot)

    returns = array(row["returns"])
    require(returns)
    returned = set()
    for ret in returns:
        require(ret["evidence"] == "parser-return" and ret["first_missing"] == "executed-return")
        fields(ret, "keyword origin expression operands evidence first_missing")
        if ret["keyword"] is not None:
            point(ret["keyword"])
        key = expression(ret["expression"], scope)
        require(key not in returned)
        returned.add(key)
        roles = set()
        for operand in array(ret["operands"]):
            fields(operand, "role expression")
            require(operand["role"] in ("left", "right") and operand["role"] not in roles)
            roles.add(operand["role"])
            expression(operand["expression"], scope)
    parents = array(row["consumers"], int(use == "result"))
    links = array(row["consumer_links"])
    if not parents:
        require(not links)
    if parents:
        parent, = parents
        role = parent["role"]
        if role == "return":
            require(not links and set(parent) == {"role", "keyword", "evidence", "first_missing"}
                    and parent["evidence"] == "parser-return" and parent["first_missing"] == "executed-return")
            point(parent["keyword"])
        else:
            require(role in CHILD and parent["evidence"] == "frontend-child"
                    and parent["first_missing"] == "data-dependence"
                    and (integer(parent["position"], 0) > 0) == (role == "argument"))
            link, = array(links, 1)
            fields(link, "role position parent")
            require(set(parent) == {"role", "position", "expression", "receivers", "evidence", "first_missing"}
                    and link["role"] == role and integer(link["position"], 0) == parent["position"]
                    and link["parent"] == expression(parent["expression"], owner))
            for receiver in array(parent["receivers"], int(role == "assigned")):
                fields(receiver, "role expression")
                require(receiver["role"] == "receiver")
                expression(receiver["expression"], owner)
    require(page["checksum"] == checksum(page))


def usable(page):
    try:
        validate(page)
        return True
    except (ValueError, TypeError, KeyError, RecursionError, OverflowError):
        return False


def unique(pairs):
    result = dict(pairs)
    require(len(result) == len(pairs))
    return result


if __name__ == "__main__":
    try:
        page = json.load(sys.stdin.buffer, object_pairs_hook=unique)
        if usable(page):
            print(page["rows"][0]["id"])
            sys.exit(0)
    except (ValueError, RecursionError, OverflowError):
        pass
    sys.exit(1)
