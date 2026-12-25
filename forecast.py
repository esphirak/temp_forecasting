import requests
import pandas as pd
import matplotlib.pyplot as plt


# Download daily mean temperature from Open-Meteo
url = "https://archive-api.open-meteo.com/v1/archive"
params = {
    "latitude": 11.56, "longitude": 104.92,  # Phnom Penh; change to your city
    "start_date": "2021-01-01", "end_date": "2025-12-31",
    "daily": "temperature_2m_mean",
    "timezone": "auto",
}
response = requests.get(url, params=params, timeout=30)
response.raise_for_status()  # stop with a clear error if the download fails

df = pd.DataFrame(response.json()["daily"])
df["time"] = pd.to_datetime(df["time"])

# Check the data and save a copy
print(df.head())
print(df.isna().sum())
df.to_csv("temperature.csv", index=False)

# Plot daily values and the 30-day rolling mean
temp = df.set_index("time")["temperature_2m_mean"]
temp.plot(figsize=(12, 4), label="Daily")
temp.rolling(30).mean().plot(label="30-day mean")
plt.ylabel("Temperature (°C)")
plt.legend()
plt.show()

# Average Temperature monthly from all years
print(temp.groupby(temp.index.month).mean().round(1))

pred = temp.shift(1)
errors = (temp - pred).abs()
print(errors.loc["2025"].mean())

# ACF
from statsmodels.graphics.tsaplots import plot_acf, plot_pacf

train = temp.loc[:"2024"]  # keep 2025 unseen

# remove the usual level of each month
anomaly = train - train.groupby(train.index.month).transform("mean")

plot_acf(anomaly, lags=24)
plot_pacf(anomaly, lags=40, method="ywm")
plt.show()

# AR(1)
from statsmodels.tsa.ar_model import AutoReg

# usual temperature of each month, learned from 2021-2024 only
monthly_mean = train.groupby(train.index.month).mean()
usual = pd.Series(temp.index.month.map(monthly_mean), index=temp.index)
anomaly_all = temp - usual

# learn how much of yesterday's anomaly carries over
model = AutoReg(anomaly_all.loc[:"2024"], lags=1, trend="n").fit()
phi = model.params.iloc[0]

# forecast = usual temperature + part of yesterday's anomaly
ar_pred = usual + phi * anomaly_all.shift(1)
baseline_pred = temp.shift(1)

print("phi:", round(phi, 2))
print("Baseline MAE:", round((temp - baseline_pred).loc["2025"].abs().mean(), 3))
print("AR(1) MAE:", round((temp - ar_pred).loc["2025"].abs().mean(), 3))