# Past and future developments of PyPSA and PyPSA-Eur

:::{div}
:class: block-meta
**Question:** What changed in the past year, what must we change in our configs, and what comes next?<br>
**Status:** Slides 1, 2, 4 and 5 show released features (PyPSA v1.4.0, PyPSA-Eur v2026.11.1). Topology optimisation is an open pull request ([PyPSA #2268](https://github.com/PyPSA/PyPSA/pull/2268)). The first modelblock in PyPSA-Eur is an open pull request ([PyPSA-Eur #2327](https://github.com/PyPSA/pypsa-eur/pull/2327)). Slides 3 and 6 show plans.
:::

:::{iframe} ../developments.pdf
:width: 100%
:title: Developments slides
:::

:::{important} PyPSA User Survey 2026
The survey decides what is built next. It takes 10 to 15 minutes and is open until 20 December 2026: [pypsa.org/survey](https://pypsa.org/survey).
:::

## What changed for your configs

An outdated key raises no error in most cases. PyPSA-Eur ignores it and uses the default. Check a config from an older version line by line against this list and the [migration guide](https://pypsa-eur.readthedocs.io/en/latest/migration/).

**1. Wildcards are gone (v2026.09.0).** The `scenario` block is no longer read. File names are fixed: `base`, `simplified`, `clustered`, `composed_{horizon}`, `solved_{horizon}`.

```yaml
# before
scenario:
  clusters: [472]
  opts: [Co2L-3h]
  planning_horizons: [2030]

# now
planning_horizons: [2030]
clustering:
  cluster_network:
    n_clusters: 472
  temporal:
    averaging: 3h
co2_budget:
  upper: ...            # restructured, units changed: see the migration guide
```

**2. Electricity-only models must say so (v2026.09.0).** The model type is a config key, not a target name.

```yaml
# before: snakemake solve_elec_networks
# now:    snakemake solve_networks
sector:
  enabled: false        # the default is true
```

**3. `snapshots: end` is the last snapshot (v2026.11.0).**

```yaml
# before
snapshots:
  start: "2013-01-01"
  end: "2014-01-01"
  inclusive: left

# now
snapshots:
  start: "2013-01-01 00:00"
  end: "2013-12-31 23:00"
```

**4. Line losses use secants by default (v2026.11.0).** Integers are deprecated.

```yaml
# before
solving:
  options:
    transmission_losses: 2

# now (default)
solving:
  options:
    transmission_losses:
      mode: secants
      atol: 15
      rtol: 0.5

# old behaviour
    transmission_losses: {mode: tangents, segments: 2}
```

See the block on [power flow and network losses](power-flow-losses.md).

**5. Several custom power plant files (v2026.11.0).**

```yaml
# before: one fixed file data/custom_powerplants.csv
electricity:
  custom_powerplants: true

# now
electricity:
  custom_powerplants: "Country == 'DE'"
  custom_powerplants_fn:
  - data/custom_powerplants.csv
  - data/powerplants_mastr.csv
```

**6. Input data have versions (v2026.02.0, own version files since v2026.08.0).** See the block on [own data](custom-data.md).

```yaml
# before: no control over the data version
# now
data:
  version_files:
  - data/versions.csv
  - data/my_versions.csv
  osm:
    source: archive     # archive | primary | build
    version: "0.8"      # or latest
```

**7. Voltage levels can be kept (v2026.11.0).**

```yaml
clustering:
  simplify_network:
    to_380: false       # default true: map all lines to 380 kV
  cluster_network:
    n_clusters: all     # recommended together with to_380: false
```

See the block on the [OSM grid](osm-grid.md).

**8. The objective has no constant (v2026.11.0).** PyPSA-Eur no longer subtracts the capital cost of existing capacity as a constant. `solving: check_objective: expected_value` is compared with the total system cost and must be updated. See the block on [solving](solving.md).

## Roadmap

- [PyPSA Roadmap](https://pypsa.org/roadmap) lists the planned features and a timeline of shipped features back to the first commit in 2015.
- [PyPSA - Roadmap](https://github.com/orgs/PyPSA/projects/15) is the project board on GitHub. It tracks the issues and pull requests behind the roadmap with their status and priority.
- [PyPSA User Survey 2026](https://pypsa.org/survey) helps to decide what is built next.

Close to release in PyPSA, after v1.4.0:

| Feature | State | Link |
|---|---|---|
| Flow-based market coupling | merged, not released | [PyPSA #2069](https://github.com/PyPSA/PyPSA/pull/2069), [block](flow-based.md) |
| Numerical scaling | merged, not released | [PyPSA #2052](https://github.com/PyPSA/PyPSA/pull/2052), [block](solving.md) |
| Zonal PTDF with generation shift keys | open | [PyPSA #1932](https://github.com/PyPSA/PyPSA/pull/1932) |
| Topology optimisation: lines and transformers that the optimiser may switch | open | [PyPSA #2268](https://github.com/PyPSA/PyPSA/pull/2268) |

Topology optimisation follows phase-shifting transformers (PyPSA v1.3.0) as the next tool for grid operation. The pull request proposes this use:

```python
n.lines.loc[candidates, "committable"] = True
n.optimize()
n.lines_t.status  # 1 closed, 0 open
```

## Modelblocks

Modelblocks are small workflows that prepare one dataset: download, process to your regions, validate against a schema. Each block has its own version. A model plugs the block in instead of keeping its own copy of the code.

- Blocks that PyPSA-Eur plans to use: regions, gas grid, power plants, hydro.
- Steps that PyPSA-Eur plans to offer as blocks: OSM power grid, industry, energy balances.
- The first integration is the gas grid block in [PyPSA-Eur #2327](https://github.com/PyPSA/pypsa-eur/pull/2327) (open).

## Resources

- [PyPSA release notes](https://docs.pypsa.org/latest/release-notes/) and [What's new in PyPSA v1.0](https://docs.pypsa.org/latest/user-guide/v1-guide/)
- [PyPSA-Eur release notes](https://pypsa-eur.readthedocs.io/en/latest/release_notes/) and [migration guide](https://pypsa-eur.readthedocs.io/en/latest/migration/)
- Streamlined workflow: [PyPSA-Eur #1838](https://github.com/PyPSA/pypsa-eur/pull/1838)
- Check a config for removed keys: `pixi run validate-config config/config.yaml`
