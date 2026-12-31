# Pit Wall - fleet maintenance dashboard with Breakdown Radar

*Built on KM-Waechter. Vossberg Mobility is a fictional company; the data is demo data.*

## Who it is for
Fleet and workshop managers of car fleets (rental, leasing, delivery, ride-hailing, company cars) who
today work from a nightly text report and a single fixed rule: "service at 80% of the 15,000 km interval".

## What it does
- **Fleet wall:** every car as one square - red (due now), amber (60-80% worn), green (fine).
- **Live rule check:** drag an odometer and watch a car flip to DUE at exactly 12,000 km. The page calls
  the repo's real `needs_service()`, so what you see is what the production rule decides.
- **Breakdown Radar:** a 0-100 risk score per car from the three things that actually separate cars that
  broke down from those that did not: km since last service (+61%), daily driving (+22%) and load (+19%).
  Total mileage and car age show no gap (under 0.3%) and are ignored.
- **Honest numbers:** on the 120-car history the 80% rule alone caught 17 of 26 breakdowns and missed 9.
  Adding the Radar's top 30 cars catches 3 more, 20 of 26.
- **Safe with bad data:** a car with no last-service reading is shown as "unknown", never flagged by guesswork.

## What it is worth
The value is fewer surprise breakdowns on the cars the simple rule does not flag. Illustrative maths -
swap in your own numbers: 6,000 cars x 10% breakdowns a year = 600 breakdowns. If the Radar helps prevent
just 1 in 20 of them (30 breakdowns) and each one costs about 600 EUR (tow, replacement car, lost days),
that is roughly 18,000 EUR a year, from a tool that runs on a laptop and needs no new data. These
assumptions are examples, not measurements.

## Limits (said up front)
- Only 26 breakdowns in the history: the findings are indicative, not proof.
- The history has no time window for "later broke down" and a few impossible rows (flagged "data?" on
  the page).
- The Radar adds 3 catches on top of the rule in this data; it is a second opinion, not a replacement.

## Run it
```
python pitwall.py
```
Opens http://127.0.0.1:8000. Needs Python and pandas only. The 15,000 km interval and the 80% limit are
untouched.
