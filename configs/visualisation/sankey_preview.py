"""
Preview of Sankey diagrams with the draft pull request PyPSA #2155.

The API is a draft and may change. Run without installing anything:

    uv run --with "pypsa @ git+https://github.com/PyPSA/PyPSA@sankey" \
        python sankey_preview.py output/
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
    Draw the energy and carbon dioxide flows of a network in three styles.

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
        "energy-hubs": n.statistics.sankey(
            bus_carrier=energy, merge=merge, collapse=True, **twh
        ),
        "electricity": n.statistics.sankey(bus_carrier=ELECTRICITY, merge=merge, **twh),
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
    Write the Sankey diagrams of the carbon management example as HTML files.

    Parameters
    ----------
    folder : Path
        Output folder.
    """
    n = pypsa.examples.carbon_management()
    folder.mkdir(parents=True, exist_ok=True)
    for name, fig in sankeys(n).items():
        fig.update_layout(
            height=560, font_size=13, margin={"l": 10, "r": 10, "t": 10, "b": 10}
        )
        path = folder / f"sankey-{name}.html"
        fig.write_html(path, include_plotlyjs="cdn", full_html=True)
        logger.info("Wrote %s", path)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    main(Path(sys.argv[1]))
