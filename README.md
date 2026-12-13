# PyPSA-Eur Workshop 50Hertz (December 2026)

Materials for a one-day PyPSA-Eur workshop at
[50Hertz](https://www.50hertz.com/), an in-house training delivered by
[PyPSA Labs](https://pypsalabs.org/).

The materials are published as a [Jupyter Book 2](https://jupyterbook.org)
(MyST) website at
[pypsalabs.github.io/workshop-50hertz-202612](https://pypsalabs.github.io/workshop-50hertz-202612/).

## Structure

The workshop has no fixed schedule. It is a set of independent topic blocks.
Each block `<block>` consists of:

| Part | Location |
|---|---|
| Page with configuration, steps, pitfalls and links | `workshop/<block>.md` |
| Mini slide deck (LaTeX beamer, TikZ figures) | `slides/<block>/` |
| Built slide deck, embedded in the page | `public/workshop/<block>.pdf` |
| Example configuration for PyPSA-Eur v2026.11.1 | `configs/<block>.yaml`, `configs/<block>/` |

To add a block, create these files and list the page and the PDF in `myst.yml`.

## Usage

### Develop locally

Install [`pixi`](https://pixi.sh), clone the repository, and run:

```sh
pixi install
pixi run jupyter book start
```

This serves a local live preview. Workshop sources are in `workshop/`. To create the deployable site in
`_build/html/`, run:

```sh
pixi run jupyter-book build --html --execute
```

### Slides

The slide decks need `latexmk` and `lualatex` with the `inter` and
`fontawesome5` packages. The built PDFs are committed, so the website builds
without LaTeX.

```sh
make -C slides             # all decks
make -C slides redispatch  # one deck
```

Each diagram is a standalone TikZ file in `slides/<block>/figures/`. The shared
style is in `slides/deckstyle.sty`.

### Environments and deployment

Dependencies are declared in `pixi.toml` (conda-forge). Reproducible
installations use `pixi.lock` with `pixi install` (run `pixi update` to refresh
it).

Pushes to `main` build and deploy the website through GitHub Actions. A separate
workflow (`.github/workflows/notebook-image.yml`) builds the single-user
notebook image for the workshop JupyterHub from the pixi `image` environment and
pushes it to GHCR. Lockfiles are generated locally and committed when
dependencies change. Participant-facing setup instructions are in
`workshop/intro.md`.

## Credits

The workshop also draws on examples and explanations from the
[PyPSA documentation](https://docs.pypsa.org/).

This workshop is created using the open-source
[Jupyter Book project](https://jupyterbook.org/).

## License

The workshop materials (text, figures, slides and example configurations) are licensed under
[CC BY 4.0](LICENSES/CC-BY-4.0.txt); code, configuration and infrastructure
under [MIT](LICENSES/MIT.txt). Third-party materials keep their original licences. The licence and copyright
holder of every file are declared in `REUSE.toml`, following the
[REUSE specification](https://reuse.software/).
