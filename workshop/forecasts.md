# Weather forecasts with atlite

This page shows how atlite can build wind and solar time series from weather forecasts. The module `open_meteo` is an open pull request ([atlite #561](https://github.com/PyPSA/atlite/pull/561)) and not yet part of a release.

:::{iframe} ../forecasts.pdf
:width: 100%
:title: Weather forecast slides
:::

## Usage

Pull request #561 is the streamlined version of the earlier pull request [#436](https://github.com/PyPSA/atlite/pull/436) and is planned to be merged. With its branch, atlite builds a cutout from a forecast:

```{literalinclude} ../configs/forecasts/forecast_cutout.py
:language: python
```

| Argument | Values | Meaning |
|---|---|---|
| `open_meteo_api` | `"forecast"` (default) | the latest forecast, up to 16 days ahead |
| | `"historical-forecast"` | an archive of past forecasts |
| | `"archive"` | reanalysis data, mainly ERA5 |
| `open_meteo_model` | e.g. `"icon_d2"`, `"ecmwf_ifs025"` | one weather model; without it, Open-Meteo picks the best models for each location |

Open-Meteo has no albedo, top-of-atmosphere radiation, surface roughness or runoff. For past dates, ERA5 adds them with `module=["open_meteo", "era5-edh"]`. Without ERA5, wind needs `interpolation_method="power"`.

The archive of past forecasts joins the first hours of each model run, so its lead time is a few hours and not a day. For day-ahead forecast errors you need the full model runs, for example your own files.

## Own forecast files

A cutout is an `xarray.Dataset` with fixed variable names. One route is to take an ERA5 cutout of the same region and time and to replace its weather variables with your forecast, interpolated to the cutout grid and in the same units. This is an untested sketch:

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

When you compare a forecast with a reference, take both from consistent sources and use the same conversion from weather to power. For solar, the SARAH-3 satellite data represent clouds better than the ERA5 reanalysis.

## Try it

1. Open [workshop.pypsalabs.org](https://workshop.pypsalabs.org) and a terminal. Install the branch and get its example notebook:

   ```sh
   pip install "git+https://github.com/PyPSA/atlite@open-meteo"
   git clone --depth 1 --branch open-meteo https://github.com/PyPSA/atlite.git
   ```

2. Open `atlite/docs/examples/forecasts_with_open_meteo.ipynb` and run the first part: a wind forecast for the next three days. It needs no account.
3. Change `region` and `open_meteo_model`. Keep the region small: the free API allows 10 000 calls per day, and each grid cell counts as at least one call per feature.
4. The second part compares past forecasts with ERA5. It needs an API key for ERA5 from the Earth Data Hub or the Climate Data Store.

## Resources

- atlite pull request [#561: open_meteo module](https://github.com/PyPSA/atlite/pull/561), with the notebook `docs/examples/forecasts_with_open_meteo.ipynb`
- [Open-Meteo documentation](https://open-meteo.com/en/docs) with the list of weather models; the data are CC BY 4.0 and the free API is for non-commercial use
- [Redispatch](redispatch.md): forecast in the market run, actual weather in the redispatch run
- PyPSA example [Forecast errors and the value of foresight](https://docs.pypsa.org/latest/examples/forecast-errors/)
- Paper on the earlier pull request #436: [Enhancing energy system modeling with global weather forecast integration: a German case study with European outlook](https://doi.org/10.1109/EEM64765.2025.11050223). 21st International Conference on the European Energy Market (EEM), 2025.
