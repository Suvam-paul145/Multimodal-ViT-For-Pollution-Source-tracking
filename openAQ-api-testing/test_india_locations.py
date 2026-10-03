"""
Interactive Test Tool for CPCB PM2.5 Air Quality Across India via OpenAQ v3
Supports:
1. Preset Indian Cities / Clusters (Kolkata, Delhi NCR, Mumbai, Bengaluru, Chennai, Hyderabad, Haldia)
2. Custom GPS Coordinates (Latitude, Longitude) and Search Radius
3. Keyword Search (City name, Landmark, State Board)
4. Specific Location ID (e.g. 3409321)
"""

import sys
import os
import argparse
from typing import List, Dict, Any
from openaq_client import OpenAQClient

# Ensure UTF-8 console output
if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass

# Convenient Preset Coordinates Across India
PRESET_LOCATIONS = {
    "1": {
        "name": "Kolkata & Howrah (West Bengal)",
        "lat": 22.5726,
        "lon": 88.3639,
        "radius": 25000
    },
    "2": {
        "name": "Haldia Industrial Port (West Bengal)",
        "lat": 22.06047,
        "lon": 88.109737,
        "radius": 15000
    },
    "3": {
        "name": "Kalyani / JISCE & Nadia Region (West Bengal)",
        "lat": 22.9750,
        "lon": 88.4344,
        "radius": 25000
    },
    "4": {
        "name": "Delhi NCR (Central Delhi)",
        "lat": 28.6139,
        "lon": 77.2090,
        "radius": 25000
    },
    "5": {
        "name": "Mumbai & Navi Mumbai (Maharashtra)",
        "lat": 19.0760,
        "lon": 72.8777,
        "radius": 25000
    },
    "6": {
        "name": "Bengaluru (Karnataka)",
        "lat": 12.9716,
        "lon": 77.5946,
        "radius": 25000
    },
    "7": {
        "name": "Chennai (Tamil Nadu)",
        "lat": 13.0827,
        "lon": 80.2707,
        "radius": 25000
    },
    "8": {
        "name": "Hyderabad (Telangana)",
        "lat": 17.3850,
        "lon": 78.4867,
        "radius": 25000
    }
}


def display_station_table(client: OpenAQClient, stations: List[Dict[str, Any]], fetch_latest: bool = True):
    if not stations:
        print("\n[-] No CPCB PM2.5 monitoring stations found for this query.")
        return

    print(f"\nFound {len(stations)} Station(s):")
    header = f"{'Loc ID':<10} | {'Station Name':<38} | {'Lat, Lon':<20} | {'PM2.5 (µg/m³)':<15} | {'AQI Category'}"
    print("-" * 105)
    print(header)
    print("-" * 105)

    for st in stations:
        loc_id = st.get("id")
        name = st.get("name") or "Unknown"
        if len(name) > 36:
            name = name[:33] + "..."
        coords = st.get("coordinates") or {}
        lat = coords.get("latitude")
        lon = coords.get("longitude")
        coord_str = f"{lat:.4f}, {lon:.4f}" if lat and lon else "N/A"

        pm25_val_str = "..."
        aqi_str = "..."

        if fetch_latest and loc_id:
            try:
                latest_res = client.get_latest_measurements(loc_id)
                # Find PM2.5 sensor reading in latest
                pm25_sensors = [
                    s for s in st.get("sensors", [])
                    if s.get("parameter", {}).get("name") == "pm25"
                ]
                pm25_sensor_ids = {s.get("id") for s in pm25_sensors}
                
                # Match latest
                pm25_val = None
                for item in latest_res:
                    if item.get("sensorsId") in pm25_sensor_ids or not pm25_sensor_ids:
                        pm25_val = item.get("value")
                        break

                if pm25_val is not None:
                    pm25_val_str = f"{pm25_val:.2f}"
                    cat = client.get_aqi_category(pm25_val)
                    aqi_str = f"{cat['icon']} {cat['category']}"
                else:
                    pm25_val_str = "No Live Data"
                    aqi_str = "⚪ N/A"
            except Exception:
                pm25_val_str = "Fetch Error"
                aqi_str = "⚪ Error"

        print(f"{loc_id:<10} | {name:<38} | {coord_str:<20} | {pm25_val_str:<15} | {aqi_str}")
    print("-" * 105)


