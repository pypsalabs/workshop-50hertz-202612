# Past and future developments of PyPSA and PyPSA-Eur

This page collects recent changes in PyPSA and PyPSA-Eur, the configuration keys that changed with them, and what is planned next.

:::{iframe} ../developments.pdf
:width: 100%
:title: Developments slides
:::

:::{important} PyPSA User Survey 2026
The survey helps to decide what is built next. It takes 10 to 15 minutes and is open until 20 December 2026: [pypsa.org/survey](https://pypsa.org/survey).
:::

## Recent changes to configuration keys

A config written for an older version may contain keys that are no longer read. PyPSA-Eur ignores most of them without an error and uses the default, for example the `scenario` block. A few raise an error, for example `snapshots: inclusive`. The [migration guide](https://pypsa-eur.readthedocs.io/en/latest/migration/) has the full list; these are the five most relevant changes.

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

**4. Line losses use secants by default (v2026.11.0).** An integer still selects the old tangents, but is deprecated.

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
```

See the page on [power flow and network losses](power-flow-losses.md).

**5. Input data have versions (v2026.02.0, own version files since v2026.08.0).** See the page on [own data](custom-data.md).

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

## Roadmap

- [PyPSA Roadmap](https://pypsa.org/roadmap): planned features and a timeline of shipped features.
- [Project board on GitHub](https://github.com/orgs/PyPSA/projects/15): the issues and pull requests behind the roadmap.

Close to release in PyPSA, after v1.4.0:

| Feature | State | Link |
|---|---|---|
| Flow-based market coupling | merged, not released | [PyPSA #2069](https://github.com/PyPSA/PyPSA/pull/2069), [page](flow-based.md) |
| Numerical scaling | merged, not released | [PyPSA #2052](https://github.com/PyPSA/PyPSA/pull/2052), [page](solving.md) |
| Zonal PTDF with generation shift keys | open | [PyPSA #1932](https://github.com/PyPSA/PyPSA/pull/1932) |
| Topology optimisation: lines and transformers that the optimiser may switch | open | [PyPSA #2268](https://github.com/PyPSA/PyPSA/pull/2268) |

## Modelblocks

Modelblocks move data preparation into shared workflows with their own versions. The first integration is the gas grid block in [PyPSA-Eur #2327](https://github.com/PyPSA/pypsa-eur/pull/2327) (open).

## Resources

- [PyPSA release notes](https://docs.pypsa.org/latest/release-notes/)
- [PyPSA-Eur release notes](https://pypsa-eur.readthedocs.io/en/latest/release_notes/) and [migration guide](https://pypsa-eur.readthedocs.io/en/latest/migration/)
- Check a config against the schema: `pixi run validate-config config/config.yaml`
