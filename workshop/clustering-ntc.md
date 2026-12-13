# Clustering and the NTC problem

This page shows how to set the spatial resolution of PyPSA-Eur, for example several nodes in Germany and one node per bidding zone elsewhere, and how to limit trade between zones. The effect of spatial resolution and of the clustering method on model results is studied by {cite:t}`frysztacki2021` and {cite:t}`frysztacki2022`.

:::{iframe} ../clustering-ntc.pdf
:width: 100%
:title: Clustering and the NTC problem slides
:::

## Configuration

Several nodes in Germany and one node per bidding zone elsewhere:

```{literalinclude} ../configs/clustering-ntc.yaml
:language: yaml
```

Variants:

::::{tab-set}
:::{tab-item} Bidding zones
```{literalinclude} ../configs/clustering-ntc/bidding-zones.yaml
:language: yaml
```
:::
:::{tab-item} NTC from TYNDP
```{literalinclude} ../configs/clustering-ntc/tyndp-ntc.yaml
:language: yaml
```
:::
:::{tab-item} k-means with focus
```{literalinclude} ../configs/clustering-ntc/focus-weights.yaml
:language: yaml
```
:::
::::

More options of the `clustering` section:

::::{tab-set}
:::{tab-item} Finer in one region
```yaml
clustering:
  mode: administrative
  administrative:
    level: 1
    countries:
      DEA: 3     # North Rhine-Westphalia at NUTS3, the rest at NUTS1
```
:::
:::{tab-item} Own regions
```yaml
clustering:
  mode: custom_busshapes
# reads data/busshapes/simplified_<n_clusters>_<base_network>.geojson,
# for example the four German control areas
```
:::
:::{tab-item} Own bus map
```yaml
clustering:
  mode: custom_busmap
# reads data/busmaps/simplified_<n_clusters>_<base_network>.csv:
# bus name of the simplified network, then node name
```
:::
:::{tab-item} No limit between nodes
```yaml
clustering:
  copperplate_regions:
  - [DE00, LUG1]
```
:::
::::

## Try it

The steps stop at the clustered network. They need no weather data and no solver. The files are written for PyPSA-Eur v2026.11.1.

1. Save the first configuration as `config/clustering-ntc.yaml` and build the clustered network:

   ```sh
   pixi run snakemake -call resources/de-nuts1-bz/networks/clustered.nc --configfile config/clustering-ntc.yaml
   ```

2. Look at the result:

   ```python
   import pypsa

   n = pypsa.Network("resources/de-nuts1-bz/networks/clustered.nc")
   n.explore()
   ```

3. Sum the capacity between Germany and its neighbours:

   ```python
   de = n.buses.index[n.buses.country == "DE"]
   border = n.lines[n.lines.bus0.isin(de) != n.lines.bus1.isin(de)]
   (border.s_nom * border.s_max_pu).groupby([border.bus0, border.bus1]).sum().div(1e3)  # GW
   ```

4. Build the `tyndp-ntc` variant and compare with its NTCs (`n.links.p_nom`).

## Limiting trade between zones

Of the three ways on the slides, only published NTCs are a PyPSA-Eur setting (`electricity: base_network: tyndp`). Flow-based domains and own zonal PTDFs need PyPSA directly; see [flow-based market coupling](flow-based.md).

## Resources

- PyPSA-Eur configuration: [`clustering`](https://pypsa-eur.readthedocs.io/en/latest/configuration/#clustering_cf), [`electricity`](https://pypsa-eur.readthedocs.io/en/latest/configuration/#electricity_cf)
- Pull requests with the design decisions: [administrative clustering](https://github.com/PyPSA/pypsa-eur/pull/1502), [bidding zones and custom busmap](https://github.com/PyPSA/pypsa-eur/pull/1578), [TYNDP reference grid with NTCs](https://github.com/PyPSA/pypsa-eur/pull/1646)
