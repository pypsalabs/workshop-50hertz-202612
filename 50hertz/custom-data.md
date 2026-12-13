# Data layer and your own data

:::{div}
:class: block-meta
**Question:** Where do input data live, and how do we bring our own power plant or grid data into the workflow?<br>
**Status:** All settings are in PyPSA-Eur v2026.11.1. `data: version_files` exists since v2026.08.0. `custom_powerplants_fn` accepts a list since v2026.11.0. The power plant script on this page is our own example.
:::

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

`data/versions.csv` lists every dataset with version, source and download address. Your own rows go into a second file. It is read after the upstream file, so your rows win.

```{literalinclude} ../configs/custom-data/my_versions.csv
:language: text
```

| Row | Effect |
|---|---|
| `osm, 0.8, archive` | same key as upstream, new address: the prebuilt grid comes from your mirror |
| `osm, 2026-12-own, archive` | new key: your own grid files, selected with `data: osm: version: 2026-12-own` |
| `powerplants, 2026-12-own, primary` | a complete own power plant table instead of the powerplantmatching release |

Files are stored in `data/<dataset>/<source>/<version>/`, for example `data/osm/archive/0.8/`. A change of version or source does not overwrite earlier downloads.

| Source | Meaning |
|---|---|
| `primary` | the original publisher |
| `archive` | a copy on `data.pypsa.org` (default) |
| `build` | built by the workflow, for example the grid from the OpenStreetMap API or a weather cutout from ERA5 |

### Own power plants

The custom table has the columns of [powerplantmatching](https://github.com/PyPSA/powerplantmatching):

```text
Name, Fueltype, Technology, Set, Country, Capacity, Efficiency, DateIn, DateRetrofit,
DateOut, lat, lon, Duration, Volume_Mm3, DamHeight_m, StorageCapacity_MWh, EIC, projectID
```

This script builds such a table for Germany from the Marktstammdatenregister. powerplantmatching already contains a parser for it.

```{literalinclude} ../configs/custom-data/build_custom_powerplants.py
:language: python
```

### Own regions or grid

| What | Setting | File that you provide |
|---|---|---|
| Own assignment of buses to regions | `clustering: mode: custom_busmap` | `data/busmaps/simplified_<n_clusters>_<base_network>.csv` |
| Own region shapes, for example control areas | `clustering: mode: custom_busshapes` | `data/busshapes/simplified_<n_clusters>_<base_network>.geojson` |
| Own grid data | `data: osm: version: <own version>` | `buses.csv`, `lines.csv`, `links.csv`, `converters.csv`, `transformers.csv`, `map.html` in the format of the [prebuilt grid](osm-grid.md) |
| Own cost assumptions | `costs: custom_cost_fn` | CSV files in the format of `data/custom_costs.csv` |

A custom busmap is a CSV file with the bus names of the simplified network in the first column and the name of the region in the second. With `n_clusters: 20` and `base_network: osm` the file name is `data/busmaps/simplified_20_osm.csv`.

## Try it

Run these steps in a PyPSA-Eur v2026.11.1 checkout. They need the base config from the [workflow block](workflow.md).

1. Build the custom power plant table. The first call downloads about 2 GB.

   ```sh
   pixi run python build_custom_powerplants.py data/powerplants_mastr.csv
   ```

2. Copy `my_versions.csv` to `data/my_versions.csv`. Replace `data.example.org` with your own server, or delete the rows that you do not need.

3. Do a dry run with both config files. Later files win.

   ```sh
   pixi run snakemake -n --configfile config/config.workshop.yaml config/custom-data.yaml
   ```

4. Build the power plant table of the model and look at it. With `shared_resources: policy: base` the file is shared by all scenarios and has no run folder in its path.

   ```sh
   pixi run snakemake -c1 resources/powerplants.csv \
       --configfile config/config.workshop.yaml config/custom-data.yaml
   ```

   ```python
   import pandas as pd

   ppl = pd.read_csv("resources/powerplants.csv", index_col=0)
   ppl.query("Country == 'DE'").groupby("Fueltype").Capacity.sum().div(1e3)  # GW
   ```

5. Switch the power plant dataset back to the mirror with `data: powerplants: source: archive` and repeat the dry run. Only `retrieve_powerplants` and the rules after it are listed.

## Pitfalls

- **`powerplants_filter` is not applied to custom rows.** Remove retired and planned plants yourself.
- **Country codes are ISO2.** PyPSA-Eur converts the powerplantmatching table before it applies the filter. Write `Country != 'DE'`, not `'Germany'`.
- **Duplicates.** Custom rows are added to the matched table. Remove the same plants from the matched table with `powerplants_filter`, or the capacity counts twice.
- **Names must match.** Fuel types and technologies need the powerplantmatching names. Gas plants need the technology `CCGT` or `OCGT`. Biogas and solid biomass are `Bioenergy`.
- **Wind and solar are separate.** Their existing capacities come from `electricity: estimate_renewable_capacities`, not from this table.
- **Plants without a region are dropped.** A plant further than 10 km from any region of its country is removed with a warning in the log.
- **Rules for version files.** Rows are sorted by dataset, then by version with the newest first. At most one row per dataset and source has the tag `latest`. Addresses start with `http://` or `https://`. Give own versions the tag `supported` and pin them in the config.
- **New datasets need more than a row.** A dataset that PyPSA-Eur does not know also needs a retrieve rule and a config schema entry.
- **Not all data may be shared.** Some sources forbid redistribution, for example the JAO static grid model. Keep them on `source: primary` and off public mirrors.
- **Custom busmaps belong to one grid version.** Bus names change with the base network and its version.

## Beyond PyPSA-Eur

Modelblocks will move data preparation steps into shared building blocks with their own versions and validation. See the [developments block](developments.md).

## Resources

- PyPSA-Eur: [data versioning](https://pypsa-eur.readthedocs.io/en/latest/data_sources/), [`data` configuration](https://pypsa-eur.readthedocs.io/en/latest/configuration/#data_cf), [`electricity` configuration](https://pypsa-eur.readthedocs.io/en/latest/configuration/#electricity_cf), [`clustering` configuration](https://pypsa-eur.readthedocs.io/en/latest/configuration/#clustering_cf)
- Pull requests: [data layer #1675](https://github.com/PyPSA/pypsa-eur/pull/1675), [version files #2189](https://github.com/PyPSA/pypsa-eur/pull/2189), [several custom power plant files #2388](https://github.com/PyPSA/pypsa-eur/pull/2388)
- [powerplantmatching](https://github.com/PyPSA/powerplantmatching) and [open-MaStR](https://github.com/OpenEnergyPlatform/open-MaStR)
- Gotzens, F., Heinrichs, H., Hörsch, J., & Hofmann, F. (2019). [Performing energy modelling exercises in a transparent way: The issue of data quality in power plant databases](https://doi.org/10.1016/j.esr.2018.11.004). Energy Strategy Reviews, 23, 1-12.
