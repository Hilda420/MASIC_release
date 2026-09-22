#!/usr/bin/env bash
set -euo pipefail

if (($# != 3)); then
  echo "Usage: $0 CASE_DIR TRAJECTORY MPI_RANKS" >&2
  exit 2
fi

case_dir=$(cd "$1" && pwd)
trajectory=$(realpath "$2")
ranks=$3
run_dir="$case_dir/run"
result_dir="$case_dir/result"
mkdir -p "$result_dir"

mpirun -np "$ranks" MMPBSA.py.MPI -O \
  -i "$run_dir/mmgbsa.in" \
  -cp "$run_dir/com.prmtop" \
  -rp "$run_dir/rec.prmtop" \
  -lp "$run_dir/lig.prmtop" \
  -mc "$run_dir/com_mut.prmtop" \
  -mr "$run_dir/rec_mut.prmtop" \
  -ml "$run_dir/lig_mut.prmtop" \
  -y "$trajectory" \
  -o "$case_dir/FINAL_RESULTS_MMPBSA.dat" \
  -do "$result_dir/final_decomp.dat" \
  -eo "$result_dir/energy.csv" \
  -deo "$result_dir/dec_energies.csv"

