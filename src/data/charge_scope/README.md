# Charge and salt scopes

Which charge forms, and which salts, solvates and mixtures, each mirrored ChEBI class is meant to cover, with the evidence. ChEBI rarely says so in
its texts, so these are readings of how it files molecules. An agent made them; no curator has checked them yet. The second reader's reasons were edited for
neutral wording.

| what | where |
|---|---|
| charge: one decision per class, with evidence and a blind second reading | `chebi.tsv` |
| salts, solvates and mixtures: the same | `salts.tsv` |
| thresholds, overrides with reasons, defaults | `policy.yaml` |
| molecules the test checks, for each class and charge form | `probes.tsv` |
| columns and permitted values | `src/chemrof/schema/charge_scope.yaml` |
| what the charge forms mean, and `covers()` | `src/chemrof/charge_scope.py` |
| evidence for every class | `autoresearch/charge_evidence.tsv`, `autoresearch/salt_evidence.tsv` |

## Charge forms

`NEUTRAL`, `ANION` and `CATION` (made by losing or gaining protons), `PERMANENT_ION` (no proton transfer makes it
neutral, such as a quaternary ammonium, or none does without breaking up an aromatic ring, such as a flavylium), `ZWITTERION` (a proton on the cationic atom, so an uncharged tautomer
exists). A betaine or a nitro compound has no uncharged tautomer and is `NEUTRAL`.

The form does not depend on which resonance form is drawn ([how](../../docs/representation-invariance.md#resonance-forms)).

So a class for neutral compounds leaves out proton-transfer ions and zwitterions. Neutral does not mean "no net charge": permanent ions are
decided for each class.

Entities of several components are `SALT`, `PERMANENT_ION_SALT` (a salt of a permanent organic ion of either sign: quaternary ammonium, tetraphenylborate, ferrocyanide), `SOLVATE`, `MIXTURE`, or `DETACHED_PROTON` (one
compound whose proton is drawn apart; it counts with the mixtures).

## The decision

- `scope`: `NEUTRAL`, `ANION`, `CATION`, `ZWITTERION`, `SALT` or `EITHER`.
- `permanent_ions`, `zwitterions`: whether a class for neutral compounds covers these too.
- `salts`, `permanent_ion_salts`, `solvates`, `mixtures` (in `salts.tsv`): whether such an entity counts because a component is a member.
  Decided by ChEBI's 3-star entries (`salts.decide_by_stars` in the policy).
- `*_certainty`: `CLEAR`, `PRESUMED` (too few cases to tell) or `UNCLEAR` (evidence conflicts, or the second reader disagrees).

Definitions must follow the record: `tests/test_charge_scope.py` fails if one does not, and `loop.py try` refuses a
change that breaks it, whatever the score.

## Changing a scope

1. Edit `policy.yaml` (an override with a reason), or set `review_status: CONFIRMED` or `CORRECTED` on a row after checking it.
   Running `charge_scopes.py decide` or `salt_scopes.py decide` rewrites the record from the policy, so put corrections in the policy.
2. `uv run python autoresearch/charge_scopes.py decide`, or `salt_scopes.py decide`
3. `uv run python autoresearch/apply_charge_scopes.py` rewrites the definitions; then `charge_scopes.py probes`
4. `chemrof labels derive`, and `uv run pytest tests/test_charge_scope.py`
