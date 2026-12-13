"""
Preview of Sankey diagrams with the draft pull request PyPSA #2155.

The API is a draft and may change. Run without installing anything:

    uv run --with "pypsa @ git+https://github.com/PyPSA/PyPSA@sankey" \
        --with kaleido python sankey_preview.py figures/
"""

import logging
import sys
from pathlib import Path

import plotly.graph_objects as go
import pypsa

logger = logging.getLogger(__name__)

CO2 = ["co2", "co2 stored", "co2 sequestered", "process emissions"]
ELECTRICITY = ["AC", "low voltage", "battery", "home battery", "Li ion"]


def sankeys(n: pypsa.Network) -> dict[str, go.Figure]:
    """
    Draw the energy and carbon dioxide flows of a network in four styles.

    Parameters
    ----------
    n : pypsa.Network
        Solved network.

    Returns
    -------
    dict[str, go.Figure]
        Sankey diagrams by style name.
    """
    energy = list(n.carriers.index.intersection(n.buses.carrier).difference(CO2))
    merge = dict.fromkeys(ELECTRICITY, "electricity") | {"water tanks": "heat"}
    twh = {"scale": 1e-6, "unit": "TWh"}
    return {
        # only flows between bus carriers
        "energy-hubs": n.statistics.sankey(
            bus_carrier=energy, merge=merge, collapse=True, **twh
        ),
        # with the technologies between bus carriers
        "energy-technologies": n.statistics.sankey(
            bus_carrier=energy, merge=merge, threshold=0.03, **twh
        ),
        # one sector: what supplies and uses electricity
        "electricity": n.statistics.sankey(
            bus_carrier=ELECTRICITY, merge=merge, **twh
        ),
        # carbon dioxide has its own unit; the atmosphere supplies and receives
        "co2": n.statistics.sankey(
            bus_carrier=CO2,
            split=["co2"],
            losses="carbon in fuels",
            scale=1e-6,
            unit="Mt",
        ),
    }


def main(folder: Path) -> None:
    """
    Write the Sankey diagrams of the carbon management example as PNG files.

    Parameters
    ----------
    folder : Path
        Output folder.
    """
    n = pypsa.examples.carbon_management()
    folder.mkdir(parents=True, exist_ok=True)
    for name, fig in sankeys(n).items():
        fig.update_layout(width=1100, height=650, font_size=13)
        path = folder / f"visualisation-sankey-{name}.png"
        fig.write_image(path, scale=2)
        logger.info("Wrote %s", path)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    main(Path(sys.argv[1]))
