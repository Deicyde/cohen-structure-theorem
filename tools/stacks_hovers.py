#!/usr/bin/env python3
"""Add the token hovers of the cards that link to the formalization of the Stacks project.

The cards of Section 6 show excerpts of the formalization of the Stacks project by Axiom
Math. That library is not a dependency of TauCeti: it has its own Lean toolchain and its
own Mathlib. So its hovers are cut from a Verso build of that library itself, at the commit
pinned in informal/proofsteps.json, and merged into pdf-overlay/verso.json beside the
hovers of the TauCeti build, which tools/mathlib_hovers.py writes. Run that tool first when
an excerpt of TauCeti or Mathlib has changed.

Nothing is built here. The workspace must already hold the literate pages of the linked
modules (`lake build :literateHtml`, with those modules listed in its literate.toml).

The Verso release of that library's toolchain writes a hover's docstring as rendered HTML,
where the release that TauCeti uses writes the docstring's own text. The viewer expects the
text, so this tool reads those hover entries itself and turns the HTML back into the plain
Markdown that the viewer shows.
"""
from __future__ import annotations

import argparse
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[1]
PACKAGE = "stacks"
VOID_TAGS = frozenset({"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta",
                       "source", "track", "wbr"})
HEADINGS = frozenset({"h1", "h2", "h3", "h4", "h5", "h6"})


class Hover(HTMLParser):
    """One hover entry: `code` elements for the signature, then a `div.docstring` of rendered HTML."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.signature = []
        self.doc = []
        self.code = 0          # open `code` elements outside the docstring
        self.depth = 0         # open elements inside the docstring, the `div` included
        self.pre = 0
        self.inline = None     # the text of an inline `code` element being read
        self.lists = []        # for each open list, the number of its next item, or None for a bullet

    def handle_starttag(self, tag, attrs):
        if tag in VOID_TAGS:
            if tag == "br" and self.depth:
                self.doc.append("\n")
            return
        if not self.depth:
            if tag == "div" and "docstring" in (dict(attrs).get("class") or "").split():
                self.depth = 1
            elif tag == "code":
                self.code += 1
            return
        self.depth += 1
        if tag == "pre":
            self.pre += 1
            self.doc.append("\n\n```\n")
        elif tag == "code" and not self.pre:
            self.inline = []
        elif tag == "strong":
            self.doc.append("**")
        elif tag == "em":
            self.doc.append("*")
        elif tag in ("ul", "ol"):
            if not self.lists:
                self.doc.append("\n\n")
            self.lists.append(1 if tag == "ol" else None)
        elif tag == "li" and self.lists:
            number = self.lists[-1]
            self.doc.append("\n" + "  " * (len(self.lists) - 1) + ("- " if number is None else f"{number}. "))
            if number is not None:
                self.lists[-1] = number + 1
        elif tag in HEADINGS or tag == "p" and not self.lists:
            self.doc.append("\n\n")

    def handle_endtag(self, tag):
        if tag in VOID_TAGS:
            return
        if not self.depth:
            if tag == "code" and self.code:
                self.code -= 1
            return
        self.depth -= 1
        if tag == "pre" and self.pre:
            self.pre -= 1
            self.doc.append(("" if self.doc and self.doc[-1].endswith("\n") else "\n") + "```\n\n")
        elif tag == "code" and self.inline is not None:
            text, self.inline = "".join(self.inline), None
            fence = "`" * (max(map(len, re.findall("`+", text)), default=0) + 1)
            pad = " " if text.startswith("`") or text.endswith("`") else ""
            self.doc.append(fence + pad + text + pad + fence if text.strip() else text)
        elif tag == "strong":
            self.doc.append("**")
        elif tag == "em":
            self.doc.append("*")
        elif tag in ("ul", "ol") and self.lists:
            self.lists.pop()
            self.doc.append("\n\n" if not self.lists else "")
        elif tag in HEADINGS or tag == "p" and not self.lists:
            self.doc.append("\n\n")

    def handle_data(self, data):
        if self.inline is not None:
            self.inline.append(data)
        elif self.depth:
            self.doc.append(data)
        elif self.code:
            self.signature.append(data)


def hover_entry(html):
    """`{signature, doc}` of one entry of the build's hover table, the docstring as Markdown text."""
    if not isinstance(html, str):
        return None
    parser = Hover()
    parser.feed(html)
    parser.close()
    lines = [line.rstrip() for line in "".join(parser.doc).split("\n")]
    doc = re.sub(r"\n{3,}", "\n\n", "\n".join(lines)).strip()
    out = {"signature": "".join(parser.signature).strip(), "doc": doc}
    return {key: text for key, text in out.items() if text} or None


