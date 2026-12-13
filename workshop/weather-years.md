# Several weather years

:::{div}
:class: block-meta
**Question:** How much do results depend on the weather year, and how can one model cover several years?<br>
**Status:** Lists of snapshots and cutouts and scenario management are in PyPSA-Eur v2026.11.1. Stochastic optimisation is in PyPSA v1.4.0, but not a PyPSA-Eur setting.
:::

:::{iframe} ../weather-years.pdf
:width: 100%
:title: Weather years slides
:::

## Configuration

The weather year is set in two places that must match:

- [`snapshots`](https://pypsa-eur.readthedocs.io/en/latest/configuration/#snapshots_cf) defines the modelled hours.
- [`atlite: default_cutout`](https://pypsa-eur.readthedocs.io/en/latest/configuration/#atlite_cf) names the weather data that covers them.

Both accept lists. With [`run: scenarios`](https://pypsa-eur.readthedocs.io/en/latest/configuration/#run_cf), each scenario sets its own pair.

```{literalinclude} ../configs/weather-years.yaml
:language: yaml
```

The scenario file holds one model per weather year and one model across both years:

```{literalinclude} ../configs/weather-years/scenarios.yaml
:language: yaml
```

[Ready-made cutouts](https://pypsa-eur.readthedocs.io/en/latest/data-cutouts/) exist for 13 weather years: 1995, 1996, 2008 to 2010, 2012, 2013, 2019 to 2021 and 2023 to 2025. Each has about 6 GB.

Demand also depends on the year. Two settings of [`load`](https://pypsa-eur.readthedocs.io/en/latest/configuration/#load_cf) control this:

```yaml
load:
  prefer_synthetic: true   # synthetic demand that follows the weather of each year
  fixed_year: 2019         # or: always use the measured demand of one year
```

## Try it

1. Copy `configs/weather-years.yaml` to `config/` and `configs/weather-years/scenarios.yaml` to `config/scenarios.weather-years.yaml` in your PyPSA-Eur checkout.
2. Check the plan. It lists two cutout downloads and three `solve_network` jobs:

   ```sh
   pixi run snakemake -n --configfile config/weather-years.yaml | grep -E "retrieve_cutout|solve_network"
   ```

3. Add your usual settings for countries, clustering and solver to the config. Then run one scenario first, for example with `run: name: [wy-2013]`:

   ```sh
   pixi run snakemake -call --configfile config/weather-years.yaml
   ```

4. Compare the solved networks:

   ```python
   import pypsa

   runs = ["wy-2012", "wy-2013", "wy-2012-2013"]
   path = "results/weather-years/{}/networks/solved_2050.nc"
   networks = pypsa.NetworkCollection([pypsa.Network(path.format(r)) for r in runs])
   networks.statistics.optimal_capacity()
   ```

5. Predict first, then check: is the capacity of the two-year model closer to the mean or to the maximum of the single years?

## Pitfalls

- **Divide by the number of years.** In a model across several years, annual investment costs, energy limits and loads are multiplied by the number of years. Divide the total cost by the number of years before you compare it with a single-year model.
- **Do not share resources between weather years.** With `run: shared_resources: policy: base`, all scenarios would use the renewable profiles of one cutout.
- **Disk space and memory grow with each year.** Each cutout has about 6 GB, and the optimisation problem grows in proportion to the number of time steps. [Temporal aggregation](temporal-aggregation.md) helps.
- **One model per year gives one plan per year.** It shows the spread, but none of the plans is tested against the other years.

## Beyond PyPSA-Eur

- [Stochastic optimisation](stochastic.md) treats weather years as scenarios with probabilities: one investment decision, separate operation in each year.
- [`NetworkCollection`](https://docs.pypsa.org/latest/user-guide/collection/) compares several solved networks with joint statistics and plots.

:::{figure} weather-years-system-cost.png
:alt: Stacked bars of total system cost by technology, one bar per weather year, sorted from the cheapest to the most expensive year.

Total system cost by technology for each weather year, sorted from the cheapest to the most expensive year. Source: Gøtske et al. (2024), [CC BY-NC-ND 4.0](https://creativecommons.org/licenses/by-nc-nd/4.0/).
:::

## Resources

- PyPSA-Eur: [Weather data](https://pypsa-eur.readthedocs.io/en/latest/data-cutouts/) and the pull request [Multiple weather years in one model](https://github.com/PyPSA/pypsa-eur/pull/1613)
- PyPSA: [Network collection](https://docs.pypsa.org/latest/user-guide/collection/) and [Stochastic optimisation](https://docs.pypsa.org/latest/user-guide/optimization/stochastic/)
- Gøtske, E. K., Andresen, G. B., Neumann, F., & Victoria, M. (2024). [Designing a sector-coupled European energy system robust to 60 years of historical weather data](https://doi.org/10.1038/s41467-024-54853-3). Nature Communications, 15, 10680. One model per weather year over 60 years: robust designs need backup generation and transmission for rare compound weather events.
