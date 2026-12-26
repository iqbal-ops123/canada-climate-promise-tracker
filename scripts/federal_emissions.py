"""Add up the emissions that a company's large Canadian sites reported to the federal government.

Usage: python federal_emissions.py <GHGRP emissions-by-gas CSV> <output CSV>

A company's group is the sites it reported for in the latest year, traced back to 2019 even if
someone else ran them then, plus sites it ran since 2019 that no longer report. Sites it sold
are left out of every year, so a sale does not look like a cut.
"""
import sys

import pandas as pd

COMPANIES = {
    "Suncor": r"Suncor|Fort Hills Energy|Syncrude",
    "Canadian Natural": r"Canadian Natural",
    "Cenovus": r"Cenovus|Husky",
    "Imperial": r"^Imperial Oil",
    "SaskPower": r"Saskatchewan Power",
    "Irving Oil": r"Irving Oil",
    "Nutrien": r"Nutrien|Agrium|Potash Corporation of Saskatchewan",
}
START = 2019
COLUMNS = {
    "GHGRP ID No.": "site",
    "Reference Year": "year",
    "Reporting Company Legal Name": "company",
    "Total Emissions (tonnes CO2e)": "tonnes",
}


def load(path):
    df = pd.read_csv(path, low_memory=False, encoding="utf-8-sig")
    df.columns = [c.split(" / ")[0].strip() for c in df.columns]
    missing = set(COLUMNS) - set(df.columns)
    if missing:
        raise SystemExit(f"Columns not found, the file layout may have changed: {missing}")
    df = df[list(COLUMNS)].rename(columns=COLUMNS)
    df["tonnes"] = pd.to_numeric(df["tonnes"].astype(str).str.replace(",", ""), errors="raise")
    return df[df["year"] >= START]


def main(source, target):
    df = load(source)
    latest = df["year"].max()
    reporting_now = set(df.loc[df["year"] == latest, "site"])
    rows = []
    for name, pattern in COMPANIES.items():
        own = df[df["company"].str.contains(pattern, case=False, na=False)]
        current = set(own.loc[own["year"] == latest, "site"])
        closed = set(own["site"]) - reporting_now
        group = df[df["site"].isin(current | closed)]
        for year, part in group.groupby("year"):
            rows.append((name, year, part["site"].nunique(), round(part["tonnes"].sum())))
    pd.DataFrame(rows, columns=["company", "year", "sites", "tonnes_co2e"]).to_csv(target, index=False)


if __name__ == "__main__":
    main(*sys.argv[1:3])
