# Power flow and network losses

This page shows how to set the loss approximation for AC lines in PyPSA-Eur v2026.11.1 and how to read losses from a solved network. We recommend the secant model, which is the default.

:::{iframe} ../power-flow-losses.pdf
:width: 100%
:title: Power flow and network losses slides
:::

## Configuration

Losses on AC lines are one setting under `solving: options`. It accepts `false`, `true` or a dictionary that is passed to PyPSA.

| `transmission_losses` | Meaning | Use |
|---|---|---|
| `false` | No losses | Fast first runs |
| `{mode: secants, atol: 15, rtol: 0.5}` | PyPSA-Eur default: coarse secants | Planning studies |
| `{mode: secants, atol: 1, rtol: 0.1}` | PyPSA default (`true`): fine secants | Loss studies |
| `{mode: tangents, segments: 3}` | Behaviour before v2026.11.0 | Comparison with old results |

A dispatch model of Germany for a loss study:

```{literalinclude} ../configs/power-flow-losses.yaml
:language: yaml
```

In your own PyPSA model, the same dictionary is an argument: `n.optimize(transmission_losses={"mode": "secants", "atol": 1, "rtol": 0.1})`.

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
   print(f"losses: {total / 1e3:.0f} GWh, {total / load:.2%} of load")
   ```

3. Change `run: name` and solve again with the coarse default (`atol: 15`, `rtol: 0.5`), then with `transmission_losses: false`. Compare total losses, the objective and the solve time. The [workflow page](workflow.md) shows how to run such variants as scenarios.

Losses of a few megawatts sit next to flows of a few thousand megawatts. Report losses as sums over lines and hours, and tighten the tolerances only as far as the total still changes. General advice on conditioning is on the [solving page](solving.md).

## Pitfalls

- **Losses counted twice.** The ENTSO-E load already contains grid losses, and the model adds its own. Lower the load with `load: scaling_factor`, or state the double counting.
- **Losses as a sink.** In hours with surplus energy, the model can raise losses above the parabola to dump energy. Check hours with curtailment.
- **Only what is modelled.** The result covers AC lines at the modelled voltage levels, and clustered lines are equivalents of many real lines. For a loss study, use many nodes. With secants, check that your PyPSA version includes the fix in [PyPSA #2258](https://github.com/PyPSA/PyPSA/pull/2258).

## Resources

- [PyPSA user guide: linear loss approximation](https://docs.pypsa.org/latest/user-guide/optimization/power-flow/)
- [PyPSA #1495](https://github.com/PyPSA/PyPSA/pull/1495): design of the secant approximation
- [PyPSA-Eur #2301](https://github.com/PyPSA/pypsa-eur/pull/2301): secants become the default in PyPSA-Eur
- Neumann, F., Hagenmeyer, V., & Brown, T. (2022). [Assessments of linear power flow and transmission loss approximations in coordinated capacity expansion problems](https://doi.org/10.1016/j.apenergy.2022.118859). Applied Energy, 314, 118859.
