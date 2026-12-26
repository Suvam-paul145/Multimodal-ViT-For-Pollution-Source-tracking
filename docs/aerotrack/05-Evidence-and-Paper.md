# 5 · Write the paper while building

[Roadmap](00-Start-Here.md) · [Next — optional work](06-Further-Implementation.md)

**Working title:** Do satellite images improve hourly PM2.5 estimates at unseen stations in Kolkata–Howrah?

Change the region if the audit fails. The college form asks for a publishable outcome. Confirm what counts with the guide. Plan to finish a manuscript by April. Acceptance by a journal is outside the team's control.

## Read these first

| Evidence | What to take from it |
|---|---|
| [Indian 1 km PM2.5 study, 2020](https://doi.org/10.3390/rs12233872) | Satellite data can support PM estimation. Separate daily mapping from hourly predictions. |
| [Lucknow satellite and station fusion, 2024](https://www.sciencedirect.com/science/article/pii/S1352231024004734) | Combining images and stations already has Indian precedent. Test what improves when a monitor is hidden. |
| [AirFormer](https://arxiv.org/abs/2211.15979) | Study temporal attention. Describe your smaller model accurately. |
| [Swin Transformer](https://openaccess.thecvf.com/content/ICCV2021/papers/Liu_Swin_Transformer_Hierarchical_Vision_Transformer_Using_Shifted_Windows_ICCV_2021_paper.pdf) | Explain how shifted windows connect nearby image regions. |
| [WBPCB source study, chapter 7](https://www.wbpcb.gov.in/writereaddata/files/SA_Kol-How_Final%20Report.pdf) | Local source studies use chemical and trajectory evidence. Wind alone cannot establish guilt. |
| [Openair directional analysis](https://openair-project.github.io/book/sections/directional-analysis/polar-plots.html) | Interpret concentration patterns by wind speed and direction. |
| [CPCB AQI calculation](https://cpcb.nic.in/displaypdf.php?id=bmF0aW9uYWwtYWlyLXF1YWxpdHktaW5kZXgvSG93X0FRSV9DYWxjdWxhdGVkLnBkZg%3D%3D) | Overall AQI requires at least three pollutants including PM2.5 or PM10. Apply averaging windows and completeness rules. A single instant reading is insufficient. |

This is a starting review. Search Google Scholar, IEEE Xplore or available college databases for “PM2.5 India unseen stations”, “multimodal satellite air quality missing imagery” and “Kolkata source apportionment”. Record the date, query, paper, region, number of sites, split, baseline, outcome and limitation. Read full papers before making novelty claims.

## Write one section each month

| Deadline | Write | Attach |
|---|---|---|
| January | Problem, prior work and data | Station map, coverage table, missing-hour plot |
| February | Methods | Workflow, image examples, baseline definitions and splits |
| March | Results | Site errors, delay tests, failed cases and speed |
| 4 April | Discussion and first full draft | Limits on CO₂, source evidence and resolution |
| 25 April | Final manuscript and dissertation | Reproduction steps, contributions and references |

## Results to fill from actual runs

| Task | Method | Sites | Matched hours | Coverage | MAE | RMSE |
|---|---|---:|---:|---:|---:|---:|
| Hidden station | IDW | — | — | — | — | — |
| Hidden station | Best non-image model | — | — | — | — | — |
| Hidden station | Simple fusion | — | — | — | — | — |
| Hidden station | Swin attention | — | — | — | — | — |
| Next hour | Persistence | — | — | — | — | — |
| Next hour | Selected model | — | — | — | — | — |

Keep the Haldia pilot separate. Save each run's command, commit, environment, input hashes, settings, seed, training time, predictions and scores. Every figure must be reproducible. Exclude personal details, keys and restricted raw data.

**Final check:** Would you still have a meaningful result if Swin lost? Yes, if the tests show when images help or fail, which simpler method works better and how missing data affect reliability.
