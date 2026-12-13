# Flow-based market coupling

:::{div}
:class: block-meta
**Question:** How can a zonal market model respect the limits of the grid inside and between zones, without modelling every line?<br>
**Status:** Flow-based domains as a global constraint are merged in PyPSA ([#2069](https://github.com/PyPSA/PyPSA/pull/2069)) but not yet released; PyPSA v1.4.0 does not have them. The helper for zonal PTDFs is an open pull request ([#1932](https://github.com/PyPSA/PyPSA/pull/1932)). Importers for published domains are planned. PyPSA-Eur v2026.11.1 has no flow-based option.
:::

:::{iframe} ../flow-based.pdf
:width: 100%
:title: Flow-based market coupling slides
:::

## The idea in three terms

- **Net position** `NP`: what a zone exports (generation minus load).
- **Zonal PTDF**: the flow on a critical line per MW of net position of a zone.
- **RAM** (remaining available margin): the capacity left on that line for trade.

Each critical line under each outage (a *CNEC*) gives one constraint, `sum(PTDF * NP) <= RAM`. All constraints together form the flow-based domain.

## Code

There is no PyPSA-Eur configuration for this block. The domain is added to a zonal PyPSA network with one bus per zone and **no lines or links between the zones of the domain**.

```python
import pandas as pd
import pypsa

n = pypsa.Network("zonal.nc")  # one bus per bidding zone

# zonal_ptdf: one row per CNEC, one column per zone bus
# ram: one value per CNEC (or a snapshot x CNEC table)
zonal_ptdf = pd.DataFrame(
    {"DE": [0.33, 0.33], "FR": [-0.33, 0.67], "NL": [0.0, 0.0]},
    index=["AB (+)", "BC (+)"],
)
ram = pd.Series([1000.0, 1500.0], index=zonal_ptdf.index)

n.c.global_constraints.add_flow_based(zonal_ptdf, ram)
n.optimize()

n.buses_t.net_position          # export of each zone
n.buses_t.marginal_price        # price of each zone
n.global_constraints_t.mu_ram   # value of 1 MW more margin on each CNEC
```

Useful details:

- A time-varying domain uses a `(snapshot, CNEC)` MultiIndex for `zonal_ptdf` and a snapshot x CNEC table for `ram`.
- A CNEC with `ram = NaN` is dropped in that snapshot.
- Several domains sit side by side with `add_flow_based(..., domain="Nordic")`. Each domain has its own zero-sum balance.
- An HVDC link is one more column, named after the `Link`.

## Where domains come from

| Source | What it is | Format | Watch out for |
|---|---|---|---|
| [JAO publication tool](https://publicationtool.jao.eu/core/) | Day-ahead domain of the Core region, one per hour | CSV, `;` separated. Columns `Ptdf_<hub>`, `Ram`, `Presolved`, and many descriptive columns | Keep only rows with `Presolved` true. `CneName` is not unique, use `Id`. HVDC ends appear as virtual hubs. |
| [ERAA](https://www.entsoe.eu/eraa/) | Domains for future target years, Core and Nordic | Excel. One PTDF and one RAM sheet per year, one RAM column per season | An empty RAM means the CNEC is not part of that season. Zone names differ from PyPSA-Eur bus names. |
| Own capacity calculation | The domain a TSO computes itself | Any table with CNEC rows, zone columns and a RAM | Net position convention, link direction, zone names. |

A minimal reader for a JAO file (sketch, check the column names of your download):

```python
df = pd.read_csv("finalComputation.csv", sep=";")
df = df[df["Presolved"]].set_index("Id")

zonal_ptdf = df.filter(regex="^Ptdf_").rename(columns=lambda c: c.removeprefix("Ptdf_"))
ram = df["Ram"]

zones = n.buses.index.intersection(zonal_ptdf.columns)
n.c.global_constraints.add_flow_based(zonal_ptdf[zones], ram)
```

This sketch drops the virtual hubs of HVDC links. To keep them, see the pitfall on conventions below.

## Try it

The built-in constraint needs the development version of PyPSA.

1. Clone PyPSA and start Jupyter from the clone. [`uv`](https://docs.astral.sh/uv/) installs the development version into a temporary environment:

   ```sh
   git clone --depth 1 https://github.com/PyPSA/PyPSA.git
   cd PyPSA
   uv run --with jupyterlab jupyter lab docs/examples
   ```

2. Open `fbmc-simple-example.ipynb`. Parts 1 to 3 build the domain constraint by hand with `linopy`. They also run with PyPSA v1.4.0, for example on the workshop hub.
3. Go to the appendix of the same notebook. It repeats the example with `add_flow_based`.
4. Change one RAM value and solve again. Compare `n.buses_t.net_position` and `n.global_constraints_t.mu_ram`.
5. Open `fbmc-building-domain.ipynb` to compute a domain from a nodal grid: nodal PTDF, generation shift keys, zonal PTDF, CNEC selection, RAM, N-1.

## Pitfalls

- **Two net position conventions.** In PyPSA, the net position of a zone includes the flow on its HVDC links. JAO files and the Core methodology use *virtual hubs*: the net position is generation minus load, and each link end has its own hub column. Both describe the same domain, but the link columns differ. The [user guide](https://docs.pypsa.org/latest/user-guide/optimization/global-constraints/#flow-based-market-coupling) gives the conversion.
- **No free lines inside the domain.** A line or an unlimited link between two flow-based zones lets power bypass the domain. Remove them or model them as link columns.
- **Zone names must match bus names.** The method fails if a PTDF column is not a bus or link of the network.
- **Prices are still zonal.** A binding CNEC splits zone prices. `mu_ram` tells which line is the cause.
- **The domain is an input.** PyPSA does not compute base flows, safety margins or the 70% minimum margin rule. These are part of the RAM you provide.
- **A domain fits one grid state.** A domain from 2026 does not describe a 2035 grid. For future years, use ERAA domains or build your own.

## Beyond PyPSA-Eur

To derive an own domain from a nodal PyPSA-Eur network:

```python
sub = n.sub_networks.obj.iloc[0]
sub.calculate_PTDF()            # nodal PTDF, released
sub.calculate_BODF()            # outage factors for N-1, released

# open pull request #1932, the name may still change
zonal_ptdf = sub.calculate_zonal_PTDF(node_to_zone, gsk="capacity")
```

The generation shift key (GSK) states how a zone's export spreads over its nodes. It is a modelling choice, and the domain depends on it. PyPSA has no helper for the RAM. A simple start is the line rating times a fixed share, for example `0.7 * s_nom`, for both directions.

## Resources

- PyPSA example: [Flow-Based Market Coupling](https://docs.pypsa.org/latest/examples/fbmc-simple-example/)
- PyPSA example: [Determining Flow-Based Domains](https://docs.pypsa.org/latest/examples/fbmc-building-domain/)
- PyPSA user guide: [formulation](https://docs.pypsa.org/latest/user-guide/optimization/global-constraints/#flow-based-market-coupling) and [data layout](https://docs.pypsa.org/latest/user-guide/components/global-constraints/#flow-based-domain)
- PyPSA example: [Redispatch after a zonal market](https://docs.pypsa.org/latest/examples/scigrid-redispatch/), see also the [redispatch block](redispatch.md)
- [Clustering and the NTC problem](clustering-ntc.md) for the simpler alternatives to a flow-based domain
