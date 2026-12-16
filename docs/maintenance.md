# Maintenance

This repository describes `TauCeti.exists_surjective_mvPowerSeries_spanFinrank` in
[TauCeti](https://github.com/TauCetiProject/TauCeti) at commit `37f5e9dce5ac83d2825198ac72d7f5d64eb26c85`.
The current pins and file ownership are recorded in
`informal/informalize.json` and the generated manifests. Regeneration needs
access to formal-companion, which is currently a private repository. Checking
this repository and building its website do not.

## Layout and ownership

```text
informal/ source and curation
    → canonical PDF and markers
    → annotations/ (Literature Links)
    → pdf-overlay/ bundle and hovers
    → site/ → published website
```

`informal/items.json` records statement links and deliberate specializations.
`informal/declarations.json` is the pinned Lean inventory.
`informal/proofsteps.json` records the Lean range behind each marked sentence
or equation. Its hashes protect the excerpts and their enclosing declarations.
`tools/proof_steps.py` exports these links beside the statement links.

The links lead to three libraries, each at a pinned commit: TauCeti, its
Mathlib dependency, and the formalization of the Stacks project by Axiom Math
(`AxiomMath/Stacks`), which Section 6 uses. The last one is not a dependency
of TauCeti. It has its own Lean toolchain and its own Mathlib, and its pin is
recorded only in `informal/proofsteps.json`, under `dependencies.stacks`. All
of its files linked here are in `StacksFrontier`, the part of that library
written by AI agents and not yet reviewed by people. If a link moves to
another part of that library, or the files are reviewed, update the sentence
about this in the README. The text of the paper does not carry it.

The root documents, Makefile, tools, and tests are project-owned. Files listed
in a `GENERATED.json` are producer-owned. The overlay command also manages
`site/index.html`, `pdf-overlay/overlay.config.json`, and its two workflows.
Regenerate through formal-companion when changing shared runtime behavior.

## Build and check

```sh
make check
make pdf
```

Checks require Python 3.11 or later, Git, and Make on Linux or macOS.
The development PDF is `build/pdf/cohen-tauceti.pdf`. Install TeX Live with
`pdflatex`, `latexmk`, Latin Modern, and the packages listed in
`informal/informalize.json`. Install any additional packages the text uses.

A development PDF does not update the annotations. Their coordinates belong to
the exact PDF whose hash they record.

For a release, commit the text and curation first, then build in a fresh
directory:

```sh
SOURCE_COMMIT=$(git rev-parse HEAD)
bash informal/tools/canonical_pdf.sh \
  --source-commit "$SOURCE_COMMIT" build/release
```

This requires Poppler's `pdftotext`, `pdftoppm`, and `pdfinfo` as well as TeX.
It builds twice, checks that the two PDFs have identical bytes, validates the
statement markers, and writes a receipt and proof sheets. Another TeX
installation may produce different bytes. Inspect the PDF and proof sheets,
then commit the markers:

```sh
cp build/release/a/markers.json informal/markers.json
git add informal/markers.json
git commit -m "Record markers for the revised text"
```

Rebuild if any other file under `informal/` changes before the export.

## Export statements and proof steps

Prepare checkouts of TauCeti, of its Mathlib dependency and of the
formalization of the Stacks project at the commits in
`informal/informalize.json` and `informal/proofsteps.json`. Put Mathlib in
`mathlib/` and the formalization of the Stacks project in `stacks/` under one
packages directory. Only the source files are read, so sparse checkouts of the
linked files are enough, and nothing is compiled. Choose a new, versioned URL
for the PDF.

```sh
PRODUCER=/path/to/formal-companion
TAUCETI=/path/to/pinned/TauCeti
PACKAGES=/path/to/packages
PDF_URL=https://example.org/NEW_TAG/cohen-tauceti.pdf

python3 tools/proof_steps.py \
  --formal-companion "$PRODUCER" \
  --library-src "$TAUCETI" \
  --packages-src "$PACKAGES" \
  --build-dir build/release/a \
  --pdf-url "$PDF_URL"
make check
```

The exporter refuses ranges that differ from the pinned sources. A marker
selects a sentence, a clause, or an equation. Most steps have one Lean range;
an explicit helper chain can have several.

## Regenerate hovers

`pdf-overlay/verso.json` supplies token hovers, so readers and CI need no Lean
build. When snippets change, regenerate it from a Verso workspace at the same
TauCeti and Mathlib revisions:

```sh
python3 tools/mathlib_hovers.py \
  --formal-companion "$PRODUCER" \
  --verso-project /path/to/prepared/verso/TauCeti
make check
```

The workspace must contain the matching Verso package. The command refuses
missing or stale snippets. It uses the Linux `nice` and `ionice` commands.
It keeps the statements already committed for the cards of Section 6, which
it cannot build.

The cards of Section 6 show code of the formalization of the Stacks project,
which needs a build of its own. In a checkout of that library at its pinned
commit, add the Verso package at the tag of the library's Lean toolchain, list
the linked modules in a `literate.toml`, and run `lake build :literateHtml`.
The linked modules are those that `informal/proofsteps.json` names with
`"package": "stacks"`. One of them,
`StacksFrontier.RingTheory.SerreIntersection.MixedCharacteristic`, imports much
of the library: with Mathlib from its cache, the build compiles about 2,250
modules of the library, which took 14 minutes on 16 threads, and the workspace
grows to about 16 GB.
Then merge the hovers of those cards into the same file:

```sh
python3 tools/stacks_hovers.py \
  --formal-companion "$PRODUCER" \
  --stacks-project /path/to/prepared/verso/Stacks
make check
```

This command builds nothing. It refuses a workspace at another commit, an
edited source file, and any card left without hovers. The `build` record of
`pdf-overlay/verso.json` names the Verso revision of the TauCeti build only.
The pages of the other library were rendered with the Verso release of its own
toolchain, `v4.37.0-rc1` at the current pin.

## Publish

Publish the canonical PDF as a new immutable release asset before deploying
annotations that refer to it. Keep older assets available. Add the real
published-viewer and versioned-download links near the top of the README;
do not infer a website URL from the source library's repository.

Once the overlay exists, `make site` runs the checks, downloads the released
PDF, verifies its hash, and writes `site/`. Test this from a clean checkout.
Only `site/index.html` is tracked; the rest of `site/` is build output.

The Pages workflow runs the reusable checks on Python 3.11 and 3.13 before
building and deploying. Enable GitHub Pages with GitHub Actions when publishing
on GitHub. Push ready changes to `main`, wait for deployment, and inspect the
published site and its “Verified PDF” status.

The homepage opens the annotated PDF directly, preserving query strings and
page or selection fragments. Use the published URL for review after publication
has been authorized. Documentation-only changes need no new PDF release.
