# Beach Advisory Dashboard

Development and handoff documentation for the migration of a historical beach advisories and closures dashboard to Power BI.

This repository is a work in progress, not an official published dashboard. It does not provide live beach safety status. For current conditions, consult the responsible local health agency.

## Getting started

1. Install Python 3.12 (tested with 3.12.16) and Quarto (Quarto is only needed to render the documentation).
2. Clone this repository and open its root folder in VS Code.
3. Download the advisories CSV from the [California Open Data Portal](https://data.ca.gov/dataset/beach-water-quality-postings-and-closures) and save the unmodified file locally as `data/beach-advisories.csv`. Create the local `data` folder if needed.

From the repository root:

```sh
python -m venv .venv
```

Activate the environment in Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

Or activate in macOS/Linux:

```sh
source .venv/bin/activate
```

Install dependencies and run the profile:

```sh
python -m pip install -r requirements.txt
python analysis/profile_advisories.py data/beach-advisories.csv
python -m unittest discover -s tests
```

The profile is read-only with respect to the input. Aggregate reports are saved to the local, ignored `outputs/` folder. Alternatively, pass another file path or `--output-dir outputs/2026-12-30` to preserve dated runs. Files with the same report names in an output directory are replaced on subsequent runs.

Preview documentation locally:

```sh
quarto preview
```

## Repository map

- `docs/`: technical documentation, data quality notes, and handoff record.
- `analysis/`: optional Python exploratory analysis and validation scripts.
- `tests/`: synthetic tests.
- `data/`: local data inputs, not tracked.
- `outputs/`: local profiling reports, not tracked.

The intended production pipeline is Power Query and Power BI. Python is an optional development and validation tool, not a planned dashboard refresh dependency.

## Data handling

The repository is public. Do not commit source datasets, personal information, credentials, internal connection strings, unpublished staff-provided files, working Power BI files, or raw profiling outputs. The ignore rules are a safeguard, not a substitute for reviewing staged files. Use approved organizational storage for nonpublic artifacts.
