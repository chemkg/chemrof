"""Bring every mirrored definition into line with its recorded charge and salt scopes. Policy, not a try: no score is consulted.

A class rooted in the organic molecules gets the genus for its scope. Where a definition still accepts a
charge form outside its scope (measured on every ChEBI structure), it is narrowed with a differentia or an
intersection.

Where salts, solvates or mixtures count, the class becomes a union of the single molecules (a helper class) and one helper
class per kind, whose members are there because a component is one of those molecules. Taking a helper out of the union
takes that kind out of the class again. Running the script again changes nothing.

    uv run python autoresearch/apply_charge_scopes.py
"""

from __future__ import annotations

import typer

import evaluate as ev
import loop
from chemrof.charge_scope import read_scopes
from chemrof.grouping.evaluate import GroupingRegistry, metaclass_of
from prepare import ROOT

ORGANIC = "CHEBI:50860"
NEUTRAL, WITH_PERMANENT, ANION, CATION, SALT, SINGLE = (f"chemrof:{x}" for x in (
    "NeutralOrganicMolecule", "NeutralOrPermanentlyChargedOrganicMolecule", "NetAnion", "NetCation", "Salt", "SingleMolecule"))
PREDICATE = {NEUTRAL: "chemrof:is_neutral_form", WITH_PERMANENT: "chemrof:is_neutral_form_or_permanent_ion"}
ROOTS = {
    NEUTRAL: {"name": "neutral organic molecule", "genus": ORGANIC, "on_property": PREDICATE[NEUTRAL], "value": "true", "value_datatype": "xsd:boolean",
              "description": "An organic compound that is one covalently connected molecule without charge. Betaines, nitro compounds and N-oxides qualify; ions, zwitterions, salts, solvates and mixtures do not."},
    WITH_PERMANENT: {"name": "neutral or permanently charged organic molecule", "genus": ORGANIC, "on_property": PREDICATE[WITH_PERMANENT], "value": "true", "value_datatype": "xsd:boolean",
                     "description": "An organic compound that is one covalently connected molecule with its protonation sites uncharged: a neutral molecule, or an ion that no gain or loss of protons makes neutral, such as a quaternary ammonium, or none without breaking up an aromatic ring, such as a flavylium."},
    ANION: {"name": "entity with net negative charge", "genus": "CHEBI:23367", "differentiae": [{"on_property": "chemrof:elemental_charge", "max_value": -1}, {"on_property": "chemrof:component_count", "min_value": 1, "max_value": 1}],
            "description": "A single entity whose net charge is negative. Zwitterions, betaines and salts are not included."},
    CATION: {"name": "entity with net positive charge", "genus": "CHEBI:23367", "differentiae": [{"on_property": "chemrof:elemental_charge", "min_value": 1}, {"on_property": "chemrof:component_count", "min_value": 1, "max_value": 1}],
             "description": "A single entity whose net charge is positive. Zwitterions, betaines and salts are not included."},
    SINGLE: {"name": "single molecule", "genus": "CHEBI:23367", "on_property": "chemrof:component_count", "min_value": 1, "max_value": 1,
             "description": "An entity whose atoms are all connected, of any charge."},
    SALT: {"name": "salt", "genus": "CHEBI:23367", "on_property": "chemrof:is_salt", "value": "true", "value_datatype": "xsd:boolean",
           "description": "An ion with its counter-ion, or an acid with a base drawn uncharged, hydrated or not."},
    "chemrof:OrdinarySalt": {"name": "salt without a permanent organic ion", "genus": SALT, "on_property": "chemrof:is_ordinary_salt", "value": "true", "value_datatype": "xsd:boolean",
                             "description": "A salt none of whose organic ions is permanent: proton transfer would neutralise each of them."},
    "chemrof:PermanentIonSalt": {"name": "salt of a permanent organic ion", "genus": SALT, "on_property": "chemrof:is_permanent_ion_salt", "value": "true", "value_datatype": "xsd:boolean",
                                 "description": "A salt of an organic ion that no gain or loss of protons makes neutral, such as a quaternary ammonium halide or a tetraphenylborate."},
    "chemrof:Solvate": {"name": "solvate", "genus": "CHEBI:23367", "on_property": "chemrof:is_solvate", "value": "true", "value_datatype": "xsd:boolean",
                        "description": "One uncharged compound together with a solvent, usually water. A hydrated salt is a salt."},
    "chemrof:Mixture": {"name": "other entity of several components", "genus": "CHEBI:23367", "on_property": "chemrof:is_mixture", "value": "true", "value_datatype": "xsd:boolean",
                        "description": "An entity of several components that is neither a salt nor a solvate, or whose proton is drawn as a separate component."},
}
#: slot of the salt record -> (genus, words for the helper class)
KINDS = {"salts": ("chemrof:OrdinarySalt", "salts"), "permanent_ion_salts": ("chemrof:PermanentIonSalt", "permanent ion salts"),
         "solvates": ("chemrof:Solvate", "solvates"), "mixtures": ("chemrof:Mixture", "mixtures")}
