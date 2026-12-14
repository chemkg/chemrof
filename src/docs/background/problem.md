# The problem

[ChEBI](https://www.ebi.ac.uk/chebi/) ([Hastings et al. 2016](references.md#hastings2016-chebi))
is the reference vocabulary for small molecules of biological interest. GO,
Rhea, UniProt, Reactome and many model organism databases refer to its
identifiers, and ChEMROF uses ChEBI IDs wherever a ChEBI entry exists (see the
[identifier policy](../identifiers.md)).

ChEBI has two layers. The first is a set of entries for specific chemical
entities, each with a structure. The second is a classification layer: grouping
classes such as *fatty acid* or *carboxylic acid anion*, and the is_a links that
place specific entities under them. The first layer is easy to use
computationally. A structure can be parsed, compared and converted. The second
layer is harder, for three reasons that recur throughout ChEMROF's design and
that were the subject of two talks to the ChEBI community
([Mungall 2024a](references.md#mungall2024-simplifying),
[Mungall 2024b](references.md#mungall2024-workshop); see [Talks](talks.md)).

## 1. Protonation states

An acid and its conjugate base are different molecules, and ChEBI keeps them
as different entries. Citric acid
([CHEBI:30769](http://purl.obolibrary.org/obo/CHEBI_30769)) and citrate(3−)
([CHEBI:16947](http://purl.obolibrary.org/obo/CHEBI_16947)) are separate entries,
and so are glycine ([CHEBI:15428](http://purl.obolibrary.org/obo/CHEBI_15428)) and
glycine zwitterion ([CHEBI:57305](http://purl.obolibrary.org/obo/CHEBI_57305)).
They are linked by *is conjugate base of*, *is conjugate acid of* and
*is tautomer of* relationships.

Which entry a resource uses depends on a convention. Rhea, and through Rhea the
GO and UniProt annotations of enzymes and transporters, writes each reaction
participant as its major microspecies at pH 7.3
([Bansal et al. 2022](references.md#bansal2022-rhea)). In that convention
citrate(3−) is the substrate of citrate synthase, not citric acid. Other
resources use the neutral form. A query for "everything annotated to citric
acid" therefore misses most enzyme annotations unless it also follows the
conjugate acid/base links, and a query that does follow them has to decide how
far to go. [Protonation and Rhea](protonation-rhea.md) explains why Rhea chose
this convention and why it is a good one for reactions.

The duplication extends to the classification layer. For many grouping classes
there is a parallel class for the charged forms: *fatty acid*
([CHEBI:35366](http://purl.obolibrary.org/obo/CHEBI_35366)) and *fatty acid anion*
([CHEBI:28868](http://purl.obolibrary.org/obo/CHEBI_28868)), *amino acid*
([CHEBI:33709](http://purl.obolibrary.org/obo/CHEBI_33709)) and *amino-acid
zwitterion* ([CHEBI:35238](http://purl.obolibrary.org/obo/CHEBI_35238)). The
charged hierarchy has to be kept in step with the neutral one by hand, and each
new specific entity has to be placed in both.

**What ChEMROF does.** A charged grouping class is defined from its neutral
counterpart rather than curated separately. *fatty acid anion* is an
[`AcidAnionGroupingClass`](../grouping-definitions.md) whose only logical slot is
`conjugate_base_of: CHEBI:35366`. The evaluator neutralises a molecule, tests
the neutral parent against *fatty acid*, and compares net charges:

```pycon
>>> from pathlib import Path
>>> from chemrof.grouping.evaluate import GroupingRegistry
>>> registry = GroupingRegistry.from_directory(Path("src/data/examples/valid"))
>>> palmitic_acid, palmitate = "CCCCCCCCCCCCCCCC(=O)O", "CCCCCCCCCCCCCCCC(=O)[O-]"
>>> registry.is_member("CHEBI:35366", palmitic_acid), registry.is_member("CHEBI:28868", palmitic_acid)
(True, False)
>>> registry.is_member("CHEBI:35366", palmitate), registry.is_member("CHEBI:28868", palmitate)
(False, True)

```

Only the neutral definition carries chemistry. The pH 7.3 forms of specific
molecules are generated, not curated, by `chemrof saturate` (see
[Generate pH 7.3 forms](../how-to/protonation.md)), and each one is linked to its
neutral parent with `has_major_microspecies_at_pH7_3`.

## 2. Classes that mix structure and role

ChEBI has a separate role ontology (under
[CHEBI:50906](http://purl.obolibrary.org/obo/CHEBI_50906), *role*), and most
structural classes are defined by structure alone. Some are not. *steroid
hormone* ([CHEBI:26764](http://purl.obolibrary.org/obo/CHEBI_26764)) is defined
as "any steroid that acts as hormone" and sits under *steroid* in the structural
hierarchy. Whether a molecule belongs to it depends on what the molecule does in
an organism, which cannot be read off the structure. A structure-based
classifier, or a reasoner working from structural definitions, cannot decide
membership in such a class. A user who wants only the structural hierarchy has
to find and remove these classes first.

**What ChEMROF does.** A grouping definition may only use structural
properties: a SMARTS pattern, counts of groups, chain length, charge, or
combinations of other groupings (see [Grouping metaclasses](../grouping-definitions.md)).
Roles are a separate class in the schema (`ChemicalRole`, mapped to
CHEBI:50906) and a separate slot (`has_role`). A class like *steroid hormone* is
then the intersection of a structural grouping and a role. It can be expressed,
but its membership is no longer something a structure alone decides, and the
schema keeps that visible.

## 3. Mixed provenance

ChEBI's hierarchy was built over two decades by many curators and submitters.
Entries carry a star rating for how they were curated, but individual is_a
links carry no record of why they exist. A link may follow from the parent's
definition, it may reflect a curator's judgement about a borderline case, or it
may record a convention (for example, which tautomer or charge state stands for
a family). Some facts used alongside ChEBI are computed outside it: Rhea's
mapping from each ChEBI entry to its pH 7.3 form is computed with ChemAxon's
pKa software ([Rhea help](https://www.rhea-db.org/help/chebi-in-rhea)).

A user cannot tell which links are entailed by structure and which are
judgements, so cannot tell which ones to re-derive for a new molecule, and
errors are hard to separate from conventions. ChEMROF's grouping definitions,
tested on 754 classification examples taken from ChEBI, disagree with ChEBI's
hierarchy on 212 of them. A hand audit of 127 such disagreements found faults on
both sides: 61% were links missing or misplaced in ChEBI, 20% were errors in
the new definitions, and 19% came down to conventions that ChEBI applies
differently in different classes, such as whether a phenolic OH counts as a
hydroxy group (see `chebi-scratch/groupings/README.md`).

**What ChEMROF does.** Each grouping class has an executable definition and a
set of classification examples, so a link that follows from the definition can
be recomputed by anyone. Where the definition and ChEBI disagree, the example
says so (`known_definition_disagreement: true`) instead of being dropped.
Disagreements that look like errors in ChEBI or another resource go into the
[upstream findings registry](../upstream-findings.md), with a confidence level,
the evidence, the detector that raised them, and KGCL change requests for the
ChEBI curators. Nothing is reported upstream automatically.

## What ChEMROF is not

ChEMROF does not replace ChEBI. It reuses ChEBI's identifiers, labels and
structures, and its grouping definitions are attempts to state precisely what
ChEBI's classes already mean. The aim is a layer that can be computed, tested
and audited, and whose findings flow back to ChEBI.
