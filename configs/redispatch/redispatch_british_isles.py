"""
Two-stage redispatch on the British Isles example network.

Stage 1 clears a market with one bus per country. Stage 2 moves the market
schedule on the full grid until all line limits hold.

Usage: python redispatch_british_isles.py british_isles_grid.nc

Tested with PyPSA v1.4.0 and HiGHS. Runs in about two minutes.
"""

import logging
import sys

import pandas as pd
import pypsa
import xarray as xr

logger = logging.getLogger(__name__)

NTC = 1000.0  # MW between Great Britain and Ireland, an assumption
PENALTY = 300.0  # EUR/MWh on every MWh moved, above the marginal cost spread
BIDS = {"up": 0.1, "down": 0.1}  # EUR/MWh, default for all units
CURTAIL_LAST = {"onwind": 34.6, "offwind-ac": 34.6, "solar": 34.6, "ror": 34.6}
SHEDDING = "load"  # carrier of the load shedding generators
SHEDDING_COST = (
    12000.0  # EUR/MWh in the redispatch run, so that moving plants comes first
)


def market_network(n: pypsa.Network, ntc: float) -> pypsa.Network:
    """
    Move all units to one bus per country and link the countries.

    Parameters
    ----------
    n : pypsa.Network
        Nodal network.
    ntc : float
        Trade limit between the two countries in MW.

    Returns
    -------
    pypsa.Network
        Market network with the same units under the same names.
    """
    zones = n.buses.country
    m = n.copy()
    for c in ["Line", "Transformer", "Link"]:
        m.remove(c, m.components[c].static.index)
    m.add("Bus", zones.unique(), carrier="AC")
    for c in ["Generator", "Load", "StorageUnit"]:
        static = m.components[c].static
        static["bus"] = static.bus.map(zones)
    m.remove("Bus", n.buses.index)
    m.add("Link", "GB-IE", bus0="GB", bus1="IE", p_nom=ntc, p_min_pu=-1)
    return m


def redispatch(
    n: pypsa.Network,
    m: pypsa.Network,
    bids: pd.DataFrame,
    penalty: float,
    **kwargs,
) -> pypsa.Network:
    """
    Redispatch the market schedule of ``m`` on the nodal network ``n``.

    Parameters
    ----------
    n : pypsa.Network
        Nodal network.
    m : pypsa.Network
        Solved market network with the same generators and storage units.
    bids : pd.DataFrame
        Columns "up" and "down" in EUR/MWh, one row per generator that takes
        part. All other generators keep their market schedule.
    penalty : float
        Volume penalty in EUR/MWh on top of all bids.
    **kwargs
        Passed to ``n.optimize``.

    Returns
    -------
    pypsa.Network
        Solved nodal network with the final dispatch.
    """
    r = n.copy()
    shedding = r.generators.index[r.generators.carrier == SHEDDING]
    r.generators.loc[shedding, "marginal_cost"] = SHEDDING_COST
    final_levels = m.storage_units_t.state_of_charge.iloc[[-1]]
    r.storage_units_t.state_of_charge_set = final_levels.reindex(r.snapshots)

    def add_bids(r: pypsa.Network, sns: pd.Index) -> None:
        model = r.model
        units = bids.index.rename("name")
        frozen = r.generators.index.difference(units).rename("name")
        market = xr.DataArray(m.generators_t.p.loc[sns], dims=["snapshot", "name"])
        p = model["Generator-p"]

        # units without a bid keep their market schedule
        model.add_constraints(
            p.sel(name=frozen) == market.sel(name=frozen), name="frozen"
        )

        # final = market + up - down
        planned = market.sel(name=units)
        up = model.add_variables(0, coords=planned.coords, name="up")
        down = model.add_variables(0, coords=planned.coords, name="down")
        model.add_constraints(p.sel(name=units) - up + down == planned, name="bids")

        # storage may move without a bid, but ends at its market level
        storage = xr.DataArray(m.storage_units_t.p.loc[sns], dims=["snapshot", "name"])
        shift = model["StorageUnit-p_dispatch"] - model["StorageUnit-p_store"] - storage

        # bids and penalty steer the solution; they are not payments
        weights = xr.DataArray(r.snapshot_weightings.objective.loc[sns])
        up_cost = xr.DataArray(bids.up + penalty)
        down_cost = xr.DataArray(bids.down + penalty)
        model.objective += (weights * (up_cost * up + down_cost * down)).sum()

        # changes balance in each country and hour, so the exchange stays as sold
        country = r.buses.country
        gens = units.groupby(r.generators.bus[units].map(country))
        stores = r.storage_units.index.groupby(r.storage_units.bus.map(country))
        for a, members in gens.items():
            moved = (up - down).sel(name=members).sum("name")
            moved += shift.sel(name=stores[a]).sum("name")
            model.add_constraints(moved == 0, name=f"exchange-{a}")

    r.optimize(extra_functionality=add_bids, **kwargs)
    return r


def main(path: str) -> None:
    n = pypsa.Network(path)
    solver = {"solver_name": "highs"}

    # nodal benchmark: the cheapest dispatch that respects the grid
    nodal = n.copy()
    nodal.optimize(**solver)

    m = market_network(n, NTC)
    m.optimize(**solver)

    carrier = n.generators.carrier
    bids = pd.DataFrame(BIDS, index=n.generators.index)
    bids["down"] = carrier.map(CURTAIL_LAST).fillna(bids.down)
    shedding = n.generators.index[carrier == SHEDDING]

    r = redispatch(n, m, bids, PENALTY, **solver)

    moved = (r.generators_t.p - m.generators_t.p).drop(columns=shedding)
    up = moved.clip(lower=0).sum().sum() / 1e3
    down = -moved.clip(upper=0).sum().sum() / 1e3
    renewable = carrier.index[carrier.isin(CURTAIL_LAST)]
    curtailed = -moved[renewable].clip(upper=0).sum().sum() / 1e3
    shed = r.generators_t.p[shedding].sum().sum() / 1e3
    cost = (r.statistics.opex().sum() - m.statistics.opex().sum()) / 1e6

    logger.info(
        "Operating cost: market %.1f, nodal %.1f, after redispatch %.1f million EUR",
        m.statistics.opex().sum() / 1e6,
        nodal.statistics.opex().sum() / 1e6,
        r.statistics.opex().sum() / 1e6,
    )
    logger.info(
        "Redispatch: %.0f GWh up, %.0f GWh down, of which %.0f GWh curtailed",
        up,
        down,
        curtailed,
    )
    storage = (r.storage_units_t.p - m.storage_units_t.p).sum().sum() / 1e3
    logger.info("Net change of storage output: %.0f GWh", storage)
    logger.info("Load shedding after redispatch: %.1f GWh", shed)
    logger.info("Redispatch cost: %.1f million EUR", cost)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    main(sys.argv[1])
