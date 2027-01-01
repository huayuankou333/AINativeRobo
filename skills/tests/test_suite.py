"""Offline tests for the portable skill suite and legacy authoring CLI."""

import json
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HUB = ROOT / "nl2hardware-builder"
sys.path.insert(0, str(HUB / "scripts"))
import flow


def invoke(tool, *args, success=True):
    p = subprocess.run(
        [
            sys.executable,
            "-B",
            "-X",
            "utf8",
            str(HUB / "scripts" / tool),
            *map(str, args),
        ],
        capture_output=True,
        encoding="utf8",
    )
    if (p.returncode == 0) != success:
        raise AssertionError((p.returncode, p.stdout, p.stderr))
    return p.stdout


def ids(mode, target, *args):
    return [
        s["id"] for s in json.loads(invoke("flow.py", mode, target, *args, "--json"))
    ]


class Suite(unittest.TestCase):
    def test_routes(self):
        product = ids("plan", "product")
        author = ids("plan", "benchmark")
        self.assertEqual(set(product) - set(author), {"production"})
        self.assertEqual(set(author) - set(product), {"oracle", "release"})
        self.assertEqual(ids("plan", "maintenance"), product + ["feedback"])
        self.assertLess(product.index("interaction"), product.index("firmware"))
        self.assertTrue(
            {"mcu", "firmware", "plant", "interaction", "harness"} <= set(product)
        )

    def test_change_and_reuse(self):
        changes = set(ids("impact", "pcb"))
        self.assertTrue(
            {
                "pcb",
                "harness",
                "firmware",
                "integration",
                "verification",
                "release",
                "production",
            }
            <= changes
        )
        self.assertFalse({"mechanical", "brief", "parts"} & changes)
        self.assertEqual(
            ids("plan", "harness", "--available", "pcb", "--available", "mechanical"),
            ["harness"],
        )
        self.assertEqual(
            ids("plan", "harness", "--available", "pcb"),
            ["research", "standards", "brief", "design-reference", "system", "parts", "mechanical", "harness"],
        )
        invoke("flow.py", "impact", "pcb", "--available", "firmware", success=False)
        invoke("flow.py", "plan", "missing-stage", success=False)

    def test_evidence_before_design(self):
        for route in ("product", "benchmark", "maintenance"):
            plan = ids("plan", route)
            self.assertEqual(plan[:3], ["research", "standards", "brief"])
            self.assertLess(plan.index("design-reference"), plan.index("mechanical"))
            self.assertEqual(len(plan), len(set(plan)))
        self.assertEqual(ids("plan", "research"), ["research"])
        self.assertNotIn("design-reference", ids("plan", "pcb"))

    def test_visual_change_and_evidence_reuse(self):
        impacted = set(ids("impact", "design-reference"))
        self.assertTrue({"mechanical", "harness", "verification", "release"} <= impacted)
        self.assertFalse({"pcb", "research", "firmware"} & impacted)
        self.assertEqual(ids("plan", "mechanical", "--available", "parts"),
                         ["research", "standards", "brief", "design-reference", "mechanical"])
        self.assertEqual(ids("plan", "verification", "--available", "integration"),
                         ["research", "standards", "verification"])
        self.assertEqual(ids("plan", "design-reference", "--available", "brief"),
                         ["design-reference"])

    def test_graph_rejects_cycles(self):
        graph = json.loads(flow.GRAPH.read_text("utf8"))
        for bad in ["release", "absent"]:
            graph["stages"][0]["needs"] = [bad]
            with self.assertRaises(ValueError):
                flow.index(graph)

    def test_skill_package(self):
        nodes, _ = flow.index(json.loads(flow.GRAPH.read_text("utf8")))
        names = {s["skill"] for s in nodes.values()} | {HUB.name}
        self.assertEqual(names, {p.parent.name for p in ROOT.glob("*/SKILL.md")})
        for name in names:
            path = ROOT / name
            body = (path / "SKILL.md").read_text("utf8")
            self.assertIn("name: " + name + "\n", body)
            self.assertIn(
                "$" + name + " ", (path / "agents/openai.yaml").read_text("utf8")
            )
            for md in path.rglob("*.md"):
                for link in re.findall(r"\]\(([^)]+)\)", md.read_text("utf8")):
                    dest = (md.parent / link.split("#")[0]).resolve()
                    self.assertIn(ROOT, dest.parents)
                    self.assertTrue(dest.is_file(), str(dest))

    def test_dossier_lifecycle(self):
        with tempfile.TemporaryDirectory() as temp:
            task = Path(temp) / "new case"

            def run(action, *args, **kw):
                return invoke("task.py", action, task, *args, **kw)

            run("init", "--product", "试验灯")
            run("init", "--product", "禁止覆盖", success=False)
            run("probe")
            self.assertTrue((task / "reports/inventory.json").is_file())
            f = task / "task.json"
            d = json.loads(f.read_text("utf8"))
            self.assertEqual(d["product"], "试验灯")
            self.assertEqual(
                json.loads(run("audit", success=False))["status"], "INCOMPLETE"
            )
            run("public-files", success=False)
            d["parts"] = [
                dict(
                    id="fixture",
                    name="dummy",
                    kind="test",
                    datasheet={"V": 3},
                    model="private.json",
                )
            ]
            f.write_text(json.dumps(d), encoding="utf8")
            run("catalog", success=False)
            d["parts"][0]["verified_for_release"] = True
            f.write_text(json.dumps(d), encoding="utf8")
            run("catalog")
            public = task / "public"
            item = json.loads((public / "catalog.json").read_text("utf8"))[0]
            self.assertEqual(set(item), {"id", "kind", "name", "datasheet"})
            first = json.loads(run("public-files"))
            (task / "reports/log.md").write_text("not public")
            self.assertEqual(json.loads(run("public-files")), first)
            (public / "design.md").write_text("changed")
            self.assertNotEqual(
                json.loads(run("public-files"))["sha256"], first["sha256"]
            )
            f.write_text('{"product":"a","product":"b"}')
            run("audit", success=False)


if __name__ == "__main__":
    unittest.main()
