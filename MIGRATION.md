# Moving from ITSMito to MITSscan

Keep the existing directory or rename it. Install sibling checkouts with
`bash install.sh`. This reuses existing sources. Set MITOMINE_DIR during
installation and execution for a nonstandard MitoMine location. Set
MITOMINE_URL during installation for a mirror. Reuse the existing Conda
environments, sample sheet, config and databases. The controller imports
MitoMine's Python runtime in every mode. Direct ITSME needs neither repository.

* [MitoMine](https://github.com/Middle-Author-Bioinformatics/MitoMine) owns
  reference selection, candidate assessment, assembly, fallback and annotation.
* [ITSME](https://github.com/Middle-Author-Bioinformatics/ITSME) owns nuclear
  recruitment and assembly. MITSscan calls its existing v2 script.
* MITSscan owns dispatch, ITS batch execution, combined reports and HTML.
  The combined workflow invokes ITSME after read recovery and before WGS.
  The standalone mitochondrial command never invokes ITSME.

The new command accepts `--pipeline its`, `mito` or `both` (default).
Old entry points retain their previous defaults. No change to circle-first
stopping, acceptance criteria, taxonomic thresholds or recruitment guards.
The historical MitoLooper directory and internal identifier are intentional.
Resume uses the original version and normalized options. Keep existing
result directories in place. Use `bash build_dashboard.sh RUN_DIR` for reports.

A completed report refresh writes schema 1 results.json in each branch beside
status.json, including execution state and metrics. The existing final/summary.json
remains authoritative for legacy results. Missing metrics are unknown.
No input reads or previous output directories need to be moved.