def reread_hovers(verso, value, pages):
    """Replace the hover entries of one extraction by this module's reading of the build's table."""
    table = json.loads((pages / verso.DOCS_NAME).read_text(encoding="utf-8"))
    value["hovers"] = {key: hover_entry(table.get(key)) or entry for key, entry in value["hovers"].items()}
    return value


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


def checked_workspace(work, pin, modules):
    """Refuse a workspace that is not the pinned revision, or whose linked sources were edited."""
    head = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=work, text=True).strip()
    if head != pin["commit"]:
        raise ValueError("the Stacks workspace is not at the pinned revision")
    for module in modules:
        relative = module.replace(".", "/") + ".lean"
        pinned = subprocess.check_output(["git", "show", pin["commit"] + ":" + relative], cwd=work)
        if (work / relative).read_bytes() != pinned:
            raise ValueError("Stacks source changed: " + module)


def merged(verso, value, extra, pin):
    """The committed hovers with this library's statements replaced by `extra`."""
    prefix = pin["url"] + "/blob/"
    value["statements"] = {target: runs for target, runs in value["statements"].items()
                           if not target.startswith(prefix)}
    verso.merge_statements(value, extra)
    value["build"].setdefault("dependencies", {})[pin["url"]] = pin["commit"]
    return value


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--formal-companion", required=True, type=Path)
    parser.add_argument("--stacks-project", required=True, type=Path,
                        help="a checkout of the pinned revision with its literate pages built")
    args = parser.parse_args()
    producer = args.formal_companion.resolve()
    work = args.stacks_project.resolve()
    sys.path.insert(0, str(producer / "templates/overlay/runtime/tools"))
    import verso_extract as verso

    pin = json.loads((ROOT / "informal/proofsteps.json").read_text())["dependencies"][PACKAGE]
    entries = verso.bundle_entries(ROOT / "pdf-overlay/annotations.bundle.json")
    selected = [(path, dict(annotation, object=[end for end in annotation.get("object", [])
                                                if isinstance(end, dict) and end.get("uri") == pin["url"]]))
                for path, annotation in entries]
    ends = [end for _, annotation in selected for end in annotation["object"] if verso.snippet_text(end)]
    if not ends:
        raise ValueError("no card links to the Stacks formalization")
    if any(end.get("version") != pin["commit"] for end in ends):
        raise ValueError("a card pins another revision of the Stacks formalization")
    modules = sorted({end["location"]["module"] for end in ends})
    checked_workspace(work, pin, modules)
    pages = work / ".lake/build/literate-html"
    absent = [module for module in modules if not (pages / verso.module_page(module)).is_file()]
    if absent:
        raise ValueError("no literate page for " + ", ".join(absent))

    extra = reread_hovers(verso, verso.extract_pages(pages, selected)[0], pages)
    # Without the build's line metadata the extractor matches an excerpt by its text, which
    # must then be unique on the page. It is the fallback for a range that the metadata
    # gives to no single declaration.
    with tempfile.TemporaryDirectory(prefix="cohen-stacks-hovers-") as scratch:
        plain = Path(scratch) / "pages"
        shutil.copytree(pages, plain)
        fallback = verso.extract_pages(plain, uncovered(verso, extra, selected))[0]
        verso.merge_statements(extra, reread_hovers(verso, fallback, pages))
    value = merged(verso, json.loads((ROOT / "pdf-overlay/verso.json").read_text()), extra, pin)

    problems = verso.committed_problems(value)
    stale = verso.unpinned(value, entries)
    if problems or stale:
        raise ValueError("; ".join([*problems, *([stale] if stale else [])]))
    value, joined = verso.joined(value, entries)
    missing = [end["location"].get("declaration") or f'{end["location"]["module"]}:{end["location"]["lines"][0]}'
               for _, annotation in uncovered(verso, value, entries) for end in annotation["object"]]
    if missing or joined["dropped"]:
        raise ValueError("missing or stale hover statements: " + ", ".join(missing))
    verso.write_out(ROOT / "pdf-overlay/verso.json", verso.dumps_lines(value))
    print(json.dumps({"stacks_cards": len(ends), "stacks_modules": len(modules),
                      "statements": sum(map(len, value["statements"].values())),
                      "hovers": len(value["hovers"]), "dropped": joined["dropped"]}, indent=2))


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, KeyError, StopIteration, subprocess.CalledProcessError) as error:
        raise SystemExit(str(error)) from error
