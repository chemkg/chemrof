# Grouping metaclasses

A chemical grouping class such as "long-chain fatty acid" or "carboxylic acid anion"
can be written in ChEMROF as **data**: an instance of a grouping metaclass, with no
per-class code. The same definition is used both to classify structures and, for most
metaclasses, to generate an OWL axiom.

```yaml
# src/data/examples/valid/GroupingByGenusAndDifferentiae-long_chain_fatty_acid.yaml (excerpt)
id: CHEBI:15904
name: long-chain fatty acid
description: A fatty acid with a main chain of 13 to 22 carbons.
genus: CHEBI:35366            # fatty acid
differentiae:
- counted_group: chemrof:AcylChainC13
  min_value: 1
- counted_group: chemrof:AcylChainC23
  min_value: 0
  max_value: 0
classification_examples:
- example_entity: CHEBI:168416
  name: 9-tridecynoic acid
  smiles_string: CCCC#CCCCCCCCC(=O)O
  expected_member: true
```

Examples with `known_definition_disagreement: true` record a case where the
definition and ChEBI disagree. They document a limit of the definition (or an error
in ChEBI) rather than a test failure. An example may also carry
`upstream_finding: <finding_id>`, pointing to the [upstream finding](upstream-findings.md)
that explains the disagreement.

The definitions are the declarative successor to the generated programs of
[C3P](background/c3p.md). To write one, follow
[Add a grouping definition](how-to/add-grouping-definition.md).

## Metaclasses

| metaclass | definition | tier | OWL |
|---|---|---|---|
| `GroupingBySmarts` | genus and a SMARTS substructure | 1 | `SubClassOf(genus)`, SMARTS as annotation |
| `GroupingByGenusAndRangeRestriction` | genus and an integer property in a range | 1 | EquivalentClasses |
| `GroupingByGenusAndPropertyValue` | genus and a property equal to a value | 1 | EquivalentClasses |
| `GroupingByGenusAndGroupCount` | genus and min/max occurrences of a group | 1 | EquivalentClasses (qualified cardinality) |
| `AcidAnionGroupingClass` | conjugate bases of a grouping's members | 1 | EquivalentClasses |
| `BaseCationGroupingClass` | conjugate acids of a grouping's members | 1 | EquivalentClasses |
| `ZwitterionGroupingClass` | zwitterionic tautomers of a grouping's members | 1 | EquivalentClasses |
| `GroupingByGenusAndDifferentiae` | genus and several differentiae (property values, ranges, group counts) | 2 | EquivalentClasses |
| `GroupingByIntersection` | members of all of several groupings | 2 | EquivalentClasses |
| `GroupingByUnion` | members of any of several groupings | 2 | EquivalentClasses |
| `GroupingByGenusAndComponent` | multi-component entities, such as salts, with a component in a given grouping | 2 | EquivalentClasses |

Counted groups (carboxy group, hydroxy group, ...) are `MolecularComponentGroupingClass`
instances carrying a SMARTS. An occurrence is a distinct atom matching the SMARTS's
first atom.

The acid/base metaclasses are **charge-agnostic** about the grouping they refer to.
ChEBI keeps an acid, its anions, cations and zwitterion as separate classes. So the
evaluator neutralises a molecule and tests the neutral parent against the referenced
grouping, then compares net charges. A specific charge state (e.g. acyl-CoA(4-)) adds
a differentia on `elemental_charge`.

A **component** grouping matches the parts of an entity as they are, which is what its OWL axiom (`has part` some class)
states. The acetate in sodium acetate is not a carboxylic acid. To cover the salts of an acid, name an `AcidAnionGroupingClass`
of the acid in `component_in_class`.

## Properties

The properties named in definitions are ChEMROF slots. `src/chemrof/grouping/properties.py`
computes them with RDKit:

- whole molecule: `carbon_atom_count`, `heteroatom_count`, `ring_count`,
  `aromatic_ring_count`, `heterocyclic_ring_system_size` (rings in the largest ring system
  with a ring heteroatom), `elemental_charge`, `carbon_carbon_double_bond_count`,
  `carbon_carbon_triple_bond_count`, `longest_chain_carbon_number` (carbons in the largest
  acyl carbon skeleton; defined when there are several)
- characteristic (acyl) chain: `carbon_number`, `carbon_number_parity`, `is_branched`,
  `carbon_carbon_double_bond_number`, `carbon_carbon_triple_bond_number`. The chain is
  the carbon skeleton bonded to the carbonyl carbon of a carboxylic acid, carboxylate,
  ester or thioester. It is undefined when a molecule has two or more chains.

### Shared predicates

A differentia can also name a predicate of `src/chemrof/grouping/predicates.py` in its
`on_property` slot, for a structural feature that has no ChEMROF slot. The library includes charge-form, component-count and
ring-system predicates.
A definition can reuse one directly or use a named composition built with
`Has`, `Count`, `AllOf`, `AnyOf` and `Not`. In the autoresearch benchmark,
tier measures use of library predicates or free code. Differentiae,
intersections and unions can therefore be tier 1 there. The table above
describes the shape of a metaclass. See [Classification decisions](explanations/classification-decisions.md)
for the distinction between direct and inherited predicate use.

## Checking definitions

```bash
chemrof check-groupings                       # evaluate all classification examples
chemrof classify-groupings "NCC(=O)O"         # list the groupings glycine belongs to
chemrof check-invariance                      # verdicts must not depend on how a molecule is written
```

See [Check grouping definitions](how-to/check-groupings.md) for what the output
means, and [Representation invariance](representation-invariance.md) for
why verdicts must not depend on how a molecule is written. Each definition also has a content-based hash, printed by
`chemrof grouping-id` (see [Identifier policy](identifiers.md#grouping-classes)).

`chebi-scratch/groupings/` benchmarks 121 of the definitions against ChEBI's own
classification, with a coverage table and a hand audit of the disagreements.

## What is not done yet

- `MolecularDerivativeGroupingClass` and several other `MoleculeGroupingClass`
  subclasses in the schema (`MoleculeGroupingClassDefinedByComponents`,
  `ChemicalSaltGroupingClass`, ...) have no evaluator. Definitions using them are
  skipped by `check-groupings` and `classify-groupings`.
- There is no metaclass for classes defined by biosynthetic origin or by a
  position on a numbered skeleton.
- SMARTS groupings render to OWL only as `SubClassOf(genus)`, so an OWL reasoner
  cannot classify molecules into them.
