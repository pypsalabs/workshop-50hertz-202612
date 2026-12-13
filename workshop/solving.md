# Solver settings and numerical conditioning

This page shows how to set up HiGHS in PyPSA-Eur v2026.11.1, how to improve the numerical conditioning of a model, and what to expect from GPU solvers. Numerical scaling is merged in PyPSA but not yet released.

:::{iframe} ../solving.pdf
:width: 100%
:title: Solver settings slides
:::

## Configuration

```{literalinclude} ../configs/solving.yaml
:language: yaml
```

A preset is a named set of solver options under `solving: solver_options`.

| Preset | Algorithm | Use |
|---|---|---|
| `highs-default` | Interior point, no crossover | Large linear models |
| `highs-simplex` | Simplex | Small models, exact corner solutions |
| `highs-hipo` | HiPO, a newer interior point method that uses many cores | Large models; needs `pip install "highspy[extras]"` |

## Try it

1. Solve your model with the file above on top of your own configuration.

   ```sh
   pixi run snakemake -call solve_networks --configfile config/config.yaml config/solving.yaml
   ```

2. Open the solver log in `results/<run>/logs/solve_network/`. HiGHS prints the coefficient ranges of the matrix, costs, bounds and right-hand side at the start.
3. Change one setting, set a new `run: name` and solve again. Good first tests are `noisy_costs: false` and `transmission_losses: false`. Compare the ranges, the iterations and the time.
4. To find the cause of an extreme value, build the model without solving it:

   ```python
   import numpy as np
   import pypsa

   n = pypsa.Network("resources/<run>/networks/composed_2025.nc")
   n.set_snapshots(n.snapshots[:168])
   m = n.optimize.create_model(include_objective_constant=False)

   A = m.matrices.A
   print(np.abs(A.data).min(), np.abs(A.data).max())
   ```

## Objective constant

With `include_objective_constant=True`, PyPSA adds the capital cost of all existing capacity to the problem as one very large fixed number, which worsens the conditioning. PyPSA-Eur v2026.11.0 and later always set it to `False` ([#2455](https://github.com/PyPSA/pypsa-eur/pull/2455)); in your own PyPSA models, use `n.optimize(include_objective_constant=False)`.

## Numerical scaling

The development version of PyPSA can hand the solver other units than megawatts and euros. Results come back in the original units.

```python
n.buses.static["scaling"] = 1e-4               # solver works in 10 GW
n.global_constraints.static["scaling"] = 1e-6
n.optimize(objective_scaling=2e-3)             # solver works in 500 EUR
```

PyPSA-Eur has no setting for this yet. The factors must be set in `scripts/solve_network.py` before the model is built; `custom_extra_functionality` runs too late.

## GPU solvers

- First-order methods such as PDLP only multiply the matrix with vectors, which a GPU does very fast. They need many iterations and reach a lower accuracy than interior point methods.
- linopy supports the open-source solvers [cuPDLPx](https://github.com/PyPSA/linopy/pull/516) and NVIDIA [cuOpt](https://github.com/PyPSA/linopy/pull/909). PyPSA-Eur has GPU presets for two commercial solvers only (`copt-gpu`, `xpress-gpu`).
- First tests are promising, but only for well-conditioned models, and small constraint violations can remain.
- Good conditioning therefore pays twice: it speeds up HiGHS today and prepares the model for GPU solvers.

## Pitfalls

- **Rolling horizon and storage.** Storage is not cyclic and starts empty. Choose `horizon` longer than the longest storage cycle that matters. `horizon` counts snapshots, not hours.
- **HiPO falls back silently.** Without `highspy-extras`, HiGHS logs an error, solves with another algorithm and still ends as optimal. Look for `Running HiPO` in the log.
- **No crossover means an interior solution.** Dispatch can be spread over equal plants. For prices and totals this is fine.
- **Wide cost ranges.** A load shedding cost far above all other costs widens the range of coefficients. Use a value just high enough to be the last resort.

## Resources

- [PyPSA-Eur configuration: `solving`](https://pypsa-eur.readthedocs.io/en/latest/configuration/#solving_cf)
- [PyPSA user guide: numerical scaling](https://docs.pypsa.org/latest/user-guide/optimization/numerical-scaling/) and [PyPSA #2052](https://github.com/PyPSA/PyPSA/pull/2052)
- [PyPSA example: rolling horizon](https://docs.pypsa.org/latest/examples/rolling-horizon/)
- [HiGHS options](https://ergo-code.github.io/HiGHS/dev/options/definitions/)
- [linopy #909](https://github.com/PyPSA/linopy/pull/909): cuOpt support and its limits
