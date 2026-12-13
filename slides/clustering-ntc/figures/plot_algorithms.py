"""
Three clusterings of Germany into 30 nodes: k-means, Ward and HAC on weather features.

Usage: python plot_algorithms.py <resources folder of a PyPSA-Eur run> algorithms.pdf

The folder is that of a PyPSA-Eur v2026.11.1 run for Germany with
``clustering: cluster_network: n_clusters: 30`` (k-means), built up to
``networks/clustered.nc`` and ``hac_features.nc``. The k-means busmap is the one of
PyPSA-Eur. The other two use the same PyPSA function as PyPSA-Eur
(``busmap_by_hac``) on the simplified network, which only merges buses that are
connected in the grid: on bus positions (Ward), and on the
wind and solar features of ``hac_features.nc``.
"""

import sys

import geopandas as gpd
import matplotlib.pyplot as plt
import pandas as pd
import pypsa
import xarray as xr
from matplotlib.collections import LineCollection
from pypsa.clustering.spatial import busmap_by_hac

INK, BLUE, RED = "#20242C", "#26547C", "#D10A49"
FILLS = ["#dfe7ee", "#c9d6e2", "#eef1f4", "#b7c9d9", "#d5dde5", "#e6ecf1"]
CRS = "EPSG:25832"  # UTM 32N
N_CLUSTERS = 30


def main(folder: str, out: str) -> None:
    n = pypsa.Network(f"{folder}/networks/simplified.nc")
    base = pypsa.Network(f"{folder}/networks/base.nc")
    ends = gpd.GeoSeries.from_xy(base.buses.x, base.buses.y, crs=4326).to_crs(CRS)
    ends.index = base.buses.index
    grid = [
        [(ends[a].x, ends[a].y), (ends[b].x, ends[b].y)]
        for a, b in zip(base.lines.bus0, base.lines.bus1, strict=True)
    ]
    regions = gpd.read_file(f"{folder}/onshore_regions_simplified.geojson")
    regions = regions.set_index("name").to_crs(CRS)
    regions["geometry"] = regions.buffer(0)
    xy = gpd.GeoSeries.from_xy(n.buses.x, n.buses.y, crs=4326).to_crs(CRS)
    xy = pd.DataFrame({"x": xy.x, "y": xy.y}, index=n.buses.index)

    ds = xr.open_dataset(f"{folder}/hac_features.nc")
    weather = pd.concat([ds[v].to_pandas() for v in ds.data_vars]).fillna(0.0).T
    weather = weather.reindex(n.buses.index, fill_value=0.0)
    weather.columns = range(weather.shape[1])

    busmaps = {
        "k-means (default)": pd.read_csv(
            f"{folder}/busmap_cluster_network.csv", index_col=0
        ).squeeze(),
        "Ward on bus positions": busmap_by_hac(n, N_CLUSTERS, feature=xy),
        "HAC on weather features": busmap_by_hac(n, N_CLUSTERS, feature=weather),
    }
    notes = {
        "k-means (default)": "nodes where the load is",
        "Ward on bus positions": "neighbours in the grid, similar size",
        "HAC on weather features": "neighbours with similar wind and solar",
    }

    plt.rcParams.update({"font.family": "Inter", "font.size": 8, "text.color": INK})
    fig, axes = plt.subplots(1, 3, figsize=(7.4, 3.6), layout="compressed")
    for ax, (name, busmap) in zip(axes, busmaps.items(), strict=True):
        busmap = busmap.astype(str)
        areas = regions.dissolve(busmap.reindex(regions.index))
        colors = [FILLS[i % len(FILLS)] for i in range(len(areas))]
        areas.plot(ax=ax, color=colors, edgecolor="white", linewidth=0.6)
        ax.add_collection(
            LineCollection(grid, colors="#8d97a3", linewidths=0.25, alpha=0.7)
        )
        nodes = xy.groupby(busmap).mean()
        ax.scatter(nodes.x, nodes.y, s=9, color=RED, zorder=3, linewidth=0)
        ax.set_title(name, loc="left", fontsize=10, fontweight="bold", color=BLUE)
        ax.text(0, 1.0, notes[name], transform=ax.transAxes, va="top", color="#5b6470")
        ax.set_axis_off()
        ax.set_aspect("equal")
    fig.savefig(out)


if __name__ == "__main__":
    main(*sys.argv[1:3])
