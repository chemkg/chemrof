"""Compile ChEMROF grouping records under an explicit consumer vocabulary (JSON v1 and v2)."""

from __future__ import annotations

import json
import re
import sys
from collections import Counter

import rfc3987
from linkml_owl.util.owl_util import Ontology, add_axiom
from pyhornedowl import model as owl


PATTERN_NS = "https://w3id.org/chemrof/"
XSD = "http://www.w3.org/2001/XMLSchema#"
DATATYPES = {"xsd:integer", "xsd:string", "xsd:boolean"}
METADATA = {"id", "type", "name", "description", "classification_examples", "subtype_of"}
BOOLEAN = {"GroupingByIntersection": "intersection_of_classes", "GroupingByUnion": "union_of_classes"}
RANGE = {"on_property", "min_value", "max_value"}
VALUE = {"on_property", "value", "value_datatype"}
COUNT = {"counted_group", "min_value", "max_value"}
SINGLE = {
    "GroupingByGenusAndRangeRestriction": RANGE,
    "GroupingByGenusAndPropertyValue": VALUE,
    "GroupingByGenusAndGroupCount": COUNT,
}
PROCEDURAL = {"smarts_string", "markush_string", "cxsmiles_string",
              "conjugate_base_of", "conjugate_acid_of", "zwitterion_of"}


class RequestError(ValueError):
    """The request or its vocabulary cannot be interpreted unambiguously."""


def _iri(value):
    if not isinstance(value, str) or not value.startswith(("http://", "https://", "urn:")):
        raise RequestError("mapped IRIs must be absolute http, https or urn identifiers")
    match = rfc3987.match(value, rule="IRI")
    if not match or match.end() != len(value):
        raise RequestError("invalid mapped IRI")
    if value.startswith("urn:"):
        if not re.fullmatch(r"urn:[A-Za-z0-9][A-Za-z0-9-]{0,30}[A-Za-z0-9]:.+", value):
            raise RequestError("invalid mapped URN")
    elif not rfc3987.parse(value, rule="IRI")["authority"]:
        raise RequestError("mapped HTTP IRI requires an authority")
    if value.startswith((XSD, "http://www.w3.org/2002/07/owl#",
                         "http://www.w3.org/1999/02/22-rdf-syntax-ns#",
                         "http://www.w3.org/2000/01/rdf-schema#")):
        raise RequestError("mapped entities must use a consumer vocabulary")
    return owl.IRI.parse(value)


class Vocabulary:
    def __init__(self, mapping):
        if not isinstance(mapping, dict) or set(mapping) - {"classes", "data_properties", "object_properties"}:
            raise RequestError("invalid iri_map sections")
        for section in ("classes", "data_properties", "object_properties"):
            entries = mapping.get(section, {})
            if not isinstance(entries, dict) or any(not isinstance(k, str) or not k for k in entries):
                raise RequestError(f"iri_map.{section} must map source identifiers")
        self.classes = {k: owl.Class(_iri(v)) for k, v in mapping.get("classes", {}).items()}
        roles = mapping.get("object_properties", {})
        if set(roles) - {"counted_group", "component_in_class"}:
            raise RequestError("unrecognized object property role")
        self.objects = {k: owl.ObjectProperty(_iri(v)) for k, v in roles.items()}
        self.data = {}
        data_types = {}
        for key, binding in mapping.get("data_properties", {}).items():
            if not isinstance(binding, dict) or set(binding) != {"iri", "datatype"}:
                raise RequestError("each descriptor binding requires iri and datatype")
            iri = _iri(binding["iri"])
            dt = binding["datatype"]
            if not isinstance(dt, str) or dt not in DATATYPES:
                raise RequestError("unsupported mapped descriptor datatype")
            if data_types.setdefault(str(iri), dt) != dt:
                raise RequestError("conflicting descriptor datatypes")
            self.data[key] = (owl.DataProperty(iri), dt)
        if set(roles.values()) & data_types.keys():
            raise RequestError("an IRI cannot be both a data and an object property")


