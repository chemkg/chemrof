# Upstream findings

Building ChEMROF keeps turning up errors in the resources it draws on: is_a links in ChEBI
that contradict the parent's definition, Wikidata items whose label says cis while every
structure says trans, grouping classes that carry a member's structure, and SMILES that lose
their E/Z configuration on export. These used to end up scattered across pull request
descriptions and code comments. **Findings** record them in one structured place, so they
can be counted, re-checked and reported upstream.

Most findings come from automated checks, so the model is built for re-running: a finding has a
deterministic ID, and running a check again updates its findings instead of adding copies.

## Where things are

| what | where |
|---|---|
| schema (LinkML, maintained by hand) | `src/chemrof/schema/findings.yaml` |
| policy: resources, defect types, causes, ID rules, detector settings | `src/data/findings/policy.yaml` |
| findings, one TSV per resource | `src/data/findings/chebi.tsv`, `src/data/findings/wikidata.tsv`, ... |
| KGCL change requests (generated) | `src/data/change_requests/<resource>/<topic>.kgcl` |
| code | `src/chemrof/findings/` |
| CLI | `chemrof findings ...` |

## The model

A finding (`UpstreamFinding`) is adapted from the `SourceDefect` class of
[ai-gene-review](https://github.com/ai4curation/ai-gene-review). It keeps that class's split
between what the source says and what it should say, its requested changes, confidence levels
and report statuses. From [DisMech](https://github.com/monarch-initiative/dismech)'s ontology
change proposals it takes two more ideas: a date for when the source was actually checked, and a
local status that is separate from the upstream request.

| slot | meaning |
|---|---|
| `finding_id` | `chemrof.finding:<hash>`, a short hash of resource, record, defect type and asserted value (the corrected value when nothing is asserted, as for a missing link) |
| `resource` | the resource that must fix it (a key of `resources` in the policy) |
| `record`, `record_label` | the defective record (`CHEBI:83281`, `wd:Q27098078`) |
| `slot` | the field holding the wrong value, in the resource's terms (`rdfs:subClassOf`, `chemrof:smiles_string`, `P683`) |
| `defect_type` | what is wrong (a key of `defect_types` in the policy) |
| `asserted_value` | what the resource says now; empty for an absence |
| `corrected_value`, `corrected_label` | what it should say, when known |
| `requested_change` | `REPOINT`, `DELETE_VALUE`, `DELETE_ROW`, `ADD` or `CHECK` |
| `cause` | how the error most likely arose (a key of `causes` in the policy) |
| `confidence` | `CONFIRMED`, `PROBABLE` or `SUSPECTED` (see below) |
| `explanation` | self-contained text that can be pasted into a report |
| `supported_by` | URLs or CURIEs of the evidence |
| `affected_records` | other records the defect affects, e.g. members of a misplaced class |
| `detected_by` | the check and version (`grouping_missing_is_a@1; definition=CHEBI:33575#g1…`), or `manual` |
| `verified` | date the source record was last checked and still showed the defect |
| `report_status` | `NOT_REPORTED`, `REPORTED`, `ACKNOWLEDGED`, `FIXED`, `DECLINED`, or `WITHDRAWN` when ChEMROF no longer holds the finding |
| `status_reason` | Why it has that status; required for `WITHDRAWN` |
| `report_url` | the upstream ticket, once filed |
| `local_adoption` | what ChEMROF does about it: `NOT_STARTED`, `WORKAROUND`, `COMPLETE`, `NOT_APPLICABLE` |
| `topic` | groups findings into one change-request file |
| `kgcl` | KGCL commands for the change, when KGCL can express it |

Slots are flat so that a finding is one TSV row. Multivalued slots (`supported_by`,
`affected_records`, `kgcl`) are joined with ` | ` (set in the policy).

### Confidence

- **CONFIRMED**: checked by a person against the live resource and independent data (the
  structure, another resource). Can be filed as a correction.
- **PROBABLE**: checked by a person, but judgement is involved. File as a query to the curators.
- **SUSPECTED**: raised by an automated check and not yet reviewed. Do not report it as it stands.

### Defect types

The current list is in the policy: `NAME_STRUCTURE_MISMATCH`, `MISSING_IS_A`, `WRONG_IS_A`,
`WRONG_STRUCTURE`, `GROUPING_HAS_STRUCTURE`, `STALE_OR_WRONG_MAPPING`, `SERIALISATION_LOSS`,
`MISSING_LINK` (conjugate acid/base, enantiomer, tautomer), `MISSING_TERM`, `DUPLICATE` and `OTHER`.

### Policy, not code

The lists of resources, defect types and causes are not in the schema or the code. They live in
`src/data/findings/policy.yaml`. So do the ID rules (fields, hash algorithm, length), the minimum
confidence rendered to KGCL, and the detector settings. To add a resource, add an entry under
`resources` (with its record prefixes) and create `<resource>.tsv`.

## Lifecycle

```mermaid
flowchart LR
  check[check or audit] --> S[SUSPECTED]
  S -->|reviewed| P[PROBABLE / CONFIRMED]
  P -->|chemrof findings kgcl| K[KGCL change request]
  K -->|issue filed upstream| R[REPORTED]
  R --> A[ACKNOWLEDGED]
  A --> F[FIXED]
  A --> D[DECLINED]
```

1. A check or a person records a finding. A detector writes `SUSPECTED` findings. A person who
   records one by hand sets the confidence they can defend.
2. Review raises the confidence or removes the finding. Re-running a detector keeps the reviewed
   confidence, report status, report URL and local adoption.
3. `chemrof findings kgcl` renders open findings with at least `PROBABLE` confidence and a `topic`
   to KGCL files, one per resource and topic. Each block gives the finding ID, the explanation and
   the evidence, then the commands. Findings KGCL can't express (removing an annotation value, a
   release defect) become comments in a final section.
4. When a report is filed, set `report_status: REPORTED` and `report_url`. Record later progress
   the same way. `FIXED` and `DECLINED` findings drop out of the KGCL files.
5. `verified` is renewed each time the record is checked again. `local_adoption` records what
   ChEMROF does about it, independent of the upstream status.

Nothing is reported upstream automatically.

## Commands

```bash
chemrof findings validate          # schema + policy + IDs + KGCL syntax; exits 1 on problems
chemrof findings ids               # compute or refresh finding_id, rewrite files sorted
chemrof findings kgcl              # render src/data/change_requests/<resource>/<topic>.kgcl
chemrof findings summary           # counts by resource x defect type x report status
chemrof findings summary --by resource,confidence
chemrof findings detect-groupings --chebi-db ~/.data/oaklib/chebi.db
```

The Makefile has `make findings` (validate, then render KGCL).

## Adding a finding by hand

A longer walk-through, with the column table, is in
[Record an upstream finding](how-to/add-upstream-finding.md).

1. Add a row to `src/data/findings/<resource>.tsv`. Leave `finding_id` empty and set
   `detected_by` to `manual`. Set `verified` to the date you checked the record.
2. Write the `explanation` so that it stands alone in a report: what is asserted, why it is
   wrong, and what you checked (release, tool versions).
3. If KGCL can express the change, put the commands in `kgcl` and give the finding a `topic`.
4. Run `chemrof findings ids`, `chemrof findings validate` and `chemrof findings kgcl`, and
   commit the TSV and the generated KGCL together.

## The grouping detector

`chemrof findings detect-groupings` is the first automated detector. It uses the
classification examples of the 121 ChEBI grouping definitions (see
[Grouping Definitions](grouping-definitions.md)) as its benchmark set. A negative example is a
molecule ChEBI does not place under the class, directly or by inference. If the definition
classifies it as a member anyway, ChEBI may lack an is_a link that the definition entails. Each
such case becomes a `SUSPECTED` `MISSING_IS_A` finding. Its `detected_by` names the definition and
its content-based grouping hash, the same hash `chemrof grouping-id` prints (see
[Identifier policy](identifiers.md)), so a finding can be traced to the exact rule version. The
hash follows the `identifiers:` section of `config.yaml`; `--config` selects another file. With `--chebi-db`, each candidate is first re-checked against a semsql ChEBI build, and
any link ChEBI has since added is dropped.

Classes whose definitions are known not to match ChEBI's intent are excluded in the policy:
biogenetic terpenoid classes, the three approximate classes, and the classes where ChEBI's own
convention varies. Their disagreements say nothing about ChEBI.

On the current benchmark set, the definitions have 276 known disagreements with ChEBI. Of these,
140 are negatives the definition accepts, 14 of which are in excluded classes. That leaves
**126 SUSPECTED MISSING_IS_A findings** (93 from the first 121 definitions, 33 from the 40 added
for the blind test of new leaf entries). All were still absent from the 2026-12-03 ChEBI build.
About a fifth of the hand-audited disagreements turned out to be definition errors (see below),
so expect some of these to be wrong too.

The detector also writes `upstream_finding: <finding_id>` into each
`known_definition_disagreement` example that a finding explains. Negative examples link to the
`MISSING_IS_A` finding. Positive examples the definition rejects link to a `WRONG_IS_A` finding
on the molecule, or on a class above it (`affected_records`).

## Seed findings

- **Blind-test parents** (`topic: blind-test-parents`): writing grouping definitions for the
  ChEBI parents of 22 entries new in release 258 (`chebi-scratch/new-entries/rules/`) turned up
  15 errors, re-checked against the release 258 flat files. Two concern the new entries
  themselves: oprozomib is a diether but has three ether linkages, and resolvin E3(1−) lacks
  icosanoid anion and long-chain fatty acid anion (its acid lacks icosanoid). Two concern the
  parent classes: acetamides' members contradict its definition, and 1,3-thiazolecarboxamide has
  no definition. The rest are members wrongly placed under those parent classes (a benzylamine
  as an aromatic amine, an SF5 compound as an organofluorine compound, thromboxane's oxetane as
  an epoxide, and others).

- **Heme** (from PR #106/#107): 7 missing is_a links to ferroheme/ferriheme; a missing heme c
  class; the wrong side chain on ferriheme a3; heme b carrying ferroheme b's structure; and the
  ontology release dropping SMILES backslashes. These now generate
  `src/data/change_requests/chebi/heme.kgcl`, which replaces the hand-written file.
- **Grouping audit** (from PR #109): the hand audit of 127 disagreements found ChEBI wrong or
  incomplete in about 61% of them. **The per-item judgements of that audit were not preserved**:
  only the totals and the cases named in `chebi-scratch/groupings/` survive. So the 61% figure
  cannot be traced to individual findings. The findings here cover the named cases, each
  re-checked from the structure and the 2026-12-03 ChEBI build. Examples: four piperazines filed
  under phytanoyl-CoAs (CHEBI:26114, likely a transposition of piperazines, CHEBI:26144); esters
  and amides under carboxylic acid classes; 2'- and 3'-monophosphates inferred to be
  5'-monophosphates; non-sugars under monosaccharide. Most are `PROBABLE`. Cases that are
  arguably conventions, such as carbamates as amino acids, are `SUSPECTED`.
- **Wikidata**: Q27098078 is labelled cis-geranoyl-CoA and mapped to CHEBI:15523 (cis), but its
  InChIKey, InChI, isomeric SMILES and PubChem CID are all trans (CHEBI:747450). Re-checked on
  2026-12-12.
