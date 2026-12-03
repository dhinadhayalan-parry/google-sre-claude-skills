"""Unit tests for skills/google-sre-playbooks/scripts/sre_calc.py (stdlib unittest)."""
from __future__ import annotations

import contextlib
import importlib.util
import io
import pathlib
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "skills" / "google-sre-playbooks" / "scripts" / "sre_calc.py"

spec = importlib.util.spec_from_file_location("sre_calc", SCRIPT)
assert spec and spec.loader
sre_calc = importlib.util.module_from_spec(spec)
sys.modules["sre_calc"] = sre_calc
spec.loader.exec_module(sre_calc)


def run(*argv: str) -> str:
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        rc = sre_calc.main(list(argv))
    assert rc == 0
    return buf.getvalue()


class DurationTests(unittest.TestCase):
    def test_parse(self) -> None:
        self.assertEqual(sre_calc.parse_duration("30d"), 30 * 86400)
        self.assertEqual(sre_calc.parse_duration("5m"), 300)

    def test_reject_garbage(self) -> None:
        for bad in ("", "10", "1y", "-5m", "0m"):
            with self.subTest(bad=bad), self.assertRaises(Exception):
                sre_calc.parse_duration(bad)

    def test_prom_duration(self) -> None:
        self.assertEqual(sre_calc.prom_duration(3600), "1h")
        self.assertEqual(sre_calc.prom_duration(1800), "30m")
        self.assertEqual(sre_calc.prom_duration(3 * 86400), "3d")


class BurnRateTests(unittest.TestCase):
    def test_workbook_rates_for_30d(self) -> None:
        window = 30 * 86400
        rates = [round(t.burn_rate(window), 2) for t in sre_calc.tiers_for(window)]
        self.assertEqual(rates, [14.4, 6.0, 1.0])

    def test_short_window_is_one_twelfth(self) -> None:
        shorts = [t.short_window for t in sre_calc.WORKBOOK_TIERS]
        self.assertEqual(shorts, [300, 1800, 6 * 3600])

    def test_short_slo_window_drops_tiers(self) -> None:
        self.assertEqual(len(sre_calc.tiers_for(2 * 86400)), 2)


class CommandTests(unittest.TestCase):
    def test_budget(self) -> None:
        out = run("budget", "--slo", "99.9", "--window", "30d", "--events", "1000000")
        self.assertIn("43m 12s", out)
        self.assertIn("1,000 of 1,000,000", out)

    def test_rejects_100_percent(self) -> None:
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
            sre_calc.main(["budget", "--slo", "100"])

    def test_compose(self) -> None:
        out = run("compose", "--serial", "99.9", "99.9")
        self.assertIn("99.80010%", out)

    def test_prom_rules_shape(self) -> None:
        out = run("prom", "--slo", "99.9", "--service", "checkout",
                  "--errors", "sum(rate(x{code=~'5..'}[{w}]))", "--total", "sum(rate(x[{w}]))")
        self.assertEqual(out.count("- record:"), 5)  # 5m,30m,1h,6h,3d (6h shared)
        self.assertEqual(out.count("- alert:"), 3)
        self.assertIn("'5..'", out.replace("''", "'"))
        self.assertNotIn("{w}", out)

    def test_prom_requires_placeholder(self) -> None:
        with self.assertRaises(SystemExit):
            run("prom", "--slo", "99.9", "--service", "x", "--errors", "a", "--total", "b[{w}]")


class SkillLayoutTests(unittest.TestCase):
    SKILL = ROOT / "skills" / "google-sre-playbooks"

    def test_frontmatter(self) -> None:
        text = (self.SKILL / "SKILL.md").read_text(encoding="utf-8")
        self.assertTrue(text.startswith("---\n"))
        front = text.split("---")[1]
        self.assertIn("name: google-sre-playbooks", front)
        desc = next(l for l in front.splitlines() if l.startswith("description:"))
        self.assertLess(len(desc), 1024)
        self.assertNotRegex(desc, r"[<>]")

    def test_index_links_resolve(self) -> None:
        import re
        text = (self.SKILL / "SKILL.md").read_text(encoding="utf-8")
        links = re.findall(r"\]\(((?:references|templates)/[^)]+)\)", text)
        self.assertEqual(sum(l.startswith("references/") for l in links), 57)
        for link in links:
            self.assertTrue((self.SKILL / link).is_file(), link)


if __name__ == "__main__":
    unittest.main()
