"""Curation policy for ``chemrof add``: every threshold and switch the pipeline uses.

The choices live in the ``add:`` section of the repository's ``config.yaml``
(next to ``identifiers:``); the field defaults below are the current
recommendations and ``config.yaml`` spells them out.

>>> p = AddPolicy()
>>> p.generators, p.neighbours.k, p.neighbours.min_similarity
(['stereo', 'salt', 'protonation'], 10, 0.35)

Any subset can be overridden; unknown keys are an error.

>>> AddPolicy.model_validate({"neighbours": {"k": 5}}).neighbours.k
5

Rules-only placement: no similarity vote, grouping classes proposed as parents.

>>> p = AddPolicy.model_validate({"neighbours": {"vote": False}, "grouping_parents": True})
>>> p.neighbours.vote, p.grouping_parents, p.grouping_parent_prefixes
(False, True, ['CHEBI'])
>>> AddPolicy.model_validate({"neighbors": {}})
Traceback (most recent call last):
...
pydantic_core._pydantic_core.ValidationError: 1 validation error for AddPolicy
...
"""

from __future__ import annotations

from pathlib import Path
from typing import Literal, Optional

import yaml
from pydantic import BaseModel, ConfigDict, Field

#: Section of config.yaml holding the policy.
CONFIG_SECTION = "add"


class _Strict(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)


class FingerprintPolicy(_Strict):
    """Morgan fingerprint used for similarity."""

    radius: int = 2
    n_bits: int = 2048


class NeighbourPolicy(_Strict):
    """How similar reference molecules vote for parents."""

    #: similar reference molecules vote for parents; false leaves placement to rules
    #: (grouping definitions and the stereo-parent rule)
    vote: bool = True
    #: neighbours considered per query
    k: int = 10
    #: Tanimoto below this does not vote
    min_similarity: float = 0.35
    #: reference molecules with fewer stars are not neighbours (curated parents only)
    min_stars: int = 3
    #: only neighbours with the same sign of net charge vote (anion parents for anions)
    match_charge_sign: bool = True
    #: a vote is weighted by similarity ** power
    weight_power: float = 2.0
    #: a parent is proposed if its share of the total vote is at least this
    min_vote_share: float = 0.25
    #: at most this many voted parents are proposed
    max_parents: int = 3
    #: only neighbours with the same number of fragments vote (salts for salts)
    match_fragment_count: bool = True
    #: a near-duplicate differing only in stereo is proposed as a parent (ChEBI practice)
    stereo_parent: bool = True
    #: ... and then it is the only parent proposed
    stereo_parent_only: bool = True
    #: with no stereo-agnostic form in the reference, propose the generated one (a new entry)
    generated_stereo_parent: bool = False


class DuplicatePolicy(_Strict):
    """Which InChIKey matches are reported."""

    #: match on the first (connectivity) block as well as the full key
    first_block: bool = True
    #: check the generated forms (conjugates, enantiomers, salt parts), not only the input
    include_generated_forms: bool = True


class LLMPolicy(_Strict):
    """Optional LLM step proposing a readable name and a definition."""

    enabled: bool = False
    provider: Literal["anthropic"] = "anthropic"
    model: str = "claude-sonnet-5-5"
    #: environment variable holding the API key
    api_key_env: str = "ANTHROPIC_API_KEY"
    max_tokens: int = 1024
    #: sent only when set (newer models reject it)
    temperature: Optional[float] = None


class AddPolicy(_Strict):
    """The whole ``add:`` section."""

    #: saturate generators run on the new structure (see chemrof.converter.saturate)
    generators: list[str] = ["stereo", "salt", "protonation"]
    #: rounds of generation away from the input (1: direct forms only)
    max_rounds: int = 1
    #: cap on stereoisomers enumerated
    max_siblings: int = 8
    fingerprint: FingerprintPolicy = FingerprintPolicy()
    neighbours: NeighbourPolicy = NeighbourPolicy()
    duplicates: DuplicatePolicy = DuplicatePolicy()
    llm: LLMPolicy = LLMPolicy()
    #: directory of grouping definitions used for classification
    groupings: Optional[str] = "src/data/examples/valid"
    #: propose the most specific grouping classes the structure satisfies as parents
    grouping_parents: bool = False
    #: ... only those whose id has one of these prefixes (helper classes are not proposed)
    grouping_parent_prefixes: list[str] = Field(default_factory=lambda: ["CHEBI"])
    #: ... never these (definitions known not to fit the class, e.g. biogenetic classes)
    grouping_parent_exclude: list[str] = Field(default_factory=list)
    #: namers tried in order; the first that gives a name wins (``llm`` only if llm.enabled)
    #: reference: the name of an exact duplicate; derived: from a named conjugate,
    #: stereo parent or zwitterion partner; llm: the LLM proposal; iupac: openclatura
    namers: list[Literal["reference", "derived", "llm", "iupac"]] = Field(
        default_factory=lambda: ["reference", "derived", "llm", "iupac"])

    @classmethod
    def load(cls, path: Optional[Path] = None, **overrides) -> "AddPolicy":
        """Read the ``add:`` section of a config file (all defaults if absent).

        *overrides* are dotted paths, e.g. ``{"neighbours.k": 5}``; ``None`` values are ignored.

        >>> AddPolicy.load(None, **{"llm.enabled": True}).llm.enabled
        True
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
