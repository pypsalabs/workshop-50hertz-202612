# Solver settings and numerical conditioning

This page shows how to set up HiGHS in PyPSA-Eur v2026.11.1 and how to improve the numerical conditioning of a model. Numerical scaling is merged in PyPSA but not yet released.

:::{iframe} ../solving.pdf
:width: 100%
:title: Solver settings slides
:::

## Configuration

```{literalinclude} ../configs/solving.yaml
:language: yaml
```

The preset `highs-default` is the interior point method without crossover. `highs-hipo` selects HiPO, the new interior point solver of the HiGHS team. HiPO needs the package `highspy-extras`, also with HiGHS v1.16, for example through `uv run --with "highspy[extras]" ...`. Check the solver log for `Running HiPO`: without the package, HiGHS solves with another method and still ends as optimal.

## Try it

1. Solve your model with the file above on top of your own configuration.

   ```sh
   pixi run snakemake -call solve_networks --configfile config/config.yaml config/solving.yaml
   ```

2. Open the solver log `results/<run>/logs/solve_network/solver_<year>.log`. HiGHS prints the coefficient ranges of the matrix, costs, bounds and right-hand side at the start.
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

## Numerical conditioning

Two measures beyond the settings above:

- **No objective constant.** With `include_objective_constant=True`, PyPSA adds the capital cost of all existing capacity to the problem as one very large fixed number. PyPSA-Eur v2026.11.0 and later always set it to `False` ([#2455](https://github.com/PyPSA/pypsa-eur/pull/2455)); in your own PyPSA models, use `n.optimize(include_objective_constant=False)`.
- **Scaling.** The development version of PyPSA can hand the solver other units than megawatts and euros. This snippet runs with PyPSA master and linopy v0.10.1. PyPSA-Eur has no setting for it yet, because nobody has added one so far.

```python
n.c.buses.static["scaling"] = 1e-4               # solver works in 10 GW
n.c.global_constraints.static["scaling"] = 1e-6
n.optimize(objective_scaling=2e-3)               # solver works in 500 EUR
```

## Resources

- [PyPSA-Eur configuration: `solving`](https://pypsa-eur.readthedocs.io/en/latest/configuration/#solving_cf)
- [PyPSA user guide: numerical scaling](https://docs.pypsa.org/latest/user-guide/optimization/numerical-scaling/) and [PyPSA #2052](https://github.com/PyPSA/PyPSA/pull/2052)
- [PyPSA example: rolling horizon](https://docs.pypsa.org/latest/examples/rolling-horizon/)
- [HiGHS options](https://ergo-code.github.io/HiGHS/dev/options/definitions/)
