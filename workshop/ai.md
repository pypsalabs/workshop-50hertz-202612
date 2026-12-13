# AI for energy system modelling

This page shows how a coding agent can support a modelling study, using the instructor's own setup as an example. Tools and models change within months.

:::{iframe} ../ai.pdf
:width: 100%
:title: AI for energy system modelling slides
:::

Slides 1 to 4 are condensed and redrawn from the deck "Model, harness, context" by Lukas Trippe and Lukas Franken (PyPSA x AI Workshop, PyPSA Labs, Stuttgart, 27 November 2026), licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

## Instruction files

A coding agent such as [Claude Code](https://code.claude.com/docs) reads instruction files before the first prompt. A skill is a Markdown file with a short header. The agent always sees the description and loads the body when a task matches.

```markdown
---
name: cluster
description: How to use the HPC cluster (SLURM) for batch jobs and
  PyPSA-Eur Snakemake workflows. Load before submitting, monitoring
  or cancelling jobs.
---

## Golden rules

- **Never compute on the login node.**
- **Snakemake always with `--profile slurm`**, never with `--cores N` alone.
- **All Snakemake runs go in `screen`**, so they survive SSH disconnects.
```

A logbook carries knowledge from one session to the next. One short entry per session, newest on top:

```markdown
## YYYY-MM-DD <topic>

- Done: what was tried, with outcome (win / fail and why)
- Insights: what we learned
- Decisions: what we chose and why
- Next: concrete next steps; open tasks
```

## PyPSA-App

A preview of an application that brings PyPSA networks and an assistant together:

:::{iframe} https://www.youtube.com/embed/VEwmkZ8W1OY
:width: 100%
:title: PyPSA-App video
:::

## Resources

- [Claude Code documentation](https://code.claude.com/docs): instruction files, skills, permissions, context window
- [AI-based contributions to PyPSA](https://docs.pypsa.org/latest/contributing/ai/): the same quality standards apply as for any other contribution
- [PyPSA documentation](https://docs.pypsa.org/) and [PyPSA-Eur documentation](https://pypsa-eur.readthedocs.io/): the first things to give an agent
