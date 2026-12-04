# Supplemental Data S1. Cognate-ligand re-docking validation of the docking protocol

Protocol identical to the screening run (AutoDock Vina 1.2.5, scoring = vina, exhaustiveness = 1, seed = 42, num_modes = 9, box unchanged). Pass criterion: in-place heavy-atom RMSD < 2.0 A after pairing atoms by name, without superposition.

## Results

Re-docking recovered the crystallographic pose (in-place RMSD < 2 A) for all three rigid drug-like ligands carrying three rotatable bonds (TNIK 0.21, AXL 0.46, ADRA2A 1.68 A). A fourth drug-like ligand (ACVR1, six rotatable bonds) was sampled correctly - the best of nine poses reached 0.57 A - but its native pose was not top-ranked (2.35 A). None of the four polar ligands was recovered (GALNS monosaccharide 10.22 A, SLC2A1 glucose analogue 9.63 A, ITPKC inositol trisphosphate 8.82 A, SERPINE1 peptidic inhibitor 12.87 A). Raising exhaustiveness to 32 for GALNS moved the best sampled pose only from 8.84 to 3.79 A, and adding polar hydrogens to the receptor left the outcome unchanged (10.18 A), indicating that the limitation lies in the scoring function's treatment of saccharide and polyphosphate chemotypes rather than in search depth.

## Table S1-1. Per-target re-docking result

| Target | Cognate ligand | Rotatable bonds | Top-1 RMSD (A) | Best-of-nine RMSD (A) | Vina score | Pass <2 A |
|---|---|---|---|---|---|---|
| GALNS | NGA | 6 | 10.225 | 8.835 | -5.185 | no |
| SLC2A1 | P33 | 21 | 9.628 | 6.656 | -4.364 | no |
| TNIK | JWK | 3 | 0.212 | 0.212 | -9.257 | yes |
| ITPKC | I3P | 15 | 8.822 | 5.59 | -5.604 | no |
| AXL | 7YS | 3 | 0.455 | 0.455 | -9.379 | yes |
| SERPINE1 | RV2 | 6 | 12.874 | 10.017 | -7.195 | no |
| MAPK14 | Z83 |  | n.e. | n.e. | n.e. | not assessed |
| VASH2 | BJL |  | n.e. | n.e. | n.e. | not assessed |
| ACVR1 | LU8 | 6 | 2.345 | 0.567 | -9.844 | no |
| ADRA2A | E3F | 3 | 1.681 | 1.681 | -8.791 | yes |

n.e., not evaluated: the deposited ligand could not be rebuilt as a single connected topology (3LFF/Z83 and 6J4P/BJL).

## Protocol controls

- **Search depth.** Exhaustiveness was raised from 1 to 32 for GALNS (20 poses): the best sampled pose improved only from 8.84 to 3.79 A and still failed the 2 A criterion.
- **Receptor protonation.** Adding polar hydrogens to the receptor left GALNS at 10.18 A, so the failure is not attributable to the absence of receptor hydrogens.
- **Scope of the library.** The ChEMBL max_phase = 4 library is dominated by drug-like, predominantly hydrophobic chemotypes, which is the chemical space in which the protocol was validated; scores for saccharide, polyphosphate and peptidic ligands are not interpretable.