def _bindings(registry, mapping):
    """Validate the consumer's explicit vocabulary before compiling any records."""
    if not isinstance(registry, dict):
        raise RequestError("predicates must be an object")
    used = set(mapping.get("classes", {}).values()) | set(mapping.get("object_properties", {}).values())
    used.update(d["iri"] for d in mapping.get("data_properties", {}).values())
    reserved = {PATTERN_NS + local for local in ("Pattern", "SMARTSPattern", "matchesStructuralPattern")}
    if registry and reserved & used:
        raise RequestError("reserved pattern vocabulary")
    used.update(reserved)
    for key, spec in registry.items():
        if not isinstance(key, str) or not re.fullmatch(r"[A-Za-z][A-Za-z0-9._-]*@[1-9][0-9]*", key):
            raise RequestError("expected a versioned predicate name")
        fields = {"iri", "kind", "meaning", "scope", "conventions", "implementation", "evaluator_version"}
        if not isinstance(spec, dict) or spec.get("kind") not in ("smarts", "procedure"):
            raise RequestError(f"invalid predicate kind for {key}")
        if spec["kind"] == "smarts":
            fields.add("smarts_string")
        if set(spec) != fields or any(not isinstance(v, str) or not v.strip() for v in spec.values()):
            raise RequestError(f"invalid predicate specification for {key}")
        _iri(spec["iri"])
        if spec["iri"] in used:
            raise RequestError("pattern individual IRIs must be distinct and dedicated")
        used.add(spec["iri"])
    return registry


class ConditionError(ValueError):
    def __init__(self, code, path):
        super().__init__(code, path)
        self.code, self.path = code, path


def _lookup(table, key, path, code):
    if not isinstance(key, str) or not key:
        raise ConditionError("invalid_reference", path)
    if key not in table:
        raise ConditionError(code, path)
    return table[key]


def _combine(operands, operator=owl.ObjectIntersectionOf):
    # OWL requires at least two operands for an intersection or union.
    operands = list(dict.fromkeys(operands))
    return operands[0] if len(operands) == 1 else operator(operands)


def _datatype(name):
    return owl.IRI.parse(XSD + name.removeprefix("xsd:"))


def _literal(value, dt, path):
    if dt == "xsd:boolean" and isinstance(value, bool):
        value = str(value).lower()
    if dt == "xsd:integer" and type(value) is int:
        value = str(value)
    if not isinstance(value, str) or re.search(r"[\x00-\x1f\x7f\ud800-\udfff]", value):
        raise ConditionError("invalid_literal", path)
    if dt == "xsd:integer" and not re.fullmatch(r"0|-?[1-9][0-9]*", value):
        raise ConditionError("invalid_literal", path)
    if dt == "xsd:boolean" and value not in ("true", "false"):
        raise ConditionError("invalid_literal", path)
    return owl.DatatypeLiteral(value, _datatype(dt))


def _bounds(d, path, counted):
    bounds = []
    for field in ("min_value", "max_value"):
        if field in d:
            n = d[field]
            if type(n) is not int or (counted and not 0 <= n <= 2**31 - 1):
                raise ConditionError("invalid_bound", path + field)
            bounds.append((field, n))
    if not bounds or (len(bounds) == 2 and bounds[0][1] > bounds[1][1]):
        raise ConditionError("invalid_bounds", path.rstrip("."))
    return bounds


