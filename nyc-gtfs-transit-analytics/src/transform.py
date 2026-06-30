"""
Stage 3: Transformation.
Joins cleaned GTFS tables to compute route-level and stop-level analytics:
  - average travel time between consecutive stops per trip
  - number of stops served per route
  - trip frequency per route (headway proxy)

Usage:
    python src/transform.py --in_dir data/clean --out_dir data/transformed
"""
import argparse
from pathlib import Path

import pandas as pd


def gtfs_time_to_seconds(t: str):
    """GTFS times can exceed 24:00:00 for overnight trips; handle that."""
    try:
        h, m, s = (int(x) for x in str(t).split(":"))
        return h * 3600 + m * 60 + s
    except (ValueError, AttributeError):
        return None


def compute_segment_travel_times(stop_times: pd.DataFrame) -> pd.DataFrame:
    df = stop_times.copy()
    df["dep_seconds"] = df["departure_time"].apply(gtfs_time_to_seconds)
    df["arr_seconds"] = df["arrival_time"].apply(gtfs_time_to_seconds)
    df = df.sort_values(["trip_id", "stop_sequence"])
    df["next_arr_seconds"] = df.groupby("trip_id")["arr_seconds"].shift(-1)
    df["next_stop_id"] = df.groupby("trip_id")["stop_id"].shift(-1)
    df["segment_seconds"] = df["next_arr_seconds"] - df["dep_seconds"]
    segments = df.dropna(subset=["segment_seconds", "next_stop_id"]).copy()
    segments = segments[segments["segment_seconds"] > 0]
    return segments[["trip_id", "stop_id", "next_stop_id", "stop_sequence", "segment_seconds"]]


def route_level_summary(trips: pd.DataFrame, stop_times: pd.DataFrame) -> pd.DataFrame:
    stops_per_trip = stop_times.groupby("trip_id")["stop_id"].nunique().rename("n_stops")
    merged = trips.merge(stops_per_trip, on="trip_id", how="left")
    summary = merged.groupby("route_id").agg(
        n_trips=("trip_id", "nunique"),
        avg_stops_per_trip=("n_stops", "mean"),
    ).reset_index().sort_values("n_trips", ascending=False)
    return summary


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--in_dir", type=str, default="data/clean")
    parser.add_argument("--out_dir", type=str, default="data/transformed")
    args = parser.parse_args()

    in_dir, out_dir = Path(args.in_dir), Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    stop_times = pd.read_parquet(in_dir / "stop_times.parquet")
    trips = pd.read_parquet(in_dir / "trips.parquet")

    print("Computing segment travel times...")
    segments = compute_segment_travel_times(stop_times)
    segments.to_parquet(out_dir / "segment_travel_times.parquet", index=False)
    print(f"  -> {len(segments):,} segments")

    print("Computing route-level summary...")
    route_summary = route_level_summary(trips, stop_times)
    route_summary.to_parquet(out_dir / "route_summary.parquet", index=False)
    route_summary.to_csv(out_dir / "route_summary.csv", index=False)
    print(f"  -> {len(route_summary):,} routes summarized")


if __name__ == "__main__":
    main()
