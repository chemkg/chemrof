# Metaclasses

Most ChEMROF classes are **metaclasses**: their instances are themselves
classes in a chemical ontology. "carbon-14" is an instance of `Isotope`;
"long-chain fatty acid" is an instance of `GroupingByGenusAndRangeRestriction`.
When ChEMROF data are compiled to OWL, each instance becomes an OWL class. The
schema marks this with the `OwlClass` mixin ("instances of this class mixin are
OWL Classes"), which both `ChemicalEntity` and `GroupingClass` carry. The
reasons for this design are in [Classes and metaclasses](motivation.md).

This page lists the main metaclasses and what their instances become in OWL.
Every class and slot is documented in the generated [schema reference](index.md).

## The two branches

| branch | an instance is | identified by |
|---|---|---|
| [`ChemicalEntity`](ChemicalEntity.md) | one specific chemical entity: something you can write a formula or an InChI for | ChEBI ID, or an InChIKey-based IRI ([Identifier policy](identifiers.md)) |
| [`GroupingClass`](GroupingClass.md) | a generalisation over chemical entities (or reactions), defined by a rule rather than a structure | ChEBI ID, or a `chemrof:` ID, plus a content-based definition hash |

## Chemical entities

| metaclass | example instance | OWL rendering |
|---|---|---|
| [`ChemicalElement`](ChemicalElement.md) | carbon | `SubClassOf(<id> chemrof:ChemicalElement)` |
| [`Isotope`](Isotope.md) | carbon-14 | `SubClassOf` its metaclass |
| [`MonoatomicIon`](MonoatomicIon.md) | copper(2+) | `SubClassOf` its metaclass, and `EquivalentClasses`: a `MonoatomicIon` with that element and charge |
| [`FullySpecifiedAtom`](FullySpecifiedAtom.md) | helium-4(2+) | `SubClassOf` its metaclass |
| [`Molecule`](Molecule.md), [`SmallMolecule`](SmallMolecule.md) | ethanol | `SubClassOf` its metaclass |
| [`MolecularAnion`](MolecularAnion.md), [`MolecularCation`](MolecularCation.md) | citrate(3−) | `SubClassOf` its metaclass |
| [`Enantiomer`](Enantiomer.md) | L-serine | `EquivalentClasses`: an `Enantiomer` that is the enantiomer form of a given stereo-agnostic molecule, with a given absolute configuration; else `SubClassOf` |
| [`RacemicMixture`](RacemicMixture.md) | rac-thalidomide | `EquivalentClasses` on its left and right enantiomers |
| [`ChemicalSalt`](ChemicalSalt.md) | sodium chloride | `SubClassOf` its metaclass; its ions are separate entities linked by `has_cationic_component` and `has_anionic_component` |

The default rendering, from the `owl.template` annotation on `ChemicalEntity`,
is `SubClassOf(<id> chemrof:<Metaclass>)`, where the metaclass is the entity's
most specific type (`AtomCation`, `SmallMolecule`, ...). `MonoatomicIon`,
`Enantiomer` and `RacemicMixture` have templates of their own that add
equivalence axioms, so a reasoner can classify, for example, every ion by its
element and charge:

```text
EquivalentClasses(<.../JPVYNHNXODAKFH-UHFFFAOYSA-N> ObjectIntersectionOf(chemrof:MonoatomicIon
    ObjectSomeValuesFrom(chemrof:has_element chemrof:Cu)
    DataHasValue(chemrof:elemental_charge "2"^^xsd:integer)))
```

This is the output of `chemrof convert "[Cu+2]" --format owl`, shortened.

## Grouping classes

| metaclass | groups | example instance |
|---|---|---|
| [`AtomGroupingClass`](AtomGroupingClass.md) | atoms | metal atom |
| [`MolecularComponentGroupingClass`](MolecularComponentGroupingClass.md) | parts of molecules (groups) | carboxy group |
| [`MoleculeGroupingClass`](MoleculeGroupingClass.md) | molecules | fatty acid |
| [`ReactionGroupingClass`](ReactionGroupingClass.md) | reactions | dehalogenation |

The subclasses of `MoleculeGroupingClass` that can be evaluated on a structure
and rendered to OWL, such as `GroupingBySmarts` and `AcidAnionGroupingClass`,
are documented in [Grouping metaclasses](grouping-definitions.md).

## Other metaclasses

[`ChemicalRole`](ChemicalRole.md) (mapped to ChEBI's *role*, CHEBI:50906)
holds roles such as *hormone* or *antimicrobial agent*. Roles are kept out of
grouping definitions and attached to entities with the `has_role` slot.

## Generating OWL

`chemrof convert --format owl` and `chemrof saturate -f owl` render instances
with these templates through [linkml-owl](https://linkml.io/linkml-owl). See
[Ontology generation](ontology.md).
