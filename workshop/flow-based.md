# Flow-based market coupling

This page shows how to add a flow-based domain to a zonal PyPSA network and where such domains come from. The feature is merged in PyPSA ([#2069](https://github.com/PyPSA/PyPSA/pull/2069)) but not yet released, and PyPSA-Eur has no setting for it.

:::{iframe} ../flow-based.pdf
:width: 100%
:title: Flow-based market coupling slides
:::

## Code

The network has one bus per zone and no lines or links between the zones of the domain.

```python
import pandas as pd
import pypsa

n = pypsa.Network("zonal.nc")

# one row per critical line and outage (CNEC), one column per zone bus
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

- A time-varying domain uses a `(snapshot, CNEC)` index for `zonal_ptdf` and a snapshot by CNEC table for `ram`. A `ram` of `NaN` drops the CNEC in that snapshot.
- Several domains sit side by side with `add_flow_based(..., domain="Nordic")`.
- An HVDC link is one more column, named after the `Link`.

## Where domains come from

| Source | Scope | File layout |
|---|---|---|
| [JAO publication tool](https://publicationtool.jao.eu/core/) | Core region, day-ahead, one domain per hour | CSV with `;`. Columns `Ptdf_<hub>`, `Ram`, `Presolved`, `Id` |
| [ERAA](https://www.entsoe.eu/eraa/) | Core and Nordic, future target years | Excel. One PTDF and one RAM sheet per year, one RAM column per season |
| Own capacity calculation | Any | A table with CNEC rows, zone columns and a RAM |

Importers for these formats are planned. Until then, read the file with pandas. A sketch for a JAO file (check the column names of your download):

```python
df = pd.read_csv("finalComputation.csv", sep=";")
df = df[df["Presolved"]].set_index("Id")

zonal_ptdf = df.filter(regex="^Ptdf_").rename(columns=lambda c: c.removeprefix("Ptdf_"))
zones = n.buses.index.intersection(zonal_ptdf.columns)
n.c.global_constraints.add_flow_based(zonal_ptdf[zones], df["Ram"])
```

To derive an own domain from a nodal network, `sub.calculate_PTDF()` and `sub.calculate_BODF()` give the nodal factors. A helper for zonal PTDFs with generation shift keys is an open pull request ([#1932](https://github.com/PyPSA/PyPSA/pull/1932)). The margins remain your input.

## Try it

1. Clone PyPSA and start Jupyter with the development version. [`uv`](https://docs.astral.sh/uv/) installs it into a temporary environment:

   ```sh
   git clone --depth 1 https://github.com/PyPSA/PyPSA.git
   cd PyPSA
   uv run --with jupyterlab jupyter lab docs/examples
   ```

2. Open `fbmc-simple-example.ipynb`. Parts 1 to 3 build the constraint by hand with `linopy` and also run with PyPSA v1.4.0, for example on the workshop hub. The appendix repeats the example with `add_flow_based`.
3. Change one RAM value and solve again. Compare `n.buses_t.net_position` and `n.global_constraints_t.mu_ram`.
4. Open `fbmc-building-domain.ipynb` to compute a domain from a nodal grid.

## Pitfalls

- **Two net position conventions.** In PyPSA, the net position of a zone includes the flow on its HVDC links. JAO files use virtual hubs: each link end has its own column. The [user guide](https://docs.pypsa.org/latest/user-guide/optimization/global-constraints/#flow-based-market-coupling) gives the conversion. The sketch above drops the virtual hubs.
- **No free lines inside the domain.** A line or an unlimited link between two flow-based zones lets power bypass the domain.
- **JAO and ERAA files need filtering.** Keep only JAO rows with `Presolved` true and index by `Id`, because line names repeat. In ERAA files, an empty RAM means the CNEC is not part of that season.
- **A domain fits one grid state.** For future years, use ERAA domains or build your own.

## Resources

- PyPSA examples: [Flow-Based Market Coupling](https://docs.pypsa.org/latest/examples/fbmc-simple-example/) and [Determining Flow-Based Domains](https://docs.pypsa.org/latest/examples/fbmc-building-domain/)
- PyPSA user guide: [formulation](https://docs.pypsa.org/latest/user-guide/optimization/global-constraints/#flow-based-market-coupling) and [data layout](https://docs.pypsa.org/latest/user-guide/components/global-constraints/#flow-based-domain)
- [Clustering and the NTC problem](clustering-ntc.md) for the simpler alternatives
- [Redispatch](redispatch.md) for the step after the market run
