# The Cohen Structure Theorem

An expository paper on Cohen's structure theorem for complete local rings.
For rings that contain a field, it follows the proof formalized in
[TauCeti](https://github.com/TauCetiProject/TauCeti); the proof of the general
case cites two facts about discrete valuation rings. Statements and selected proof steps link directly to their Lean
counterparts through [Literature Links](https://mathlib-initiative.github.io/literature-links/).

TauCeti does not cover rings that contain no field, so most statements of
the last section link to
[the formalization of the Stacks project](https://github.com/AxiomMath/Stacks)
by Axiom Math. Every worked example is proved in Lean in
[cohen-examples](https://github.com/Deicyde/cohen-examples), and each of its
sentences links to the proof.

**[Read the annotated PDF](https://deicyde.github.io/cohen-structure-theorem/)** ·
[Download the PDF](https://github.com/Deicyde/cohen-structure-theorem/releases/download/v34/cohen-structure-theorem.pdf) ·
[Browse the annotations](annotations/)

| Directory | Contents |
| --- | --- |
| [informal/](informal/) | LaTeX text, notation, and curated statement and proof-step links |
| [annotations/](annotations/) | Exported Literature Links records |
| [pdf-overlay/](pdf-overlay/) | Generated PDF viewer and its data |
| [tools/](tools/) | Project-specific annotation and hover exporters |
| [tests/](tests/) | Tests for source ranges, annotations, and the generated runtime |

## Check and build

On Linux or macOS, use Python 3.11 or later, Git, and Make. No Python packages
or Lean installation are needed:

```sh
make check
make site
```

`make site` downloads the released PDF, verifies its SHA-256, and writes the
website to `site/`.

See [CONTRIBUTING.md](CONTRIBUTING.md) for editing the text and links, and
[the maintenance guide](docs/maintenance.md) for PDF builds and releases.

## License

The text and project code are released under [Apache-2.0](LICENSE).
Generated runtime and bundled dependencies retain their
[license notices](pdf-overlay/THIRD_PARTY.md).
