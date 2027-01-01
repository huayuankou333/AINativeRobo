"""Plan handoffs or find affected stages. No state writes, no execution or sign-off."""

import argparse
import json
from pathlib import Path

GRAPH = Path(__file__).resolve().parents[1] / "references" / "flow.json"


def index(data):
    if data["version"] != 1:
        raise ValueError("unsupported flow schema")
    nodes = {node["id"]: node for node in data["stages"]}
    routes = data["routes"]
    if not nodes or len(nodes) != len(data["stages"]) or set(nodes) & set(routes):
        raise ValueError("empty graph, duplicate stage or ambiguous alias")
    if set(routes.values()) - set(nodes):
        raise ValueError("unknown route target")
    ordered = {}
    active = set()

    def visit(key):
        if key in ordered:
            return
        if key in active or key not in nodes:
            raise ValueError("cycle or missing dependency: " + key)
        node = nodes[key]
        if (
            node["skill"] != "nl2hw-" + key
            or not node["output"].strip()
            or not node["title"].strip()
            or len(set(node["needs"])) != len(node["needs"])
        ):
            raise ValueError("invalid stage: " + key)
        active.add(key)
        for dep in node["needs"]:
            visit(dep)
        active.remove(key)
        ordered[key] = node

    for key in nodes:
        visit(key)
    return ordered, routes


def select(nodes, target, impact=False, available=()):
    if target not in nodes or set(available) - set(nodes):
        raise ValueError("unknown stage")
    if impact and available:
        raise ValueError("impact cannot skip affected stages")
    selected = set()
    if impact:
        for key, node in nodes.items():
            if key == target or selected.intersection(node["needs"]):
                selected.add(key)
    else:

        def include(key):
            if key in available or key in selected:
                return
            selected.add(key)
            for dep in nodes[key]["needs"]:
                include(dep)

        include(target)
    return [node for key, node in nodes.items() if key in selected]


def main():
    nodes, routes = index(json.loads(GRAPH.read_text(encoding="utf-8")))
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("mode", choices=["plan", "impact"])
    cli.add_argument("target", choices=[*nodes, *routes])
    cli.add_argument(
        "--available",
        action="append",
        default=[],
        choices=list(nodes),
        help="plan only: reuse this input and skip its upstream path",
    )
    cli.add_argument("--json", action="store_true")
    args = cli.parse_args()
    if args.mode == "impact" and (args.available or args.target in routes):
        cli.error("impact needs a changed stage, without --available")
    result = select(
        nodes,
        routes.get(args.target, args.target),
        args.mode == "impact",
        args.available,
    )
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        for node in result:
            print(f"{node['skill']:<24} {node['title']} → {node['output']}")
            if node.get("r1"):
                print("  R1 | " + node["r1"])


if __name__ == "__main__":
    main()
