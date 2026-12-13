# The grid model from OpenStreetMap

This page shows how PyPSA-Eur v2026.11.1 selects its grid dataset, which settings change voltage levels and planned lines, and how to bring your own grid data.

:::{iframe} ../osm-grid.pdf
:width: 100%
:title: OSM grid slides
:::

## Configuration

```{literalinclude} ../configs/osm-grid.yaml
:language: yaml
```

The prebuilt dataset has five tables: `buses.csv`, `lines.csv`, `links.csv`, `converters.csv` and `transformers.csv`. All versions are listed in `data/versions.csv`.

| `data: osm: source` | What happens |
|---|---|
| `archive` | Download the prebuilt tables from data.pypsa.org (default) |
| `primary` | Download the same tables from Zenodo |
| `build` | Query OpenStreetMap and build the tables now, with `version: unknown` |

Further settings, shown with their defaults:

```yaml
electricity:
  voltages: [220., 300., 330., 380., 400., 500., 750.]

clustering:
  simplify_network:
    to_380: true   # false keeps voltage levels and transformers

transmission_projects:
  enable: true     # planned lines from the TYNDP and the German grid plan
  status: [under_construction, in_permitting, confirmed]
```

- **Lower voltage levels** down to 63 kV are experimental and need `source: build`. Start from `config/examples/config.distribution-grid-experimental.yaml` in the PyPSA-Eur repository.
- **`to_380: false`** is meant for unclustered networks (`n_clusters: all`).
- **For a model of a past year**, set `transmission_projects: enable: false`.
- **Coming:** line parameters from the JAO static grid model ([#2471](https://github.com/PyPSA/pypsa-eur/pull/2471)) and projects of the TYNDP 2026 ([#2469](https://github.com/PyPSA/pypsa-eur/pull/2469)) are open pull requests.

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

3. Pick one line that you know well. Compare `length`, `num_parallel`, `r`, `x` and `s_nom` in `n.lines` with your own data. OpenStreetMap has routes, voltages and circuits; the electrical parameters come from standard line types.
4. Open the prebuilt tables in `data/osm/archive/0.8/`. This is the format a custom grid dataset must have.

## Own grid data

PyPSA-Eur has no setting for custom line tables. You can write your grid as the five tables above, register it as a new version of the `osm` dataset in your own version file and select it with `data: osm: version`; the [custom data page](custom-data.md) shows the mechanism. We have not tested this route with a TSO dataset. The lighter alternative is to keep the OSM topology and overwrite `s_nom`, `r` and `x` of known lines, as the JAO pull request does.

## Comparison with official data

:::{figure} figures/osm-grid-lengths.png
:alt: Bar charts of route length and circuit length per country for the ENTSO-E inventory, the OSM-based grid and the ENTSO-E map.

Route and circuit lengths per country (220 kV to 750 kV): ENTSO-E inventory of 2023, OSM-based grid and the grid from the ENTSO-E map. Source: Xiong et al. (2025), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
:::

:::{figure} figures/osm-grid-50hertz-map.png
:alt: Five maps of the 50Hertz area: the static grid model, and OSM and ENTSO-E map lines as simplified and original line strings.

The 50Hertz static grid model (a) against the OSM-based grid (b, d) and the ENTSO-E map (c, e). Dashed grey lines show the static grid model. Source: Xiong et al. (2025), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
:::

:::{figure} figures/osm-grid-50hertz-impedance.png
:alt: Scatter plots of line resistance and reactance, OSM-based grid against the 50Hertz static grid model, per circuit and as equivalent values.
:width: 70%

Resistance and reactance of AC lines: OSM-based grid with standard line types against the 50Hertz static grid model. Source: Xiong et al. (2025), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
:::

## Resources

- Xiong, B., Fioriti, D., Neumann, F., Riepin, I., & Brown, T. (2025). [Modelling the high-voltage grid using open data for Europe and beyond](https://doi.org/10.1038/s41597-025-04550-7). Scientific Data, 12, 277.
- [PyPSA-Eur documentation: base network](https://pypsa-eur.readthedocs.io/en/latest/data-base-network/) with an interactive map of the prebuilt grid
- [PyPSA-Eur configuration: `electricity`](https://pypsa-eur.readthedocs.io/en/latest/configuration/#electricity_cf), [`data`](https://pypsa-eur.readthedocs.io/en/latest/configuration/#data_cf) and [`transmission_projects`](https://pypsa-eur.readthedocs.io/en/latest/configuration/#transmission_projects_cf)
- [PyPSA-Eur #1740](https://github.com/PyPSA/pypsa-eur/pull/1740): voltage levels from 63 kV
