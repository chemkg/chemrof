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
['9,10-Dihydrojasmonic acid']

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

Whether a molecule belongs to a grouping class must not depend on how the
molecule is written. `chemrof check-invariance` rewrites every classification
example in several ways and checks that the verdict on each rewritten form
equals the verdict on the original. The full sweep takes a few seconds:

```bash
chemrof check-invariance
```

```text
variant	pass	FAIL	weak_fail	expected_fail
renumber	3770	0	0	0
kekule	754	0	0	0
aromatic	754	0	0	0
random_smiles	3770	0	0	0
explicit_h	754	0	0	0
inchi	692	0	54	0
10548 variants of 754 examples: 10494 pass, 0 FAIL, 54 weak_fail, 0 expected_fail
```

Above the summary it prints one tab-separated line per failure: the status, the
grouping, the example, the variant kind, both verdicts and the variant SMILES.

| variant kind | the molecule is rewritten as |
|---|---|
| `renumber` | the same graph with its atoms in a random order (`n` times) |
| `kekule` | the Kekulé form, with aromatic flags cleared |
| `aromatic` | the form with aromaticity perceived again |
| `random_smiles` | a random-rooted, non-canonical SMILES, parsed again (`n` times) |
| `explicit_h` | the graph with hydrogens as explicit atoms |
| `resonance` | a delocalised positive charge drawn on each other atom that can carry it; none for most molecules |
| `inchi` | a round trip through InChI |

| status | meaning |
|---|---|
| `pass` | the variant gets the original's verdict |
| `FAIL` | a variant other than `inchi` changed the verdict; the command exits 1 |
| `weak_fail` | only the InChI round trip changed it. InChI normalises tautomers and charges, so a zwitterion can come back as its neutral form; these do not count as failures |
| `expected_fail` | a change listed under `expected_failures` in `config.yaml`, each with a note |

To narrow the check while working on one definition, name the grouping and the
variants, and lower `n`:

```bash
chemrof check-invariance --grouping CHEBI:33853 --variants kekule,explicit_h --n 2
chemrof check-invariance --sample 100 --seed 7     # a reproducible random sample of examples
chemrof check-invariance --verbose                 # print every variant, not only failures
```

The defaults come from the `invariance:` section of `config.yaml`; any option
given on the command line overrides it, and `--config FILE` reads another file:

```yaml
invariance:
  variants: [renumber, kekule, aromatic, random_smiles, explicit_h, resonance, inchi]
  n: 5            # random renumberings and random SMILES per molecule
  seed: 42
  sample: 60      # examples checked by the default pytest run
  expected_failures: []   # {class_id, example_entity, variant, note}
```

The default `pytest` run (`tests/test_invariance.py`) checks a sample of
`sample` examples; `just check-invariance` runs the full sweep. The same check
from Python, for one grouping:

```pycon
>>> from collections import Counter
>>> from pathlib import Path
>>> from chemrof.grouping.evaluate import GroupingRegistry, load_definitions
>>> from chemrof.grouping.invariance import InvarianceConfig, check_invariance
>>> registry = GroupingRegistry(load_definitions(Path("src/data/examples/valid")), cache=False)
>>> config = InvarianceConfig.load(Path("config.yaml"), variants=("kekule", "explicit_h"), n=2)
>>> rows = check_invariance(registry, config, class_ids={"CHEBI:33853"})
>>> Counter(r["status"] for r in rows)
Counter({'pass': 12})

```

The registry must be built with `cache=False`. With the cache on, variants that
share a canonical SMILES would reuse the original's verdict and the check would
test nothing.

### What to do about a FAIL

A FAIL is a bug in the evaluator or in a definition, not in ChEBI. Common
causes are SMARTS patterns that assume aromatic flags (they miss the Kekulé
form) and degree queries such as `D` that count explicit hydrogen atoms. If the
change cannot be avoided, add it to `expected_failures` with a note explaining
why. [Representation invariance](../representation-invariance.md) describes how
the evaluator puts every input into a standard form, and
[Related formalisation work](../background/formalisation.md#where-formal-verification-could-go-next)
how the same property has been proved for canonical SMILES and Morgan
fingerprints in Lean.
