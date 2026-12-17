"""Check that the hover tools keep each other's statements in pdf-overlay/verso.json.

The cards link to three builds: TauCeti with Mathlib, the formalization of the Stacks
project, which has its own toolchain, and the repository of Lean proofs of the examples.
tools/mathlib_hovers.py writes the statements of the first, and tools/package_hovers.py
those of each of the others. These tests use the committed bundle and hover file, without
Lean.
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
        cls.stacks = load("cohen_package_hovers", "tools/package_hovers.py")
        cls.entries = verso_extract.bundle_entries(ROOT / "pdf-overlay/annotations.bundle.json")
        cls.committed = json.loads((ROOT / "pdf-overlay/verso.json").read_text(encoding="utf-8"))
        dependencies = json.loads((ROOT / "informal/proofsteps.json").read_text(encoding="utf-8"))["dependencies"]
        cls.pins = {name: dependencies[name] for name in ("stacks", "examples")}
        cls.prefixes = {name: pin["url"] + "/blob/" for name, pin in cls.pins.items()}

    def without_packages(self):
        """The committed file without the statements that the package runs write."""
        value = copy.deepcopy(self.committed)
        value["statements"] = {target: runs for target, runs in value["statements"].items()
                               if not target.startswith(tuple(self.prefixes.values()))}
        for pin in self.pins.values():
            del value["build"]["dependencies"][pin["url"]]
        return value

    def own_statements(self, name):
        return {target: runs for target, runs in self.committed["statements"].items()
                if target.startswith(self.prefixes[name])}

    def test_committed_file_has_statements_of_each_build(self):
        for name, pin in self.pins.items():
            with self.subTest(name):
                own = self.own_statements(name)
                self.assertTrue(own)
                self.assertLess(len(own), len(self.committed["statements"]))
                self.assertEqual(self.committed["build"]["dependencies"][pin["url"]], pin["commit"])
        self.assertEqual(self.tauceti.foreign_pins(),
                         {pin["url"]: pin["commit"] for pin in self.pins.values()})

    def test_every_lean_excerpt_has_hovers(self):
        bare = self.stacks.uncovered(self.verso, self.committed, self.entries)
        self.assertEqual([path for path, _ in bare], [])

    def test_tauceti_run_keeps_the_package_statements(self):
        value = self.without_packages()
        self.tauceti.keep_foreign(self.verso, value, self.entries, self.tauceti.foreign_pins(), self.committed)
        value, counts = self.verso.joined(value, self.entries)
        self.assertEqual(counts["dropped"], 0)
        self.assertEqual(value["build"], self.committed["build"])
        self.assertEqual(resolved(value), resolved(self.committed))
        self.assertEqual(self.verso.committed_problems(value), [])

    def test_tauceti_run_drops_statements_of_another_revision(self):
        for name, pin in self.pins.items():
            with self.subTest(name):
                stale = copy.deepcopy(self.committed)
                stale["build"]["dependencies"][pin["url"]] = "0" * 40
                value = self.without_packages()
                self.tauceti.keep_foreign(self.verso, value, self.entries, self.tauceti.foreign_pins(), stale)
                self.assertFalse(any(target.startswith(self.prefixes[name]) for target in value["statements"]))
                self.assertNotIn(pin["url"], value["build"]["dependencies"])
                other = next(p for n, p in self.pins.items() if n != name)
                self.assertEqual(value["build"]["dependencies"][other["url"]], other["commit"])

    def test_package_run_replaces_only_its_own_statements(self):
        for name, pin in self.pins.items():
            with self.subTest(name):
                own = self.own_statements(name)
                used = {str(run[2]) for alternatives in own.values() for runs in alternatives for run in runs
                        if len(run) > 2 and run[2] is not None}
                extra = {"hovers": {key: self.committed["hovers"][key] for key in used}, "statements": own}
                value = self.stacks.merged(self.verso, copy.deepcopy(self.committed), extra, pin)
                value, counts = self.verso.joined(value, self.entries)
                self.assertEqual(counts["dropped"], 0)
                self.assertEqual(value["build"], self.committed["build"])
                self.assertEqual(resolved(value), resolved(self.committed))


class NewerHoverEntries(unittest.TestCase):
    """The hover table of the Verso release that the Stacks formalization uses."""

    @classmethod
    def setUpClass(cls):
        cls.stacks = load("cohen_package_hovers_entries", "tools/package_hovers.py")

    def test_docstring_is_kept_apart_from_the_signature(self):
        entry = self.stacks.hover_entry(
            '<code>Fin (n : ℕ) : Type</code><span class="sep"></span><div class="docstring">'
            '<p>Natural numbers less than some upper bound.</p><p>A <code>Fin n</code> is a number '
            '<code>i</code> with <code>i &lt; n</code>.</p></div>')
        self.assertEqual(entry, {
            "signature": "Fin (n : ℕ) : Type",
            "doc": "Natural numbers less than some upper bound.\n\nA `Fin n` is a number `i` with `i < n`."})

    def test_entry_without_docstring_has_only_a_signature(self):
        self.assertEqual(self.stacks.hover_entry("<code>Ideal.span (Set.range y) = I</code>"),
                         {"signature": "Ideal.span (Set.range y) = I"})
        self.assertIsNone(self.stacks.hover_entry(None))
        self.assertIsNone(self.stacks.hover_entry('<span class="sep"></span>'))

    def test_lists_code_blocks_and_emphasis_become_markdown(self):
        entry = self.stacks.hover_entry(
            '<code>X.thm :\n  A ∧ B</code><span class="sep"></span><div class="docstring">'
            '<p>Runs <em>tactics</em>, <strong>twice</strong>:</p><pre>example : True := by\n  trivial\n</pre>'
            '<ol><li>If <code>R</code> is a field,\nthen so is it.</li><li><p>With <code>a`b</code></p>'
            '<ul><li>nested</li></ul></li></ol><h1>Head</h1><p>See <a href="x">the docs</a>.</p></div>')
        self.assertEqual(entry["signature"], "X.thm :\n  A ∧ B")
        self.assertEqual(entry["doc"], "\n".join([
            "Runs *tactics*, **twice**:", "", "```", "example : True := by", "  trivial", "```", "",
            "1. If `R` is a field,", "then so is it.", "2. With ``a`b``", "  - nested", "",
            "Head", "", "See the docs."]))

    def test_committed_stacks_hovers_keep_docstrings_out_of_signatures(self):
        value = json.loads((ROOT / "pdf-overlay/verso.json").read_text(encoding="utf-8"))
        pin = json.loads((ROOT / "informal/proofsteps.json").read_text(encoding="utf-8"))["dependencies"]["stacks"]
        used = {str(run[2]) for target, alternatives in value["statements"].items()
                if target.startswith(pin["url"] + "/blob/") for runs in alternatives for run in runs
                if len(run) > 2 and run[2] is not None}
        self.assertTrue(used)
        entries = [value["hovers"][key] for key in used]
        self.assertTrue(any("doc" in entry for entry in entries))
        theorem = [entry for entry in entries
                   if entry.get("signature", "").startswith("IsRegularLocalRing.nonempty_ringEquiv_and_algEquiv")]
        self.assertEqual(len(theorem), 1)
        self.assertTrue(theorem[0]["signature"].endswith("Nonempty (R ≃ₐ[k] MvPowerSeries (Fin d) k)"))
        self.assertIn("(Stacks 0C0S)", theorem[0]["doc"])


if __name__ == "__main__":
    unittest.main()
