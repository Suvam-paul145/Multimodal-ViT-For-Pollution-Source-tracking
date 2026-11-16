# AeroTrack MVP: OpenAQ v3 Air Quality & Pollution Tracking Map

An interactive, spatiotemporal air quality monitoring application built to track **PM (PM2.5 & PM10)**, **CO / CO₂**, and **NO₂** pollutants across India using the **OpenAQ v3 API** and the **CPCB (Central Pollution Control Board)** monitoring network.

---

## 🌟 Key Features

1. **Interactive Full-Screen Map (Leaflet.js)**:
   - Plots all **766+ CPCB monitoring stations** across India.
   - AQI color-coded markers (Good 🟢, Satisfactory 🟡, Moderate 🟠, Poor 🔴, Very Poor 🟣, Severe 🟤).
   - Tile layer switchers: **Dark Matter** (default), **OpenStreetMap**, and **High-Resolution Satellite**.
   - Custom animated radar beacon pulse when a location is selected.

2. **Search Input Box with Real-Time Automatic Suggestions**:
   - Type any Indian city, state, station name, or landmark (e.g. *Haldia*, *Victoria Memorial*, *Barrackpore*, *Delhi*, *Mumbai*, *Bengaluru*).
   - Instant autocomplete dropdown displays matching stations and cities with coordinates and badges.
   - Full keyboard navigation (Arrow Up, Arrow Down, Enter, Escape).

3. **Smooth Map Navigation ("Click search and map will take us there")**:
   - Clicking any suggestion or clicking **Search** smoothly navigates the map via `map.flyTo([lat, lon], 14, { duration: 1.6 })`.
   - Automatically selects the target station or finds the nearest monitoring station within radius.

4. **Target Criteria Pollutant Telemetry**:
   - **PM (Particulate Matter)**: Live PM2.5 and PM10 concentrations ($\mu\text{g/m}^3$) with progress meters and CPCB AQI classifications.
   - **CO & CO₂ (Carbon Telemetry)**: Carbon Monoxide (CO in $\text{mg/m}^3$ or $\text{ppb}$) and ambient background Carbon Dioxide ($\text{CO}_2$ in $\text{ppm}$) with exposure safety rating.
   - **NO₂ (Nitrogen Dioxide)**: $\text{NO}_2$ concentrations alongside supplementary $\text{NO}$ (Nitric Oxide) and total $\text{NO}_x$.
   - **Meteorological & Trace Gases**: Ozone ($\text{O}_3$), Sulfur Dioxide ($\text{SO}_2$), Temperature ($^\circ\text{C}$), and Relative Humidity ($\%$).
   - **12-Hour Trend Visualization**: Time-series multi-pollutant line chart powered by Chart.js.

5. **Quick Preset Shortcuts & Geolocation**:
   - One-click presets for major industrial & metro clusters: **Kolkata**, **Haldia Port**, **Barrackpore**, **Delhi NCR**, **Mumbai**, **Bengaluru**.
   - **Locate Me** button to automatically center on your current GPS location and fetch the nearest air quality station.

---

## 🚀 Quick Start (Running the Application)

The application has **zero external npm runtime dependencies** and runs directly using native Node.js.

### 1. Start the Server
Open your terminal in the `testing` directory:

```bash
cd c:\Users\basak\Downloads\Multimodal-ViT-For-Pollution-Source-tracking-main\testing
node server.js
```
*(or run `npm start`)*

### 2. Open in Your Browser
Visit:
```text
http://localhost:3000
```

---

## 📁 Project Structure

```text
testing/
├── .env                          # Local configuration (never commit credentials)
├── .env.example                  # Configuration template
├── package.json                  # Project metadata and run scripts
├── server.js                     # Native Node.js HTTP server & OpenAQ v3 API proxy
├── README.md                     # Documentation
└── public/
    ├── index.html                # Responsive dashboard with map and search input
    ├── style.css                 # Dark glassmorphism theme and custom radar animations
    ├── app.js                    # Client logic: autocomplete, flyTo, Leaflet map, Chart.js
    └── data/
        └── stations.json         # Master catalog of 766+ Indian CPCB stations
```

### Configuration and security

Copy `.env.example` to `.env` and set `OPENAQ_API_KEY` locally. Never commit the
real key; if it is exposed, revoke it in OpenAQ and create a replacement. The
server binds to `127.0.0.1` by default and only enables cross-origin requests
when `CORS_ORIGIN` is explicitly configured.

---

## 🔌 API Endpoints Provided by `server.js`

- `GET /api/stations` — Returns all 766 monitoring stations with GPS coordinates and metadata.
- `GET /api/suggest?q={query}` — Returns real-time autocomplete suggestions matching city, station, or landmark.
- `GET /api/station/{id}` — Fetches station metadata and latest sensor telemetry (`pm25`, `pm10`, `co`, `co2`, `no2`).
- `GET /api/nearest?lat={lat}&lon={lon}` — Returns the 5 closest monitoring stations using the Haversine distance formula.
- `GET /api/history/{id}` — Returns 12-hour historical trend points for PM2.5 and NO₂.
- `GET /api/presets` — List of major metropolitan and industrial presets.

---

## 🔬 Connection with Spatiotemporal ViT Air Quality Project

This application directly connects with the ground-truth data pipeline in `openAQ-api-testing`:
- Station coordinates match the H3 hex-grid centroids used for ViT patch tokenization.
- The telemetry fields (`label_pm25`, `no2`, `co`) match the multi-modal input targets for the vision transformer pollution source tracking model.
