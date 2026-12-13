"""Unit-level coal and lignite plants in Germany from the Beyond Fossil Fuels database."""

import sys

import powerplantmatching as pm

df = pm.data.BEYONDCOAL().powerplant.convert_country_to_alpha2()
df = df.query("Country == 'DE' and DateIn < 2026 and not DateOut <= 2025")
df.to_csv(sys.argv[1])
