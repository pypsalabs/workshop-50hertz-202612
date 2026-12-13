# Redispatch

:::{div}
:class: block-meta
**Question:** How can a model with several nodes in Germany and one node per bidding zone abroad reproduce redispatch, and later the effect of forecast errors on it?<br>
**Status:** PyPSA-Eur v2026.11.1 builds and solves the networks, but it has no redispatch rule. The redispatch stage is own code on top of PyPSA v1.4.0 and linopy. The script on this page is a short version of the method we use in an ongoing study. It runs on an example network of Great Britain and Ireland; it is not part of a release.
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

## Try it

The example uses the high-voltage grid of Great Britain and Ireland: 467 nodes, the plant fleet of 2024, and 96 hours of two storms in January 2024. It was built with PyPSA-Eur and is planned as a new PyPSA example network ([PyPSA #2260](https://github.com/PyPSA/PyPSA/pull/2260), open). Wind in the north and demand in the south make the grid the bottleneck.

1. Open a terminal on the workshop JupyterHub, or use any environment with PyPSA v1.4.0 and HiGHS.
2. Get the script and the network from the folder [`configs/redispatch/`](https://github.com/pypsalabs/workshop-50hertz-202612/tree/main/configs/redispatch) of the workshop repository.
3. Run it. It takes about two minutes.

   ```sh
   python redispatch_british_isles.py british_isles_grid.nc
   ```

4. Read the last lines of the output. With the settings of the script, we get:

   | Run | Operating cost (million EUR) |
   |---|---|
   | Market, one bus per country | 6.6 |
   | Nodal benchmark | 24.9 |
   | Market plus redispatch | 31.4 |

   The redispatch moves 339 GWh up and 277 GWh down, of which 234 GWh are curtailed wind and solar. The difference of 62 GWh is storage and hydro, which produce less than in the market run. No load is shed.

5. Change one setting at a time and run again. Our results:

   | Change | Up (GWh) | Down (GWh) | Cost after redispatch (million EUR) |
   |---|---|---|---|
   | None | 339 | 277 | 31.4 |
   | `PENALTY = 0` | 415 | 344 | 26.8 |
   | `n.lines.s_max_pu = 1.0` in place of 0.7 | 123 | 58 | 12.2 |

   - Without the penalty, more volume moves and the cost comes closer to the nodal benchmark: the run re-optimises the dispatch instead of only relieving lines.
   - With full line ratings, the nodal benchmark falls to 9.6 million EUR and the redispatch volume by about two thirds. The line limit is the strongest lever here too.
   - If storage must keep its market schedule, as units without a bid do, 19 GWh of load are shed in our test. Storage flexibility matters for redispatch.
   - Try another `NTC`: the trade limit changes the market schedule, and with it the redispatch.

The nodal benchmark is the cheapest dispatch that respects the grid. A redispatch cannot be cheaper. If yours is, a constraint is missing.

```{literalinclude} ../configs/redispatch/redispatch_british_isles.py
:language: python
```

The script is short on purpose. Our study implementation adds bids for storage and links, parallel weekly blocks with fixed storage levels at their ends, unit commitment, and a cost for changes of the exchange.

## Configuration: your own network

For your own model, PyPSA-Eur provides the nodal network. This configuration resolves Germany into its 38 NUTS2 regions and keeps every other country as one node. A second scenario clusters the same system to bidding zones for comparison.

```{literalinclude} ../configs/redispatch.yaml
:language: yaml
```

```{literalinclude} ../configs/redispatch/scenarios.yaml
:language: yaml
```

Copy both files into `config/` of a PyPSA-Eur v2026.11.1 checkout (the scenarios as `config/scenarios.redispatch.yaml`) and build the networks:

```sh
snakemake -call solve_networks --configfile config/redispatch.yaml -n
snakemake -call solve_networks --configfile config/redispatch.yaml
```

Then pass `results/nodal/networks/solved_2025.nc` to the functions of the script, with your zones and trade limits.

- **Derive the market network from the nodal one**, as the script does. Both then hold the same units under the same names. The scenario `zonal` is useful to compare prices, but PyPSA-Eur aggregates its plants differently, so its units do not match.
- **One node per bidding zone abroad.** Administrative clustering works per country. Denmark, Sweden, Norway and Italy have several zones. Together with many nodes in Germany this needs your own bus map and `clustering: mode: custom_busmap`. The [custom data page](custom-data.md) shows the file format.
- **Trade limits decide much of the result.** Summed line ratings are far above real transfer capacities; see [clustering and the NTC problem](clustering-ntc.md) and [flow-based market coupling](flow-based.md).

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
