"""
Map of the British Isles example: plant fleet and redispatch by node.

Usage: python plot_british_isles.py market.nc redispatch.nc british-isles.pdf

The two networks are the market and redispatch runs of
configs/redispatch/redispatch_british_isles.py, exported with
``n.export_to_netcdf``.
"""

import sys

import cartopy.crs as ccrs
import cartopy.feature as cfeature
import matplotlib.pyplot as plt
import pandas as pd
import pypsa

INK, BLUE, RED, GREY = "#20242C", "#26547C", "#D10A49", "#b9bec6"
GROUPS = {
    "wind": (["onwind", "offwind-ac", "offwind-dc"], "#2993b5"),
    "solar": (["solar"], "#ffbf00"),
    "gas": (["CCGT", "OCGT"], "#8d8f96"),
    "other": ([], "#d5d8dd"),
}
CRS = ccrs.LambertAzimuthalEqualArea(central_longitude=-4, central_latitude=54.5)
EXTENT = [-10.8, 2.2, 49.8, 59.2]


def basemap(ax: plt.Axes, title: str) -> None:
    ax.set_extent(EXTENT, crs=ccrs.PlateCarree())
    ax.add_feature(cfeature.LAND.with_scale("50m"), facecolor="#f1f3f5", zorder=0)
    ax.spines["geo"].set_visible(False)
    ax.set_title(title, loc="left", fontsize=10, fontweight="bold", color=BLUE)


def capacity_by_group(n: pypsa.Network) -> pd.Series:
    """Installed capacity (GW) per bus and plant group, without load shedding."""
    gens = n.generators[n.generators.carrier != "load"]
    lookup = {c: g for g, (carriers, _) in GROUPS.items() for c in carriers}
    group = gens.carrier.map(lookup).fillna("other")
    return gens.p_nom.groupby([gens.bus, group]).sum() / 1e3


def main(market: str, final: str, out: str) -> None:
    m, r = pypsa.Network(market), pypsa.Network(final)
    plt.rcParams.update({"font.family": "Inter", "font.size": 8, "text.color": INK})
    fig, axes = plt.subplots(
        1, 2, figsize=(7.4, 4.6), layout="compressed", subplot_kw={"projection": CRS}
    )
    lines = {
        "line_colors": GREY,
        "line_widths": 0.5,
        "link_colors": GREY,
        "link_widths": 0.5,
    }

    ax = axes[0]
    basemap(ax, "Grid and plant fleet")
    colors = pd.Series({g: c for g, (_, c) in GROUPS.items()})
    r.plot.map(ax=ax, bus_sizes=capacity_by_group(r) / 60, bus_colors=colors, **lines)
    for i, (g, c) in enumerate(colors.items()):
        ax.text(
            0.03,
            0.90 - i * 0.055,
            g,
            color=c if g != "other" else "#8d8f96",
            transform=ax.transAxes,
            fontweight="bold",
        )

    ax = axes[1]
    basemap(ax, "Redispatch by node")
    plants = r.generators.index[r.generators.carrier != "load"]
    moved = (r.generators_t.p - m.generators_t.p)[plants].sum()
    moved = moved.groupby(r.generators.bus).sum() / 1e3  # GWh
    limit = r.lines.s_nom * r.lines.s_max_pu
    busy = (r.lines_t.p0.abs() >= 0.99 * limit).mean() > 0.1
    r.plot.map(
        ax=ax,
        bus_sizes=moved.abs() / 300,
        bus_alpha=0.85,
        bus_colors=moved.gt(0).map({True: BLUE, False: RED}),
        line_colors=busy.map({True: INK, False: GREY}),
        line_widths=busy.map({True: 1.6, False: 0.5}),
        link_colors=GREY,
        link_widths=0.5,
    )
    for y, text, c in [
        (0.90, "more output", BLUE),
        (0.845, "less output", RED),
        (0.79, "line often\nat its limit", INK),
    ]:
        ax.text(
            0.03, y, text, color=c, transform=ax.transAxes, fontweight="bold", va="top"
        )

    fig.savefig(out)


if __name__ == "__main__":
    main(*sys.argv[1:4])
