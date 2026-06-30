"""
Stage 5: Visualization.
Generates static chart outputs (route frequency, travel-time distributions,
stops-per-route) using matplotlib/seaborn. These complement the Tableau/Power BI
dashboards built on top of the same transformed tables (data/transformed/).

Usage:
    python src/visualize.py --in_dir data/transformed --out_dir outputs/figures
"""
import argparse
from pathlib import Path

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

sns.set_theme(style="whitegrid")


def plot_top_routes_by_trips(route_summary: pd.DataFrame, out_path: Path, top_n: int = 15):
    top = route_summary.sort_values("n_trips", ascending=False).head(top_n)
    plt.figure(figsize=(10, 6))
    sns.barplot(data=top, x="n_trips", y="route_id", palette="viridis")
    plt.title(f"Top {top_n} Routes by Scheduled Trip Count")
    plt.xlabel("Number of trips")
    plt.ylabel("Route ID")
    plt.tight_layout()
    plt.savefig(out_path)
    plt.close()
    print(f"  -> {out_path}")


def plot_travel_time_distribution(segments: pd.DataFrame, out_path: Path):
    plt.figure(figsize=(8, 5))
    sns.histplot(segments["segment_seconds"] / 60, bins=40, kde=True, color="#1f77b4")
    plt.title("Distribution of Stop-to-Stop Travel Times")
    plt.xlabel("Travel time (minutes)")
    plt.ylabel("Frequency")
    plt.tight_layout()
    plt.savefig(out_path)
    plt.close()
    print(f"  -> {out_path}")


def plot_stops_per_route(route_summary: pd.DataFrame, out_path: Path):
    plt.figure(figsize=(8, 5))
    sns.histplot(route_summary["avg_stops_per_trip"], bins=20, color="#ff7f0e")
    plt.title("Average Stops per Trip, by Route")
    plt.xlabel("Average stops per trip")
    plt.ylabel("Number of routes")
    plt.tight_layout()
    plt.savefig(out_path)
    plt.close()
    print(f"  -> {out_path}")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--in_dir", type=str, default="data/transformed")
    parser.add_argument("--out_dir", type=str, default="outputs/figures")
    args = parser.parse_args()

    in_dir, out_dir = Path(args.in_dir), Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    route_summary = pd.read_parquet(in_dir / "route_summary.parquet")
    segments = pd.read_parquet(in_dir / "segment_travel_times.parquet")

    plot_top_routes_by_trips(route_summary, out_dir / "top_routes_by_trips.png")
    plot_travel_time_distribution(segments, out_dir / "travel_time_distribution.png")
    plot_stops_per_route(route_summary, out_dir / "stops_per_route.png")


if __name__ == "__main__":
    main()
