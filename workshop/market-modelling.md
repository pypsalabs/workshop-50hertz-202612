# Market modelling

:::{div}
:class: block-meta
**Question:** Which levers matter most for a realistic dispatch: the market rules, the grid, or both?<br>
**Status:** All settings in the example config are in PyPSA-Eur v2026.11.1. Plant outages ([PR 1895](https://github.com/PyPSA/pypsa-eur/pull/1895)) and heat-following CHP ([PR 2454](https://github.com/PyPSA/pypsa-eur/pull/2454)) are open pull requests. Flow-based trade limits are merged in PyPSA but not released, and not in PyPSA-Eur.
:::

:::{iframe} ../market-modelling.pdf
:width: 100%
:title: Market modelling slides
:::

## Short answer

Both, but at different stages. A day-ahead market clears per bidding zone, so the market run needs good plants, prices and trade limits *between* zones. Lines *inside* a zone do not affect the schedule. They decide the [redispatch](redispatch.md) afterwards.

## Configuration

A dispatch-only model of Europe for January 2024, one node per bidding zone, trade limits from the TYNDP reference grid.

```{literalinclude} ../configs/market-modelling.yaml
:language: yaml
```

What each group of settings does:

| Lever | Setting | Effect |
|---|---|---|
| No investment | `extendable_carriers` empty, `transmission_limit: v1.0` | Existing plants and lines only |
| Zones and trade limits | `base_network: tyndp`, `administrative: level: bz` | One node per zone, net transfer capacities between them |
| Prices of the year | `dynamic_fuel_price`, `emission_prices: dynamic` | Monthly fuel prices and a daily CO{sub}`2` price shift the merit order over the year |
| Plants as units | `exclude_carriers`, `consider_efficiency_classes` | A stepped supply curve in place of one average plant per fuel |
| Unit commitment | `unit_commitment`, `linearized_unit_commitment` | Minimum load, start-up cost and minimum up and down times, without binaries |
| Hydro | `flatten_dispatch` | Reservoirs follow the seasonal inflow in place of perfect foresight over the year |
| Foresight | `rolling_horizon`, `horizon`, `overlap` | The model sees 9 days and keeps 7 |
| Reserve | `operational_reserve` | Online plants hold back capacity |
| Wind sites | `resource_classes` | Good and poor sites of a zone get separate profiles |

## Try it

1. Check out PyPSA-Eur v2026.11.1 and copy `configs/market-modelling.yaml` to `config/market-modelling.yaml`.
2. Dry run, then run. The weather data file for 2024 has about 6 GB.

   ```sh
   snakemake -call solve_networks --configfile config/market-modelling.yaml -n
   snakemake -call solve_networks --configfile config/market-modelling.yaml
   ```

3. Look at prices and generation:

   ```python
   import pypsa

   n = pypsa.Network("results/market-bz/networks/solved_2025.nc")
   n.buses_t.marginal_price.filter(like="DE").describe()
   n.statistics.energy_balance(groupby=["bus", "carrier"], bus_carrier="AC").filter(like="DE")
   ```

4. Compare with the day-ahead prices and generation by fuel of the [ENTSO-E Transparency Platform](https://transparency.entsoe.eu/) for the same month.
5. Switch one lever off and run again, e.g. `dynamic_fuel_price: false` or `unit_commitment: false`. Give each variant its own `run: name`, or use [scenarios](workflow.md).

## What our benchmark showed

A benchmark of Germany for 2024 (one German zone, hourly; not published yet) against ENTSO-E data:

| Germany, 2024 | Observed | Model |
|---|---|---|
| Mean day-ahead price (EUR/MWh) | 78.5 | 83.2 |
| Standard deviation of the price (EUR/MWh) | 52.7 | 15.1 |
| Hours with a price at or below zero | 519 | 0 |
| Lignite generation (TWh) | 71 | 41 |
| Hard coal generation (TWh) | 27 | 72 |
| Gas generation (TWh) | 57 | 76 |
| Onshore wind generation (TWh) | 113 | 116 |

The price level and the renewable output fit. The price spread is less than a third of the observed one, and lignite and hard coal are swapped. Likely causes, not yet tested one by one:

- No unit bids below zero: subsidised renewables, and plants that must run for heat.
- All plants are always available; real outages make scarce hours scarcer.
- One fuel cost per fuel. The real cost of lignite differs by mine and plant.

## Pitfalls

- **Start on the first day of a month** with `dynamic_fuel_price: true` in v2026.11.1. Other start dates fail; this is fixed on the development branch ([PR 2466](https://github.com/PyPSA/pypsa-eur/pull/2466)).
- **Check the price data.** Dynamic fuel and CO{sub}`2` prices are historical series. Check that they cover your year before you trust the result.
- **Rolling horizon ends cyclic storage.** Storage starts empty and each window may empty it again. Reservoirs need a target level or a water value (see below).
- **NTCs are fixed numbers.** Real trade limits change by hour and depend on flows elsewhere. See [clustering and the NTC problem](clustering-ntc.md) and [flow-based market coupling](flow-based.md).
- **`n_clusters: all` skips clustering.** It suits the TYNDP base network, which is zonal already. With `base_network: osm`, leave `n_clusters` at a number, or the administrative clustering does not run.
- **Capacities follow the fleet of a year.** Set `powerplants_filter` and `estimate_renewable_capacities: year` to the year you model.
- **Load shedding at 3,000 EUR/MWh** shows up as price spikes. Count the hours before you interpret mean prices.

## Beyond PyPSA-Eur

These levers need own code or data today. PyPSA supports the modelling side of each.

- **Outages and maintenance.** Set `p_max_pu` per unit and hour from ENTSO-E outage data, or let PyPSA schedule maintenance: [maintenance scheduling example](https://docs.pypsa.org/latest/examples/maintenance-scheduling/).
- **Must-run and heat-following CHP.** Set `p_min_pu` per unit and hour from a heat demand profile.
- **Water values.** Solve a coarse run of the year first. Then either fix the storage level at the end of each window, or use the shadow price of the storage balance as the marginal cost of the reservoir. See the [water value example](https://docs.pypsa.org/latest/examples/water-value/).
- **Subsidies in the bids.** A negative `marginal_cost` for subsidised units produces negative prices in surplus hours.
- **Mix of PV orientations.** PyPSA-Eur assumes one slope and azimuth per carrier (`renewable: solar: resource: orientation`). East- and west-facing panels flatten the midday peak; add them as further carriers or blend the profiles.
- **Unit-level data.** Replace clustered plants by units from the Marktstammdatenregister; see [custom data](custom-data.md).

## Resources

- PyPSA-Eur configuration: [`electricity`](https://pypsa-eur.readthedocs.io/en/latest/configuration/#electricity_cf), [`conventional`](https://pypsa-eur.readthedocs.io/en/latest/configuration/#conventional_cf), [`clustering`](https://pypsa-eur.readthedocs.io/en/latest/configuration/#clustering_cf), [`solving`](https://pypsa-eur.readthedocs.io/en/latest/configuration/#solving_cf).
- PyPSA examples: [unit commitment](https://docs.pypsa.org/latest/examples/unit-commitment/), [rolling horizon](https://docs.pypsa.org/latest/examples/rolling-horizon/), [water values](https://docs.pypsa.org/latest/examples/water-value/).
- TYNDP reference grid in PyPSA-Eur: [PR 1646](https://github.com/PyPSA/pypsa-eur/pull/1646). Bidding zones: [PR 1578](https://github.com/PyPSA/pypsa-eur/pull/1578).
