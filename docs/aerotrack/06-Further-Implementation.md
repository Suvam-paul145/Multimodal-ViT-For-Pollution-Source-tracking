# 6 · Further implementation and alternatives

[Roadmap](00-Start-Here.md) · [Core prototype](04-Prototype.md)

**Rule for April:** Only add optional work after the main comparison, honest replay and source panel work. Stop adding features on 21 March. The final review needs evidence more than extra screens.

## Alternatives when a requirement is blocked

| If this fails | Do this now | What remains unresolved |
|---|---|---|
| Live feed frequently late | Show the last real timestamp and switch to replay | Cannot claim continuous live service |
| Patchy satellite coverage | Use a cloud mask and compare with the time-only model | Fewer usable scenes |
| No GPU for training | Cache pretrained patch features once and train small fusion layers | Limited adaptation to the region |
| No camera footage | Use [OpenStreetMap](https://www.openstreetmap.org/copyright) road lengths within 500 m and 2 km, with attribution and dated snapshots | No actual vehicle count |
| No local CO₂ labels | Keep CO₂ unavailable. Show measured CO separately | CO₂ modelling still needs independent measurements |
| No source labels | Show upwind areas, historical spike frequency and an “uncertain” state | Cannot score emitter identity |

## Pick at most one optional improvement before the freeze

| Priority | Feature | How to implement | Keep only if… |
|---|---|---|---|
| 1 | **Why this estimate?** | On cell click show nearest monitor distance, count, image age and data gaps. | Values match the feature table in five spot checks. |
| 2 | Measured PM10 and NO₂ history | Reuse the PM2.5 chart with separate units, timestamps and missing states. | Each point traces to the correct sensor. |
| 3 | Forecast uncertainty band | Set aside pretest calibration dates. Use the 90th percentile of absolute errors for a first interval. | Report actual test coverage and width. Avoid confidence claims for untested areas. |

## After April or with explicit additional evidence

- **Learned source inversion.** Find public events with verified release location, time, wind and receptor measurements. Hold out entire events. Compare wind-only and learned ranking using distance error and top-three hit rate. Without such labels leave the research objective open. Keep invented events out of the observed-data study.
- **Traffic branch.** Obtain licensed, timestamped traffic counts matched to the same streets and dates. Compare with road geometry alone on the same folds. Never use unrelated traffic video as local evidence.
- **3D view.** Extrude map cells by predicted concentration and label the height units. A genuine vertical pollution model needs altitude-specific measurements.
- **More pollutants.** Study each pollutant separately. [Sentinel-5P NO₂](https://developers.google.com/earth-engine/datasets/catalog/COPERNICUS_S5P_OFFL_L3_NO2) measures a column. Test it as an input only against actual surface measurements.
- **Street-level claim.** Obtain a separate dense monitoring campaign for matched streets and hours. Compare predictions across adjacent streets. Without this, report neighbourhood-level estimates.

For each extension, record the data owner, permission to reuse, date range, baseline, acceptance test and why it improves the original problem statement.
