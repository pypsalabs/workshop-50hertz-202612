# Single-user notebook image

The image JupyterHub spawns for each workshop participant (hub deployed by
`pypsalabs/workshop-infra`). It holds the pixi `image` environment (`pixi.lock`)
plus `jupyterhub-singleuser` and `nbgitpuller`. Notebooks are not baked in: the
hub pulls this repo into `~/work/workshop-50hertz-202612` on each server start,
merging updates while keeping participants' edits.

Build from the repo root (context must be the root so `pixi.toml`/`pixi.lock`
are in scope):

```sh
docker build -f docker/Dockerfile -t workshop-notebook .
```

CI (`.github/workflows/notebook-image.yml`) builds and pushes it to
`ghcr.io/pypsalabs/workshop-50hertz-202612-notebook` on every change to `docker/**`,
`pixi.toml`, or `pixi.lock`. The hub pulls it on every server start.
