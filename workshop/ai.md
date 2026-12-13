# AI for energy system modelling

:::{div}
:class: block-meta
**Question:** How can a coding agent help with a modelling study, and what must I set up and check myself?<br>
**Status:** Personal working practice of the instructor, shown as inspiration. Tools and models change within months.
:::

:::{iframe} ../ai.pdf
:width: 100%
:title: AI for energy system modelling slides
:::

Slides 1 to 3 are condensed and redrawn from the deck by Lukas Trippe and Lukas Franken [further down](#context-engineering-deck).

## How the setup is structured

A coding agent such as [Claude Code](https://code.claude.com/docs) reads instruction files before the first prompt. The setup shown here has three layers.

| Layer | File | Content |
|---|---|---|
| Always loaded | `~/.claude/CLAUDE.md` | Global rules: communication, standard of work, scientific integrity, code style |
| Always loaded | `<project>/CLAUDE.md` | Project brief: goals, scope, pointers to literature, code and data |
| On demand | `~/.claude/skills/<name>/SKILL.md` | One page of rules per kind of task: writing, figures, teaching, code review, research project, HPC cluster |
| Between sessions | `LOGBOOK.md`, `THOUGHTS.md`, `memory/` | What was done and decided, own ideas, saved corrections |

A skill is a Markdown file with a short header. The agent always sees the description and loads the body when a task matches.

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

The logbook is the memory between sessions. One short entry per session, newest on top:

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
3. **Work in small steps that can be checked.** One country, a few nodes, two weeks. A test solve should take under two minutes.
4. **Say what "done" means.** Name the check: a dry run passes, a test passes, a number matches a reference.
5. **Use version control.** Commit before each task and read the diff after it.
6. **Take numbers only from result files.** Ask the agent to show the command that produced each number.
7. **Start a fresh session per task.** Let the agent write its notes to a file first.
8. **Never paste secrets.** Keep licence keys, passwords and tokens out of prompts and out of files the agent may read. Follow the data protection and IT rules of your organisation before you use any external service with internal data.

Blocks of this workshop that suit a live demonstration with an agent:

| Task | Block | Check |
|---|---|---|
| Write a `scenarios.yaml` with three variants of one setting | [Workflow](workflow.md) | `snakemake -n` lists the expected jobs |
| Build `custom_powerplants.csv` for Germany from the Marktstammdatenregister | [Own data](custom-data.md) | Capacity per fuel type against official totals |
| Shorten a config to a two-week test case | [Temporal aggregation](temporal-aggregation.md) | Solve time under two minutes |
| Explain one rule of the workflow and its inputs | [Workflow](workflow.md) | Compare with the rule documentation |
| Compare losses for two settings on a small network | [Power flow and losses](power-flow-losses.md) | Losses as a share of load are plausible |

## Pitfalls

- **Invented numbers and interfaces.** An agent can write a function call or a result that looks right and does not exist. Ask for the source file or the documentation page.
- **Silent workarounds.** Agents tend to catch errors and add fallbacks so that the code runs. For modelling, an error is better than a wrong result. Say so in the instructions.
- **A full context.** Long sessions cost more and follow early instructions less well. Split research, planning and implementation.
- **Too much trust in a confident report.** Check the result, not the summary of the result.
- **Contributions to open-source projects.** PyPSA accepts AI-assisted contributions under the same quality standards as any other. See [AI-based contributions](https://docs.pypsa.org/latest/contributing/ai/).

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
- [AI-based contributions to PyPSA](https://docs.pypsa.org/latest/contributing/ai/)
- [PyPSA-App video](https://www.youtube.com/watch?v=VEwmkZ8W1OY)
- [PyPSA documentation](https://docs.pypsa.org/) and [PyPSA-Eur documentation](https://pypsa-eur.readthedocs.io/): the first things to give an agent
