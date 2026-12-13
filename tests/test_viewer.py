import json
from pathlib import Path
import unittest
import ui


class Preview(unittest.TestCase):
    def test_preview_matches_reference(self):
        folder = Path("examples")
        inputs = [(folder / name).read_text() for name in ['before.json', 'after.json']]
        report = ui.evaluate(inputs + ["store,id:ref", "total:gross,tax", "0.01"])
        self.assertEqual(report, json.loads((folder / "diff.json").read_text()))
