# Workflow: Snakemake, scenarios, pixi and SLURM

:::{div}
:class: block-meta
**Question:** How do we run many model variants in a reproducible way, on a VM today and on a cluster later?<br>
**Status:** All features are in PyPSA-Eur v2026.11.1. The stage names `base`, `simplified`, `clustered`, `composed` and `solved` exist since v2026.09.0. The SLURM profile is our own example; PyPSA-Eur ships none.
:::

:::{iframe} ../workflow.pdf
:width: 100%
:title: Workflow slides
:::

## Configuration

A main config file holds what all scenarios share. The `run` section switches scenario management on.

```{literalinclude} ../configs/workflow.yaml
:language: yaml
```

The scenario file holds one entry per scenario. Each entry lists only the settings that differ.

```{literalinclude} ../configs/workflow/scenarios.yaml
:language: yaml
```

Where the files land:

| Setting | Effect |
|---|---|
| `run: prefix: workshop` | top folder: `results/workshop/...` |
| `run: name: all` | all scenarios of the file; a list selects some |
| `run: scenarios: enable: true` | one folder per scenario: `results/workshop/no-losses/networks/solved_2050.nc` |
| `run: shared_resources: policy: false` | the default: every scenario builds its own `resources/workshop/<scenario>/`. Keep it. |

## Try it

Run these steps in a PyPSA-Eur v2026.11.1 checkout.

1. Install the pinned environment and open a shell in it.

   ```sh
   pixi install --locked
   pixi shell
   ```

2. Copy `workflow.yaml` to `config/config.workshop.yaml` and `scenarios.yaml` to `config/scenarios.workshop.yaml`.

3. Do a dry run. Snakemake checks the config against the schema and lists the jobs. Expect one `base_network` job and four `solve_network` jobs.

   ```sh
   snakemake -n --configfile config/config.workshop.yaml
   ```

4. Solve all scenarios, without the plots, on four cores.

   ```sh
   snakemake -c4 solve_networks --configfile config/config.workshop.yaml
   ```

5. Add a fifth scenario to the scenario file and repeat step 3. Only the new scenario is listed.

6. Compare the scenarios.

   ```python
   import pypsa

   names = ["reference", "no-losses", "tangent-losses", "co2-price-100"]
   path = "results/workshop/{}/networks/solved_2050.nc"
   for name in names:
       n = pypsa.Network(path.format(name))
       print(name, n.statistics.opex().sum() / 1e6)  # million EUR
   ```

Useful Snakemake options (version 9.27 in the v2026.11.1 environment):

| Command | Purpose |
|---|---|
| `snakemake -n` | dry run: shows what would run and why |
| `snakemake -c4 <target>` | run with four cores; the target is a rule (`solve_networks`) or a file |
| `--configfile a.yaml b.yaml` | settings on top of `config/config.default.yaml`; later files win |
| `--rerun-triggers mtime` | rerun only if input files are newer, ignore changed code and parameters |
| `--touch` | mark existing outputs as up to date without running anything |
| `-R <rule>` | force one rule and everything after it |
| `--unlock` | remove the lock after an interrupted run |

### On a SLURM cluster

On a cluster you log in to a login node. Snakemake runs there and submits every rule as a batch job to the compute nodes. A profile tells Snakemake how to submit.

```{literalinclude} ../configs/workflow/slurm-profile.yaml
:language: yaml
```

```sh
mkdir -p profiles/slurm
cp slurm-profile.yaml profiles/slurm/config.yaml

tmux new -s run        # keeps running when the ssh connection closes
pixi shell
snakemake --profile profiles/slurm --configfile config/config.workshop.yaml
# Ctrl+b d detaches; "tmux attach -t run" returns
squeue --me            # your jobs in the queue
```

PyPSA-Eur rules state their own `threads`, `mem_mb` and `runtime`. For the solve rule they come from `solving: mem_mb` and `solving: runtime` in the config.

## Pitfalls

- **Do not share resources between scenarios.** `run: shared_resources: policy: base` builds the base network and the renewable profiles once for all scenarios. A scenario that changes an early setting (for example `lines: s_max_pu`, the weather year or `countries`) then uses inputs built with other settings, without an error. Keep the default `false` unless you know which rules each of your settings affects.
- **Outdated keys raise no error.** Unknown keys are ignored and the default applies. Read the [migration guide](https://pypsa-eur.readthedocs.io/en/latest/migration/) when you move a config from an older version.
- **`foresight` cannot differ between scenarios.**
- **`snapshots: end` is the last snapshot.** Since v2026.11.0 it is included and needs the hour.
- **Changed code triggers reruns.** After a `git pull`, Snakemake may want to rebuild everything. Check with `-n` first. Use `--rerun-triggers mtime` if you know the results are still valid.
- **Never start a second Snakemake in the same folder.** The folder is locked while a run is active.
- **Login nodes are shared.** Do not solve there. Keep `local-cores` small.
- **The lockfile only helps if you use it.** `pixi install --locked` stops if `pixi.toml` and `pixi.lock` differ. A plain `pixi install` updates the lockfile instead.

## Beyond PyPSA-Eur

Two ways to build your own analysis on PyPSA-Eur results:

- **Read the results.** A separate repository reads `results/<run>/networks/solved_<horizon>.nc` with `pypsa.Network(...)`. This is the simplest option and keeps PyPSA-Eur untouched.
- **Keep a soft-fork.** A git fork of PyPSA-Eur with own rules, scripts and config keys, which you update from upstream. PyPSA-Eur documents how to [extend the config schema for soft-forks](https://pypsa-eur.readthedocs.io/en/latest/validation_dev/). Keep own rules in a separate `.smk` file and own data versions in a separate file to avoid merge conflicts.

Snakemake can also import a whole workflow into another one with the [`module`](https://snakemake.readthedocs.io/en/stable/snakefiles/modularization.html#modules) statement. The PyPSA-Eur documentation does not describe this route, so treat it as an experiment.

## Resources

- PyPSA-Eur: [`run` configuration](https://pypsa-eur.readthedocs.io/en/latest/configuration/#run_cf), [tutorial](https://pypsa-eur.readthedocs.io/en/latest/tutorial/), [installation with pixi](https://pypsa-eur.readthedocs.io/en/latest/installation/), [migration guide](https://pypsa-eur.readthedocs.io/en/latest/migration/)
- Streamlined workflow with five stages: [PyPSA-Eur #1838](https://github.com/PyPSA/pypsa-eur/pull/1838)
- Snakemake: [command line options](https://snakemake.readthedocs.io/en/stable/executing/cli.html), [profiles](https://snakemake.readthedocs.io/en/stable/executing/cli.html#profiles), [executor plugins](https://snakemake.github.io/snakemake-plugin-catalog/) (the `slurm` plugin is an alternative to `cluster-generic`)
- pixi: [documentation](https://pixi.sh)
- The profile follows [smk-simple-slurm](https://github.com/jdblischak/smk-simple-slurm)
- Mölder, F., et al. (2021). [Sustainable data analysis with Snakemake](https://doi.org/10.12688/f1000research.29032.2). F1000Research, 10, 33.
