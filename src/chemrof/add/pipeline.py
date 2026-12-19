"""Turn one structure into a proposed ChEMROF record: the ``chemrof add`` pipeline.

Steps, each driven by :class:`~chemrof.add.policy.AddPolicy` and the identifier
policy rather than by constants here:

1. read and sanitise the structure (SMILES, InChI or molfile);
2. compute formula, masses, charge, InChI, InChIKey, SMILES;
3. generate related forms with the saturate generators (conjugate acid/base,
   pH 7.3 major microspecies, stereo family, zwitterion, salt components);
4. check the input and every generated form against the reference set by full
   InChIKey and by first block;
5. assign ids through the identifier policy;
6. place it: grouping-definition classes, plus parents voted by the most
   similar reference molecules;
7. name it: reference name for a duplicate, names derived from named relatives,
   an LLM proposal (optional), the IUPAC name;
8. draft a one-line genus-differentia definition.

>>> from chemrof.add.reference import ReferenceSet
>>> ref = ReferenceSet.from_records(
...     molecules=[{"id": "X:1", "name": "propanoic acid", "stars": 3, "smiles": "CCC(=O)O",
...                 "inchikey": "XBDQKXXYIPTUBI-UHFFFAOYSA-N", "charge": 0}],
...     names={"X:9": "short-chain fatty acid"}, is_a=[("X:1", "X:9")])
>>> rec = add_structure("CCC([O-])=O", ref, AddPolicy(groupings=None))
>>> rec["status"], rec["name"]
('new', 'propanoic acid(1-)')
>>> rec["forms"][0]["relation"], rec["forms"][0]["known_as"]
('conjugate acid, pH 7.3 parent', ['X:1'])
>>> rec["entity"]["id"]
'chemrof.inchikey:XBDQKXXYIPTUBI-UHFFFAOYSA-M'
"""

from __future__ import annotations

import logging
from pathlib import Path
from typing import Optional

from rdkit import Chem, RDLogger
from rdkit.Chem import Descriptors, rdmolops
from rdkit.Chem.MolStandardize import rdMolStandardize

from chemrof.add.policy import AddPolicy
from chemrof.add.reference import ReferenceSet
from chemrof.converter.convert import ChemConverter
from chemrof.converter.parse import parse_input
from chemrof.converter.saturate import derive_names, is_zwitterion, saturate
from chemrof.converter.siblings import _mirror
from chemrof.converter.stereonaming import absolute_configuration
from chemrof.identifier_policy import ANY_INCHIKEY, STANDARD_INCHIKEY, IdentifierPolicy

logger = logging.getLogger(__name__)

#: (slot on the input, slot on the form) -> what the form is to the input
_FORWARD = {
    "conjugate_base_of": "conjugate acid",
    "conjugate_acid_of": "conjugate base",
    "has_major_microspecies_at_pH7_3": "pH 7.3 major microspecies",
    "tautomer_of": "tautomer",
    "enantiomer_form_of": "stereo-agnostic parent",
    "chirality_agnostic_form": "stereo-agnostic parent",
    "has_cationic_component": "salt cation",
    "has_anionic_component": "salt anion",
}
_INVERSE = {
    "conjugate_base_of": "conjugate base",
    "conjugate_acid_of": "conjugate acid",
    "has_major_microspecies_at_pH7_3": "pH 7.3 parent",
    "tautomer_of": "tautomer",
    "enantiomer_form_of": "stereoisomer",
    "has_left_enantiomer": "racemate",
    "has_right_enantiomer": "racemate",
}


# -- 1, 2: structure ------------------------------------------------------------


