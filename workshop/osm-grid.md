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

Further settings:

- **`electricity: voltages`** lists the voltage levels to keep. Levels down to 63 kV are experimental and need `source: build`; start from `config/examples/config.distribution-grid-experimental.yaml` in the PyPSA-Eur repository.
- **`clustering: simplify_network: to_380: false`** is meant for unclustered networks (`n_clusters: all`).
- **`transmission_projects: enable: false`** suits a model of a past year.
- Open pull requests: [JAO static grid model](https://github.com/PyPSA/pypsa-eur/pull/2471) and [TYNDP 2026 projects](https://github.com/PyPSA/pypsa-eur/pull/2469).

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

PyPSA-Eur has no setting for custom line tables. One route is to provide your grid in the format of the five prebuilt tables as an own version of the `osm` dataset; the [custom data page](custom-data.md) shows the mechanism. A lighter route keeps the OSM topology and overwrites `s_nom`, `r` and `x` of known lines in an own script, as the JAO pull request does.

## Resources

- Xiong, B., Fioriti, D., Neumann, F., Riepin, I., & Brown, T. (2025). [Modelling the high-voltage grid using open data for Europe and beyond](https://doi.org/10.1038/s41597-025-04550-7). Scientific Data, 12, 277.
- [PyPSA-Eur documentation: base network](https://pypsa-eur.readthedocs.io/en/latest/data-base-network/) with an interactive map of the prebuilt grid
- [PyPSA-Eur configuration: `electricity`](https://pypsa-eur.readthedocs.io/en/latest/configuration/#electricity_cf), [`data`](https://pypsa-eur.readthedocs.io/en/latest/configuration/#data_cf) and [`transmission_projects`](https://pypsa-eur.readthedocs.io/en/latest/configuration/#transmission_projects_cf)
- [PyPSA-Eur #1740](https://github.com/PyPSA/pypsa-eur/pull/1740): voltage levels from 63 kV
