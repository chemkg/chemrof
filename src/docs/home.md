# ChEMROF: Chemical Entities, Materials and Reactions Ontological Framework

GitHub: [chemkg/chemrof](https://github.com/chemkg/chemrof)

ChEMROF is a [LinkML](https://linkml.io/linkml) data model for chemical
entities and the classes that group them, with tools built on it:

- a converter from SMILES or InChI to ChEMROF entities, with enrichers that add
  names and classifications from other sources;
- a saturator that builds the ChEBI-like family of a molecule (stereoisomers,
  racemates, salts, pH 7.3 forms) and links its members;
- declarative definitions of ChEBI grouping classes, which can be evaluated on
  a structure and compiled to OWL;
- a registry of errors found in upstream resources, with KGCL change requests.

ChEMROF reuses ChEBI identifiers and aims to make ChEBI's classification layer
easier to compute with. [The problem](background/problem.md) explains why that
layer is hard to use and what ChEMROF does about each difficulty.

## Where to start

| if you want to | read |
|---|---|
| install ChEMROF and try it | [Getting started](getting-started.md) |
| do a specific task | the how-to guides, starting with [Classify a structure](how-to/classify-a-structure.md) |
| look up a command, class or policy | [CLI](cli.md), [Schema](index.md), [Metaclasses](metaclasses.md), [Identifier policy](identifiers.md) |
| understand the design | [Classes and metaclasses](motivation.md) |
| know why the project exists and how it relates to other work | [The problem](background/problem.md), [Talks](background/talks.md), [C3P](background/c3p.md), [Related formalisation work](background/formalisation.md) |

## Core data model

Some example classes and their instances:

 - [Atoms](https://w3id.org/chemrof/Atom):
    - [Elements](https://w3id.org/chemrof/ChemicalElement): nickel atom, carbon atom, ...
    - [Monoatomic Ions](https://w3id.org/chemrof/MonoatomicIon): copper(2+), ...
    - [Isotopes](https://w3id.org/chemrof/Isotope): carbon-14, carbon-12, ...
    - [Fully Specified Atoms](https://w3id.org/chemrof/FullySpecifiedAtom): Helium-4(2+), ...
 - [Molecules](https://w3id.org/chemrof/Molecule):
    - [Enantiomers](https://w3id.org/chemrof/Enantiomer): L-serine
    - [Racemic Mixtures](https://w3id.org/chemrof/RacemicMixture): thalidomide, ...

In a chemical ontology like ChEBI, concepts such as "nickel atom" are
classes. In ChEMROF they are instances of schema classes, and can be compiled
to OWL classes.

## Schema

The schema and overall framework uses [LinkML](https://linkml.io/linkml)

 * Browse the schema: [Schema reference](index.md)
 * YAML source: [src/chemrof/schema/chemrof.yaml](https://github.com/chemkg/chemrof/blob/main/src/chemrof/schema/chemrof.yaml)

### Schema Organization

The main division is between:

 * [ChemicalEntity](ChemicalEntity.md) - essentially things you can write a formula/inchi for, and
 * [GroupingClass](GroupingClass.md) - generalizations/sets of chemical entities

Both are metaclasses: their instances become OWL classes when the data are
compiled to an ontology. [Classes and metaclasses](motivation.md) explains why
this is useful, and [Metaclasses](metaclasses.md) lists what each one compiles to.

### Example

Enantiomers are mirror-image stereoisomers.

![img](https://upload.wikimedia.org/wikipedia/commons/thumb/0/08/Thalidomide_enantiomers.svg/400px-Thalidomide_enantiomers.svg.png)

The [Enantiomer class](Enantiomer.md) represents a chemical entity that has a form (e.g L/D) specified.

[Racemic mixtures](RacemicMixture.md) are compounds with equal amounts of left- and right-handed enantiomers.

The example data below use the InChI-based IRIs described in
[URI encoding](uris.md). New data use ChEBI IDs or InChIKey IRIs instead (see
[Identifier policy](identifiers.md)).

=== "Schema"

    ```yaml
    RacemicMixture:
      title: racemic mixture
      aliases:
        - racemate
        - racemic mixture of enantiomers
      is_a: PreciseChemicalMixture
      description: >-
        a chemical compound that has equal amounts of left- and right-handed
        enantiomers of a chiral molecule. An example is Thalidomide
      slot_usage:
        has_left_enantiomer:
          required: true
          range: Enantiomer
        has_right_enantiomer:
          required: true
          range: Enantiomer
        chirality_agnostic_form:
          recommended: true
          required: false
          range: Molecule
      defining_slots:
        - has_left_enantiomer
        - has_right_enantiomer
      exact_mappings:
        - CHEBI:60911
        - NCIT:C103198
        - wdeschema:E47
        - wd:Q467717
        - goldbook:R05025
      see_also:
        - https://github.com/ebi-chebi/ChEBI/issues/3245
    ```

=== "Example Data (Turtle)"

    ```turtle
    ChemicalEntity:InChI%3D1S%2FC13H10N2O4%2Fc16-10-6-5-9%2811%2817%2914-10%2915-12%2818%297-3-1-2-4-8%287%2913%2815%2919%2Fh1-4%2C9H%2C5-6H2%2C%28H%2C14%2C16%2C17%29%2Fs3
            a chem:RacemicMixture ;
            rdfs:label "thalidomide" ;
            chem:chebi_iri obo:CHEBI_9513 ;
            chem:chirality_agnostic_form ChemicalEntity:InChI%3D1S%2FC13H10N2O4%2Fc16-10-6-5-9%2811%2817%2914-10%2915-12%2818%297-3-1-2-4-8%287%2913%2815%2919%2Fh1-4%2C9H%2C5-6H2%2C%28H%2C14%2C16%2C17%29 ;
            chem:has_left_enantiomer ChemicalEntity:InChI%3D1S%2FC13H10N2O4%2Fc16-10-6-5-9%2811%2817%2914-10%2915-12%2818%297-3-1-2-4-8%287%2913%2815%2919%2Fh1-4%2C9H%2C5-6H2%2C%28H%2C14%2C16%2C17%29%2Ft9-%2Fm0%2Fs1 ;
            chem:has_right_enantiomer ChemicalEntity:InChI%3D1S%2FC13H10N2O4%2Fc16-10-6-5-9%2811%2817%2914-10%2915-12%2818%297-3-1-2-4-8%287%2913%2815%2919%2Fh1-4%2C9H%2C5-6H2%2C%28H%2C14%2C16%2C17%29%2Ft9-%2Fm1%2Fs1 .
    ```

=== "Example Data (YAML)"

    ```yaml
      id: "ChemicalEntity:InChI%3D1S%2FC13H10N2O4%2Fc16-10-6-5-9%2811%2817%2914-10%2915-12%2818%297-3-1-2-4-8%287%2913%2815%2919%2Fh1-4%2C9H%2C5-6H2%2C%28H%2C14%2C16%2C17%29%2Fs3"
      type: "RacemicMixture"
      label: "thalidomide"
      chebi_iri: "CHEBI:9513"
      chirality_agnostic_form: "ChemicalEntity:InChI%3D1S%2FC13H10N2O4%2Fc16-10-6-5-9%2811%2817%2914-10%2915-12%2818%297-3-1-2-4-8%287%2913%2815%2919%2Fh1-4%2C9H%2C5-6H2%2C%28H%2C14%2C16%2C17%29"
      has_left_enantiomer: "ChemicalEntity:InChI%3D1S%2FC13H10N2O4%2Fc16-10-6-5-9%2811%2817%2914-10%2915-12%2818%297-3-1-2-4-8%287%2913%2815%2919%2Fh1-4%2C9H%2C5-6H2%2C%28H%2C14%2C16%2C17%29%2Ft9-%2Fm0%2Fs1"
      has_right_enantiomer: "ChemicalEntity:InChI%3D1S%2FC13H10N2O4%2Fc16-10-6-5-9%2811%2817%2914-10%2915-12%2818%297-3-1-2-4-8%287%2913%2815%2919%2Fh1-4%2C9H%2C5-6H2%2C%28H%2C14%2C16%2C17%29%2Ft9-%2Fm1%2Fs1"
    ```

=== "OWL (TBox)"

    ```xml
    <owl:Class rdf:about="https://w3id.org/chemrof/ChemicalEntity/InChI%3D1S%2FC13H10N2O4%2Fc16-10-6-5-9%2811%2817%2914-10%2915-12%2818%297-3-1-2-4-8%287%2913%2815%2919%2Fh1-4%2C9H%2C5-6H2%2C%28H%2C14%2C16%2C17%29%2Fs3">
        <owl:equivalentClass>
            <owl:Class>
                <owl:intersectionOf rdf:parseType="Collection">
                    <rdf:Description rdf:about="https://w3id.org/chemrof/RacemicMixture"/>
                    <owl:Restriction>
                        <owl:onProperty rdf:resource="https://w3id.org/chemrof/chirality_agnostic_form"/>
                        <owl:someValuesFrom rdf:resource="https://w3id.org/chemrof/ChemicalEntity/InChI%3D1S%2FC13H10N2O4%2Fc16-10-6-5-9%2811%2817%2914-10%2915-12%2818%297-3-1-2-4-8%287%2913%2815%2919%2Fh1-4%2C9H%2C5-6H2%2C%28H%2C14%2C16%2C17%29"/>
                    </owl:Restriction>
                </owl:intersectionOf>
            </owl:Class>
        </owl:equivalentClass>
        <owl:equivalentClass>
            <owl:Class>
                <owl:intersectionOf rdf:parseType="Collection">
                    <rdf:Description rdf:about="https://w3id.org/chemrof/RacemicMixture"/>
                    <owl:Restriction>
                        <owl:onProperty rdf:resource="https://w3id.org/chemrof/has_left_enantiomer"/>
                        <owl:someValuesFrom rdf:resource="https://w3id.org/chemrof/ChemicalEntity/InChI%3D1S%2FC13H10N2O4%2Fc16-10-6-5-9%2811%2817%2914-10%2915-12%2818%297-3-1-2-4-8%287%2913%2815%2919%2Fh1-4%2C9H%2C5-6H2%2C%28H%2C14%2C16%2C17%29%2Ft9-%2Fm0%2Fs1"/>
                    </owl:Restriction>
                    <owl:Restriction>
                        <owl:onProperty rdf:resource="https://w3id.org/chemrof/has_right_enantiomer"/>
                        <owl:someValuesFrom rdf:resource="https://w3id.org/chemrof/ChemicalEntity/InChI%3D1S%2FC13H10N2O4%2Fc16-10-6-5-9%2811%2817%2914-10%2915-12%2818%297-3-1-2-4-8%287%2913%2815%2919%2Fh1-4%2C9H%2C5-6H2%2C%28H%2C14%2C16%2C17%29%2Ft9-%2Fm1%2Fs1"/>
                    </owl:Restriction>
                </owl:intersectionOf>
            </owl:Class>
        </owl:equivalentClass>
        <rdfs:subClassOf rdf:resource="https://w3id.org/chemrof/RacemicMixture"/>
        <rdfs:label>thalidomide</rdfs:label>
    </owl:Class>
    ```

Note that a class "Enantiomer" does not really make sense at an OBO level where all chemical entities are classes; it is a metaclass.

## Mappings

 - [SSSOM](https://github.com/chemkg/chemrof/tree/main/src/chemrof/schema/sssom)

Example mappings:

|subject_id|subject_label|predicate_id|object_id|match_type|subject_source|
|---|---|---|---|---|---|
|chemrof:bond_type_enum#covalent|covalent|skos:exactMatch|gc:NormalBond|skos:exactMatch|https://w3id.org/chemrof|
|chemrof:bond_type_enum#aromatic|aromatic|skos:exactMatch|gc:AromaticBond|skos:exactMatch|https://w3id.org/chemrof|
|chemrof:element_metallic_classification#Metallic|Metallic|skos:exactMatch|damlpt:Metallic|skos:exactMatch|https://w3id.org/chemrof|
|chemrof:nanostructure_morphology_enum#nanotube|nanotube|skos:exactMatch|CHEBI:50796|skos:exactMatch|https://w3id.org/chemrof|
|chemrof:periodic_table_block_enum#s-block|s-block|skos:exactMatch|CHEBI:33674|skos:exactMatch|https://w3id.org/chemrof|
|chemrof:Enantiomer|enantiomer|skos:exactMatch|SIO:010777|skos:exactMatch|https://w3id.org/chemrof|


## Derived artefacts

Currently the main derived artefacts of interest are:

 - [JSON Schema](https://github.com/chemkg/chemrof/tree/main/src/chemrof/schema/jsonschema)
 - [ShEx](https://github.com/chemkg/chemrof/tree/main/src/chemrof/schema/shex)
 - [SHACL](https://github.com/chemkg/chemrof/tree/main/src/chemrof/schema/shacl)

With care, you also see:

 - [OWL](https://github.com/chemkg/chemrof/tree/main/src/chemrof/schema/owl) -- note this should be read as a meta-ontology by OBO people
