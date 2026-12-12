"""Content-based identifiers for grouping class definitions.

A grouping definition is data (an instance of a grouping metaclass, see
:mod:`chemrof.grouping.evaluate`). Its *definition hash* is computed from a
canonical form of its logical content. Every choice in that computation (which
slots count and how, how references to other groupings are written, the hash
algorithm, encoding, length and version tag) comes from
:class:`chemrof.identifier_policy.IdentifierPolicy`, which is read from the
``identifiers:`` section of ``config.yaml``. The defaults are:

- the metaclass and the logical slots; name, description, own id and
  classification examples are left out;
- set-valued slots sorted and de-duplicated; numbers as plain decimals; CURIEs
  expanded to IRIs; SMARTS as written (whitespace stripped);
- references to other groupings by IRI (``references: id``); ``references: hash``
  uses the referenced grouping's own hash instead (Merkle over the genus chain);
- ``g1`` + the first 20 characters of the lower-case base32 SHA-256 digest.

>>> defs = [
...     {"id": "CHEBI:46883", "type": "MolecularComponentGroupingClass", "name": "carboxy group",
...      "smarts_string": "[CX3](=O)[OX2H1]"},
...     {"id": "CHEBI:33575", "type": "GroupingBySmarts", "genus": "CHEBI:23367",
...      "smarts_string": "[CX3](=O)[OX2H1]"},
...     {"id": "CHEBI:35692", "type": "GroupingByGenusAndGroupCount", "name": "dicarboxylic acid",
...      "genus": "CHEBI:33575", "counted_group": "CHEBI:46883", "min_value": 2, "max_value": 2},
... ]
>>> ids = grouping_ids(defs)
>>> ids["CHEBI:35692"]
'g1vv5jpzipdiwyzfxnrjqp'

Renaming, redescribing or re-identifying a definition does not change its hash;
changing a logical slot does.

>>> renamed = dict(defs[2], id="chemrof:X", name="diacid", description="two COOH")
>>> grouping_ids(defs[:2] + [renamed])["chemrof:X"] == ids["CHEBI:35692"]
True
>>> edited = dict(defs[2], min_value=3, max_value=3)
>>> grouping_ids(defs[:2] + [edited])["CHEBI:35692"] == ids["CHEBI:35692"]
False

With ``references: id`` an edit to the genus leaves descendants' hashes alone;
with ``references: hash`` (Merkle) it changes them.

>>> from chemrof.identifier_policy import IdentifierPolicy
>>> merkle = IdentifierPolicy.load(**{"grouping.references": "hash"})
>>> genus_edited = [defs[0], dict(defs[1], smarts_string="C(=O)[OH]"), defs[2]]
>>> grouping_ids(genus_edited)["CHEBI:35692"] == ids["CHEBI:35692"]
True
>>> grouping_ids(genus_edited, merkle)["CHEBI:35692"] == grouping_ids(defs, merkle)["CHEBI:35692"]
False
"""

from __future__ import annotations

import base64
import hashlib
import json
from decimal import Decimal
from typing import Callable, Iterable, Optional

from chemrof.grouping.evaluate import metaclass_of
from chemrof.identifier_policy import HashPolicy, IdentifierPolicy, SlotRoles

DEFAULT_POLICY = IdentifierPolicy()


def normalise_number(value) -> str:
    """Write a number as a plain decimal string.

    >>> [normalise_number(v) for v in (16, 16.0, "16", 0.50, 1e2, -3)]
    ['16', '16', '16', '0.5', '100', '-3']
    """
    if isinstance(value, bool):
        raise ValueError(f"expected a number, got {value!r}")
    return format(Decimal(str(value).strip()).normalize(), "f")


def normalise_value(value) -> str:
    """Normalise a literal value.

    >>> [normalise_value(v) for v in (True, "TRUE", "odd", 16, 16.0)]
    ['true', 'true', 'odd', '16', '16']
    """
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, (int, float)):
        return normalise_number(value)
    text = str(value).strip()
    return text.lower() if text.lower() in ("true", "false") else text


def _canonical_json(obj) -> str:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def canonical_form(
    definition: dict, resolve: Callable[[str], str], policy: IdentifierPolicy = DEFAULT_POLICY,
) -> dict:
    """The canonical logical content of *definition*.

    *resolve* maps a referenced class CURIE to the string that stands for it.
    A slot with no role in ``policy.grouping.slots`` is an error, so a new
    logical slot cannot drop out of the hash unnoticed.

    >>> canonical_form({"id": "x", "type": "GroupingByUnion", "name": "n",
    ...                 "union_of_classes": ["CHEBI:2", "CHEBI:1", "CHEBI:2"]}, DEFAULT_POLICY.expand)
    {'metaclass': 'GroupingByUnion', 'union_of_classes': ['http://purl.obolibrary.org/obo/CHEBI_1', 'http://purl.obolibrary.org/obo/CHEBI_2']}
    """
    roles: SlotRoles = policy.grouping.slots
    known = set().union(*(getattr(roles, f) for f in SlotRoles.model_fields))
    unknown = set(definition) - known
    if unknown:
        raise ValueError(f"{definition.get('id')}: slots with no role in the identifier policy: {sorted(unknown)}")
    form: dict = {}
    if policy.grouping.include_metaclass and "type" in definition:
        form["metaclass"] = metaclass_of(definition)
    for slot, value in definition.items():
        if value is None or value == [] or slot in roles.excluded:
            continue
        if slot in roles.reference:
            form[slot] = resolve(value)
        elif slot in roles.reference_set:
            form[slot] = sorted({resolve(v) for v in value})
        elif slot in roles.number:
            form[slot] = normalise_number(value)
        elif slot in roles.iri:
            form[slot] = policy.expand(value)
        elif slot in roles.string:
            form[slot] = value.strip()
        elif slot in roles.value:
            form[slot] = normalise_value(value)
        elif slot in roles.nested_set:
            parts = {_canonical_json(canonical_form(x, resolve, policy)) for x in value}
            form[slot] = [json.loads(p) for p in sorted(parts)]
    return form


