"""
Example results of the British Isles redispatch: hourly volumes and energy by technology.

Usage: python plot_british_isles_results.py market.nc redispatch.nc results.pdf

The two networks are the market and redispatch runs of
configs/redispatch/redispatch_british_isles.py, exported with
``n.export_to_netcdf``.
"""

import sys

import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import pandas as pd
import pypsa
from plot_british_isles import BLUE, GROUPS, INK

COLORS = {g: c for g, (_, c) in GROUPS.items()} | {"storage": "#0A8754"}
LABEL_COLORS = COLORS | {"other": "#8d8f96"}


def output_by_group(n: pypsa.Network) -> pd.DataFrame:
    """Hourly output (GW) per technology group, without load shedding."""
    gens = n.generators[n.generators.carrier != "load"]
    lookup = {c: g for g, (carriers, _) in GROUPS.items() for c in carriers}
    group = gens.carrier.map(lookup).fillna("other")
    out = n.generators_t.p[gens.index].T.groupby(group).sum().T
    out["storage"] = n.storage_units_t.p.sum(axis=1)
    return out[list(COLORS)] / 1e3


def style(ax: plt.Axes, title: str) -> None:
    ax.set_title(title, loc="left", fontsize=10, fontweight="bold", color=BLUE)
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(axis="y", color="#e6e8eb", linewidth=0.6)
    ax.set_axisbelow(True)


def main(market: str, final: str, out: str) -> None:
    before, after = (output_by_group(pypsa.Network(f)) for f in (market, final))
    moved = after - before
    plt.rcParams.update({"font.family": "Inter", "font.size": 8, "text.color": INK})
    fig, axes = plt.subplots(
        1, 2, figsize=(7.4, 3.5), layout="constrained", width_ratios=[1.6, 1]
    )

    ax = axes[0]
    style(ax, "Redispatch over the four days")
    for part in (moved.clip(lower=0), moved.clip(upper=0)):
        ax.stackplot(part.index, part.T, colors=COLORS.values(), linewidth=0)
    ax.axhline(0, color=INK, linewidth=0.6)
    ax.set_ylabel("Change against the market schedule (GW)")
    ax.xaxis.set_major_locator(mdates.DayLocator())
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%-d %b"))
    ax.annotate(
        "more output", (0.99, 0.97), xycoords="axes fraction", ha="right", va="top"
    )
    ax.annotate("less output", (0.99, 0.03), xycoords="axes fraction", ha="right")

    ax = axes[1]
    style(ax, "Energy by technology")
    energy = pd.DataFrame({"market": before.sum(), "final": after.sum()})[::-1]
    y = range(len(energy))
    ax.barh(
        [i + 0.2 for i in y],
        energy.market,
        0.36,
        color="white",
        edgecolor="#8d8f96",
        linewidth=0.7,
    )
    ax.barh(
        [i - 0.2 for i in y],
        energy.final,
        0.36,
        color=[COLORS[g] for g in energy.index],
    )
    ax.set_yticks(list(y), energy.index)
    for tick, g in zip(ax.get_yticklabels(), energy.index, strict=True):
        tick.set_color(LABEL_COLORS[g])
        tick.set_fontweight("bold")
    ax.tick_params(axis="y", length=0)
    ax.grid(axis="y", visible=False)
    ax.grid(axis="x", color="#e6e8eb", linewidth=0.6)
    ax.set_xlabel("Energy in four days (GWh)")
    top = len(energy) - 1
    ax.annotate(
        "market",
        (energy.market.iloc[-1], top + 0.2),
        xytext=(4, 0),
        textcoords="offset points",
        va="center",
        color="#8d8f96",
    )
    ax.annotate(
        "after redispatch",
        (energy.final.iloc[-1], top - 0.2),
        xytext=(4, 0),
        textcoords="offset points",
        va="center",
    )

    fig.savefig(out)


if __name__ == "__main__":
    main(*sys.argv[1:4])
