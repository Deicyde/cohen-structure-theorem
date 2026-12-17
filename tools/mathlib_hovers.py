#!/usr/bin/env python3
"""Build the PDF cards' Mathlib token hovers with TauCeti's pinned Verso workspace.

Uses the producer's code-only page adapter and dependency-aware hover exporter.
Only compiled rendering inputs under .lake/build are rewritten; Lean sources,
dependency pins, and the PDF are unchanged.

Cards that link to a pinned library outside TauCeti's build keep the hovers already
committed for them; tools/package_hovers.py writes those.
"""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[1]
NS = "org.mathlib-initiative.formal-companion.overlay"


def run(argv, work, *, heavy=False):
    """Run an argument list, with restrained resource priority for Lean builds."""
    command = ["nice", "-n", "10", "ionice", "-c3", *argv] if heavy else argv
    env = {**os.environ, "LEAN_NUM_THREADS": os.environ.get("LEAN_NUM_THREADS", "8")}
    subprocess.run(command, cwd=work, env=env, check=True)


def uncovered(verso, value, entries):
    """Each annotation's Lean excerpts that have no token hover yet."""
    rows = []
    for path, annotation in entries:
        ends = [end for end in annotation.get("object", []) if verso.snippet_text(end)
                and not any(len(run) > 2 and run[2] is not None
                            for runs in value["statements"].get(verso.card_target(end), []) for run in runs)]
        if ends:
            rows.append((path, dict(annotation, object=ends)))
    return rows


def foreign_pins():
    """Pinned libraries that TauCeti's build does not contain, as {repository: commit}."""
    packages = json.loads((ROOT / "informal/proofsteps.json").read_text()).get("dependencies", {})
    return {pin["url"]: pin["commit"] for name, pin in packages.items() if name != "mathlib"}