def _differentia(d, path, vocab, form):
    """Return typed conjuncts and their entity declarations only on full success."""
    if form == COUNT:
        filler = _lookup(vocab.classes, d.get("counted_group"), path + "counted_group", "unmapped_class")
        prop = _lookup(vocab.objects, "counted_group", path + "counted_group", "unmapped_object_role")
        expressions = []
        for field, n in _bounds(d, path, counted=True):
            restriction = owl.ObjectMinCardinality if field == "min_value" else owl.ObjectMaxCardinality
            expressions.append(restriction(n, prop, filler))
        return expressions, [owl.DeclareClass(filler), owl.DeclareObjectProperty(prop)]

    prop, dt = _lookup(vocab.data, d.get("on_property"), path + "on_property", "unmapped_descriptor")
    if form == VALUE:
        if d.get("value_datatype", "xsd:string") != dt:
            raise ConditionError("datatype_mismatch", path + "value_datatype")
        literal = _literal(d.get("value"), dt, path + "value")
        expr = owl.DataHasValue(prop, literal)
    else:
        if dt != "xsd:integer":
            raise ConditionError("datatype_mismatch", path + "on_property")
        facets = []
        for field, n in _bounds(d, path, counted=False):
            facet = owl.Facet.MinInclusive if field == "min_value" else owl.Facet.MaxInclusive
            facets.append(owl.FacetRestriction(facet, _literal(n, dt, path + field)))
        expr = owl.DataSomeValuesFrom(prop, owl.DatatypeRestriction(owl.Datatype(_datatype(dt)), facets))
    return [expr], [owl.DeclareDataProperty(prop), owl.FunctionalDataProperty(prop)]