def encode(canonical: dict, hash_policy: HashPolicy = DEFAULT_POLICY.grouping.hash) -> str:
    """Hash a canonical form to a short, version-tagged string.

    >>> encode({"metaclass": "GroupingBySmarts", "smarts_string": "[#6]"})
    'g1zxcmzfvbyeivwbfnxtel'
    >>> encode({"metaclass": "GroupingBySmarts", "smarts_string": "[#6]"},
    ...        HashPolicy(version="h1", encoding="hex", length=12))
    'h163c15faa2044'
    """
    h = hash_policy
    payload = f"{h.domain_tag}-{h.version}\n{_canonical_json(canonical)}".encode()
    digest = hashlib.new(h.algorithm, payload).digest()
    text = base64.b32encode(digest).decode() if h.encoding == "base32" else digest.hex()
    text = text.lower() if h.lowercase else text.upper()
    return h.version + text[: h.length]


def _resolver(definitions: list[dict], policy: IdentifierPolicy):
    """Return (resolve, compute): CURIE-or-IRI -> canonical reference, and IRI -> hash."""
    by_iri = {policy.expand(d["id"]): d for d in definitions}
    merkle = policy.grouping.references == "hash"
    ids: dict[str, str] = {}
    visiting: set[str] = set()

    def resolve(ref: str) -> str:
        iri = policy.expand(ref)
        return compute(iri) if merkle and iri in by_iri else iri

    def compute(iri: str) -> str:
        if iri not in ids:
            if iri in visiting:
                raise ValueError(f"cyclic grouping references through {by_iri[iri]['id']}")
            visiting.add(iri)
            ids[iri] = encode(canonical_form(by_iri[iri], resolve, policy), policy.grouping.hash)
            visiting.discard(iri)
        return ids[iri]

    return resolve, compute


def grouping_ids(definitions: Iterable[dict], policy: IdentifierPolicy = DEFAULT_POLICY) -> dict[str, str]:
    """Definition hash for every definition, keyed by the definition's id.

    References match ids whether written as CURIEs or as full IRIs. Cyclic
    references are an error when references are by hash.

    >>> merkle = IdentifierPolicy.load(**{"grouping.references": "hash"})
    >>> grouping_ids([{"id": "CHEBI:1", "type": "GroupingByUnion", "union_of_classes": ["CHEBI:2"]},
    ...               {"id": "CHEBI:2", "type": "GroupingByUnion",
    ...                "union_of_classes": ["http://purl.obolibrary.org/obo/CHEBI_1"]}], merkle)
    Traceback (most recent call last):
    ...
    ValueError: cyclic grouping references through CHEBI:1
    """
    definitions = list(definitions)
    _, compute = _resolver(definitions, policy)
    return {d["id"]: compute(policy.expand(d["id"])) for d in definitions}


def canonical_forms(definitions: Iterable[dict], policy: IdentifierPolicy = DEFAULT_POLICY) -> dict[str, dict]:
    """Canonical form of every definition (the input to :func:`encode`), keyed by id.

    >>> canonical_forms([{"id": "CHEBI:1", "type": "GroupingBySmarts", "genus": "CHEBI:2",
    ...                   "smarts_string": " [#6] "}])["CHEBI:1"]
    {'metaclass': 'GroupingBySmarts', 'genus': 'http://purl.obolibrary.org/obo/CHEBI_2', 'smarts_string': '[#6]'}
    """
    definitions = list(definitions)
    resolve, _ = _resolver(definitions, policy)
    return {d["id"]: canonical_form(d, resolve, policy) for d in definitions}


def assigned_id(class_id: Optional[str], definition_hash: str, policy: IdentifierPolicy = DEFAULT_POLICY) -> str:
    """The id a grouping should carry under the policy's ``id_mode``.

    Ids with a preserved prefix (CHEBI by default) are always kept. Otherwise
    ``stable_id`` keeps an existing id and gives a new class (no id yet) its birth
    hash; ``hash_as_id`` always uses the current hash.

    >>> assigned_id("CHEBI:15889", "g1abc")
    'CHEBI:15889'
    >>> assigned_id("chemrof:AldoseOrKetose", "g1abc")
    'chemrof:AldoseOrKetose'
    >>> assigned_id(None, "g1abc")
    'chemrof.grouping:g1abc'
    >>> assigned_id("chemrof:AldoseOrKetose", "g1abc", IdentifierPolicy.load(**{"grouping.id_mode": "hash_as_id"}))
    'chemrof.grouping:g1abc'
    """
    g = policy.grouping
    if class_id and class_id.split(":", 1)[0] in g.preserve_id_prefixes:
        return class_id
    if class_id and g.id_mode == "stable_id":
        return class_id
    return f"{g.prefix}:{definition_hash}"
