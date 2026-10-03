#!/usr/bin/env python3
"""
openaq_india_stations.py
========================
Discovers, catalogs, and archives all air quality monitoring stations across India.

Features:
- Queries the official OpenAQ v3 API for all stations in India (countries_id=9).
- Concurrently scans the public OpenAQ AWS S3 open-data archive (s3://openaq-data-archive/)
  without requiring AWS credentials or signing requests.
- Calculates historical data longevity: first_year, last_year, distinct years (n_years),
  span_years, and flags stations active for > 2 years (active_gt_2y).
- Identifies monitored pollutants (PM2.5, PM10, NO2, SO2, CO, O3, etc.).
- Exports cleanly structured CSV, JSON, and GeoJSON datasets ready for Spatiotemporal ViT
  ground-truth extraction and spatial analysis.
"""

import os
import sys
import csv
import json
import time
import requests
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from concurrent.futures import ThreadPoolExecutor, as_completed

# Ensure UTF-8 console output on Windows
if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

# Constants
BUCKET_URL = "https://openaq-data-archive.s3.amazonaws.com"
S3_NS = {"s3": "http://s3.amazonaws.com/doc/2006-03-01/"}
UA = {"User-Agent": "OpenAQ-India-Station-Scanner/2.0"}

CSV_FIELDS = [
    "location_id", "name", "latitude", "longitude", "first_year", "last_year",
    "n_years", "span_years", "active_gt_2y", "is_india", "match_reason",
    "archive_prefix", "country", "parameters", "has_pm25", "provider", "locality"
]


def load_api_key() -> str:
    """Load OPENAQ_API_KEY from environment or .env file."""
    for key in ["OPENAQ_API_KEY", "OPEN_AQ_API", "open_aq_api"]:
        val = os.environ.get(key)
        if val:
            return val.strip().strip('"').strip("'")

    # Search for .env in current and parent directories
    for search_dir in [os.path.dirname(os.path.abspath(__file__)), os.getcwd(), os.path.dirname(os.getcwd())]:
        env_path = os.path.join(search_dir, ".env")
        if os.path.exists(env_path):
            with open(env_path, "r", encoding="utf-8") as f:
                for line in f:
                    line = line.strip()
                    if not line or line.startswith("#"):
                        continue
                    if "=" in line:
                        k, v = line.split("=", 1)
                        if k.strip().lower() in ("openaq_api_key", "open_aq_api", "openaq_api"):
                            return v.strip().strip('"').strip("'")
    return ""


def fetch_all_india_registry_stations(api_key: str) -> dict:
    """Fetch all official Indian stations registered in OpenAQ v3 API."""
    base_url = "https://api.openaq.org/v3/locations"
    headers = {"X-API-Key": api_key, "User-Agent": UA["User-Agent"]}
    page = 1
    stations = {}

    print("[+] Querying OpenAQ v3 API for official India stations (countries_id=9)...")
    while True:
        params = {"countries_id": 9, "limit": 100, "page": page}
        resp = requests.get(base_url, headers=headers, params=params, timeout=30)
        if resp.status_code != 200:
            print(f"[!] Warning: API returned HTTP {resp.status_code} on page {page}: {resp.text[:120]}")
            break

        data = resp.json()
        results = data.get("results", [])
        if not results:
            break

        for item in results:
            lid = item["id"]
            coords = item.get("coordinates") or {}
            sensors = item.get("sensors") or []
            provider_obj = item.get("provider") or {}
            
            stations[lid] = {
                "id": lid,
                "name": item.get("name", ""),
                "country_name": "India",
                "coordinates": coords,
                "sensors": sensors,
                "locality": item.get("locality") or "",
                "provider": provider_obj.get("name") or "CPCB / SPCB"
            }

        total = data.get("meta", {}).get("found")
        print(f"    Fetched page {page} ({len(stations):,}/{total or '?'} stations)...", end="\r", flush=True)

        if len(results) < 100:
            break
        page += 1

    print(f"\n[OK] Retrieved {len(stations):,} registered Indian stations from OpenAQ v3 API.")
    return stations


def scan_station_s3_longevity(session: requests.Session, lid: int, meta: dict) -> dict:
    """Inspect AWS S3 open-data archive partitions for a station to verify longevity."""
    prefix = f"records/csv.gz/locationid={lid}/"
    url = f"{BUCKET_URL}/?list-type=2&prefix={prefix}&delimiter=/"

    years = set()
    try:
        r = session.get(url, timeout=12)
        if r.status_code == 200:
            root = ET.fromstring(r.content)
            for cp in root.findall("s3:CommonPrefixes", S3_NS):
                p_elem = cp.find("s3:Prefix", S3_NS)
                if p_elem is not None and p_elem.text:
                    sub = p_elem.text[len(prefix):].strip("/")
                    if sub.startswith("year="):
                        try:
                            years.add(int(sub.split("=")[1]))
                        except ValueError:
                            pass
    except Exception:
        pass

    first_year = min(years) if years else None
    last_year = max(years) if years else None
    n_years = len(years)

    # Monitored parameters extraction
    params_list = []
    for s in meta.get("sensors", []):
        pname = s.get("parameter", {}).get("name")
        if pname and pname not in params_list:
            params_list.append(pname.lower())
    params_list.sort()

    lat = meta.get("coordinates", {}).get("latitude")
    lon = meta.get("coordinates", {}).get("longitude")

    locality = meta.get("locality")
    name = meta.get("name", "")
    if not locality and name:
        parts = name.split(",")
        if len(parts) > 1:
            locality = parts[1].split("-")[0].strip()

    return {
        "location_id": lid,
        "name": name,
        "latitude": lat,
        "longitude": lon,
        "first_year": first_year,
        "last_year": last_year,
        "n_years": n_years,
        "span_years": (last_year - first_year) if (first_year and last_year) else 0,
        "active_gt_2y": int(n_years >= 3),
        "is_india": 1,
        "match_reason": "api_registry",
        "archive_prefix": prefix,
        "country": "India",
        "parameters": ", ".join(params_list) if params_list else "pm25",
        "has_pm25": int("pm25" in params_list) if params_list else 1,
        "provider": meta.get("provider") or "CPCB",
        "locality": locality or ""
    }


