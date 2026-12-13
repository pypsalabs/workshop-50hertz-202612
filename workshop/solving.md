# Solver settings and numerical conditioning

:::{div}
:class: block-meta
**Question:** How do I cut solver times with HiGHS, and does `include_objective_constant=False` help?<br>
**Status:** Solver presets and the rolling horizon are in PyPSA-Eur v2026.11.1, which also excludes the objective constant. Numerical scaling ([PyPSA #2052](https://github.com/PyPSA/PyPSA/pull/2052)) is merged but not yet released. GPU solvers are an outlook.
:::

:::{iframe} ../solving.pdf
:width: 100%
:title: Solver settings slides
:::

## Configuration

Use this file on top of your own configuration. Later files override earlier ones.

```{literalinclude} ../configs/solving.yaml
:language: yaml
```

The three HiGHS presets:

| Preset | Algorithm | Use |
|---|---|---|
| `highs-default` | Interior point, no crossover | Large linear models |
| `highs-simplex` | Simplex | Small models, exact corner solutions |
| `highs-hipo` | HiPO, a newer interior point method that uses many cores | Large models; needs the package `highspy-extras` |

## Try it

1. Solve your model with the file above.

   ```sh
   pixi run snakemake -call solve_networks --configfile config/config.yaml config/solving.yaml
   ```

2. Open the solver log in `results/<run>/logs/solve_network/`. HiGHS prints the coefficient ranges of the matrix, costs, bounds and right-hand side at the start. Note the smallest and largest value of each.
3. Change one setting, set a new `run: name` and solve again. Good first tests are `noisy_costs: false` and `transmission_losses: false`. Compare the ranges, the iterations and the time.
4. Find the cause of an extreme value. Build the model without solving it and look at the largest and smallest coefficients:

   ```python
   import numpy as np
   import pypsa

   n = pypsa.Network("resources/<run>/networks/composed_2025.nc")
   n.set_snapshots(n.snapshots[:168])
   m = n.optimize.create_model(include_objective_constant=False)

   A = m.matrices.A
   print(np.abs(A.data).min(), np.abs(A.data).max())
   ```

5. Check whether HiPO runs: set `options: highs-hipo` and read the first lines of the solver log. `Running HiPO` means it does. `The HiPO solver was requested ... features are unavailable: amd, blas, metis, rcm` means HiGHS fell back to another algorithm.

## Does `include_objective_constant=False` help?

Yes. With the constant, PyPSA adds one fixed variable with a very large value to the problem: the capital cost of all existing capacity. Without it, the problem is better conditioned.

- **PyPSA-Eur v2026.11.0 and later:** nothing to do. `solve_network.py` always sets it to `False` ([#2455](https://github.com/PyPSA/pypsa-eur/pull/2455)).
- **Older PyPSA-Eur versions:** add `model_kwargs["include_objective_constant"] = False` in `scripts/solve_network.py`, if your PyPSA version has the argument.
- **Own PyPSA models:** `n.optimize(include_objective_constant=False)`. This will be the default in PyPSA 2.0.

The reported objective then excludes the cost of existing assets. Use `n.statistics.capex() + n.statistics.opex()` for total system costs.

## Rules of thumb for conditioning

- **Keep numbers close to 1.** Aim for a range of matrix coefficients below about six orders of magnitude.
- **Avoid tiny values.** `clip_p_max_pu: 0.01` removes availabilities below 1%. Do the same for efficiencies and costs in your own data.
- **Avoid huge penalties.** A load shedding cost of 100 000 EUR/MWh next to fuel costs of 30 EUR/MWh widens the cost range. Use a value just high enough to be the last resort.
- **Avoid huge bounds.** Use `inf` for "no limit", not `1e9`.
- **Break ties.** Many identical plants make the problem degenerate. `noisy_costs: true` adds small random differences.
- **Match units.** Tonnes of CO₂ next to megawatt hours is fine. Kilotonnes next to megawatt hours is not.

## Next: numerical scaling in PyPSA

The development version of PyPSA can hand the solver other units than megawatts and euros. Results come back in the original units.

```python
n.buses.static["scaling"] = 1e-4               # solver works in 10 GW
n.global_constraints.static["scaling"] = 1e-6
n.optimize(objective_scaling=2e-3)             # solver works in 500 EUR
```

In the benchmark of the pull request (sector-coupled PyPSA-Eur with 39 nodes, 120 snapshots, Gurobi barrier), the unscaled model took 264 s and stopped at a suboptimal point. With these factors it took 144 s and was optimal in all three runs.

To try it in PyPSA-Eur, set the factors in `scripts/solve_network.py` before the model is built. This is a sketch and not tested: it needs the development version of PyPSA and linopy v0.10 or later.

```python
n.buses["scaling"] = 1e-4
n.global_constraints["scaling"] = 1e-6
model_kwargs["objective_scaling"] = 2e-3
```

The factors must be set before the model is built. `custom_extra_functionality` runs after that, so it is too late for bus factors. Constraints that you add there are not scaled automatically.

## Outlook: GPU solvers

No hands-on here. This is where development is heading.

- **Method.** Interior point methods factorise a large matrix. First-order methods such as PDLP only multiply the matrix with vectors, which a GPU does very fast. They need many more iterations and reach a lower accuracy.
- **Open-source solvers.** linopy supports [cuPDLPx](https://github.com/PyPSA/linopy/pull/516) and, since v0.10.0, NVIDIA [cuOpt](https://github.com/PyPSA/linopy/pull/909). Both need Linux and an NVIDIA GPU. cuOpt offers PDLP and a GPU barrier method.
- **PyPSA-Eur.** v2026.11.1 has the presets `copt-gpu` and `xpress-gpu`, which need commercial licences. There is no preset for the open GPU solvers yet.
- **First experience at PyPSA Labs (preliminary).** On dispatch and redispatch models of a 2030 system, cuOpt on one data-centre GPU solved faster than Gurobi barrier on CPU, with objectives that agreed closely. This held only for well-conditioned models. Small random costs on generators, links and storage were needed for convergence, and they also change the CPU result slightly. Some dispatch results violated constraints by 1 to 2%. cuPDLPx at the same tolerance was slower than Gurobi barrier.
- **What it means for you.** Good conditioning pays twice: it speeds up HiGHS today and it is a precondition for GPU solvers later.

## Pitfalls

- **Rolling horizon and storage.** In this mode, storage is not cyclic and starts empty. Seasonal storage and reservoirs cannot plan beyond one window. Choose `horizon` longer than the longest storage cycle that matters, or give long-term storage a target level.
- **`horizon` counts snapshots.** With 3-hourly data, 168 snapshots are three weeks.
- **`highs-hipo` needs an extra package.** HiPO depends on libraries under the Apache licence, which ship separately as `highspy-extras` (`pip install "highspy[extras]"`). Without it, HiGHS v1.15.1 logs an error and solves with another algorithm, so the run still ends as optimal. This is the case in the pixi environment of v2026.11.1. We tested HiPO with `highspy[extras]` v1.15.1 and v1.16.1 from PyPI; adding it to the pixi environment is untested.
- **No crossover means an interior solution.** Dispatch can be spread over equal plants, and values can be slightly off their bounds. For prices and totals this is fine.
- **Looser tolerances are not free.** They speed up the solve but add noise to small values such as losses and shadow prices.
- **Random noise changes results slightly.** Keep `seed` fixed when you compare runs.

## Resources

- [PyPSA-Eur configuration: `solving`](https://pypsa-eur.readthedocs.io/en/latest/configuration/#solving_cf)
- [PyPSA user guide: numerical scaling](https://docs.pypsa.org/latest/user-guide/optimization/numerical-scaling/) (development version)
- [PyPSA #2052](https://github.com/PyPSA/PyPSA/pull/2052): numerical scaling, with [benchmarks](https://github.com/PyPSA/PyPSA/pull/2052#issuecomment-6518961875)
- [PyPSA-Eur #2455](https://github.com/PyPSA/pypsa-eur/pull/2455): objective constant excluded
- [PyPSA example: rolling horizon](https://docs.pypsa.org/latest/examples/rolling-horizon/)
- [HiGHS options](https://ergo-code.github.io/HiGHS/dev/options/definitions/)
- [linopy #909](https://github.com/PyPSA/linopy/pull/909): cuOpt support, with installation requirements and known limits
