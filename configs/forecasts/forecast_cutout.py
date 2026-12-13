"""
Wind capacity factors from a weather forecast with atlite.

Needs the branch of https://github.com/PyPSA/atlite/pull/561:
pip install "git+https://github.com/PyPSA/atlite@open-meteo"
"""

import pandas as pd

import atlite

region = {"x": slice(11, 15), "y": slice(51.5, 54.5)}  # north-east Germany
today = pd.Timestamp.now().normalize()

# the latest forecast of one weather model, three days ahead
forecast = atlite.Cutout(
    "forecast.nc",
    module="open_meteo",
    open_meteo_api="forecast",
    open_meteo_model="icon_d2",
    time=slice(today, today + pd.Timedelta(hours=71)),
    **region,
)
forecast.prepare(features=["wind"])

# Open-Meteo has no surface roughness, so use the power law for the hub height
capacity_factor = forecast.wind(
    "Vestas_V112_3MW",
    interpolation_method="power",
    capacity_factor_timeseries=True,
)
capacity_factor.mean(["x", "y"]).to_series().to_csv("wind-forecast.csv")
