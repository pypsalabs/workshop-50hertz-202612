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

- [Past and future developments](developments.md)
- [Snakemake, scenarios, pixi and high-performance computing](workflow.md)
- [Data layer and own data](custom-data.md)
:::

:::{div}
:class: topic-group

### Grid

- [OSM grid data](osm-grid.md)
- [Clustering and transfer capacities](clustering-ntc.md)
- [Power flow and network losses](power-flow-losses.md)
:::

:::{div}
:class: topic-group

### Market and operation

- [Market modelling](market-modelling.md)
- [Flow-based market coupling](flow-based.md)
- [Redispatch](redispatch.md)
:::

:::{div}
:class: topic-group

### Solving

- [Solver settings and numerical conditioning](solving.md)
- [Temporal aggregation](temporal-aggregation.md)
:::

:::{div}
:class: topic-group

### Weather and uncertainty

- [Several weather years](weather-years.md)
- [Weather forecasts with atlite](forecasts.md)
- [Stochastic optimisation and risk](stochastic.md)
:::

:::{div}
:class: topic-group

### Tools

- [AI for energy system modelling](ai.md)
- [Visualisation](visualisation.md)
- [PyPSA-Eur overview (backup)](pypsa-eur-overview.md)
:::

## Technical setup

**PyPSA-Eur.** The example configurations are written for PyPSA-Eur
[v2026.11.1](https://github.com/PyPSA/pypsa-eur/releases/tag/v2026.11.1).

```sh
git checkout v2026.11.1
pixi run snakemake -n --configfile path/to/config.yaml
```

The dispatch-only examples (market modelling, redispatch, power flow and losses) need a fix that was made after this release ([#2478](https://github.com/PyPSA/pypsa-eur/pull/2478)). Until the next release, run them on the `master` branch.

For configurations written for other versions, the
[migration guide](https://pypsa-eur.readthedocs.io/en/latest/migration/) lists
the settings that changed.

**PyPSA examples in the browser.** The workshop JupyterHub has PyPSA
pre-installed. We use it to run example notebooks from the
[PyPSA documentation](https://docs.pypsa.org/latest/examples/examples/).

1. Open [workshop.pypsalabs.org](https://workshop.pypsalabs.org).
2. Log in with any username and the **workshop password** shown by the presenter.
3. Open a terminal and fetch the examples. The notebooks are in `PyPSA/docs/examples/`.

   ```sh
   git clone --depth 1 https://github.com/PyPSA/PyPSA.git
   # let the notebooks run with recent pandas versions
   sed -i 's/warnings.filterwarnings(\\"error\\", category=DeprecationWarning)/pass/' PyPSA/docs/examples/*.ipynb
   ```
