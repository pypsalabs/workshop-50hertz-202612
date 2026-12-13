# Redispatch

:::{div}
:class: block-meta
**Question:** How can a model with several nodes in Germany and one node per bidding zone abroad reproduce redispatch, and later the effect of forecast errors on it?<br>
**Status:** PyPSA-Eur v2026.11.1 builds and solves the networks, but it has no redispatch rule. The redispatch stage is own code on top of PyPSA v1.4.0 and linopy. The code on this page is a sketch of the method we use in an ongoing study; it is not part of a release.
:::

:::{iframe} ../redispatch.pdf
:width: 100%
:title: Redispatch slides
:::

## The method in short

1. **Market run.** One bus per bidding zone, trade limits between zones, no lines inside a zone. The result is a schedule for every unit and hour.
2. **Redispatch run.** The same units on the full grid. Each unit gets two new variables, `up` and `down`, tied to the schedule: `final = market + up - down`.
3. **Objective.** Operating cost of the final dispatch, plus a bid and a volume penalty on every MWh moved. With a penalty above the spread of marginal costs, the run resolves bottlenecks and leaves all else alone.
4. **What stays fixed.** Trade between countries, storage levels at the ends of each block, and all units without a bid.

## Configuration

PyPSA-Eur provides the network of stage 2. Germany is resolved into its 38 NUTS2 regions and every other country is one node. A second scenario clusters the same system to bidding zones for comparison.

```{literalinclude} ../configs/redispatch.yaml
:language: yaml
```

```{literalinclude} ../configs/redispatch/scenarios.yaml
:language: yaml
```

Administrative clustering works per country. For one node per *bidding zone* abroad (Denmark, Sweden, Norway and Italy have several) together with many nodes in Germany, write your own bus map and use `clustering: mode: custom_busmap`. The [custom data page](custom-data.md) shows the file format.

## Try it

1. Check out PyPSA-Eur v2026.11.1. Copy `configs/redispatch.yaml` to `config/redispatch.yaml` and `configs/redispatch/scenarios.yaml` to `config/scenarios.redispatch.yaml`.
2. Build and solve both networks for two weeks. Do a dry run first:

   ```sh
   snakemake -call solve_networks --configfile config/redispatch.yaml -n
   snakemake -call solve_networks --configfile config/redispatch.yaml
   ```

3. The solved nodal network `results/nodal/networks/solved_2025.nc` is the **nodal benchmark**: the cheapest dispatch that respects the grid. No redispatch can be cheaper.
4. Derive the market network from the nodal one and solve it (first sketch below).
5. Run the redispatch (second sketch) and compare volumes and costs.
6. Change one lever at a time: `penalty=0`, `lines.s_max_pu` at 1.0 in place of 0.7, a higher cost of load shedding.

### Sketch: market network from the nodal network

Derive the market network from the nodal network. Both then hold the same units under the same names, which the redispatch needs. The scenario `zonal` of the config is useful to compare prices, but PyPSA-Eur aggregates its plants differently, so its units do not match.

```python
import pandas as pd
import pypsa

n = pypsa.Network("results/nodal/networks/solved_2025.nc")

# bus -> zone; here one zone per country
zones = n.buses.country

m = n.copy()
m.remove("Line", m.lines.index)
m.remove("Transformer", m.transformers.index)
m.remove("Link", m.links.index)  # sketch: assumes all links are DC lines
m.add("Bus", zones.unique(), carrier="AC")
for c in ["Generator", "Load", "StorageUnit", "Store"]:
    static = m.components[c].static
    static["bus"] = static.bus.map(zones)
m.remove("Bus", n.buses.index)

# trade limits between zones: one link per border, both directions
# ntc: table with the columns bus0, bus1, p_nom (your data, see the clustering page)
m.add("Link", ntc.index, bus0=ntc.bus0, bus1=ntc.bus1, p_nom=ntc.p_nom, p_min_pu=-1)
m.optimize(solver_name="highs")
```

The trade limits decide much of the result. Summed line ratings are far above real transfer capacities; see [clustering and the NTC problem](clustering-ntc.md) and [flow-based market coupling](flow-based.md).

### Sketch: the redispatch stage

