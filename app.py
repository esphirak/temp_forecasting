import numpy as np
import pandas as pd
import requests
import statsmodels.api as sm
import streamlit as st
from statsmodels.tsa.ar_model import AutoReg


@st.cache_data(ttl=3600)  # download at most once an hour
def load_data():
    yesterday = pd.Timestamp.now(tz="Asia/Phnom_Penh").date() - pd.Timedelta(days=1)
    params = {
        "latitude": 11.56, "longitude": 104.92,
        "start_date": "2021-01-01", "end_date": str(yesterday),
        "daily": "temperature_2m_mean",
        "timezone": "Asia/Phnom_Penh",
    }
    r = requests.get("https://archive-api.open-meteo.com/v1/archive",
                     params=params, timeout=30)
    r.raise_for_status()
    d = r.json()["daily"]
    temp = pd.Series(d["temperature_2m_mean"],
                     index=pd.to_datetime(d["time"]), dtype=float)
    # drop empty days at the end, keep a daily index
    return temp.loc[:temp.last_valid_index()].asfreq("D")


def waves(dates):
    angle = 2 * np.pi * dates.day_of_year.to_numpy() / 365.25
    return pd.DataFrame({
        "const": 1.0,
        "sin1": np.sin(angle), "cos1": np.cos(angle),
        "sin2": np.sin(2 * angle), "cos2": np.cos(2 * angle),
    }, index=dates)


st.title("Phnom Penh temperature forecast")
temp = load_data()

# learn from 2021-2025 only, so 2026 onwards is unseen
season = sm.OLS(temp.loc[:"2025"], waves(temp.loc[:"2025"].index),
                missing="drop").fit()
usual = season.predict(waves(temp.index))
anomaly = temp - usual
phi = AutoReg(anomaly.loc[:"2025"].dropna().to_numpy(),
              lags=1, trend="n").fit().params[0]

# forecast the day after the latest data
last_day = temp.index[-1]
next_day = last_day + pd.Timedelta(days=1)
next_usual = season.predict(waves(pd.DatetimeIndex([next_day]))).iloc[0]
ar_next = next_usual + phi * anomaly.iloc[-1]

st.subheader(f"Forecast for {next_day:%d %B %Y}")
st.caption(f"Latest data: {last_day:%d %B %Y}")
left, right = st.columns(2)
left.metric("Naive (same as last day)", f"{temp.iloc[-1]:.1f} °C")
right.metric("AR(1), smooth season", f"{ar_next:.1f} °C")

results = pd.DataFrame({
    "Actual": temp,
    "Naive": temp.shift(1),
    "AR(1)": usual + phi * anomaly.shift(1),
}).loc["2026":].dropna()

st.subheader("Last 30 days")
st.line_chart(results.tail(60))

st.subheader("Average error since January 2026 (MAE, °C)")
errors = results[["Naive", "AR(1)"]].sub(results["Actual"], axis=0).abs().mean()
st.dataframe(errors.round(3).rename("MAE"))