def read_structure(raw: str) -> tuple[Optional[Chem.Mol], list[str]]:
    """Parse SMILES, InChI, a molfile block or a path to one; sanitise; report issues.

    An unparseable structure gives ``None`` and the reason.

    The structure is kept as drawn: RDKit's normaliser would redraw a sulfoxide
    as ``[S+][O-]``, which then reads as a zwitterion.

    >>> mol, issues = read_structure("CCS(C)=O")
    >>> Chem.MolToSmiles(mol), issues
    ('CCS(C)=O', [])
    >>> read_structure("C1CC")
    (None, ["cannot parse structure: 'C1CC'"])
    """
    RDLogger.DisableLog("rdApp.*")
    text = raw
    if "\n" not in raw and raw.endswith((".mol", ".sdf")) and Path(raw).exists():
        text = Path(raw).read_text()
    if "M  END" in text:
        mol = Chem.MolFromMolBlock(text)
    else:
        try:
            mol = parse_input(text.strip()).mol
        except ValueError:
            mol = None
    if mol is None:
        return None, [f"cannot parse structure: {raw!r}"]
    issues = [str(m).split("ERROR: ")[-1] for m in rdMolStandardize.MolVSValidation().validate(mol)]
    if any(a.GetNumRadicalElectrons() for a in mol.GetAtoms()):
        issues.append("radical")
    return mol, issues


def properties(mol: Chem.Mol) -> dict:
    """ChEMROF slots for *mol*, plus the InChIKey and masses.

    >>> p = properties(Chem.MolFromSmiles("CC(=O)[O-]"))
    >>> p["entity"]["empirical_formula"], p["charge"], p["inchikey"]
    ('C2H3O2-', -1, 'QTBSBXVTEAMEQO-UHFFFAOYSA-M')
    """
    smiles = Chem.MolToSmiles(mol)
    entity = ChemConverter().convert(smiles)
    key = entity["id"].removeprefix("INCHIKEY:") if entity["id"].startswith("INCHIKEY:") else ""
    return {
        "entity": entity,
        "smiles": smiles,
        "inchikey": key,
        "charge": Chem.GetFormalCharge(mol),
        "average_mass": round(Descriptors.MolWt(mol), 4),
        "monoisotopic_mass": round(Descriptors.ExactMolWt(mol), 5),
        "zwitterion": is_zwitterion(mol),
    }


# -- 3: forms -------------------------------------------------------------------


def _key_of(entity: dict) -> str:
    """The InChIKey behind a saturate id (zwitterion and racemate ids carry one too)."""
    eid = entity["id"]
    for prefix in ("INCHIKEY:", "chemrof:zwitterion-"):
        if eid.startswith(prefix):
            return eid.removeprefix(prefix)
    return ""


def policy_id(entity_id: str, idp: IdentifierPolicy) -> str:
    """Map a saturate id to the identifier policy's form.

    >>> idp = IdentifierPolicy()
    >>> policy_id("INCHIKEY:QNAYBMKLOCPYGJ-REOHCLBHSA-N", idp)
    'chemrof.inchikey:QNAYBMKLOCPYGJ-REOHCLBHSA-N'
    >>> policy_id("chemrof:zwitterion-QNAYBMKLOCPYGJ-REOHCLBHSA-N", idp)
    'chemrof.inchikey:QNAYBMKLOCPYGJ-REOHCLBHSA-N.zwitterion'
    >>> policy_id("chemrof:rac-QNAYBMKLOCPYGJ-REOHCLBHSA-N", idp)
    'chemrof.inchikey:QNAYBMKLOCPYGJ-REOHCLBHSA-N.racemate'
    """
    for prefix, qualifier in (("INCHIKEY:", None), ("chemrof:zwitterion-", "zwitterion"),
                              ("chemrof:rac-", "racemate")):
        if entity_id.startswith(prefix):
            key = entity_id.removeprefix(prefix)
            pattern = STANDARD_INCHIKEY if idp.molecule.inchikey == "standard" else ANY_INCHIKEY
            return idp.molecule_curie(key, qualifier) if pattern.match(key) else entity_id
    return entity_id


def _relations(seed: dict, form: dict, mirror_key: str) -> list[str]:
    rels = []
    for slot, label in _FORWARD.items():
        value = seed.get(slot)
        if value == form["id"] or (isinstance(value, list) and form["id"] in value):
            rels.append(label)
    for slot, label in _INVERSE.items():
        value = form.get(slot)
        if value == seed["id"] or (isinstance(value, list) and seed["id"] in value):
            rels.append(label)
    if mirror_key and _key_of(form) == mirror_key and "racemate" not in rels:
        rels.append("enantiomer")
    return list(dict.fromkeys(rels))


