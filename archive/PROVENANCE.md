# Provenance

Retrieved 23 December 2026 with User-Agent `DataHub (+https://datahub.io)`. The files are dated 25 September 2025 in the Census Bureau's folder. No 2024 release folder existed on the retrieval date. https://www2.census.gov/robots.txt has no rule for general user agents and does not bar these files.

| File here | Source | sha256 |
|---|---|---|
| `bds2023.csv` | https://www2.census.gov/programs-surveys/bds/tables/time-series/2023/bds2023.csv | `1278adb3a89d6d16950f8bdd0097de2dd9545934bd3f969bb86fa6057b430978` |
| `bds2023_fa.csv` | https://www2.census.gov/programs-surveys/bds/tables/time-series/2023/bds2023_fa.csv | `52a36e61791aacfaedc0466a4d9b8c1c94a8b0dfbe05e967840119bf6d5695a1` |
| `bds2023_st.csv` | https://www2.census.gov/programs-surveys/bds/tables/time-series/2023/bds2023_st.csv | `9e0c86610ee685c2f7c8c4dec60bd213177cd8644fe539e5f66457efc8ef603c` |
| `bds2023_st_fa.csv` | https://www2.census.gov/programs-surveys/bds/tables/time-series/2023/bds2023_st_fa.csv | `adb23fccea76d1cbcc27291b43054f366151f146174979c11b9eeadedd9c679b` |
| `bds2020.csv` | https://www2.census.gov/programs-surveys/bds/tables/time-series/2020/bds2020.csv | `9b3d78778f611338a48b08aedaa3e0c9576ca1c56893fe7af45c8c44b57d1bd0` |

`bds2020.csv` is an older release, kept only as evidence for the caveat that closures are revised down: it gives 489,078 firm closures for 2020, against 416,962 in the 2023 release.

## Terms

Work of the US federal government: 17 U.S.C. 105, https://www.law.cornell.edu/uscode/text/17/105.

Census Bureau citation page, https://www.census.gov/about/policies/citation.html: "Data users who create their own estimates using data from disseminated tables and other data should cite the Census Bureau as the source of the original data only."

## Codes for missing cells

From https://www.census.gov/programs-surveys/bds/documentation/methodology.html: D, fewer than three firms; S, data quality concerns; X, structurally missing or structurally zero; N, rate cannot be calculated. They become blanks in `data/`, with the code in `missing_code`.
