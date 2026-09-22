# Interface and pocket analysis

The three cpptraj input files reproduce the 4.5 A residue-contact definitions
recovered from the original JQ1-YcN calculation directory. Run the appropriate
file from a directory containing `model.prmtop` and `md500ns.nc`, for example:

```bash
cpptraj -i workflow/trajectory_analysis/contacts_ternary.in
```

The generated `*_summary.dat` and `*_respairs.dat` files are derived trajectory
outputs and are not committed.

`select_pocket_5p5A.pml` prints protein residues with any atom within 5.5 A of
the ligand in `com.pdb`:

```bash
pymol -cq workflow/trajectory_analysis/select_pocket_5p5A.pml
```

Run the selection for every related degrader, then take the union of residue
identifiers before alanine scanning. Native alanine and glycine residues should
be excluded from the mutation set.