def generate_forms(mol: Chem.Mol, policy: AddPolicy) -> tuple[dict, list[dict], list[dict]]:
    """Saturate *mol*; return the seed entity, the other entities, and the whole graph.

    A multi-fragment input (a salt, or a hydrochloride drawn as ``B.Cl``) also
    seeds each fragment, so its components and their forms are generated.
    """
    smiles = Chem.MolToSmiles(mol)
    seeds = [smiles]
    frags = rdmolops.GetMolFrags(mol, asMols=True)
    if "salt" in policy.generators and len(frags) > 1:
        seeds += [Chem.MolToSmiles(f) for f in frags]
    graph = saturate(seeds, generators=policy.generators, max_rounds=policy.max_rounds,
                     max_siblings=policy.max_siblings)
    seed = graph[0]
    if len(frags) > 1:
        for f in graph[1:len(seeds)]:
            seed.setdefault("has_part", []).append(f["id"])
    return seed, graph[1:], graph


# -- 4: duplicates --------------------------------------------------------------


def _canonical(smiles: str) -> Optional[str]:
    mol = Chem.MolFromSmiles(smiles)
    return Chem.MolToSmiles(mol) if mol is not None else None


def duplicate_hits(key: str, smiles: str, ref: ReferenceSet, first_block: bool) -> list[dict]:
    """Reference molecules sharing *key*, or its first block, with what differs."""
    if not key:
        return []
    hits = []
    canon = _canonical(smiles)
    query = Chem.MolFromSmiles(smiles)
    for mid in ref.by_key(key):
        m = ref.molecule(mid)
        same = canon is not None and _canonical(m["smiles"]) == canon
        hits.append({"id": mid, "name": m["name"], "match": "inchikey",
                     "verdict": "exact duplicate" if same else
                     "same InChIKey, different structure (tautomer, zwitterion or drawing)"})
    if first_block:
        block, rest = key.split("-")[0], key.split("-")[1:]
        for mid in ref.by_first_block(block):
            m = ref.molecule(mid)
            if m["inchikey"] == key:
                continue
            other = m["inchikey"].split("-")[1:]
            if other[0][:8] != rest[0][:8] and other[1] != rest[1]:
                verdict = "stereo/isotope and protonation variant"
            elif other[0][:8] != rest[0][:8]:
                verdict = ("stereoisomer" if not rest[0].startswith("UHFFFAOY") else "stereo-specified form")
                if other[0].startswith("UHFFFAOY"):
                    # a zwitterion's stereo-agnostic parent must be a zwitterion too; a tautomeric
                    # drawing of the same neutral molecule is accepted
                    ref_mol = Chem.MolFromSmiles(m["smiles"])
                    same = ref_mol is not None and is_zwitterion(ref_mol) == is_zwitterion(query)
                    verdict = "stereo-agnostic form" if same else "stereo-agnostic form of the zwitterion partner"
            else:
                verdict = "protonation variant"
            hits.append({"id": mid, "name": m["name"], "match": "first block", "verdict": verdict})
    return hits


# -- 6: placement ---------------------------------------------------------------


def classify_groupings(smiles: str, registry, ref: ReferenceSet) -> dict:
    """Grouping classes *smiles* belongs to, and the most specific of them."""
    if registry is None:
        return {"all": [], "most_specific": []}
    members = [c for c in registry.classes() if registry.is_member(c, smiles)]
    for c in members:
        ref.names.setdefault(c, registry.definitions[c].get("name", c))
    return {"all": members, "most_specific": ref.most_specific(members)}


