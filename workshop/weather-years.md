# Several weather years

This page shows how to run PyPSA-Eur for several weather years, as one model per year or as one model across years. The examples are for PyPSA-Eur v2026.11.1.

:::{iframe} ../weather-years.pdf
:width: 100%
:title: Weather years slides
:::

## Configuration

The weather year is set in two places that must match: [`snapshots`](https://pypsa-eur.readthedocs.io/en/latest/configuration/#snapshots_cf) defines the modelled hours, and [`atlite: default_cutout`](https://pypsa-eur.readthedocs.io/en/latest/configuration/#atlite_cf) names the weather data that covers them. Both accept lists. With [`run: scenarios`](https://pypsa-eur.readthedocs.io/en/latest/configuration/#run_cf), each scenario sets its own pair.

```{literalinclude} ../configs/weather-years.yaml
:language: yaml
```

```{literalinclude} ../configs/weather-years/scenarios.yaml
:language: yaml
```

The [weather data page](https://pypsa-eur.readthedocs.io/en/latest/data-cutouts/) lists the ready-made cutouts. Demand also depends on the year: `load: prefer_synthetic: true` uses synthetic demand that follows the weather of each year, and `load: fixed_year` always uses the measured demand of one year.

In a model across several years, annual costs and loads are multiplied by the number of years. Divide the total cost by the number of years before you compare it with a single-year model.

## Try it

1. Copy `configs/weather-years.yaml` to `config/` and `configs/weather-years/scenarios.yaml` to `config/scenarios.weather-years.yaml` in a PyPSA-Eur checkout.
2. Check the plan. It lists two cutout downloads and three `solve_network` jobs:

   ```sh
   pixi run snakemake -n --configfile config/weather-years.yaml | grep -E "retrieve_cutout|solve_network"
   ```

3. Add your settings for countries, clustering and solver. Then run one scenario first, for example with `run: name: [wy-2013]`:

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

## Resources

- PyPSA-Eur: [Weather data](https://pypsa-eur.readthedocs.io/en/latest/data-cutouts/) and the pull request [Multiple weather years in one model](https://github.com/PyPSA/pypsa-eur/pull/1613)
- PyPSA: [Network collection](https://docs.pypsa.org/latest/user-guide/collection/) to compare solved networks
- [Stochastic optimisation](stochastic.md) treats weather years as scenarios with probabilities.
- Gøtske, E. K., Andresen, G. B., Neumann, F., & Victoria, M. (2024). [Designing a sector-coupled European energy system robust to 60 years of historical weather data](https://doi.org/10.1038/s41467-024-54853-3). Nature Communications, 15, 10680.
