# Grouping definitions as OWL class expressions

## Decision

Use the ChEMROF grouping metaclass to interpret each record, an explicit map to identify entities and roles, and typed OWL constructors to build class expressions. Emit an equivalence only after accounting for every defining field. Preserve independently justified subclass axioms when a translation is partial. [Design discussion](https://github.com/chemkg/chemrof/issues/128)

## Selective metaclass projection

Keep the original LinkML metaclass in the source record and preserve it as provenance when exporting. A grouping metaclass such as `GroupingByIntersection` selects a translation rule. Making it a chemical superclass would classify molecules by how their definitions were written. Keep any proposed correction separate from the recorded type.

Project only reviewed chemical subclass relationships. For example, carbon belongs under ChemicalElement, and carbon-12 under both Isotope and carbon, each with a path to Atom. Missing charge leaves charge unspecified. Require explicit evidence for neutrality, ionic charge and fully specified forms. The caller supplies this hierarchy independently of the grouping compiler.

Type occurrences, multiatom components, rings, functional groups, bonds and representation placeholders separately. A wildcard supplies no species identity. An anchor used to count a ring is an atom occurrence, while the ring is the feature counted. Only bind a counting role when the chosen fillers implement that counting convention. Report missing feature types and disconnected features separately from unclassified chemicals.

The [version 2 compiler](PREDICATES.md) projects pattern individuals and match restrictions. Broader feature typing, schema extensions and asserted and inferred atom hierarchy tests remain separate work under [issue 131](https://github.com/chemkg/chemrof/issues/131).

## Native linkml-owl experiment

`probe_linkml.py` passed nine public records from ChEMROF main at `75163a1a` to the existing `dicts_to_owl` adapter with linkml-owl 0.5.1. It also compared aromatic amino acid with a copy containing an additional unrecognized condition. The two inputs produced identical intersection equivalences. The adapter filters inputs to induced slots and the template renders the slots it recognizes. A consumer needs a completeness check before using these axioms as definitions. [Reproducible probe](probe_linkml.py)

| Pattern | Observed native output | v1 decision |
|---|---|---|
| Intersection and union | An equivalence over named operands | Use the same OWL constructors with explicitly mapped class IRIs. |
| Hexose and acyl-CoA(4−) | Integer facets on an existential data restriction and typed literal equality, respectively | Preserve both forms. Require a scalar descriptor binding. Assert functionality only for used descriptor bindings. |
| Triglyceride | Qualified min/max cardinalities on `chemrof:has_group` | Preserve qualified cardinality when the caller provides the occurrence role and group class. |
| Halogen molecular entity salts | An existential on `BFO:0000051` | Require a property with the meaning of the source component relation. |
| Diol | Conjunction of group-count and boolean-value restrictions | Validate each differentia before deciding axiom direction. |
| Carboxylic acid SMARTS | Subclass of genus | Keep the necessary genus and identify the procedural condition. |
| Dicarboxylic acid anion | Equivalence to an existential conjugate-base relation | The structure evaluator neutralizes the molecule, checks charge change and classifies its parent. A relation name alone gives insufficient evidence for those steps. Keep procedural evaluation. |

The compiler reuses linkml-owl's ontology object and `add_axiom` utility, and the same py-horned-owl typed model and serializer as its dumper. The custom layer handles record shape, property meaning, mapping, axiom direction and diagnostics. The existing converter remains available for its schema-driven rendering, and the grouping evaluator remains the implementation for structure-derived membership. The compiler never evaluates a SMARTS pattern or loads an ontology from a mapped IRI.

## Evidence under open-world semantics

OWLAPI 4.5.29 loaded the demo plus four synthetic rules in the OWL 2 DL profile. HermiT (Maven distribution 1.4.5.456) found the test ontology consistent, all 26 named classes satisfiable, 18 queries entailed and 16 queries unentailed. All specimen facts and queries are inspectable. [Reasoner cases](entailments.txt)

- The public hexopyranose specimen (CHEBI:167473) and dihydroxyacetone specimen (CHEBI:16016) both satisfy the source genus. Their structures yield carbon counts of six and three. The reasoner entailed hexose for the former and the complement of hexose for the latter. The functional descriptor makes a conflicting second count impossible. The corpus script independently reconstructs those premises using the structure evaluator. A specimen lacking a measurement yielded neither membership nor its complement.
- Three qualified fillers proved the lower bound when their identities were asserted different. Three names alone did not. Even with distinct fillers the upper bound stayed open until the test added closure. Absence of outgoing edges failed to establish a zero maximum.
- The component relation classified the salt given an ion of the required type. Salt membership and ion membership remained distinct. A missing boolean measurement on an otherwise eligible diol left membership open.
- A partially translated genus-plus-differentiae definition entailed both its genus and its known descriptor restriction. An individual satisfying both failed to entail membership in the partial class. A missing disjunct retained only the safe inclusion from the known disjunct.

## Public corpus coverage

`check_corpus.py` compiled all 436 grouping records twice. The table uses the demonstration consumer map covering their named references, descriptor datatypes, occurrence role and component role. With only the nine-record demo map, the same records produced 8 equivalences, 3 partial translations and 425 skips. These counts describe translatability under the chosen maps. The chemical correctness of each definition is a separate question. [Corpus experiment](check_corpus.py)

| Rule | Equivalent | Partial | Skipped |
|---|---:|---:|---:|
| Intersection | 19 | 0 | 0 |
| Union | 16 | 0 | 0 |
| Genus and differentiae | 65 | 0 | 0 |
| Genus and component | 19 | 0 | 0 |
| Genus and group count | 23 | 0 | 0 |
| Genus and property value | 12 | 0 | 0 |
| Genus and range restriction | 17 | 3 | 0 |
| SMARTS | 0 | 182 | 0 |
| Acid anion / base cation / zwitterion | 0 | 0 | 17 / 6 / 4 |
| Molecular component grouping class | 0 | 0 | 53 |
| **Total** | **171** | **185** | **80** |

The full map produced 262 `procedural_rule` and 265 `procedural_condition` diagnostics. Three range records also carry SMARTS. The count difference records those three extra conditions. The CLI returns the same breakdown for any request. The corpus run checks translation and fixture provenance. The separate reasoner run exercises the public and synthetic cases listed above.
