# Phnom Penh Temperature Forecast

Forecasting the daily mean temperature in Phnom Penh one day ahead, using 2021–2025 data from [Open-Meteo](https://open-meteo.com/).

I compared a naive forecast ("same as yesterday"), AR(1), AR(2), simple exponential smoothing and a linear regression with yesterday's rainfall and humidity.

| Model | MAE on 2024 (°C) |
|---|---|
| Naive | 0.464 |
| SES | 0.466 |
| AR(1) | 0.495 |
| AR(2) | 0.498 |
| Rain and humidity | 0.502 |

**Result:** the more complex models did not reliably beat the naive forecast. It was chosen on 2024 and had an MAE of 0.602°C on 2025. AR(1) and AR(2) did better on 2025 (0.575 and 0.570), so the ranking depends on the year.

**Next:** test the models across several years with rolling-origin validation.

## How to run

1. `python -m pip install -r requirements.txt`
2. Open `forecast.ipynb`, install `ipykernel` if asked, and run all cells.