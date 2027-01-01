"""Identifier policy: the configurable choices behind ChEMROF identifiers.

Nothing about identifier forms is fixed in the schema or in code paths. The choices
live in the ``identifiers:`` section of the repository's ``config.yaml`` (next to
``generator_args``, which ``gen-project`` reads; it ignores the extra section).
The field defaults below are the current recommendations, and ``config.yaml``
spells them out, as it does for the generators ("defaults illustrated").
See ``src/docs/identifiers.md``.

>>> policy = IdentifierPolicy()
>>> policy.grouping.id_mode, policy.grouping.references, policy.grouping.hash.version
('stable_id', 'id', 'g1')

Any subset can be overridden; unknown keys are an error.

>>> p = IdentifierPolicy.model_validate({"grouping": {"id_mode": "hash_as_id", "hash": {"length": 26}}})
>>> p.grouping.id_mode, p.grouping.hash.length, p.grouping.hash.algorithm
('hash_as_id', 26, 'sha256')
>>> IdentifierPolicy.model_validate({"grouping": {"colour": "blue"}})
Traceback (most recent call last):
...
pydantic_core._pydantic_core.ValidationError: 1 validation error for IdentifierPolicy
...

Molecule identifiers are built from a standard InChIKey and an optional qualifier:

>>> policy.molecule_curie("QNAYBMKLOCPYGJ-REOHCLBHSA-N")
'chemrof.inchikey:QNAYBMKLOCPYGJ-REOHCLBHSA-N'
>>> policy.molecule_curie("QNAYBMKLOCPYGJ-REOHCLBHSA-N", "zwitterion")
'chemrof.inchikey:QNAYBMKLOCPYGJ-REOHCLBHSA-N.zwitterion'
>>> policy.expand("chemrof.inchikey:QNAYBMKLOCPYGJ-REOHCLBHSA-N")
'https://w3id.org/chemrof/inchikey/QNAYBMKLOCPYGJ-REOHCLBHSA-N'
"""

from __future__ import annotations

import re
from functools import lru_cache
from importlib import resources
from pathlib import Path
from typing import Literal, Optional
from urllib.parse import quote

import yaml
from pydantic import BaseModel, ConfigDict, Field

#: Section of config.yaml holding the policy.
CONFIG_SECTION = "identifiers"
STANDARD_INCHIKEY = re.compile(r"^[A-Z]{14}-[A-Z]{8}SA-[A-Z]$")
ANY_INCHIKEY = re.compile(r"^[A-Z]{14}-[A-Z]{10}-[A-Z]$")


class _Strict(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)


class MoleculePolicy(_Strict):
    """How molecules that have no preserved (e.g. ChEBI) id are identified."""

    prefix: str = "chemrof.inchikey"
    namespace: str = "https://w3id.org/chemrof/inchikey/"
    #: ``standard`` accepts only standard InChIKeys (flag ``SA``); ``any`` also non-standard.
    inchikey: Literal["standard", "any"] = "standard"
    qualifier_separator: str = "."
    #: Forms one InChIKey cannot tell apart, mapped to the suffix that marks them.
    qualifiers: dict[str, str] = Field(default_factory=lambda: {
        "zwitterion": "zwitterion", "racemate": "racemate"})
    #: IRI namespace for the percent-encoded InChI, used when two structures share a key.
    collision_fallback_namespace: Optional[str] = "https://w3id.org/chemrof/ChemicalEntity/"


class HashPolicy(_Strict):
    """How a canonical definition is turned into a short string."""

    version: str = "g1"
    algorithm: str = "sha256"  # any hashlib algorithm name
    encoding: Literal["base32", "hex"] = "base32"
    #: Characters of the encoded digest kept after the version tag.
    length: int = 20
    lowercase: bool = True
    #: Hashed before the canonical JSON, as ``<domain_tag>-<version>\\n``.
    domain_tag: str = "chemrof-grouping"


class SlotRoles(_Strict):
    """How each slot of a grouping definition enters the canonical form."""

    #: single-valued references to another class
    reference: list[str] = ["genus", "counted_group", "conjugate_base_of", "conjugate_acid_of", "zwitterion_of", "component_in_class"]
    #: multivalued references; order not significant
    reference_set: list[str] = ["intersection_of_classes", "union_of_classes", "subtype_of"]
    #: numbers, written as plain decimals
    number: list[str] = ["min_value", "max_value"]
    #: CURIEs that are not groupings (properties, datatypes); expanded to IRIs
    iri: list[str] = ["on_property", "value_datatype"]
    #: strings compared as written (surrounding whitespace stripped)
    string: list[str] = ["smarts_string", "predicate"]
    #: literal values: booleans and numbers normalised, other strings as written
    value: list[str] = ["value"]
    #: multivalued nested objects, each canonicalised with these same rules; order not significant
    nested_set: list[str] = ["differentiae"]
    #: left out of the hash (identity, documentation, test data, mappings)
    excluded: list[str] = [
        "id", "type", "name", "description", "classification_examples", "cxsmiles_string",
        "definition_hash", "exact_match", "replaced_by", "aliases", "comments", "see_also",
    ]


