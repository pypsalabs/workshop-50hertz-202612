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

### Own power plants

The custom table is a local CSV file with the columns of [powerplantmatching](https://github.com/PyPSA/powerplantmatching). This script builds one for the German coal and lignite units from a small public database. `powerplants_filter` in the config removes the same plants from the matched table, so that their capacity does not count twice.

```{literalinclude} ../configs/custom-data/build_custom_powerplants.py
:language: python
```

powerplantmatching also has a parser for the Marktstammdatenregister, `pm.data.MASTR()`. It covers all technologies, but downloads about 2 GB.

### Own mirror or own dataset version

Your own rows go into a second version file. In v2026.11.1 the address must be a web address (`http://` or `https://` without a port); a local path is not accepted. It can be any server that serves the files, for example an internal data server.

```{literalinclude} ../configs/custom-data/my_versions.csv
:language: text
```

### Own grid and cost data

Two more inputs follow the same principle.

| What | Setting | File that you provide |
|---|---|---|
| Own grid data | `data: osm: version: <own version>` | tables in the format of the [prebuilt grid](osm-grid.md) |
| Own cost assumptions | `costs: custom_cost_fn` | local CSV files in the format of [`my_costs.csv`](https://github.com/pypsalabs/workshop-50hertz-202612/blob/main/configs/custom-data/my_costs.csv) |

Own regions are a clustering setting; see [clustering](clustering-ntc.md).

## Try it

These steps need the base config from the [workflow page](workflow.md).

1. Build the custom power plant table.

   ```sh
   pixi run python build_custom_powerplants.py data/powerplants_coal_de.csv
   ```

2. Copy `custom-data.yaml` to `config/custom-data.yaml`, and create `data/my_versions.csv` with the header line of `my_versions.csv` only. Add rows once you have a server for them.

3. Build the power plant table of one scenario and look at it.

   ```sh
   pixi run snakemake -c1 resources/workshop/reference/powerplants.csv \
       --configfile config/config.workshop.yaml config/custom-data.yaml
   ```

   ```python
   import pandas as pd

   ppl = pd.read_csv("resources/workshop/reference/powerplants.csv", index_col=0)
   ppl.query("Country == 'DE' and Fueltype in ['Hard Coal', 'Lignite']")
   ```

## Resources

- PyPSA-Eur: [data versioning](https://pypsa-eur.readthedocs.io/en/latest/data_sources/), [`data`](https://pypsa-eur.readthedocs.io/en/latest/configuration/#data_cf), [`electricity`](https://pypsa-eur.readthedocs.io/en/latest/configuration/#electricity_cf) and [`clustering`](https://pypsa-eur.readthedocs.io/en/latest/configuration/#clustering_cf) configuration
- Pull requests: [data layer #1675](https://github.com/PyPSA/pypsa-eur/pull/1675), [version files #2189](https://github.com/PyPSA/pypsa-eur/pull/2189)
- [powerplantmatching](https://github.com/PyPSA/powerplantmatching) and [open-MaStR](https://github.com/OpenEnergyPlatform/open-MaStR)
- [Modelblocks](developments.md) will move data preparation into shared building blocks.
