# The Cohen structure theorem, after TauCeti

An informal account of how [TauCeti](https://github.com/TauCetiProject/TauCeti)
proves Cohen's structure theorem for complete local rings containing a field.
Statements and selected proof steps link directly to their Lean counterparts
through [Literature Links](https://mathlib-initiative.github.io/literature-links/).

The last section states the theorem for all complete local rings, in the
language of coefficient rings. TauCeti does not cover that case, so the
statements of that section link to
[the formalization of the Stacks project](https://github.com/AxiomMath/Stacks)
by Axiom Math, where each is found by its tag. The files linked there were
written by AI agents and have not yet been reviewed by people; Lean has checked
their proofs.

**[Read the annotated PDF](https://deicyde.github.io/cohen-tauceti/)** ·
[Download the PDF](https://github.com/Deicyde/cohen-tauceti/releases/download/v12/cohen-tauceti.pdf) ·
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
