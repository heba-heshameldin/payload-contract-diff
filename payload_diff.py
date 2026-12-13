"""Compare observed JSON types and field paths, ignoring scalar values."""
import argparse
import json
from collections import defaultdict
from decimal import Decimal
import sys


def unique(pairs):
    obj = dict(pairs)
    if len(obj) != len(pairs):
        raise ValueError("duplicate object key")
    return obj


def reject(_):
    raise ValueError("non-standard JSON number")


def load(path):
    with open(path, encoding="utf-8-sig") as stream:
        return json.load(stream, object_pairs_hook=unique, parse_constant=reject, parse_float=Decimal)


def shape(value):
    paths = defaultdict(set)
    def visit(node, path):
        kind = {dict: "object", list: "array", bool: "boolean", str: "string",
                int: "number", float: "number", Decimal: "number", type(None): "null"}[type(node)]
        paths[path].add(kind)
        if isinstance(node, dict):
            for name, child in node.items():
                visit(child, path + "[" + json.dumps(name) + "]")
        elif isinstance(node, list):
            for child in node:
                visit(child, path + "[*]")
    visit(value, "$")
    return paths


def diff(before, after):
    left, right = shape(before), shape(after)
    changes = []
    for path in sorted(left.keys() | right.keys()):
        old, new = sorted(left.get(path, ())), sorted(right.get(path, ()))
        if old != new:
            kind = "added" if not old else "removed" if not new else "type_changed"
            changes.append(dict(path=path, kind=kind, before=old, after=new))
    return changes


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("baseline")
    parser.add_argument("candidate")
    parser.add_argument("--fail-on", choices=["any", "risk", "never"], default="any")
    args = parser.parse_args()
    try:
        changes = diff(load(args.baseline), load(args.candidate))
    except (OSError, ValueError, RecursionError) as exc:
        parser.error(str(exc))
    print(json.dumps(changes, indent=2))
    return int(any(args.fail_on == "any" or (args.fail_on == "risk" and c["kind"] != "added")
                   for c in changes))


if __name__ == "__main__":
    sys.exit(main())
