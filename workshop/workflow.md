# Workflow: Snakemake, scenarios, pixi and high-performance computing

This page shows how to run many model variants of PyPSA-Eur in a reproducible way, on one machine or on a cluster, and how to build your own workflow on top. The examples are for PyPSA-Eur v2026.11.1. Snakemake is described by {cite:t}`moelder2021`.

:::{iframe} ../workflow.pdf
:width: 100%
:title: Workflow slides
:::

## Configuration

The main config file holds what all scenarios share. The `run` section switches scenario management on.

```{literalinclude} ../configs/workflow.yaml
:language: yaml
```

The scenario file has one entry per scenario.

```{literalinclude} ../configs/workflow/scenarios.yaml
:language: yaml
```

## Try it

1. Copy `workflow.yaml` to `config/config.workshop.yaml` and `scenarios.yaml` to `config/scenarios.workshop.yaml`.

2. Do a dry run. Snakemake checks the config and lists the jobs. The first `pixi run` installs the pinned environment.

   ```sh
   pixi run snakemake -n --configfile config/config.workshop.yaml
   ```

3. Solve all scenarios on four cores.

   ```sh
   pixi run snakemake -c4 solve_networks --configfile config/config.workshop.yaml
   ```

4. Add a fifth scenario to the scenario file and repeat step 2. Only the new scenario is listed.

5. Compare the scenarios.

   ```python
   import pypsa

   names = ["reference", "no-losses", "fine-losses", "co2-price-100"]
   path = "results/workshop/{}/networks/solved_2050.nc"
   nc = pypsa.NetworkCollection([path.format(name) for name in names], index=names)
   nc.statistics.opex().groupby("network").sum() / 1e6  # million EUR
   ```

## On a SLURM high-performance compute cluster

Snakemake runs on the login node and submits every rule as a batch job. A profile tells it how to submit. PyPSA-Eur ships no profile; this is an example.

```{literalinclude} ../configs/workflow/slurm-profile.yaml
:language: yaml
```

Save the profile once in your home folder on the cluster. Then start Snakemake inside `screen`, so that it keeps running when the ssh connection closes.

```sh
mkdir -p ~/.config/snakemake/slurm
cp slurm-profile.yaml ~/.config/snakemake/slurm/config.yaml

screen -S run
pixi run snakemake --profile slurm --configfile config/config.workshop.yaml
# Ctrl-a d detaches; "screen -r run" returns
squeue --me            # your jobs in the queue
```

To fetch results to your laptop, use `rsync` on the laptop. Add `-n` for a dry run.

```sh
rsync -uvarh cluster:pypsa-eur/results/workshop/ results/workshop/
```

PyPSA-Eur also has a rule for this: with `remote: {ssh: cluster, path: pypsa-eur}` in the config, `pixi run snakemake -c1 sync` sends the files listed in `.sync-send` to the cluster and fetches `resources/`, `results/` and `logs/`.

Rules state their own `threads`, `mem_mb` and `runtime`. For the solve rule they come from `solving: mem_mb` and `solving: runtime`.

## Building your own workflow on PyPSA-Eur

There are two routes. Start with the first and move on only when you need to.

- **Config and scenario files only.** No code changes. Updates of PyPSA-Eur are a `git pull`.
- **Soft fork.** A git fork with own rules, scripts and config keys, updated from upstream. Keep your additions in separate files, so that the diff to upstream files stays small and updates merge cleanly. PyPSA-Eur documents how to [add own config keys without editing its schema files](https://pypsa-eur.readthedocs.io/en/latest/validation_dev/).

Analysis that only needs the results can live in a separate repository that reads `results/<run>/networks/solved_<horizon>.nc`.

A soft fork with a small diff:

```text
config/config.<project>.yaml      # your settings
config/scenarios.<project>.yaml   # your scenarios
rules/<project>.smk               # your rules, one include line in the Snakefile
scripts/<project>/                # your scripts
data/<project>/                   # your input data, with versions
```

Practices that are good enough for most studies:

- Pin the PyPSA-Eur version to a release tag, and commit `pixi.lock`.
- One config file and one scenario file per study. Never edit `config.default.yaml`.
- All results of a study come from one command.
- Keep a test config that runs in minutes, and run it after every change.
- Update from upstream often and in small steps. Read the [migration guide](https://pypsa-eur.readthedocs.io/en/latest/migration/) each time.

## Pitfalls

- **Do not share resources between scenarios.** `run: shared_resources` builds early stages once for all scenarios. A scenario that changes an early setting then uses the wrong inputs, without an error. Keep the default `false`.
- **Unknown config keys raise no error.** A typo or an outdated key is ignored and the default applies.
- **Changed code triggers reruns.** After a `git pull`, Snakemake may want to rebuild everything. Check with `-n` first.
- **Do not solve on the login node**, and never start a second Snakemake in the same folder.

## Resources

- PyPSA-Eur: [`run` configuration](https://pypsa-eur.readthedocs.io/en/latest/configuration/#run_cf), [tutorial](https://pypsa-eur.readthedocs.io/en/latest/tutorial/), [installation with pixi](https://pypsa-eur.readthedocs.io/en/latest/installation/)
- Snakemake: [command line options](https://snakemake.readthedocs.io/en/stable/executing/cli.html), [profiles](https://snakemake.readthedocs.io/en/stable/executing/cli.html#profiles), [executor plugins](https://snakemake.github.io/snakemake-plugin-catalog/)
- [pixi documentation](https://pixi.sh)
