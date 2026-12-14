import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from pomodoro import LONG_BREAK, SHORT_BREAK, WORK, Session, parse_minutes


class SessionTests(unittest.TestCase):
    def test_defaults(self):
        s = Session(user_id=1)
        self.assertEqual(s.phase, WORK)
        self.assertEqual(s.remaining_seconds, 25 * 60)
        self.assertFalse(s.running)

    def test_cycle_with_long_break(self):
        s = Session(user_id=1, work_minutes=25, short_break_minutes=5,
                    long_break_minutes=15, cycles_before_long_break=2)
        self.assertEqual(s.advance(), (WORK, SHORT_BREAK))
        self.assertEqual(s.remaining_seconds, 5 * 60)
        self.assertEqual(s.advance(), (SHORT_BREAK, WORK))
        self.assertEqual(s.advance(), (WORK, LONG_BREAK))
        self.assertEqual(s.completed_work, 2)
        self.assertEqual(s.advance(), (LONG_BREAK, WORK))

    def test_reset(self):
        s = Session(user_id=1)
        s.start()
        s.advance()
        s.reset()
        self.assertEqual((s.phase, s.completed_work, s.running), (WORK, 0, False))
        self.assertEqual(s.remaining_seconds, 25 * 60)

    def test_invalid_minutes_rejected(self):
        with self.assertRaises(ValueError):
            Session(user_id=1, work_minutes=0)
        with self.assertRaises(ValueError):
            Session(user_id=1, work_minutes=999)

    def test_status_format(self):
        s = Session(user_id=1, work_minutes=25)
        s.remaining_seconds = 90
        self.assertIn("work, 01:30 left, paused", s.status())


class ParseTests(unittest.TestCase):
    def test_parse(self):
        self.assertEqual(parse_minutes(None, 25), 25)
        self.assertEqual(parse_minutes("", 25), 25)
        self.assertEqual(parse_minutes("40", 25), 40)
        self.assertEqual(parse_minutes("40m", 25), 40)

    def test_parse_rejects_junk(self):
        for bad in ("abc", "0", "181", "-5", "2.5"):
            with self.assertRaises(ValueError):
                parse_minutes(bad, 25)


if __name__ == "__main__":
    unittest.main()