def vote_parents(mol: Chem.Mol, key: str, ref: ReferenceSet, policy: AddPolicy,
                 near_duplicates: list[dict]) -> tuple[list[dict], list[dict]]:
    """Parents proposed by similar reference molecules, plus the neighbours themselves."""
    npol, fp = policy.neighbours, policy.fingerprint
    charge = Chem.GetFormalCharge(mol)
    sign = (charge > 0) - (charge < 0)
    neighbours = ref.neighbours(
        mol, k=npol.k, min_similarity=npol.min_similarity, radius=fp.radius, n_bits=fp.n_bits,
        min_stars=npol.min_stars, charge_sign=sign if npol.match_charge_sign else None,
        fragments=len(rdmolops.GetMolFrags(mol)) if npol.match_fragment_count else None,
        exclude_keys=[key]) if npol.vote else []
    votes: dict[str, float] = {}
    support: dict[str, list[str]] = {}
    total = 0.0
    for n in neighbours:
        w = n.similarity ** npol.weight_power
        total += w
        for p in n.parents:
            votes[p] = votes.get(p, 0.0) + w
            support.setdefault(p, []).append(n.id)
    proposed = []
    for p, v in sorted(votes.items(), key=lambda kv: -kv[1]):
        share = v / total if total else 0.0
        if share >= npol.min_vote_share and len(proposed) < npol.max_parents:
            proposed.append({"id": p, "name": ref.name(p), "share": round(share, 3),
                             "source": "neighbour vote", "supported_by": support[p]})
    if npol.stereo_parent:
        stereo = [{"id": h["id"], "name": h["name"], "share": 1.0, "source": "stereo-agnostic form",
                   "supported_by": []} for h in near_duplicates if h["verdict"] == "stereo-agnostic form"]
        if stereo and npol.stereo_parent_only:
            proposed = stereo
        else:
            proposed = stereo + [p for p in proposed if p["id"] not in {s["id"] for s in stereo}]
    keep = set(ref.most_specific(p["id"] for p in proposed))
    proposed = [p for p in proposed if p["id"] in keep]
    neighbour_rows = [{"id": n.id, "name": n.name, "similarity": n.similarity,
                       "parents": [ref.name(p) for p in n.parents]} for n in neighbours]
    return proposed, neighbour_rows


def grouping_parents(groupings: dict, parents: list[dict], ref: ReferenceSet, policy: AddPolicy) -> list[dict]:
    """Add the most specific grouping classes to *parents*, then drop redundant ancestors.

    >>> ref = ReferenceSet.from_records([], {"CHEBI:2": "acid", "CHEBI:3": "fatty acid"}, [("CHEBI:3", "CHEBI:2")])
    >>> g = {"all": ["CHEBI:2", "CHEBI:3", "chemrof:X"], "most_specific": ["CHEBI:3", "chemrof:X"]}
    >>> [p["name"] for p in grouping_parents(g, [], ref, AddPolicy(grouping_parents=True))]
    ['fatty acid']
    """
    prefixes = tuple(f"{p}:" for p in policy.grouping_parent_prefixes)
    have = {p["id"] for p in parents}
    proposed = parents + [{"id": g, "name": ref.name(g), "share": 1.0, "source": "grouping definition",
                           "supported_by": []}
                          for g in groupings["most_specific"]
                          if g.startswith(prefixes) and g not in have and g not in policy.grouping_parent_exclude]
    keep = set(ref.most_specific(p["id"] for p in proposed))
    return [p for p in proposed if p["id"] in keep]


# -- 7, 8: names and definition -------------------------------------------------


def _iupac(smiles: str) -> Optional[str]:
    try:
        from openclatura import name as oc_name
    except ImportError:
        return None
    try:
        result = oc_name(smiles)
    except Exception:  # openclatura raises on structures it cannot name
        return None
    return result.name if getattr(result, "ok", False) else None


def derived_name(seed: dict, graph: list[dict], known: dict[str, str]) -> Optional[str]:
    """Name the seed after named relatives (conjugates, stereo parent, zwitterion partner)."""
    ents = [dict(e) for e in graph]
    for e in ents:
        if e["id"] in known:
            e["name"] = known[e["id"]]
    derive_names(ents)
    name = ents[0].get("name")
    return name if name and name != seed.get("empirical_formula") and not name.startswith("rac-C") else None


