# Redispatch

This page shows how to model redispatch in two stages with PyPSA: a market run per bidding zone, then a second run on the full grid. PyPSA-Eur builds the networks; the redispatch stage is a short script of your own. The method follows two studies of the Joint Research Centre: {cite:t}`thomassen2024` model redispatch with PyPSA, and {cite:t}`thomassen2025` introduce the volume penalty used here.

:::{iframe} ../redispatch.pdf
:width: 100%
:title: Redispatch slides
:::

## Try it

The example uses the high-voltage grid of Great Britain and Ireland: 467 nodes, the plant fleet of 2024, and 96 stormy hours in January 2024. It was built with PyPSA-Eur and is planned as a PyPSA example network ([PyPSA #2260](https://github.com/PyPSA/PyPSA/pull/2260)).

1. Run the script below on the workshop JupyterHub, or in any environment with PyPSA v1.4.0 and HiGHS. It downloads the network and takes about two minutes. The `# %%` lines mark cells, so it also runs step by step in a notebook.
2. Compare the operating cost of the three runs: the market, the nodal benchmark, and the market plus redispatch. The nodal benchmark is the cheapest dispatch that respects the grid, so a redispatch cannot be cheaper.
3. Change one setting at a time and run again: `PENALTY = 0`, another `NTC`, or `n.lines.s_max_pu = 1.0` after loading the network. Watch the volumes and the load shedding.

```{literalinclude} ../configs/redispatch/redispatch_british_isles.py
:language: python
```

## Configuration

For your own model, PyPSA-Eur provides the networks. This example for v2026.11.1 builds Germany and its neighbours twice: once with several nodes in Germany, and once with one node per bidding zone. The nodal network uses the NUTS2 regions of Germany as nodes only to keep the example fast; for a study, use a much higher grid resolution, for example `clustering: cluster_network: n_clusters` with a focus on Germany.

```{literalinclude} ../configs/redispatch.yaml
:language: yaml
```

```{literalinclude} ../configs/redispatch/scenarios.yaml
:language: yaml
```

Copy both files into `config/` of PyPSA-Eur, the scenarios as `config/scenarios.redispatch.yaml`, and build the networks:

```sh
pixi run snakemake -call solve_networks --configfile config/redispatch.yaml
```

Then load `results/nodal/networks/solved_2025.nc` in the script in place of the example network, with your zones and trade limits. Derive the market network from the nodal one, as the script does: both then hold the same units under the same names. For one node per bidding zone abroad together with many German nodes, use a [custom bus map](clustering-ntc.md). For the trade limits, see [flow-based market coupling](flow-based.md).

## Resources

- PyPSA example: [Redispatch with SciGRID](https://docs.pypsa.org/latest/examples/scigrid-redispatch/)
- PyPSA user guide: [custom constraints](https://docs.pypsa.org/latest/user-guide/optimization/custom-constraints/) and [security-constrained optimisation](https://docs.pypsa.org/latest/examples/scigrid-sclopf/), which replaces the flat line limit by N-1 constraints
- Bundesnetzagentur: observed redispatch volumes and costs on [SMARD](https://www.smard.de/)
