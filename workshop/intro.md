# PyPSA-Eur Workshop 50Hertz

**14 December 2026**<br>
*In-house workshop for [50Hertz](https://www.50hertz.com/), delivered by [PyPSA Labs](https://pypsalabs.org/).*<br>
**Instructor:** [Fabian Neumann](https://pypsalabs.org/team)

:::{figure} figures/pypsa-eur-base.png
:alt: Map of Europe with the high-voltage grid coloured by voltage level and the power plants as circles sized by capacity and coloured by technology.

High-voltage grid and power plant fleet of the unclustered PyPSA-Eur model, as of 1 January 2026. Source: [PyPSA-Eur](https://github.com/PyPSA/pypsa-eur), CC BY 4.0.
:::

Each topic has its own page with a short slide deck, an example configuration, and steps to try. The example configurations are in the
[`configs/`](https://github.com/pypsalabs/workshop-50hertz-202612/tree/main/configs)
folder of the workshop repository.

## Topics

:::{div}
:class: topic-group

### Workflow and data

- [Past and future developments](developments.md): what changed in PyPSA and PyPSA-Eur, and what comes next.
- [Snakemake, scenarios, pixi and SLURM](workflow.md): run many scenarios reproducibly, on a laptop or a cluster.
- [Data layer and own data](custom-data.md): versioned inputs, own mirrors, own power plants and regions.
:::

:::{div}
:class: topic-group

### Grid

- [OSM grid data](osm-grid.md): quality of the grid model, voltage levels, coming data sources.
- [Clustering and transfer capacities](clustering-ntc.md): many nodes in Germany, one per zone abroad, and why aggregated capacities exceed NTCs.
- [Power flow and network losses](power-flow-losses.md): loss approximations and suitable settings.
:::

:::{div}
:class: topic-group

### Market and operation

- [Market modelling](market-modelling.md): the settings that make dispatch at bidding-zone level realistic.
- [Flow-based market coupling](flow-based.md): flow-based domains in PyPSA, and where to get them.
- [Redispatch](redispatch.md): a market run followed by congestion management on the grid.
:::

:::{div}
:class: topic-group

### Solving

- [Solver settings and numerical conditioning](solving.md): HiGHS options, scaling, and an outlook on GPU solvers.
- [Temporal aggregation](temporal-aggregation.md): fewer time steps for faster models.
:::

:::{div}
:class: topic-group

### Weather and uncertainty

- [Several weather years](weather-years.md): one model per year, one model across years, or scenarios.
- [Weather forecasts with atlite](forecasts.md): forecast data for wind and solar time series.
- [Stochastic optimisation and risk](stochastic.md): one plan across scenarios, with risk aversion.
:::

:::{div}
:class: topic-group

### Tools

- [AI for energy system modelling](ai.md): how an AI coding agent supports modelling work.
- [Visualisation](visualisation.md): built-in plots, and how to connect your own plotting library.
- [PyPSA-Eur overview (backup)](pypsa-eur-overview.md): the general introduction to the workflow.
:::

## Technical setup

**PyPSA-Eur.** The example configurations are written for PyPSA-Eur
[v2026.11.1](https://github.com/PyPSA/pypsa-eur/releases/tag/v2026.11.1). The option `-n` is a dry run: Snakemake lists the steps and runs nothing.

```sh
git checkout v2026.11.1
pixi install --locked
pixi run snakemake -n --configfile path/to/config.yaml
```

For configurations written for other versions, the
[migration guide](https://pypsa-eur.readthedocs.io/en/latest/migration/) lists
the settings that changed.

**PyPSA examples in the browser.** The workshop JupyterHub has PyPSA
pre-installed. We use it to run example notebooks from the
[PyPSA documentation](https://docs.pypsa.org/latest/examples/examples/).

1. Open [workshop.pypsalabs.org](https://workshop.pypsalabs.org).
2. Log in with any username and the **workshop password** shown by the presenter.
3. Open a terminal and fetch the examples. The notebooks are in `PyPSA/docs/examples/`. Their first cell turns deprecation warnings into errors, which stops most of them with recent pandas versions; the second command switches this off.

   ```sh
   git clone --depth 1 https://github.com/PyPSA/PyPSA.git
   sed -i 's/warnings.filterwarnings(\\"error\\", category=DeprecationWarning)/pass/' PyPSA/docs/examples/*.ipynb
   ```
