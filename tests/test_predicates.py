"""The shared predicate library, and how grouping definitions use it."""

import pytest
from rdkit import Chem

from chemrof.grouping.evaluate import GroupingRegistry
from chemrof.grouping.predicates import PREDICATES, AllOf, AnyOf, Count, FreeCode, Has, Not
from chemrof.grouping.properties import PROPERTIES, compute_property


@pytest.fixture
def macrocycle():
    PREDICATES["test_has_macrocycle"] = Has("[r12]")
    yield "chemrof:test_has_macrocycle"
    del PREDICATES["test_has_macrocycle"]


def test_a_differentia_can_name_a_predicate(macrocycle):
    registry = GroupingRegistry([
        {"id": "x:ketone", "type": "GroupingBySmarts", "genus": "CHEBI:23367", "smarts_string": "[#6]C(=O)[#6]"},
        {"id": "x:macrocyclic_ketone", "type": "GroupingByGenusAndPropertyValue", "genus": "x:ketone",
         "on_property": macrocycle, "value": "true"},
    ])
    assert registry.is_member("x:macrocyclic_ketone", "O=C1CCCCCCCCCCC1")
    assert not registry.is_member("x:macrocyclic_ketone", "O=C1CCCCC1")
    assert not registry.is_member("x:macrocyclic_ketone", "C1CCCCCCCCCCC1")  # the genus still applies


def test_the_prefix_is_not_fixed(macrocycle):
    assert compute_property("other:test_has_macrocycle", Chem.MolFromSmiles("C1CCCCCCCCCCC1")) is True


@pytest.mark.parametrize("smiles,has_both,has_either,no_oxygen", [
    ("NCCO", True, True, False), ("NCC", False, True, True), ("CCC", False, False, True)])
def test_combinators(smiles, has_both, has_either, no_oxygen):
    mol = Chem.MolFromSmiles(smiles)
    n, o = Has("[#7]"), Has("[#8]")
    assert (AllOf(n, o)(mol), AnyOf(n, o)(mol), Not(o)(mol)) == (has_both, has_either, no_oxygen)


def test_free_code_makes_a_composition_tier_3():
    free = FreeCode(lambda mol: mol.GetNumAtoms(), "example")
    assert AllOf(Count("O"), Not(Has("N"))).tier == 2
    assert Not(AllOf(Has("O"), free)).tier == 3


def test_library_names_do_not_shadow_chemrof_slots():
    assert not {p.split(":", 1)[1] for p in PROPERTIES} & set(PREDICATES)
