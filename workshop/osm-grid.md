# The grid model from OpenStreetMap

This page shows how PyPSA-Eur v2026.11.1 selects its grid dataset, which settings change voltage levels and planned lines, and how to bring your own grid data. The dataset and its validation are described by {cite:t}`xiong2025`.

:::{iframe} ../osm-grid.pdf
:width: 100%
:title: OSM grid slides
:::

## Configuration

```{literalinclude} ../configs/osm-grid.yaml
:language: yaml
```

The prebuilt dataset has five tables: `buses.csv`, `lines.csv`, `links.csv`, `converters.csv` and `transformers.csv`. All versions are listed in `data/versions.csv`.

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

3. Open the prebuilt tables in `data/osm/archive/0.8/`. This is the format a custom grid dataset must have.

## Own grid data

PyPSA-Eur has no setting for custom line tables. One route is to provide your grid in the format of the five prebuilt tables as an own version of the `osm` dataset; the [custom data page](custom-data.md) shows the mechanism. A lighter route keeps the OSM topology and overwrites `s_nom`, `r` and `x` of known lines in an own script, as the JAO pull request does.

## Resources

- [PyPSA-Eur documentation: base network](https://pypsa-eur.readthedocs.io/en/latest/data-base-network/) with an interactive map of the prebuilt grid
- [PyPSA-Eur configuration: `electricity`](https://pypsa-eur.readthedocs.io/en/latest/configuration/#electricity_cf), [`data`](https://pypsa-eur.readthedocs.io/en/latest/configuration/#data_cf) and [`transmission_projects`](https://pypsa-eur.readthedocs.io/en/latest/configuration/#transmission_projects_cf)
- Pull requests: [voltage levels from 63 kV #1740](https://github.com/PyPSA/pypsa-eur/pull/1740), [JAO static grid model #2471](https://github.com/PyPSA/pypsa-eur/pull/2471) (open), [TYNDP 2026 projects #2469](https://github.com/PyPSA/pypsa-eur/pull/2469) (open)
