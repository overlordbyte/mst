# MST Dictionary

One folder per version. A version does not change after release; corrections go into the next one.

| Version | Date | Status | Lexicon entries | Word forms covered | Open |
|---|---|---|---:|---:|---|
| [v0.2](v0.2/) | 2026-12-15 | second working draft | 61,721 | 7,771,615 | [overlordbyte.github.io/mst/dictionary/v0.2/](https://overlordbyte.github.io/mst/dictionary/v0.2/) |
| [v0.1](v0.1/) | 2026-12-12 | first working draft | 63,529 | 7,771,615 | [overlordbyte.github.io/mst/dictionary/v0.1/](https://overlordbyte.github.io/mst/dictionary/v0.1/) |

- `versions.json` lists the versions for programs; `latest/` redirects to the newest one.
- `scripts/` is the build pipeline (see [`scripts/README.md`](scripts/README.md)). It reads the Turkic Parallel Collection in [`../datasets/`](../datasets/turkic-parallel-collection/).
- The rules a version was built by are in [`../standard/`](../standard/).

## Adding a version

1. Run the pipeline in `scripts/` with `MST_VER` set; `build_site.py` fills `dictionary/vX.Y/` and `standard/vX.Y/`, `build_version_pages.py` writes their pages, adds the version to `versions.json` and points `latest/` to it.
2. Add the version to the tables of the home page (`index.html`), `dictionary/index.html` and the READMEs by hand.
3. The lookup files of one version take about 210 MB. GitHub Pages sites are limited to 1 GB, so keep the full lookup for recent versions and only the lexicon for old ones.
