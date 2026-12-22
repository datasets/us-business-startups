New firms made up 1 in 7 US businesses in 1978. By 2010 it was 1 in 13, and in 2023 it was 1 in 11. This data counts the US businesses with employees that started and closed each year from 1978 to 2023, and the jobs they created and cut: nationwide, by firm age and by state.

## What stands out

- **New firms' share of all businesses has fallen from 14% to 9%.** The low was 7.6% in 2010, when 379,000 firms started.
- **Startups picked up after the pandemic.** 521,000 firms started in the year to March 2022, the most since 2006. In 2023 it was 509,000.
- **New firms add 2 to 3 million jobs a year, every year.** Firms already in business cut more jobs than they added in 32 of the 46 years. Part of that is built in: a firm can only add jobs in its first year, and later losses count against older firms.
- **Florida and Nevada start the most firms for their size.** One or the other had the highest share of new firms in 34 of the 37 years since 1987. In 2023 it was Florida, at 11.3%; the District of Columbia was lowest, at 6.5%.

## Data

- `data/us.csv`: one row per year, with firms, startups, closures, and jobs created and lost.
- `data/by-firm-age.csv`: the same measures for each age of firm, from new to 26 years or more.
- `data/by-state.csv`: the same measures for the 50 states and the District of Columbia, with startups.

A firm is a whole company; an establishment is one workplace. `startup_share` and `older_firms_net_jobs` are our own calculations. `missing_code` says why a cell is blank.

## Caveats

- **Years end in mid-March.** 2020 stops just before the lockdowns. The pandemic's first year is 2021.
- **Only firms with employees count.** Self-employed people without staff, farms and most of government are left out.
- **The latest closures are too high.** Firms that file late look closed at first. Closures for 2020 were first put at 489,000 and now stand at 417,000, so expect the 2023 figure of 524,000 to fall.
- **Firms that started before 1977 are a separate group**, as their age is unknown.
- **State counts add up to more than the US total** because a firm in several states counts in each.
- **Job figures carry small random adjustments** to protect firms, so parts and totals can differ slightly.

## Source and licence

US Census Bureau, [Business Dynamics Statistics](https://www.census.gov/programs-surveys/bds.html), [2023 release](https://www2.census.gov/programs-surveys/bds/tables/time-series/2023/) (September 2025), retrieved 23 December 2026. Public domain as a work of the US government ([17 U.S.C. 105](https://www.law.cornell.edu/uscode/text/17/105)). The Census Bureau [asks to be cited](https://www.census.gov/about/policies/citation.html).

## Upkeep

Updated annually. A GitHub Actions job checks monthly and rebuilds with `python3 scripts/build.py`. Each release revises the whole history. The last two came in September 2024 and September 2025; the next had not appeared by 23 December 2026. The Census Bureau [is working out](https://www.census.gov/programs-surveys/bds/documentation/methodology.html) how to comply with an order banning the random adjustments this data uses.
