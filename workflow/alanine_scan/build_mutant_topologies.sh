#!/usr/bin/env bash
set -euo pipefail

if (($# != 2)); then
  echo "Usage: $0 CASES_DIR LIGAND_MASK" >&2
  exit 2
fi

cases_dir=$1
ligand_mask=$2
script_dir=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)

while IFS= read -r -d '' run_dir; do
  cp "$script_dir/leap_mutant.in" "$run_dir/leap.in"
  (
    cd "$run_dir"
    tleap -f leap.in > leap.log 2>&1
    ante-MMPBSA.py -p model.prmtop --radii mbondi2 \
      -c com_mut.prmtop -r rec_mut.prmtop -l lig_mut.prmtop \
      -s ':Cl-,Na+,WAT' -n "$ligand_mask" > ante.log 2>&1
  )
  echo "[ok] $run_dir"
done < <(find "$cases_dir" -mindepth 2 -maxdepth 2 -type d -name run -print0)

