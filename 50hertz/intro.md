# PyPSA-Eur Workshop 50Hertz

**14 December 2026**<br>
*In-house workshop for [50Hertz](https://www.50hertz.com/), delivered by [PyPSA Labs](https://pypsalabs.org/).*

This one-day workshop is for a team that already runs
[PyPSA-Eur](https://pypsa-eur.readthedocs.io/). It has no fixed schedule. The
topics below are independent blocks, and the group chooses which ones to cover
and in what order.

## How a block works

Each block has its own page with the same four parts:

1. **Slides:** a mini deck that explains the idea with a few diagrams.
2. **Configuration:** a working example for PyPSA-Eur v2026.11.1 that you can copy.
3. **Try it:** short steps to run on your own machine, sized for HiGHS.
4. **Pitfalls and resources:** what goes wrong in practice, and where to read more.

The example configurations are in the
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

**PyPSA-Eur on your own machines.** The examples use PyPSA-Eur
[v2026.11.1](https://github.com/PyPSA/pypsa-eur/releases/tag/v2026.11.1). To
try a configuration, check out this version and install the locked environment:

```sh
git fetch --tags
git switch --detach v2026.11.1
pixi install --locked
pixi run snakemake -n --configfile path/to/config.yaml
```

The option `-n` is a dry run: Snakemake lists the steps and runs nothing. If
your own work is on an older version, the
[migration guide](https://pypsa-eur.readthedocs.io/en/latest/migration/) lists
the settings that changed.

**PyPSA examples in the browser.** The workshop JupyterHub has PyPSA
pre-installed. We use it to run example notebooks from the
[PyPSA documentation](https://docs.pypsa.org/latest/examples/).

1. Open [workshop.pypsalabs.org](https://workshop.pypsalabs.org).
2. Log in with any username and the **workshop password** shown by the presenter.
3. Open a terminal and fetch the examples: `git clone --depth 1 https://github.com/PyPSA/PyPSA.git`. The notebooks are in `PyPSA/docs/examples/`.

## Your feedback shapes PyPSA

The [PyPSA User Survey 2026](https://pypsa.org/survey) helps to decide what is
built next. It takes 10 to 15 minutes and is open until 20 December 2026.

## Instructor

[Fabian Neumann](https://pypsalabs.org/team), [PyPSA Labs](https://pypsalabs.org/).
