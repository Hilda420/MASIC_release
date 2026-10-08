# Amber molecular-dynamics templates

`tleap.in` builds a solvated ff14SB/GAFF2/TIP3P system and writes the unsolvated
complex, receptor, and ligand topologies used by MM/GBSA. All topologies use
the `mbondi2` radius set required by the configured `igb=2` calculation. The
`equilibration/` and `production/` inputs are cleaned copies of the available
JQ1-YcN inputs. They document the calculation rather than provide a
cluster-portable driver.

The four original minimization inputs were identical, so one template is kept
and the intended four repetitions are recorded in `equilibration/stages.tsv`.
