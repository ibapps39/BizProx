#!/usr/bin/env python3
"""
prepare_zips.py — bundle Colorado ZIP-code boundaries for the map page.

The page (index.html) normally downloads the state ZIP (ZCTA) boundary file
from OpenDataDE's GitHub repo on first visit (~26 MB). If you commit a local
copy at data/colorado_zips.json in the same repo, the page loads that instead
(faster and no dependence on the external repo).

This script downloads the state file and writes it into data/. Options:

    --bbox minLng minLat maxLng maxLat
        Keep only ZIP polygons intersecting the box, e.g. for the Denver metro:
        --bbox -105.25 39.55 -104.60 39.95
    --simplify DEGREES
        Drop polygon vertices closer than DEGREES apart (~0.001 is "crude"
        boundary quality) to shrink the file. Requires shapely: pip install shapely

Usage:
    python prepare_zips.py                       # full state, exact boundaries
    python prepare_zips.py --bbox -105.25 39.55 -104.60 39.95
    python prepare_zips.py --simplify 0.001
"""

import argparse
import json
import pathlib
import sys
import urllib.request

# 2010 Census ZCTA boundaries for Colorado, hosted by OpenDataDE.
SOURCE_URL = (
    "https://raw.githubusercontent.com/OpenDataDE/State-zip-code-GeoJSON/"
    "master/co_colorado_zip_codes_geo.min.json"
)
ZIP_PROP = "ZCTA5CE10"  # the GeoJSON property holding the 5-digit ZIP code
OUTPUT = pathlib.Path(__file__).resolve().parent / "data" / "colorado_zips.json"


def download_source() -> dict:
    print(f"Downloading {SOURCE_URL} ...")
    with urllib.request.urlopen(SOURCE_URL, timeout=120) as resp:
        return json.loads(resp.read().decode("utf-8"))


def intersects_bbox(feature: dict, bbox: list[float]) -> bool:
    # Bounding-box test on the geometry's own extent: good enough to decide
    # whether a polygon belongs in the area of interest.
    lngs, lats = [], []

    def walk(coords):
        for item in coords:
            if isinstance(item[0], (int, float)):
                lngs.append(item[0])
                lats.append(item[1])
            else:
                walk(item)

    walk(feature["geometry"]["coordinates"])
    return not (max(lngs) < bbox[0] or min(lngs) > bbox[2]
                or max(lats) < bbox[1] or min(lats) > bbox[3])


def simplify_features(features: list[dict], tolerance: float) -> list[dict]:
    try:
        from shapely.geometry import shape, mapping
    except ImportError:
        sys.exit("--simplify requires shapely: pip install shapely")
    out = []
    for f in features:
        geom = shape(f["geometry"]).simplify(tolerance, preserve_topology=True)
        if geom.is_empty:
            continue
        f = dict(f)
        f["geometry"] = mapping(geom)
        out.append(f)
    return out


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[1])
    parser.add_argument("--bbox", nargs=4, type=float, metavar=("MINLNG", "MINLAT", "MAXLNG", "MAXLAT"))
    parser.add_argument("--simplify", type=float, metavar="DEGREES")
    args = parser.parse_args()

    geojson = download_source()
    features = geojson["features"]
    print(f"Source file: {len(features)} ZIP polygons")

    if args.bbox:
        features = [f for f in features if intersects_bbox(f, args.bbox)]
        print(f"After --bbox filter: {len(features)} ZIP polygons")

    if args.simplify:
        features = simplify_features(features, args.simplify)
        print(f"After --simplify {args.simplify}: {len(features)} ZIP polygons")

    geojson["features"] = features
    OUTPUT.parent.mkdir(exist_ok=True)
    with OUTPUT.open("w", encoding="utf-8") as fh:
        json.dump(geojson, fh, separators=(",", ":"))
    size_mb = OUTPUT.stat().st_size / 1024 / 1024
    print(f"Wrote {OUTPUT} ({size_mb:.1f} MB, {len(features)} ZIPs).")
    print("Commit it to the repo so the page uses the local copy.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
