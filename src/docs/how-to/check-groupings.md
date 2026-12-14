# Check grouping definitions

Two checks keep the grouping definitions honest. `chemrof check-groupings`
tests each definition against its classification examples. `chemrof
check-invariance` tests that a verdict does not change when the same molecule
is written differently.

## check-groupings

```bash
chemrof check-groupings
```

```text
754 examples: 542 pass, 212 known disagreements, 0 fail
```

Every classification example gets one of three statuses:

| status | meaning |
|---|---|
| `pass` | the definition agrees with `expected_member`, and the example is not flagged |
| `known_disagreement` | the definition disagrees with `expected_member`, and the example says so (`known_definition_disagreement: true`) |
| `FAIL` | the definition disagrees and the example is not flagged, **or** the example is flagged but the disagreement no longer occurs |

The command exits with status 1 if any example fails, so it can run in CI.
`--verbose` prints every example rather than only the failures, and
`--definitions DIR` reads another directory.

The same rows are available from Python:

```pycon
>>> from collections import Counter
>>> from pathlib import Path
>>> from chemrof.grouping.evaluate import GroupingRegistry, check_examples
>>> rows = check_examples(GroupingRegistry.from_directory(Path("src/data/examples/valid")))
>>> sorted(Counter(r["status"] for r in rows))
['known_disagreement', 'pass']
>>> [r["example_name"] for r in rows if r["class_id"] == "CHEBI:15904" and r["status"] == "known_disagreement"]
['9,10-Dihydrojasmonic acid', '3-methyl lauric acid']

```

### What to do about a FAIL

1. **The definition changed and an example now disagrees.** Decide which is
   right from the structure. If the definition is wrong, fix it. If ChEBI's
   answer is wrong, flag the example and record an
   [upstream finding](add-upstream-finding.md).
2. **A flagged disagreement went away.** A fix to the definition or to the
   evaluator made the two agree. Remove `known_definition_disagreement` (and
   `upstream_finding`, if the finding no longer applies).
3. **An evaluator change moved many verdicts at once.** Compare the
   `--verbose` output before and after the change. A shift in a computed
   property, such as how the characteristic chain is found, shows up across a
   whole family of classes.

Known disagreements are kept on purpose. They document the limits of a
definition and the places where ChEBI's hierarchy is incomplete. The grouping
detector (`chemrof findings detect-groupings`) turns some of them into
`SUSPECTED` upstream findings; see [Upstream findings](../upstream-findings.md#the-grouping-detector).

## check-invariance

!!! note "Not yet merged"
    The representation-invariance check is being added in a separate pull
    request ([#120](https://github.com/chemkg/chemrof/pull/120)) and is not on
    `main` yet. This section will document `chemrof check-invariance` once that
    pull request is merged.

The property it tests: whether a molecule belongs to a grouping class must not
depend on how the molecule is written. Atom order, Kekulé versus aromatic
form, explicit versus implicit hydrogens, and the choice among equivalent
SMILES strings should all give the same verdict. The
[Related formalisation work](../background/formalisation.md#where-formal-verification-could-go-next)
page explains why this matters and how the same property has been proved for
canonical SMILES and Morgan fingerprints in Lean.
