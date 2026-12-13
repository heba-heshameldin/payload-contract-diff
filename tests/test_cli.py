import json
import subprocess
import sys
import unittest
import payload_diff as p


class Contracts(unittest.TestCase):
    def test_order(self):
        self.assertEqual(p.diff([1, "x"], ["y", 3.5]), [])

    def test_nullable(self):
        self.assertEqual(p.diff([1], [None, 2])[0]["after"], ["null", "number"])

    def test_boolean(self):
        self.assertEqual(p.diff(1, True)[0]["kind"], "type_changed")

    def test_names(self):
        self.assertEqual(len(p.shape({"x.y": 1, "x": {"y": 2}})), 4)

    def test_no_values(self):
        self.assertNotIn("SECRET", json.dumps(p.diff({}, {"token": "SECRET"})))

    def test_duplicate(self):
        with self.assertRaises(ValueError):
            p.unique([("a", 1), ("a", 2)])

    def test_cli(self):
        expected = p.load("examples/diff.json")
        for mode, code in [("risk", 1), ("never", 0), ("any", 1)]:
            result = subprocess.run([sys.executable, "payload_diff.py", "examples/before.json",
                                     "examples/after.json", "--fail-on", mode], capture_output=True)
            self.assertEqual(result.returncode, code)
            self.assertEqual(json.loads(result.stdout), expected)
