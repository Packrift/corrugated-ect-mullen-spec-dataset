"""Unit tests for the ASTM D4727 corrugated ECT/Mullen dataset and lookup helper."""
from __future__ import annotations

import csv
import unittest
from pathlib import Path

from ect_mullen_lookup import (
    check_parcel_eligibility,
    get_flute,
    get_grade,
    length_plus_girth,
    load_bmc_rules,
    load_flutes,
    load_grades,
    recommend_grades,
    united_inches,
)

DATA_DIR = Path(__file__).resolve().parent.parent / "data"


class TestDatasetIntegrity(unittest.TestCase):
    def test_csv_and_json_row_counts_match(self) -> None:
        grades_json = load_grades()
        with (DATA_DIR / "ect_mullen_grades.csv").open(encoding="utf-8") as f:
            grades_csv = list(csv.DictReader(f))
        self.assertEqual(len(grades_json), len(grades_csv))
        self.assertEqual(len(grades_json), 26)

        flutes_json = load_flutes()
        with (DATA_DIR / "flute_calipers.csv").open(encoding="utf-8") as f:
            flutes_csv = list(csv.DictReader(f))
        self.assertEqual(len(flutes_json), len(flutes_csv))
        self.assertEqual({r["flute"] for r in flutes_json}, {"A", "B", "C", "E", "F", "BC", "EB"})

    def test_covers_ect_23_through_71_and_mullen_125_through_350(self) -> None:
        grades = load_grades()
        ect_vals = {g["ect_lbf_in"] for g in grades if g["test_method"] == "ECT"}
        for required in (23, 26, 29, 32, 40, 42, 44, 48, 51, 55, 61, 67, 71, 80, 90, 112):
            self.assertIn(required, ect_vals)

        mullen_vals = {g["mullen_psi_equiv"] for g in grades if g["test_method"] == "Mullen"}
        for required in (125, 150, 175, 200, 250, 275, 350):
            self.assertIn(required, mullen_vals)

    def test_bmc_rules_present(self) -> None:
        rules = load_bmc_rules()
        self.assertEqual(rules["certificate_types"]["ECT"]["shape"], "rectangular")
        self.assertEqual(rules["certificate_types"]["Mullen"]["shape"], "round")


class TestLookupAndRecommendations(unittest.TestCase):
    def test_united_inches_and_length_plus_girth(self) -> None:
        self.assertEqual(united_inches(18, 14, 12), 44)
        self.assertEqual(length_plus_girth(12, 18, 14), 70)

    def test_get_grade_and_flute_case_insensitive(self) -> None:
        g = get_grade("sw-ect-32")
        self.assertIsNotNone(g)
        assert g is not None
        self.assertEqual(g["max_gross_weight_lb"], 65)
        self.assertEqual(g["max_united_inches"], 75)

        fl = get_flute("bc")
        self.assertIsNotNone(fl)
        assert fl is not None
        self.assertEqual(fl["wall_type"], "double-wall")
        self.assertAlmostEqual(fl["nominal_caliper_in"], 0.281)

    def test_recommend_single_double_and_triple_wall(self) -> None:
        sw = recommend_grades(55, 20, 16, 12, test_method="ECT")
        self.assertEqual(sw[0]["grade_id"], "SW-ECT-32")

        dw = recommend_grades(98, 28, 24, 20, test_method="ECT", wall_type="double-wall")
        self.assertEqual(dw[0]["grade_id"], "DW-ECT-48")

        mullen = recommend_grades(60, 18, 18, 16, test_method="Mullen")
        self.assertEqual(mullen[0]["grade_id"], "SW-MULLEN-200")

        tw = recommend_grades(230, 40, 36, 30, test_method="ECT")
        self.assertEqual(tw[0]["grade_id"], "TW-ECT-67")

    def test_parcel_eligibility_flags_ltl_freight(self) -> None:
        ok = check_parcel_eligibility(42, 20, 16, 12)
        self.assertTrue(ok["single_parcel_eligible"])
        self.assertEqual(ok["recommended_mode"], "parcel")

        over = check_parcel_eligibility(165, 48, 40, 36)
        self.assertFalse(over["single_parcel_eligible"])
        self.assertEqual(over["recommended_mode"], "ltl_freight")
        self.assertGreaterEqual(len(over["exceeded_limits"]), 2)

    def test_rejects_non_positive_inputs(self) -> None:
        with self.assertRaises(ValueError):
            united_inches(0, 10, 10)
        with self.assertRaises(ValueError):
            recommend_grades(-5, 12, 12, 12)
        with self.assertRaises(ValueError):
            recommend_grades(10, 12, 12, 12, safety_margin=0.5)


if __name__ == "__main__":
    unittest.main()
