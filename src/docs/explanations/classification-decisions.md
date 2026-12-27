# Classification decisions

A ChEMROF grouping definition answers a membership question about a structure.
Start with a genus and state what distinguishes the class from its parent.
For example, a chain-length range can share its genus and its carbon-counting
algorithm with several other classes. A curator can then change a boundary
without changing the algorithm for every class. Most grouping metaclasses
also render to OWL. A SMARTS match is executable in the evaluator, while
its OWL rendering records the pattern as an annotation and asserts the genus.
[Grouping metaclass reference](../grouping-definitions.md) · [Original design and coverage study](https://github.com/chemkg/chemrof/pull/109)

## Where a computation belongs

| What the class requires | How to express it |
|---|---|
| A known measurement or group count | Name the property or counted group and give its range in the definition. |
| Several conditions or alternatives | Use differentiae, an intersection or a union of named classes. Each part remains available for reuse. |
| A recurring structural measurement | Specify its inputs, units, treatment of ambiguous structures and counterexamples. Implement it once as a shared property or library predicate. Each consuming definition supplies its own threshold. |
| An exceptional algorithm | Use the library’s `FreeCode` escape hatch with a reason explaining why the available compositions are inadequate. Evaluate its effects on every consuming class. |

The evaluator implements operations such as counting, comparing a property
to a threshold, testing a genus and matching a component. Which genus to use,
which threshold defines a particular class and which forms a resource includes
are decisions about the definition. Baking those decisions into a shared
operation would silently change other classes that use it.
[Authoring guide](../how-to/add-grouping-definition.md) · [Design decision #126](https://github.com/chemkg/chemrof/issues/126)

## Two meanings of tier

The original metaclass tiers distinguish a single restriction from a composition.
The benchmark tiers describe the machinery needed to evaluate a definition.
Its **direct tier** is 1 for data using built-in operations, 2 for a named
library predicate, and 3 for a predicate using free code. A composed predicate
takes the highest tier of its parts. A union of named classes can therefore
have direct tier 1 even when a member class calls a tier 3 helper.

The **effective tier** is the highest tier reached by following the definition's
dependencies, including genera, helpers, component classes and compositions.
A library edit can change a sibling class that shares the helper. Comparing
only the edited class, or only the mean F1, can hide a swapped false positive
and false negative. A tier-only rewrite should preserve individual verdicts
for all affected targets, including targets reached before or after the edit.
[Decision and proposed checks](https://github.com/chemkg/chemrof/issues/126)

## Counting groups and branches

For dicarboxylic acid, count distinct carboxyl carbons. Malonic acid has two
such carbons and four oxygens. Counting oxygens would change the meaning of the
restriction. The first atom in the counted group's SMARTS identifies one
occurrence, even when several matches start at that atom.

```python
>>> from rdkit import Chem
>>> from chemrof.grouping.predicates import Count
>>> acid_groups = Count("[CX3](=O)[OX2H1]")
>>> acid_groups(Chem.MolFromSmiles("OC(=O)CC(=O)O"))
2

```

For a branched acid, distinguish the size of the carbon skeleton from the
length of one path through it. Pivalic acid has a central carbon bonded to
three methyl carbons and the carbonyl carbon. Its acyl skeleton contains all
five. A path from the carbonyl carbon through the central carbon to **one**
methyl carbon contains three atoms. Compare the shipped properties on the
acid and its methyl ester.

```python
>>> from chemrof.grouping.properties import compute_property
>>> def counts(smiles):
...     mol = Chem.MolFromSmiles(smiles)
...     return tuple(compute_property("chemrof:" + name, mol) for name in
...                  ("carbon_atom_count", "carbon_number", "is_branched"))
>>> counts("CC(C)(C)C(=O)O")
(5, 5, True)
>>> counts("CC(C)(C)C(=O)OC")
(6, 5, True)

```

The ester’s extra carbon lies across an oxygen. It contributes to the whole
molecule count only. With two distinct acyl skeletons, `carbon_number` is
undefined. The shipped `longest_chain_carbon_number` counts all carbons in
the largest eligible skeleton, including branches. The choice mattered for
the icosanoid definition. The shipped long-chain fatty acid definition uses
two counted patterns. It requires at least one match for a 13-carbon path and
zero for a 23-carbon path. See its [definition and examples](../grouping-definitions.md). In the placement study, grouping rules plus a
stereochemical parent rule gave an exact parent for 20 of 22 entries. The
authors knew the required parents when writing the rules, so this measures
placement conditional on coverage. [Placement study and limitations](https://github.com/chemkg/chemrof/pull/122)

## Which C3P algorithms can be shared?

Before extracting an algorithm from two programs, find a molecule on which
their interpretations differ. Keep the reusable measurement separate from
the criteria that select the class.

| Recurring operation | Decision a reusable property would need |
|---|---|
| Follow a carbon path from a carboxyl group | Specify acid or carboxylate starts, whether the carbonyl counts, where a ring stops traversal, and how to choose among branches or multiple acid groups. The two C3P classifiers differ on admissible starts and substitution. [Very long-chain fatty acid](https://github.com/chemkg/c3p/blob/fccfd501334131f82b0a11745e909bd3d7a9d903/c3p/programs/very_long_chain_fatty_acid.py) · [Ultra-long-chain fatty acid](https://github.com/chemkg/c3p/blob/fccfd501334131f82b0a11745e909bd3d7a9d903/c3p/programs/ultra_long_chain_fatty_acid.py) |
| Find connected rings of specified sizes | Four rings of sizes 5, 6, 6 and 6 can occur in different arrangements. Define the required connectivity, whether spiro contact counts, and whether a matching subset of a larger system qualifies. [Steroid](https://github.com/chemkg/c3p/blob/fccfd501334131f82b0a11745e909bd3d7a9d903/c3p/programs/steroid.py) · [Sterol](https://github.com/chemkg/c3p/blob/fccfd501334131f82b0a11745e909bd3d7a9d903/c3p/programs/sterol.py) |
| Measure distance between matched features | Identify the endpoint atom in each match, distinguish bond count from atom count, and decide which pair to use if several match. Two features on disconnected components have no connecting path. [Bile acid](https://github.com/chemkg/c3p/blob/fccfd501334131f82b0a11745e909bd3d7a9d903/c3p/programs/bile_acid.py) · [Oxo fatty acid](https://github.com/chemkg/c3p/blob/fccfd501334131f82b0a11745e909bd3d7a9d903/c3p/programs/oxo_fatty_acid.py) |

**Experimental path property.** A prototype counted the longest non-ring carbon
path, in atoms, starting at an acid or carboxylate carbonyl and including the
anchor. It stopped before heteroatoms and ring atoms, used the longest path
across all eligible starts, and returned zero with no eligible start. Pivalic
acid therefore scored 3 and its methyl ester scored 0. Two synthetic definitions
used minimum lengths of 23 and 28. A second acid component can supply the
winning path, so the intended component and genus still matter. No benchmark
definition consumed this property. Adoption, and the contracts for ring and
distance predicates, remain open.

## Resource conventions and evidence

- **Charge and salts.** Neutralising a parent to test a conjugate relationship
  and testing an actual salt component answer different questions. Sodium
  acetate contains acetate. A grouping for salts of carboxylic acids can name
  the anion grouping in its component restriction. Charge, permanent-ion,
  salt, solvate and mixture inclusion are recorded per mirrored class.
  Weighting 3-star ChEBI entries more heavily affects the inferred salt scope.
  Sparse evidence, conflicting star strata and co-crystals leave cases open.
  [Component semantics and counterexamples](https://github.com/chemkg/chemrof/blob/main/autoresearch/REVIEW.md) · [Charge scopes](https://github.com/chemkg/chemrof/blob/main/autoresearch/CHARGE_SCOPE.md) · [Salt scopes](https://github.com/chemkg/chemrof/blob/main/autoresearch/SALT_SCOPE.md)
- **Identifiers.** Preserve ChEBI identifiers by default. A configurable
  molecular IRI policy uses InChIKeys, and a grouping hash identifies the
  canonical definition under the chosen settings. Referencing a genus by ID
  keeps a child hash stable when the genus changes. Referencing it by hash
  propagates the change. Neither a matching verdict vector on one corpus nor
  two different hashes settle logical equivalence. Namespace, ID mode and
  reference mode belong to policy. [Identifier policy and outstanding integration](../identifiers.md) · [Original question](https://github.com/chemkg/chemrof/issues/85) · [Implementation](https://github.com/chemkg/chemrof/pull/110)
- **Disagreements.** A mismatch can reflect a rule error, a resource convention
  or a missing assertion. Preserve the example, assess the evidence and link
  a suspected upstream defect to a finding with its confidence, detector and
  status. Local adoption and upstream confirmation are separate decisions.
  [Findings registry](../upstream-findings.md) · [Findings design](https://github.com/chemkg/chemrof/pull/111)
- **Reviewed labels.** In release 255 the combined-split structural macro F1
  across 259 classes was 0.544 against ChEBI and 0.982 against reviewed
  labels. Missing assertions can depress source agreement. The review sample
  oversamples disagreements and uses stratum weights. Members missed by both
  sources are poorly sampled. The same AI model authored definitions and
  reviewed labels, and both follow the recorded scopes. A high score can
  therefore conceal a shared mistake. Of 11,913 decided labels, 786 still
  disagreed with definitions. Independent chemical review remains open, and
  the eight origin/use classes have a separate track.
  [Evaluation and sampling](https://github.com/chemkg/chemrof/pull/123) · [Reviewed label policy](https://github.com/chemkg/chemrof/blob/main/src/data/reviewed_labels/README.md)

## What the tier experiment established

**Shipped baseline.** At the revision evaluated, the improvement loop could
accept a held-out F1 tie when the target’s **direct** tier fell, subject to
its aggregate dependent-score guard and charge/salt veto. It already checked
classification under alternative representations of the same structure.
That invariance check asks a different question from comparing verdicts
before and after editing a definition. [Baseline loop](https://github.com/chemkg/chemrof/blob/75163a1a2fcfaf7b092645c3e7381dcda1c5e503/autoresearch/loop.py) · [Representation invariance](../representation-invariance.md) · [Invariance tests](https://github.com/chemkg/chemrof/pull/120)

**Experimental tie-break.** A prototype also considered removal of an inherited
tier 3 dependency on a score tie. It compared the affected targets on both
sides of the edit, requiring identical benchmark membership vectors and
identical acceptances on reviewed structures for a tier-only win. Affected
classes could not acquire free code in that trade. The prototype enforced a
nonblank reason for exceptional free code. Quality improvements still went
through the existing score and scope checks.

| Release 255 comparison | Baseline and prototype |
|---|---|
| Direct tiers 1 / 2 / 3 / undefined | 249 / 18 / 0 / 2 |
| Effective tiers 1 / 2 / 3 / undefined | 2 / 265 / 0 / 2 |
| Verdicts changed over 267 defined targets × 189,597 structures | 0 of 50,622,399 |
| Verdicts changed over reviewed class–structure pairs | 0 of 11,981, including 74 separately judged structures |
| Held-out macro F1 against ChEBI, 268 targets with held-out positives | 0.536426 in both runs |
| Held-out weighted reviewed F1, macro across 267 defined targets | 0.973228 in both runs (259 structural 0.977808, eight origin/use 0.824940) |

All 269 per-target score and tier rows matched. The two undefined targets
had no membership vectors and contributed zero predictions to source scoring.
No benchmark target used tier 3. Synthetic tests exercised the tie-break
through a shared helper, nested predicates, genus, union and intersection.
An equivalent rewrite passed. One changed sibling verdict on a benchmark or
separately judged structure vetoed the tie. The corpus comparison establishes
regression safety on those inputs. Predictive improvement and equivalence on
unseen structures remain untested.

**Reproducing the baseline.** The comparison used ChEBI semsql release 255,
Python 3.12.9, RDKit 2026.03.5 and NumPy 2.5.5. Both runs used identical
historical pilot inputs, the committed 269 targets, separate fresh prediction
caches and matching input checksums. All 11,981 reviewed split assignments
matched before scoring. Regenerating inputs at the baseline revision produced
141,199 split groups instead of 141,180 and a different target list. Restoring
the target list alone left 3,868 reviewed split mismatches. A repeat needs
the historical split as well as the release and targets. The figures above
describe the recorded comparison. The published benchmark summary combines
both splits. [Public benchmark method and results](https://github.com/chemkg/chemrof/blob/75163a1a2fcfaf7b092645c3e7381dcda1c5e503/autoresearch/README.md)