class RecordCompiler:
    def __init__(self, ontology, vocab, record, predicates):
        self.predicates = predicates
        self.dependencies = set()
        self.references = set()
        self.ontology, self.vocab = ontology, vocab
        self.d = record
        self.kind = record.get("type")
        if isinstance(self.kind, str):
            self.kind = self.kind.removeprefix("chemrof:")
        else:
            self.kind = ""
        self.errors = []
        self.axioms = []
        self.conjuncts = []

    def report(self, code, path):
        self.errors.append({"code": code, "path": path})

    def named(self, key, path):
        try:
            cls = _lookup(self.vocab.classes, key, path, "unmapped_class")
        except ConditionError as exc:
            self.report(exc.code, exc.path)
            return None
        add_axiom(self.ontology, owl.DeclareClass(cls))
        if path != "id" and not path.startswith("subtype_of"):
            self.references.add(cls)
        return cls

    def names(self, field, minimum):
        items = self.d.get(field)
        if not isinstance(items, list) or len(items) < minimum:
            self.report("invalid_operands", field)
            return []
        result = []
        for i, key in enumerate(items):
            cls = self.named(key, f"{field}[{i}]")
            if cls is not None:
                result.append(cls)
        return result

    def condition(self, d, path, expected=None):
        if not isinstance(d, dict):
            self.report("invalid_differentia", path.rstrip("."))
            return
        if self.predicates is not None and expected is None and ("predicate" in d or "smarts_string" in d):
            self.external(d, path)
            return
        fields = expected
        if fields is None:
            if "counted_group" in d:
                fields = COUNT
            elif "value" in d:
                fields = VALUE
            else:
                fields = RANGE
        extra = d.keys() - fields
        if extra:
            for key in sorted(extra):
                self.report("procedural_condition" if key in PROCEDURAL else "unsupported_condition", path + key)
            return
        try:
            conjuncts, background = _differentia(d, path, self.vocab, fields)
        except ConditionError as exc:
            self.report(exc.code, exc.path)
            return
        if fields == COUNT:
            self.references.add(self.vocab.classes[d["counted_group"]])
        self.conjuncts.extend(conjuncts)
        for axiom in background:
            add_axiom(self.ontology, axiom)

    def external(self, d, path, require_smarts=False):
        if set(d) - {"predicate", "smarts_string"}:
            self.report("ambiguous_predicate", path.rstrip("."))
            return
        key = d.get("predicate")
        if not isinstance(key, str) or key not in self.predicates:
            self.report("unbound_predicate", path + "predicate")
            return
        spec = self.predicates[key]
        if require_smarts and spec["kind"] != "smarts":
            self.report("predicate_kind_mismatch", path + "predicate")
            return
        if ("smarts_string" in d or require_smarts) and (
            spec["kind"] != "smarts" or d.get("smarts_string") != spec["smarts_string"]
        ):
            self.report("pattern_mismatch", path + "smarts_string")
            return
        pattern = owl.Class(_iri(PATTERN_NS + "Pattern"))
        role = owl.ObjectProperty(_iri(PATTERN_NS + "matchesStructuralPattern"))
        individual = owl.NamedIndividual(_iri(spec["iri"]))
        add_axiom(self.ontology, owl.DeclareNamedIndividual(individual))
        add_axiom(self.ontology, owl.DeclareObjectProperty(role))
        add_axiom(self.ontology, owl.DeclareClass(pattern))
        if spec["kind"] == "smarts":
            subtype = owl.Class(_iri(PATTERN_NS + "SMARTSPattern"))
            add_axiom(self.ontology, owl.DeclareClass(subtype))
            add_axiom(self.ontology, owl.SubClassOf(subtype, pattern))
            pattern = subtype
        add_axiom(self.ontology, owl.ClassAssertion(pattern, individual))
        self.conjuncts.append(owl.ObjectHasValue(role, individual))
        self.dependencies.add(key)

    def component(self):
        filler = self.named(self.d.get("component_in_class"), "component_in_class")
        role = self.vocab.objects.get("component_in_class")
        if role is None:
            self.report("unmapped_object_role", "component_in_class")
        elif filler is not None:
            add_axiom(self.ontology, owl.DeclareObjectProperty(role))
            self.conjuncts.append(owl.ObjectSomeValuesFrom(role, filler))

    def compile(self):
        subject = self.named(self.d.get("id"), "id")
        if subject is None:
            return self.result("skipped")
        parents = self.names("subtype_of", 0) if "subtype_of" in self.d else []
        self.axioms.extend(owl.SubClassOf(subject, parent) for parent in parents)
        allowed = set(METADATA)
        complete = self.d.get("definition_complete", self.predicates is None)
        allowed.add("definition_complete")
        if complete is not True:
            code = "necessary_only" if complete is False else "invalid_completeness"
            self.report(code, "definition_complete")
        kind = self.kind
        if "genus" in self.d or kind in SINGLE or kind in (
            "GroupingBySmarts", "GroupingByGenusAndDifferentiae", "GroupingByGenusAndComponent"
        ):
            genus = self.named(self.d.get("genus"), "genus")
            if genus is not None:
                self.conjuncts.append(genus)
            if kind not in BOOLEAN:
                allowed.add("genus")

        if kind in BOOLEAN:
            field = BOOLEAN[kind]
            allowed.add(field)
            operands = self.names(field, 2)
            if kind == "GroupingByIntersection":
                self.conjuncts.extend(operands)
            elif operands and len(operands) == len(self.d[field]):
                self.conjuncts.append(_combine(operands, owl.ObjectUnionOf))
            elif complete is True and not self.d.keys() - allowed:
                # Known disjuncts imply membership only for a pure disjunction.
                self.axioms.extend(owl.SubClassOf(member, subject) for member in operands)
        elif kind == "GroupingBySmarts" and self.predicates is not None:
            fields = {"predicate", "smarts_string"}
            allowed.update(fields)
            self.external({k: self.d[k] for k in fields if k in self.d}, "", require_smarts=True)
        elif kind in SINGLE:
            fields = SINGLE[kind]
            allowed.update(fields)
            self.condition({k: self.d[k] for k in fields if k in self.d}, "", fields)
        elif kind == "GroupingByGenusAndDifferentiae":
            allowed.add("differentiae")
            diffs = self.d.get("differentiae")
            if isinstance(diffs, list) and diffs:
                for i, diff in enumerate(diffs):
                    self.condition(diff, f"differentiae[{i}].")
            else:
                self.report("invalid_differentiae", "differentiae")
        elif kind == "GroupingByGenusAndComponent":
            allowed.add("component_in_class")
            self.component()
        else:
            self.report("procedural_rule" if kind in {
                "GroupingBySmarts", "AcidAnionGroupingClass", "BaseCationGroupingClass",
                "ZwitterionGroupingClass", "MolecularComponentGroupingClass"
            } else "unsupported_rule", "type")

        for field in sorted(self.d.keys() - allowed):
            self.report("procedural_condition" if field in PROCEDURAL else "unsupported_condition", field)
        if self.errors:
            self.axioms.extend(owl.SubClassOf(subject, expr) for expr in self.conjuncts)
            status = "partial" if self.axioms else "skipped"
        else:
            expr = _combine(self.conjuncts)
            if expr == subject:
                self.report("tautological_definition", "id")
                status = "partial" if self.axioms else "skipped"
            else:
                self.axioms.append(owl.EquivalentClasses([subject, expr]))
                status = "equivalent"
        for axiom in self.axioms:
            add_axiom(self.ontology, axiom)
        return self.result(status)

    def result(self, status):
        identifier = self.d.get("id")
        row = {"id": identifier if isinstance(identifier, str) else None, "type": self.kind, "status": status,
                "diagnostics": self.errors, "axioms": sorted({a.serialize() for a in self.axioms})}
        if self.predicates is not None:
            row["external_predicates"] = sorted(self.dependencies)
        return row