class GroupingPolicy(_Strict):
    """How grouping classes are identified and hashed."""

    prefix: str = "chemrof.grouping"
    namespace: str = "https://w3id.org/chemrof/grouping/"
    #: ``stable_id``: an id, once assigned, never changes; the hash is a property.
    #: ``hash_as_id``: the id is ``<prefix>:<current hash>`` (an edit makes a new class).
    id_mode: Literal["stable_id", "hash_as_id"] = "stable_id"
    #: How a definition refers to another grouping inside the hash: by its IRI (``id``)
    #: or by that grouping's own hash (``hash``, Merkle over the genus chain).
    references: Literal["id", "hash"] = "id"
    #: Ids with these prefixes are kept whatever the id mode (ChEBI ids are never replaced).
    preserve_id_prefixes: list[str] = ["CHEBI"]
    #: The metaclass is part of the canonical form.
    include_metaclass: bool = True
    hash: HashPolicy = HashPolicy()
    slots: SlotRoles = SlotRoles()


class IdentifierPolicy(_Strict):
    """The whole identifier policy (the ``identifiers:`` section of config.yaml)."""

    molecule: MoleculePolicy = MoleculePolicy()
    grouping: GroupingPolicy = GroupingPolicy()
    #: Prefixes used in definitions but not declared by the schema.
    extra_prefixes: dict[str, str] = Field(default_factory=lambda: {"xsd": "http://www.w3.org/2001/XMLSchema#"})

    @classmethod
    def load(cls, path: Optional[Path] = None, **overrides) -> "IdentifierPolicy":
        """Read the ``identifiers:`` section of a config file (all defaults if absent).

        *overrides* are dotted paths, e.g. ``{"grouping.references": "hash"}``.

        >>> IdentifierPolicy.load(None, **{"grouping.hash.length": 12}).grouping.hash.length
        12
        """
        data: dict = {}
        if path is not None:
            data = (yaml.safe_load(Path(path).read_text()) or {}).get(CONFIG_SECTION) or {}
        for dotted, value in overrides.items():
            if value is None:
                continue
            node = data
            *parents, leaf = dotted.split(".")
            for key in parents:
                node = node.setdefault(key, {})
            node[leaf] = value
        return cls.model_validate(data)

    def prefixes(self) -> dict[str, str]:
        """Schema prefixes plus the policy's own namespaces and ``extra_prefixes``."""
        return {
            **self.extra_prefixes,
            **_schema_prefixes(),
            self.molecule.prefix: self.molecule.namespace,
            self.grouping.prefix: self.grouping.namespace,
        }

    def expand(self, curie: str) -> str:
        """Expand a CURIE; full IRIs are returned unchanged.

        >>> IdentifierPolicy().expand("chemrof:carbon_atom_count")
        'https://w3id.org/chemrof/carbon_atom_count'
        """
        if curie.startswith(("http://", "https://")):
            return curie
        prefix, _, local = curie.partition(":")
        prefixes = self.prefixes()
        if prefix not in prefixes:
            raise ValueError(f"unknown prefix in {curie!r}")
        return prefixes[prefix] + local

    def molecule_curie(self, inchikey: str, qualifier: Optional[str] = None) -> str:
        """CURIE for a molecule identified by InChIKey, with an optional qualifier name.

        >>> IdentifierPolicy().molecule_curie("QNAYBMKLOCPYGJ-REOHCLBNNA-N")
        Traceback (most recent call last):
        ...
        ValueError: not a standard InChIKey: 'QNAYBMKLOCPYGJ-REOHCLBNNA-N'
        """
        m = self.molecule
        pattern = STANDARD_INCHIKEY if m.inchikey == "standard" else ANY_INCHIKEY
        if not pattern.match(inchikey):
            raise ValueError(f"not a{' standard' if m.inchikey == 'standard' else 'n'} InChIKey: {inchikey!r}")
        local = inchikey
        if qualifier is not None:
            if qualifier not in m.qualifiers:
                raise ValueError(f"unknown qualifier {qualifier!r}; configured: {sorted(m.qualifiers)}")
            local += m.qualifier_separator + m.qualifiers[qualifier]
        return f"{m.prefix}:{local}"

    def molecule_fallback_iri(self, inchi: str) -> str:
        """IRI from the full InChI, for use when two structures share an InChIKey.

        >>> IdentifierPolicy().molecule_fallback_iri("InChI=1S/CH4/h1H4")
        'https://w3id.org/chemrof/ChemicalEntity/InChI%3D1S%2FCH4%2Fh1H4'
        """
        if self.molecule.collision_fallback_namespace is None:
            raise ValueError("no collision fallback configured")
        return self.molecule.collision_fallback_namespace + quote(inchi, safe="-_.~")


@lru_cache(maxsize=1)
def _schema_prefixes() -> dict[str, str]:
    text = resources.files("chemrof.schema").joinpath("chemrof.yaml").read_text()
    return yaml.safe_load(text)["prefixes"]
