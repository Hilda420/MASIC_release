#!/usr/bin/env python3
"""Create compact, configuration-driven alanine-scanning case directories."""

from __future__ import annotations

import argparse
import json
import shutil
from pathlib import Path


SMALL_INPUTS = (
    "com.pdb",
    "com.prmtop",
    "rec.prmtop",
    "lig.prmtop",
    "lig.mol2",
    "lig.frcmod",
    "lig.lib",
)


def dielectric(resname: str, config: dict) -> int:
    for group, names in config["residue_classes"].items():
        if resname in names:
            return int(config["dielectric_by_residue_class"][group])
    raise ValueError(f"Residue {resname!r} has no dielectric class")


def write_mmgbsa(
    path: Path,
    intdiel: int,
    print_res: str,
    frames: dict[str, int],
) -> None:
    path.write_text(
        "&general\n"
        "  use_sander=1,\n"
        f"  startframe={frames['start']}, endframe={frames['end']}, "
        f"interval={frames['interval']}, keep_files=2,\n"
        "/\n"
        "&gb\n"
        f"  igb=2, intdiel={intdiel}, extdiel=80, saltcon=0.100,\n"
        "/\n"
        "&decomp\n"
        f'  idecomp=1, print_res="{print_res}",\n'
        "/\n"
        "&alanine_scanning\n"
        "/\n",
        encoding="utf-8",
    )


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--system", required=True)
    parser.add_argument("--config", type=Path, required=True)
    parser.add_argument("--input-dir", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args()

    config = json.loads(args.config.read_text(encoding="utf-8"))
    try:
        system = config["systems"][args.system]
    except KeyError as exc:
        choices = ", ".join(sorted(config.get("systems", {})))
        raise SystemExit(f"Unknown system {args.system!r}; choose from: {choices}") from exc

    missing = [name for name in SMALL_INPUTS if not (args.input_dir / name).is_file()]
    if missing:
        raise SystemExit("Missing input files: " + ", ".join(missing))
    trajectory = args.input_dir / "md_NoW.nc"
    if not trajectory.is_file():
        raise SystemExit(f"Missing trajectory: {trajectory}")

    args.output_dir.mkdir(parents=True, exist_ok=True)
    frames = config["analysis_frames"]
    manifest = ["case,resid,resname,intdiel,trajectory"]
    for case in system["residues"]:
        parts = case.split("_")
        if len(parts) == 2:
            resid, resname = parts
        elif len(parts) == 3:
            _, resid, resname = parts
        else:
            raise ValueError(f"Invalid case name: {case}")

        run_dir = args.output_dir / case / "run"
        result_dir = args.output_dir / case / "result"
        run_dir.mkdir(parents=True, exist_ok=True)
        result_dir.mkdir(parents=True, exist_ok=True)
        for name in SMALL_INPUTS:
            shutil.copy2(args.input_dir / name, run_dir / name)
        intdiel = dielectric(resname, config)
        write_mmgbsa(
            run_dir / "mmgbsa.in",
            intdiel,
            system["print_res"],
            frames,
        )
        manifest.append(
            f"{case},{resid},{resname},{intdiel},{trajectory.resolve()}"
        )

    (args.output_dir / "cases.csv").write_text(
        "\n".join(manifest) + "\n", encoding="utf-8"
    )
    print(f"Created {len(system['residues'])} cases in {args.output_dir}")


if __name__ == "__main__":
    main()
