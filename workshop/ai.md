# AI for energy system modelling

This page shows how a coding agent can support a modelling study, using the instructor's own setup as an example. Tools and models change within months.

:::{iframe} ../ai.pdf
:width: 100%
:title: AI for energy system modelling slides
:::

Slides 1 to 3 are condensed and redrawn from the deck by Lukas Trippe and Lukas Franken [further down](#context-engineering-deck).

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

## Try it

Tips for the first weeks with a coding agent:

1. **Give it the sources.** Clone the PyPSA and PyPSA-Eur repositories next to your project and point the agent to the documentation, the release notes and the pull request of a feature. Models do not know recent releases.
2. **Ask for a plan first.** Let the agent read, then list its plan and its questions. Approve before it changes files.
3. **Work in small steps that can be checked.** One country, a few nodes, two weeks. Name the check: a dry run passes, or a number matches a reference.
4. **Take numbers only from result files.** An agent can write a result or a function call that looks right and does not exist. Use version control and read the diff.
5. **Never paste secrets.** Keep licence keys, passwords and tokens out of prompts. Follow the data protection and IT rules of your organisation before you use an external service with internal data.

Tasks from this workshop that suit a first try with an agent:

- Write a `scenarios.yaml` with three variants of one setting ([workflow](workflow.md)). Check: `snakemake -n` lists the expected jobs.
- Build `custom_powerplants.csv` for Germany from the Marktstammdatenregister ([own data](custom-data.md)). Check: capacity per fuel type against official totals.
- Shorten a configuration to a two-week test case ([temporal aggregation](temporal-aggregation.md)).
- Compare losses for two settings on a small network ([power flow and losses](power-flow-losses.md)).

## PyPSA-App

A preview of an application that brings PyPSA networks and an assistant together:

:::{iframe} https://www.youtube.com/embed/VEwmkZ8W1OY
:width: 100%
:title: PyPSA-App video
:::

(context-engineering-deck)=
## Model, harness, context: the full deck

:::{iframe} ../ai-context-engineering.pdf
:width: 100%
:title: Model, harness, context slides
:::

Slides by [Lukas Trippe](https://pypsalabs.org/team) and
[Lukas Franken](https://pypsalabs.org/team), from the PyPSA x AI Workshop
(PyPSA Labs, Stuttgart, 27 November 2026), licensed under
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

## Resources

- [Claude Code documentation](https://code.claude.com/docs): instruction files, skills, permissions, context window
- [AI-based contributions to PyPSA](https://docs.pypsa.org/latest/contributing/ai/): the same quality standards apply as for any other contribution
- [PyPSA documentation](https://docs.pypsa.org/) and [PyPSA-Eur documentation](https://pypsa-eur.readthedocs.io/): the first things to give an agent
