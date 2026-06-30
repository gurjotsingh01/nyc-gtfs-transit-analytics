# NYC GTFS-Based Transit Analytics & Mapping Engine

A five-stage data pipeline that ingests, cleans, transforms, maps, and
visualizes NYC subway GTFS (General Transit Feed Specification) data to
produce route diagrams, travel-time analytics, and interactive network maps.

## Overview

GTFS is the standard data format public transit agencies (including the MTA)
publish their schedules in. This project builds a reproducible pipeline on
top of that raw feed:

1. **Ingestion** (`src/ingest.py`) — reads raw GTFS `.txt`/`.zip` files
   (`stops`, `routes`, `trips`, `stop_times`, `calendar`) into pandas
   DataFrames and writes them out as Parquet for fast downstream access.
2. **Cleaning** (`src/clean.py`) — drops malformed/duplicate rows, validates
   stop coordinates against an NYC bounding box, and enforces correct dtypes.
3. **Transformation** (`src/transform.py`) — joins `stop_times` and `trips` to
   compute stop-to-stop segment travel times and per-route summary statistics
   (trip counts, average stops per trip).
4. **Mapping** (`src/mapping.py`) — builds a GeoDataFrame of stops and renders
   an interactive Folium HTML map of the network.
5. **Visualization** (`src/visualize.py`) — generates static charts (top
   routes by trip volume, travel-time distributions, stops-per-route) that
   feed into Tableau/Power BI dashboards built on the same transformed tables.

## Project structure

```
nyc-gtfs-transit-analytics/
├── data/
│   ├── gtfs_raw/        # raw GTFS feed (not included — see Data Source below)
│   ├── processed/       # ingested Parquet tables
│   ├── clean/           # cleaned/validated tables
│   └── transformed/     # route summaries, segment travel times
├── src/
│   ├── ingest.py
│   ├── clean.py
│   ├── transform.py
│   ├── mapping.py
│   └── visualize.py
├── generate_sample_gtfs.py   # creates a small valid sample feed for smoke-testing
├── requirements.txt
└── README.md
```

## Data source

This repo does not ship MTA data. Download the real NYC subway GTFS static
feed from the official MTA developer resources page:

**https://www.mta.info/developers**

Place the downloaded `.zip` (or its extracted `.txt` files) into
`data/gtfs_raw/` before running the pipeline.

For a quick smoke test without downloading anything, run:

```bash
python generate_sample_gtfs.py
```

This writes a small, correctly-formatted sample feed (fictional stops/routes)
to `data/gtfs_raw/` so you can confirm the full pipeline runs end-to-end
before pointing it at the real MTA feed.

## Setup

```bash
python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

## Usage

```bash
# 1. Get GTFS data into data/gtfs_raw/ (or run generate_sample_gtfs.py)
python generate_sample_gtfs.py

# 2. Run the five-stage pipeline
python src/ingest.py    --gtfs_dir data/gtfs_raw   --out_dir data/processed
python src/clean.py     --in_dir   data/processed  --out_dir data/clean
python src/transform.py --in_dir   data/clean      --out_dir data/transformed
python src/mapping.py   --in_dir   data/clean      --out_dir outputs
python src/visualize.py --in_dir   data/transformed --out_dir outputs/figures
```

Outputs land in `outputs/` (interactive map, GeoJSON) and
`outputs/figures/` (static charts). `data/transformed/route_summary.csv`
is also ready to drop straight into Tableau or Power BI for dashboarding.

## Use cases

The route-level and stop-level tables this pipeline produces are designed to
support civic-tech / nonprofit applications such as:
- **Mobility programs** — identifying low-frequency routes/stops that may
  need service improvements
- **Community planning** — overlaying stop density with neighborhood data
- **Equitable transit access** — flagging areas with sparse coverage relative
  to population

## Tech stack

Python, pandas, GeoPandas, Shapely, Folium, Matplotlib, Seaborn, Parquet;
outputs designed for downstream use in Tableau and Power BI.

## Future work

- Incorporate GTFS-Realtime feeds for live delay/headway analysis
- Add demographic overlays (Census tract data) for equity analysis
- Automate Tableau/Power BI dashboard refresh from `data/transformed/`
