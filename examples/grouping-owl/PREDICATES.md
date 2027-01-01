# Grouping compiler v2

## Test the simple definition first

[The standalone intersection](purine.json) defines a purine nucleobase as a free nucleobase containing the purine ring skeleton. Withhold every assertion of the target class. [Independent premises](purine.txt) identify adenine, guanine and cytosine as free bases and supply skeleton membership for adenine, guanine, adenosine and AMP. HermiT recovers adenine and guanine. Cytosine lacks skeleton evidence. The nucleoside adenosine and the nucleotide AMP have the skeleton but lack free-base evidence.

The two operands are primitive here. In the [second experiment](predicates.json) the skeleton class depends only on Molecule and a named structural test. Neither graph refers back to the target. These are local operational definitions using illustrative identifiers. The small panel cannot establish universal chemical equivalence. The any-bond pattern also admits reduced or substituted skeletons. Broader use needs review of free-base scope, uncommon analogues, charges and tautomers. No browsing assertions are modified or included as premises.

## Decision and portable contract

Each predicate version denotes a named **pattern individual**. The compiler types each used individual as `Pattern`, or as its subclass `SMARTSPattern` for SMARTS. It reserves both names and the object property `matchesStructuralPattern` in `https://w3id.org/chemrof/` when a registry is present. For example, with `c:` bound to that namespace, the evaluator can supply

```text
ObjectPropertyAssertion(c:matchesStructuralPattern :adenine :purineSkeleton-v1)
```

The corresponding conjunct is `ObjectHasValue(c:matchesStructuralPattern :purineSkeleton-v1)`. A species class may be placed under that restriction only if every instance satisfies it. A match gives no reason to type adenine as a pattern. Distinct IRIs alone do not entail distinct individuals.

[JSON Schema](interface-v2.schema.json) describes messages. [The v1 interface](README.md) retains its original behavior. Version 2 requires integer version 2, records, iri_map and predicates. It also requires explicit definition_complete=true on each record for equivalence. This is a curator's commitment that the full expression is necessary and sufficient. Missing, false or malformed flags, missing mappings and unresolved conjuncts block equivalence. Independent necessary conjuncts survive. For a pure union declared complete, v1's known-disjunct inclusions remain sound even if a disjunct is unmapped. No union of just the mapped subset is asserted as necessary.

Each registry key is a name followed by @ and a positive decimal version. This key supplies the StructuralPredicate identifier in the LinkML source. Register one dedicated absolute individual IRI per key. Include kind (smarts or procedure), meaning, scope, conventions, implementation and evaluator_version. The smarts kind also requires smarts_string. Record normalization, fragment, tautomer, charge, hydrogen, aromaticity and stereo choices as applicable. A change to meaning or evaluation conventions needs a fresh key and IRI. Keep the registry immutable across requests and release it with the ontology. The compiler checks structure and IRI collisions within a request. Curators verify chemistry, version history and implementation correspondence.

- GroupingBySmarts supplies genus, predicate and the identical smarts_string. No matching by text or guessed binding.
- GroupingByGenusAndDifferentiae accepts a differentia such as `{"predicate":"neutralFiveN@1"}`. It can refer to either kind. Put other conjuncts in separate entries. An optional repeated SMARTS in the compiler input must agree with the binding.
- The native template lacks the registry and falls back to genus for predicate differentiae. The legacy molecule evaluator rejects versioned conditions. The JSON compiler never imports, fetches, parses SMARTS or executes request-supplied implementations. It treats specifications as vocabulary commitments. Use only reviewed bindings. An untrusted or unvalidated pattern should stay unbound.
- Invalid registry entries are request errors. Record diagnostics include unbound_predicate, predicate_kind_mismatch, pattern_mismatch and ambiguous_predicate. An unavailable evaluator, missing structure, invalid input, out-of-scope mixture or failed match supplies no positive fact here. Absence never entails a complement. Keep measured negatives and unknowns distinct in external logs. Membership in a defined class itself entails its necessary match restrictions, which is why withholding targets matters.

The response echoes predicates as a provenance manifest. Each row reports external_predicates for directly compiled conditions, predicate_dependencies for those reached through defining class references including aliases, and circular for a path back to the subject. Cycles need review even when the OWL expression is complete. This audit excludes subtype_of, imports and unknown bindings. It traces syntactic dependencies, including possible union alternatives. It does not decide which evidence is indispensable. Coverage counts rows with either kind of dependency in with_direct_predicates and with_predicates. Descriptor values, occurrence facts and genus classifications may also need independent measurement.

## Reproduce the experiment

Use Python 3.12, Java 17 and Maven from the project root. The demo pins the RDKit version for reproducibility. An existing OWLAPI and HermiT classpath can be passed to both scripts with --classpath.

```sh
uv sync --frozen
uv run python -m chemrof.grouping.owl < examples/grouping-owl/predicates.json > result.json
uv run python -m pytest -q tests/test_grouping_owl.py tests/test_grouping_predicates.py
uv run python examples/grouping-owl/verify.py
uv run --with rdkit==2026.9.3 python examples/grouping-owl/external.py
```

The fixed evaluator checks five structure outcomes against labels and skips incomplete or disconnected inputs. Only positive facts vary between runs. The verifier checks the OWL 2 DL profile, consistency and satisfiability and asks HermiT about individual assertions and their complements.

| Measure | Observed |
|---|---|
| Complete logical expressions | 3 of 4 |
| Partial | 1 of 4, missing@1 unresolved |
| Direct external predicate | 3 of 4 including the partial rule |
| Direct or indirect external predicate | 4 of 4 |
| Expected memberships recovered without external facts | 0 of 8 |
| Expected memberships recovered with external facts | 8 of 8 |

The eight comprise four skeleton memberships, two purine bases and two neutral five-nitrogen bases. The procedure example illustrates a separate test, independent of skeleton recognition. No target membership follows for the partial class even when its known predicate and genus hold. These counts concern this panel only. [The v1 corpus baseline](DECISIONS.md) remains separate. No bulk SMARTS binding or claim of chemical completeness follows from compilation.
