import io
import json
import unittest
from unittest.mock import patch

from rrif_meltdown.engine import compare_rrif_strategies, ontario_income_tax, rrif_minimum_factor, simulate_strategy
from rrif_meltdown.lm_studio import query_lm_studio
from rrif_meltdown.report import render_html_report


class TestRRIFMeltdown(unittest.TestCase):
    def test_rrif_minimum_prescribed_factors(self):
        self.assertEqual(rrif_minimum_factor(70), 0.0)
        self.assertAlmostEqual(rrif_minimum_factor(71), 0.0528, places=4)
        self.assertEqual(rrif_minimum_factor(99), 0.20)

    def test_oas_clawback_triggers_above_threshold(self):
        lo = ontario_income_tax(75_000.0, oas_gross=8800.0)
        hi = ontario_income_tax(120_000.0, oas_gross=8800.0)
        self.assertEqual(lo["oas_clawback"], 0.0)
        self.assertGreater(hi["oas_clawback"], 3000.0)

    def test_meltdown_reduces_terminal_estate_tax(self):
        comp = compare_rrif_strategies(rrsp_start=900_000.0, tfsa_start=180_000.0)
        self.assertLess(comp["proactive_meltdown"]["terminal_estate_tax"], comp["naive_defer"]["terminal_estate_tax"])
        self.assertGreater(comp["proactive_meltdown"]["ending_tfsa"], comp["naive_defer"]["ending_tfsa"])

    def test_schedule_covers_full_age_range(self):
        res = simulate_strategy("meltdown", start_age=65, end_age=90)
        self.assertEqual(len(res["schedule"]), 26)

    def test_invalid_strategy_raises(self):
        with self.assertRaises(ValueError):
            simulate_strategy("unknown")

    def test_tax_monotonic_with_income(self):
        t1 = ontario_income_tax(60_000.0)["income_tax"]
        t2 = ontario_income_tax(160_000.0)["income_tax"]
        self.assertGreater(t2, t1)

    def test_lm_studio_live_mocked_http(self):
        fake = {"model": "qwen2.5", "choices": [{"message": {"content": "Meltdown keeps income under the OAS clawback line."}}]}
        class _Resp(io.BytesIO):
            def __enter__(self): return self
            def __exit__(self, *a): pass
        with patch("urllib.request.urlopen", return_value=_Resp(json.dumps(fake).encode("utf-8"))):
            res = query_lm_studio("sys", "usr", "fallback")
        self.assertEqual(res["mode"], "lm_studio_live")
        self.assertIn("OAS clawback", res["commentary"])

    def test_offline_fallback_and_html_report(self):
        with patch("urllib.request.urlopen", side_effect=OSError("offline")):
            ai = query_lm_studio("sys", "usr", "Offline RRIF plan")
        html = render_html_report(compare_rrif_strategies(), ai)
        self.assertIn("<svg", html)
        self.assertIn("Offline RRIF plan", html)


if __name__ == "__main__":
    unittest.main()
