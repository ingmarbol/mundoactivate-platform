import unittest

from dr_drill import rehearse


class RehearsalTests(unittest.TestCase):
    def test_nominal(self):
        events, rto = rehearse(45, True, True, 90)
        self.assertEqual(rto, 300)
        self.assertLess(events.index(
            "t=120: promote standby; verify exactly one writer"
        ), events.index("t=150: verify test transaction; authorize routing"))

    def test_gates_prevent_both_mutations(self):
        for lag, fenced, ready in (
            (301, True, True), (45, False, True), (45, True, False),
        ):
            with self.subTest(lag=lag, fenced=fenced, ready=ready):
                events, rto = rehearse(lag, fenced, ready, 90)
                self.assertIsNone(rto)
                self.assertTrue(events[-1].startswith("HOLD"))
                self.assertFalse(any("promote" in event for event in events))
                self.assertFalse(any("routing" in event for event in events))

    def test_dns_delay_can_break_rto(self):
        events, rto = rehearse(45, True, True, 720)
        self.assertEqual(rto, 930)
        self.assertIn("REVIEW: RTO exceeds 900 s", events)
