"""
Build a custom power plant table for Germany from the Marktstammdatenregister.

The output follows the powerplantmatching column format that PyPSA-Eur expects
in `electricity: custom_powerplants_fn`. Run it inside the PyPSA-Eur pixi
environment from the root of the PyPSA-Eur checkout:

    pixi run python build_custom_powerplants.py data/powerplants_mastr.csv

The first call downloads the Marktstammdatenregister (about 2 GB).
"""

import logging
import sys

import pandas as pd
import powerplantmatching as pm

logger = logging.getLogger(__name__)

FUELTYPES = ["Hard Coal", "Lignite", "Natural Gas", "Oil", "Nuclear", "Bioenergy"]
GAS_TECHNOLOGIES = {
    "Steam Turbine": "CCGT",
    "Combustion Engine": "OCGT",
    "Not Found": "CCGT",
}


def build_custom_powerplants(
    min_capacity: float = 10.0, reference_year: int = 2026
) -> pd.DataFrame:
    """
    Select operating conventional plants in Germany from the Marktstammdatenregister.

    PyPSA-Eur does not apply `electricity: powerplants_filter` or its own
    clean-up steps to custom plants, so they are applied here.

    Parameters
    ----------
    min_capacity : float
        Smallest unit capacity to keep, in MW.
    reference_year : int
        Keep units commissioned before and not retired by this year.

    Returns
    -------
    pd.DataFrame
        Power plants in powerplantmatching format with ISO2 country codes.
    """
    df = pm.data.MASTR().powerplant.convert_country_to_alpha2()

    commissioned = df.DateIn.isna() | (df.DateIn < reference_year)
    operating = df.DateOut.isna() | (df.DateOut > reference_year)
    df = df[(df.Country == "DE") & commissioned & operating]

    # same naming as PyPSA-Eur applies to the powerplantmatching database
    df = df.replace({"Fueltype": {"Solid Biomass": "Bioenergy", "Biogas": "Bioenergy"}})
    is_gas = df.Fueltype == "Natural Gas"
    gas_technology = df.Technology.replace(GAS_TECHNOLOGIES).fillna("CCGT")
    df["Technology"] = df.Technology.mask(is_gas, gas_technology)

    df = df[df.Fueltype.isin(FUELTYPES) & (df.Capacity >= min_capacity)]

    capacity = df.groupby("Fueltype").Capacity.sum().div(1e3).round(1)
    logger.info("Capacity by fuel type (GW):\n%s", capacity.to_string())

    return df.reset_index(drop=True)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    build_custom_powerplants().to_csv(sys.argv[1])
