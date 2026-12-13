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

`open_meteo_model` selects one weather model, for example `"icon_d2"` or `"ecmwf_ifs025"`; without it, Open-Meteo picks the best models for each location. For past dates, ERA5 adds the missing variables with `module=["open_meteo", "era5-edh"]`.

For day-ahead forecast errors you need full model runs. Own forecast files can replace the weather variables of an existing cutout, which is an `xarray.Dataset` with fixed variable names such as `wnd100m`, `influx_direct` and `temperature`.

When you compare a forecast with a reference, take both from consistent sources and use the same conversion from weather to power. For solar, the SARAH-3 satellite data represent clouds better than the ERA5 reanalysis.

## Try it

1. Run the script above in an environment with the branch of the pull request. It needs no account and writes `wind-forecast.csv`.

   ```sh
   uv run --with "atlite @ git+https://github.com/PyPSA/atlite@open-meteo" python forecast_cutout.py
   ```

2. Change `region` and `open_meteo_model`. Keep the region small: the free API limits the number of calls per day, and each grid cell counts as at least one call.
3. The example notebook of the pull request, [`forecasts_with_open_meteo.ipynb`](https://github.com/PyPSA/atlite/blob/open-meteo/docs/examples/forecasts_with_open_meteo.ipynb), also compares past forecasts with ERA5. That part needs an API key for ERA5.

## Resources

- atlite pull request [#561: open_meteo module](https://github.com/PyPSA/atlite/pull/561), with the notebook `docs/examples/forecasts_with_open_meteo.ipynb`
- [Open-Meteo documentation](https://open-meteo.com/en/docs) with the list of weather models; the data are CC BY 4.0 and the free API is for non-commercial use
- [Redispatch](redispatch.md): forecast in the market run, actual weather in the redispatch run
- PyPSA example [Forecast errors and the value of foresight](https://docs.pypsa.org/latest/examples/forecast-errors/)
- Paper on the earlier pull request #436: [Enhancing energy system modeling with global weather forecast integration: a German case study with European outlook](https://doi.org/10.1109/EEM64765.2025.11050223). 21st International Conference on the European Energy Market (EEM), 2025.
