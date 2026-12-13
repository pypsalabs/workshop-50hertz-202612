# Market modelling

This page shows the PyPSA-Eur settings that turn the planning model into a dispatch model of the day-ahead market, with one node per bidding zone.

:::{iframe} ../market-modelling.pdf
:width: 100%
:title: Market modelling slides
:::

## Configuration

A dispatch-only model of Europe for January 2024 with trade limits from the TYNDP reference grid, for PyPSA-Eur v2026.11.1.

```{literalinclude} ../configs/market-modelling.yaml
:language: yaml
```

| Lever | Setting |
|---|---|
| No investment | `extendable_carriers` empty, `transmission_limit: v1.0` |
| Zones and trade limits | `base_network: tyndp`, `administrative: level: bz` |
| Prices of the year | `dynamic_fuel_price`, `emission_prices: dynamic` |
| Plants as units, stepped supply curve | `exclude_carriers`, `consider_efficiency_classes` |
| Minimum load, start-up cost, without binaries | `unit_commitment` (linearised by default) |
| Reservoirs follow the seasonal inflow | `flatten_dispatch` |
| Limited foresight | `rolling_horizon`, `horizon`, `overlap` |
| Reserve held back by online plants | `operational_reserve` |
| Good and poor wind sites per zone | `resource_classes` |

## Try it

1. Copy `configs/market-modelling.yaml` to `config/market-modelling.yaml` in PyPSA-Eur. Dry run, then run. The weather data file for 2024 has about 6 GB.

   ```sh
   snakemake -call solve_networks --configfile config/market-modelling.yaml -n
   snakemake -call solve_networks --configfile config/market-modelling.yaml
   ```

2. Look at prices and generation:

   ```python
   import pypsa

   n = pypsa.Network("results/market-bz/networks/solved_2025.nc")
   n.buses_t.marginal_price.filter(like="DE").describe()
   n.statistics.energy_balance(groupby=["bus", "carrier"], bus_carrier="AC").filter(like="DE")
   ```

3. Compare with day-ahead prices and generation by fuel of the [ENTSO-E Transparency Platform](https://transparency.entsoe.eu/) for the same month.
4. Switch one lever off and run again, e.g. `unit_commitment: false`. Give each variant its own `run: name`, or use [scenarios](workflow.md).

## What needs own code or data

- **Outages and maintenance.** Set `p_max_pu` per unit and hour from ENTSO-E outage data, or let PyPSA [schedule maintenance](https://docs.pypsa.org/latest/examples/maintenance-scheduling/).
- **Must-run and heat-following CHP.** Set `p_min_pu` per unit and hour from a heat demand profile.
- **Water values.** Take reservoir levels or the shadow price of the storage balance from a coarse run of the year; see the [water value example](https://docs.pypsa.org/latest/examples/water-value/).
- **Subsidies in the bids.** A negative `marginal_cost` for subsidised units gives negative prices in surplus hours.
- **Unit-level data.** Replace clustered plants by units from a register; see [own data](custom-data.md).
- **Trade limits by hour.** See [flow-based market coupling](flow-based.md).

## Pitfalls

- **Start on the first day of a month** with `dynamic_fuel_price: true` in v2026.11.1 ([PR 2466](https://github.com/PyPSA/pypsa-eur/pull/2466) fixes other start dates).
- **A rolling horizon ends cyclic storage.** Storage starts empty and each window may empty it again. Reservoirs need a target level or a water value.
- **`n_clusters: all` skips clustering.** It suits the TYNDP base network, which is zonal already. With `base_network: osm`, keep a number.
- **Capacities follow the fleet of a year.** Set `powerplants_filter` and `estimate_renewable_capacities: year` to the year you model.

## Resources

- PyPSA-Eur configuration: [`electricity`](https://pypsa-eur.readthedocs.io/en/latest/configuration/#electricity_cf), [`conventional`](https://pypsa-eur.readthedocs.io/en/latest/configuration/#conventional_cf), [`clustering`](https://pypsa-eur.readthedocs.io/en/latest/configuration/#clustering_cf), [`solving`](https://pypsa-eur.readthedocs.io/en/latest/configuration/#solving_cf)
- PyPSA examples: [unit commitment](https://docs.pypsa.org/latest/examples/unit-commitment/), [rolling horizon](https://docs.pypsa.org/latest/examples/rolling-horizon/)
- TYNDP reference grid in PyPSA-Eur: [PR 1646](https://github.com/PyPSA/pypsa-eur/pull/1646); bidding zones: [PR 1578](https://github.com/PyPSA/pypsa-eur/pull/1578)