def compile_groupings(request: dict) -> dict:
    """Compile a request. Mapping/envelope errors raise RequestError. Rule gaps are data."""
    version = request.get("version") if isinstance(request, dict) else None
    if type(version) is not int or version not in (1, 2):
        raise RequestError("unsupported interface version")
    fields = {"version", "records", "iri_map"}
    if version == 2:
        fields.add("predicates")
    if set(request) != fields:
        raise RequestError("expected " + ", ".join(sorted(fields)))
    if not isinstance(request["records"], list) or not all(isinstance(d, dict) for d in request["records"]):
        raise RequestError("records must be an array of objects")
    vocab = Vocabulary(request["iri_map"])
    predicates = _bindings(request["predicates"], request["iri_map"]) if version == 2 else None
    ontology = Ontology()
    seen = set()
    rows = []
    references = {}
    by_rule, reasons = {}, Counter()
    for d in request["records"]:
        key = d.get("id")
        if isinstance(key, str):
            identity = str(vocab.classes.get(key, key))
            if identity in seen:
                raise RequestError("multiple definitions for a single class")
            seen.add(identity)
        compiler = RecordCompiler(ontology, vocab, d, predicates)
        row = compiler.compile()
        if version == 2 and row["id"] in vocab.classes:
            references[vocab.classes[key]] = (row, compiler.references)
        rows.append(row)
        by_rule.setdefault(row["type"], Counter())[row["status"]] += 1
        reasons.update(error["code"] for error in row["diagnostics"])
    result = {"version": version, "ontology": ontology.save_to_string("ofn"), "records": rows,
            "coverage": {"by_rule": by_rule, "by_reason": dict(reasons)}}
    if version == 2:
        _trace_dependencies(rows, references)
        result["predicates"] = predicates
        result["coverage"]["with_predicates"] = sum(bool(r["predicate_dependencies"]) for r in rows)
        result["coverage"]["with_direct_predicates"] = sum(bool(r["external_predicates"]) for r in rows)
    return result


def _trace_dependencies(rows, references):
    """Trace defining references through aliases, excluding asserted parent links."""
    for row in rows:
        row.update(predicate_dependencies=[], circular=False)
    for subject, (row, edges) in references.items():
        keys = set(row["external_predicates"])
        pending, visited = set(edges), set()
        while pending:
            node = pending.pop()
            visited.add(node)
            if node in references:
                other, children = references[node]
                keys.update(other["external_predicates"])
                pending.update(children - visited)
        row.update(predicate_dependencies=sorted(keys), circular=subject in visited)


def _unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise RequestError("duplicate JSON key")
        result[key] = value
    return result


def _invalid_number(token):
    raise RequestError("invalid JSON number: " + token)


def main():
    request = None
    try:
        request = json.load(sys.stdin, object_pairs_hook=_unique_object, parse_constant=_invalid_number)
        response = compile_groupings(request)
    except (ValueError, UnicodeError) as exc:
        version = 2 if isinstance(request, dict) and request.get("version") == 2 else 1
        print(json.dumps({"version": version, "error": str(exc)}), file=sys.stderr)
        return 2
    print(json.dumps(response, sort_keys=True, allow_nan=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
