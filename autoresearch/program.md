# Autoresearch on ChEMROF grouping definitions

You are improving the ChEMROF definitions of ChEBI's grouping classes. A fixed evaluator scores
each definition against reviewed membership labels (`src/data/reviewed_labels/`), and reports the score
against ChEBI's own classification beside it. (Run 1 used ChEBI's classification for both.) You change one class at a time; the harness
keeps the change if the score improves and reverts it if not. Repeat until the time is up.

## Files

| file | role | may you edit it? |
|---|---|---|
| `src/data/examples/valid/<Metaclass>-<name>.yaml` | grouping definitions, one per class | yes, through `loop.py try` |
| `src/chemrof/grouping/predicates.py` | shared predicate library | yes, through `loop.py try` |
| `src/data/findings/chebi.tsv` | suspected inconsistencies in ChEBI | yes |
| `config.yaml`, `prepare.py`, `evaluate.py`, `labels.py`, `loop.py`, `targets.tsv` | the benchmark | **no** |
| `../config.yaml`, `src/data/reviewed_labels/` | convention settings and labels | **no** (`loop.py try` adds labels) |
| `src/chemrof/grouping/{evaluate,properties}.py`, the schema | meaning of the definitions | **no** |
| `results.tsv` | one row per try | written by `loop.py` |

`loop.py try` refuses to run if a fixed file differs from its hash at the start of the run.

## Tiers

1. **Data.** An instance of a grouping metaclass (SMARTS, range, value, group count,
   differentiae, intersection, union, conjugate acid/base, zwitterion). No code.
2. **Shared predicate.** A genus plus a differentia that names a predicate of
   `predicates.py`. Predicates are compositions, describe a feature several classes could
   use, and never name a class.
3. **Free code** (`FreeCode` in the library). Last resort, with the reason stated.

Always try the lowest tier first. Never write a function for one class.

## Loop

1. `just ar status`: time left, tries, and classes from worst to best.
2. Pick a class. `just ar show CHEBI:n` prints ChEBI's text definition, the parents, the current
   definition, and **training-side** errors.
3. Write a manifest (below). `just ar probe FILE` scores it on the training half.
4. `just ar try FILE` applies each entry by itself, scores it on the held-out half, then commits
   or reverts it and appends to `results.tsv`.
5. Record inconsistencies you have observed as suspected findings. Go to 1.

```yaml
- class: CHEBI:22580
  note: what changed and why, one line
  definition: {type: GroupingBySmarts, genus: CHEBI:50860, description: ..., smarts_string: ...}
  helpers:            # optional: counted groups or helper groupings this needs
  - {id: "chemrof:Example", type: MolecularComponentGroupingClass, name: ..., description: ..., smarts_string: ...}
  predicates: path    # optional: a complete new version of predicates.py
```

## Keep rule

Keep a change only if the class's **held-out F1 against the reviewed labels improves**, or is equal while
the class moves to a **lower tier**. Otherwise revert. In addition the harness reverts a change whose loss
over the target classes that depend on it (genus, counted group, shared predicate) outweighs the gain.
The ChEBI score is logged and does not decide anything (`score_against` in `config.yaml` switches it).

The labels are a sample of what the run 1 definitions accepted and what ChEBI lists. When a changed
definition accepts molecules outside that sample, up to six on each side of the split are reviewed blind
before it is scored. Loosening a definition therefore costs what it should.

The charge forms, salts, solvates and mixtures a class covers are policy, recorded in `src/data/charge_scope/`. A change that contradicts them is
refused whatever its score; use the genus `chemrof:NeutralOrganicMolecule` or `chemrof:NeutralOrPermanentlyChargedOrganicMolecule`.

Labels follow the conventions in `config.yaml`. The ones that matter most often: a ring system counts when it is fused into a larger one,
and a derivative must keep the named group or skeleton. Classes defined by origin or use are scored on a separate track.

## Rules

- **Say what the class means.** A definition must be a reading of ChEBI's text definition and name.
  Do not add conditions whose only purpose is to reproduce which links ChEBI happens to list: "alcohol, but not if
  it is also a steroid" would score better and misstate the class. If a definition is right and the score is
  low because ChEBI does not list every member, leave it and record the finding. The same holds for
  a reviewed label you believe is wrong: say so in the report, do not fit it and do not change it.
- Do not list individual molecules, or names, in any form.
- Held-out errors are never shown. Do not go looking for them.
- Record what looks inconsistent in ChEBI, as an observation, in `src/data/findings/chebi.tsv` (format:
  `src/docs/upstream-findings.md`), as `SUSPECTED` (`PROBABLE` is for what a person has checked).
- If a class cannot be defined from structure (biosynthetic origin, use), say so in the report.
- Nothing is pushed.
