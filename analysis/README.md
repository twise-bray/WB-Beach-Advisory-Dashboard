# Optional Python analysis

Power Query is the production transformation layer. Python here is optional, useful when disambiguating fields or independently checking data quality. The dashboard does not need Python to refresh.

## A small example for future CSV projects

From the repo's root (or update the path), start with:

```python
import pandas as pd

df = pd.read_csv("data/beach-advisories.csv", dtype=str, keep_default_na=False)

print(df.shape)
print(df.columns.tolist())
print(df["Advisory id"].nunique())
print(df["AdvisoryType"].value_counts())
print(df.eq("").sum().sort_values(ascending=False))
```

This is enough for a first pass. Read identifiers as text, avoid printing individual records, and keep the source unchanged. The blank-value check here is deliberately basic; inspect literal null tokens and whitespace separately when needed.

## Reusable profiling script

`profile_advisories.py` expands the same ideas into repeatable checks for the specific Beach Watch advisories schema, including date parsing, duration, extent, and geometry-key completeness.

Run it using the commands in the root README. Treat the generated output as diagnostic evidence, not automatic instructions for cleaning. Confirm each rule before implementing it in Power Query. Use `--output-dir` to keep dated runs separate.

For another project, start with the small example and adapt checks to that dataset rather than copying advisory-specific assumptions wholesale.
