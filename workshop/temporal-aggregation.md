# Temporal aggregation and small test models

This page shows the PyPSA-Eur settings that reduce the number of time steps and speed up test runs. The examples are for PyPSA-Eur v2026.11.1. For background on the methods, see {cite:t}`kotzur2018` and {cite:t}`hoffmann2020`.

:::{iframe} ../temporal-aggregation.pdf
:width: 100%
:title: Temporal aggregation slides
:::

## Configuration

```{literalinclude} ../configs/temporal-aggregation.yaml
:language: yaml
```

Set at most one of the three keys under [`clustering: temporal`](https://pypsa-eur.readthedocs.io/en/latest/configuration/#clustering_cf). `segmentation` takes the number of blocks and uses [tsam](https://github.com/FZJ-IEK3-VSA/tsam); `representative: 3` keeps every third hour. [`excluder_resolution`](https://pypsa-eur.readthedocs.io/en/latest/configuration/#renewable_cf) is the raster size of the land eligibility analysis in metres.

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
