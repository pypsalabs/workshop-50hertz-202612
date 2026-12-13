# Data layer and your own data

This page shows where PyPSA-Eur keeps its input data, and how to bring in your own mirror, power plants, regions or grid data. The examples are for PyPSA-Eur v2026.11.1.

:::{iframe} ../custom-data.pdf
:width: 100%
:title: Data layer and own data slides
:::

## Configuration

The principle for all own data: **provide the same format as the PyPSA-Eur input and point the config to it.**

```{literalinclude} ../configs/custom-data.yaml
:language: yaml
```

### Own mirror or own dataset version

Your own rows go into a second version file. They select a dataset by `dataset`, `version` and `source`. A row with the same key as upstream replaces its download address; a row with a new version adds your own files, which you select with `data: <dataset>: version:`.

```{literalinclude} ../configs/custom-data/my_versions.csv
:language: text
```

### Own power plants

The custom table has the columns of [powerplantmatching](https://github.com/PyPSA/powerplantmatching). This script builds one for Germany from the Marktstammdatenregister, for which powerplantmatching has a parser.

```{literalinclude} ../configs/custom-data/build_custom_powerplants.py
:language: python
```

### Own regions or grid

| What | Setting | File that you provide |
|---|---|---|
| Buses assigned to own regions | `clustering: mode: custom_busmap` | `data/busmaps/simplified_<n_clusters>_<base_network>.csv` |
| Own region shapes, for example control areas | `clustering: mode: custom_busshapes` | `data/busshapes/simplified_<n_clusters>_<base_network>.geojson` |
| Own grid data | `data: osm: version: <own version>` | tables in the format of the [prebuilt grid](osm-grid.md) |
| Own cost assumptions | `costs: custom_cost_fn` | CSV files in the format of `data/custom_costs.csv` |

A custom busmap is a CSV file with the bus names of the simplified network in the first column and the region name in the second.

## Try it

These steps need the base config from the [workflow page](workflow.md).

1. Build the custom power plant table. The first call downloads about 2 GB.

   ```sh
   pixi run python build_custom_powerplants.py data/powerplants_mastr.csv
   ```

2. Copy `my_versions.csv` to `data/my_versions.csv`. Replace `data.example.org` with your own server, or delete the rows that you do not need.

3. Do a dry run with both config files.

   ```sh
   pixi run snakemake -n --configfile config/config.workshop.yaml config/custom-data.yaml
   ```

4. Build the power plant table of one scenario and look at it.

   ```sh
   pixi run snakemake -c1 resources/workshop/reference/powerplants.csv \
       --configfile config/config.workshop.yaml config/custom-data.yaml
   ```

   ```python
   import pandas as pd

   ppl = pd.read_csv("resources/workshop/reference/powerplants.csv", index_col=0)
   ppl.query("Country == 'DE'").groupby("Fueltype").Capacity.sum().div(1e3)  # GW
   ```

## Pitfalls

- **`powerplants_filter` is not applied to custom rows.** Remove retired and planned plants yourself. Country codes in both settings are ISO2: `'DE'`, not `'Germany'`.
- **Duplicates.** Custom rows are added to the matched table. Remove the same plants there with `powerplants_filter`, or the capacity counts twice.
- **Names must match.** Fuel types and technologies need the powerplantmatching names, for example `CCGT` or `OCGT` for gas plants. Wind and solar capacities do not come from this table.
- **Custom busmaps belong to one grid version.** Bus names change with the base network and its version.

## Resources

- PyPSA-Eur: [data versioning](https://pypsa-eur.readthedocs.io/en/latest/data_sources/), [`data`](https://pypsa-eur.readthedocs.io/en/latest/configuration/#data_cf), [`electricity`](https://pypsa-eur.readthedocs.io/en/latest/configuration/#electricity_cf) and [`clustering`](https://pypsa-eur.readthedocs.io/en/latest/configuration/#clustering_cf) configuration
- Pull requests: [data layer #1675](https://github.com/PyPSA/pypsa-eur/pull/1675), [version files #2189](https://github.com/PyPSA/pypsa-eur/pull/2189)
- [powerplantmatching](https://github.com/PyPSA/powerplantmatching) and [open-MaStR](https://github.com/OpenEnergyPlatform/open-MaStR)
- [Modelblocks](developments.md) will move data preparation into shared building blocks.
