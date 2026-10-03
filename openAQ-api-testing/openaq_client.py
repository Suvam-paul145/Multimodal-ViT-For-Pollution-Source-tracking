"""
OpenAQ v3 API Client for CPCB Air Quality Monitoring (India)
Designed for the Spatiotemporal ViT Air Quality Research Project.
"""

import os
import sys
import requests
import pandas as pd
from typing import Dict, Any, List, Optional
from dotenv import load_dotenv

# Ensure UTF-8 output encoding for Windows terminals
if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass


class OpenAQClient:
    """
    Client for OpenAQ v3 API with specialized support for
    India CPCB CAAQMS stations and PM2.5 monitoring.
    """
    BASE_URL = "https://api.openaq.org/v3"
    INDIA_COUNTRY_ID = 9
    CPCB_PROVIDER_ID = 168
    PM25_PARAMETER_ID = 2

    # Standard CPCB AQI Breakpoints for PM2.5 (24-hr average in µg/m³)
    AQI_BREAKPOINTS = [
        (0, 30, "Good", "🟢"),
        (31, 60, "Satisfactory", "🟡"),
        (61, 90, "Moderate", "🟠"),
        (91, 120, "Poor", "🔴"),
        (121, 250, "Very Poor", "🟣"),
        (251, float("inf"), "Severe", "🟤")
    ]

    # Major Indian Cities & Industrial Clusters Centroids
    KNOWN_INDIAN_CITIES = {
        "haldia": (22.06047, 88.109737),
        "kolkata": (22.5726, 88.3639),
        "howrah": (22.5958, 88.2636),
        "kalyani": (22.9750, 88.4344),
        "barrackpore": (22.7667, 88.3667),
        "durgapur": (23.5204, 87.3119),
        "asansol": (23.6739, 86.9524),
        "siliguri": (26.7271, 88.3953),
        "delhi": (28.6139, 77.2090),
        "new delhi": (28.6139, 77.2090),
        "gurugram": (28.4595, 77.0266),
        "noida": (28.5355, 77.3910),
        "ghaziabad": (28.6692, 77.4538),
        "faridabad": (28.4089, 77.3178),
        "mumbai": (19.0760, 72.8777),
        "navi mumbai": (19.0330, 73.0297),
        "thane": (19.2183, 72.9781),
        "pune": (18.5204, 73.8567),
        "bengaluru": (12.9716, 77.5946),
        "bangalore": (12.9716, 77.5946),
        "chennai": (13.0827, 80.2707),
        "hyderabad": (17.3850, 78.4867),
        "ahmedabad": (23.0225, 72.5714),
        "surat": (21.1702, 72.8311),
        "lucknow": (26.8467, 80.9462),
        "kanpur": (26.4499, 80.3319),
        "patna": (25.5941, 85.1376),
        "gaya": (24.7914, 85.0002),
        "jaipur": (26.9124, 75.7873),
        "jodhpur": (26.2389, 73.0243),
        "chandigarh": (30.7333, 76.7794),
        "bhopal": (23.2599, 77.4126),
        "indore": (22.7196, 75.8577),
        "varanasi": (25.3176, 82.9739),
        "agra": (27.1767, 78.0081),
        "visakhapatnam": (17.6868, 83.2185),
        "vijayawada": (16.5062, 80.6480),
        "coimbatore": (11.0168, 76.9558),
        "kochi": (9.9312, 76.2673),
        "thiruvananthapuram": (8.5241, 76.9366),
        "guwahati": (26.1445, 91.7362),
        "nagpur": (21.1458, 79.0882),
        "ranchi": (23.3441, 85.3096),
        "jamshedpur": (22.8046, 86.2029),
        "bhubaneswar": (20.2961, 85.8245),
        "cuttack": (20.4625, 85.8828),
        "amritsar": (31.6340, 74.8723),
        "ludhiana": (30.9010, 75.8573)
    }

    def __init__(self, api_key: Optional[str] = None, env_path: Optional[str] = None):
        """
        Initialize OpenAQClient.
        Loads API key from argument, environment variable OPENAQ_API_KEY, or .env file (open_aq_api).
        """
        if env_path is None:
            # Default to .env in current file's directory
            env_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".env")
        
        load_dotenv(env_path)
        self.api_key = api_key or os.getenv("open_aq_api") or os.getenv("OPENAQ_API_KEY")

        if not self.api_key:
            raise ValueError(
                f"API Key not found. Please ensure 'open_aq_api' is set in {env_path} "
                "or pass api_key to OpenAQClient."
            )

        self.session = requests.Session()
        self.session.headers.update({
            "X-API-Key": self.api_key.strip(),
            "Accept": "application/json"
        })

    def _get(self, endpoint: str, params: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Internal helper for GET requests with clean error handling."""
        url = f"{self.BASE_URL}/{endpoint.lstrip('/')}"
        try:
            response = self.session.get(url, params=params, timeout=15)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.HTTPError as e:
            status = response.status_code if response else "Unknown"
            err_msg = f"HTTP {status} on {url}: {response.text}"
            raise RuntimeError(err_msg) from e
        except requests.exceptions.RequestException as e:
            raise RuntimeError(f"Network error querying {url}: {str(e)}") from e

    @staticmethod
    def get_aqi_category(pm25_value: Optional[float]) -> Dict[str, str]:
        """Categorize PM2.5 concentration (µg/m³) according to Indian CPCB standards."""
        if pm25_value is None:
            return {"category": "N/A", "icon": "⚪", "range": "No data"}
        for low, high, category, icon in OpenAQClient.AQI_BREAKPOINTS:
            if low <= pm25_value <= high:
                return {"category": category, "icon": icon, "range": f"{low}-{high} µg/m³"}
        return {"category": "Unknown", "icon": "⚪", "range": "Unknown"}

    def get_location_details(self, location_id: int) -> Dict[str, Any]:
        """
        Fetch complete details and metadata for a specific station.
        Includes coordinates, locality, provider, owner, and all attached sensors.
        """
        res = self._get(f"/locations/{location_id}")
        results = res.get("results", [])
        if not results:
            raise ValueError(f"No station found with Location ID {location_id}")
        return results[0]

    def get_latest_measurements(self, location_id: int) -> List[Dict[str, Any]]:
        """
        Fetch latest live readings for all sensors at a given station.
        """
        res = self._get(f"/locations/{location_id}/latest")
        return res.get("results", [])

    def get_station_summary(self, location_id: int) -> Dict[str, Any]:
        """
        Fetches metadata + latest sensor measurements combined into a structured summary.
        """
        loc = self.get_location_details(location_id)
        latest_list = self.get_latest_measurements(location_id)
        latest_map = {item.get("sensorsId"): item for item in latest_list}

        sensors_summary = []
        pm25_latest = None

        for s in loc.get("sensors", []):
            s_id = s.get("id")
            param = s.get("parameter", {})
            param_name = param.get("name")
            unit = param.get("units")
            display_name = param.get("displayName") or param_name
            
            latest_record = latest_map.get(s_id)
            val = latest_record.get("value") if latest_record else None
            dt_local = latest_record.get("datetime", {}).get("local") if latest_record else None

            sensor_info = {
                "sensor_id": s_id,
                "parameter": param_name,
                "display_name": display_name,
                "units": unit,
                "latest_value": val,
                "timestamp_local": dt_local
            }
            sensors_summary.append(sensor_info)

            if param_name == "pm25" and val is not None:
                pm25_latest = {
                    "sensor_id": s_id,
                    "value": val,
                    "units": unit,
                    "timestamp_local": dt_local,
                    "aqi": self.get_aqi_category(val)
                }

        coords = loc.get("coordinates") or {}
        return {
            "location_id": loc.get("id"),
            "name": loc.get("name"),
            "locality": loc.get("locality"),
            "latitude": coords.get("latitude"),
            "longitude": coords.get("longitude"),
            "provider": loc.get("provider", {}).get("name"),
            "owner": loc.get("owner", {}).get("name"),
            "last_reported": loc.get("datetimeLast", {}).get("local"),
            "pm25": pm25_latest,
            "sensors": sensors_summary
        }

    def get_sensor_measurements(
        self,
        sensor_id: int,
        datetime_from: Optional[str] = None,
        datetime_to: Optional[str] = None,
        limit: int = 100
    ) -> pd.DataFrame:
        """
        Fetch time-series measurements for a specific sensor.
        Returns a clean pandas DataFrame.
        """
        params: Dict[str, Any] = {"limit": min(limit, 1000)}
        if datetime_from:
            params["datetime_from"] = datetime_from
        if datetime_to:
            params["datetime_to"] = datetime_to

        res = self._get(f"/sensors/{sensor_id}/measurements", params=params)
        raw_results = res.get("results", [])

        records = []
        for r in raw_results:
            period = r.get("period", {})
            param = r.get("parameter", {})
            records.append({
                "sensor_id": sensor_id,
                "parameter": param.get("name"),
                "value": r.get("value"),
                "units": param.get("units"),
                "time_from_utc": period.get("datetimeFrom", {}).get("utc"),
                "time_to_utc": period.get("datetimeTo", {}).get("utc"),
                "time_local": period.get("datetimeTo", {}).get("local")
            })

        df = pd.DataFrame(records)
        if not df.empty and "time_local" in df.columns:
            df["time_local"] = pd.to_datetime(df["time_local"])
            df.sort_values(by="time_local", ascending=False, inplace=True)
            df.reset_index(drop=True, inplace=True)
        return df

    def search_nearby_locations(
        self,
        latitude: float,
        longitude: float,
        radius_meters: int = 25000,
        only_cpcb: bool = True,
        pm25_only: bool = True,
        limit: int = 20
    ) -> List[Dict[str, Any]]:
        """
        Find air quality monitoring stations near specific coordinates across India.
        Note: OpenAQ v3 enforces radius <= 25000 meters (25 km).
        """
        # Clamp radius to maximum allowed 25,000 meters
        clamped_radius = min(max(100, radius_meters), 25000)

        params: Dict[str, Any] = {
            "coordinates": f"{latitude},{longitude}",
            "radius": clamped_radius,
            "countries_id": self.INDIA_COUNTRY_ID,
            "limit": limit
        }
        if only_cpcb:
            params["providers_id"] = self.CPCB_PROVIDER_ID
        if pm25_only:
            params["parameters_id"] = self.PM25_PARAMETER_ID

        res = self._get("/locations", params=params)
        return res.get("results", [])

    def search_locations_by_keyword(
        self,
        keyword: str,
        only_cpcb: bool = True,
        radius_km: float = 25.0
    ) -> List[Dict[str, Any]]:
        """
        Search stations across India by city name, keyword, or location ID.
        If keyword is numeric, directly fetches that location ID.
        If keyword matches a known Indian city, queries its geographic coordinate centroid.
        Otherwise searches both recent descending and ascending stations.
        """
        cleaned_kw = keyword.strip().lower()

        # 1. Direct ID lookup
        if cleaned_kw.isdigit():
            try:
                loc = self.get_location_details(int(cleaned_kw))
                return [loc]
            except Exception:
                return []

        # 2. Check known city centroids
        for city_key, coords in self.KNOWN_INDIAN_CITIES.items():
            if city_key in cleaned_kw or cleaned_kw in city_key:
                return self.search_nearby_locations(
                    latitude=coords[0],
                    longitude=coords[1],
                    radius_meters=int(min(radius_km, 25.0) * 1000),
                    only_cpcb=only_cpcb,
                    pm25_only=True,
                    limit=20
                )

        # 3. Fallback: Search across both top recent and ascending stations
        results_map = {}
        for sort_order in ["desc", "asc"]:
            params: Dict[str, Any] = {
                "countries_id": self.INDIA_COUNTRY_ID,
                "parameters_id": self.PM25_PARAMETER_ID,
                "sort_order": sort_order,
                "limit": 100
            }
            if only_cpcb:
                params["providers_id"] = self.CPCB_PROVIDER_ID

            try:
                res = self._get("/locations", params=params)
                for st in res.get("results", []):
                    name = (st.get("name") or "").lower()
                    locality = (st.get("locality") or "").lower()
                    if cleaned_kw in name or cleaned_kw in locality:
                        results_map[st["id"]] = st
            except Exception:
                pass

        return list(results_map.values())