def _article(phrase: str) -> str:
    """Indefinite article; plural class names become 'a member of the class of'.

    >>> _article("epoxide"), _article("α-amino acid"), _article("pyridines")
    ('an epoxide', 'an α-amino acid', 'a member of the class of pyridines')
    """
    if phrase.endswith("s") and not phrase.endswith(("ss", "is", "us")):
        return f"a member of the class of {phrase}"
    return ("an " if phrase[:1].lower() in "aeiouα" else "a ") + phrase


def template_definition(record: dict) -> Optional[str]:
    """ChEBI-style one-line definition from the placement and the form relations.

    >>> template_definition({"genus": "fatty acid anion", "relations": {"conjugate acid": "X acid"},
    ...                      "differentiae": [], "pH73": True, "zwitterion": False, "config": None})
    'A fatty acid anion that is the conjugate base of X acid; major species at pH 7.3.'
    >>> template_definition({"genus": "amide", "relations": {}, "differentiae": ["epoxide", "ether"],
    ...                      "pH73": False, "zwitterion": False, "config": None})
    'An amide that is also an epoxide and an ether.'
    """
    genus = record.get("genus")
    if not genus:
        return None
    rel = record["relations"]
    head = _article(genus)
    head = head[0].upper() + head[1:]
    tail = "; major species at pH 7.3." if record.get("pH73") else "."
    if record.get("zwitterion") and "tautomer" in rel:
        return f"{head} obtained by transfer of a proton within {rel['tautomer']}{tail}"
    if "conjugate acid" in rel:
        return f"{head} that is the conjugate base of {rel['conjugate acid']}{tail}"
    if "conjugate base" in rel:
        return f"{head} that is the conjugate acid of {rel['conjugate base']}{tail}"
    if "stereo-agnostic parent" in rel and record.get("config"):
        return f"{head} that has {record['config']} configuration."
    diffs = record.get("differentiae") or []
    if not diffs:
        return f"{head}."
    parts = [_article(d) for d in diffs]
    joined = parts[0] if len(parts) == 1 else ", ".join(parts[:-1]) + " and " + parts[-1]
    return f"{head} that is also {joined}."


# -- driver ---------------------------------------------------------------------