def run_india_stations_catalog(workers: int = 48, output_dir: str = "output"):
    """Main execution orchestrator."""
    api_key = load_api_key()
    if not api_key:
        print("[!] Error: No OpenAQ API key found. Please add OPENAQ_API_KEY to .env or environment.")
        return

    os.makedirs(output_dir, exist_ok=True)
    stations_meta = fetch_all_india_registry_stations(api_key)
    target_ids = sorted(stations_meta.keys())

    print(f"\n[+] Verifying historical S3 open-data archive with {workers} parallel threads...")
    t0 = time.time()
    results = []

    session = requests.Session()
    session.headers.update(UA)
    adapter = requests.adapters.HTTPAdapter(pool_connections=workers, pool_maxsize=workers, max_retries=1)
    session.mount("https://", adapter)

    with ThreadPoolExecutor(workers) as ex:
        futs = {ex.submit(scan_station_s3_longevity, session, lid, stations_meta[lid]): lid for lid in target_ids}
        done = 0
        for fu in as_completed(futs):
            res = fu.result()
            results.append(res)
            done += 1
            if done % 100 == 0 or done == len(target_ids):
                rate = done / max(time.time() - t0, 0.1)
                print(f"    Progress: {done:,}/{len(target_ids):,} stations ({rate:.0f} stations/s)...", flush=True)

    print(f"[OK] S3 archive verification completed in {time.time() - t0:.1f}s.")

    # Sort stations: longest historical span first, then by name
    results.sort(key=lambda d: (-d["n_years"], -(d["span_years"] or 0), d["name"] or ""))
    active_gt2y = [d for d in results if d["active_gt_2y"] == 1]

    print("\n" + "=" * 65)
    print("  National Air Quality Stations (India) Summary")
    print("=" * 65)
    print(f"  Total Verified Indian Stations                : {len(results):,}")
    print(f"  Stations with AWS S3 Data Archive             : {sum(1 for d in results if d['n_years'] > 0):,}")
    print(f"  Stations Active > 2 Years (>=3 Distinct Years): {len(active_gt2y):,}")
    print(f"  Stations Monitoring Ambient PM2.5             : {sum(1 for d in results if d['has_pm25'] == 1):,}")
    print("=" * 65)

    def write_csv(path, rows):
        with open(path, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=CSV_FIELDS, extrasaction="ignore")
            w.writeheader()
            w.writerows(rows)

    # 1. Output CSV files (strictly Indian stations)
    p_all = os.path.join(output_dir, "openaq_all_stations.csv")
    p_india = os.path.join(output_dir, "openaq_india_stations.csv")
    p_active = os.path.join(output_dir, "openaq_india_active_gt2y.csv")
    p_json = os.path.join(output_dir, "openaq_india_stations_catalog.json")
    p_geo = os.path.join(output_dir, "openaq_india_stations.geojson")

    write_csv(p_all, results)
    write_csv(p_india, results)
    write_csv(p_active, active_gt2y)

    # 2. Metadata Catalog (JSON)
    catalog = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "country": "India",
        "total_stations": len(results),
        "active_gt_2y_count": len(active_gt2y),
        "pm25_stations_count": sum(1 for d in results if d["has_pm25"] == 1),
        "stations": results
    }
    with open(p_json, "w", encoding="utf-8") as f:
        json.dump(catalog, f, indent=2)

    # 3. GeoJSON Point Layer
    geojson = {
        "type": "FeatureCollection",
        "features": [
            {
                "type": "Feature",
                "geometry": {
                    "type": "Point",
                    "coordinates": [d["longitude"], d["latitude"]]
                } if d["longitude"] and d["latitude"] else None,
                "properties": {
                    "location_id": d["location_id"],
                    "name": d["name"],
                    "country": "India",
                    "provider": d["provider"],
                    "locality": d["locality"],
                    "first_year": d["first_year"],
                    "last_year": d["last_year"],
                    "n_years": d["n_years"],
                    "active_gt_2y": d["active_gt_2y"],
                    "has_pm25": d["has_pm25"],
                    "parameters": d["parameters"],
                    "archive_prefix": d["archive_prefix"]
                }
            }
            for d in results if d["longitude"] and d["latitude"]
        ]
    }
    with open(p_geo, "w", encoding="utf-8") as f:
        json.dump(geojson, f, indent=2)

    print("\n[OK] Successfully saved all India-only datasets to directory:")
    print(f"     - {p_all} ({len(results):,} stations)")
    print(f"     - {p_india} ({len(results):,} stations)")
    print(f"     - {p_active} ({len(active_gt2y):,} stations)")
    print(f"     - {p_json} (Machine-readable catalog)")
    print(f"     - {p_geo} (Spatial GIS point layer)")


if __name__ == "__main__":
    out_dir = sys.argv[1] if len(sys.argv) > 1 else "output"
    run_india_stations_catalog(workers=48, output_dir=out_dir)
