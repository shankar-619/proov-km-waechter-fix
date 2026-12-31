# What I checked, and what the agent got wrong

## Bugs found and fixed

1. **Floor division in `wear_percent` (km_wachter.py).** It used `//`, so a car at 14,900 of 15,000 km
   reported 0% wear and was never flagged until it passed 15,000 km. That made the 80% rule behave like a
   100% rule. It now uses `/` (`km * 100 / interval`), so decimals are kept: 14,900 km is 99.33%.
2. **Missing `last_service_km` (km_wachter.py, fleet_report.py).** A missing reading was assumed to be 0,
   so a car at 92,000 km looked hugely overdue and was flagged. `needs_service` now returns False when
   there is no reading, and `car_wear` returns None, so `fleet_summary` no longer crashes with a KeyError.
   Cars without a reading are left out of the average wear.
3. **Floored average in `fleet_summary` (fleet_report.py).** `total // len(fleet)` threw away the decimals.
   It is now a real division (59.67 for the verify.py sample, not 0). An empty fleet no longer divides by zero.
4. **`MILES_PER_KM = 1.609` (fleet_utils.py).** That number is km per mile, and the code multiplied by it,
   so the UK partner report overstated the distance about 2.6 times (100 km showed 160.9 miles). It is now
   0.621371, so 100 km gives 62.1 miles. No test caught this; only verify.py did.
5. **`split("=")` in `config_loader.py`.** It kept only the part after the first `=`, so any value that
   contains `=` was silently cut off. It now splits once (`split("=", 1)`); `report_title = A = B` loads as `A = B`.

## The rules were kept unchanged

The 15000 km service interval and the 80 percent warning threshold are untouched in km_wachter.py, and
settings.cfg has no diff at all. `test_rules_are_unchanged` and a boundary test (11,999 km not flagged,
12,000 km flagged) lock them in, and verify.py checks both the code and settings.cfg.

## What the agent got wrong and what I checked

- The agent first rewrote `format_percent` with `:.0f`, which rounds, while the old `%d` truncated. That
  was a silent behaviour change in a style-only edit. It was caught on review and restored to truncating.
- The first write of analyze.py failed (missing path argument), so I did not assume the file existed. I ran
  the script and read its output before trusting it.
- Rewriting files looked like it changed every line. I checked `git diff --stat` (autocrlf normalises line
  endings) to confirm only the real changes show up.
- To know the fixes work I ran pytest (10 tests, including wear below, at and above the interval),
  verify.py, and the real `print_report` on fleet_sample.json.
- Not fixed, on purpose: dead helpers (`mean`, `is_due`, `parse_service_date`, `chunk_list`, `debug`), the
  rule values duplicated between code and settings.cfg, the log handling and relative paths. Those need a
  decision from the team first.

## What the data actually said (fleet_history.csv, 120 cars, 26 broke down)

Comparing the cars that broke down with those that did not, column by column:

| Column | Broke down | Did not | Gap | Verdict |
|---|---|---|---|---|
| odometer_km | 53,448 | 53,302 | +0.3% | almost no gap |
| age_years | 5.89 | 5.89 | -0.2% | almost no gap |
| km_since_service | 11,678 | 7,261 | +61% | real gap |
| avg_daily_km | 160 | 131 | +22% | real gap |
| load_factor | 0.60 | 0.51 | +19% | real gap |

The obvious assumption, that old and high-mileage cars break down, is not what this data says: total
mileage and age are essentially identical in both groups. What separates the groups is how long since the
last service, how hard the car is driven each day, and how heavily it is loaded. analyze.py builds a 0-100
risk score from only those three columns, weighted by the size of each gap. The top quarter of cars by
score contains 16 breakdowns in 30 cars (53%), against 22% across the whole fleet.

Caveats: only 26 breakdowns, so the numbers are indicative, not proof. The data has no time window for
"later broke down", and some rows are impossible (for example VOS-1032 has 16,296 km since service but an
odometer of only 12,445). 9 of the 26 breakdowns happened below 12,000 km since service, so the 80% rule
alone would have missed them, which is the reason to use the risk score alongside it.
