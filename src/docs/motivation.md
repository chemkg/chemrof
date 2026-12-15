# Classes and metaclasses

ChEMROF began with a modelling question: what kind of thing is "carbon-14"?

In an OWL ontology such as ChEBI, carbon-14 is a **class**. Its instances are
individual carbon-14 atoms, and it is a subclass of *carbon atom*. That is the
right reading for many purposes: a statement about carbon-14 is a statement
about every carbon-14 atom.

In chemical nomenclature and in most chemical databases, carbon-14 is an
**item**: one row in a table of isotopes, with a mass number, a half-life and a
name. IUPAC defines a chemical *species* as an ensemble of chemically identical
molecular entities; species are what get names, formulas and InChIs. A
chemical database is a collection of species, each a record with attributes.

Both readings are useful, and the trouble comes from mixing them. Facts about
the species as an item ("has mass number 14", "is the conjugate base of",
"is represented by this InChI") are awkward to state as OWL axioms about a
class of atoms. Facts about the class ("every carbon-14 atom is a carbon atom")
are awkward to state about a database row.

## ChEMROF's answer: a schema of metaclasses

ChEMROF keeps the two readings at different levels.

- The ChEMROF **schema**, written in [LinkML](https://linkml.io/linkml), has
  classes such as `Isotope`, `MonoatomicIon`, `Enantiomer` and
  `GroupingBySmarts`.
- Carbon-14, copper(2+), L-serine and "long-chain fatty acid" are **instances**
  of those schema classes. As instances they are records with typed slots
  (`neutron_number`, `elemental_charge`, `enantiomer_form_of`,
  `min_value`) and can be validated against the schema like any other data.
- Each instance can be **compiled** to an OWL class with logical axioms. The
  schema classes are therefore metaclasses: classes whose instances are
  themselves classes in the generated ontology.

The [Metaclasses](metaclasses.md) reference lists them and the OWL each one
produces. [Ontology generation](ontology.md) describes the compilation.

Treating species as records has practical consequences. A new molecule can be
added as data, from a SMILES string, without anyone writing axioms by hand.
Identifiers can be computed from the structure (see [Identifier policy](identifiers.md)).
The same record can be serialised as YAML, JSON, RDF or a SQL row. And because
the schema is closed-world, it can say things OWL finds hard to say, such as
that a racemic mixture has exactly one left and one right enantiomer.

## Groupings are data too

The same move applies to grouping classes. In ChEBI, *long-chain fatty acid*
is an OWL class whose meaning lives in a text definition and a set of is_a
links. In ChEMROF it is an instance of `GroupingByGenusAndRangeRestriction`
with a genus, a property and a range. That record can be evaluated on a
structure, compiled to an OWL equivalence axiom, hashed to give a stable
content-based identifier, and compared with other definitions. The
[Grouping metaclasses](grouping-definitions.md) page has the details, and
[C3P](background/c3p.md) describes where the idea came from.

## A worked example: racemates

Enantiomers are mirror-image stereoisomers. A racemic mixture contains equal
amounts of the two. In the schema:

```yaml
RacemicMixture:
  is_a: PreciseChemicalMixture
  slot_usage:
    has_left_enantiomer:
      required: true
      range: Enantiomer
    has_right_enantiomer:
      required: true
      range: Enantiomer
```

rac-thalidomide is then a record whose two required slots point to
(S)-thalidomide and (R)-thalidomide. Compiled to OWL, the record becomes a class
defined as a `RacemicMixture` with those two enantiomers. The schema class
`Enantiomer` has no sensible reading as an OWL class of molecules (every chiral
molecule is an enantiomer of something), but it is a perfectly good metaclass:
the class of enantiomer *species*.

## History

The idea was first set out in slides, embedded below, and in the discussion of
how to represent atoms and simple molecules for the Environment Ontology
([EnvironmentOntology/envo#989](https://github.com/EnvironmentOntology/envo/issues/989)).
Later talks on the ChEBI classification layer, with DOIs, are on the
[Talks](background/talks.md) page.

<iframe src="https://docs.google.com/presentation/d/e/2PACX-1vTRo4FJ6iXpeBkj2u8ohAuwDZ0C8ntk7dk427GbLTG1gF2hzdeeyrlphx0CJ9LBHOppkoCp0cgfSNLo/embed?start=false&loop=false&delayms=3000" frameborder="0" width="960" height="569" allowfullscreen="true" mozallowfullscreen="true" webkitallowfullscreen="true"></iframe>
