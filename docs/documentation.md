# Read the Docs hosting

The manual's address is **[itsmito.readthedocs.io](https://itsmito.readthedocs.io/en/latest/)**.
The project name is **MITSscan**, and its GitHub source is
**[Middle-Author-Bioinformatics/MITSscan](https://github.com/Middle-Author-Bioinformatics/MITSscan)**.
The former project name was Tortuga; existing local checkout directories do not
need to be renamed.

This repository uses the same MkDocs **readthedocs** theme and build approach as
MetaHopper. Navigation and search are built from Markdown. The website needs
neither Conda analysis tools nor biological reference data.

## Connect or reconnect your account

For a new import or to reconnect an existing project to the renamed repository:

1. Sign in at [Read the Docs](https://app.readthedocs.org/) with your GitHub account.
2. Give its GitHub integration access to `Middle-Author-Bioinformatics/MITSscan`.
3. Choose **Add project**, select that repository and continue.
4. Use branch `main` and the root `.readthedocs.yaml` file; confirm that the file exists.
5. Use the Read the Docs project slug `itsmito`, build `latest`, and check the
   build log, navigation, branding and search.

The README and `site_url` in `mkdocs.yml` point to the published MITSscan address.
The root `.readthedocs.yaml` builds the manual with Python 3.12 and the pinned
MkDocs dependencies. Merging documentation changes allows the connected Read
the Docs project to rebuild `latest`; its build status is managed in the Read
the Docs account. The repository configuration does not create accounts or
change hosting permissions. See the official
[project import guide](https://docs.readthedocs.com/platform/stable/intro/add-project.html)
and [MkDocs deployment guide](https://docs.readthedocs.com/platform/stable/intro/mkdocs.html).

## Build locally

```bash
python3 -m venv .venv-docs
. .venv-docs/bin/activate
python -m pip install -r requirements-docs.txt
python tools/sync_docs.py --check
python -m mkdocs build --strict
python -m mkdocs serve
```

`site/` contains the generated website. GitHub Actions runs the same strict
build and retains an artifact; it does not publish to GitHub Pages. Documentation
hosting is separate from the portable `dashboard.html` produced by analysis.

## Keep the manual current

The focused installation, usage, results and troubleshooting pages live in
`docs/`. Existing operational guides remain maintained at the repository root;
`tools/sync_docs.py` mirrors them into MkDocs and rewrites local links. After
editing a root guide, run `python tools/sync_docs.py`. CI checks that those pages
match, avoiding two conflicting copies of database or controller instructions.

Document the purpose, prerequisites, command, outputs, interpretation and reuse
behavior of new features. Test command examples against the actual parser.
Never add private client reports, credentials or raw data to the public manual.
