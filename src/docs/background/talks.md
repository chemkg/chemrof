# Talks

Two talks set out the case for a simpler, computable classification layer over
ChEBI. ChEMROF's grouping definitions, its charge-agnostic acid/base metaclasses
and its generated pH 7.3 forms implement much of what they propose. Both decks
are on Zenodo as PDF and PowerPoint, and both records list one creator,
Christopher Mungall (checked against the Zenodo API). Full citations are on the
[References](references.md) page.

## Simplifying CHEBI (2024)

Mungall, C. J. *Simplifying CHEBI*. Zenodo, published 2024-08-07.
[doi:10.5281/zenodo.14298313](https://doi.org/10.5281/zenodo.14298313)

The first part of a series on ChEBI's classification layer, focused on
protonation states. The talk starts from what an ontology is for: grouping
things at a level of abstraction people want to annotate to. It then asks what
an anatomy ontology would look like if it treated digits the way ChEBI treats
charge states, with no class for "finger" and a convention of annotating to one
specific digit as a proxy. The argument is that the cost of this falls on users,
who must choose between charge-state entries, and on curators, who must keep
parallel hierarchies consistent.

## The need for a simpler collaboratively maintained CHEBI hierarchy (2024)

Mungall, C. J. *The need for a simpler collaboratively maintained CHEBI
hierarchy*. Slides from the ChEBI workshop, 2024-11-19. Zenodo.
[doi:10.5281/zenodo.14298221](https://doi.org/10.5281/zenodo.14298221)

The workshop talk. It begins with why projects such as GO use ChEBI rather than
PubChem or ChEMBL: ChEBI's classification hierarchy answers questions like "find
all genes that produce terpenoids". It then shows, with L-lysine and
L-glutamate, how the charge-state entries (acid, zwitterion, cations, anions,
the pH 7.3 form) multiply, how the pH 7.3 forms fail to share a meaningful
common ancestor under is_a alone, and lists open ChEBI tracker issues about
inconsistent charge states and classification across protonation branches.

It describes a prototype, [chemessence](https://github.com/cmungall/chemessence),
that clusters an acid with its conjugate forms, collapses each cluster to one
identifier and rewires the is_a edges, and reports that the result changes the
classification of a substantial fraction of metabolites in a metabolomics
evaluation. It compares ChEBI with ClassyFire/ChemOnt, KEGG BRITE and MetaCyc,
which do not split classes by charge state. The talk ends by proposing that the
structure database stay with the ChEBI team while the grouping classes are
maintained openly in GitHub, like other OBO ontologies, with automated
classification.

## How the talks map to ChEMROF

ChEMROF takes a different route from chemessence. It keeps every ChEBI
identifier and defines charged grouping classes from neutral ones, so nothing
has to be collapsed or rewired.

| point made in the talks | where it is in ChEMROF |
|---|---|
| keep one hierarchy of neutral forms and derive the charged forms | `AcidAnionGroupingClass`, `BaseCationGroupingClass`, `ZwitterionGroupingClass` ([Grouping metaclasses](../grouping-definitions.md)) |
| compute pH 7.3 forms rather than curate them | the `protonation` generator of `chemrof saturate` ([Generate pH 7.3 forms](../how-to/protonation.md)) |
| automated classification from structure | grouping definitions with classification examples ([Add a grouping definition](../how-to/add-grouping-definition.md)); C3P ([C3P](c3p.md)) |
| report problems to ChEBI in a form curators can act on | the [upstream findings registry](../upstream-findings.md) and its KGCL change requests |

The [Classes and metaclasses](../motivation.md) page covers an older argument,
from the start of the project, about treating chemical species as instances of
metaclasses.
