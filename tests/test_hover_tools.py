"""Check that the two hover tools keep each other's statements in pdf-overlay/verso.json.

The cards link to two builds: TauCeti with Mathlib, and the formalization of the Stacks
project, which has its own toolchain. Each tool writes the statements of its own build.
These tests use the committed bundle and hover file, without Lean.
"""
from __future__ import annotations

import copy
import importlib.util
import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]


def load(name, relative):
    spec = importlib.util.spec_from_file_location(name, ROOT / relative)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def resolved(value):
    """Each target's statements with hover numbers replaced by the hover entries."""
    def run(item):
        entry = value["hovers"][str(item[2])] if len(item) > 2 and item[2] is not None else None
        return json.dumps([item[0], item[1], entry, *item[3:]], sort_keys=True, ensure_ascii=False)
    return {target: sorted([run(item) for item in runs] for runs in alternatives)
            for target, alternatives in value["statements"].items()}


class HoverTools(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        sys.path.insert(0, str(ROOT / "pdf-overlay/tools"))
        import verso_extract
        cls.verso = verso_extract
        cls.tauceti = load("cohen_mathlib_hovers", "tools/mathlib_hovers.py")
        cls.stacks = load("cohen_stacks_hovers", "tools/stacks_hovers.py")
        cls.entries = verso_extract.bundle_entries(ROOT / "pdf-overlay/annotations.bundle.json")
        cls.committed = json.loads((ROOT / "pdf-overlay/verso.json").read_text(encoding="utf-8"))
        cls.pin = json.loads((ROOT / "informal/proofsteps.json").read_text(encoding="utf-8"))["dependencies"]["stacks"]
        cls.prefix = cls.pin["url"] + "/blob/"

    def without_stacks(self):
        value = copy.deepcopy(self.committed)
        value["statements"] = {target: runs for target, runs in value["statements"].items()
                               if not target.startswith(self.prefix)}
        del value["build"]["dependencies"][self.pin["url"]]
        return value

    def stacks_statements(self):
        return {target: runs for target, runs in self.committed["statements"].items()
                if target.startswith(self.prefix)}

    def test_committed_file_has_statements_of_both_builds(self):
        own = self.stacks_statements()
        self.assertTrue(own)
        self.assertLess(len(own), len(self.committed["statements"]))
        self.assertEqual(self.committed["build"]["dependencies"][self.pin["url"]], self.pin["commit"])
        self.assertEqual(self.tauceti.foreign_pins(), {self.pin["url"]: self.pin["commit"]})

    def test_every_lean_excerpt_has_hovers(self):
        bare = self.stacks.uncovered(self.verso, self.committed, self.entries)
        self.assertEqual([path for path, _ in bare], [])

    def test_tauceti_run_keeps_the_stacks_statements(self):
        value = self.without_stacks()
        self.tauceti.keep_foreign(self.verso, value, self.entries, self.tauceti.foreign_pins(), self.committed)
        value, counts = self.verso.joined(value, self.entries)
        self.assertEqual(counts["dropped"], 0)
        self.assertEqual(value["build"], self.committed["build"])
        self.assertEqual(resolved(value), resolved(self.committed))
        self.assertEqual(self.verso.committed_problems(value), [])

    def test_tauceti_run_drops_statements_of_another_revision(self):
        stale = copy.deepcopy(self.committed)
        stale["build"]["dependencies"][self.pin["url"]] = "0" * 40
        value = self.without_stacks()
        self.tauceti.keep_foreign(self.verso, value, self.entries, self.tauceti.foreign_pins(), stale)
        self.assertFalse(any(target.startswith(self.prefix) for target in value["statements"]))
        self.assertNotIn(self.pin["url"], value["build"]["dependencies"])

    def test_stacks_run_replaces_only_its_own_statements(self):
        own = self.stacks_statements()
        used = {str(run[2]) for alternatives in own.values() for runs in alternatives for run in runs
                if len(run) > 2 and run[2] is not None}
        extra = {"hovers": {key: self.committed["hovers"][key] for key in used}, "statements": own}
        value = self.stacks.merged(self.verso, copy.deepcopy(self.committed), extra, self.pin)
        value, counts = self.verso.joined(value, self.entries)
        self.assertEqual(counts["dropped"], 0)
        self.assertEqual(value["build"], self.committed["build"])
        self.assertEqual(resolved(value), resolved(self.committed))


if __name__ == "__main__":
    unittest.main()
