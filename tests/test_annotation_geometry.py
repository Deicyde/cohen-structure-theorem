"""Keep the highlights of neighbouring proof steps apart."""
import json
from pathlib import Path
import unittest

NS = "org.mathlib-initiative.formal-companion.overlay"
PAGE_HEIGHT_BP = 792
TOLERANCE = 0.5 / PAGE_HEIGHT_BP


class PublishedGeometry(unittest.TestCase):
    def test_proof_step_highlights_do_not_overlap(self):
        root = Path(__file__).resolve().parents[1]
        bundle = json.loads((root / "pdf-overlay/annotations.bundle.json").read_text())
        quads = [(subject["location"]["page"], row["annotation"]["id"], quad)
                 for row in bundle["annotations"] if row["annotation"].get("kind") == "proof_step"
                 for subject in row["annotation"]["subject"]
                 for quad in subject["extensions"][NS]["quads"]]
        self.assertTrue(quads)
        for number, (page, name, a) in enumerate(quads):
            for other_page, other, b in quads[:number]:
                if page != other_page or name == other:
                    continue
                width = min(a[4], b[4]) - max(a[0], b[0])
                height = min(a[5], b[5]) - max(a[1], b[1])
                self.assertFalse(width > TOLERANCE and height > TOLERANCE, f"{other} overlaps {name}")


if __name__ == "__main__":
    unittest.main()
