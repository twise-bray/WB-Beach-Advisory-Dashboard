# Beach Advisory Dashboard

Development and handoff documentation for the migration of a historical beach advisories and closures dashboard to Power BI.

This repository is a work in progress, not an official published dashboard. It does not provide live beach safety status. For current conditions, consult the responsible local health agency.

## Project approach

- **Power Query:** source connections, data profiling, cleaning, transformations, joins, and validation.
- **Power BI:** data model, DAX measures, report visuals, and publication.
- **Quarto:** technical documentation and maintenance instructions.
- **GitHub:** version control, issue tracking, and decisions.

Power Query is the sole data preparation and profiling tool for this project. No separate scripting environment is required.

## Getting started

1. Open Power BI Desktop and the working report from its approved organizational storage location.
2. Obtain the advisories CSV from the [California Open Data Portal](https://data.ca.gov/dataset/beach-water-quality-postings-and-closures). Keep the original in approved storage.
3. Connect to the source and open Power Query Editor. Review the column types and Applied Steps before making changes.
4. Follow [Data quality](docs/data-quality.qmd) to profile the full dataset and record findings.
5. Follow [Power BI development](docs/power-bi-development.qmd) for the transformation and validation sequence.

## Documentation

Clone this repository to view or edit the Quarto files. Quarto is only needed to render the documentation, not to maintain or refresh the Power BI dashboard.

From the repository root:

```sh
quarto preview
```

- `docs/`: technical documentation, data quality notes, decisions, and handoff record.
- `data/`: optional local data inputs, not tracked.
- `outputs/`: optional local validation exports, not tracked.

## Data handling

The repository is public. Do not commit source datasets, personal information, credentials, internal connection strings, unpublished staff-provided files, working Power BI files, or raw validation exports. The ignore rules are a safeguard, not a substitute for reviewing staged files. Use approved organizational storage for nonpublic artifacts.
