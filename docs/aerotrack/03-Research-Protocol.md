# 3 · Prove whether satellite images help

[Roadmap](00-Start-Here.md) · [Next — prototype](04-Prototype.md)

**Main question:** When a monitor is hidden completely, does adding satellite imagery reduce hourly PM2.5 error compared with weather and nearby monitors alone?

## Two experiments

| Test | Give the model | Ask it to predict |
|---|---|---|
| Map · primary | Other stations, independent weather and images available by 10 am | The hidden station's reading for the hour ending 10 am |
| Forecast · secondary | The station's own recent readings and other inputs available by 10 am | Its reading for the hour ending 11 am |

For the map, hide Jadavpur and all related IDs. Remove every observation from that site including local weather, past readings and averages. Predict at its actual coordinates. Reveal the answer only for scoring. Repeat for each site. During training build each example from other sites too.

## Freeze the dates

| Period | Use |
|---|---|
| 2023–2024 | Learn patterns |
| Jan–Jun 2025 | Choose settings and the model to serve |
| Jul–Dec 2025 | Final evaluation once the code is frozen |

Use these dates if the [data audit](02-Data-Plan.md) passes. Record any change before fitting. Keep windows and targets within one period. Use exact time joins, never adjacent rows across a gap. Do not shuffle hourly rows.

For each hidden test site, rotate a second site among the remaining sites for validation. Exclude both while fitting. Choose settings from validation only. Then refit without the test site using pretest data. Fit scaling, missing-value rules and neighbour features inside each split. For a harder check, hide Howrah as a group.

## Build in this order

| Method | Implementation | What it tests |
|---|---|---|
| Persistence | Next hour equals latest eligible reading | How hard the forecast is |
| Inverse distance weighting (IDW) | Average up to five nearest reporting sites using weights 1 / max(distance in km, 0.1)² | How much the map can do without learning |
| Boosted trees | Use weather, hour, day, neighbour mean, IDW, distance, spread and missing flags. Add own lags only for forecasting. | Strong non-image benchmark |
| Time-only transformer | Read the past 24 hourly feature rows | Whether sequence learning helps |
| Simple fusion | Join the time vector with pooled satellite features | Whether images help at all |
| Swin with cross-attention | Let the time vector choose which image regions matter | Whether attention improves simple fusion |

### Small model recipe

1. Encode 24 hours with two temporal transformer layers, width 64 and four heads. Keep the final time vector.
2. Feed cloud-masked RGB through a small Swin encoder. Start with frozen pretrained weights and matching preprocessing. Retain a 4 × 4 set of image features. A single pooled image token cannot test attention across regions.
3. If available, turn the latest eligible MAIAC patch into 3 × 3 features with a small convolution. Include image age. Project all features to width 64.
4. Use the time vector as the attention query and image features as keys and values. Mask missing patches. Always include a fallback token for all-cloudy cases. Add the original time vector and predict one concentration.
5. Train separate map and forecast models. Start with Huber loss, AdamW, learning rate 0.0003, batch 32 and up to 40 epochs. Stop after five validation checks without improvement. Repeat with seeds 11, 29 and 47. These are starting settings.
6. Cache frozen image features if compute is limited. Compare with the same model without imagery, without AOD and with shuffled site images. Report unique scenes and sites.

## Five checks before publishing

- [ ] Change hidden-site readings. Map predictions must stay identical. Change future readings. Earlier forecasts must stay identical.
- [ ] Score all methods on the same sites and hours. Also show what fraction of eligible hours each covered.
- [ ] Report mean absolute error (MAE) per station, then average sites equally. Also report root mean square error (RMSE), average signed error and counts. All errors use µg/m³.
- [ ] Repeat with blocked images, a 24-hour station outage, 1/3/6-hour arrival delays and a gradual 20% sensor bias. Change inputs only. Compare rainy periods and dry periods.
- [ ] Estimate uncertainty by resampling the same seven-day blocks across all sites 2,000 times. Report the middle 95% of paired MAE differences. This describes time variation in this network.

**Decision:** Subtract the strongest non-image model's MAE from Swin's MAE. Negative favours Swin. If the interval includes zero, improvement is uncertain. Report the result either way. Use the validation winner for the demo. A six-month test and a handful of sites cannot prove year-round street accuracy.
