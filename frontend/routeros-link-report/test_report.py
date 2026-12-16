from pathlib import Path
import unittest
from report import summarize


def events(*states):
    return [f"2026-01-01 00:00:{i:02} interface,info wan link {s}"
            for i, s in enumerate(states)]


class LinkTests(unittest.TestCase):
    def test_interleaved_midnight(self):
        result = summarize((Path(__file__).resolve().parents[2] / "template/example.log").read_text().splitlines())
        ports = result["interfaces"]
        self.assertEqual(ports["ether1"], dict(completed=2, seconds=42,
                                               longest=30, down_since=None))
        self.assertEqual(ports["ether2"]["down_since"], "2026-03-01T23:59:45")
        self.assertEqual(result["ignored_lines"], 1)

    def test_duplicates(self):
        row = summarize(events("down", "down", "up", "up"))["interfaces"]["wan"]
        self.assertEqual((row["completed"], row["seconds"]), (1, 2))

    def test_incomplete(self):
        row = summarize(events("up", "down"))["interfaces"]["wan"]
        self.assertEqual(row["seconds"], 0)
        self.assertIsNotNone(row["down_since"])

    def test_reversed(self):
        with self.assertRaises(ValueError):
            summarize(reversed(events("down", "up")))

    def test_unrecognized(self):
        with self.assertRaises(ValueError):
            summarize(["unrelated"])