OLD_CONSTRAINTS = {("chemrof:elemental_charge", 0, 0), ("chemrof:component_count", 1, 1)}


def root_for(scope: dict) -> str | None:
    """The helper class that has a scope's charge forms."""
    if scope["scope"] == "NEUTRAL":
        return WITH_PERMANENT if scope["permanent_ions"] == "INCLUDED" else NEUTRAL
    return {"ANION": ANION, "CATION": CATION, "SALT": SALT, "EITHER": SINGLE}.get(scope["scope"])


def replace_constraints(d: dict, root: str) -> dict:
    """Swap 'charge 0' and 'one component' differentiae for the scope's predicate."""
    old = [x for x in d.get("differentiae", []) if (x.get("on_property"), x.get("min_value"), x.get("max_value")) in OLD_CONSTRAINTS
           or x.get("on_property") in PREDICATE.values()]
    if not old:
        return d
    kept = [x for x in d["differentiae"] if x not in old]
    return {**d, "differentiae": kept + [{"on_property": PREDICATE[root], "value": "true", "value_datatype": "xsd:boolean"}]}


def helper_id(name: str, suffix: str) -> str:
    """
    >>> helper_id("carboxylic acid", "SingleMolecule")
    'chemrof:CarboxylicAcidSingleMolecule'
    """
    return "chemrof:" + "".join(w.capitalize() for w in loop.slug(name).split("_")) + suffix


def with_components(c: str, d: dict, slots: list[str]) -> dict[str, dict]:
    """Class *c* as a union of its single molecules and, for each kind in *slots*, the entities with one of them as a component."""
    core = helper_id(d["name"], "SingleMolecule")
    out = {core: {**{k: v for k, v in d.items() if k not in ("classification_examples", "subtype_of")}, "id": core, "name": f"{d['name']}, single molecule"}}
    for slot in slots:
        genus, words = KINDS[slot]
        kind = helper_id(d["name"], "".join(w.capitalize() for w in words.split()))
        out[kind] = {"id": kind, "type": "GroupingByGenusAndComponent", "name": f"{d['name']}, {words}", "genus": genus, "component_in_class": core,
                     "description": f"Counted under {d['name']} because one of the components is a member, not because the whole is one molecule of that kind."}
    outer = {k: d[k] for k in ("id", "name", "description", "subtype_of", "classification_examples") if k in d}
    outer["description"] = f"{d['description'].rstrip('.')}. Also covers its {' and '.join(KINDS[s][1] for s in slots)}, as separate parts of the union."
    return {**out, c: {**outer, "type": "GroupingByUnion", "union_of_classes": list(out)}}


def narrowed(c: str, d: dict, root: str) -> dict[str, dict]:
    """Definitions that restrict class *c* to the charge forms of *root*."""
    kind = metaclass_of(d)
    if kind == "GroupingByIntersection":
        return {c: {**d, "intersection_of_classes": [*d["intersection_of_classes"], root]}}
    if kind.startswith("GroupingByGenusAnd") and root in PREDICATE:
        own = d.get("differentiae") or [{k: d[k] for k in ("counted_group", "on_property", "min_value", "max_value", "value", "value_datatype") if k in d}]
        base = {k: v for k, v in d.items() if k not in ("counted_group", "on_property", "min_value", "max_value", "value", "value_datatype", "differentiae", "classification_examples")}
        own = own + [{"on_property": PREDICATE[root], "value": "true", "value_datatype": "xsd:boolean"}]
        out = {**base, "type": "GroupingByGenusAndDifferentiae", "differentiae": own}
        return {c: {**out, **({"classification_examples": d["classification_examples"]} if "classification_examples" in d else {})}}
    helper = helper_id(d["name"], "AnyCharge")
    inner = {**{k: v for k, v in d.items() if k not in ("classification_examples", "subtype_of")}, "id": helper, "name": f"{d['name']} in any charge form",
             "description": f"{d['description'].rstrip('.')}. Helper: charge is not restricted."}
    outer = {k: d[k] for k in ("id", "name", "description", "subtype_of", "classification_examples") if k in d}
    return {helper: inner, c: {**outer, "type": "GroupingByIntersection", "intersection_of_classes": [helper, root]}}


