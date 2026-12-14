# Record an upstream finding

An upstream finding records an error in a resource ChEMROF draws on: ChEBI,
Wikidata, PubChem or Rhea. This guide records one by hand. The model, the
lifecycle and the automated detector are described in
[Upstream findings](../upstream-findings.md).

## 1. Check the record yourself

Look at the live record, not a cached copy, and check it against independent
evidence: the structure, another resource, the literature. Note the release or
revision you looked at and the date. A finding that cannot say what was checked
is hard to act on.

## 2. Add a row

Findings are TSV files, one per resource, in `src/data/findings/`. Add a row to
`<resource>.tsv` (for example `chebi.tsv`). The columns are fixed by
`src/chemrof/schema/findings.yaml`; the allowed resources, defect types and
causes by `src/data/findings/policy.yaml`.

| column | what to put |
|---|---|
| `finding_id` | leave empty; step 3 fills it |
| `resource` | `chebi`, `wikidata`, `pubchem` or `rhea` |
| `record`, `record_label` | the defective record, e.g. `CHEBI:83281` |
| `slot` | the field holding the wrong value, in the resource's own terms (`rdfs:subClassOf`, `P683`) |
| `defect_type` | e.g. `WRONG_IS_A`, `NAME_STRUCTURE_MISMATCH` (full list in the policy) |
| `asserted_value` | what the resource says now; empty for something missing |
| `corrected_value`, `corrected_label` | what it should say, if known |
| `requested_change` | `REPOINT`, `DELETE_VALUE`, `DELETE_ROW`, `ADD` or `CHECK` |
| `cause` | how the error probably arose, or `UNKNOWN` |
| `confidence` | `CONFIRMED` if you checked it against independent data; `PROBABLE` if judgement is involved |
| `explanation` | a self-contained paragraph: what is asserted, why it is wrong, what you checked |
| `supported_by` | URLs or CURIEs of the evidence, separated by a pipe with a space on each side |
| `detected_by` | `manual` |
| `verified` | the date you checked, `YYYY-MM-DD` |
| `report_status` | `NOT_REPORTED` |
| `topic` | a short slug grouping related findings into one KGCL file (optional) |
| `kgcl` | KGCL commands for the fix, if KGCL can express it (optional) |

Leave `report_url` and `local_adoption` empty until they apply.

Do not set `SUSPECTED` by hand. That level is for findings raised by a detector
and not yet reviewed.

## 3. Compute the ID and validate

```bash
chemrof findings ids         # fills finding_id and sorts the file
chemrof findings validate    # schema, policy, IDs and KGCL syntax
chemrof findings kgcl        # regenerates src/data/change_requests/<resource>/<topic>.kgcl
```

`make findings` runs `validate` and `kgcl` together.

The ID is a hash of the resource, record, defect type and asserted value, so
recording the same problem twice gives the same ID, and a detector that finds
it again updates the row instead of adding a copy. The same functions are
available from Python:

```pycon
>>> from pathlib import Path
>>> from chemrof.findings.model import FindingsPolicy, finding_id, read_findings, validate_finding
>>> policy = FindingsPolicy.load()
>>> finding = read_findings(Path("src/data/findings/wikidata.tsv"), policy)[0]
>>> finding["record"], finding["defect_type"]
('wd:Q27098078', 'NAME_STRUCTURE_MISMATCH')
>>> finding_id(finding, policy) == finding["finding_id"]
True
>>> validate_finding(finding, policy, "wikidata")
[]
>>> validate_finding({**finding, "confidence": "SURE"}, policy, "wikidata")
["'SURE' is not one of ['CONFIRMED', 'PROBABLE', 'SUSPECTED'] in /confidence"]

```

## 4. Commit

Commit the TSV row and the regenerated KGCL file together. If the finding
explains a disagreement between a grouping definition and ChEBI, add
`upstream_finding: <finding_id>` to that classification example as well.

## 5. Report it, and record that you did

Nothing is reported upstream automatically. When someone files the finding
with the resource (for ChEBI, on its
[GitHub tracker](https://github.com/ebi-chebi/ChEBI/issues)), set
`report_status: REPORTED` and `report_url` to the ticket. Later changes go in
the same way: `ACKNOWLEDGED`, `FIXED` or `DECLINED`. Fixed and declined
findings drop out of the generated KGCL files.
