"""
Plot the clustering figures of the workshop block "Clustering and the NTC problem".

Inputs are the clustered networks of four PyPSA-Eur runs, built with the
configuration files in ``configs/clustering-ntc.yaml`` and
``configs/clustering-ntc/``. For each run::

    snakemake -call resources/<run>/networks/clustered.nc --configfile <file>

Then, from the PyPSA-Eur directory::

    pixi run python <this file> resources <output directory>

Outputs are ``clustering-maps.pdf`` and ``border-capacities.pdf``.
"""

import logging
import sys
from pathlib import Path

import geopandas as gpd
import matplotlib.pyplot as plt
import pandas as pd
import pypsa

logger = logging.getLogger(__name__)

BLUE = "#26547C"
RED = "#D10A49"
INK = "#20242C"
CRS = "EPSG:3035"  # ETRS89-LAEA, equal area
EXTENT = (3.55e6, 5.25e6, 2.25e6, 3.85e6)  # xmin, xmax, ymin, ymax in metres

MAPS = {
    "bidding-zones": "Bidding zones",
    "de-nuts1-bz": "Germany by federal state",
    "focus-weights": "k-means with focus",
}

plt.rcParams.update(
    {
        "font.family": "Inter",
        "font.size": 7.5,
        "pdf.fonttype": 42,
        "axes.titlesize": 9,
        "axes.titleweight": "bold",
        "axes.titlecolor": BLUE,
        "axes.titlelocation": "left",
        "text.color": INK,
        "axes.labelcolor": INK,
        "xtick.color": INK,
        "ytick.color": INK,
    }
)


def branch_capacity(n: pypsa.Network) -> pd.DataFrame:
    """
    Return the usable capacity (MW) of all lines and links between two buses.

    Lines count with ``s_nom * s_max_pu``, links with ``p_nom`` per direction.
    """
    lines = n.lines.assign(forward=n.lines.s_nom * n.lines.s_max_pu)
    lines["backward"] = lines["forward"]
    links = n.links.assign(
        forward=n.links.p_nom * n.links.p_max_pu,
        backward=-n.links.p_nom * n.links.p_min_pu,
    )
    cols = ["bus0", "bus1", "forward", "backward"]
    return pd.concat([lines[cols], links[cols]])


def plot_maps(resources: Path, out: Path) -> None:
    """Plot one map of regions and lines per clustering setting."""
    fig, axes = plt.subplots(1, len(MAPS), figsize=(15 / 2.54, 5.6 / 2.54), layout="compressed")
    fig.get_layout_engine().set(wspace=0.08)
    for ax, (run, title) in zip(axes, MAPS.items()):
        n = pypsa.Network(resources / run / "networks" / "clustered.nc")
        regions = gpd.read_file(resources / run / "onshore_regions.geojson").to_crs(CRS)
        regions["geometry"] = regions.simplify(3000).clip_by_rect(*EXTENT[::2], *EXTENT[1::2])
        buses = gpd.GeoSeries(
            gpd.points_from_xy(n.buses.x, n.buses.y), index=n.buses.index, crs=4326
        ).to_crs(CRS)

        regions.plot(ax=ax, color="#E6EAEF", edgecolor="white", linewidth=0.5)
        german = regions[regions["name"].isin(n.buses.index[n.buses.country == "DE"])]
        german.plot(ax=ax, color="#BFCEDC", edgecolor="white", linewidth=0.5)

        for branch in (n.lines, n.links):
            width = branch.s_nom if "s_nom" in branch else branch.p_nom
            for (b0, b1), w in width.groupby([branch.bus0, branch.bus1]).sum().items():
                x = [buses[b0].x, buses[b1].x]
                y = [buses[b0].y, buses[b1].y]
                ax.plot(x, y, color=BLUE, linewidth=0.25 + w / 16e3, solid_capstyle="round")
        buses.plot(ax=ax, color=RED, markersize=5, zorder=3)

        ax.set_title(title)
        n_de = (n.buses.country == "DE").sum()
        ax.text(
            0.0,
            -0.02,
            f"{len(n.buses)} nodes, {n_de} in Germany",
            transform=ax.transAxes,
            va="top",
            color="#555A61",
        )
        ax.set_xlim(EXTENT[:2])
        ax.set_ylim(EXTENT[2:])
        ax.set_axis_off()
    fig.savefig(out / "clustering-maps.pdf")
    plt.close(fig)


def german_borders(n: pypsa.Network, zone: str) -> pd.DataFrame:
    """Return export and import capacity (GW) between ``zone`` and each neighbour."""
    cap = branch_capacity(n)
    out = cap[cap.bus0 == zone].groupby("bus1")[["forward", "backward"]].sum()
    back = cap[cap.bus1 == zone].groupby("bus0")[["backward", "forward"]].sum()
    back.columns = ["forward", "backward"]
    return out.add(back, fill_value=0).rename(columns={"forward": "export", "backward": "import"}) / 1e3


def plot_borders(resources: Path, out: Path) -> None:
    """Compare summed line capacities and TYNDP NTCs on the German borders."""
    osm = pypsa.Network(resources / "bidding-zones" / "networks" / "clustered.nc")
    ntc = pypsa.Network(resources / "tyndp-ntc" / "networks" / "clustered.nc")

    def german_zone(n: pypsa.Network) -> str:
        return n.buses.index[n.buses.index.str.startswith("DE")][0]

    physical = german_borders(osm, german_zone(osm))["export"]
    market = german_borders(ntc, german_zone(ntc))["export"]
    physical.index = physical.index.str[:2]
    market.index = market.index.str[:2]
    df = pd.DataFrame(
        {"physical": physical.groupby(level=0).sum(), "ntc": market.groupby(level=0).sum()}
    ).dropna()
    df = df[(df > 0).all(axis=1)]
    df = df.sort_values("physical", ascending=True)
    logger.info("Border capacities (GW):\n%s", df.round(1))
    logger.info("Totals (GW):\n%s", df.sum().round(1))

    fig, ax = plt.subplots(figsize=(8.2 / 2.54, 6.0 / 2.54), layout="constrained")
    y = range(len(df))
    ax.barh([i + 0.19 for i in y], df.physical, height=0.36, color="#B9C6D3")
    ax.barh([i - 0.19 for i in y], df.ntc, height=0.36, color=RED)
    ax.set_yticks(list(y), df.index)
    ax.set_xlabel("Export capacity from Germany (GW)")
    ax.spines[["top", "right", "left"]].set_visible(False)
    ax.tick_params(axis="y", length=0)
    ax.grid(axis="x", color="#E3E7EC", linewidth=0.5)
    ax.set_axisbelow(True)
    total = df.sum()
    x_label = df.physical.max() * 0.62
    ax.text(x_label, 2.3, "summed line ratings x 0.7", color="#555A61")
    ax.text(x_label, 1.55, f"{total.physical:.0f} GW in total", color="#555A61", weight="bold")
    ax.text(x_label, 0.5, "NTC, TYNDP reference grid", color=RED)
    ax.text(x_label, -0.25, f"{total.ntc:.0f} GW in total", color=RED, weight="bold")
    fig.savefig(out / "border-capacities.pdf")
    plt.close(fig)
    df.round(2).to_csv(out / "border-capacities.csv")


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    resources, out = Path(sys.argv[1]), Path(sys.argv[2])
    plot_maps(resources, out)
    plot_borders(resources, out)
