"""
Wind capacity factors from a weather forecast with atlite.

Needs the branch of https://github.com/PyPSA/atlite/pull/561, for example:
uv run --with "atlite @ git+https://github.com/PyPSA/atlite@open-meteo" python forecast_cutout.py
"""

import pandas as pd

import atlite

region = {"x": slice(13, 14), "y": slice(52, 53)}  # around Berlin; keep it small
today = pd.Timestamp.now().normalize()

# the latest forecast of one weather model, two days ahead
forecast = atlite.Cutout(
    "forecast.nc",
    module="open_meteo",
    open_meteo_api="forecast",
    open_meteo_model="icon_d2",
    time=slice(today, today + pd.Timedelta(hours=47)),
    **region,
)
forecast.prepare(features=["wind"])

# Open-Meteo has no surface roughness, so use the power law for the hub height
capacity_factor = forecast.wind(
    "Vestas_V112_3MW",
    interpolation_method="power",
    aggregate_time=None,
)
capacity_factor.mean(["x", "y"]).to_series().to_csv("wind-forecast.csv")
