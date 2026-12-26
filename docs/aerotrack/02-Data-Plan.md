# 2 · Get usable data before training

[Roadmap](00-Start-Here.md) · [Next — research](03-Research-Protocol.md)

**Decision due 17 January.** Can at least six distinct local stations support a fair comparison? The list below comes from the repository. A station listing does not prove continuous data.

## Step 1 · Try three stations

| Start here | What to check |
|---|---|
| [Victoria 10633](https://explore.openaq.org/locations/10633) | PM2.5, weather and duplicate sensor streams |
| [Jadavpur 6950](https://explore.openaq.org/locations/6950) | Check whether ID 10634 in the UI is the same physical location |
| [Padmapukur 5614](https://explore.openaq.org/locations/5614) | Howrah coverage and common hours with Kolkata |

Then check Ghusuri 10844, Belur Math 6946, Fort William 6981, Rabindra Sarobar 10904, Ballygunge 10918 and Bidhannagar 10851. Compare coordinates, provider, dates and identifiers. Group possible replacements together for testing. The app has 766 entries and the research CSV has 764 rows.

## Step 2 · Collect January and July 2025 first

Use the [OpenAQ archive](https://docs.openaq.org/aws/about) for bulk downloads. Try this PowerShell example from any directory. It downloads one available Victoria day to a new temporary file. Requires internet. The remote prefix and file contents have not been verified here.

```powershell
$root = 'https://openaq-data-archive.s3.amazonaws.com'
$prefix = 'records/csv.gz/locationid=10633/year=2025/month=01/'
[xml]$listing = (Invoke-WebRequest -Uri "$root/?list-type=2&prefix=$prefix").Content
$keys = @($listing.ListBucketResult.Contents.Key | Where-Object { $_ -like '*.csv.gz' })
if (!$keys.Count) { throw 'No files listed. Check access or change month.' }
$dest = Join-Path $env:TEMP ([Guid]::NewGuid().ToString() + '.csv.gz')
Invoke-WebRequest -Uri "$root/$($keys[0])" -OutFile $dest
Get-FileHash -Path $dest
python -c "import sys,gzip,itertools; print(*itertools.islice(gzip.open(sys.argv[1],'rt',encoding='utf8'),3))" $dest
```

1. Inspect headers and confirm units. List every day, save original files outside Git and record missing dates. For larger pulls use the [year guide](https://docs.openaq.org/aws/year-guide).
2. Compare ten rows against [OpenAQ measurements](https://docs.openaq.org/resources/measurements). Resolve duplicate sensor streams by ID and interval. The current Python exporter requests one page by default. Its 500 rows cannot cover seven days at 15-minute intervals.
3. Store site, sensor, parameter, interval start and end in UTC, original unit, value, quality flag, first arrival if known and source filename. [OpenAQ timestamps](https://docs.openaq.org/using-the-api/dates-datetimes) mark interval ends.
4. Keep valid zeros. Reject negative PM values, conflicts and unknown units. Average only complete non-overlapping hours. Never invent missing targets. Align weather to the same intervals. Fit missing-feature replacements on training data alone.
5. Expand to 2023–2025. Export `coverage.csv` with site, month, expected hours, complete hours, longest gap, duplicate count and hours shared with three other sites.

**Proposed minimum:** six sites with ≥70% valid PM2.5 hours in each study period and ≥4 sites available together during ≥60% of test hours. These are team rules. Inspect availability only before fixing splits. Save the decision even if the region fails.

## If the first source fails

| Problem | Next action |
|---|---|
| OpenAQ gaps or access delay | Check [XKDR India Air Quality API](https://airquality.xkdr.org/). Try 2024 bulk files with its demo tier. Use an individual key for other bulk years. |
| Different timestamps | XKDR CPCB times are IST. A local clock hour ends at :30 UTC. Match exact intervals and physical sites before joining. Both archives may contain the same readings. |
| Need a quick model rehearsal | [Zenodo Kolkata data](https://zenodo.org/records/20789755) describes ten sites in 2023 at three-hour steps. Keep that cadence and report it separately. |
| Too few sites | Screen Delhi NCR by the same rules. If both fail, limit evidence to known-site forecasts and label maps exploratory. |

## Step 3 · Add inputs one at a time

| Input | First implementation | Avoid |
|---|---|---|
| Weather | Use verified wind, humidity, temperature and rain. [Historical weather](https://open-meteo.com/en/docs/historical-weather-api) can support retrospective work. | Using future actual weather. For live forecasting use latest available observations or [forecast runs](https://open-meteo.com/en/docs/single-runs-api). |
| [Sentinel-2](https://developers.google.com/earth-engine/datasets/catalog/COPERNICUS_S2_SR_HARMONIZED) | Export a cloud-masked 2022 median before the study. Use 128 × 128 RGB patches at 10 m around each site. Keep pixel masks. | Calling a static image live. Nine repeated patches are still nine places. |
| [MAIAC](https://developers.google.com/earth-engine/datasets/catalog/MODIS_061_MCD19A2_GRANULES) | Use 9 × 9 daily 1 km patches. Multiply Optical_Depth_055 by 0.001. Keep clear land with best AOD quality, valid fraction and age. | Treating aerosol optical depth as surface PM2.5 or using a later scene. |

Request [Earth Engine access](https://developers.google.com/earth-engine/guides/access) immediately. If delayed, use [Copernicus](https://dataspace.copernicus.eu/) and [NASA Earthdata](https://search.earthdata.nasa.gov/). Save acquisition and first available times separately. When publication time is unknown, label the run retrospective and compare assumed delays with a no-image run.