A short version for generators and one block of snapshots. Our implementation adds storage units, stores and links, parallel blocks with fixed storage levels at their ends, and a cost for changes of the exchange.

```python
import xarray as xr


def redispatch(n, m, bids, penalty=300.0, areas=None, **kwargs):
    """
    Redispatch the market schedule of ``m`` on the nodal network ``n``.

    bids : table with the columns "up" and "down" in EUR/MWh, one row per
        generator that takes part. All other generators keep their schedule.
    penalty : volume penalty in EUR/MWh on top of all bids.
    areas : area per bus, e.g. the country. Up and down then balance within
        each area, so the exchange between areas stays as in the market run.
    """
    r = n.copy()
    market = m.generators_t.p

    def add_bids(r, sns):
        model = r.model
        units = bids.index.rename("name")
        frozen = r.generators.index.difference(units).rename("name")
        schedule = xr.DataArray(market.loc[sns], dims=["snapshot", "name"])
        p = model["Generator-p"]

        # units without a bid keep their market schedule
        model.add_constraints(
            p.sel(name=frozen) == schedule.sel(name=frozen), name="frozen"
        )

        # final = market + up - down
        planned = schedule.sel(name=units)
        up = model.add_variables(0, coords=planned.coords, name="up")
        down = model.add_variables(0, coords=planned.coords, name="down")
        model.add_constraints(p.sel(name=units) - up + down == planned, name="bids")

        # bids and penalty steer the solution; they are not payments
        weights = xr.DataArray(r.snapshot_weightings.objective.loc[sns])
        up_cost = xr.DataArray(bids.up + penalty)
        down_cost = xr.DataArray(bids.down + penalty)
        model.objective += (weights * (up_cost * up + down_cost * down)).sum()

        # redispatch balances within each area
        if areas is not None:
            area = r.generators.bus[units].map(areas)
            for a, members in units.groupby(area).items():
                moved = (up - down).sel(name=members).sum("name")
                model.add_constraints(moved == 0, name=f"exchange-{a}")

    r.optimize(extra_functionality=add_bids, **kwargs)
    return r


carrier = n.generators.carrier
bids = pd.DataFrame({"up": 0.1, "down": 0.1}, index=n.generators.index)
renewable = carrier.isin(["onwind", "offwind-ac", "solar", "ror"])
bids.loc[renewable, "down"] = 34.6  # curtail renewables last

r = redispatch(n, m, bids, areas=n.buses.country, solver_name="highs")

moved = r.generators_t.p - m.generators_t.p
up_volume = moved.clip(lower=0).sum().sum()     # MWh
down_volume = -moved.clip(upper=0).sum().sum()  # MWh
cost = r.statistics.opex().sum() - m.statistics.opex().sum()
```

Both sketches run on the SciGRID example network of PyPSA v1.4.0 with load shedding added. They have not been run against v2026.11.1 networks. Treat them as a starting point.

### Bids used in our study

| Carrier | Up (EUR/MWh) | Down (EUR/MWh) | Source |
|---|---|---|---|
| Lignite | 4.41 | 2.96 | Mark-ups of the German TSOs (2019), published by ENTSO-E |
| Hard coal | 10.46 | 3.25 | as above |
| Gas, combined cycle | 4.79 | 4.18 | as above |
| Gas, open cycle | 15.31 | 0.1 | as above |
| Wind, solar, run-of-river | 0.1 | 34.6 | 10 times the mean downward mark-up, after the minimum factor of Redispatch 2.0 |
| Bioenergy, waste | 0.1 | 17.3 | 5 times the mean downward mark-up |
| Storage, links | 0.1 | 0.1 | own choice |

A bid of 0.1 where the source has zero makes the solution unique. On top comes the volume penalty of 300 EUR/MWh; marginal costs in the 2024 network range from 0 to 282 EUR/MWh.

## What our benchmark showed

Model: about 200 nodes in Europe, 60 % of them in Germany, hourly, one German zone, bids as above. Observed values: Bundesnetzagentur. The study is not published yet.

