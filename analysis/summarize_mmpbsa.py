#!/usr/bin/env python3
"""Summarize WT and alanine-mutant components from MMPBSA final reports."""

from __future__ import annotations

import argparse
import re
from pathlib import Path

import pandas as pd


COMPONENT = re.compile(r"^\s*(VDWAALS|EEL|EGB|ESURF)\s+(-?\d+(?:\.\d+)?)")
SCAN = re.compile(
    r"RESULT OF ALANINE SCANNING:\s*\(([A-Z]\d+[A-Z])\)\s*"
    r"DELTA\s+DELTA\s+G\s+binding\s*=\s*([-\d.]+)\s*\+/-\s*([-\d.]+)",
    re.IGNORECASE,
)


def parse_report(path: Path) -> dict[str, float | str | None]:
    sections = {"WT": {}, "ALA": {}}
    state = "WT"
    method: str | None = None
    in_difference = False
    mutation: str | None = None
    ddg: float | None = None
    sem: float | None = None

    for line in path.read_text(errors="replace").splitlines():
        if re.search(r"GENERALIZED\s+BORN", line, re.IGNORECASE):
            method, in_difference = "GB", False
            continue
        if re.search(r"POISSON\s+BOLTZMANN", line, re.IGNORECASE):
            method, in_difference = "PB", False
            continue
        if re.match(r"^\s*[A-Z]\d+[A-Z]\s+MUTANT:", line):
            state, in_difference = "ALA", False
            continue
        if "Differences (Complex - Receptor - Ligand):" in line:
            in_difference = True
            continue
        if method == "GB" and in_difference:
            match = COMPONENT.match(line)
            if match:
                sections[state][match.group(1)] = float(match.group(2))
        match = SCAN.search(line)
        if match:
            mutation = match.group(1)
            ddg = -float(match.group(2))  # Convert WT-Mutant to Mutant-WT.
            sem = float(match.group(3))

    if not mutation:
        raise ValueError(f"No alanine-scanning result in {path}")
    missing = [
        f"{state}:{term}"
        for state in ("WT", "ALA")
        for term in ("VDWAALS", "EEL", "EGB", "ESURF")
        if term not in sections[state]
    ]
    if missing:
        raise ValueError(f"Missing GB components in {path}: {', '.join(missing)}")

    wt, ala = sections["WT"], sections["ALA"]
    delta = {term: ala[term] - wt[term] for term in wt}
    return {
        "Mutation": mutation,
        "ddG_bind_total": ddg,
        "sem_bind": sem,
        "ddE_electrostatic": delta["EEL"],
        "ddE_vdw": delta["VDWAALS"],
        "ddE_gas": delta["EEL"] + delta["VDWAALS"],
        "ddG_GB": delta["EGB"],
        "ddG_nonpolar": delta["ESURF"],
        "ddG_solvation": delta["EGB"] + delta["ESURF"],
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("cases_dir", type=Path)
    parser.add_argument("--csv", type=Path, default=Path("alanine_table.csv"))
    parser.add_argument("--xlsx", type=Path)
    args = parser.parse_args()

    rows = []
    failures = []
    for report in sorted(args.cases_dir.glob("*/FINAL_RESULTS_MMPBSA.dat")):
        try:
            rows.append(parse_report(report))
        except ValueError as exc:
            failures.append(str(exc))
    if not rows:
        raise SystemExit("No valid FINAL_RESULTS_MMPBSA.dat files found")

    frame = pd.DataFrame(rows).sort_values("ddG_bind_total", ascending=False)
    frame = frame.round(4)
    args.csv.parent.mkdir(parents=True, exist_ok=True)
    frame.to_csv(args.csv, index=False)
    if args.xlsx:
        args.xlsx.parent.mkdir(parents=True, exist_ok=True)
        frame.to_excel(args.xlsx, index=False)
    for message in failures:
        print(f"[warning] {message}")
    print(f"Wrote {len(frame)} mutations to {args.csv}")


if __name__ == "__main__":
    main()

