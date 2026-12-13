# Stochastic optimisation and risk aversion

:::{div}
:class: block-meta
**Question:** How can one investment plan hold across several possible futures, and how much does it cost to protect against the worst of them?<br>
**Status:** Stochastic optimisation and CVaR are in PyPSA v1.4.0 (since v1.0). PyPSA-Eur v2026.11.1 has no setting for them.
:::

:::{iframe} ../stochastic.pdf
:width: 100%
:title: Stochastic optimisation slides
:::

## Configuration

This block has no PyPSA-Eur configuration. In PyPSA, two calls turn a network into a stochastic problem:

```python
# n is a network with all components added

# 1. scenarios with probabilities: all component data gain a scenario level
n.set_scenarios({"volcano": 0.2, "no_volcano": 0.8})

# 2. make the scenarios differ, here 90% less solar output after an eruption
n.generators_t.p_max_pu.loc[:, ("volcano", "solar")] *= 0.1

# 3. optional: risk aversion with the conditional value at risk (CVaR)
n.set_risk_preference(alpha=0.8, omega=0.5)

n.optimize()
```

The example follows the PyPSA user guide. Set the scenarios after all components are added; they cannot be changed afterwards.

- `alpha` sets how much of the cost tail counts: with 0.8, the most expensive 20% of outcomes.
- `omega` sets the weight of this tail: 0 minimises the expected cost, 1 minimises the tail cost only.

## Try it

1. Open [workshop.pypsalabs.org](https://workshop.pypsalabs.org) and a terminal. Get the PyPSA examples:

   ```sh
   git clone --depth 1 https://github.com/PyPSA/PyPSA.git
   ```

2. Open `PyPSA/docs/examples/stochastic-optimization.ipynb` and run it.
3. Predict first, then check: what happens to the backup capacity when the probability of the rare scenario rises?
4. Add `n.set_risk_preference(alpha=0.9, omega=1)` before the optimisation. Compare the capacities and the cost in each scenario.

## Pitfalls

- **The problem grows with each scenario.** Every scenario adds a full set of operational variables. Combine scenarios with [temporal aggregation](temporal-aggregation.md).
- **Probabilities are an input.** The plan can change a lot with them. Test other probabilities.
- **Two stages only.** All investments are decided before the scenario is known, and all dispatch after. Dispatch under forecast uncertainty and multi-stage problems are on the [PyPSA roadmap](https://pypsa.org/roadmap).
- **A stochastic plan is not a robust plan.** It minimises the expected cost. For protection against the worst case, add CVaR with `omega` near 1 or use robust optimisation.

## Beyond stochastic optimisation

- **Adaptive robust optimisation** finds the worst case inside the model: capacity is invested first, an adversary then picks the worst outage, and dispatch adapts. See Riepin et al. (2022) and the slides [The cost of self-sufficiency](https://github.com/resilient-project/project-material/blob/824db1b733fa5d6cd11deb15bef31d18da6ef95f/slides/20261021_ecemp_2026_resilient_islands.pdf) by Xiong, Riepin and Brown (ongoing work).
- **Near-optimal alternatives** show how far a system design can change for a small cost increase. See the PyPSA guide on [modelling to generate alternatives](https://docs.pypsa.org/latest/user-guide/optimization/modelling-to-generate-alternatives/).

## Resources

- PyPSA user guide: [Stochastic optimisation](https://docs.pypsa.org/latest/user-guide/optimization/stochastic/) and [Risk preferences with CVaR](https://docs.pypsa.org/latest/user-guide/optimization/stochastic/#risk-preferences-with-conditional-value-at-risk-cvar)
- PyPSA examples: [Stochastic optimisation](https://docs.pypsa.org/latest/examples/stochastic-optimization/) and [Forecast errors and the value of foresight](https://docs.pypsa.org/latest/examples/forecast-errors/)
- Pull requests: [New optimisation module and stochastic networks](https://github.com/PyPSA/PyPSA/pull/1154) and [Risk-averse optimisation](https://github.com/PyPSA/PyPSA/pull/1345)
- [RESILIENT project](https://resilient-project.github.io/): open methods for planning energy infrastructure under uncertainty
- Riepin, I., Schmidt, M., Baringo, L., & Müsgens, F. (2022). [Adaptive robust optimization for European strategic gas infrastructure planning](https://doi.org/10.1016/j.apenergy.2022.119686). Applied Energy, 324, 119686.
- Neumann, F., & Brown, T. (2023). [Broad ranges of investment configurations for renewable power systems, robust to cost uncertainty and near-optimality](https://doi.org/10.1016/j.isci.2023.106702). iScience, 26, 106702.
- Rockafellar, R. T., & Uryasev, S. (2002). [Conditional value-at-risk for general loss distributions](https://doi.org/10.1016/S0378-4266(02)00271-6). Journal of Banking & Finance, 26, 1443-1471.
