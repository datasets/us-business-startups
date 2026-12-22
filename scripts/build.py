"""Build US business startups, closures and jobs created and lost, every year since 1978, from the Census Bureau's
Business Dynamics Statistics (BDS) time series files.

Writes data/us.csv (national), data/by-firm-age.csv and data/by-state.csv from the newest release folder that has
all four files. Standard library only. Run: python3 scripts/build.py
"""
import csv
import io
import re
import time
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BASE = "https://www2.census.gov/programs-surveys/bds/tables/time-series/"
UA = {"User-Agent": "DataHub (+https://datahub.io)"}
MIN_RELEASE = 2023

# Census column name -> our column name, in the order the source files use
COLS = {
    "firms": "firms", "estabs": "establishments", "emp": "jobs", "denom": "average_jobs",
    "estabs_entry": "establishments_opened", "estabs_entry_rate": "establishment_opening_rate",
    "estabs_exit": "establishments_closed", "estabs_exit_rate": "establishment_closing_rate",
    "job_creation": "jobs_created", "job_creation_births": "jobs_created_by_openings",
    "job_creation_continuers": "jobs_created_by_expansions", "job_creation_rate_births": "openings_job_creation_rate",
    "job_creation_rate": "job_creation_rate", "job_destruction": "jobs_lost",
    "job_destruction_deaths": "jobs_lost_to_closings", "job_destruction_continuers": "jobs_lost_to_contractions",
    "job_destruction_rate_deaths": "closings_job_loss_rate", "job_destruction_rate": "job_loss_rate",
    "net_job_creation": "net_jobs", "net_job_creation_rate": "net_job_rate", "reallocation_rate": "job_reallocation_rate",
    "firmdeath_firms": "firms_closed", "firmdeath_estabs": "firms_closed_establishments", "firmdeath_emp": "firms_closed_jobs",
}
AGES = {"a) 0": "0", "b) 1": "1", "c) 2": "2", "d) 3": "3", "e) 4": "4", "f) 5": "5", "g) 6 to 10": "6 to 10",
        "h) 11 to 15": "11 to 15", "i) 16 to 20": "16 to 20", "j) 21 to 25": "21 to 25", "k) 26+": "26 or more",
        "l) Left Censored": "Started before 1977"}
STATES = dict(x.split(":") for x in (
    "01:Alabama|02:Alaska|04:Arizona|05:Arkansas|06:California|08:Colorado|09:Connecticut|10:Delaware|"
    "11:District of Columbia|12:Florida|13:Georgia|15:Hawaii|16:Idaho|17:Illinois|18:Indiana|19:Iowa|20:Kansas|"
    "21:Kentucky|22:Louisiana|23:Maine|24:Maryland|25:Massachusetts|26:Michigan|27:Minnesota|28:Mississippi|"
    "29:Missouri|30:Montana|31:Nebraska|32:Nevada|33:New Hampshire|34:New Jersey|35:New Mexico|36:New York|"
    "37:North Carolina|38:North Dakota|39:Ohio|40:Oklahoma|41:Oregon|42:Pennsylvania|44:Rhode Island|"
    "45:South Carolina|46:South Dakota|47:Tennessee|48:Texas|49:Utah|50:Vermont|51:Virginia|53:Washington|"
    "54:West Virginia|55:Wisconsin|56:Wyoming").split("|"))
FLAGS = {"X", "D", "S", "N"}  # Census codes for a cell with no figure
NUMBER = re.compile(r"-?\d*\.?\d+")


def fetch(url):
    for attempt in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=120) as r:
                return r.read().decode("utf-8-sig")
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return None
            if attempt == 2:
                raise
        except OSError:
            if attempt == 2:
                raise
        time.sleep(10)


def load_release():
    """The newest release folder that has all four files, as {suffix: rows}."""
    years = sorted({int(y) for y in re.findall(r'href="(\d{4})/"', fetch(BASE) or "")}, reverse=True)
    assert years and years[0] >= MIN_RELEASE, f"release folders not found: {years}"
    for year in years:
        if year < MIN_RELEASE:
            break
        texts = {}
        for suffix, keys in {"": ["year"], "_fa": ["year", "fage"], "_st": ["year", "st"], "_st_fa": ["year", "st", "fage"]}.items():
            time.sleep(1)
            text = fetch(f"{BASE}{year}/bds{year}{suffix}.csv")
            if text is None:
                print(f"release {year}: bds{year}{suffix}.csv is not there, trying the release before")
                break
            texts[suffix] = (keys, text)
        if len(texts) == 4:
            return year, {s: parse(s, k, t, year) for s, (k, t) in texts.items()}
    raise SystemExit("no complete release found")


