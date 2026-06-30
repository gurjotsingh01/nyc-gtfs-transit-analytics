"""
Stage 1: Ingestion.
Loads GTFS static feed text files into pandas DataFrames.

GTFS feeds are standard zipped collections of CSV files (stops.txt, routes.txt,
trips.txt, stop_times.txt, calendar.txt, shapes.txt, etc).

NYC MTA publishes its GTFS static feeds at:
  https://www.mta.info/developers  (look for "GTFS" downloads, subway + bus)

Usage:
    python src/ingest.py --gtfs_dir data/gtfs_raw --out_dir data/processed
"""
import argparse
import zipfile
from pathlib import Path

import pandas as pd

GTFS_FILES = [
    "stops.txt", "routes.txt", "trips.txt", "stop_times.txt",
    "calendar.txt", "shapes.txt",
]


def unzip_if_needed(gtfs_dir: Path) -> Path:
    """If gtfs_dir contains a .zip, extract it; otherwise assume already extracted."""
    zips = list(gtfs_dir.glob("*.zip"))
    if zips:
        extract_to = gtfs_dir / "extracted"
        extract_to.mkdir(exist_ok=True)
        with zipfile.ZipFile(zips[0]) as z:
            z.extractall(extract_to)
        return extract_to
    return gtfs_dir


def load_gtfs(gtfs_dir: str) -> dict:
    gtfs_dir = unzip_if_needed(Path(gtfs_dir))
    tables = {}
    for fname in GTFS_FILES:
        path = gtfs_dir / fname
        if path.exists():
            tables[fname.replace(".txt", "")] = pd.read_csv(path, low_memory=False)
        else:
            print(f"  [warn] {fname} not found in {gtfs_dir}, skipping")
    return tables


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--gtfs_dir", type=str, default="data/gtfs_raw")
    parser.add_argument("--out_dir", type=str, default="data/processed")
    args = parser.parse_args()

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    tables = load_gtfs(args.gtfs_dir)
    for name, df in tables.items():
        df.to_parquet(out_dir / f"{name}.parquet", index=False)
        print(f"Ingested {name}: {len(df):,} rows -> {out_dir / (name + '.parquet')}")


if __name__ == "__main__":
    main()