def run_presets(client: OpenAQClient, choice: str):
    if choice not in PRESET_LOCATIONS:
        print("[!] Invalid preset choice.")
        return
    preset = PRESET_LOCATIONS[choice]
    print(f"\n[+] Searching CPCB PM2.5 stations near: {preset['name']}")
    print(f"    Coordinates: ({preset['lat']}, {preset['lon']}), Search Radius: {preset['radius']/1000:.1f} km")
    stations = client.search_nearby_locations(
        latitude=preset["lat"],
        longitude=preset["lon"],
        radius_meters=preset["radius"],
        only_cpcb=True,
        pm25_only=True,
        limit=10
    )
    display_station_table(client, stations, fetch_latest=True)


def run_custom_coords(client: OpenAQClient):
    print("\n--- Enter Custom Coordinates (WGS84) ---")
    try:
        lat = float(input("Enter Latitude (e.g. 22.5726): ").strip())
        lon = float(input("Enter Longitude (e.g. 88.3639): ").strip())
        radius_input = input("Enter Search Radius in km (default 25 km, max 25 km): ").strip()
        radius_km = float(radius_input) if radius_input else 25.0
        radius_meters = int(min(radius_km, 25.0) * 1000)

        print(f"\n[+] Querying stations near ({lat}, {lon}) within {radius_meters/1000:.1f} km...")
        stations = client.search_nearby_locations(
            latitude=lat,
            longitude=lon,
            radius_meters=radius_meters,
            only_cpcb=True,
            pm25_only=True,
            limit=15
        )
        display_station_table(client, stations, fetch_latest=True)
    except ValueError as e:
        print(f"[!] Invalid input: {e}")


def run_keyword_search(client: OpenAQClient):
    kw = input("\nEnter City, Locality, or Station keyword (e.g. 'Haldia', 'Victoria', 'Delhi', 'Gaya'): ").strip()
    if not kw:
        return
    print(f"\n[+] Searching CPCB stations matching '{kw}' across India...")
    stations = client.search_locations_by_keyword(kw, only_cpcb=True, limit_scan=200)
    display_station_table(client, stations, fetch_latest=True)


def interactive_menu():
    client = OpenAQClient()

    while True:
        print("\n" + "=" * 65)
        print("  OpenAQ v3 CPCB Air Quality Explorer (India)")
        print("=" * 65)
        print("Preset Convenient Locations:")
        for k, v in PRESET_LOCATIONS.items():
            print(f"  [{k}] {v['name']}")
        print("\nSearch Options:")
        print("  [C] Custom Coordinates (Latitude, Longitude, Radius)")
        print("  [K] Keyword Search (Search any Indian City / Landmark)")
        print("  [S] Specific Location ID Details (e.g. 3409321)")
        print("  [Q] Quit")
        print("=" * 65)

        choice = input("Enter your choice: ").strip().upper()

        if choice in PRESET_LOCATIONS:
            run_presets(client, choice)
        elif choice == "C":
            run_custom_coords(client)
        elif choice == "K":
            run_keyword_search(client)
        elif choice == "S":
            loc_id_str = input("Enter OpenAQ Location ID (default 3409321): ").strip()
            loc_id = int(loc_id_str) if loc_id_str else 3409321
            from test_station import test_station
            test_station(loc_id)
        elif choice == "Q":
            print("Exiting. Happy researching!")
            break
        else:
            print("[!] Invalid option. Please choose again.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Explore CPCB PM2.5 Across India via OpenAQ")
    parser.add_argument("--preset", type=str, choices=list(PRESET_LOCATIONS.keys()), help="Preset number (1-8)")
    parser.add_argument("--keyword", type=str, help="Search by keyword across India")
    parser.add_argument("--coords", type=str, help="Search by lat,lon (e.g. 22.5726,88.3639)")
    parser.add_argument("--radius", type=float, default=25.0, help="Search radius in km (max 25)")

    args = parser.parse_args()
    client = OpenAQClient()

    if args.preset:
        run_presets(client, args.preset)
    elif args.keyword:
        print(f"\n[+] Searching stations matching '{args.keyword}'...")
        stations = client.search_locations_by_keyword(args.keyword, only_cpcb=True)
        display_station_table(client, stations, fetch_latest=True)
    elif args.coords:
        try:
            lat_str, lon_str = args.coords.split(",")
            lat, lon = float(lat_str.strip()), float(lon_str.strip())
            r_meters = int(min(args.radius, 25.0) * 1000)
            stations = client.search_nearby_locations(lat, lon, radius_meters=r_meters)
            display_station_table(client, stations, fetch_latest=True)
        except Exception as e:
            print(f"[!] Error parsing coords: {e}")
    else:
        interactive_menu()
