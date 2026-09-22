# Amber molecular-dynamics templates

`tleap.in` builds a solvated ff14SB/GAFF2/TIP3P system. The `equilibration/`
and `production/` inputs are cleaned copies of the available JQ1-YcN inputs.
They are provided to document the calculation, not as a cluster-portable driver.

The four original minimization inputs were identical, so one template is kept
and the intended four repetitions are recorded in `equilibration/stages.tsv`.
The longer 30 ns NPT equilibration described by the manuscript was not present
in the source directory and is not reconstructed here.

