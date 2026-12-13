# Clustering and the NTC problem

:::{div}
:class: block-meta
**Question:** How do I model several nodes in Germany and one node per bidding zone abroad? Why are the transfer capacities between zones so wrong after the nodes are aggregated?<br>
**Status:** All clustering options on this page are in PyPSA-Eur v2026.11.1. Flow-based domains are merged in PyPSA but not yet released ([#2069](https://github.com/PyPSA/PyPSA/pull/2069)). The helper for zonal PTDFs is an open pull request ([#1932](https://github.com/PyPSA/PyPSA/pull/1932)).
:::

:::{iframe} ../clustering-ntc.pdf
:width: 100%
:title: Clustering and the NTC problem slides
:::

## Why the capacities are wrong

Clustering merges all substations of a region into one node. The lines between two regions are merged into one line. Its capacity is the **sum of the thermal ratings** of the original lines, times `lines: s_max_pu`.

This sum is an upper bound that the real grid does not reach:

- **Loop flows.** Power follows all parallel paths. Trades between other zones use part of the same lines.
- **Outages.** Operators keep a margin so that the loss of one line does not overload another. The factor `s_max_pu: 0.7` is a rough proxy for this.
- **Inner bottlenecks.** A line inside a zone is often full before the border lines are. With one node per zone, this line no longer exists.

A net transfer capacity (NTC) includes all three effects. It is therefore much lower than the summed ratings.

This gap is well documented. The European regulators' agency ACER compared the NTCs of 2016 with a benchmark capacity that already allows for the loss of one line and a reliability margin. On alternating-current borders, 47% of this benchmark was offered to the market on average, against 85% on direct-current links ([ACER and CEER, 2017](https://www.acer.europa.eu/monitoring/MMR/ACER-CEER_MMR_2016), paragraph 93). Since 2020, EU law requires that at least 70% of the capacity of critical lines is offered for trade between zones, and ACER [reports each year](https://www.acer.europa.eu/monitoring/cross-zonal-electricity-trade-2025) how far most borders are from this target.

:::{figure} figures/clustering-ntc-border-capacities.svg
:alt: Horizontal bar chart of the export capacity from Germany to each neighbouring country. Grey bars show summed line ratings times 0.7 from the clustered OpenStreetMap grid, red bars show the net transfer capacities of the TYNDP reference grid.
:width: 60%

Export capacity from Germany by border: summed line ratings in a PyPSA-Eur model with one node per bidding zone, against the NTCs of the TYNDP 2024 reference grid. The TYNDP grid includes planned lines, so a few borders have a higher NTC. Own calculation with PyPSA-Eur v2026.11.1 and the configuration files below.
:::

## Configuration

:::{figure} figures/clustering-ntc-maps.svg
:alt: Three maps of central Europe with the clustered grid: one node per bidding zone, Germany by federal state with bidding zones elsewhere, and 80 nodes by k-means with half of them in Germany.

Three settings for the same grid, from left to right: the variant "Bidding zones", the main configuration, and the variant "k-means with focus".
:::

The first setting gives several nodes in Germany and one node per bidding zone elsewhere:

```{literalinclude} ../configs/clustering-ntc.yaml
:language: yaml
```

Variants of the `clustering` section:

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

More options:

- **Finer in one region only.** Keys of `countries` can be NUTS codes: `countries: {DE: 1, DEA: 3}` resolves North Rhine-Westphalia at NUTS3 and the rest of Germany at NUTS1.
- **Own regions.** `mode: custom_busshapes` reads `data/busshapes/simplified_{n_clusters}_{base_network}.geojson`, for example the four German control areas.
- **Own assignment.** `mode: custom_busmap` reads `data/busmaps/simplified_{n_clusters}_{base_network}.csv`, a table that maps each substation to a node.
- **No limits inside a group.** `copperplate_regions: [[DE00, LUG1]]` removes the limits between the listed nodes.
- **Other algorithm.** `cluster_network: algorithm: hac` groups connected substations with similar wind and solar conditions. It needs the weather data (cutout).

## Try it

All steps stop at the clustered network. They need no weather data and no solver.

1. In your PyPSA-Eur v2026.11.1 checkout, save the first configuration as `config/clustering-ntc.yaml`.
2. Build the clustered network:

   ```sh
   snakemake -call resources/de-nuts1-bz/networks/clustered.nc --configfile config/clustering-ntc.yaml
   ```

3. Look at the map of the result:

   ```python
   import pypsa

   n = pypsa.Network("resources/de-nuts1-bz/networks/clustered.nc")
   n.explore()
   ```

4. Sum the capacity between Germany and its neighbours:

   ```python
   de = n.buses.index[n.buses.country == "DE"]
   border = n.lines[n.lines.bus0.isin(de) != n.lines.bus1.isin(de)]
   (border.s_nom * border.s_max_pu).groupby([border.bus0, border.bus1]).sum().div(1e3)  # GW
   ```

5. Change `DE: 1` to `DE: 2`, set a new `run: name`, and build again. Compare the number of nodes and the border capacities.
6. Compare the border capacities with the NTCs of the `tyndp-ntc` variant (`n.links.p_nom`).

## Pitfalls

- **`level: bz` together with `base_network: osm` keeps the physical capacities.** The zones are right, the limits between them are too generous. Use one of the three remedies below.
- **`base_network: tyndp` is a transport model.** It has one node per zone and no Kirchhoff voltage law. It cannot be combined with several nodes in Germany.
- **`base_network: tyndp` needs two more settings.** Switch off the transmission project lists, which refer to the OSM grid, and set `links: p_min_pu: 0`, because each direction of a border is its own link. Without the first, `build_transmission_projects` fails.
- **The run name does not change with the configuration.** Without a new `run: name`, Snakemake overwrites the earlier network.
- **`n_clusters` has a lower bound.** In `mode: busmap`, each country and each synchronous zone needs at least one node. `focus_weights` are shares of all nodes and must sum to 1 or less.
- **`s_max_pu` acts on every line.** A lower value reduces the limits inside Germany as well.
- **Bidding zones are today's zones.** `level: bz` uses the present configuration, for example one zone for Germany and Luxembourg.
- **More nodes are not always more accurate.** Results below the resolution of the input data (demand, plants) only look precise.

## Three remedies

| | What limits trade | In PyPSA-Eur | Strength | Weakness |
|---|---|---|---|---|
| 1 | Published NTCs | `electricity: base_network: tyndp` | One setting | Borders are independent of each other; one node per zone |
| 2 | Flow-based domain | Not yet. In PyPSA: `add_flow_based` | As in the real Core market | A domain fits one grid state |
| 3 | Own zonal PTDFs from the nodal grid | Not yet. In PyPSA: open pull request | Works for any future grid | Shift keys and margins are modelling choices |

A pragmatic mix for a model with several German nodes: keep the German grid nodal with linearised power flow, and replace the capacities of the cross-border lines by NTC values or by a flow-based domain in an own script. See [Flow-based market coupling](flow-based.md) for remedies 2 and 3.

## Resources

- PyPSA-Eur configuration: [`clustering`](https://pypsa-eur.readthedocs.io/en/latest/configuration/#clustering_cf), [`electricity`](https://pypsa-eur.readthedocs.io/en/latest/configuration/#electricity_cf), [`lines`](https://pypsa-eur.readthedocs.io/en/latest/configuration/#lines_cf)
- PyPSA-Eur rule [`cluster_network`](https://pypsa-eur.readthedocs.io/en/latest/rules/grid/#cluster_network) with example networks from 37 to 512 nodes
- Pull requests with the design decisions: [administrative clustering](https://github.com/PyPSA/pypsa-eur/pull/1502), [bidding zones and custom busmap](https://github.com/PyPSA/pypsa-eur/pull/1578), [TYNDP reference grid with NTCs](https://github.com/PyPSA/pypsa-eur/pull/1646), [NUTS levels within a country](https://github.com/PyPSA/pypsa-eur/pull/2320)
- ACER and CEER (2017). [Annual report on the results of monitoring the internal electricity and gas markets in 2016: electricity wholesale markets volume](https://www.acer.europa.eu/monitoring/MMR/ACER-CEER_MMR_2016). Section 3.2.2 compares tradable capacities with a benchmark capacity per border.
- Frysztacki, M. M., Hörsch, J., Hagenmeyer, V., & Brown, T. (2021). [The strong effect of network resolution on electricity system models with high shares of wind and solar](https://doi.org/10.1016/j.apenergy.2021.116726). Applied Energy, 291, 116726. Between 37 and 1024 nodes, two effects compete: better siting of wind and solar lowers system costs by up to 10%, while grid bottlenecks raise them by up to 23%.
- Frysztacki, M. M., Recht, G., & Brown, T. (2022). [A comparison of clustering methods for the spatial reduction of renewable electricity optimisation models of Europe](https://doi.org/10.1186/s42162-022-00187-7). Energy Informatics, 5, 4. All tested methods perform better than clustering by country borders.
- Frysztacki, M. M., Hagenmeyer, V., & Brown, T. (2023). [Inverse methods: How feasible are spatially low-resolved capacity expansion modelling results when disaggregated at high spatial resolution?](https://doi.org/10.1016/j.energy.2023.128133). Energy, 281, 128133. Results from 100 to 200 regions, operated at high resolution, shed 3% to 7% of load.
