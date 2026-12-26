# 4 · Build the prototype in six steps

[Roadmap](00-Start-Here.md) · [Next — paper](05-Evidence-and-Paper.md)

**Working now:** [offline Haldia replay](Haldia-Replay.html). The following changes are planned for the existing Node and Leaflet app.

## 1. Make missing data obvious

From the repository root run `node MVP/server.js` and open [localhost:3000](http://localhost:3000). Configure OpenAQ locally using `MVP/.env.example`. Never put keys in browser code.

- [ ] Replace generated history and generated fallback values in `MVP/server.js` with actual readings, dated cache or null.
- [ ] Remove seeded colours, made-up AQI and hard-coded missing readings from `MVP/public/app.js` and `index.html`. Reset all old labels when switching stations.
- [ ] Test an empty response, a real zero, an unavailable gas, a stale reading and an outage. No previous station's value should survive the switch.

## 2. Connect Python to Node

Use one Python batch job. Read the clean hourly table, run the selected model, write a new JSON snapshot and publish it only after all files are complete. Node serves the snapshot. Leaflet shows it. Start with saved data, then add hourly refresh.

| Endpoint | Show |
|---|---|
| `/api/station/10633` | Real values, units, source and measurement time per pollutant |
| `/api/history/10633?hours=24` | Sorted hourly records, null for gaps |
| `/api/v1/forecast/10633?lead=1` | Issue time, target hour, estimate and model version |
| `/api/v1/grid?at=2025-11-01T12:00:00Z` | GeoJSON cells, method, neighbour count, distance and data age |
| `/api/v1/candidates?station=10633&at=2025-11-01T12:00:00Z` | Upwind sectors, supporting evidence or reason for no answer |
| `/api/v1/events` and `/api/v1/health` | Research flags, outages and last successful update |

Keep **replay/live**, **observed/estimated/forecast** and **fresh/stale/unavailable** as separate labels. Store UTC, show IST. The server clock cannot replace a missing measurement timestamp.

## 3. Make the map honest

Use [H3 resolution 8](https://h3geo.org/docs/core-library/restable/) for a neighbourhood display. Show observation markers separately. Use the hidden-site model at the centre of each cell. Start by limiting estimates to the area enclosed by reporting stations, at least three neighbours and distances supported by validation. Grey out unsupported areas. The mean cell area of about 0.74 km² is a display choice.

## 4. Show where to investigate

For an observed spike, compare the station with the median of other reporting sites. If most rise together, flag a possible regional episode.

1. Read wind **from** direction. North wind points to a candidate area north of the monitor. Draw a 45° sector facing that direction, initially out to 10 km. Show sensitivity at 5 and 20 km.
2. If wind is missing, below 1 m/s or changes by over 60° in three hours, show “Insufficient wind evidence”. Use circular angles so 359° and 1° are close.
3. Group historical hours into eight wind directions. Count hours exceeding the training-only 90th percentile divided by valid hours from each direction. Show counts. Hide sectors with fewer than 30 hours. These are adjustable study settings.
4. Example — 12 spikes in 80 north-wind hours means 15% of north-wind hours had spikes. It says nothing about the probability that a factory was responsible.
5. Check the pattern on later dates. If independent [VIIRS detections](https://firms.modaps.eosdis.nasa.gov/download/) are available, compare upwind and opposite sectors over the same time and area. Keep these detections out of ranking. Agreement is only supporting evidence for fires.

## 5. Add research alerts

Flag two complete hours above the station's training-only 95th percentile. Show duration and reason. Suppress new flags when readings are over two hours old. Measure false alerts per week, missed events and lead time if forecasting alerts. Follow [CPCB guidance](05-Evidence-and-Paper.md) before adding official AQI. Keep the demo advisory-free.

## 6. Prove it works

Log seven days of observation time, first arrival, display time and outages. Report median and 95th-percentile delay. If feeds fail, run replay with a visible banner. For the full offline map, bundle dependencies and local boundaries. The existing app relies on remote scripts and tiles.

**Five-minute viva:** show a genuine gap → hide one station and compare with IDW → reveal a forecast error → explain an upwind sector → demonstrate an outage. Include one difficult case and keep the offline Haldia page as backup.
