# Visualisation

This page lists the plots that PyPSA-Eur and PyPSA make out of the box, shows how to reach the underlying tables for your own plotting library, and previews Sankey diagrams from a draft pull request in PyPSA.

:::{iframe} ../visualisation.pdf
:width: 100%
:title: Visualisation slides
:::

## Built-in plots

PyPSA-Eur writes its plots to `results/<run>/`. Their style is set in the `plotting:` section of the configuration; the defaults are in `config/plotting.default.yaml`.

```sh
snakemake -call plot_balance_maps_interactive   # maps/interactive/balance_map_<carrier>_<horizon>.html
snakemake -call plot_power_networks             # maps/static/power_network_<horizon>.pdf
```

PyPSA plots a solved network in one line:

```python
import pypsa

n = pypsa.Network("results/<run>/networks/solved_<horizon>.nc")

n.statistics.energy_balance.plot.area()    # static
n.statistics.energy_balance.iplot.area()   # interactive
n.plot.map()
n.explore()
```

## Your own plotting library

All results are available as tables: `n.statistics` returns pandas objects, and the workflow writes summary tables to `results/<run>/csvs/`. Any plotting library can start from there.

```python
balance = n.statistics.energy_balance(bus_carrier="AC", groupby_time=False)
by_carrier = balance.groupby("carrier").sum().T    # snapshots x carriers

mylib.area_chart(by_carrier)    # placeholder for your library
```

## Sankey diagrams (preview)

The draft pull request [PyPSA #2155](https://github.com/PyPSA/PyPSA/pull/2155) adds `n.statistics.sankey()`. It returns an interactive Plotly figure of the energy balance over all snapshots. The name and the arguments may still change.

The previews use the sector-coupled example network `pypsa.examples.carbon_management()`. To make them yourself, run [`sankey_preview.py`](https://github.com/pypsalabs/workshop-50hertz-202612/blob/main/configs/visualisation/sankey_preview.py):

```sh
uv run --with "pypsa @ git+https://github.com/PyPSA/PyPSA@sankey" \
    python configs/visualisation/sankey_preview.py output/
```

```python
n = pypsa.examples.carbon_management()

co2 = ["co2", "co2 stored", "co2 sequestered", "process emissions"]
electricity = ["AC", "low voltage", "battery", "home battery", "Li ion"]
energy = list(n.carriers.index.intersection(n.buses.carrier).difference(co2))
merge = dict.fromkeys(electricity, "electricity") | {"water tanks": "heat"}
```

**Flows between bus carriers.** `merge` joins the electricity buses into one hub. `collapse=True` hides the technologies between the hubs.

```python
n.statistics.sankey(bus_carrier=energy, merge=merge, collapse=True, scale=1e-6, unit="TWh")
```

:::{iframe} ../sankey-energy-hubs.html
:width: 100%
:title: Sankey diagram of energy flows between bus carriers in TWh
:::

**One sector.** `bus_carrier` selects the hubs, here electricity with its sources and uses.

```python
n.statistics.sankey(bus_carrier=electricity, merge=merge, scale=1e-6, unit="TWh")
```

:::{iframe} ../sankey-electricity.html
:width: 100%
:title: Sankey diagram of the supply and use of electricity in TWh
:::

**Another quantity.** Carbon dioxide has its own unit and its own diagram. `split` shows the atmosphere as one node that supplies and one that receives.

```python
n.statistics.sankey(bus_carrier=co2, split=["co2"], losses="carbon in fuels", scale=1e-6, unit="Mt")
```

:::{iframe} ../sankey-co2.html
:width: 100%
:title: Sankey diagram of carbon dioxide flows in Mt
:::

## Resources

- PyPSA-Eur: [Plotting and summaries](https://pypsa-eur.readthedocs.io/en/latest/rules/plotting/)
- PyPSA: [Statistics](https://docs.pypsa.org/latest/user-guide/statistics/), [Charts](https://docs.pypsa.org/latest/user-guide/plotting/charts/), [Interactive maps](https://docs.pypsa.org/latest/user-guide/plotting/explore/), [Static maps](https://docs.pypsa.org/latest/user-guide/plotting/static-map/)
- PyPSA: [Network collection](https://docs.pypsa.org/latest/user-guide/collection/) to compare several solved networks in one plot
- Example network of the Sankey preview: [Biomass, synthetic fuels and carbon management](https://docs.pypsa.org/latest/examples/biomass-synthetic-fuels-carbon-management/)
