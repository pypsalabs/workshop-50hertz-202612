# Stochastic optimisation and risk aversion

This page shows how PyPSA finds one investment plan for several scenarios, with optional risk aversion. Both features are in PyPSA v1.4.0; PyPSA-Eur has no setting for them.

:::{iframe} ../stochastic.pdf
:width: 100%
:title: Stochastic optimisation slides
:::

## Usage

```python
# n is a network with all components added

# scenarios with probabilities: all component data gain a scenario level
n.set_scenarios({"volcano": 0.2, "no_volcano": 0.8})

# make the scenarios differ, here 90% less solar output after an eruption
n.generators_t.p_max_pu.loc[:, ("volcano", "solar")] *= 0.1

# optional: risk aversion with the conditional value at risk (CVaR)
n.set_risk_preference(alpha=0.8, omega=0.5)

n.optimize()
```

The example follows the PyPSA user guide. Set the scenarios after all components are added; they cannot be changed afterwards. Every scenario adds a full set of operational variables, so combine scenarios with [temporal aggregation](temporal-aggregation.md).

## Try it

1. Open [workshop.pypsalabs.org](https://workshop.pypsalabs.org) and a terminal. Get the PyPSA examples:

   ```sh
   git clone --depth 1 https://github.com/PyPSA/PyPSA.git
   ```

2. Open `PyPSA/docs/examples/stochastic-optimization.ipynb` and run it.
3. Predict first, then check: what happens to the backup capacity when the probability of the rare scenario rises?
4. Add `n.set_risk_preference(alpha=0.9, omega=1)` before the optimisation. Compare the capacities and the cost in each scenario.

## Resources

- PyPSA user guide: [Stochastic optimisation](https://docs.pypsa.org/latest/user-guide/optimization/stochastic/) and [Risk preferences with CVaR](https://docs.pypsa.org/latest/user-guide/optimization/stochastic/#risk-preferences-with-conditional-value-at-risk-cvar)
- PyPSA examples: [Stochastic optimisation](https://docs.pypsa.org/latest/examples/stochastic-optimization/) and [Forecast errors and the value of foresight](https://docs.pypsa.org/latest/examples/forecast-errors/)
- PyPSA guide on [modelling to generate alternatives](https://docs.pypsa.org/latest/user-guide/optimization/modelling-to-generate-alternatives/), for designs that cost only slightly more than the optimum
- [RESILIENT project](https://resilient-project.github.io/): open methods for planning energy infrastructure under uncertainty, including robust optimisation
- Rockafellar, R. T., & Uryasev, S. (2002). [Conditional value-at-risk for general loss distributions](https://doi.org/10.1016/S0378-4266(02)00271-6). Journal of Banking & Finance, 26, 1443-1471.
