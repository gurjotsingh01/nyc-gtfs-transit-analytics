"""
Stage 2: Cleaning.
Validates and cleans ingested GTFS tables: drops malformed rows, fixes types,
deduplicates, and flags geospatial outliers (e.g., stops outside NYC bounds).

Usage:
    python src/clean.py --in_dir data/processed --out_dir data/clean
"""
import argparse
from pathlib import Path

import pandas as pd

# Rough NYC bounding box for stop-coordinate validation
NYC_LAT_RANGE = (40.40, 41.00)
NYC_LON_RANGE = (-74.30, -73.65)


def clean_stops(df: pd.DataFrame) -> pd.DataFrame:
    before = len(df)
    df = df.dropna(subset=["stop_id", "stop_lat", "stop_lon"]).copy()
    df = df.drop_duplicates(subset=["stop_id"])
    df["stop_lat"] = pd.to_numeric(df["stop_lat"], errors="coerce")
    df["stop_lon"] = pd.to_numeric(df["stop_lon"], errors="coerce")
    df = df.dropna(subset=["stop_lat", "stop_lon"])
    in_bounds = (
        df["stop_lat"].between(*NYC_LAT_RANGE) & df["stop_lon"].between(*NYC_LON_RANGE)
    )
    flagged = (~in_bounds).sum()
    if flagged:
        print(f"  [warn] {flagged} stops outside expected NYC bounding box (kept, flagged)")
    df["in_nyc_bounds"] = in_bounds
    print(f"  stops: {before} -> {len(df)} rows after cleaning")
    return df


def clean_stop_times(df: pd.DataFrame) -> pd.DataFrame:
    before = len(df)
    df = df.dropna(subset=["trip_id", "stop_id", "arrival_time", "departure_time"]).copy()
    df = df.drop_duplicates(subset=["trip_id", "stop_sequence"])
    print(f"  stop_times: {before} -> {len(df)} rows after cleaning")
    return df


def clean_trips(df: pd.DataFrame) -> pd.DataFrame:
    before = len(df)
    df = df.dropna(subset=["trip_id", "route_id", "service_id"]).copy()
    df = df.drop_duplicates(subset=["trip_id"])
    print(f"  trips: {before} -> {len(df)} rows after cleaning")
    return df


CLEANERS = {
    "stops": clean_stops,
    "stop_times": clean_stop_times,
    "trips": clean_trips,
}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--in_dir", type=str, default="data/processed")
    parser.add_argument("--out_dir", type=str, default="data/clean")
    args = parser.parse_args()

    in_dir, out_dir = Path(args.in_dir), Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    for name, cleaner in CLEANERS.items():
        path = in_dir / f"{name}.parquet"
        if not path.exists():
            print(f"  [skip] {name}.parquet not found")
            continue
        print(f"Cleaning {name}...")
        df = pd.read_parquet(path)
        df_clean = cleaner(df)
        df_clean.to_parquet(out_dir / f"{name}.parquet", index=False)

    # Pass through any tables without a custom cleaner
    for path in in_dir.glob("*.parquet"):
        if path.stem not in CLEANERS and not (out_dir / path.name).exists():
            pd.read_parquet(path).to_parquet(out_dir / path.name, index=False)


if __name__ == "__main__":
    main()
