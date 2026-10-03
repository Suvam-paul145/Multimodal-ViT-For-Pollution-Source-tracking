# OpenAQ India Air Quality Monitoring Stations — Master Dataset Summary

**Project:** Spatiotemporal Vision Transformer (ViT) Air Quality Forecasting & Ground Truth Label Extraction  
**Dataset Version:** October 2026 (Clean National Release — 100% India Only)  
**Source:** OpenAQ v3 API Registry & OpenAQ AWS S3 Open-Data Archive (`s3://openaq-data-archive/`)

---

## 1. Executive Summary & Key Metrics

A comprehensive scan was conducted across all registered air quality monitoring stations located in **India** (`countries_id=9`). Each station was cross-referenced against the keyless AWS S3 public data archive to analyze historical data longevity, coordinates, sensor parameters, and operational timelines.

| Metric | Count | Description |
|---|:---:|---|
| **Total Indian Stations (`openaq_all_stations.csv`)** | **764** | Complete national registry of CAAQMS, CPCB/SPCB, and research monitors across India |
| **Stations with S3 Archived Historical Data** | **762** | Indian stations with free downloadable daily historical archives in AWS S3 |
| **Stations Active > 2 Years (`active_gt_2y`)** | **399** | Long-term ground-truth monitors with data spanning **$\ge 3$ distinct calendar years** |
| **Stations Monitoring PM2.5 (`has_pm25`)** | **754** | Stations providing ground-truth labels for PM2.5 ViT model training & validation |
| **Longest Monitored Continuous Stations** | **11 Years** | Continuous historical records spanning 2016–2026 (e.g., Delhi, Mumbai, Hyderabad, Chennai) |

---

## 2. Directory Structure & File Locations

All datasets are structured cleanly across `output/` (direct reference), `data/stations/` (archived copy), and `data/samples/`:

```
openAQ-api-testing/
│
├── .env                                 # OpenAQ API credentials
├── README.md                            # Main project overview & CLI usage
│
├── openaq_india_stations.py             # Streamlined India station scanner (API + S3 archive)
├── openaq_client.py                     # OpenAQ v3 REST client
├── export_dataset.py                    # Time-series exporter for ViT training
├── test_station.py                      # Single station test utility
├── test_india_locations.py              # Interactive city/cluster station explorer
│
├── output/                              # Primary Data Assets (100% India Only)
│   ├── openaq_all_stations.csv          # All 764 verified Indian stations
│   ├── openaq_india_stations.csv        # Identical clean national reference catalog (764 rows)
│   ├── openaq_india_active_gt2y.csv     # High-longevity ground truth subset (399 rows, >=3 years)
│   ├── openaq_india_stations_catalog.json # Complete metadata catalog in JSON format
│   ├── openaq_india_stations.geojson    # Spatial GIS point layer for mapping
│   └── INDIA_STATIONS_SUMMARY.md        # This summary report
│
├── data/                                # Master Archive Data Folder
│   ├── stations/                        # Mirrored master station catalogs
│   │   ├── openaq_all_stations.csv
│   │   ├── openaq_india_stations.csv
│   │   ├── openaq_india_active_gt2y.csv
│   │   ├── openaq_india_stations_catalog.json
│   │   └── openaq_india_stations.geojson
│   └── samples/                         # Extracted ground-truth time series
│       └── cpcb_pm25_loc_3409321_haldia.csv
│
├── docs/                                # Project Specifications & Architecture
│   ├── INDIA_STATIONS_SUMMARY.md
│   ├── aq-architecture.html             # Spatiotemporal ViT model architecture
│   └── Final yr project PS .jpg         # Project problem statement
│
└── postman/                             # Postman collection & environment suites
```

---

## 3. Dataset Schema & Column Reference

Each row in `output/openaq_all_stations.csv` and `output/openaq_india_stations.csv` contains the following attributes:

| Column | Type | Example | Description |
|---|---|---|---|
| `location_id` | Integer | `3409321` | Unique OpenAQ station identifier. Used in API queries and S3 partition paths. |
| `name` | String | `"Haldia - WBSPCB-3379574"` | Official station name reported by CPCB / State Pollution Control Board. |
| `latitude` | Float | `22.06047` | WGS84 Latitude coordinate. |
| `longitude` | Float | `88.109737` | WGS84 Longitude coordinate. |
| `first_year` | Integer | `2016` | Earliest calendar year containing data in the S3 bucket. |
| `last_year` | Integer | `2026` | Latest calendar year containing data in the S3 bucket. |
| `n_years` | Integer | `7` | Exact count of **distinct** calendar years with archived records. |
| `span_years` | Integer | `10` | Calendar year span (`last_year - first_year`). |
| `active_gt_2y` | Binary (0/1) | `1` | `1` if `n_years >= 3` (active for more than 2 distinct years), `0` otherwise. |
| `is_india` | Binary (0/1) | `1` | `1` for all stations in this dataset. |
| `match_reason` | String | `"api_registry"` | Detection method (`api_registry` via OpenAQ v3 `countries_id=9`). |
| `archive_prefix` | String | `records/csv.gz/locationid=3409321/` | AWS S3 partition prefix for keyless bulk download. |
| `country` | String | `"India"` | Country name. |
| `parameters` | String | `pm25, pm10, no2, so2, co, o3` | Comma-separated list of ambient pollutants monitored. |
| `has_pm25` | Binary (0/1) | `1` | `1` if the station monitors PM2.5, `0` otherwise. |
| `provider` | String | `WBSPCB` | Responsible agency / State PCB (e.g., CPCB, WBSPCB, DPCC, MPCB). |
| `locality` | String | `Haldia` | City, district, or landmark locality. |

