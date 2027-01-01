"""Closed demo evaluator. Only fixed local functions can generate positive facts."""

import argparse
import json
from pathlib import Path
import tempfile

from rdkit import Chem, rdBase

from verify import verify

HERE = Path(__file__).resolve().parent
PATTERN = "[#7]1~[#6]~[#7]~[#6]2~[#6]~1~[#7]~[#6]~[#7]~[#6]~2"
# Name, SMILES, independent free-base annotation, expected skeleton, expected procedure.
PANEL = [
    ("adenine", "Nc1ncnc2[nH]cnc12", True, True, True),
    ("guanine", "Nc1nc2[nH]cnc2c(=O)[nH]1", True, True, True),
    ("cytosine", "Nc1cc[nH]c(=O)n1", True, False, False),
    ("adenosine", "Nc1ncnc2c1ncn2C1OC(CO)C(O)C1O", False, True, True),
    ("AMP", "Nc1ncnc2c1ncn2C1OC(COP(=O)(O)O)C(O)C1O", False, True, True),
]


def purine_skeleton(mol):
    return mol.HasSubstructMatch(Chem.MolFromSmarts(PATTERN), useChirality=True)


def neutral_five_n(mol):
    return Chem.GetFormalCharge(mol) == 0 and sum(a.GetAtomicNum() == 7 for a in mol.GetAtoms()) == 5


def evaluate(smiles):
    mol = Chem.MolFromSmiles(smiles) if smiles else None
    if mol is None or len(Chem.GetMolFrags(mol)) != 1:
        return None, None
    return purine_skeleton(mol), neutral_five_n(mol)


def cases(with_facts):
    premises, yes, no = [], [], []
    for name, smiles, base, skeleton, procedure in PANEL:
        matched, passed = evaluate(smiles)
        if (matched, passed) != (skeleton, procedure):
            raise AssertionError(f"Unexpected recognition result for {name}")
        premises.append(f"ClassAssertion(:Molecule :{name})")
        if base:
            premises.append(f"ClassAssertion(:Nucleobase :{name})")
        if with_facts and matched:
            premises.append(f"ObjectPropertyAssertion(c:matchesStructuralPattern :{name} :purineSkeleton-v1)")
        if with_facts and passed:
            premises.append(f"ObjectPropertyAssertion(c:matchesStructuralPattern :{name} :neutralFiveN-v1)")
        for target, expected in [("PurineContainingCompound", skeleton),
                                 ("PurineNucleobase", skeleton and base),
                                 ("NeutralFiveNBase", procedure and base),
                                 ("Unresolved", False)]:
            queries = yes if with_facts and expected else no
            queries.append(f"ClassAssertion(:{target} :{name})")
    premises.append("ClassAssertion(:Nucleobase :unknown)")
    no.append("ClassAssertion(:NeutralFiveNBase :unknown)")
    no.append("ClassAssertion(ObjectComplementOf(:NeutralFiveNBase) :unknown)")
    yes.append("SubClassOf(:Unresolved ObjectHasValue(c:matchesStructuralPattern :neutralFiveN-v1))")
    no.append("ClassAssertion(ObjectComplementOf(ObjectHasValue(c:matchesStructuralPattern :purineSkeleton-v1)) :cytosine)")
    no.append("ClassAssertion(ObjectComplementOf(:PurineNucleobase) :adenine)")
    yes.append("ClassAssertion(c:Pattern :purineSkeleton-v1)")
    no.append("ClassAssertion(c:Pattern :adenine)")
    no.append("ClassAssertion(:Molecule :purineSkeleton-v1)")
    return "\n".join(["Prefix(:=<urn:demo:>)", "Prefix(c:=<https://w3id.org/chemrof/>)", "[premises]", *premises,
                      "[entailed]", *yes, "[not entailed]", *no])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--classpath", help="optional OWLAPI + HermiT classpath")
    args = parser.parse_args()
    request = json.loads((HERE / "predicates.json").read_text())
    if not all(p["evaluator_version"] == "demo 1 / RDKit " + rdBase.rdkitVersion
               for p in request["predicates"].values()):
        raise ValueError("Install the RDKit version specified in predicates.json")
    assert request["predicates"]["purineSkeleton@1"]["smarts_string"] == PATTERN
    # Distinguish the tests independently, including charge and disconnected inputs.
    assert evaluate("c1ncnc2[nH]cnc12") == (True, False)
    assert evaluate("NCCNCCNCCNCCN") == (False, True)
    assert evaluate("[NH3+]CCNCCNCCNCCN") == (False, False)
    assert evaluate(None) == evaluate("C.C") == (None, None)
    with tempfile.TemporaryDirectory() as tmp:
        for enabled in (False, True):
            path = Path(tmp) / ("with.txt" if enabled else "without.txt")
            path.write_text(cases(enabled))
            verify(request, path, args.classpath)
            # The Java verifier has checked every expected answer against HermiT.
            positive = path.read_text().split("[entailed]")[1].split("[not entailed]")[0]
            print(json.dumps({"external_facts": enabled,
                              "memberships_entailed": positive.count("ClassAssertion(:"),
                              "memberships_expected": sum(s + b*s + b*p for _, _, b, s, p in PANEL)}),
                  flush=True)


if __name__ == "__main__":
    main()
