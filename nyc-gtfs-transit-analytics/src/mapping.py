"""
Stage 4: Mapping.
Builds a geospatial model of stops/routes using GeoPandas and renders an
interactive Folium map of the network.

Usage:
    python src/mapping.py --in_dir data/clean --out_dir outputs
"""
import argparse
from pathlib import Path

import pandas as pd

try:
    import geopandas as gpd
    from shapely.geometry import Point
    HAS_GEOPANDAS = True
except ImportError:
    HAS_GEOPANDAS = False

try:
    import folium
    HAS_FOLIUM = True
except ImportError:
    HAS_FOLIUM = False


def build_geodataframe(stops: pd.DataFrame):
    if not HAS_GEOPANDAS:
        print("  [warn] geopandas not installed; skipping GeoDataFrame construction")
        return None
    geometry = [Point(xy) for xy in zip(stops["stop_lon"], stops["stop_lat"])]
    gdf = gpd.GeoDataFrame(stops, geometry=geometry, crs="EPSG:4326")
    return gdf


def build_folium_map(stops: pd.DataFrame, out_path: Path):
    if not HAS_FOLIUM:
        print("  [warn] folium not installed; skipping interactive map")
        return
    center_lat = stops["stop_lat"].mean()
    center_lon = stops["stop_lon"].mean()
    m = folium.Map(location=[center_lat, center_lon], zoom_start=11, tiles="CartoDB positron")

    for _, row in stops.iterrows():
        folium.CircleMarker(
            location=[row["stop_lat"], row["stop_lon"]],
            radius=2,
            popup=row.get("stop_name", row["stop_id"]),
            color="#1f77b4",
            fill=True,
            fill_opacity=0.6,
        ).add_to(m)

    m.save(str(out_path))
    print(f"  -> Interactive map saved to {out_path}")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--in_dir", type=str, default="data/clean")
    parser.add_argument("--out_dir", type=str, default="outputs")
    args = parser.parse_args()

    in_dir, out_dir = Path(args.in_dir), Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    stops = pd.read_parquet(in_dir / "stops.parquet")

    gdf = build_geodataframe(stops)
    if gdf is not None:
        gdf.to_file(out_dir / "stops.geojson", driver="GeoJSON")
        print(f"  -> GeoJSON saved to {out_dir / 'stops.geojson'}")

    build_folium_map(stops, out_dir / "subway_stops_map.html")


if __name__ == "__main__":
    main()
