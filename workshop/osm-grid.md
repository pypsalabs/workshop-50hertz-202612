# The grid model from OpenStreetMap

:::{div}
:class: block-meta
**Question:** How good is the grid model in PyPSA-Eur, and how can I change it or bring my own?<br>
**Status:** The OSM-based grid (prebuilt version 0.8) is the default in PyPSA-Eur v2026.11.1. Voltage levels below 220 kV are experimental. The JAO static grid model ([#2471](https://github.com/PyPSA/pypsa-eur/pull/2471)) and TYNDP 2026 projects ([#2469](https://github.com/PyPSA/pypsa-eur/pull/2469)) are open pull requests.
:::

:::{iframe} ../osm-grid.pdf
:width: 100%
:title: OSM grid slides
:::

## Configuration

```{literalinclude} ../configs/osm-grid.yaml
:language: yaml
```

The prebuilt dataset has five tables: `buses.csv`, `lines.csv`, `links.csv`, `converters.csv` and `transformers.csv`. All versions are listed in `data/versions.csv`.

| `data: osm: source` | What happens | Use |
|---|---|---|
| `archive` | Download the prebuilt tables from data.pypsa.org | Default, reproducible |
| `primary` | Download the same tables from Zenodo | If the archive is not reachable |
| `build` | Query OpenStreetMap and build the tables now | Lower voltage levels, newest map edits |

For voltage levels down to 63 kV, start from the example in the PyPSA-Eur repository:

```sh
pixi run snakemake -call --configfile config/examples/config.distribution-grid-experimental.yaml
```

It sets `voltages: [63., 66., 90., 110., ...]` together with `data: osm: {source: build, version: unknown}`.

## Try it

1. Build the base network of Germany. No solver is needed.

   ```sh
   pixi run snakemake -call resources/osm-grid/networks/base.nc --configfile config/osm-grid.yaml
   ```

2. Look at it on an interactive map.

   ```python
   import pypsa

   n = pypsa.Network("resources/osm-grid/networks/base.nc")
   n.lines.groupby("v_nom").length.sum()  # route km per voltage level
   n.explore()
   ```

3. Pick one line that you know well. Compare `length`, `num_parallel`, `r`, `x` and `s_nom` in `n.lines` with your own data.
4. Change `version` to `"0.6"`, set a new `run: name` and build again. Compare the line lengths of step 2.
5. Open the prebuilt tables in `data/osm/archive/0.8/`. This is the format a custom grid dataset must have.

## How good is it?

:::{figure} figures/osm-grid-lengths.png
:alt: Bar charts of route length and circuit length per country for the ENTSO-E inventory, the OSM-based grid and the ENTSO-E map.

Route and circuit lengths per country (220 kV to 750 kV): ENTSO-E inventory of 2023, OSM-based grid and the grid from the ENTSO-E map. Source: Xiong et al. (2025), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
:::

Across countries, the correlation with the ENTSO-E inventory is 0.964 for route lengths and 0.998 for circuit lengths. For the grid traced from the ENTSO-E map, the values are 0.950 and 0.986.

:::{figure} figures/osm-grid-50hertz-map.png
:alt: Five maps of the 50Hertz area: the static grid model, and OSM and ENTSO-E map lines as simplified and original line strings.

The 50Hertz static grid model (a) against the OSM-based grid (b, d) and the ENTSO-E map (c, e). Dashed grey lines show the static grid model. Source: Xiong et al. (2025), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
:::

:::{figure} figures/osm-grid-50hertz-impedance.png
:alt: Scatter plots of line resistance and reactance, OSM-based grid against the 50Hertz static grid model, per circuit and as equivalent values.
:width: 70%

Resistance and reactance of AC lines: OSM-based grid with standard line types against the 50Hertz static grid model. Source: Xiong et al. (2025), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
:::

The comparison maps 4475 km of 5126 km route length. For 79% of the mapped lines, standard line types give a resistance and reactance close to the official data. The main deviations are a different number of parallel circuits and a different line type, for example a newer 380 kV conductor.

## Pitfalls

- **Electrical parameters are estimates.** OpenStreetMap has routes, voltages and circuits. Resistance, reactance and rating come from standard line types.
- **`latest` moves.** Pin `version` if results must be repeatable.
- **`source: build` is slow and changes daily.** It also needs a user agent for the Overpass API, see `overpass_api` in the example configuration.
- **Lower voltage levels are experimental.** Data quality at 110 kV varies by region, and the network becomes much larger.
- **`to_380: false` and clustering do not mix well.** Clustering merges buses of different voltage levels. Use it with `n_clusters: all`.
- **Planned lines change the grid of today.** For a model of a past year, set `transmission_projects: enable: false`.

## Bringing your own grid data

PyPSA-Eur has no option for custom line tables. Two routes work today:

- **A custom dataset in the OSM table format.** Write your grid as the five tables above, register it as a new version of the `osm` dataset in your own version file and select it with `data: osm: version`. The mechanism is on the [custom data page](custom-data.md). This route is a sketch: it follows the data layer, but we have not tested it with a TSO dataset.
- **Corrections after the base network.** Keep the OSM topology and overwrite parameters of known lines, such as `s_nom`, `r` and `x`. The JAO pull request does this for the Core region: it matches published lines to OSM lines and takes over impedances and ratings.

For studies outside the workflow, you can also build the network directly in PyPSA with `n.add("Line", ...)`.

## Resources

- Xiong, B., Fioriti, D., Neumann, F., Riepin, I., & Brown, T. (2025). [Modelling the high-voltage grid using open data for Europe and beyond](https://doi.org/10.1038/s41597-025-04550-7). Scientific Data, 12, 277.
- [PyPSA-Eur documentation: base network](https://pypsa-eur.readthedocs.io/en/latest/data-base-network/) with an interactive map of the prebuilt grid
- [PyPSA-Eur configuration: `electricity`](https://pypsa-eur.readthedocs.io/en/latest/configuration/#electricity_cf), [`data`](https://pypsa-eur.readthedocs.io/en/latest/configuration/#data_cf) and [`transmission_projects`](https://pypsa-eur.readthedocs.io/en/latest/configuration/#transmission_projects_cf)
- [PyPSA-Eur #1740](https://github.com/PyPSA/pypsa-eur/pull/1740): voltage levels from 63 kV
- [PyPSA-Eur #2471](https://github.com/PyPSA/pypsa-eur/pull/2471): line parameters from the JAO Core static grid model (open)
- [PyPSA-Eur #2469](https://github.com/PyPSA/pypsa-eur/pull/2469): transmission projects from the TYNDP 2026 (open)
