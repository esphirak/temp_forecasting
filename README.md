# Phnom Penh Temperature Forecast

Forecasting the daily mean temperature in Phnom Penh one day ahead, using 2021–2025 data from [Open-Meteo](https://open-meteo.com/).

## Version 1

I compared a naive forecast ("same as yesterday"), AR(1), AR(2), simple exponential smoothing and a linear regression with yesterday's rainfall and humidity.

| Model | MAE on 2024 (°C) |
|---|---|
| Naive | 0.464 |
| SES | 0.466 |
| AR(1) | 0.495 |
| AR(2) | 0.498 |
| Rain and humidity | 0.502 |

**Result:** the more complex models did not reliably beat the naive forecast. It was chosen on 2024 and had an MAE of 0.602°C on 2025. AR(1) and AR(2) did better on 2025 (0.575 and 0.570), so the ranking depends on the year.

## Version 2

Models were tested with rolling-origin validation on 2022–2025, each trained only on earlier years.

| Model | Average MAE (°C) |
|---|---|
| ARIMA(2,0,1), smooth season | 0.508 |
| ARIMA(1,0,1), smooth season | 0.509 |
| AR(1), smooth season | **0.510** |
| Naive | 0.525 |
| AR(1), monthly | 0.526 |
| SES | 0.526 |
| Random forest | 0.527 |
| AR(2), monthly | 0.528 |
| MA(1), smooth season | 0.668 |

**Result:** replacing monthly averages with a smooth seasonal curve improved AR(1) to about 3% better than naive. ARIMA's further gain is too small to matter, so smooth AR(1) is the chosen model. These years were also used to choose it, so it still needs a test on new data.

## Final test on 2026

| Model | MAE (°C) |
|---|---|
| Naive | 0.549 |
| AR(1), smooth season | 0.562 |

The model chosen on 2022–2025 did not beat the naive forecast on unseen data. For one-day-ahead temperature in Phnom Penh, "same as yesterday" is very hard to improve on with these methods.
## Next

- Test on 2026 once the data is complete.
- Build a Streamlit dashboard.
- Try SARIMA on monthly data.

## How to run

1. `python -m pip install -r requirements.txt`
2. Open `forecast.ipynb`, install `ipykernel` if asked, and run all cells.