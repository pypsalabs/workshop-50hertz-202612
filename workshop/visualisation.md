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

## Sankey diagrams (preview)

The draft pull request [PyPSA #2155](https://github.com/PyPSA/PyPSA/pull/2155) adds `n.statistics.sankey()`. It draws the energy balance over all snapshots as an interactive Plotly diagram. Bus carriers are hubs. Generators and loads are sources and sinks. Links are technologies between hubs.

:::{warning}
This is a draft. The name and place of the function are still open (`n.statistics.sankey()` or `n.plot.sankey()`), and the arguments may change. The figures below were made with the branch `sankey` on 13 December 2026.
:::

All four figures use the example network `pypsa.examples.carbon_management()`, a sector-coupled model of Europe. The script is [`configs/visualisation/sankey_preview.py`](https://github.com/pypsalabs/workshop-50hertz-202612/blob/main/configs/visualisation/sankey_preview.py). Run it without installing anything:

```sh
uv run --with "pypsa @ git+https://github.com/PyPSA/PyPSA@sankey" --with kaleido \
    python configs/visualisation/sankey_preview.py figures/
```

The static export needs a Chrome or Chromium browser. Without one, use `fig.write_html("sankey.html")`.

```python
import pypsa

n = pypsa.examples.carbon_management()

co2 = ["co2", "co2 stored", "co2 sequestered", "process emissions"]
electricity = ["AC", "low voltage", "battery", "home battery", "Li ion"]
energy = list(n.carriers.index.intersection(n.buses.carrier).difference(co2))
merge = dict.fromkeys(electricity, "electricity") | {"water tanks": "heat"}
```

**Style 1: flows between bus carriers only.** `collapse=True` replaces every technology by a direct flow. `merge` joins the electricity buses into one hub.

```python
n.statistics.sankey(bus_carrier=energy, merge=merge, collapse=True, scale=1e-6, unit="TWh")
```

:::{figure} figures/visualisation-sankey-energy-hubs.png
:alt: Sankey diagram of energy flows in TWh. Wind, solar and other sources feed an electricity hub. From there, flows go to hydrogen, heat, synthetic fuels and final demands.

Energy flows between bus carriers, without technologies.
:::

**Style 2: with technologies.** Without `collapse`, electrolysis, heat pumps and fuel synthesis appear as nodes. `threshold` groups small flows into "other".

```python
n.statistics.sankey(bus_carrier=energy, merge=merge, threshold=0.03, scale=1e-6, unit="TWh")
```

:::{figure} figures/visualisation-sankey-energy-technologies.png
:alt: Sankey diagram of energy flows in TWh with technology nodes such as electrolysis, heat pumps, Fischer-Tropsch and methanolisation between the hubs.

The same flows with the technologies between the hubs. Dense diagrams read better in the interactive version.
:::

**Style 3: one sector.** `bus_carrier` selects the hubs. Here only electricity: what supplies it and what uses it.

```python
n.statistics.sankey(bus_carrier=electricity, merge=merge, scale=1e-6, unit="TWh")
```

:::{figure} figures/visualisation-sankey-electricity.png
:alt: Sankey diagram with one electricity hub. Solar, onshore wind and offshore wind are the largest sources. Electrolysis, industry and household demand are the largest uses.

Supply and use of electricity.
:::

**Style 4: another quantity.** Carbon dioxide has its own unit, so it gets its own diagram. `split` shows the atmosphere as one node that supplies and one that receives.

```python
n.statistics.sankey(bus_carrier=co2, split=["co2"], losses="carbon in fuels", scale=1e-6, unit="Mt")
```

:::{figure} figures/visualisation-sankey-co2.png
:alt: Sankey diagram of carbon dioxide flows in Mt. Emissions and captured carbon dioxide flow through a storage hub to fuel synthesis, sequestration and the atmosphere.

Carbon dioxide flows: emitted, captured, used and stored.
:::

The function returns a Plotly figure, so you can restyle it: `fig.update_traces(node_pad=20)`, `fig.update_layout(width=1000, font_size=12)`. Colours come from `n.carriers.color`.

## Pitfalls

- **Sankey diagrams are not released.** They are a draft pull request, and the interface may change. See the preview above.
- **Network and time series plots are skipped for perfect foresight runs.**
- **`tech_colors` accepts hex colours only.**
- **Plot scripts are not an interface.** They read Snakemake inputs and config keys that change with the workflow.

## Resources

- PyPSA-Eur: [Plotting and summaries](https://pypsa-eur.readthedocs.io/en/latest/rules/plotting/)
- PyPSA: [Statistics](https://docs.pypsa.org/latest/user-guide/statistics/), [Charts](https://docs.pypsa.org/latest/user-guide/plotting/charts/), [Interactive maps](https://docs.pypsa.org/latest/user-guide/plotting/explore/), [Static maps](https://docs.pypsa.org/latest/user-guide/plotting/static-map/)
- PyPSA: [Network collection](https://docs.pypsa.org/latest/user-guide/collection/) to compare several solved networks in one plot
- Example network of the Sankey preview: [Biomass, synthetic fuels and carbon management](https://docs.pypsa.org/latest/examples/biomass-synthetic-fuels-carbon-management/)
