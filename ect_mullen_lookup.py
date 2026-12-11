#!/usr/bin/env python3
"""Zero-dependency Python helper and CLI for ASTM D4727 corrugated ECT/Mullen specs.

Loads reference tables from ./data/ect_mullen_grades.json, ./data/flute_calipers.json,
and ./data/bmc_parcel_rules.json covering UFC Rule 41 / NMFC Item 222 limits.
MIT License. Copyright (c) 2026 Packrift.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional

DATA_DIR = Path(__file__).resolve().parent / "data"
WALL_ORDER = {"single-wall": 1, "double-wall": 2, "triple-wall": 3}


def load_grades() -> List[Dict[str, Any]]:
    return json.loads((DATA_DIR / "ect_mullen_grades.json").read_text(encoding="utf-8"))


def load_flutes() -> List[Dict[str, Any]]:
    return json.loads((DATA_DIR / "flute_calipers.json").read_text(encoding="utf-8"))


def load_bmc_rules() -> Dict[str, Any]:
    return json.loads((DATA_DIR / "bmc_parcel_rules.json").read_text(encoding="utf-8"))


def united_inches(length_in: float, width_in: float, height_in: float) -> float:
    """Compute Box Maker's Certificate united inches (L + W + H)."""
    if length_in <= 0 or width_in <= 0 or height_in <= 0:
        raise ValueError("Carton dimensions must be strictly positive numbers.")
    return round(length_in + width_in + height_in, 2)


def length_plus_girth(length_in: float, width_in: float, height_in: float) -> float:
    """Compute carrier parcel length + girth: longest + 2 * (side_a + side_b)."""
    if length_in <= 0 or width_in <= 0 or height_in <= 0:
        raise ValueError("Carton dimensions must be strictly positive numbers.")
    dims = sorted([length_in, width_in, height_in], reverse=True)
    return round(dims[0] + 2.0 * (dims[1] + dims[2]), 2)


def get_grade(grade_id: str) -> Optional[Dict[str, Any]]:
    """Fetch a corrugated board grade by ID (case-insensitive, e.g. 'SW-ECT-32')."""
    target = grade_id.strip().upper()
    for row in load_grades():
        if row["grade_id"].upper() == target:
            return row
    return None


def get_flute(flute_code: str) -> Optional[Dict[str, Any]]:
    """Fetch flute profile caliper metadata (A, B, C, E, F, BC, or EB)."""
    target = flute_code.strip().upper()
    for row in load_flutes():
        if row["flute"].upper() == target:
            return row
    return None


def recommend_grades(
    gross_weight_lb: float,
    length_in: float,
    width_in: float,
    height_in: float,
    test_method: str = "ECT",
    wall_type: Optional[str] = None,
    safety_margin: float = 1.0,
) -> List[Dict[str, Any]]:
    """Return all compliant grades meeting weight and united-inches limits, lightest first."""
    if gross_weight_lb <= 0:
        raise ValueError("gross_weight_lb must be strictly positive.")
    if safety_margin < 1.0:
        raise ValueError("safety_margin must be >= 1.0.")

    effective_weight = gross_weight_lb * safety_margin
    ui = united_inches(length_in, width_in, height_in)
    method_norm = test_method.strip().lower()
    wall_norm = wall_type.strip().lower() if wall_type else None

    matches = [
        g
        for g in load_grades()
        if g["test_method"].lower() == method_norm
        and (wall_norm is None or g["wall_type"].lower() == wall_norm)
        and g["max_gross_weight_lb"] >= effective_weight
        and g["max_united_inches"] >= ui
    ]
    matches.sort(key=lambda g: (WALL_ORDER.get(g["wall_type"], 9), g["max_gross_weight_lb"], g["ect_lbf_in"]))
    return matches


def check_parcel_eligibility(gross_weight_lb: float, length_in: float, width_in: float, height_in: float) -> Dict[str, Any]:
    """Evaluate a carton against standard 150 lb / 108 in / 165 in single-parcel limits."""
    env = load_bmc_rules()["parcel_carrier_envelope_reference"]
    longest = max(length_in, width_in, height_in)
    ui = united_inches(length_in, width_in, height_in)
    lpg = length_plus_girth(length_in, width_in, height_in)
    reasons: List[str] = []
    if gross_weight_lb > env["max_single_parcel_weight_lb"]:
        reasons.append(f"Gross weight {gross_weight_lb} lb exceeds {env['max_single_parcel_weight_lb']} lb parcel cap.")
    if longest > env["max_single_parcel_length_in"]:
        reasons.append(f"Longest side {longest} in exceeds {env['max_single_parcel_length_in']} in parcel cap.")
    if lpg > env["max_length_plus_girth_in"]:
        reasons.append(f"Length + girth {lpg} in exceeds {env['max_length_plus_girth_in']} in parcel cap.")
    return {
        "single_parcel_eligible": len(reasons) == 0,
        "recommended_mode": "parcel" if not reasons else "ltl_freight",
        "united_inches": ui,
        "length_plus_girth": lpg,
        "longest_side_in": longest,
        "gross_weight_lb": gross_weight_lb,
        "exceeded_limits": reasons,
    }


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Lookup and recommend ASTM D4727 corrugated ECT/Mullen board grades.")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_rec = sub.add_parser("recommend", help="Recommend minimum compliant grades for carton weight and outside dimensions.")
    p_rec.add_argument("--weight", type=float, required=True, help="Gross weight (box + contents) in lb.")
    p_rec.add_argument("--length", type=float, required=True, help="Outside length in inches.")
    p_rec.add_argument("--width", type=float, required=True, help="Outside width in inches.")
    p_rec.add_argument("--height", type=float, required=True, help="Outside height/depth in inches.")
    p_rec.add_argument("--method", choices=["ECT", "Mullen"], default="ECT", help="Certificate basis (default: ECT).")
    p_rec.add_argument("--wall", choices=["single-wall", "double-wall", "triple-wall"], default=None)
    p_rec.add_argument("--safety-margin", type=float, default=1.0, help="Optional load multiplier >= 1.0.")

    p_grade = sub.add_parser("grade", help="Show specifications for a specific grade ID (e.g. SW-ECT-32).")
    p_grade.add_argument("grade_id")

    p_flute = sub.add_parser("flute", help="Show caliper profile for a flute code (A, B, C, E, F, BC, EB).")
    p_flute.add_argument("flute_code")

    args = parser.parse_args(argv)
    if args.cmd == "grade":
        row = get_grade(args.grade_id)
        if not row:
            print(f"Unknown grade: {args.grade_id}", file=sys.stderr)
            return 1
        print(json.dumps(row, indent=2))
        return 0

    if args.cmd == "flute":
        row = get_flute(args.flute_code)
        if not row:
            print(f"Unknown flute: {args.flute_code}", file=sys.stderr)
            return 1
        print(json.dumps(row, indent=2))
        return 0

    parcel = check_parcel_eligibility(args.weight, args.length, args.width, args.height)
    matches = recommend_grades(
        gross_weight_lb=args.weight,
        length_in=args.length,
        width_in=args.width,
        height_in=args.height,
        test_method=args.method,
        wall_type=args.wall,
        safety_margin=args.safety_margin,
    )
    print(json.dumps({"parcel_check": parcel, "recommended_minimum": matches[0] if matches else None, "all_matches": matches}, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