---

## 4. Top Stations by Longevity (Golden Ground-Truth Reference)

The following Indian stations have the longest continuous monitoring histories and are ideal for training the temporal sequence components of the ViT model:

| Location ID | Station Name | City / Locality | State / Board | Distinct Years | Year Span | Monitored Pollutants |
|---|---|---|---|:---:|:---:|---|
| **8039** | Mumbai | Mumbai | AirNow / US Post | 11 | 2016–2026 | PM2.5 |
| **8118** | New Delhi | New Delhi | AirNow / US Post | 11 | 2016–2026 | PM2.5 |
| **8557** | Hyderabad | Hyderabad | AirNow / US Post | 11 | 2016–2026 | PM2.5 |
| **8558** | Chennai | Chennai | AirNow / US Post | 11 | 2016–2026 | PM2.5 |
| **301** | Vikas Sadan, Gurugram | Gurugram | HSPCB / CPCB | 9 | 2016–2026 | PM2.5, PM10, NO2, SO2, CO, O3 |
| **407** | Zoo Park, Hyderabad | Hyderabad | TSPCB / CPCB | 9 | 2016–2026 | PM2.5, PM10, NO2, SO2, CO, O3 |
| **860** | Sanjay Palace, Agra | Agra | UPPCB / CPCB | 9 | 2016–2026 | PM2.5, PM10, NO2, SO2, CO, O3 |
| **2456** | Talkatora District Industries Center | Lucknow | UPPCB / CPCB | 9 | 2016–2026 | PM2.5, PM10, NO2, SO2, CO, O3 |
| **2583** | Sector-6, Panchkula | Panchkula | HSPCB / CPCB | 9 | 2016–2026 | PM2.5, NO2, SO2, CO, O3 |
| **2586** | Manali, Chennai | Chennai | TNPCB / CPCB | 9 | 2016–2026 | PM2.5, PM10, NO2, SO2, CO, O3 |
| **2596** | Solapur | Solapur | MPCB / CPCB | 8 | 2016–2025 | PM2.5, PM10, NO2, SO2, CO, O3 |
| **697** | Haldia, Haldia | Haldia | WBPCB / CAAQM | 7 | 2016–2022 | PM2.5, PM10, NO2, SO2, CO, O3 |
| **5548** | BTM Layout, Bengaluru | Bengaluru | KSPCB / CPCB | 7 | 2018–2026 | PM2.5, PM10, NO2, SO2, CO, O3 |
| **5551** | Golden Temple, Amritsar | Amritsar | PPCB / CPCB | 7 | 2018–2026 | PM2.5, PM10, NO2, SO2, CO, O3 |
| **5559** | Collectorate, Gaya | Gaya | BSPCB / CPCB | 7 | 2018–2026 | PM2.5, NO2, SO2, CO, O3 |

---

## 5. Usage in Future Work & ViT Model Pipeline

### A. Direct Python Loading

```python
import pandas as pd

# Load the verified Indian stations
df = pd.read_csv("output/openaq_all_stations.csv")

# 1. Filter for PM2.5 monitors
pm25_stations = df[df["has_pm25"] == 1]
print(f"Total PM2.5 ground-truth stations: {len(pm25_stations)}")  # 754

# 2. Filter for long-term stations (>= 3 years) for ViT training
vit_train_set = df[df["active_gt_2y"] == 1]
print(f"Long-term stations (>=3 years): {len(vit_train_set)}")      # 399
```

### B. Bulk S3 Downloading (Free, Keyless, Fast)

To download years of historical hourly data for any station without API limits:

```bash
# Example: Download all archived data for Haldia (Station 697)
aws s3 cp --no-sign-request --recursive \
  s3://openaq-data-archive/records/csv.gz/locationid=697/ ./data/raw/station_697/

# Example: Download all archived data for BTM Layout Bengaluru (Station 5548)
aws s3 cp --no-sign-request --recursive \
  s3://openaq-data-archive/records/csv.gz/locationid=5548/ ./data/raw/station_5548/
```

### C. Live Time-Series Export

To export the latest 30-day time-series for any station into the ViT feature store:

```bash
python export_dataset.py --location 3409321 --days 30 --limit 1000
```
