# Benchmark and improvement loop for grouping definitions

Definitions of 267 ChEBI grouping classes, written as data (instances of ChEMROF grouping metaclasses), scored against ChEBI and against
reviewed labels. ChEBI release 255.

> **Everything here was made by AI agents: the definitions, the labels, the second readings and the charge and salt scopes. No chemist or
> ChEBI curator has checked any of it.** Entries in the findings file are suspected inconsistencies, not established errors, and none has been reported.

## Result

Macro F1 of the definitions as they are now, over 259 classes defined by structure:

| scored against | all entries | 3-star entries | 2-star entries |
|---|---|---|---|
| ChEBI's own classification | **0.544** | 0.707 | 0.377 |
| reviewed labels | **0.982** | 0.969 | 0.974 |

The star columns cover the 196 classes with enough members and labels of both ratings. 169 of the classes had a definition before; 98 were defined here.

Per class: `final.tsv`; totals: `final.yaml`; every try of the loop: `results.tsv` (392 tries, 294 kept).

**How to read these numbers**

- **A mean hides single errors.** The definitions contradict 786 reviewed labels in 162 classes, all listed in `src/data/reviewed_labels/disagreements.tsv`; 784 of them have not been examined one by one.
- **The reviewer and the author of the definitions are the same AI model.** They may share misreadings, which no score here would show.
- **Scores from different steps below do not use the same labels.** Labels were added and conventions settled along the way. Each step compares like with like.
- **Part of the reviewed score is by construction.** Labels follow the recorded charge and salt scopes, and the definitions were made to follow them too. For salts the whole
  (tiny) gain is by construction.
- Recall against reviewed labels is an upper bound: members that neither ChEBI nor any scored definition accepts are mostly unseen.
- In a separate blind audit after the second run, 640 accepted molecules that no label covered had a precision of 0.969 (standard error 0.007). It was not repeated after the scopes were applied. See `audit.tsv`.
- The ChEBI score stays near 0.54 because ChEBI does not list every member its class texts imply. Of the molecules that only a definition accepted,
  the reviewer accepted about 7 in 10.

## What was done

1. **First run**, keeping a change if it agreed better with ChEBI. Held-out F1 against ChEBI rose from 0.271 to 0.530. The rule also rewarded
   definitions for reproducing which links ChEBI happens to list.
2. **Reviewed labels** (`src/data/reviewed_labels/`): 11,981 labels from a stratified sample, judged by an agent that did not see the definitions, ChEBI's verdict or molecule names.
   Seven conventions, such as whether a fused ring counts, are settings in `config.yaml`.
3. **Second run**, keeping a change if it agreed better with the reviewed labels. Reviewed F1 rose from 0.929 to 0.978 on the labels of that time, and the ChEBI score did not move.
4. **Charge scopes** ([CHARGE_SCOPE.md](CHARGE_SCOPE.md)): which charge forms each class covers, recorded per class and applied as policy. On labels that include ions, 0.973 to 0.982.
5. **Salt scopes** ([SALT_SCOPE.md](SALT_SCOPE.md)): the same for salts, solvates and mixtures. 0.9815 to 0.9818, all of it by construction.
6. **Review follow-up** ([REVIEW.md](REVIEW.md)): three definitions corrected or explained, component matching brought into line with its OWL axiom, and verdicts made independent of the resonance form drawn.

## Differences from ChEBI

How often the reviewer's verdict differs from ChEBI's listing, by star rating (weighted to all molecules, averaged over classes):

| | members the reviewer left out | molecules only a definition accepted that the reviewer took in |
|---|---|---|
| 3-star | 7% | 50% |
| 2-star | 31% | 77% |

These are differences between an AI reviewer and ChEBI under this project's conventions. They are not an error rate of ChEBI.

`src/data/findings/chebi.tsv` holds the individual observations, all `SUSPECTED` unless a person checked them. 20 were withdrawn when definitions or scopes changed, with the reason.
`tautomer_flips.tsv` lists 52 classes whose verdict depends on which tautomer is drawn.

## Weakest classes

L-proline derivative (0.65), monosaccharide (0.81), and classes defined by origin or use, which structure can only approximate: terpenoid indole alkaloid (0.58), tannin (0.74),
icosanoid (0.82), beta-lactam antibiotic (0.83). The eight origin classes are scored apart.

## Running it

A ChEBI semsql build is needed (`chebi_db` in `config.yaml`). Derived data goes to `cache/`, which is not committed.

```bash
just ar-prepare                       # build the benchmark data
just ar-eval out.tsv --reviewed       # score the definitions in the working tree
just ar status                        # needs `just ar start` first; see program.md
```

Reviewing labels calls the `claude` command line and costs money. The committed records and labels are enough for everything else.

| file | what |
|---|---|
| `program.md` | instructions the loop's agent works under |
| `prepare.py`, `evaluate.py`, `loop.py`, `config.yaml`, `targets.tsv` | the benchmark and the loop |
| `labels.py`, `audit.py`, `tautomers.py`, `convention_findings.py` | reviewing, auditing, tautomer check, findings from conventions |
| `charge_*.py`, `salt_*.py`, `apply_charge_scopes.py` | the scopes: evidence, decisions, rewriting the definitions, consequences |
