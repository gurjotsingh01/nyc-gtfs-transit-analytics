"""
Generates a small sample GTFS feed (in correct GTFS text-file format) covering
a handful of fictional subway-style routes/stops/trips, so the full pipeline
(ingest -> clean -> transform -> mapping -> visualize) can be run end-to-end
without first downloading the real MTA feed.

For real results, download the actual NYC MTA GTFS static feed from
https://www.mta.info/developers and place the extracted .txt files (or the
.zip) into data/gtfs_raw/ before running src/ingest.py.

Usage:
    python generate_sample_gtfs.py
"""
import random
from pathlib import Path

import pandas as pd

random.seed(42)

# Roughly NYC-area coordinates for a handful of fictional stops
STOPS = [
    ("S1", "Fictional Sq", 40.7128, -74.0060),
    ("S2", "Demo Park", 40.7306, -73.9866),
    ("S3", "Sample Heights", 40.7484, -73.9857),
    ("S4", "Test Junction", 40.7580, -73.9855),
    ("S5", "Mock Terminal", 40.7831, -73.9712),
    ("S6", "Placeholder Ave", 40.8075, -73.9626),
]

ROUTES = ["R1", "R2", "R3"]


def main():
    out_dir = Path("data/gtfs_raw")
    out_dir.mkdir(parents=True, exist_ok=True)

    stops_df = pd.DataFrame(STOPS, columns=["stop_id", "stop_name", "stop_lat", "stop_lon"])
    stops_df.to_csv(out_dir / "stops.txt", index=False)

    routes_df = pd.DataFrame({
        "route_id": ROUTES,
        "route_short_name": ROUTES,
        "route_long_name": [f"Demo Line {r}" for r in ROUTES],
        "route_type": [1] * len(ROUTES),
    })
    routes_df.to_csv(out_dir / "routes.txt", index=False)

    trips_rows, stop_times_rows = [], []
    trip_counter = 0
    for route_id in ROUTES:
        for trip_num in range(20):  # 20 trips per route
            trip_id = f"{route_id}_T{trip_counter}"
            trips_rows.append({
                "trip_id": trip_id, "route_id": route_id, "service_id": "WEEKDAY",
            })
            start_seconds = 5 * 3600 + trip_num * 600  # spread trips every 10 min from 5am
            for seq, stop_id in enumerate([s[0] for s in STOPS]):
                arr = start_seconds + seq * 180  # 3 min between stops
                dep = arr + 30
                stop_times_rows.append({
                    "trip_id": trip_id, "arrival_time": seconds_to_gtfs(arr),
                    "departure_time": seconds_to_gtfs(dep), "stop_id": stop_id,
                    "stop_sequence": seq,
                })
            trip_counter += 1

    pd.DataFrame(trips_rows).to_csv(out_dir / "trips.txt", index=False)
    pd.DataFrame(stop_times_rows).to_csv(out_dir / "stop_times.txt", index=False)

    calendar_df = pd.DataFrame([{
        "service_id": "WEEKDAY", "monday": 1, "tuesday": 1, "wednesday": 1,
        "thursday": 1, "friday": 1, "saturday": 0, "sunday": 0,
        "start_date": "20260101", "end_date": "20261231",
    }])
    calendar_df.to_csv(out_dir / "calendar.txt", index=False)

    print(f"Sample GTFS feed written to {out_dir}/")
    print(f"  stops={len(stops_df)} routes={len(routes_df)} "
          f"trips={len(trips_rows)} stop_times={len(stop_times_rows)}")


def seconds_to_gtfs(seconds: int) -> str:
    h, rem = divmod(seconds, 3600)
    m, s = divmod(rem, 60)
    return f"{h:02d}:{m:02d}:{s:02d}"


if __name__ == "__main__":
    main()