def settle(ws: loop.Workspace, d: dict[str, dict], scopes: dict[str, dict], classes: list[str]) -> dict[str, dict]:
    """Narrow the definitions of *classes* until none accepts an entity outside its scope."""
    d = dict(d)
    for round_ in range(6):
        conflicts = ev.scope_conflicts(ws.bench, d, scopes, classes)
        bad = {c for c, (leaked, _) in conflicts.items() if leaked.any()}
        # narrow a class only when nothing it is built on is still to be narrowed
        ready = [c for c in classes if c in bad and not (ev.closure(c, d) - {c}) & bad]
        print(f"round {round_}: {len(bad)} classes accept entities outside their scope; narrowing {len(ready)}", flush=True)
        if not ready:
            break
        for c in ready:
            d |= narrowed(c, d[c], root_for(scopes[c]))
    assert not bad, sorted(bad)
    missed = {c: int(m.sum()) for c, (_, m) in conflicts.items() if m.any()}
    print("rejected although covered:", missed or "none", flush=True)
    return d


def main() -> None:
    """Rewrite the definitions and report what changed."""
    ws = loop.Workspace()
    scopes, before = read_scopes(ROOT / "src/data/charge_scope/chebi.tsv", ROOT / "src/data/charge_scope/salts.tsv"), dict(ws.definitions)
    d = {**before, **{r: {**before.get(r, {}), "id": r, "type": "GroupingByGenusAndPropertyValue" if "value" in x else "GroupingByGenusAndDifferentiae" if "differentiae" in x else "GroupingByGenusAndRangeRestriction", **x} for r, x in ROOTS.items()}}
    d[NEUTRAL].pop("differentiae", None)
    for c, x in before.items():
        if c in ROOTS or metaclass_of(x) == "MolecularComponentGroupingClass":
            continue
        if c in scopes and scopes[c]["scope"] == "SALT" and x.get("genus") == ORGANIC:
            x = d[c] = {**x, "genus": SALT}  # organic molecular entity need not take in salts
        root = root_for(scopes[c]) if c in scopes else WITH_PERMANENT if x.get("genus") == NEUTRAL else None
        if root in PREDICATE:
            if x.get("genus") in (ORGANIC, NEUTRAL, WITH_PERMANENT):
                x = {**x, "genus": root}
                if "differentiae" in x:  # the genus says it already
                    x["differentiae"] = [y for y in x["differentiae"] if (y.get("on_property"), y.get("min_value"), y.get("max_value")) not in OLD_CONSTRAINTS]
            d[c] = replace_constraints(x, root)
    wrapped = {c for c in scopes if helper_id(d[c]["name"], "SingleMolecule") in d}
    single = {c: {**x, **({} if x["scope"] == "SALT" else dict.fromkeys(KINDS, "EXCLUDED"))} for c, x in scopes.items()}
    d = settle(ws, d, single, [c for c in scopes if c not in wrapped])  # first the single molecules
    stale: set[str] = set()
    for c in scopes:
        taken = [s for s in KINDS if scopes[c][s] == "INCLUDED" and scopes[c]["scope"] != "SALT"]
        core = helper_id(d[c]["name"], "SingleMolecule")
        if c in wrapped:  # start again from the single molecules, in case the record changed
            stale |= {core, *d[c]["union_of_classes"]}
            d[c] = {**{k: d[c][k] for k in ("name", "subtype_of", "classification_examples") if k in d[c]},
                    **{k: v for k, v in d[core].items() if k not in ("name", "classification_examples")}, "id": c}
        if taken:
            new = with_components(c, d[c], taken)
            d |= {k: {**v, **({"classification_examples": d[k]["classification_examples"]} if k in d and "classification_examples" in d[k] else {})} for k, v in new.items()}
            stale -= set(new)
    d = settle(ws, d, scopes, list(scopes))  # then the classes built on one that now takes in salts
    changed = {c: x for c, x in d.items() if x != before.get(c)}
    targets = [t["class_id"] for t in ws.bench.targets]
    scope = loop.affected(set(changed), d, targets, True)
    predicted = ws.bench.predict(d, scope)
    out = {**changed, **{c: ws.refresh_examples(c, d[c], d, predicted[c]) for c in scope}}
    for c in changed:
        if c not in scope and metaclass_of(d[c]) != "MolecularComponentGroupingClass" and "classification_examples" not in d[c]:
            owner = next((x for x in scope if c in ev.closure(x, d)), "CHEBI:17087")
            out[c] = loop.helper_examples(ws, c, owner, d)
    registry = GroupingRegistry(d.values())
    for c, x in d.items():  # a helper class whose own examples no longer hold gets new ones
        if c not in scopes and c not in stale and any(registry.is_member(c, e["smiles_string"]) != e["expected_member"] for e in x.get("classification_examples", [])):
            owner = next(t for t in targets if t in d and c in ev.closure(t, d))
            out[c] = loop.helper_examples(ws, c, owner, d)
    ws.bench.close()
    out = {c: x for c, x in out.items() if x != before.get(c)}
    loop.write(ws, out)
    for path in (p for k, p in loop.files_by_id(ws.bench.definitions_dir).items() if k in stale):
        path.unlink()
    print(f"{len(changed)} definitions changed, {len(out) - len(changed)} more have refreshed examples")


if __name__ == "__main__":
    typer.run(main)