def parse(suffix, keys, text, release):
    reader = csv.DictReader(io.StringIO(text))
    assert reader.fieldnames == keys + list(COLS), f"bds{suffix} columns changed: {reader.fieldnames}"
    rows = list(reader)
    ids = [tuple(r[k] for k in keys) for r in rows]
    assert len(set(ids)) == len(ids), f"bds{suffix}: repeated keys"
    span = sorted({int(r["year"]) for r in rows})
    assert span == list(range(1978, release + 1)), f"bds{suffix}: years {span[0]} to {span[-1]}"
    if "st" in keys:
        assert {r["st"] for r in rows} == set(STATES), f"bds{suffix}: states changed"
    if "fage" in keys:
        assert {r["fage"] for r in rows} == set(AGES), f"bds{suffix}: age groups changed"
    expected = len(span) * (len(STATES) if "st" in keys else 1) * (len(AGES) if "fage" in keys else 1)
    assert len(rows) == expected, f"bds{suffix}: {len(rows)} rows, expected {expected}"
    return rows


def clean(row):
    """Our column names, blanks for the Census codes, and the codes themselves in missing_code."""
    out, codes = {}, set()
    for src, name in COLS.items():
        v = row[src].strip()
        if v in FLAGS:
            codes.add(v)
            v = ""
        else:
            assert NUMBER.fullmatch(v), f"unexpected value {v!r} in {src}: {row}"
        out[name] = v
    out["missing_code"] = " ".join(sorted(codes))
    return out


def add_startups(out, startup):
    """Startups are firms aged 0; every job in one is a job created since the March before."""
    firms, jobs, total = int(startup["firms"]), int(startup["net_job_creation"]), int(out["firms"])
    assert 0 < firms < total
    return {"startups": firms, "startup_share": f"{firms / total * 100:.2f}", "startup_net_jobs": jobs,
            "older_firms_net_jobs": int(out["net_jobs"]) - jobs}


def write(name, head, rows):
    with open(ROOT / "data" / f"{name}.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=head, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def main():
    release, raw = load_release()
    extra = ["startups", "startup_share", "startup_net_jobs", "older_firms_net_jobs"]
    measures = list(COLS.values())
    born = {r["year"]: r for r in raw["_fa"] if AGES[r["fage"]] == "0"}
    us = []
    for r in raw[""]:
        out = clean(r)
        assert out.pop("missing_code") == "", f"gap in the national file: {r['year']}"
        parts = [clean(a) for a in raw["_fa"] if a["year"] == r["year"]]
        for col in ("firms", "jobs"):  # the age groups must add up to the national figure
            assert abs(sum(int(p[col] or 0) for p in parts) - int(out[col])) <= 20, (r["year"], col)
        states = sum(int(s["emp"]) for s in raw["_st"] if s["year"] == r["year"])
        assert abs(states - int(out["jobs"])) <= 100, (r["year"], "state jobs", states)
        assert abs(int(out["jobs_created"]) - int(out["jobs_lost"]) - int(out["net_jobs"])) <= 5, r["year"]
        us.append({"year": r["year"], **add_startups(out, born[r["year"]]), **out})
    write("us", ["year", *extra, *measures], us)

    by_age = [{"year": r["year"], "firm_age": AGES[r["fage"]], **clean(r)} for r in raw["_fa"]]
    write("by-firm-age", ["year", "firm_age", *measures, "missing_code"], by_age)

    born = {(r["year"], r["st"]): r for r in raw["_st_fa"] if AGES[r["fage"]] == "0"}
    by_state = []
    for r in raw["_st"]:
        out = clean(r)
        by_state.append({"year": r["year"], "state": STATES[r["st"]], "state_fips": r["st"],
                         **add_startups(out, born[(r["year"], r["st"])]), **out})
    write("by-state", ["year", "state", "state_fips", *extra, *measures, "missing_code"], by_state)
    print(f"release {release}: {len(us)} national, {len(by_age)} firm-age and {len(by_state)} state rows, 1978-{us[-1]['year']}")


if __name__ == "__main__":
    main()
