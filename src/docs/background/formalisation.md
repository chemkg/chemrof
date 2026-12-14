# Related formalisation work

ChEMROF states chemical classes as data (instances of grouping metaclasses) and
checks them by running an evaluator over classification examples. Other
projects make chemistry formal in other ways: in description logic, in logic
programs, as graph rewriting systems, as rule-based taxonomies, or as
machine-checked mathematics in a proof assistant. This page surveys the ones
closest to ChEMROF's purpose. For each it says what ChEMROF borrows, what the
approach lacks for classifying molecules into ChEBI-style grouping classes, and
where the two could meet.

Every work cited here was checked against Crossref, arXiv or the GitHub API. The
full citations are on the [References](references.md) page.

## Description logic and logic programming

[Hastings et al. 2012](references.md#hastings2012-structure) analysed the kinds
of structural class definition used in ChEBI and compared them with what
cheminformatics tools and the Web Ontology Language (OWL) can express. Many
patterns fit OWL well: "has part some carboxy group", a parent class plus a
restriction, intersections and unions of classes. Two kinds of definition do
not.

- **Rings and other cycles.** OWL's description logics have a tree-model
  property: a satisfiable class always has a model shaped like a tree. A class
  expression can say an atom is bonded to an atom that is bonded to another
  atom, but cannot force the chain to close back on the first atom. "Contains a
  six-membered ring" is therefore not expressible, and neither is any SMARTS
  pattern with a ring closure.
- **Closed-world counting and absence.** "Hydrocarbon" means "contains only
  carbon and hydrogen atoms". OWL's open-world semantics make such definitions
  hard to use, because the absence of a stated part is not evidence of its
  absence. Qualified cardinality restrictions ("exactly two carboxy groups")
  are expressible in OWL 2, but only entail anything when the data say which
  parts are all the parts.

Motik, Cuenca Grau, Horrocks and Sattler proposed *description graphs* to
represent structured objects such as molecules with cycles, combining a
description logic with graphs and rules
([Motik et al. 2009](references.md#motik2009-dgraphs)). Magka, Motik and
Horrocks then applied description graphs and logic programming under the
stable-model semantics to chemical classification, which handles both cyclic
structures and classes defined by the absence of something
([Magka et al. 2011](references.md#magka2011-swat4ls),
[Magka et al. 2012](references.md#magka2012-eswc)).

**What ChEMROF borrows.** The genus–differentia form of every grouping
definition, and the OWL rendering: for most metaclasses a definition becomes an
`EquivalentClasses` axiom, with group counts as qualified cardinality
restrictions on `chemrof:has_group` (see [Grouping metaclasses](../grouping-definitions.md)).
An OWL reasoner can classify those definitions against each other.

**What it lacks for our purpose.** The limits above are real in ChEMROF too. A
`GroupingBySmarts` definition renders to OWL only as `SubClassOf(genus)` with
the SMARTS as an annotation, because the pattern usually has a ring or an
absence that OWL cannot state. Properties such as `carbon_number` are computed
outside the logic, by RDKit, and enter the ontology as asserted values. The
description-graph and logic-programming approaches address these gaps.
ChEMROF does not use them; its evaluator works directly on RDKit molecules.

## Graph grammars: MØD

MØD ([Andersen et al. 2016](references.md#andersen2016-mod);
[jakobandersen/mod](https://github.com/jakobandersen/mod)) represents molecules
as labelled graphs and chemical reactions as graph transformation rules in the
double-pushout formalism. Applying a set of rules repeatedly to a set of
starting molecules generates a reaction network, which can then be analysed
for pathways.

**What ChEMROF borrows.** The idea of closing a set of molecules under a set of
transformations. `chemrof saturate` does this with its generators (stereo,
salt, protonation, tautomer), feeding each new structure back in until nothing
new appears.

**What it lacks for our purpose.** MØD generates and analyses reactions; it does
not classify molecules into named classes.

**Where next.** ChEMROF's generators are Python functions. Writing them as graph
transformation rules would make them declarative in the same way the grouping
definitions are, so they could be inspected and versioned as data.

## Other chemical taxonomies: ClassyFire and ChemOnt

ClassyFire ([Djoumbou Feunang et al. 2016](references.md#djoumbou2016-classyfire))
assigns molecules to ChemOnt, a structure-based chemical taxonomy, using
substructure rules. ChemOnt does not split classes by charge state, which is
one of the properties the [talks](talks.md) argue for.

ChEMROF already uses ChemOnt through the `chemont` enricher. `chemrof
prepare-chemont-from-zenodo` builds a local DuckDB store from the published
ChemOnt release, and `chemrof convert --enrichers chemont` fills
`classified_by` with a molecule's ChemOnt path (see
[Converter and enrichers](../converter.md)).

**What it lacks for our purpose.** The enricher looks a molecule up by InChIKey
in the precomputed release, so it only classifies molecules that are already in
that table. ChEMROF consumes ChemOnt's assignments, not its rules, so it cannot
evaluate a ChemOnt class on a new molecule or render it to OWL. ChemOnt's
classes are also not ChEBI's, so the two hierarchies sit side by side.

## Formal verification in Lean 4

A proof assistant checks every step of an argument against a small trusted
kernel. [Bobbin et al. 2024](references.md#bobbin2024-lean) showed that this is
practical for chemistry: they formalised the Langmuir and BET theories of
adsorption in Lean, along with gas laws and kinematics, and found that the
prover forced them to state assumptions the original derivations left implicit.
Two groups of Lean 4 projects have since grown much larger. Only the parts
relevant to ChEMROF are described here.

### FormalChem

[FormalChem/chemlib](https://github.com/FormalChem/chemlib) is a core library of
chemistry in Lean 4. [FormalChem/FormalChem](https://github.com/FormalChem/FormalChem)
builds on it as an open platform for formalisation by people and AI agents.
Each module states its model assumptions explicitly.

**Protonation.**

- `Chemlib/AnalyticalChemistry/AcidBase`: titration of a monoprotic acid in ideal
  dilute solution, with the full charge balance including H⁺ and OH⁻.
- `FormalChem/AnalyticalChemistry/PolyproticSpeciationAndTitration`: the fractions of
  each protonation state of a polyprotic acid as a function of pH. It proves,
  for example, that the fractions of adjacent states cross at the dissociation
  constant of their step, and that an intermediate state has a single peak.
- `FormalChem/Biochemistry/ProteinChargeIsoelectricPoint`: net charge of a molecule
  with independent monoprotic sites of fixed pKa, buffering, and the isoelectric point.
- `Chemlib/Biochemistry/WymanLinkage`: Wyman linkage for two ligands, the
  thermodynamic coupling between binding of, for example, protons and a second ligand.

The major microspecies at pH 7.3 is the protonation state with the largest
fraction in such a speciation model. ph73-predict approximates it with rules,
and its pKa benchmark uses the same independent-site model to turn measured
pKa values into an expected charge (see [Protonation and Rhea](protonation-rhea.md)).

**Element and charge balance.**

- `Chemlib/Foundations/Stoichiometry`: stoichiometric matrices and conservation laws.
- `Chemlib/Composition/StoichiometricMonoid`: complexes as a free commutative monoid
  over species. Element counting is additive, and its kernel is exactly the set
  of balanced reactions.
- `FormalChem/Foundations/ReactionBalancing`: Gordan's and Stiemke's theorems of
  the alternative as certificates that a reaction or network has no positive
  balancing coefficients.

These are the formal counterpart of the ATP hydrolysis example on the
[Protonation and Rhea](protonation-rhea.md) page, where the H⁺ coefficient is
what makes element and charge balance hold together.

**Structures.**

- `Chemlib/Structure/MolecularGraph`: molecular skeletons as finite simple graphs,
  with hydrogen counts for tetravalent carbon.
- `FormalChem/Structure/ValenceConstraints`: degree bounds from valence, the
  molecular formula, cycle count and double-bond equivalents.
- `FormalChem/Structure/CanonicalLabelling`: the Morgan algorithm and
  one-dimensional Weisfeiler–Lehman colours as graph-isomorphism invariants,
  with a counterexample showing that a stable colour class need not be a single orbit.
- `FormalChem/Structure/ColourRefinement`: colour refinement on graphs and, for
  trees, the construction of an isomorphism from matching colours.
- `FormalChem/Structure/Stereochemistry`: the handedness of a tetrahedral centre as
  the sign of an oriented volume, and how ligand permutations and reflections change it.
- `FormalChem/OrganicAndInorganic/GraphGroupAdditivity`: Benson group additivity,
  with group occurrences read from labelled first coordination shells.
- `FormalChem/Composition/RuleSchemes`: site graphs, embeddings of patterns into
  them, and rule operators, as used in rule-based models of biochemical networks.

### LeanSMILES

[ATOMSLab/LeanSMILES](https://github.com/ATOMSLab/LeanSMILES) formalises molecular
representations and the learning pipelines that consume them.

- **Typed SMILES.** A parser and writer for SMILES into a `Molecule` type whose
  invariants are part of the type.
- **Canonical SMILES, proved canonical.** Relabelling the atoms or relisting the
  bonds of a molecule does not change its canonical SMILES, by theorem rather
  than by agreement with RDKit. Every Kekulé structure of a molecule gives one
  canonical SMILES.
- **Aromaticity.** A port of RDKit's aromaticity perception, with proofs (some
  still partial) that the result does not depend on atom numbering, bond order
  in the list, or which Kekulé structure was written.
- **Morgan fingerprints.** RDKit-compatible Morgan fingerprints, proved invariant
  to atom order up to radius 2. At radius 3 the invariance provably fails: a
  substituted cyclobutadiene, `C1=C(CO)C=C1CC`, gives different radius-3
  fingerprints under a swap of two atoms, and RDKit behaves the same way.
- The repository also runs a logistic-regression classifier of EGFR inhibitors
  and a solubility regression on these fingerprints, checked against
  scikit-learn. These follow a course exercise and are teaching demonstrations,
  not models for use.

### The gap

None of these projects formalises **substructure classes** or **subsumption**
between them. There is no Lean definition of "a molecule matches this SMARTS
pattern", no definition of a class as the set of molecules satisfying a
genus and differentia, and no theorem that one such class is contained in
another. That is ChEMROF's territory.

## Where formal verification could go next

Three properties of ChEMROF are tested today and could instead be proved.

**is_a between grouping definitions.** ChEMROF tests that a definition agrees
with ChEBI on examples. Whether *long-chain fatty acid* is contained in *fatty
acid* follows from the definitions alone. For definitions without SMARTS an OWL
reasoner already decides this. For SMARTS definitions it needs a semantics of
SMARTS matching: one pattern's matches must imply the other's. With a formal
molecule type like LeanSMILES's and a formal reading of the grouping
metaclasses, subsumption between two definitions would become a theorem with a
checkable proof, rather than a hypothesis supported by examples.

**Representation invariance.** A classification verdict must not depend on how
a molecule is written: atom order, Kekulé or aromatic form, implicit or
explicit hydrogens, the SMILES chosen. LeanSMILES proves the analogous
statements for canonical SMILES, aromaticity perception and Morgan
fingerprints, and shows where they stop holding. ChEMROF currently checks the
same property for its grouping evaluator by testing, over many rewritten forms
of each classification example (see [Check grouping definitions](../how-to/check-groupings.md)).
The Morgan radius-3 result is a reminder that an invariance which holds for the
cases one thinks of can still fail.

**Protonation and balance.** A speciation model like FormalChem's could serve
as the specification of the pH 7.3 predictor: given pKa values, the predicted
state is the one with the largest fraction. A verified balance checker could
certify that every reaction ChEMROF writes, including its H⁺ coefficient,
balances for elements and for charge.
