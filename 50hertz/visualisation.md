# Visualisation

:::{div}
:class: block-meta
**Question:** We have our own visualisation library. Is it sensible to wrap the PyPSA-Eur plots with it?<br>
**Status:** Built-in plots: PyPSA-Eur v2026.11.1 and PyPSA v1.4. Sankey diagrams: draft pull request in PyPSA.
:::

:::{iframe} ../visualisation.pdf
:width: 100%
:title: Visualisation slides
:::

## Short answer

Build on the tables, not on the plotting scripts.

| Option | What you build on | Upkeep |
|---|---|---|
| O1 Use the built-in plots | `plotting:` config, `tech_colors`, `nice_names` | None |
| O2 Adapter on the tables | `n.statistics` output, `csvs/*.csv`, the solved network file | Low: the interface is documented and tested |
| O3 Wrap the plot scripts | `scripts/plot_*.py` and their Snakemake inputs | High: scripts and their arguments change between releases |

O2 and O1 can be combined: keep the built-in plots for quick checks and use your library for reports.

## Configuration

PyPSA-Eur plots are styled in the `plotting:` section. The defaults are in `config/plotting.default.yaml`.

```yaml
plotting:
  balance_map:              # static maps per carrier
  balance_map_interactive:  # HTML maps per carrier
  balance_timeseries:
  heatmap_timeseries:
  interactive_bus_balance:
    bus_name_pattern: "DE*" # glob pattern; the default plots no bus
  nice_names:
  tech_colors:              # hex colours only
```

## Try it

Outputs that the workflow writes to `results/<run>/`:

```sh
snakemake -call plot_balance_maps_interactive   # maps/interactive/balance_map_<carrier>_<horizon>.html
snakemake -call plot_power_networks             # maps/static/power_network_<horizon>.pdf
```

One-line plots in PyPSA:

```python
import pypsa

n = pypsa.Network("results/<run>/networks/solved_<horizon>.nc")

n.statistics.energy_balance.plot.area()    # static
n.statistics.energy_balance.iplot.area()   # interactive
n.plot.map()
n.explore()
```

A thin adapter to your own library takes a table and returns a figure:

```python
balance = n.statistics.energy_balance(bus_carrier="AC", groupby_time=False)
by_carrier = balance.groupby("carrier").sum().T    # snapshots x carriers

mylib.area_chart(by_carrier)    # placeholder for your library
```

## Pitfalls

- **Sankey diagrams are not released.** The draft pull request [PyPSA #2155](https://github.com/PyPSA/PyPSA/pull/2155) proposes `n.statistics.sankey()`, a Plotly Sankey diagram of the energy balance. The place in the interface is still open (`n.statistics.sankey()` or `n.plot.sankey()`).
- **Network and time series plots are skipped for perfect foresight runs.**
- **`tech_colors` accepts hex colours only.**
- **Plot scripts are not an interface.** They read Snakemake inputs and config keys that change with the workflow.

## Resources

- PyPSA-Eur: [Plotting and summaries](https://pypsa-eur.readthedocs.io/en/latest/rules/plotting/)
- PyPSA: [Statistics](https://docs.pypsa.org/latest/user-guide/statistics/), [Charts](https://docs.pypsa.org/latest/user-guide/plotting/charts/), [Interactive maps](https://docs.pypsa.org/latest/user-guide/plotting/explore/), [Static maps](https://docs.pypsa.org/latest/user-guide/plotting/static-map/)
- PyPSA: [Network collection](https://docs.pypsa.org/latest/user-guide/collection/) to compare several solved networks in one plot
- Example with carbon flows, a candidate for a Sankey preview: [Biomass, synthetic fuels and carbon management](https://docs.pypsa.org/latest/examples/biomass-synthetic-fuels-carbon-management/)
