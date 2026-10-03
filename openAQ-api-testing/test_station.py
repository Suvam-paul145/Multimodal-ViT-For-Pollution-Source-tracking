"""
Test a specific OpenAQ / CPCB station by Location ID.
Default Location: 3409321 (Haldia - WBSPCB)
Usage:
    python test_station.py [location_id]
"""

import sys
import os
import argparse
from datetime import datetime, timezone, timedelta
from openaq_client import OpenAQClient

# Ensure UTF-8 console output
if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass


def format_header(title: str) -> str:
    line = "=" * 70
    return f"\n{line}\n  {title}\n{line}"


def test_station(location_id: int, export_csv: bool = True):
    print(format_header(f"OpenAQ CPCB Station Test (Location ID: {location_id})"))
    client = OpenAQClient()

    # 1. Fetch Station Summary
    print(f"\n[1/3] Fetching station details & latest sensor readings from OpenAQ v3...")
    try:
        summary = client.get_station_summary(location_id)
    except Exception as e:
        print(f"[-] Error fetching station {location_id}: {e}")
        return

    # Print Station Information
    print("\n--- Station Metadata ---")
    print(f"Station Name   : {summary['name']}")
    print(f"Location ID    : {summary['location_id']}")
    print(f"Provider       : {summary['provider']} (Central Pollution Control Board)")
    print(f"Owner / Agency : {summary['owner']}")
    print(f"Coordinates    : Lat {summary['latitude']}, Lon {summary['longitude']}")
    print(f"Last Reported  : {summary['last_reported']}")

    # 2. PM2.5 Details & CPCB AQI
    print("\n--- PM2.5 Ground Truth Reading ---")
    pm25 = summary.get("pm25")
    if pm25:
        val = pm25["value"]
        units = pm25["units"]
        dt = pm25["timestamp_local"]
        s_id = pm25["sensor_id"]
        aqi = pm25["aqi"]

        print(f"PM2.5 Sensor ID: {s_id}")
        print(f"Latest PM2.5   : {val:.2f} {units}")
        print(f"Timestamp (IST): {dt}")
        print(f"CPCB Category  : {aqi['icon']} {aqi['category']} (Breakpoint Range: {aqi['range']})")
    else:
        print("[!] No active PM2.5 reading reported for this station currently.")

    # 3. All Sensors at Station
    print("\n--- All Monitored Pollutants & Meteorological Sensors ---")
    print(f"{'Sensor ID':<12} | {'Parameter':<18} | {'Latest Value':<14} | {'Unit':<10} | {'Status'}")
    print("-" * 70)
    for s in summary.get("sensors", []):
        s_id = str(s["sensor_id"])
        name = s["display_name"] or s["parameter"]
        val_str = f"{s['latest_value']:.2f}" if s["latest_value"] is not None else "N/A"
        unit = s["units"] or ""
        status = "Active" if s["latest_value"] is not None else "No data"
        print(f"{s_id:<12} | {name:<18} | {val_str:<14} | {unit:<10} | {status}")

    # 4. Fetch Recent Time-Series Trend for PM2.5
    if pm25:
        pm25_sensor_id = pm25["sensor_id"]
        print(f"\n[2/3] Fetching recent PM2.5 time-series measurements (Sensor ID: {pm25_sensor_id})...")
        
        # Query recent history (past 2-3 days)
        # Using ISO UTC datetime
        dt_now = datetime.now(timezone.utc)
        dt_from = (dt_now - timedelta(days=3)).strftime("%Y-%m-%dT00:00:00Z")

        df = client.get_sensor_measurements(
            sensor_id=pm25_sensor_id,
            datetime_from=dt_from,
            limit=25
        )

        if not df.empty:
            print(f"\n--- Recent PM2.5 Time-Series (Most Recent {len(df)} Points) ---")
            print(f"{'Timestamp (IST)':<26} | {'PM2.5 (µg/m³)':<16} | {'AQI Category'}")
            print("-" * 65)
            for _, row in df.head(15).iterrows():
                time_str = str(row['time_local'])
                val = row['value']
                aqi_cat = client.get_aqi_category(val)
                print(f"{time_str:<26} | {val:<16.2f} | {aqi_cat['icon']} {aqi_cat['category']}")

            # 5. Export to CSV for Model Training/Testing
            if export_csv:
                output_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "output")
                os.makedirs(output_dir, exist_ok=True)
                clean_name = summary['name'].replace(" ", "_").replace("-", "_").replace(",", "").lower()
                csv_path = os.path.join(output_dir, f"station_{location_id}_{clean_name}_pm25.csv")
                df.to_csv(csv_path, index=False)
                print(f"\n[3/3] Exported {len(df)} measurements to:\n      -> {csv_path}")
        else:
            print("No time-series points found in the queried range.")

    print("\n" + "=" * 70)
    print("Test Completed Successfully!")
    print("=" * 70 + "\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Test OpenAQ CPCB Station Data")
    parser.add_argument(
        "location_id",
        type=int,
        nargs="?",
        default=3409321,
        help="OpenAQ Location ID (default: 3409321 for Haldia - WBSPCB)"
    )
    parser.add_argument(
        "--no-csv",
        action="store_true",
        help="Disable automatic CSV export"
    )

    args = parser.parse_args()
    test_station(args.location_id, export_csv=not args.no_csv)
