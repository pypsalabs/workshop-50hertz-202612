# Temporal aggregation and small test models

This page shows the PyPSA-Eur settings that reduce the number of time steps and speed up test runs. The examples are for PyPSA-Eur v2026.11.1.

:::{iframe} ../temporal-aggregation.pdf
:width: 100%
:title: Temporal aggregation slides
:::

## Configuration

```{literalinclude} ../configs/temporal-aggregation.yaml
:language: yaml
```

| Setting | Example | Effect |
|---|---|---|
| [`snapshots`](https://pypsa-eur.readthedocs.io/en/latest/configuration/#snapshots_cf) | two weeks | short window; both ends are included |
| [`clustering: temporal: averaging`](https://pypsa-eur.readthedocs.io/en/latest/configuration/#clustering_cf) | `3h` | mean over blocks of equal length |
| `clustering: temporal: segmentation` | `112` | number of blocks of variable length, chosen with [tsam](https://github.com/FZJ-IEK3-VSA/tsam) |
| `clustering: temporal: representative` | `3` | keeps every third hour and scales its weight |
| [`renewable: <technology>: excluder_resolution`](https://pypsa-eur.readthedocs.io/en/latest/configuration/#renewable_cf) | `1000` | raster size of the land eligibility analysis in metres |

Unit commitment and ramp limits count time steps, not hours. Keep hourly steps for dispatch and redispatch studies, and use a short window to make them small.

## Try it

1. Copy `configs/temporal-aggregation.yaml` into the `config/` folder of a PyPSA-Eur checkout.
2. Look at the planned steps, then run the hourly model of two weeks. The first run also downloads the input data.

   ```sh
   pixi run snakemake -n --configfile config/temporal-aggregation.yaml
   pixi run snakemake -call --configfile config/temporal-aggregation.yaml
   ```

3. Set `run: name: segmentation`, enable `segmentation: 112` and run again.
4. Compare the two results:

   ```python
   import pypsa

   hourly = pypsa.Network("results/temporal-aggregation/networks/solved_2050.nc")
   coarse = pypsa.Network("results/segmentation/networks/solved_2050.nc")
   for n in [hourly, coarse]:
       print(len(n.snapshots), n.objective / 1e6)
   ```

5. Predict first, then check: how does the battery capacity change with `averaging: 6h`?

## Resources

- PyPSA-Eur: [Temporal aggregation](https://pypsa-eur.readthedocs.io/en/latest/insights/temporal-aggregation/) compares accuracy and effort; [Model resolution](https://pypsa-eur.readthedocs.io/en/latest/design/resolution/#temporal-resolution)
- PyPSA: [Time series aggregation example](https://docs.pypsa.org/latest/examples/time-series-aggregation/) with `n.cluster.temporal.resample("3h")`, `.downsample(3)` and `.segment(2920)` for any network
- Kotzur, L., et al. (2018). [Impact of different time series aggregation methods on optimal energy system design](https://doi.org/10.1016/j.renene.2017.10.017). Renewable Energy, 117, 474-487.
- Hoffmann, M., et al. (2020). [A review on time series aggregation methods for energy system models](https://www.mdpi.com/1996-1073/13/3/641). Energies, 13, 641.
