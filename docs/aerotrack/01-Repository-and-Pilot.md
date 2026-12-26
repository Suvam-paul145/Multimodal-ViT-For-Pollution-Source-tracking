# 1 · Run your first experiment

[Roadmap](00-Start-Here.md) · [Next — collect data](02-Data-Plan.md)

**Already working:** [Haldia-Replay.html](Haldia-Replay.html). Open it offline. You need no key or server.

1. Look at the latest complete hour and the same hour yesterday.
2. Choose which value you expect to be closer to the next hour.
3. Click **Reveal measurement**. The smaller absolute error wins that case.
4. Try another case. Missing hours stay blank. This is a historical exercise using measurements from an existing monitor.

## Regenerate it

From the repository root in PowerShell, with Python 3.11 or newer, run

```powershell
python docs/aerotrack/replay.py
Start-Process .\docs\aerotrack\Haldia-Replay.html
```

[replay.py](replay.py) reads `openAQ-api-testing/data/samples/cpcb_pm25_loc_3409321_haldia.csv` and embeds the results in `template.html` to produce the standalone page. It expects that sample's units and exact quarter-hour format.

**First check.** At 05:30 IST on 27 September 2026 the latest hour gives 17.79 and yesterday gives 11.52. The next hour ends at 06:30 IST with 15.36 µg/m³. Both guesses are made before showing the result.

## What the sample shows

500 quarter-hour rows produced 117 complete hours out of 135 whole slots. Each valid hour needs four readings. Compare methods on exactly the same targets.

| Ahead | Method | Cases | Mean absolute error | Root mean square error |
|---|---|---:|---:|---:|
| 1 h | Latest hour | 74 | 3.586 | 4.476 |
| 1 h | Yesterday | 74 | 8.574 | 11.261 |
| 6 h | Latest hour | 66 | 7.865 | 9.511 |
| 6 h | Yesterday | 66 | 8.085 | 10.661 |
| 24 h | Both give the same answer | 81 | 8.830 | 11.599 |

Errors are in µg/m³. Lower is better. The replay assumes instant delivery and uses a short saved export. It checks the pipeline. It cannot establish city-wide performance or live accuracy.

## Before using the main MVP

The original dashboard remains separate. In `MVP/server.js` check `generateFallbackReadings` and `generateTimeSeries`. In `MVP/public/app.js` check the station-ID seed, PM2.5 × 1.3, default AQI 65, CO 0.95, CO₂ 418 and NO₂ 14.2. Clear hard-coded labels in `index.html` too. Follow [the product checklist](04-Prototype.md).

**Done when** another teammate can reproduce the table, show a missing hour and explain why yesterday loses on average in this sample without claiming it always loses.