def add_structure(raw: str, ref: ReferenceSet, policy: AddPolicy,
                  idp: Optional[IdentifierPolicy] = None, registry=None, llm=None) -> dict:
    """Run the whole pipeline on one structure; return the proposed record."""
    idp = idp or IdentifierPolicy()
    mol, issues = read_structure(raw)
    if mol is None:
        return {"input": raw, "status": "invalid", "name": None, "validation_issues": issues, "entity": {}}
    props = properties(mol)
    seed, forms, graph = generate_forms(mol, policy)
    key = props["inchikey"]

    # duplicates: the input, then each generated form
    dup_input = duplicate_hits(key, props["smiles"], ref, policy.duplicates.first_block)
    exact = [h for h in dup_input if h["verdict"] == "exact duplicate"]
    mirror_key = ""
    if any(a.GetChiralTag() != Chem.ChiralType.CHI_UNSPECIFIED for a in mol.GetAtoms()):
        mk = properties(_mirror(mol))["inchikey"]
        mirror_key = mk if mk != key else ""
    form_rows = []
    known: dict[str, str] = {}
    for f in forms:
        fkey = _key_of(f)
        rels = _relations(seed, f, mirror_key)
        hits = (duplicate_hits(fkey, f.get("smiles_string", ""), ref, False)
                if policy.duplicates.include_generated_forms and f.get("smiles_string") else [])
        known_as = [h["id"] for h in hits if h["verdict"] == "exact duplicate"]
        if known_as:
            known[f["id"]] = ref.name(known_as[0])
        form_rows.append({
            "id": policy_id(f["id"], idp), "relation": ", ".join(rels) or "related",
            "type": f.get("type", "").removeprefix("chemrof:"), "smiles": f.get("smiles_string"),
            "inchikey": fkey, "known_as": known_as,
        })
    form_rows.sort(key=lambda r: (r["relation"] == "related", r["relation"]))

    # ids
    entity = dict(props["entity"])
    new_id = policy_id(seed["id"], idp)
    entity["id"] = exact[0]["id"] if exact else new_id
    entity.pop("name", None)

    # placement
    groupings = classify_groupings(props["smiles"], registry, ref)
    parents, neighbours = vote_parents(mol, key, ref, policy, dup_input)
    npol = policy.neighbours
    stereo_only = npol.stereo_parent_only and any(p["source"] == "stereo-agnostic form" for p in parents)
    if policy.grouping_parents and not stereo_only:
        parents = grouping_parents(groupings, parents, ref, policy)
    if npol.generated_stereo_parent and not any(p["source"] == "stereo-agnostic form" for p in parents):
        agnostic = [r for r in form_rows if "stereo-agnostic parent" in r["relation"]]
        if agnostic:
            name = _iupac(agnostic[0]["smiles"]) or agnostic[0]["id"]
            new_parent = {"id": agnostic[0]["id"], "name": name, "share": 1.0, "inchikey": agnostic[0]["inchikey"],
                          "source": "generated stereo-agnostic form (new entry)", "supported_by": []}
            parents = [new_parent] if npol.stereo_parent_only else [new_parent] + parents

    # names
    rel_names: dict[str, str] = {}
    for row in form_rows:
        if row["known_as"]:
            for r in row["relation"].split(", "):
                rel_names.setdefault(r, ref.name(row["known_as"][0]))
    candidates = {
        "reference": ref.name(exact[0]["id"]) if exact else None,
        "derived": derived_name(seed, graph, known),
        "iupac": _iupac(props["smiles"]),
    }
    context = {
        "smiles": props["smiles"], "formula": entity.get("empirical_formula"),
        "iupac": candidates["iupac"], "derived": candidates["derived"],
        "related_forms": rel_names,
        "parents": [p["name"] for p in parents],
        "groupings": [ref.name(g) for g in groupings["most_specific"]],
        "neighbours": [f"{n['name']} ({n['similarity']})" for n in neighbours[:5]],
    }
    if llm is not None and policy.llm.enabled:
        candidates["llm"] = llm.name(context)
    name = next((candidates[n] for n in policy.namers if candidates.get(n)), None)

    # definition
    genus = parents[0]["name"] if parents else (
        ref.name(groupings["most_specific"][0]) if groupings["most_specific"] else None)
    implied = {p["id"] for p in parents}.union(*(ref.ancestors(p["id"]) for p in parents))
    diffs = [p["name"] for p in parents[1:]]
    for g in groupings["most_specific"]:
        if g not in implied and ref.name(g) not in diffs + [genus]:
            diffs.append(ref.name(g))
    config = absolute_configuration(mol)
    definition = {"template": template_definition({
        "genus": genus, "relations": rel_names, "differentiae": diffs[:3],
        "pH73": any("pH 7.3 parent" in r["relation"] for r in form_rows),
        "zwitterion": props["zwitterion"], "config": config.strip("()") if config else None,
    })}
    if llm is not None and policy.llm.enabled:
        definition["llm"] = llm.define({**context, "name": name, "genus": genus})
    if name:
        entity["name"] = name
    if definition.get("llm") or definition["template"]:
        entity["description"] = definition.get("llm") or definition["template"]

    return {
        "input": raw,
        "status": "duplicate" if exact else "new",
        "name": name,
        "name_candidates": candidates,
        "validation_issues": issues,
        "computed": {k: props[k] for k in ("smiles", "inchikey", "charge", "average_mass",
                                            "monoisotopic_mass", "zwitterion")}
                    | {"formula": entity.get("empirical_formula"), "inchi": entity.get("inchi_string")},
        "duplicates": {
            "input": dup_input,
            "forms": [{"form": r["id"], "relation": r["relation"], "known_as": r["known_as"]}
                      for r in form_rows if r["known_as"]],
        },
        "forms": form_rows,
        "groupings": {"all": [{"id": g, "name": ref.name(g)} for g in groupings["all"]],
                      "most_specific": [{"id": g, "name": ref.name(g)} for g in groupings["most_specific"]]},
        "proposed_parents": parents,
        "neighbours": neighbours,
        "definition": definition,
        "entity": entity,
    }
