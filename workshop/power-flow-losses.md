# Power flow and network losses

This page shows how to set the loss approximation for AC lines in PyPSA-Eur v2026.11.1 and how to read losses from a solved network. We recommend the secant model, which is the default. The power flow and loss formulations are compared by {cite:t}`neumann2022`.

:::{iframe} ../power-flow-losses.pdf
:width: 100%
:title: Power flow and network losses slides
:::

## Configuration

Losses on AC lines are one setting under `solving: options`. It accepts `false`, `true` or a dictionary that is passed to PyPSA.

::::{tab-set}
:::{tab-item} Coarse secants (default)
```yaml
solving:
  options:
    transmission_losses:
      mode: secants
      atol: 15
      rtol: 0.5
```
:::
:::{tab-item} Fine secants
```yaml
solving:
  options:
    transmission_losses:
      mode: secants
      atol: 1      # the PyPSA default, same as "transmission_losses: true"
      rtol: 0.1
```
:::
:::{tab-item} No losses
```yaml
solving:
  options:
    transmission_losses: false
```
:::
:::{tab-item} Tangents
```yaml
solving:
  options:
    transmission_losses: 3   # three tangents, the behaviour before v2026.11.0
```
:::
::::

A dispatch model of Germany for a loss study:

```{literalinclude} ../configs/power-flow-losses.yaml
:language: yaml
```

## Try it

1. Copy `power-flow-losses.yaml` into `config/` of a PyPSA-Eur v2026.11.1 checkout and solve the model.

   ```sh
   pixi run snakemake -call solve_networks --configfile config/power-flow-losses.yaml
   ```

2. Read the losses from the solved network.

   ```python
   import pypsa

   n = pypsa.Network("results/losses-de/networks/solved_2025.nc")

   losses = n.lines_t.p0 + n.lines_t.p1  # MW per line and snapshot
   weights = n.snapshot_weightings.generators
   total = losses.mul(weights, axis=0).sum().sum()  # MWh
   load = n.loads_t.p_set.mul(weights, axis=0).sum().sum()
   share = total / load
   ```

3. Change `run: name` and solve again with the coarse default (`atol: 15`, `rtol: 0.5`), then with `transmission_losses: false`. Compare total losses, the objective and the solve time. The [workflow page](workflow.md) shows how to run such variants as scenarios.

Report losses as sums over lines and hours, and tighten the tolerances only as far as the total still changes.

## Pitfalls

- **Only what is modelled.** The result covers AC lines at the modelled voltage levels, and clustered lines are equivalents of many real lines. For a loss study, use many nodes.
- **Secants need a recent PyPSA.** Check that your version includes the fix in [PyPSA #2258](https://github.com/PyPSA/PyPSA/pull/2258).

## Resources

- [PyPSA user guide: linear loss approximation](https://docs.pypsa.org/latest/user-guide/optimization/power-flow/)
- [PyPSA #1495](https://github.com/PyPSA/PyPSA/pull/1495): design of the secant approximation
- [PyPSA-Eur #2301](https://github.com/PyPSA/pypsa-eur/pull/2301): secants become the default in PyPSA-Eur
