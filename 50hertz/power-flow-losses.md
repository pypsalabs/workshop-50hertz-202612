# Power flow and network losses

:::{div}
:class: block-meta
**Question:** How do I calculate grid losses in Germany with PyPSA-Eur, and which loss settings make sense?<br>
**Status:** Secant-based losses are in PyPSA since v1.1.0 and are the default in PyPSA-Eur since v2026.11.0. This page assumes that the fix in [PyPSA #2258](https://github.com/PyPSA/PyPSA/pull/2258) (open) is installed.
:::

:::{iframe} ../power-flow-losses.pdf
:width: 100%
:title: Power flow and network losses slides
:::

## Configuration

Losses on AC lines are one setting. It accepts `false`, `true` or a dictionary that is passed to PyPSA.

| Setting | Meaning | Use |
|---|---|---|
| `false` | No losses | Fast first runs |
| `{mode: secants, atol: 15, rtol: 0.5}` | PyPSA-Eur default: coarse secants | Planning studies |
| `true` or `{mode: secants, atol: 1, rtol: 0.1}` | PyPSA default: fine secants | Loss studies |
| `{mode: tangents, segments: 3}` | Behaviour before v2026.11.0 | Comparison with old results |

An integer such as `transmission_losses: 2` is deprecated. It was the number of tangents.

A dispatch model of Germany for a loss study:

```{literalinclude} ../configs/power-flow-losses.yaml
:language: yaml
```

## Try it

Before you start, predict: will the tight setting give higher or lower total losses than the default? Secants lie above the parabola, so a coarser approximation overestimates more.

1. Use PyPSA-Eur v2026.11.1 and copy `power-flow-losses.yaml` into `config/`.
2. Solve the model. The first run also downloads the input data.

   ```sh
   pixi run snakemake -call solve_networks --configfile config/power-flow-losses.yaml
   ```

3. Read the losses from the solved network.

   ```python
   import pypsa

   n = pypsa.Network("results/losses-de/networks/solved_2025.nc")

   losses = n.lines_t.p0 + n.lines_t.p1  # MW per line and snapshot
   weights = n.snapshot_weightings.generators
   total = losses.mul(weights, axis=0).sum().sum()  # MWh
   load = n.loads_t.p_set.mul(weights, axis=0).sum().sum()
   print(f"losses: {total / 1e3:.0f} GWh, {total / load:.2%} of load")
   ```

4. Change `run: name` and the tolerances to the PyPSA-Eur default (`atol: 15`, `rtol: 0.5`), then to `transmission_losses: false`. Compare total losses, the objective and the solve time in `results/<run>/logs/solve_network/`.
5. Plot `losses.sum(axis=1)` against the wind feed-in. Losses should peak in hours with high north-south transport.

To run the three variants side by side, use the scenario management on the [workflow page](workflow.md).

## Large flows and small losses

The losses of one line are a few megawatts, next to flows of a few thousand megawatts. Three points keep this numerically safe:

- **The model stays in megawatts.** The secant slopes are $r (a + b)$ in per-unit terms. They are small but not tiny, because the corners $a$ and $b$ are in megawatts. `atol` sets the smallest step, so a larger `atol` also removes the smallest coefficients.
- **Do not chase single megawatts.** With interior point and no crossover, values below the solver tolerance are noise. Report losses as sums over lines and hours, not per line and hour.
- **Tighten tolerances only as far as the result changes.** Run `atol: 15`, `5` and `1`. Stop when the total loss stops moving. Each step adds rows: the PyPSA-Eur pull request measured about 10% more rows with the coarse default.

General advice on solver settings and scaling is on the [solving page](solving.md).

## Pitfalls

- **Losses counted twice.** The ENTSO-E load already contains grid losses. The model adds its own. Lower the load with `load: scaling_factor`, or state the double counting when you report results.
- **Losses as a sink.** The secants bound the losses from below only. In hours with surplus energy and zero or negative prices, the model can raise losses above the parabola to dump energy. Check hours with curtailment.
- **Only modelled voltage levels.** With the default grid, the result covers 220 kV and above. It is not the loss of the whole grid.
- **Clustering changes resistances.** Clustered lines are equivalents of many real lines. For a loss study of Germany, use many nodes in Germany.
- **Expanded lines.** If the model may expand lines, set `skip_iterations: false`. Otherwise the resistance of an expanded line stays too high and losses are overestimated.
- **Old results.** Before v2026.11.0, tangents were used. They underestimate losses, and lines with a large `s_nom_max` were lossless. In a test run of Europe, total line losses rose from about 69 TWh to about 151 TWh with the secant default ([PyPSA-Eur #2301](https://github.com/PyPSA/pypsa-eur/pull/2301)). Expect your numbers to move.
- **Short lines with secants.** Before [PyPSA #2258](https://github.com/PyPSA/PyPSA/pull/2258), the loss bound could limit the flow on short lines with low resistance. Check that your PyPSA version includes the fix.
- **AC lines only.** The setting covers AC lines. HVDC links have their own loss model.

## Beyond PyPSA-Eur

In your own PyPSA model, the same options are arguments of `n.optimize()`:

```python
n.optimize(transmission_losses=True)  # secants, atol=1 MW, rtol=0.1
n.optimize(transmission_losses={"mode": "secants", "atol": 1, "rtol": 0.1, "max_segments": 20})
n.optimize(transmission_losses={"mode": "tangents", "segments": 3})
```

To check the linear result, run a non-linear power flow with `n.pf()` on the optimised dispatch and compare the losses. The paper below does this for all formulations.

## Resources

- [PyPSA user guide: linear loss approximation](https://docs.pypsa.org/latest/user-guide/optimization/power-flow/) with the formulas for secants and tangents
- [PyPSA #1495](https://github.com/PyPSA/PyPSA/pull/1495): design of the secant approximation and derivation of the error bounds
- [PyPSA-Eur #2301](https://github.com/PyPSA/pypsa-eur/pull/2301): secants become the default in PyPSA-Eur
- [PyPSA-Eur configuration: `solving`](https://pypsa-eur.readthedocs.io/en/latest/configuration/#solving_cf)
- Neumann, F., Hagenmeyer, V., & Brown, T. (2022). [Assessments of linear power flow and transmission loss approximations in coordinated capacity expansion problems](https://doi.org/10.1016/j.apenergy.2022.118859). Applied Energy, 314, 118859. Compared with AC power flow, the flow error (RMSE) falls from 1468 MW for a transport model to 60 MW for linearised power flow with losses and updated impedances. Without losses, grid expansion is overestimated by up to 20%.
