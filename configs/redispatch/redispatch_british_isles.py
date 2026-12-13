"""
Two-stage redispatch on the British Isles example network.

Usage: python redispatch_british_isles.py british_isles_grid.nc
"""

import logging
import sys

import pandas as pd
import pypsa
import xarray as xr

logger = logging.getLogger(__name__)

NTC = 1000.0  # MW between Great Britain and Ireland, an assumption
PENALTY = 300.0  # EUR/MWh on every MWh moved, above all marginal costs
BID = 0.1  # EUR/MWh, up and down
CURTAIL_BID = 34.6  # EUR/MWh down, so that renewables are curtailed last
RENEWABLE = ["onwind", "offwind-ac", "solar", "ror"]
SHEDDING_COST = 12000.0  # EUR/MWh, so that moving plants comes first


def market_network(n: pypsa.Network) -> pypsa.Network:
    """Move all units to one bus per country and link the two countries."""
    m = n.copy()
    for c in ["Line", "Transformer", "Link"]:
        m.remove(c, m.components[c].static.index)
    m.add("Bus", n.buses.country.unique(), carrier="AC")
    for c in ["Generator", "Load", "StorageUnit"]:
        static = m.components[c].static
        static["bus"] = static.bus.map(n.buses.country)
    m.remove("Bus", n.buses.index)
    m.add("Link", "GB-IE", bus0="GB", bus1="IE", p_nom=NTC, p_min_pu=-1)
    return m


def redispatch(n: pypsa.Network, m: pypsa.Network) -> pypsa.Network:
    """Move the market schedule of ``m`` on the nodal network ``n``."""
    r = n.copy()
    r.generators.loc[r.generators.carrier == "load", "marginal_cost"] = SHEDDING_COST
    # storage may move, but ends at its market level
    final_levels = m.storage_units_t.state_of_charge.iloc[[-1]]
    r.storage_units_t.state_of_charge_set = final_levels.reindex(r.snapshots)

    def add_bids(r: pypsa.Network, sns: pd.Index) -> None:
        model = r.model
        dims = ["snapshot", "name"]
        market = xr.DataArray(m.generators_t.p.loc[sns], dims=dims)
        storage = xr.DataArray(m.storage_units_t.p.loc[sns], dims=dims)

        # final = market + up - down
        up = model.add_variables(0, coords=market.coords, name="up")
        down = model.add_variables(0, coords=market.coords, name="down")
        model.add_constraints(model["Generator-p"] - up + down == market, name="bids")

        # bids and penalty steer the solution; they are not payments
        down_bid = r.generators.carrier.isin(RENEWABLE) * (CURTAIL_BID - BID) + BID
        cost = (BID + PENALTY) * up + (xr.DataArray(down_bid) + PENALTY) * down
        model.objective += cost.sum()

        # changes balance in each country and hour, so the exchange stays as sold
        shift = model["StorageUnit-p_dispatch"] - model["StorageUnit-p_store"] - storage
        gens = r.generators.groupby(r.generators.bus.map(r.buses.country)).groups
        stores = r.storage_units.groupby(r.storage_units.bus.map(r.buses.country))
        for country in gens:
            moved = (up - down).sel(name=gens[country]).sum("name")
            moved += shift.sel(name=stores.groups[country]).sum("name")
            model.add_constraints(moved == 0, name=f"exchange-{country}")

    r.optimize(extra_functionality=add_bids, solver_name="highs")
    return r


def main(path: str) -> None:
    n = pypsa.Network(path)

    nodal = n.copy()  # benchmark: the cheapest dispatch that respects the grid
    nodal.optimize(solver_name="highs")
    m = market_network(n)
    m.optimize(solver_name="highs")
    r = redispatch(n, m)

    cost = [x.statistics.opex().sum() / 1e6 for x in (m, nodal, r)]
    logger.info("Cost (million EUR): market %.1f, nodal %.1f, redispatch %.1f", *cost)
    plants = n.generators.index[n.generators.carrier != "load"]
    moved = (r.generators_t.p - m.generators_t.p) / 1e3
    up = moved[plants].clip(lower=0).sum().sum()
    down = -moved[plants].clip(upper=0).sum().sum()
    shed = moved.drop(columns=plants).sum().sum()
    logger.info("Volume (GWh): %.0f up, %.0f down, %.1f load shed", up, down, shed)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    main(sys.argv[1])
