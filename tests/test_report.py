import unittest
from datetime import date

from macropulse.fred import parse_csv
from macropulse.report import build_reading, render, sparkline, transform
from macropulse.series import Series

CSV = """observation_date,TEST
2025-01-01,100
2025-02-01,.
2025-03-01,101
2025-04-01,103
"""

LEVEL = Series("TEST", "Test level", "%", "level", "monthly", "Labor", "hotter")
INVERTED = Series("UNR", "Unemployment", "%", "level", "monthly", "Labor", "cooler")
MOM = Series("TEST", "Test m/m", "% m/m", "mom", "monthly", "Growth", "hotter")


class ParseTests(unittest.TestCase):
    def test_skips_missing_values(self):
        obs = parse_csv(CSV)
        self.assertEqual(len(obs), 3)
        self.assertEqual(obs[0], (date(2025, 1, 1), 100.0))


class ApiParseTests(unittest.TestCase):
    def test_api_json(self):
        from macropulse.fred import parse_api_json
        body = '{"observations":[{"date":"2025-01-01","value":"1.5"},{"date":"2025-02-01","value":"."}]}'
        self.assertEqual(parse_api_json(body), [(date(2025, 1, 1), 1.5)])


class TransformTests(unittest.TestCase):
    def test_mom(self):
        out = transform(MOM, parse_csv(CSV))
        self.assertAlmostEqual(out[-1][1], (103 / 101 - 1) * 100)

    def test_yoy_needs_twelve_months(self):
        yoy = Series("X", "x", "% y/y", "yoy", "monthly", "Inflation")
        obs = [(date(2024, m, 1), 100.0) for m in range(1, 13)] + [(date(2025, 1, 1), 103.0)]
        out = transform(yoy, obs)
        self.assertEqual(len(out), 1)
        self.assertAlmostEqual(out[0][1], 3.0)


class SignalTests(unittest.TestCase):
    def test_rise_is_hotter(self):
        r = build_reading(LEVEL, parse_csv(CSV))
        self.assertEqual(r.signal, "hotter")
        self.assertAlmostEqual(r.change, 2.0)

    def test_rising_unemployment_is_cooler(self):
        r = build_reading(INVERTED, parse_csv(CSV))
        self.assertEqual(r.signal, "cooler")


class RenderTests(unittest.TestCase):
    def test_markdown_has_sections_and_rows(self):
        readings = [build_reading(LEVEL, parse_csv(CSV)), build_reading(MOM, parse_csv(CSV))]
        md = render(readings, date(2025, 4, 7))
        self.assertIn("# Macro Pulse: week of 2025-04-07", md)
        self.assertIn("## Labor", md)
        self.assertIn("| Test level | 103.0%", md)

    def test_sparkline_bounds(self):
        self.assertEqual(sparkline([1, 2, 3])[0], "▁")
        self.assertEqual(sparkline([1, 2, 3])[-1], "█")
        self.assertEqual(sparkline([5, 5]), "▁▁")


if __name__ == "__main__":
    unittest.main()