| German units, TWh | Up | Down | Of which wind, solar, run-of-river down |
|---|---|---|---|
| 2024 observed | 12.9 | 17.3 | 9.4 |
| 2024 model | 30.0 | 32.5 | 23.7 |
| 2024 model, full line ratings | 19.0 | 16.2 | 12.4 |
| 2023 observed | 15.2 | 19.1 | 10.4 |
| 2023 model | 27.7 | 37.1 | 26.5 |

- The model moves about twice the observed volume in both years. The cost is closer: 2.4 bn EUR against 3.3 bn EUR observed in 2023.
- **Line limit.** The limit of 70 % of each rating stands for N-1 security. It is the strongest lever: with full ratings the volumes come close to the observed ones. Seasonal or dynamic ratings are the next step.
- **Volume penalty.** Without it, curtailment fits (10 TWh), but the run re-optimises the whole dispatch (52 TWh up). With it, curtailment is too high, because curtailing behind a bottleneck relieves it with the least volume.
- **Exchange.** A change of the German net position costs 10 EUR/MWh in our runs. At 50 EUR/MWh it almost never changes.

## Pitfalls

- **Read changes, not levels.** Compare two runs that differ in one setting. The level itself is off by a factor of two.
- **Load shedding is a warning sign.** With the volume penalty, shedding at 3,000 EUR/MWh was cheaper than redispatch with a weak effect on the congested line. We use 12,000 EUR/MWh in the redispatch run.
- **Free storage levels at the end of a block.** If the last block may end at any level, redispatch gets free energy, and the result can be cheaper than the nodal benchmark. Every block must end at the market level.
- **Unit commitment start state.** Units that start "off" with a minimum down time caused load shedding in the first hours. Take the status from the market run.
- **Weekly blocks against a rolling horizon.** Blocks run in parallel, but hydro can no longer shift water across weeks. Redispatch cost rose by about 4.5 %.
- **Duals of the redispatch run are not prices.** They include bids and penalties. Take prices from the market run and costs from the final dispatch.
- **The same constraints in both runs.** A reserve or another custom constraint in the market run must also be in the redispatch run.
- **Losses.** ENTSO-E load already includes grid losses. Switch losses off, or correct the load.

## Forecast errors

The two-stage structure fits the forecast question:

1. Market run with wind and solar availability from the **day-ahead forecast**.
2. Redispatch run with the **actual** availability. Renewable units then deviate from their schedule even without a bottleneck, so give them a low bid in both directions or model the balancing step separately.
3. Repeat both runs with the actual availability in the market run. The difference in volume is the effect of the forecast error.

This is an upper bound. Intraday trade corrects part of the error before redispatch starts. The [forecasts page](forecasts.md) shows how to build forecast and actual profiles with atlite.

## Beyond this method

- **Security.** `n.optimize.optimize_security_constrained()` adds N-1 constraints for chosen outages in place of the flat 70 % limit. See the [SCLOPF example](https://docs.pypsa.org/latest/examples/scigrid-sclopf/).
- **Clustered plants.** If single plants are unknown, the Joint Research Centre bounds upward redispatch of a cluster by its minimum-load share (2024 report, section 2.6).
- **Grid reserve.** The same reports check the redispatch result for load shedding, add reserve plants, and run again.
- **Market-based redispatch.** The method is cost-based. Strategic bidding ("inc-dec gaming") is not in the model.

## Resources

- PyPSA example: [Redispatch with SciGRID](https://docs.pypsa.org/latest/examples/scigrid-redispatch/), a small two-stage case in a notebook.
- Thomassen, G., Fuhrmanek, A., Cadenovic, R., Pozo Camara, D., & Vitiello, S. (2024). [Redispatch and congestion management](https://data.europa.eu/doi/10.2760/853898). Joint Research Centre, JRC137685. Redispatch with PyPSA at 1024 nodes; minimises volume.
- Thomassen, G., & Fuhrmanek, A. (2025). [Locational price signals in Europe](https://data.europa.eu/doi/10.2760/7466842). Joint Research Centre, JRC142047. Section 3.4 introduces the volume penalty used here.
- Bundesnetzagentur: observed redispatch volumes and costs on [SMARD](https://www.smard.de/).
- PyPSA user guide: [custom constraints](https://docs.pypsa.org/latest/user-guide/optimization/custom-constraints/) and [rolling horizon example](https://docs.pypsa.org/latest/examples/rolling-horizon/).
