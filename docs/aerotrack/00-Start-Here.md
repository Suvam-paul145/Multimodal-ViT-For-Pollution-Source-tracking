# AeroTrack · Finish by 30 April 2027

JISCE · T4-2026-026 · Plan updated 26 December 2026

**Goal:** Use existing public stations, weather and satellite images to estimate hourly PM2.5 in Kolkata–Howrah, predict the next hour and show likely upwind areas. No new hardware is needed.

**Start today.** Open [Haldia replay](Haldia-Replay.html) in a browser. Click **Reveal measurement**, then **Next**. Run the [pilot check](01-Repository-and-Pilot.md). Assign one owner to each column of the plan below.

## What the four of you will build

| Owner | Responsibility | Final evidence |
|---|---|---|
| A · Data | Download and check station readings | Coverage table, fixed dataset and source log |
| B · Imagery | Prepare images, masks, weather and wind | Dated inputs and upwind analysis |
| C · Research | Compare simple methods with Swin fusion | Repeatable training, test predictions and error tables |
| D · Product | Connect real data to the existing app | Map, replay, warnings, API and demo |

Each owner writes their methods as they work. Every Friday, show one result and one failing case. Save the command, data version and commit. Send the guide a progress update in the last week of each month.

## Agree on scope this week

Keep the registered title. The supplied PDF is an enrolment form and review calendar. The problem statement sets broader goals. Confirm the following practical limits with the guide and record the response.

| Requirement | April delivery | Limit to disclose |
|---|---|---|
| Multimodal Swin | Combine satellite patches with hourly readings and weather | Evaluate even if a simpler model wins |
| PM2.5, PM10, NO₂, CO₂ | Model PM2.5. Display measured PM10 and NO₂ where available | No verified CO₂ stream in the local catalogue. CO is a different gas. |
| CCTV and IoT | Existing public monitors and satellite images. Optional road context | Road density cannot count vehicles or replace video evidence |
| Street-level 3D heatmap | Time slider and neighbourhood estimates with support labels | No validated street or vertical concentrations |
| Pollution source tracking | Wind-direction candidates, uncertainty and an insufficient-evidence state | No identification of a vehicle, factory or violation. Learned inversion remains an extension. |
| Live warnings and API | Timestamped station feed, forecasts, research alerts and offline replay | Claim live performance only after measuring actual delays |

If the guide requires literal street accuracy, camera fusion or known emitters, raise the missing evidence now. The [separate extension plan](06-Further-Implementation.md) lists the data needed.

## How the work connects

```mermaid
flowchart TD
 A[Check public station data] --> B[Freeze sites and dates]
 B --> C[Simple forecasts and maps]
 B --> D[Weather and satellite patches]
 C --> E[Compare with Swin fusion]
 D --> E
 E --> F[Hide stations and check errors]
 F --> G[Serve the best validated model]
 D --> H[Upwind evidence]
 H --> I[Dashboard and API]
 G --> I
 I --> J[Final demo and paper]
```

## Week-by-week plan

The dates below are team targets. The form lists tentative reviews in late February and the second week of April. Aim to finish everything in April even though formal May and June reviews remain.

| Dates | A + B · Data and imagery | C + D · Research and prototype | Pass the week when… |
|---|---|---|---|
| 26 Dec–3 Jan | Check three [pilot sites](02-Data-Plan.md). Request satellite access. | Run replay, list misleading UI values, confirm December outcome status with guide. | Each member can explain the first forecast. |
| 4–10 Jan | Fetch January and July 2025. Check units, gaps and duplicate sites. | Remove generated readings and fake AQI. Add missing-data tests. | One real chart point matches its original row. |
| 11–17 Jan | Audit nine sites across the planned years. Test one image export. | Build hourly table reader and honest history route. | Choose region and dates using coverage only. |
| 18–24 Jan | Freeze station groups, dates, file hashes and masks. | Implement persistence and distance-weighted mapping. | Hiding a station removes its entire history. |
| 25–31 Jan | Align weather and check timestamps by hand. | Train boosted trees. Add observed vs estimated map layers. | Save January comparison and data-quality report. |
| 1–7 Feb | Export cloud-masked satellite patches. | Train a time-only model. Connect forecast API. | One image, one station and one hour align. |
| 8–14 Feb | Count distinct images and weather gaps. | Train small Swin fusion on one fold. | Missing images still give finite outputs. |
| 15–21 Feb | Verify historical availability and wind direction. | Compare simple fusion with attention. Rehearse review. | Show working replay, a map and validation errors. |
| 22–28 Feb | Document coverage and known gaps. | **Review 1.** Show prototype and collect guide feedback. | Lock March experiments and record changes. |
| 1–7 Mar | Generate wind-sector summaries. | Run all validation folds and save predictions. | Every baseline uses matching targets. |
| 8–14 Mar | Test cloud gaps, missing stations and delayed inputs. | Add source panel, stale state and research flags. | Demonstrate a spike and a case where the app declines to rank. |
| 15–21 Mar | Audit hidden-site leakage. Start seven-day feed log. | Run final validation seeds. Draft methods and results tables. | Choose model by validation and document why. |
| 22–28 Mar | Check logs, licences and data manifest. | Freeze code, run locked test and export figures. | Test predictions reproduce the tables. |
| 29 Mar–4 Apr | Prepare typical and difficult cases. | Finish report draft, comparison slides and offline backup. | A teammate runs the full demo unaided. |
| 5–11 Apr | Bring coverage and error plots. | **Review 2.** Present baselines, limitations and prototype. | Capture feedback without tuning on test results. |
| 12–18 Apr | Rebuild representative inputs from raw files. | Resolve bugs, test outages and repeat the demo. | Document fixes. Any new test-driven analysis is exploratory. |
| 19–25 Apr | Finish source and contribution logs. | Complete dissertation, manuscript and viva rehearsal. | All figures trace to saved runs. |
| 26–30 Apr | Archive permitted data recipes and hashes. | Tag final build, check files and hand over to guide. | Offline demo, code, report and manuscript are ready together. |

## If you fall behind

Cut 3D animation, extra forecast horizons, traffic and extra pollutant models first. Protect the honest data pipeline, simple baselines, working Swin comparison, hidden-site test, wind panel, offline replay and report. If data access fails, follow [the fallback order](02-Data-Plan.md) immediately.

**Reading order:** [1 · Run](01-Repository-and-Pilot.md) → [2 · Collect](02-Data-Plan.md) → [3 · Experiment](03-Research-Protocol.md) → [4 · Build](04-Prototype.md) → [5 · Write](05-Evidence-and-Paper.md) → [6 · Extend](06-Further-Implementation.md).
