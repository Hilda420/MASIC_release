# Virtual alanine-scanning workflow

This workflow creates one calculation directory per residue, mutates the
selected residue with PyMOL, builds mutant topologies with `tleap` and
`ante-MMPBSA.py`, and evaluates WT/mutant energies with `MMPBSA.py.MPI`.

## Required input files

Place the following files in one system input directory:

```text
com.pdb
com.prmtop
rec.prmtop
lig.prmtop
lig.mol2
lig.frcmod
lig.lib
md_NoW.nc
```

`prepare_cases.py` copies the small parameter/topology files into each case.
The trajectory remains in the system input directory and is referenced at run
time, avoiding one copy per residue. For the JQ1-YcN configuration,
`md_NoW.nc` must contain the complete 300 ns production trajectory (30,000
frames written every 10 ps); frames 20,001--30,000 are used for the final
100 ns analysis segment.

The JQ1-YcN configuration uses globally unique residue numbers. For systems
with repeated numbering across chains, add `chain` to each residue record or
provide a separate case manifest; `mutate_to_alanine.py` supports chain-aware
selection through directory names such as `A_38_PHE`.
