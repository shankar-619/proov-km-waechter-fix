# analyze.py
# Summary: km_since_service (+61% in cars that broke down), avg_daily_km (+22%) and load_factor (+19%)
# separate the cars that broke down; odometer_km and age_years do not (gap under 0.3%), so mileage
# and age are NOT breakdown predictors here. The risk score below uses only the three that separate.
#
# Run: python analyze.py   (reads fleet_history.csv, 120 cars, "broke_down" = 1 means it later broke down)

from pathlib import Path

import pandas as pd

HISTORY_FILE = Path(__file__).parent / "fleet_history.csv"
COLUMNS = ["odometer_km", "age_years", "km_since_service", "avg_daily_km", "load_factor"]
REAL_GAP = 0.3   # a column "separates" if the group means differ by >= 0.3 standard deviations


def compare_groups(df: pd.DataFrame) -> pd.DataFrame:
    """Compare broke_down == 1 and == 0 for each column: means, % gap and gap in std deviations."""
    broke = df[df["broke_down"] == 1]
    fine = df[df["broke_down"] == 0]
    rows = []
    for col in COLUMNS:
        gap_std = (broke[col].mean() - fine[col].mean()) / df[col].std()
        rows.append({
            "column": col,
            "broke_down_mean": broke[col].mean(),
            "ok_mean": fine[col].mean(),
            "gap_pct": (broke[col].mean() / fine[col].mean() - 1) * 100,
            "gap_std": gap_std,
            "verdict": "REAL GAP" if abs(gap_std) >= REAL_GAP else "almost no gap",
        })
    return pd.DataFrame(rows).set_index("column")


def risk_scores(df: pd.DataFrame, comparison: pd.DataFrame) -> pd.Series:
    """Score each car 0-100: its position within each separating column, weighted by the gap size."""
    separating = comparison[comparison["gap_std"].abs() >= REAL_GAP]
    weights = separating["gap_std"].abs() / separating["gap_std"].abs().sum()
    score = pd.Series(0.0, index=df.index)
    for col, weight in weights.items():
        scaled = (df[col] - df[col].min()) / (df[col].max() - df[col].min())
        score += weight * scaled
    return (score * 100).round(1)


def main() -> None:
    """Print the group comparison, then every car ranked by risk, highest first."""
    df = pd.read_csv(HISTORY_FILE)
    print(f"{len(df)} cars, {int(df['broke_down'].sum())} broke down\n")

    comparison = compare_groups(df)
    print("Broke down (1) vs did not (0), column by column:")
    print(comparison.round(3).to_string())
    print()
    for col, row in comparison.iterrows():
        print(f"  {col:<17} {row['verdict']:<14} ({row['gap_pct']:+.1f}%)")

    df["risk"] = risk_scores(df, comparison)
    ranked = df.sort_values("risk", ascending=False)
    top_quarter = ranked.head(len(df) // 4)
    print(f"\nBreakdowns among the top quarter by risk: {int(top_quarter['broke_down'].sum())} "
          f"of {len(top_quarter)} cars ({top_quarter['broke_down'].mean():.0%}; "
          f"fleet-wide {df['broke_down'].mean():.0%})")

    print("\nCars ranked by breakdown risk (0-100), highest first:")
    print(ranked[["car_id", "risk", "km_since_service", "avg_daily_km", "load_factor", "broke_down"]]
          .to_string(index=False))


if __name__ == "__main__":
    main()
