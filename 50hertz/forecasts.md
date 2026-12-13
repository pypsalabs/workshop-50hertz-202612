# Weather forecasts with atlite

:::{div}
:class: block-meta
**Question:** How can weather forecasts enter the model, so that the effect of forecast errors on redispatch can be studied?<br>
**Status:** atlite v0.8.0 has no forecast data. The module `open_meteo` is an open pull request ([atlite #561](https://github.com/PyPSA/atlite/pull/561)). It replaces the closed pull request [#436](https://github.com/PyPSA/atlite/pull/436). PyPSA-Eur v2026.11.1 has no forecast setting.
:::

:::{iframe} ../forecasts.pdf
:width: 100%
:title: Weather forecast slides
:::

## Configuration

This block has no PyPSA-Eur configuration. With the branch of the pull request, atlite builds a cutout from a forecast:

```{literalinclude} ../configs/forecasts/forecast_cutout.py
:language: python
```

Two arguments select the data:

| Argument | Values | Meaning |
|---|---|---|
| `open_meteo_api` | `"forecast"` (default) | the latest forecast, up to 16 days ahead |
| | `"historical-forecast"` | an archive of past forecasts |
| | `"archive"` | reanalysis data, mainly ERA5 |
| `open_meteo_model` | e.g. `"icon_d2"`, `"ecmwf_ifs025"` | one weather model; without it, Open-Meteo picks the best models for each location |

Open-Meteo provides wind speed, solar radiation, temperature and height. It does not provide albedo, top-of-atmosphere radiation, surface roughness or runoff. For past dates, ERA5 adds them:

```python
hindcast = atlite.Cutout(
    "past-forecast.nc",
    module=["open_meteo", "era5-edh"],
    open_meteo_api="historical-forecast",
    time=slice("2025-02-08", "2025-02-14"),
    **region,
)
hindcast.prepare()
```

## Try it

1. Open [workshop.pypsalabs.org](https://workshop.pypsalabs.org) and a terminal. Install the branch and get its example notebook:

   ```sh
   pip install "git+https://github.com/PyPSA/atlite@open-meteo"
   git clone --depth 1 --branch open-meteo https://github.com/PyPSA/atlite.git
   ```

2. Open `atlite/docs/examples/forecasts_with_open_meteo.ipynb`.
3. Run the first part: a wind forecast for northern Germany for the next three days. It needs no account.
4. Change `region` to the 50Hertz control area and `open_meteo_model` to another model. Keep the region small (see pitfalls).
5. The second part compares past forecasts with ERA5. It needs an API key for ERA5 from the Earth Data Hub or the Climate Data Store.

## Pitfalls

- **The archive of past forecasts is not a day-ahead forecast.** Open-Meteo joins the first hours of each model run. The lead time is a few hours, so the error is likely smaller than the error the day-ahead market faces. For day-ahead errors you need the full model runs, for example your own files.
- **Differences to ERA5 are not only forecast errors.** They also contain the differences between two weather models: grid, physics and data assimilation.
- **The free API is limited** to 600 calls per minute and 10 000 calls per day. Each grid cell counts as at least one call per feature. Germany at fine resolution exceeds this quickly.
- **Wind without ERA5 needs the power law.** Without surface roughness, use `interpolation_method="power"`.
- **Licence:** the data are CC BY 4.0. Credit Open-Meteo and the weather services. The free API is for non-commercial use.

## Your questions

**Why was pull request #436 never merged?** It added six dataset modules that were near-copies of each other, changed the `Cutout` class and included its own ERA5 downloads. It came without tests. This was too much code to review and maintain. Pull request #561 is a lean rewrite with one module, no changes to `Cutout`, no new dependencies, tests and an example. The author of #436 is credited as co-author.

**Is forecast support still planned?** Yes. Pull request #561 is open and is likely to be merged soon.

**Own forecast files instead of Open-Meteo?** A cutout is an `xarray.Dataset` with fixed variable names. The simplest route is to take an ERA5 cutout of the same region and time and to replace its weather variables with your forecast, interpolated to the cutout grid and in the same units. This is a sketch, not tested code:

```python
import atlite

era5 = atlite.Cutout("era5.nc")
ds = era5.data.load()

# own forecast as xarray.DataArray with dimensions time, y, x
wind = my_forecast_wnd100m.interp(x=ds.x, y=ds.y, time=ds.time)
ds["wnd100m"] = ds["wnd100m"].copy(data=wind.transpose(*ds["wnd100m"].dims).values)

forecast = atlite.Cutout("own-forecast.nc", data=ds)
forecast.to_file()
```

Variables to replace: `wnd100m` for wind, `influx_direct` and `influx_diffuse` for solar, `temperature`.

**Score the IFS forecast against ERA5 or against the combined ERA5 and SARAH-3 set?** There is no settled answer. Three options:

- **Like with like.** Compare the forecast and the reference from the same model family, for example IFS forecast against ERA5 (both from ECMWF). The difference is then closer to the pure forecast error. But ERA5 represents clouds less well than satellite data, so solar is less accurate on both sides.
- **Against the best estimate of the actual weather.** PyPSA-Eur uses SARAH-3 for solar because satellites capture clouds better than a reanalysis. Scoring against ERA5 with SARAH-3 mixes the forecast error with the difference between the two data sources.
- **Against measurements.** Where measured feed-in exists, convert both the forecast and the reference to feed-in and score both against the measurement. This also shows which reference is closer to reality.

For the redispatch study, the difference between the forecast run and the reference run matters most. Use the same conversion from weather to power in both.

## Beyond PyPSA-Eur

- The study design on the third slide feeds forecast capacity factors into the market run and actual capacity factors into the [redispatch](redispatch.md) run.
- The PyPSA example [Forecast errors and the value of foresight](https://docs.pypsa.org/latest/examples/forecast-errors/) separates two effects for a battery on the day-ahead market: limited foresight and wrong forecasts.

## Resources

- atlite pull request [#561: open_meteo module](https://github.com/PyPSA/atlite/pull/561), with the notebook `docs/examples/forecasts_with_open_meteo.ipynb`
- [Open-Meteo documentation](https://open-meteo.com/en/docs) with the list of weather models
- Paper on the earlier pull request #436: [Enhancing energy system modeling with global weather forecast integration: a German case study with European outlook](https://doi.org/10.1109/EEM64765.2025.11050223). 21st International Conference on the European Energy Market (EEM), 2025.
- [atlite documentation](https://atlite.readthedocs.io/)