def keep_foreign(verso, value, entries, pins, committed):
    """Carry over the committed statements of the cards that link to a library in `pins`.

    A statement is kept only if it is still the excerpt of a card that pins the recorded commit.
    """
    cards = {(target, text) for _path, end, target, text in verso.bundle_cards(entries)
             if pins.get(end.get("uri")) == end.get("version")}
    for url, commit in pins.items():
        if committed.get("build", {}).get("dependencies", {}).get(url) != commit:
            continue
        kept = {}
        for target, alternatives in committed["statements"].items():
            current = [runs for runs in alternatives if (target, "".join(run[1] for run in runs)) in cards]
            if target.startswith(url + "/blob/" + commit + "/") and current:
                kept[target] = current
        if not kept:
            continue
        used = {str(run[2]) for alternatives in kept.values() for runs in alternatives for run in runs
                if len(run) > 2 and run[2] is not None}
        verso.merge_statements(value, {"hovers": {key: committed["hovers"][key] for key in sorted(used, key=int)},
                                       "statements": kept})
        value["build"].setdefault("dependencies", {})[url] = commit


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--formal-companion", required=True, type=Path)
    parser.add_argument("--verso-project", required=True, type=Path)
    args = parser.parse_args()
    producer = args.formal_companion.resolve()
    work = args.verso_project.resolve()
    sys.path.insert(0, str(producer / "scripts"))
    from informalize.verso_host import code_only_map
    sys.path.insert(0, str(producer / "templates/overlay/runtime/tools"))
    import verso_extract as verso

    declaration_data = json.loads((ROOT / "informal/declarations.json").read_text())
    library = declaration_data["library"]
    head = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=work, text=True).strip()
    if head != library["commit"]:
        raise ValueError("Verso workspace is not at the pinned TauCeti revision")
    references = [r for r in declaration_data["references"] if r.get("package") == "mathlib"]
    pins = {(r["repo"], r["commit"]) for r in references}
    if len(pins) != 1:
        raise ValueError("expected one pinned Mathlib repository")
    repo, commit = pins.pop()
    repo = "https://" + repo
    manifest = json.loads((work / "lake-manifest.json").read_text())
    package = next(p for p in manifest["packages"] if p["name"] == "mathlib")
    if package["rev"] != commit or verso.dependency_uri(package["url"]) != repo:
        raise ValueError("Verso workspace moved the pinned Mathlib dependency")
    mathlib = work / manifest.get("packagesDir", ".lake/packages") / "mathlib"
    head = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=mathlib, text=True).strip()
    if head != commit:
        raise ValueError("Mathlib checkout is not at its pinned revision")

    entries = verso.bundle_entries(ROOT / "pdf-overlay/annotations.bundle.json")
    ends = [end for _, annotation in entries for end in annotation.get("object", [])
            if end.get("uri") == repo and verso.snippet_text(end)]
    modules = sorted({end["location"]["module"] for end in ends})
    for module in modules:
        relative = module.replace(".", "/") + ".lean"
        pinned = subprocess.check_output(["git", "show", commit + ":" + relative], cwd=mathlib)
        if (mathlib / relative).read_bytes() != pinned:
            raise ValueError("Mathlib source changed: " + module)

    run(["lake", "build", ":literateHtml"], work, heavy=True)
    run(["lake", "build", *["+" + module + ":literate" for module in modules]], work, heavy=True)
    build = work / ".lake/build/overlay-mathlib-hovers"
    build.mkdir(parents=True, exist_ok=True)
    mapping = build / "original-modules.tsv"
    mapping.write_text("".join(
        f"{module}\t{work / '.lake/build/literate' / (module.replace('.', '/') + '.json')}\t{mathlib}\n"
        for module in modules))
    inputs = code_only_map(mapping, build / "inputs")
    config = build / "literate.toml"
    config.write_text("show_docstrings = false\n")
    pages = build / "pages"
    run(["lake", "env", str(work / ".lake/packages/verso/.lake/build/bin/verso-literate-html"),
         str(pages), str(inputs), str(config)], work, heavy=True)

    value, counts = verso.extract_pages(work / ".lake/build/literate-html", entries,
                                        commit=library["commit"], dependency_pages={repo: pages})
    # The extractor finds no anchor for a declaration written `instance (priority := low) name`.
    # Without the build's line metadata it matches an excerpt by its text, which must be unique.
    plain = build / "library-pages"
    shutil.rmtree(plain, ignore_errors=True)
    shutil.copytree(work / ".lake/build/literate-html", plain)
    verso.merge_statements(value, verso.extract_pages(plain, uncovered(verso, value, entries))[0])
    foreign = foreign_pins()
    committed = ROOT / "pdf-overlay/verso.json"
    if foreign and committed.is_file():
        keep_foreign(verso, value, entries, foreign, json.loads(committed.read_text()))
    counts["statements"] = sum(map(len, value["statements"].values()))
    problems = verso.committed_problems(value)
    stale = verso.unpinned(value, entries)
    if problems or stale:
        raise ValueError("; ".join([*problems, *([stale] if stale else [])]))
    value, joined = verso.joined(value, entries)
    bare = [end for _, annotation in uncovered(verso, value, entries) for end in annotation["object"]]
    missing = [end["location"].get("declaration") or f'{end["location"]["module"]}:{end["location"]["lines"][0]}'
               for end in bare if end.get("uri") not in foreign]
    if missing or joined["dropped"]:
        raise ValueError("missing or stale hover statements: " + ", ".join(missing))
    verso.write_out(ROOT / "pdf-overlay/verso.json", verso.dumps_lines(value))
    print(json.dumps({"mathlib_cards": len(ends), "mathlib_modules": len(modules),
                      "hovers": len(value["hovers"]), **counts, "dropped": joined["dropped"],
                      "left_for_package_hovers": len(bare) - len(missing)},
                     indent=2))


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, KeyError, StopIteration, subprocess.CalledProcessError) as error:
        raise SystemExit(str(error)) from error
