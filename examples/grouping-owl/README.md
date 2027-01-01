# Compile grouping records to OWL

See [version 2](PREDICATES.md) for explicit external predicate bindings, the purine example and open-world tests.

The v1 compiler takes ChEMROF grouping records and a consumer's vocabulary as JSON. It returns an anonymous OWL 2 ontology in Functional Syntax and a report for every input record. The demo contains nine public definitions, including hexose, diol, triglyceride and carboxylic acid. [Example request](request.json) · [Translation decisions and test results](DECISIONS.md)

Run the demo from the repository root.

```sh
uv sync --frozen
uv run python -m chemrof.grouping.owl < examples/grouping-owl/request.json > result.json
uv run python -c 'import json; from pathlib import Path; r=json.loads(Path("result.json").read_text()); Path("groupings.ofn").write_text(r["ontology"]); print(r["coverage"])'
```

The same interface is available in Python.

```python
from chemrof.grouping.owl import compile_groupings

result = compile_groupings({
    "version": 1,
    "records": [{
        "id": "C", "type": "GroupingByIntersection",
        "intersection_of_classes": ["A", "B"],
    }],
    "iri_map": {"classes": {
        "A": "urn:example:A", "B": "urn:example:B", "C": "urn:example:C",
    }},
})
assert result["records"][0]["status"] == "equivalent"
```

## Request contract

The JSON Schema describes request, response and error envelopes. Semantic validation and cross-record checks run in the compiler. [Machine-readable interface](interface-v1.schema.json)

Supply exactly the top-level keys `version` (integer 1), `records` (ordered array of objects), and `iri_map` (object). A record supplies a string `id`, a `type` such as `GroupingByUnion` or `chemrof:GroupingByUnion`, and its original defining fields. Supply the metaclass from the filename when a public example omits `type`. The optional compiler field `definition_complete: false` marks a definition as necessary only. Its default is true for a record presented as the full definition of its metaclass.

| Map section | Value for each source key | Semantic commitment |
|---|---|---|
| `classes` | Absolute IRI string | Every subject, genus, group filler, parent and boolean operand denotes the mapped OWL class. |
| `data_properties` | `{"iri": "...", "datatype": "xsd:integer"}` | The property denotes this single-valued descriptor of this entity, under the same measurement convention as the source. A used binding emits `FunctionalDataProperty`. Missing measurements remain unknown. |
| `object_properties.counted_group` | Absolute IRI string | Each qualified filler represents one distinct occurrence of the named group. For ChEMROF SMARTS counting this is one occurrence per distinct matched anchor atom. The relation must be simple in the combined OWL 2 DL ontology. |
| `object_properties.component_in_class` | Absolute IRI string | The relation identifies an actual component in its represented chemical form. A substructure or a neutralized parent has different semantics. |

Each section is optional. Supply only bindings whose meanings hold in the consuming ontology. The compiler accepts absolute HTTP, HTTPS and URN entity IRIs, checks property kinds, and uses the provided identifiers without prefix expansion. The caller controls namespaces, imports, release metadata, annotations and mapping policy. Use each defined class once per request. Several input keys may reference the same class IRI.

### Rule semantics

- `intersection_of_classes` and `union_of_classes` take arrays with at least two named operands. A single resolved class after alias deduplication can stand alone.
- `GroupingByGenusAndDifferentiae` conjoins the genus with every differentia. Each differentia supplies exactly one of the three forms below. The three single-differentia metaclasses use the same fields on the record.
  - `on_property` and integer `min_value` and/or `max_value` specify inclusive bounds on a single literal value. Both bounds apply to the same value.
  - `on_property` and `value` specify exact typed equality. `value_datatype` defaults to `xsd:string` and must match the map. V1 supports strings, canonical integers and booleans. Use lowercase `true`/`false` for boolean strings, or native JSON boolean/integer values for their corresponding types. V1 diagnoses strings containing control characters.
  - `counted_group` with one or both bounds uses qualified object cardinality. Counts must be integers from zero through 2,147,483,647.
- `GroupingByGenusAndComponent` conjoins the genus with an existential restriction on the component role.
- `subtype_of` is an array of asserted necessary parents. `name`, `description` and `classification_examples` are descriptive or test metadata. Keep the source records for procedural evaluation. Unknown fields are treated conservatively as additional conditions of the record. A differentia with an ambiguous mix of fields is skipped as a unit.

### Response contract

| Field | Meaning |
|---|---|
| `version` | Integer 1. |
| `ontology` | The complete OWL Functional Syntax document, including declarations and any functional data property axioms. |
| `records` | One row per input in order. Each row contains `id` (or null), normalized `type`, `status`, `axioms` (record-level logical axioms as strings) and `diagnostics` (objects with stable `code` and record-relative `path`). |
| `coverage.by_rule` | Record counts grouped by normalized metaclass and status. |
| `coverage.by_reason` | Number of diagnostic occurrences by code. A row can contribute several diagnostics. |

`equivalent` means the entire defining expression was compiled. `partial` means the compiler emitted one or more safe subclass axioms. `skipped` means it emitted no record-level logical axiom. A skipped mapped subject can still have a declaration. Missing intersection conjuncts allow upper bounds for the supported conjuncts. For a pure union with a missing operand, each known disjunct implies the union class. Additional conditions or a necessary-only marker suppress this inference. Use the complete `ontology` for integration.

Diagnostics identify missing translations (`unmapped_class`, `unmapped_descriptor`, `unmapped_object_role`), procedural/unknown semantics (`procedural_rule`, `procedural_condition`, `unsupported_rule`, `unsupported_condition`, `necessary_only`), and malformed inputs (`invalid_reference`, `invalid_operands`, `invalid_differentia`, `invalid_differentiae`, `invalid_bound`, `invalid_bounds`, `invalid_literal`, `invalid_completeness`, `datatype_mismatch`, `tautological_definition`). For example, an unmapped descriptor in a mixed definition has a path such as `differentiae[1].on_property`.

The CLI accepts one UTF-8 JSON document on stdin and writes one JSON response to stdout. Partial/skipped translations exit 0. Invalid JSON, duplicate JSON keys, unsupported versions, conflicting definitions and invalid mapping contracts exit 2 with an `error` string and `version` on stderr. Python callers catch `RequestError` for invalid requests.

## Verification

The semantic verifier needs Java 17+ and Maven. It loads the compiled document with OWLAPI, checks the OWL 2 DL profile, adds specimen/test facts, checks consistency and named-class satisfiability, then queries HermiT for each positive and negative entailment. The first Maven run resolves public dependencies. An existing OWLAPI/HermiT classpath can be supplied with `--classpath`.

```sh
uv run python -m pytest -q tests/test_grouping_owl.py
uv run python examples/grouping-owl/verify.py
```

Two additional scripts in a full ChEMROF checkout reproduce the native linkml-owl experiment and the public-corpus measurements.

```sh
uv run python examples/grouping-owl/probe_linkml.py
uv run python examples/grouping-owl/check_corpus.py
```
