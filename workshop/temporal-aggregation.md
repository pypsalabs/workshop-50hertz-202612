# Temporal aggregation and small test models

:::{div}
:class: block-meta
**Question:** How can a model solve faster without changing its conclusions?<br>
**Status:** All settings are in PyPSA-Eur v2026.11.1.
:::

:::{iframe} ../temporal-aggregation.pdf
:width: 100%
:title: Temporal aggregation slides
:::

## Configuration

A full year has 8760 hourly time steps. Three settings reduce the effort:

- [`snapshots`](https://pypsa-eur.readthedocs.io/en/latest/configuration/#snapshots_cf) selects a short window, for example two weeks. Both ends are included.
- [`clustering: temporal`](https://pypsa-eur.readthedocs.io/en/latest/configuration/#clustering_cf) merges time steps. Only one of `averaging`, `segmentation` and `representative` may be set.
- [`renewable: <technology>: excluder_resolution`](https://pypsa-eur.readthedocs.io/en/latest/configuration/#renewable_cf) sets the raster size of the land eligibility analysis in metres. A coarse raster makes this step much faster.

```{literalinclude} ../configs/temporal-aggregation.yaml
:language: yaml
```

| Setting | Example | Effect |
|---|---|---|
| `averaging` | `3h` | mean over blocks of equal length |
| `segmentation` | `2920` | number of blocks of variable length, chosen with [tsam](https://github.com/FZJ-IEK3-VSA/tsam); 2920 blocks in a full year are 3 hours on average |
| `representative` | `3` | keeps every third hour and scales its weight |

## Try it

1. Copy `configs/temporal-aggregation.yaml` into the `config/` folder of your PyPSA-Eur checkout.
2. Look at the planned steps without running them:

   ```sh
   pixi run snakemake -n --configfile config/temporal-aggregation.yaml
   ```

3. Run the hourly model of two weeks. The first run also downloads the input data.

   ```sh
   pixi run snakemake -call --configfile config/temporal-aggregation.yaml
   ```

4. Set `run: name: segmentation` and `segmentation: 112` and run again. The workflow repeats its steps under the new run name, but reuses the downloaded data.
5. Compare the two results:

   ```python
   import pypsa

   hourly = pypsa.Network("results/temporal-aggregation/networks/solved_2050.nc")
   coarse = pypsa.Network("results/segmentation/networks/solved_2050.nc")
   for n in [hourly, coarse]:
       print(len(n.snapshots), n.objective / 1e6)
   ```

6. Predict first, then check: how do the battery capacity and the solving time change with `averaging: 6h`?

## Pitfalls

- **A short window is not a short year.** Annual quantities, such as investment costs and CO2 limits, do not fit a window of two weeks. Use short windows to test the workflow and to study dispatch, not to plan investments.
- **Unit commitment and ramp limits count time steps, not hours.** In PyPSA, `min_up_time` is a number of snapshots, and `ramp_limit_up` applies from one snapshot to the next. Keep hourly steps for dispatch and redispatch studies.
- **Aggregation lowers system cost.** It smooths the peaks and ramps that the system must balance. Treat the cost of a coarse model as a lower estimate.
- **Coarse averaging favours solar.** Blocks of 10 to 12 hours flatten the daily solar cycle, so the model builds more solar and fewer batteries.
- **Rolling horizon needs the order of time.** Averaging and segmentation keep it. The horizon is counted in time steps, so its length in hours changes with the aggregation.

## Beyond PyPSA-Eur

PyPSA has the same methods for any network: `n.cluster.temporal.resample("3h")`, `.downsample(3)` and `.segment(2920)`. See the [time series aggregation example](https://docs.pypsa.org/latest/examples/time-series-aggregation/).

:::{figure} time-series-aggregation.png
:alt: Multi-panel comparison of segmentation and averaging against an hourly sector-coupled model: system cost, solving time and memory by aggregation level, cost and capacity differences by technology, storage filling levels, and electricity balances in a winter and a summer week.

Time series aggregation compared with an hourly sector-coupled model of 60 regions. With segmentation, the system cost stays close to the hourly model up to about 8 hours per time step. With averaging, it stays close up to about 4 hours. Source: [PyPSA-Eur documentation](https://pypsa-eur.readthedocs.io/en/latest/insights/temporal-aggregation/).
:::

## Resources

- PyPSA-Eur: [Temporal aggregation](https://pypsa-eur.readthedocs.io/en/latest/insights/temporal-aggregation/) (accuracy against effort) and [Model resolution](https://pypsa-eur.readthedocs.io/en/latest/design/resolution/#temporal-resolution)
- PyPSA: [Time series aggregation example](https://docs.pypsa.org/latest/examples/time-series-aggregation/)
- Kotzur, L., et al. (2018). [Impact of different time series aggregation methods on optimal energy system design](https://doi.org/10.1016/j.renene.2017.10.017). Renewable Energy, 117, 474-487.
- Hoffmann, M., et al. (2020). [A review on time series aggregation methods for energy system models](https://www.mdpi.com/1996-1073/13/3/641). Energies, 13, 641.
