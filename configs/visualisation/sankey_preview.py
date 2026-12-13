"""
Sankey diagrams with the draft pull request PyPSA #2155. The API may change.

Usage: uv run --with "pypsa @ git+https://github.com/PyPSA/PyPSA@sankey" python sankey_preview.py output/
"""

import sys
from pathlib import Path

import pypsa

FILL_PAGE = "<style>html, body, body > div {height: 100%; margin: 0; overflow: hidden}</style>"

n = pypsa.examples.carbon_management()

co2 = ["co2", "co2 stored", "co2 sequestered", "process emissions"]
electricity = ["AC", "low voltage", "battery", "home battery", "Li ion"]
energy = list(n.carriers.index.intersection(n.buses.carrier).difference(co2))
merge = dict.fromkeys(electricity, "electricity") | {"water tanks": "heat"}
twh = {"scale": 1e-6, "unit": "TWh"}

figures = {
    "energy-hubs": n.statistics.sankey(
        bus_carrier=energy, merge=merge, collapse=True, **twh
    ),
    "electricity": n.statistics.sankey(bus_carrier=electricity, merge=merge, **twh),
    "co2": n.statistics.sankey(
        bus_carrier=co2, split=["co2"], losses="carbon in fuels", scale=1e-6, unit="Mt"
    ),
}

folder = Path(sys.argv[1])
folder.mkdir(parents=True, exist_ok=True)
for name, fig in figures.items():
    fig.update_layout(
        autosize=True, height=None, margin={"l": 10, "r": 10, "t": 10, "b": 10}
    )
    html = fig.to_html(
        include_plotlyjs="cdn", default_width="100%", default_height="100%"
    )
    (folder / f"sankey-{name}.html").write_text(
        html.replace("<head>", "<head>" + FILL_PAGE)
    )
