"""Two-stage redispatch on the British Isles example network (PyPSA v1.4.0, HiGHS, about two minutes)."""

# %%
import pandas as pd
import pypsa
import xarray as xr

URL = "https://cloud.pypsalabs.org/s/Md83kHnkmGkfjoi/download/british_isles_grid.nc"
NTC = 1000.0  # MW between Great Britain and Ireland, an assumption
PENALTY = 300.0  # EUR/MWh on every MWh moved, above all marginal costs
BID = 0.1  # EUR/MWh, up and down
CURTAIL_BID = 34.6  # EUR/MWh down, so that renewables are curtailed last
RENEWABLE = ["onwind", "offwind-ac", "solar", "ror"]
SHEDDING_COST = 12000.0  # EUR/MWh, so that moving plants comes first

n = pypsa.Network(URL)
country = n.buses.country

# %% Nodal benchmark: the cheapest dispatch that respects the grid
nodal = n.copy()
nodal.optimize(solver_name="highs")

# %% Market run: all units on one bus per country, one link between the two
m = n.copy()
for c in ["Line", "Transformer", "Link"]:
    m.remove(c, m.components[c].static.index)
m.add("Bus", country.unique(), carrier="AC")
for c in ["Generator", "Load", "StorageUnit"]:
    m.components[c].static["bus"] = m.components[c].static.bus.map(country)
m.remove("Bus", n.buses.index)
m.add("Link", "GB-IE", bus0="GB", bus1="IE", p_nom=NTC, p_min_pu=-1)
m.optimize(solver_name="highs")

# %% Redispatch run: the market schedule on the full grid
r = n.copy()
r.generators.loc[r.generators.carrier == "load", "marginal_cost"] = SHEDDING_COST
# storage may move, but ends at its market level
final_levels = m.storage_units_t.state_of_charge.iloc[[-1]]
r.storage_units_t.state_of_charge_set = final_levels.reindex(r.snapshots)


def add_bids(r, sns):
    model = r.model
    dims = ["snapshot", "name"]
    market = xr.DataArray(m.generators_t.p.loc[sns], dims=dims)
    storage = xr.DataArray(m.storage_units_t.p.loc[sns], dims=dims)

    # final = market + up - down
    up = model.add_variables(0, coords=market.coords, name="up")
    down = model.add_variables(0, coords=market.coords, name="down")
    model.add_constraints(model["Generator-p"] - up + down == market, name="bids")

    # every MWh moved costs its bid plus the penalty
    down_bid = r.generators.carrier.isin(RENEWABLE) * (CURTAIL_BID - BID) + BID
    cost = (BID + PENALTY) * up + (xr.DataArray(down_bid) + PENALTY) * down
    model.objective += cost.sum()

    # changes balance in each country and hour, so the exchange stays as sold
    shift = model["StorageUnit-p_dispatch"] - model["StorageUnit-p_store"] - storage
    gens = r.generators.groupby(r.generators.bus.map(country)).groups
    stores = r.storage_units.groupby(r.storage_units.bus.map(country)).groups
    for c in gens:
        moved = (up - down).sel(name=gens[c]).sum("name")
        moved += shift.sel(name=stores[c]).sum("name")
        model.add_constraints(moved == 0, name=f"exchange-{c}")


r.optimize(extra_functionality=add_bids, solver_name="highs")

# %% Compare: operating cost in million EUR, volumes in GWh
cost = pd.Series(
    {
        k: v.statistics.opex().sum() / 1e6
        for k, v in {"market": m, "nodal": nodal, "redispatch": r}.items()
    }
)
moved = (r.generators_t.p - m.generators_t.p) / 1e3
plants = n.generators.index[n.generators.carrier != "load"]
volume = pd.Series(
    {
        "up": moved[plants].clip(lower=0).sum().sum(),
        "down": -moved[plants].clip(upper=0).sum().sum(),
        "load shed": moved.drop(columns=plants).sum().sum(),
    }
)
print(cost.round(1), volume.round(1), sep="\n")
