#!/usr/bin/env python3
"""Use the PyMOL mutagenesis wizard to create alanine-mutant PDB files."""

from __future__ import annotations

import argparse
from pathlib import Path

from pymol import cmd


def parse_case(name: str) -> tuple[str | None, int, str]:
    parts = name.split("_")
    if len(parts) == 2:
        resid, resname = parts
        return None, int(resid), resname
    if len(parts) == 3:
        chain, resid, resname = parts
        return chain, int(resid), resname
    raise ValueError("expected RESID_RESNAME or CHAIN_RESID_RESNAME")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--cases-dir", type=Path, required=True)
    args = parser.parse_args()

    failures = 0
    for case_dir in sorted(p for p in args.cases_dir.iterdir() if p.is_dir()):
        try:
            chain, resid, _ = parse_case(case_dir.name)
        except (ValueError, IndexError) as exc:
            print(f"[skip] {case_dir.name}: {exc}")
            continue

        source = case_dir / "run" / "com.pdb"
        target = case_dir / "run" / "r_mut.pdb"
        if not source.is_file():
            print(f"[skip] {case_dir.name}: missing {source}")
            failures += 1
            continue

        selection = f"chain {chain} and resi {resid}" if chain else f"resi {resid}"
        cmd.reinitialize()
        try:
            cmd.load(str(source), "complex")
            selected = cmd.count_atoms(f"complex and ({selection})")
            if selected == 0:
                raise RuntimeError(f"selection matched no atoms: {selection}")
            cmd.wizard("mutagenesis")
            wizard = cmd.get_wizard()
            wizard.set_mode("ALA")
            wizard.do_select(f"complex and ({selection})")
            wizard.apply()
            cmd.set_wizard()
            cmd.save(str(target), "complex")
            print(f"[ok] {case_dir.name}: {selection}")
        except Exception as exc:
            failures += 1
            print(f"[error] {case_dir.name}: {exc}")
        finally:
            cmd.set_wizard()
            cmd.delete("all")

    if failures:
        raise SystemExit(f"Mutation failed for {failures} case(s)")


if __name__ in ("__main__", "pymol"):
    main()
