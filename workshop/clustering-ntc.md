# Clustering and the NTC problem

This page shows how to set the spatial resolution of PyPSA-Eur, for example several nodes in Germany and one node per bidding zone elsewhere, and how to limit trade between zones.

:::{iframe} ../clustering-ntc.pdf
:width: 100%
:title: Clustering and the NTC problem slides
:::

## Configuration

:::{figure} figures/clustering-ntc-maps.svg
:alt: Three maps of central Europe with the clustered grid: one node per bidding zone, Germany by federal state with bidding zones elsewhere, and 80 nodes by k-means with half of them in Germany.

From left to right: the variant "Bidding zones", the main configuration, and the variant "k-means with focus".
:::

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

- `countries: {DE: 1, DEA: 3}` resolves one region (here North Rhine-Westphalia) more finely than the rest.
- `mode: custom_busshapes` clusters to your own regions, for example the four German control areas. `mode: custom_busmap` reads your own table that maps each substation to a node.
- `copperplate_regions: [[DE00, LUG1]]` removes the limits between the listed nodes.
- `lines: s_max_pu` (default 0.7) is the usable share of each line rating, a proxy for N-1 security.

## Try it

The steps stop at the clustered network. They need no weather data and no solver. The files are written for PyPSA-Eur v2026.11.1.

1. Save the first configuration as `config/clustering-ntc.yaml` and build the clustered network:

   ```sh
   snakemake -call resources/de-nuts1-bz/networks/clustered.nc --configfile config/clustering-ntc.yaml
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

:::{figure} figures/clustering-ntc-border-capacities.svg
:alt: Horizontal bar chart of the export capacity from Germany to each neighbouring country. Grey bars show summed line ratings times 0.7 from the clustered OpenStreetMap grid, red bars show the net transfer capacities of the TYNDP reference grid.
:width: 60%

Export capacity from Germany by border: summed line ratings with one node per bidding zone, against the NTCs of the TYNDP 2024 reference grid, which includes planned lines.
:::

## Limiting trade between zones

After clustering, the capacity between two nodes is the sum of the line ratings. Real transfer capacities are lower, and regulators document this gap ([ACER and CEER, 2017](https://www.acer.europa.eu/monitoring/MMR/ACER-CEER_MMR_2016)). There are three ways to limit trade:

- **Published NTCs:** `electricity: base_network: tyndp`. One setting, but the borders are independent of each other and each zone is one node.
- **Flow-based domain:** not in PyPSA-Eur. In PyPSA with `add_flow_based`, see [flow-based market coupling](flow-based.md).
- **Own zonal PTDFs from the nodal grid:** works for any future grid, but needs the most own work. Also on the [flow-based page](flow-based.md).

For a model with several German nodes, a practical mix is to keep the German grid nodal and to replace the capacities of the cross-border lines by NTC values in an own script.

## Pitfalls

- **`level: bz` with the OSM grid keeps the physical capacities.** The zones are right, but the limits between them are too generous.
- **`base_network: tyndp` is a transport model with one node per zone.** It cannot be combined with several nodes in Germany. It also needs the three extra settings shown in the variant.
- **Set a new `run: name` for each variant.** Otherwise Snakemake overwrites the earlier network.
- **`s_max_pu` acts on every line,** inside Germany as well as on borders.

## Resources

- PyPSA-Eur configuration: [`clustering`](https://pypsa-eur.readthedocs.io/en/latest/configuration/#clustering_cf), [`electricity`](https://pypsa-eur.readthedocs.io/en/latest/configuration/#electricity_cf)
- Pull requests with the design decisions: [administrative clustering](https://github.com/PyPSA/pypsa-eur/pull/1502), [bidding zones and custom busmap](https://github.com/PyPSA/pypsa-eur/pull/1578), [TYNDP reference grid with NTCs](https://github.com/PyPSA/pypsa-eur/pull/1646)
- ACER: [yearly monitoring of capacities for cross-zonal trade](https://www.acer.europa.eu/monitoring/cross-zonal-electricity-trade-2025)
- Frysztacki, M. M., Hörsch, J., Hagenmeyer, V., & Brown, T. (2021). [The strong effect of network resolution on electricity system models with high shares of wind and solar](https://doi.org/10.1016/j.apenergy.2021.116726). Applied Energy, 291, 116726.
- Frysztacki, M. M., Recht, G., & Brown, T. (2022). [A comparison of clustering methods for the spatial reduction of renewable electricity optimisation models of Europe](https://doi.org/10.1186/s42162-022-00187-7). Energy Informatics, 5, 4.
