# Declarative ChEBI grouping classes: coverage evidence

Can ChEBI's structural grouping classes be written as data (instances of ChEMROF
grouping metaclasses) rather than as code, one function per class as C3P does?
This directory holds the benchmark that tests 121 such definitions against ChEBI.

- **tier 1**: the class is one instance of a grouping metaclass (`GroupingBySmarts`,
  `GroupingByGenusAndRangeRestriction`, `GroupingByGenusAndPropertyValue`,
  `GroupingByGenusAndGroupCount`, `AcidAnionGroupingClass`, `BaseCationGroupingClass`,
  `ZwitterionGroupingClass`).
- **tier 2**: genus plus several differentiae, or a combination of named groupings
  (`GroupingByGenusAndDifferentiae`, `GroupingByIntersection`, `GroupingByUnion`).
- **tier 3**: free code. Nothing here uses it.

The definitions are the `src/data/examples/valid/<Metaclass>-<name>.yaml` files. Each
has positive and negative `classification_examples` taken from ChEBI, and the
`tests/test_groupings.py` suite and `chemrof check-groupings` evaluate them all.
Class definitions contain no code. The named properties they use (`carbon_number`,
`heteroatom_count`, ...) are computed in `src/chemrof/grouping/properties.py`, and
group counts use the counted group's SMARTS.

## Recipe

```bash
# export from a semsql ChEBI database (oaklib's ~/.data/oaklib/chebi.db, Dec 2026 build)
sqlite3 -separator $'\t' chebi.db "select subject, predicate, value from statements \
  where subject like 'CHEBI:%' and predicate in ('rdfs:label','chemrof:smiles_string','chemrof:charge');" > chebi_props.tsv
sqlite3 -separator $'\t' chebi.db "select subject, object from entailed_edge \
  where predicate='rdfs:subClassOf' and subject like 'CHEBI:%' and object like 'CHEBI:%';" > chebi_isa_closure.tsv
uv run python chebi-scratch/groupings/benchmark.py src/data/examples/valid EXPORT_DIR -o benchmark.tsv
uv run python chebi-scratch/groupings/report.py src/data/examples/valid benchmark.tsv > coverage.md
```

Two samples of up to 500 are drawn per class. The positives are ChEBI's transitive
is_a members with a concrete SMILES. The negatives are members of the nearest ChEBI
ancestor of the definition's genus that ChEBI does not place in the class.
`--write-examples` picks the classification examples: the two smallest agreeing
positives and negatives, plus the smallest false negative and false positive, flagged
`known_definition_disagreement: true`.

## Results

`coverage.md` has the full table. In summary:

| | classes |
|---|---|
| ChEBI classes defined and benchmarked | 121 (113 new, plus the 8 existing fatty acyl-CoA groupings) |
| tier 1 / tier 2 | 102 / 19 |
| render to an OWL EquivalentClasses axiom | 80 (all except the SMARTS groupings) |
| SMARTS only (OWL gets `SubClassOf genus` plus the SMARTS as an annotation) | 41 |
| recall against ChEBI >= 0.9 / >= 0.8 | 79 / 101 |
| verdict: fits / fits with gaps / fits modulo a ChEBI convention | 78 / 32 / 6 |
| verdict: approximate / did not fit | 3 / 2 |

The two misfits are monoterpenoid and tetraterpenoid. ChEBI defines both
biogenetically ("derived from"), so carbons can be lost or rearranged. The three
approximate classes are monoterpene, sesquiterpene and bile acid.

### Precision against ChEBI is not precision

"Precision vs ChEBI" is often low (alcohol 0.06, diol 0.11, saturated fatty acid
0.09). ChEBI's asserted hierarchy is incomplete: most molecules with a secondary
alcohol group are not asserted under "secondary alcohol". It is also sometimes wrong:
piperazines sit under acyl-CoA, esters under carboxylic acid, and alcohols under
hydrocarbon. So I hand-audited 127 disagreements across 18 classes (the smallest
three FN and FP per class, plus a random sample for six low-agreement classes) and
judged each from the structure:

| judgement | n | share |
|---|---|---|
| ChEBI is wrong or incomplete (the definition is right) | 78 | 61% |
| the definition is wrong | 25 | 20% |
| convention ambiguity (phenolic vs alcoholic OH, which charge states a class includes, "deoxy" position) | 24 | 19% |

The per-item judgements of this audit were not kept, only these totals. The ChEBI errors it
names are recorded as findings in `src/data/findings/chebi.tsv` (topic `grouping-audit`), each
re-checked from the structure. `chemrof findings detect-groupings` turns the remaining
disagreements into SUSPECTED findings (see `src/docs/upstream-findings.md`).

Most definition errors were in monoterpenoid (6/6), hexose (uronic acids), sterol
and bile acid. The hexose and sterol definitions were then fixed: excluding carboxy
groups from monosaccharide, and dropping a heteroatom limit from sterol. Sterol
recall went from 0.33 to 0.88.

### Recurring patterns that needed new metaclasses

- **genus + count of a group**: mono/di/tri/tetracarboxylic acid, diol, triol,
  polyol, mono/di/triglyceride, nucleoside (0 phosphates), nucleotide (>= 1),
  amino acid (>= 1 amino group). Handled by `GroupingByGenusAndGroupCount`; renders
  to OWL qualified cardinality on `chemrof:has_group`.
- **several differentiae**: alkane, alkene, cycloalkane, fatty acid, sterol,
  monosaccharide. Handled by `GroupingByGenusAndDifferentiae`.
- **intersection or union of named classes**: aromatic amino acid, aldohexose,
  ketohexose, purine ribonucleoside, aldose-or-ketose.
- **conjugate base, conjugate acid or zwitterion of a grouping**. These are
  charge-agnostic: the member is neutralised and its parent tested against the
  referenced grouping. 16 classes use them (carboxylic acid anion, fatty acid anion,
  amino-acid cation, amino-acid zwitterion, ...), with recall up to 0.99. A specific
  charge is a further differentia: acyl-CoA(4-) is acyl-CoA oxoanion with
  elemental_charge -4, recall 0.97, and dicarboxylic acid dianion is a dicarboxylic
  acid anion with 2 carboxylate groups, recall 0.98.
- **negation**: "fatty acid" excludes alpha-amino acids. This is written as a zero
  count of an alpha-amino-acid motif group, so no complement metaclass was needed.

### What did not fit, and why

- **Biogenetic classes** (terpenoids, apocarotenoids): the definition refers to
  biosynthetic origin, not to a structure.
- **Positional differentiae** ("carboxy group on the steroid side chain", "OH at
  position 3"): position 3 worked by writing it into a skeleton SMARTS, but this is
  SMARTS (non-OWL). A locant-aware property would need a skeleton numbering.
- **ChEBI conventions that differ by class**: whether phenolic OH counts as hydroxy;
  whether a chain-length class counts total carbons or tail carbons (ChEBI files C22
  acids under both long- and very long-chain); whether a neutral class also holds
  anions. These need an explicit choice, not a new metaclass.
- **Derivative classes** (monosaccharide derivative, amino sugar under
  monosaccharide): "derivative of" is not structural without a similarity or
  substructure-with-substitution rule. `MolecularDerivativeGroupingClass` exists in
  the schema but has no evaluator.

## Follow-ups

- A `longest_chain_carbon_number` property, to match ChEBI's chain-length convention.
- Locant-aware properties on standard skeletons (steroid, purine, sugar positions).
- An evaluator for "derivative of X" (for example X's skeleton plus substituents).
- Run the benchmark on all ~17k ChEBI grouping classes. The 121 here were picked
  across subtrees, not at random.
