reinitialize
load com.pdb, complex

select ligand, complex and resn LIG
select pocket, byres (complex within 5.5 of ligand)

iterate (pocket and polymer.protein and name CA), print(chain, resi, resn)
quit
