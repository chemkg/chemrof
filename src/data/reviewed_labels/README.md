# Reviewed class membership labels

`chebi.tsv` holds verdicts on whether a molecule belongs to a ChEBI grouping class, judged from
the class's definition text and the molecule's structure. ChEBI does not list every is_a link
that a class's text implies, so scoring a definition against ChEBI alone can count a correct
answer against it.

**Every label is agent-reviewed and pending a chemist's check** (`review_status: AGENT_REVIEWED`).

| what | where |
|---|---|
| format (LinkML) | `src/chemrof/schema/reviewed_labels.yaml` |
| choices: file location, sample sizes, seed, reviewers, class guidance, origin track | `policy.yaml` |
| convention settings | `conventions:` in `config.yaml`; options and wording in `src/chemrof/conventions.py` |
| answers to the open questions, one per option | `chebi_conventions.tsv` |
| definitions the strata were drawn from | `sampling_definitions.yaml` |
| code | `src/chemrof/reviewed_labels.py`, `autoresearch/labels.py` |
| check the files | `chemrof labels validate` |
| re-derive verdicts after changing a convention | `chemrof labels derive` |
| labels the current definitions contradict | `disagreements.tsv`, written by `chemrof labels disagreements` |
| score with it | `just ar-eval out.tsv --reviewed` |

## Sample

For each class, molecules are drawn at random from four strata, half from each side of the
benchmark's training/held-out split:

| stratum | ChEBI | ChEMROF definition | drawn |
|---|---|---|---|
| `AGREED_MEMBER` | member | accepts | 10 |
| `APPARENT_FALSE_POSITIVE` | not a member | accepts | 16 |
| `APPARENT_FALSE_NEGATIVE` | member | rejects | 10 |
| `NEAR_NEGATIVE` | not a member, but in a parent class | rejects | 4 |

The strata come from the definitions at commit `c0953b29`. A stratum with fewer molecules is
taken whole. Scores weight each label by the number of molecules it stands for, recomputed for the
star ratings and split sides being scored. Because the weights belong to the sample, a changed
definition can be scored with the same labels. If it accepts molecules outside the sampled strata, some of
those are reviewed first and added as `NEWLY_ACCEPTED`, so a definition cannot gain by accepting molecules nobody checked.

## Verdicts and conventions

`verdict` is what the reviewer said: `IN`, `OUT`, `UNCLEAR`, or `CONVENTION` with the open question it
depends on. Scores use `resolved_verdict`, which is derived from `verdict` and the convention settings:

- For every open question a blind reviewer answered under each option of the setting
  (`chebi_conventions.tsv`). Changing a setting and running `chemrof labels derive` picks the other answer.
- Charge follows the class's recorded scope (`conventions.charge: recorded_scope`, `src/data/charge_scope/`): a molecule outside it is out, and
  one inside it is judged on structure alone. The reviewer's own reading of charge stays in `verdict`.
- Salts, solvates and mixtures follow the class's recorded salt scope in the same way: one inside it is judged on its main component.
- `CHARGE_PROBE` labels are ions, zwitterions, salts, solvates and mixtures added so that every class has some where ChEBI has any. Uncharged molecules, charged ones and
  entities of several components are weighted separately within a stratum.
- Salts, mixtures and ions were asked about even where the first review had decided, because those settings apply to them too.
- Where several conventions apply, one that puts the molecule out is enough.
- `EXCLUDED` labels rest on origin or use and are left out of the structural score. `UNDECIDED` ones are not settled by
  any setting, usually because stereochemistry is missing.

## Labels a definition gets wrong

`disagreements.tsv` lists every decided label that the current definition contradicts, in both directions. A test fails if the list is out of date, so a change
that creates or removes one shows in its diff. `handling` is `KEPT` where the definition is right on purpose and the policy file gives the reason
(`kept_disagreements`), and `OPEN` everywhere else: known, but not examined one by one. An `OPEN` row can be a fault of the definition or of the label.

A score does not show these. It is a weighted mean, and a contradicted label often stands for only a few molecules.

## Checking labels as a chemist

Rows with `spot_check: true` are a random subset to start with. Set `review_status` to
`CHEMIST_CONFIRMED`, or correct `verdict` and `reason` and set `CHEMIST_CORRECTED`. Add yourself
to `reviewers` in the policy and put that key in `reviewer`.
