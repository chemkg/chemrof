# Add a grouping definition

A grouping definition is a YAML file describing one chemical class as an
instance of a grouping metaclass. This guide adds a definition for *odd-chain
fatty acid*: a fatty acid whose characteristic chain has an odd number of
carbon atoms.

## 1. Check it is not already there

Definitions live in `src/data/examples/valid/`, one per file, named
`<Metaclass>-<name>.yaml`.

```bash
grep -l "name: odd-chain fatty acid" src/data/examples/valid/*.yaml
chemrof classify-groupings "CCCCCCCCCCCCCCC(=O)O"   # pentadecanoic acid
```

If ChEBI has the class, use its CHEBI ID as `id`. If not, use a `chemrof:` ID
in UpperCamelCase, as `chemrof:OddNumberedFattyAcylCoA` does. ChEBI has no
odd-chain fatty acid class, so this example uses `chemrof:OddChainFattyAcid`.

## 2. Choose a metaclass

Pick the simplest metaclass that states the definition (the full list, with
OWL renderings, is in [Grouping metaclasses](../grouping-definitions.md)):

| the definition says | metaclass |
|---|---|
| a parent class plus a substructure | `GroupingBySmarts` |
| a parent class plus a number in a range (chain length, ring count, charge) | `GroupingByGenusAndRangeRestriction` |
| a parent class plus a property with a fixed value (branched, odd parity) | `GroupingByGenusAndPropertyValue` |
| a parent class plus a number of occurrences of a group | `GroupingByGenusAndGroupCount` |
| a parent class plus several of the above | `GroupingByGenusAndDifferentiae` |
| members of all, or any, of some classes | `GroupingByIntersection`, `GroupingByUnion` |
| salts, solvates or mixtures with a component in some class | `GroupingByGenusAndComponent` |
| the charged forms of another class | `AcidAnionGroupingClass`, `BaseCationGroupingClass`, `ZwitterionGroupingClass` |

Prefer a non-SMARTS metaclass where one fits. Those render to an OWL
`EquivalentClasses` axiom, so a reasoner can use them. A SMARTS grouping
renders only as `SubClassOf(genus)`.

Odd chain length is a property with a fixed value, so the metaclass is
`GroupingByGenusAndPropertyValue`, with genus *fatty acid* (CHEBI:35366) and
the property `chemrof:carbon_number_parity`. The properties the evaluator can
compute are listed in [Grouping metaclasses](../grouping-definitions.md#properties).

## 3. Write the file

Create `src/data/examples/valid/GroupingByGenusAndPropertyValue-odd_chain_fatty_acid.yaml`:

```yaml
id: chemrof:OddChainFattyAcid
name: odd-chain fatty acid
description: A fatty acid whose characteristic chain has an odd number of carbon atoms.
genus: CHEBI:35366
on_property: chemrof:carbon_number_parity
value: odd
classification_examples:
- example_entity: CHEBI:42504
  name: pentadecanoic acid
  smiles_string: CCCCCCCCCCCCCCC(=O)O
  expected_member: true
- example_entity: CHEBI:15756
  name: hexadecanoic acid
  smiles_string: CCCCCCCCCCCCCCCC(=O)O
  expected_member: false
```

Add at least two positive and two negative examples. Take them from ChEBI
where possible, with their CHEBI IDs, and choose negatives that are near
misses: members of the genus that fail the differentia. A negative from a
different part of chemistry tests nothing.

If the definition and ChEBI disagree on a molecule and you have checked that
the definition is right, keep the example, set `expected_member` to ChEBI's
answer and add `known_definition_disagreement: true`. If ChEBI looks wrong,
record it as an [upstream finding](add-upstream-finding.md) and link it from the
example with `upstream_finding: <finding_id>`.

## 4. Test it

The examples can be checked before the file is written, from Python:

```pycon
>>> from pathlib import Path
>>> from chemrof.grouping.evaluate import GroupingRegistry, check_examples, load_definitions
>>> new = {
...     "id": "chemrof:OddChainFattyAcid",
...     "type": "GroupingByGenusAndPropertyValue",
...     "name": "odd-chain fatty acid",
...     "genus": "CHEBI:35366",
...     "on_property": "chemrof:carbon_number_parity",
...     "value": "odd",
...     "classification_examples": [
...         {"name": "pentadecanoic acid", "smiles_string": "CCCCCCCCCCCCCCC(=O)O", "expected_member": True},
...         {"name": "hexadecanoic acid", "smiles_string": "CCCCCCCCCCCCCCCC(=O)O", "expected_member": False},
...     ],
... }
>>> registry = GroupingRegistry(load_definitions(Path("src/data/examples/valid")) + [new])
>>> [(r["example_name"], r["status"]) for r in check_examples(registry) if r["class_id"] == new["id"]]
[('pentadecanoic acid', 'pass'), ('hexadecanoic acid', 'pass')]

```

Once the file is in place, run the three checks:

```bash
chemrof check-groupings          # every definition against its examples
make test-examples               # every example file against the LinkML schema
chemrof grouping-id --only chemrof:OddChainFattyAcid   # its content-based hash
```

`check-groupings` must report `0 fail`. See
[Check grouping definitions](check-groupings.md) for what its statuses mean.

## 5. Commit

Commit the YAML file on a branch and open a pull request. In the description,
say where the definition came from (the ChEBI definition text, a textbook) and
list any known disagreements with ChEBI.

## When no metaclass fits

Some classes cannot be stated with the current metaclasses: those defined by
biosynthetic origin (most terpenoid classes), "derivative of" classes, and
definitions that need a position on a numbered skeleton. Do not force them into
a SMARTS that only approximates the class. Open an issue describing the
definition instead; it may need a new metaclass or a new computed property.
