"""
Utility to export CPCB PM2.5 ground truth time-series dataset from OpenAQ v3.
Formats data specifically for the Spatiotemporal ViT feature store.

Usage:
    python export_dataset.py --location 3409321 --days 7
    python export_dataset.py --location 3409321 --limit 500
"""

import os
import sys
import argparse
from datetime import datetime, timezone, timedelta
from openaq_client import OpenAQClient

# Ensure UTF-8 console output
if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass


def export_pm25_dataset(location_id: int, days: int = 7, limit: int = 500, output_dir: str = "output"):
    client = OpenAQClient()

    print(f"\n[+] Fetching station metadata for Location ID: {location_id}...")
    summary = client.get_station_summary(location_id)
    station_name = summary["name"]
    lat = summary["latitude"]
    lon = summary["longitude"]
    provider = summary["provider"]

    pm25_info = summary.get("pm25")
    if not pm25_info:
        print(f"[-] Error: Location {location_id} does not have an active PM2.5 sensor.")
        return

    sensor_id = pm25_info["sensor_id"]
    print(f"    Station: {station_name}")
    print(f"    Coordinates: ({lat}, {lon})")
    print(f"    PM2.5 Sensor ID: {sensor_id}")

    # Compute date range
    dt_now = datetime.now(timezone.utc)
    dt_from = (dt_now - timedelta(days=days)).strftime("%Y-%m-%dT00:00:00Z")
    print(f"[+] Requesting PM2.5 time-series from {dt_from} (past {days} days, limit={limit})...")

    df = client.get_sensor_measurements(
        sensor_id=sensor_id,
        datetime_from=dt_from,
        limit=limit
    )

    if df.empty:
        print("[-] No records returned for this range.")
        return

    # Add metadata columns for ViT feature store alignment (as per aq-architecture blueprint)
    df["station_id"] = location_id
    df["station_name"] = station_name
    df["provider"] = provider
    df["latitude"] = lat
    df["longitude"] = lon
    df["cpcb_aqi_category"] = df["value"].apply(lambda v: client.get_aqi_category(v)["category"])

    # Reorder columns
    cols_order = [
        "time_local",
        "station_id",
        "station_name",
        "latitude",
        "longitude",
        "parameter",
        "value",
        "units",
        "cpcb_aqi_category",
        "time_from_utc",
        "time_to_utc"
    ]
    cols_present = [c for c in cols_order if c in df.columns]
    df = df[cols_present]

    # Save to CSV
    os.makedirs(output_dir, exist_ok=True)
    clean_name = station_name.replace(" ", "_").replace("-", "_").replace(",", "").lower()
    filename = f"cpcb_pm25_loc_{location_id}_{clean_name}.csv"
    filepath = os.path.join(output_dir, filename)
    df.to_csv(filepath, index=False)

    print(f"\n[✓] Successfully exported {len(df)} measurements:")
    print(f"    File: {filepath}")
    print(f"    Date Range: {df['time_local'].min()} to {df['time_local'].max()}")
    print(f"    PM2.5 Mean: {df['value'].mean():.2f} µg/m³, Min: {df['value'].min():.2f}, Max: {df['value'].max():.2f}\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Export CPCB PM2.5 Time-Series Dataset")
    parser.add_argument("--location", type=int, default=3409321, help="OpenAQ Location ID (default: 3409321)")
    parser.add_argument("--days", type=int, default=7, help="Number of days of history to request (default: 7)")
    parser.add_argument("--limit", type=int, default=500, help="Max records to fetch (default: 500)")
    parser.add_argument("--output-dir", type=str, default="output", help="Output directory path")

    args = parser.parse_args()
    export_pm25_dataset(location_id=args.location, days=args.days, limit=args.limit, output_dir=args.output_dir)
