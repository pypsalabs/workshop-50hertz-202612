# Redispatch

This page shows how to model redispatch in two stages with PyPSA: a market run per bidding zone, then a second run on the full grid. PyPSA-Eur builds the networks; the redispatch stage is a short script of your own.

:::{iframe} ../redispatch.pdf
:width: 100%
:title: Redispatch slides
:::

## Try it

The example uses the high-voltage grid of Great Britain and Ireland: 467 nodes, the plant fleet of 2024, and 96 stormy hours in January 2024. It was built with PyPSA-Eur and is planned as a PyPSA example network ([PyPSA #2260](https://github.com/PyPSA/PyPSA/pull/2260)).

1. Open a terminal on the workshop JupyterHub, or any environment with PyPSA v1.4.0 and HiGHS.
2. Get the script and the network from [`configs/redispatch/`](https://github.com/pypsalabs/workshop-50hertz-202612/tree/main/configs/redispatch) and run it. It takes about two minutes.

   ```sh
   python redispatch_british_isles.py british_isles_grid.nc
   ```

3. Compare the operating cost of the three runs: the market, the nodal benchmark, and the market plus redispatch. The nodal benchmark is the cheapest dispatch that respects the grid, so a redispatch cannot be cheaper.
4. Change one constant at a time and run again: `PENALTY = 0`, another `NTC`, or `n.lines.s_max_pu = 1.0` after loading the network. Watch the volumes and the load shedding.

```{literalinclude} ../configs/redispatch/redispatch_british_isles.py
:language: python
```

## Bids

The script uses one bid for all units and a higher downward bid for renewables. A study needs bids per technology. These are the values of our own study:

| Carrier | Up (EUR/MWh) | Down (EUR/MWh) |
|---|---|---|
| Lignite | 4.41 | 2.96 |
| Hard coal | 10.46 | 3.25 |
| Gas, combined cycle | 4.79 | 4.18 |
| Gas, open cycle | 15.31 | 0.1 |
| Wind, solar, run-of-river | 0.1 | 34.6 |
| Bioenergy, waste | 0.1 | 17.3 |

The thermal values are mark-ups published by the German TSOs through ENTSO-E in 2019. The renewable values are 10 and 5 times the mean downward mark-up, after the minimum factors of Redispatch 2.0.

## Configuration

For your own model, PyPSA-Eur provides the networks. This example for v2026.11.1 builds Germany and its neighbours twice: with the NUTS2 regions of Germany as nodes, and with one node per bidding zone.

```{literalinclude} ../configs/redispatch.yaml
:language: yaml
```

```{literalinclude} ../configs/redispatch/scenarios.yaml
:language: yaml
```

Copy both files into `config/` of PyPSA-Eur, the scenarios as `config/scenarios.redispatch.yaml`, and build the networks:

```sh
snakemake -call solve_networks --configfile config/redispatch.yaml
```

Then pass `results/nodal/networks/solved_2025.nc` to the functions of the script, with your zones and trade limits. Derive the market network from the nodal one, as the script does: both then hold the same units under the same names. For one node per bidding zone abroad together with many German nodes, use a [custom bus map](custom-data.md). For the trade limits, see [clustering and the NTC problem](clustering-ntc.md) and [flow-based market coupling](flow-based.md).

To study forecast errors, run the market stage with wind and solar availability from the day-ahead forecast and the redispatch stage with the actual availability. The [forecasts page](forecasts.md) shows how to build both profiles with atlite.

## Pitfalls

- **Load shedding is a warning sign.** With a volume penalty, shedding can be cheaper than moving many plants with a weak effect on a line. Use a much higher shedding cost in the redispatch run.
- **Storage levels at the end.** If storage may end the redispatch run at any level, it supplies free energy. Fix the final level to that of the market run.
- **Prices come from the market run.** The shadow prices of the redispatch run include bids and penalties.
- **The same constraints in both runs.** A reserve or another custom constraint of the market run must also be in the redispatch run.
- **Compare changes, not levels.** Volumes depend strongly on the line limit and the penalty. Compare runs that differ in one setting.

## Resources

- PyPSA example: [Redispatch with SciGRID](https://docs.pypsa.org/latest/examples/scigrid-redispatch/)
- PyPSA user guide: [custom constraints](https://docs.pypsa.org/latest/user-guide/optimization/custom-constraints/) and [security-constrained optimisation](https://docs.pypsa.org/latest/examples/scigrid-sclopf/), which replaces the flat line limit by N-1 constraints
- Thomassen et al. (2024). [Redispatch and congestion management](https://data.europa.eu/doi/10.2760/853898). Joint Research Centre. Redispatch with PyPSA at 1024 nodes.
- Thomassen and Fuhrmanek (2025). [Locational price signals in Europe](https://data.europa.eu/doi/10.2760/7466842). Joint Research Centre. Section 3.4 introduces the volume penalty.
- Bundesnetzagentur: observed redispatch volumes and costs on [SMARD](https://www.smard.de/)
