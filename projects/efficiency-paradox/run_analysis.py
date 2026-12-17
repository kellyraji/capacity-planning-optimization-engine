"""Reproducible efficiency-paradox case study. Synthetic data only."""
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
OUT = ROOT / "outputs"
RNG = np.random.default_rng(42)


def make_data(n=720):
    """Create assignment records for a hypothetical 20-person advisory firm."""
    DATA.mkdir(exist_ok=True)
    path = DATA / "synthetic_assignments.csv"
    if path.exists():
        return pd.read_csv(path, parse_dates=["received_date"])
    received = pd.date_range("2025-01-06", periods=48, freq="W-MON")
    rows = []
    for i in range(n):
        week = i % len(received)
        # 15 onboarded, 10 reviewed, 12 quality-checked per representative week.
        # Review is deliberately the constraint.
        rows.append({
            "assignment_id": f"A{i+1:04d}",
            "received_date": received[week] + pd.Timedelta(days=int(RNG.integers(0, 5))),
            "onboarding_hours": round(RNG.uniform(1.0, 2.0), 2),
            "review_hours": round(RNG.uniform(2.0, 3.5), 2),
            "quality_hours": round(RNG.uniform(0.5, 1.2), 2),
            "admin_hours": round(RNG.uniform(0.5, 1.8), 2),
            "waiting_days": round(max(0, RNG.normal(2.5, 1.3)), 2),
            "rework_hours": round(max(0, RNG.normal(0.35, 0.3)), 2),
            "rework_flag": int(RNG.random() < 0.18),
        })
    df = pd.DataFrame(rows).sort_values("received_date")
    df.to_csv(path, index=False)
    return df


def main():
    df = make_data()
    OUT.mkdir(exist_ok=True)

    # Modelled weekly stage capacities (assignments/week); review is the bottleneck.
    stage = pd.DataFrame({
        "stage": ["Onboarding", "Financial review", "Quality check"],
        "capacity_per_week": [15, 10, 12],
    })
    stage["utilisation_vs_demand"] = [1.0, 1.0, 1.0]
    stage["system_throughput_ceiling"] = stage["capacity_per_week"].min()
    stage.to_csv(OUT / "stage_capacity.csv", index=False)

    total_hours = df[["onboarding_hours", "review_hours", "quality_hours",
                      "admin_hours", "rework_hours"]].sum().sum()
    admin = df["admin_hours"].sum()
    rework = df["rework_hours"].sum()
    avoidable = admin + rework
    weeks = 48
    throughput_ceiling = int(stage["capacity_per_week"].min())
    reclaimed_hours = avoidable * 0.30  # scenario assumption, not measured saving
    avg_direct_hours = df[["onboarding_hours", "review_hours", "quality_hours"]].sum(axis=1).mean()
    potential_extra_assignments = reclaimed_hours / avg_direct_hours

    metrics = pd.DataFrame([
        ("Assignments in synthetic sample", len(df), "assignments"),
        ("Modelled system throughput ceiling", throughput_ceiling, "assignments/week"),
        ("Total recorded labour time", round(total_hours, 1), "hours"),
        ("Administration time", round(admin, 1), "hours"),
        ("Rework time", round(rework, 1), "hours"),
        ("Administration + rework share", round(100 * avoidable / total_hours, 1), "%"),
        ("Assignments flagged for rework", round(100 * df.rework_flag.mean(), 1), "%"),
        ("Average waiting time", round(df.waiting_days.mean(), 2), "days"),
        ("Illustrative hours reclaimed at 30%", round(reclaimed_hours, 1), "hours"),
        ("Potential extra assignments from reclaimed hours", round(potential_extra_assignments, 1), "theoretical assignments"),
    ], columns=["metric", "value", "unit"])
    metrics.to_csv(OUT / "kpi_summary.csv", index=False)

    # Chart 1: stage capacities expose the constraint.
    plt.figure(figsize=(8, 4.5))
    plt.bar(stage.stage, stage.capacity_per_week)
    plt.ylabel("Assignments per week")
    plt.title("Workflow capacity: the review stage constrains throughput")
    plt.tight_layout()
    plt.savefig(OUT / "stage_capacity.png", dpi=160)
    plt.close()

    # Chart 2: effort mix separates productive processing from overhead.
    effort = pd.Series({
        "Core processing": df[["onboarding_hours", "review_hours", "quality_hours"]].to_numpy().sum(),
        "Administration": admin,
        "Rework": rework,
    })
    plt.figure(figsize=(7, 4.5))
    plt.bar(effort.index, effort.values)
    plt.ylabel("Hours in synthetic sample")
    plt.title("Where working time goes")
    plt.tight_layout()
    plt.savefig(OUT / "effort_mix.png", dpi=160)
    plt.close()

    # Chart 3: scenario is explicitly a sensitivity illustration.
    labels = ["Baseline", "30% admin/rework reduction"]
    values = [0, potential_extra_assignments]
    plt.figure(figsize=(7, 4.5))
    plt.bar(labels, values)
    plt.ylabel("Theoretical additional assignments")
    plt.title("Capacity released by reducing avoidable work")
    plt.tight_layout()
    plt.savefig(OUT / "capacity_scenario.png", dpi=160)
    plt.close()

    print("\nEFFICIENCY PARADOX — SYNTHETIC CASE STUDY")
    print(metrics.to_string(index=False))
    print(f"\nOutputs: {OUT}")


if __name__ == "__main__":
    main()
