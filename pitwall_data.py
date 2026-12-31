# pitwall_data.py
# Data layer of the Pit Wall dashboard. It only calls the repo's real code:
# km_wachter (the 15000 km / 80% rules) and analyze (the breakdown-risk score).

import pandas as pd

import analyze
from km_wachter import SERVICE_INTERVAL_KM, WARN_AT_PERCENT, needs_service, wear_percent

AMBER_AT_PERCENT = 60   # display only: cars from 60% wear are shown amber, before the real 80% flag


def car_status(car: dict) -> dict:
    """Judge one car with the real rules: wear in percent, due flag and traffic-light colour."""
    last = car.get("last_service_km")
    if last is None:
        return {"wear": None, "due": False, "status": "unknown"}
    wear = wear_percent(car["odometer"] - last, SERVICE_INTERVAL_KM)
    if needs_service(car):
        status = "red"
    elif wear >= AMBER_AT_PERCENT:
        status = "amber"
    else:
        status = "green"
    return {"wear": round(wear, 2), "due": needs_service(car), "status": status}


def build_dashboard(history_file=analyze.HISTORY_FILE) -> dict:
    """Return everything the dashboard shows: cars with status and risk, the banner and the column gaps."""
    df = pd.read_csv(history_file)
    comparison = analyze.compare_groups(df)
    df["risk"] = analyze.risk_scores(df, comparison)
    top_quarter = set(df.sort_values("risk", ascending=False).head(len(df) // 4)["car_id"])

    cars = []
    for row in df.itertuples():
        car = {"id": row.car_id, "odometer": int(row.odometer_km),
               "last_service_km": int(row.odometer_km - row.km_since_service)}
        cars.append({
            **car, **car_status(car),
            "risk": float(row.risk),
            "broke_down": int(row.broke_down),
            "avg_daily_km": int(row.avg_daily_km),
            "load_factor": float(row.load_factor),
            "suspect": bool(row.km_since_service > row.odometer_km),   # impossible history row
        })

    broke = [c for c in cars if c["broke_down"]]
    missed = [c for c in broke if not c["due"]]
    radar_catches = [c for c in missed if c["id"] in top_quarter]
    for c in cars:
        c["in_radar_top"] = c["id"] in top_quarter

    gaps = [{"column": col, "gap_pct": round(float(r["gap_pct"]), 1), "verdict": r["verdict"]}
            for col, r in comparison.iterrows()]
    return {
        "rules": {"interval_km": SERVICE_INTERVAL_KM, "warn_at_percent": WARN_AT_PERCENT,
                  "amber_at_percent": AMBER_AT_PERCENT},
        "cars": sorted(cars, key=lambda c: -c["risk"]),
        "banner": {"broke_down": len(broke), "missed_by_rule": len(missed),
                   "caught_by_radar": len(radar_catches), "radar_size": len(top_quarter),
                   "caught_by_rule": len(broke) - len(missed),
                   "caught_by_both": len(broke) - len(missed) + len(radar_catches)},
        "gaps": gaps,
    }


if __name__ == "__main__":
    data = build_dashboard()
    b = data["banner"]
    print(f"{len(data['cars'])} cars | rules: {data['rules']}")
    print(f"BANNER: the {WARN_AT_PERCENT}% rule alone missed {b['missed_by_rule']} of {b['broke_down']} "
          f"breakdowns (it catches {b['caught_by_rule']}). Adding the Radar top {b['radar_size']} "
          f"catches {b['caught_by_radar']} more: {b['caught_by_both']} of {b['broke_down']}.")
    for g in data["gaps"]:
        print(f"  {g['column']:<17} {g['verdict']:<14} {g['gap_pct']:+.1f}%")
    print("Top 5 by risk:")
    for c in data["cars"][:5]:
        print(f"  {c['id']}  risk {c['risk']:>5}  wear {c['wear']:>6}%  {c['status']}")
