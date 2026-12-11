# Corrugated ECT & Mullen Burst Spec Dataset (ASTM D4727)

Open-source **CSV, JSON, and Markdown reference tables** plus a zero-dependency Python 3 helper covering **ASTM D4727 / UFC Rule 41 / NMFC Item 222** corrugated fiberboard grades (**ECT-23 through ECT-71** single- and double-wall, **ECT-67 through ECT-112** triple-wall, and **Mullen 125# through 350#** burst ratings), **flute calipers (`A`, `B`, `C`, `E`, `F`, `BC`, `EB`)**, maximum gross weights, united inches (`L + W + H`), and **Box Maker's Certificate (BMC)** single-parcel rules.

Shop stock corrugated cartons or calculate billable parcel weight at Packrift:
- [Interactive Corrugated Box ECT & Mullen Burst Strength Lookup](https://packrift.com/pages/corrugated-box-ect-mullen-burst-strength-lookup)
- [Corrugated Boxes](https://packrift.com/collections/corrugated-boxes)
- [Shipping Boxes](https://packrift.com/collections/shipping-boxes)
- [DIM Weight Calculator](https://packrift.com/pages/dim-weight-calculator)
- [Corrugated Box Size Finder](https://packrift.com/pages/box-size-finder)

## Dataset Files

| File | Description |
| :--- | :--- |
| `data/ect_mullen_grades.csv` | 26 standardized single-, double-, and triple-wall ECT and Mullen grades |
| `data/ect_mullen_grades.json` | JSON mirror of `ect_mullen_grades.csv` with typed numeric fields |
| `data/flute_calipers.csv` | Nominal caliper (in/mm), flutes/ft, take-up factor, stacking & crush ratings for `A/B/C/E/F/BC/EB` |
| `data/flute_calipers.json` | JSON mirror of `flute_calipers.csv` |
| `data/bmc_parcel_rules.json` | Rectangular ECT vs. round Mullen/Puncture BMC markings and parcel envelope thresholds |
| `docs/corrugated_board_reference.md` | Full human-readable Markdown specification tables |
| `ect_mullen_lookup.py` | Zero-dependency Python 3 CLI and importable lookup/recommendation module |

## Single-Wall Quick Reference (Rule 41 / Item 222)

| ECT Grade | Mullen Equiv | Max Gross Weight | Max United Inches (`L+W+H`) |
| :--- | :--- | ---: | ---: |
| **23 ECT** | 125# | 20 lb | 40 in |
| **26 ECT** | 150# | 35 lb | 50 in |
| **29 ECT** | 175# | 50 lb | 60 in |
| **32 ECT** | 200# | 65 lb | 75 in |
| **40 ECT** | 250# | 80 lb | 85 in |
| **44 ECT** | 275# | 95 lb | 95 in |
| **55 ECT** | 350# | 120 lb | 105 in |

## Double-Wall Quick Reference (Rule 41 / Item 222)

| ECT Grade | Mullen Equiv | Max Gross Weight | Max United Inches (`L+W+H`) |
| :--- | :--- | ---: | ---: |
| **42 ECT** | 200# | 80 lb | 85 in |
| **48 ECT** | 275# | 100 lb | 95 in |
| **51 ECT** | 350# | 120 lb | 105 in |
| **61 ECT** | 400# | 140 lb | 110 in |
| **71 ECT** | 500# | 160 lb | 115 in |

See `docs/corrugated_board_reference.md` for triple-wall grades (`67 / 80 / 90 / 112 ECT`, Beach puncture `700–1300`) and full flute caliper specifications (`A`, `B`, `C`, `E`, `F`, `BC`, `EB`).

## Quick Start (Python CLI)

```bash
# Recommend minimum compliant ECT grade + check single-parcel eligibility
python3 ect_mullen_lookup.py recommend --weight 55 --length 20 --width 16 --height 12

# Recommend a double-wall grade or Mullen burst-rated grade
python3 ect_mullen_lookup.py recommend --weight 92 --length 26 --width 22 --height 18 --wall double-wall
python3 ect_mullen_lookup.py recommend --weight 60 --length 18 --width 18 --height 16 --method Mullen

# Inspect a specific grade or flute caliper
python3 ect_mullen_lookup.py grade SW-ECT-32
python3 ect_mullen_lookup.py flute BC
```

## Running Tests

```bash
python3 -m unittest discover -s tests -v
```

## Notes

Specifications summarize standard dry-conditioned (50% RH, 73°F) ASTM D4727, UFC Rule 41, and NMFC Item 222 reference tables. Always apply an appropriate stacking safety factor for humid storage, overhang, or long-duration pallet loads, and check current carrier tariff terms for parcel damage-claim eligibility.

## License

MIT License. Copyright (c) 2026 [Packrift](https://packrift.com/).
