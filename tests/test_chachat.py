import unittest

from chachat import dashboard, evidence, report, transitions


class Tests(unittest.TestCase):
    def test_incident(self):
        self.assertEqual(list(transitions([False]*5 + [True]*4)), [
            {"sample": 3, "event": "down"},
            {"sample": 8, "event": "recovered"},
        ])

    def test_breaks(self):
        self.assertFalse(list(transitions([False, False, None, False, True, False])))

    def test_pending_recovery(self):
        card = report({"checks": {"calls": [False]*3 + [True]}, "calls": []})
        self.assertTrue(card["services"]["calls"]["open"])
        self.assertIn("Open incident", dashboard(card))

    def test_unknown(self):
        self.assertIn("Unknown", dashboard(report({"checks": {"home": []}, "calls": []})))

    def test_packets(self):
        self.assertEqual([evidence(n) for n in (None, 0, 4)], ["unknown", "zero", "observed"])

    def test_rejects_bad_values(self):
        for value in (True, -1, 0.1, "1"):
            with self.assertRaises(ValueError):
                evidence(value)

    def test_rejects_identifiers(self):
        for checks, calls in [({"host.example": []}, []), ({"site": [1]}, []),
                              ({}, [{"audio": 0, "video": 0, "user": "example"}])]:
            with self.assertRaises(ValueError):
                report({"checks": checks, "calls": calls})
