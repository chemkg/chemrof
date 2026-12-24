# Representation invariance

Whether a molecule belongs to a grouping class is a fact about the molecule. It must
not depend on how the molecule happens to be written: the order of its atoms, Kekulé
or aromatic bonds, hydrogens as atoms or as counts. SMARTS-based classifiers break in
exactly these ways. [LeanSMILES](https://github.com/ATOMSLab/LeanSMILES) proves the
corresponding guarantees in Lean for its canonical SMILES, its aromaticity perception
and its Morgan fingerprints up to radius 2. ChEMROF tests them.

## What is checked

`chemrof check-invariance` rewrites every classification example of every
[grouping definition](grouping-definitions.md) and evaluates each variant. The verdict
(member or not) on each variant must equal the verdict on the original.

| variant | how it is made |
|---|---|
| `renumber` | atoms in a random order (`Chem.RenumberAtoms`) |
| `kekule` | Kekulé bonds, aromatic flags cleared, as a molfile reader gives them |
| `aromatic` | the Kekulé form with aromaticity perceived again |
| `random_smiles` | a non-canonical SMILES from a random root atom (RDKit `doRandom`), parsed again |
| `explicit_h` | hydrogens as explicit atoms (`Chem.AddHs`) |
| `resonance` | a delocalised positive charge drawn on each other atom that can carry it; none for most molecules |
| `inchi` | a round trip through standard InChI (weaker check, see below) |

The InChI round trip can change the molecule: InChI normalises mobile hydrogens and
some charges, and disconnects metals. Its failures are reported as `weak_fail` and do
not fail the check.

The variant kinds, the number of random variants (`n`), the seed, and the size of the
sample checked by the default test run are set in the `invariance:` section of
`config.yaml`. Random variants depend only on the seed and the molecule, so a run is
reproducible.

```bash
chemrof check-invariance                                   # every example, every variant
chemrof check-invariance --grouping CHEBI:33853 --variants kekule,explicit_h
chemrof check-invariance --n 20 --seed 7                   # more random variants, another seed
just check-invariance                                      # the full sweep
```

Each failure is printed with the grouping, the molecule, the variant (as SMILES) and
both verdicts; a table then counts the outcomes by variant kind.

## How the evaluator is made invariant

The evaluator does not trust the representation it is given. `standard_form` in
`chemrof.grouping.evaluate` turns every input into the form the definitions are
written against: hydrogens are made implicit, and aromaticity is perceived afresh with
RDKit's model (existing aromatic flags are discarded, hydrogen counts are fixed on the
atoms so that an aromatic `[nH]` keeps its hydrogen).

Before this, the first sweep found 73 failures in 10,548 variants:

- **Kekulé input (51)**: aromatic SMARTS such as `[OX2H1]c` (phenols) and the
  adenine of the coenzyme A pattern (every acyl-CoA class) missed Kekulé input. The
  `aromatic_ring_count` property counted no aromatic rings, so aromatic compounds and
  aromatic amino acids lost members and 2-furoic acid became a fatty acid. Tropolones
  written in Kekulé form matched the ketone SMARTS `[#6][CX3](=O)[#6]`.
- **Explicit hydrogens (22)**: RDKit's uncharger cannot remove a proton written as an
  atom, so acid, base and zwitterion classes lost their members; the heme SMARTS use
  `D` (explicit connections), which counts hydrogen atoms.

Atom renumbering and random SMILES caused no failures.

## Resonance forms

A cation such as rhodamine 110 can be drawn with its charge on the ring oxygen or on an amino nitrogen. Before the
evaluator dealt with this, about 520 of the 1,582 ChEBI entries with such a charge had a verdict on some class that depended
on the drawing; now none does. `chemrof.charge_scope.principal_form` puts the charge in one place, taking the form
with complete octets and

1. the most aromatic rings that are not quinoid,
2. then the charge on an atom that has a hydrogen,
3. then the charge on nitrogen.

The same form decides whether a cation is **permanent**: it is when, in that form, the charge is on an atom without
hydrogen. So flavylium cations are permanent with or without hydroxy groups, and so are ethidium and the rhodamines,
because removing a proton would leave a quinoid ring. Protonated guanidines, amidines and aminopyridines are not.
Only positive charges are moved. A delocalised anion is neutralised by adding a proton wherever its charge is drawn.

## Fingerprints

Nothing in ChEMROF uses Morgan fingerprints. If they are introduced, keep the radius at
2 or below: LeanSMILES shows (`Molecule.not_forall_morganBits_relabel_three`) that
Morgan bits at radius 3 or more depend on atom order, in RDKit too.
