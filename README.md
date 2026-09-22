# MASIC simulation and alanine-scanning workflow

This repository contains the structure preparation, molecular-dynamics,
interface analysis, virtual alanine-scanning, and conventional MM/GBSA portions
of the workflow used in the MASIC study.

Interaction-convolution calculations and residue-resolved cooperativity
estimation are outside this release. The repository therefore documents and
reproduces the upstream simulation and alanine-scanning workflow only.

## Repository layout

```text
configs/                       JQ1-YcN system definitions and residue sets
structure/                     AlphaFold 3 input example
workflow/md/                   Amber system-build and MD input templates
workflow/trajectory_analysis/  4.5 A contacts and 5.5 A pocket selection
workflow/alanine_scan/         Mutation, topology, and MM/GBSA workflow
analysis/                      Conventional MM/GBSA result summarization
examples/JQ1_YcN/results/      Compact alanine-scanning result tables
```

Large trajectories, restart files, generated topologies, raw decomposition
tables, and scheduler logs are intentionally excluded. They should be deposited
in a DOI-backed research-data archive rather than committed to Git.

## Requirements

- Amber22 for production simulations, as reported in the manuscript
- AmberTools23-compatible `cpptraj`, `MMPBSA.py.MPI`, and `ante-MMPBSA.py`
- PyMOL with its Python API for pocket selection and virtual mutation
- Python 3.10 or later
- `pandas` and `openpyxl` only when XLSX output is requested
- MPI and a scheduler appropriate to the local cluster

Create the small Python analysis environment with:

```bash
conda env create -f environment.yml
conda activate masic-workflow
```

Amber, AmberTools, MPI, PyMOL, and scheduler configuration are site-specific
and are not installed by this environment file.

## Workflow

1. Generate or obtain binary and ternary complex structures. An AlphaFold 3
   request is provided in `structure/complex_1.json`.
2. Parameterize the ligand and build solvated systems with the templates under
   `workflow/md/`.
3. Equilibrate and run production MD.
4. Evaluate the persistence of 4.5 A protein-ligand and protein-protein
   contacts with the system-specific cpptraj inputs under
   `workflow/trajectory_analysis/`.
5. Use `select_pocket_5p5A.pml` to list residues within 5.5 A of the ligand.
   The cross-degrader union must be formed before generating the final mutation
   set; native alanines and glycines are excluded from mutation targets. The
   JQ1-YcN sets are recorded in `configs/jq1_ycn.json`.
6. Create one alanine-scanning case per interface residue:

   ```bash
   python workflow/alanine_scan/prepare_cases.py \
     --system ternary \
     --config configs/jq1_ycn.json \
     --input-dir /path/to/ternary_inputs \
     --output-dir cases/ternary
   ```

7. Generate chain-aware alanine mutants in PyMOL:

   ```bash
   pymol -cq workflow/alanine_scan/mutate_to_alanine.py -- \
     --cases-dir cases/ternary
   ```

8. Generate mutant topologies and run MM/GBSA. The shell scripts accept paths
   as arguments and contain no author-specific cluster paths.
9. Summarize conventional binding-energy components:

   ```bash
   python analysis/summarize_mmpbsa.py cases/ternary \
     --csv ternary_alanine_table.csv
   ```

## JQ1-YcN example

`examples/JQ1_YcN/results/alanine_scanning/` contains compact conventional
alanine-scanning summaries, WT/ALA component means, and the available ASGB-IE
summary values. Trajectories, topologies, and per-frame decomposition tables
are not included.

## Reproducibility notes

- The 4.5 A cpptraj inputs and 5.5 A PyMOL selection were recovered from the
  original JQ1-YcN calculation directory on the 2w system. Generated contact
  time-series files are excluded because they are large derived outputs.
- The recovered PyMOL script selects residues for one structure at a time. No
  automated script for forming the union across related degraders was found.
- The manuscript describes a 30 ns NPT equilibration. The recovered inputs
  document only the shorter staged preparation protocol; a 30 ns NPT input was
  not found in the JQ1-YcN directory.
- The available production input is a 300 ns NVT run despite its original
  `md500ns` filename. It is published here as `production_300ns.in`.
- The recovered JQ1-YcN extraction scripts select 5,000 trajectory frames.
  With a 10 ps trajectory-write interval, this corresponds to 50 ns rather
  than the 100 ns analysis segment stated in the manuscript. This discrepancy
  should be resolved before publication.

## Citation and license

Citation metadata, manuscript DOI, author list, and an explicit software
license must be added before treating the repository as a final public release.
