# OpenAQ v3 CPCB Air Quality Testing Suite (India)

This testbed allows querying and extracting ground-truth **PM2.5** (and other ambient pollutants) from **CPCB (Central Pollution Control Board)** CAAQMS monitoring stations across India using the **OpenAQ v3 API**.

This directly supports the **Spatiotemporal Vision Transformer (ViT)** final year project architecture (`docs/aq-architecture.html`) by providing the ground truth label data (`label_pm25`) for training, validation, and calibration.

---

## 🚀 Quick Start (Testing Location 3409321 — Haldia)

Your API key is automatically loaded from `.env` (`open_aq_api`).

### 1. Test Station `3409321` (Haldia - WBSPCB)
To test the exact station from [explore.openaq.org/locations/3409321](https://explore.openaq.org/locations/3409321/):

```bash
python test_station.py 3409321
```

This will:
- Display station coordinates, provider (`CPCB`), owner, and status.
- Show live **PM2.5** concentration ($\mu\text{g/m}^3$) and CPCB AQI category (Good, Satisfactory, Moderate, Poor, etc.).
- List all 12 monitored pollutants & sensors ($\text{PM}_{10}, \text{NO}_2, \text{SO}_2, \text{CO}, \text{O}_3, \text{NO}, \text{NO}_x$, Temperature, Relative Humidity, Wind Speed & Direction).
- Fetch recent time-series trend points and export them to a CSV in `output/`.

---

## 🇮🇳 Testing Locations Across India

### 2. Interactive Explorer Across India
Launch the interactive CLI tool:

```bash
python test_india_locations.py
```

You can choose from:
- **Preset Clusters**:
  1. Kolkata & Howrah (West Bengal)
  2. Haldia Industrial Port (West Bengal)
  3. Kalyani / JISCE & Nadia Region (West Bengal)
  4. Delhi NCR
  5. Mumbai & Navi Mumbai
  6. Bengaluru
  7. Chennai
  8. Hyderabad
- **Custom Coordinates `[C]`**: Enter any `latitude, longitude` and search radius (up to 25 km).
- **Keyword Search `[K]`**: Search any city or landmark across India (e.g. `Victoria`, `Jadavpur`, `Gaya`, `Pune`, `Noida`).
- **Station ID Details `[S]`**: Enter any OpenAQ station ID.

### 3. Non-Interactive CLI Shortcuts

```bash
# Query Kolkata preset:
python test_india_locations.py --preset 1

# Search by city / station keyword:
python test_india_locations.py --keyword Haldia
python test_india_locations.py --keyword Victoria
python test_india_locations.py --keyword Delhi

# Search near custom coordinates (e.g. JISCE / Kalyani: lat 22.975, lon 88.434):
python test_india_locations.py --coords 22.975,88.434 --radius 20
```

---

## 📊 Exporting Time-Series for ViT Model Training

To export PM2.5 ground-truth time series directly formatted for the H3 hex-grid feature store:

```bash
# Export past 7 days of PM2.5 for Haldia (Station 3409321)
python export_dataset.py --location 3409321 --days 7 --limit 500

# Export for Kolkata Victoria Memorial (Station 10633)
python export_dataset.py --location 10633 --days 7 --limit 500
```

Output CSV files are stored in `output/` with columns:
`time_local`, `station_id`, `station_name`, `latitude`, `longitude`, `parameter`, `value`, `units`, `cpcb_aqi_category`.

---

---

## 🇮🇳 Complete National Monitoring Station Catalog

To scan and catalog all **764 monitoring stations across India** along with their AWS S3 historical archive availability and data longevity:

```bash
python openaq_india_stations.py
```

This generates:
- **`output/openaq_all_stations.csv`** (764 rows) — Master catalog of all Indian stations.
- **`output/openaq_india_active_gt2y.csv`** (399 rows) — Golden training subset with $\ge 3$ distinct calendar years.
- **`output/openaq_india_stations_catalog.json`** — Machine-readable metadata catalog.
- **`output/openaq_india_stations.geojson`** — GIS mapping point layer.

See [**`docs/INDIA_STATIONS_SUMMARY.md`**](docs/INDIA_STATIONS_SUMMARY.md) for full schema details, top stations by longevity, and ViT data loader integration.

---

## 📁 Clean Project Directory Structure

```
openAQ-api-testing/
│
├── .env                                 # API credentials (open_aq_api)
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
│   ├── openaq_india_stations.csv        # Clean national reference catalog (764 rows)
│   ├── openaq_india_active_gt2y.csv     # High-longevity ground truth subset (399 rows, >=3 years)
│   ├── openaq_india_stations_catalog.json # Metadata catalog in JSON format
│   ├── openaq_india_stations.geojson    # Spatial GIS point layer for mapping
│   └── INDIA_STATIONS_SUMMARY.md        # Summary report
│
├── data/                                # Master Archive Data Folder
│   ├── stations/                        # Master station catalogs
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
