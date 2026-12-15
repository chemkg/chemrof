# Protonation and Rhea

[Rhea](https://www.rhea-db.org/) ([Bansal et al. 2022](references.md#bansal2022-rhea))
is the expert-curated reaction knowledgebase used to annotate enzymes and
transporters in UniProtKB. It writes every reaction participant as its **major
microspecies at pH 7.3**: the protonation state that predominates at a pH close
to that of the cytosol. ATP appears as ATP(4−)
([CHEBI:30616](http://purl.obolibrary.org/obo/CHEBI_30616)), not as neutral ATP
([CHEBI:15422](http://purl.obolibrary.org/obo/CHEBI_15422)). This page explains
why, what it costs, and how ChEMROF reproduces the convention without proprietary
software.

## Why pH 7.3: balancing reactions

A curated reaction should balance for every element and for charge. If each
participant is drawn at its physiological charge, the reaction balances only
when the protons it releases or takes up are written explicitly as H⁺, and
those protons are a real part of the chemistry: they acidify or alkalinise the
cell.

ATP hydrolysis ([RHEA:13065](https://www.rhea-db.org/rhea/13065)) shows this. At
pH 7.3 ATP is ATP⁴⁻, ADP is ADP³⁻ and phosphate is HPO₄²⁻:

    ATP⁴⁻ + H₂O  →  ADP³⁻ + HPO₄²⁻ + H⁺

Both sides have 14 hydrogen atoms and a net charge of −4. Written with the
neutral forms, the same reaction balances with no H⁺ at all:

    ATP + H₂O  →  ADP + H₃PO₄

with 18 hydrogen atoms and no charge on each side. The example can be checked
with RDKit and ChEMROF's pH 7.3 predictor:

```pycon
>>> from rdkit import Chem
>>> from chemrof.converter.protonation import predict_major_microspecies
>>> def tally(*smiles):
...     """Total hydrogen atoms and net charge of a list of SMILES."""
...     mols = [Chem.AddHs(Chem.MolFromSmiles(s)) for s in smiles]
...     hydrogens = sum(a.GetAtomicNum() == 1 for m in mols for a in m.GetAtoms())
...     return hydrogens, sum(Chem.GetFormalCharge(m) for m in mols)
>>> atp = "Nc1ncnc2c1ncn2[C@@H]1O[C@H](COP(=O)(O)OP(=O)(O)OP(=O)(O)O)[C@@H](O)[C@H]1O"
>>> adp = "Nc1ncnc2c1ncn2[C@@H]1O[C@H](COP(=O)(O)OP(=O)(O)O)[C@@H](O)[C@H]1O"
>>> phosphate, water = "OP(=O)(O)O", "O"
>>> tally(atp, water), tally(adp, phosphate)
((18, 0), (18, 0))
>>> atp4, adp3, hpo4 = (predict_major_microspecies(s) for s in (atp, adp, phosphate))
>>> hpo4
'O=P([O-])([O-])O'
>>> tally(atp4, water), tally(adp3, hpo4, "[H+]")
((14, -4), (14, -4))

```

The H⁺ coefficient of a Rhea reaction therefore depends on the protonation
state chosen for every participant. Change the form of one compound and every
reaction it takes part in stops balancing until its H⁺ coefficient is curated
again. That is a strong reason for Rhea to fix one convention and apply it
everywhere, and for downstream resources that reuse Rhea's participants (GO
molecular function and biological process annotations among them) to inherit
it.

## The cost for users of the classification layer

The convention suits reactions, but it means the ChEBI entries used in
annotation are mostly charged species: citrate(3−), L-glutamate(1−),
L-lysinium(1+). A user asking about "citric acid" or "lysine" has to know to
follow the conjugate acid/base links, and the charged entries do not always sit
under the grouping classes the neutral ones do. [The problem](problem.md) and
the [talks](talks.md) discuss this. ChEMROF's response is to keep the neutral
grouping hierarchy as the one that is curated and to derive the charged
grouping classes from it (`AcidAnionGroupingClass` and its siblings).

## The ChemAxon dependency

Rhea computes the pH 7.3 forms with the Marvin pKa software from ChemAxon
([Rhea help: ChEBI in Rhea](https://www.rhea-db.org/help/chebi-in-rhea)) and
publishes the result as
[`chebi_pH7_3_mapping.tsv`](https://ftp.expasy.org/databases/rhea/tsv/chebi_pH7_3_mapping.tsv).
Up to release 143 that file covered all of ChEBI and had an `ORIGIN` column
marking each row as `computation` or `curation`. According to the
[Rhea release notes](https://ftp.expasy.org/databases/rhea/rhea_news.html), a
change in the licence of that software means that from release 144 the mapping
covers only ChEBI compounds used in Rhea or UniProt, and the `ORIGIN` column is
dropped.

Two consequences follow for anyone who needs pH 7.3 forms of molecules outside
Rhea, for example new metabolites, or the ~279k entities `chemrof saturate`
generates:

- the reference mapping depends on a proprietary program that most users cannot run;
- the full mapping is no longer published.

ChEMROF caches release 143 in `external/rhea/` (see the README there), and
the analysis database uses it (`make database/chebi.ddb`).

## An open replacement: ph73-predict

[chemkg/ph73-predict](https://github.com/chemkg/ph73-predict) is an open,
rule-based predictor of the major microspecies at pH 7.3 that uses only RDKit.
Its rules are SMARTS patterns for acidic and basic groups plus a few heuristics
for groups that interact. It started inside ChEMROF and was moved to its own
repository, where it is benchmarked against:

- measured pKa values from the IUPAC Digitized pKa Dataset, the main independent ground truth;
- self-consistency across Rhea reactions: an ionisable group that a reaction does not touch should carry the same charge on both sides;
- agreement with Rhea's mapping, which measures agreement with ChemAxon rather than chemical truth and is given a low weight;
- the number of Rhea reactions a change of convention would unbalance.

Its default rule set is derived only from measured pKa and textbook group pKa
values, never from Rhea's mapping.

ChEMROF ships a copy of the original rules (`chemrof.converter.protonation`)
and uses ph73-predict instead when it is installed as the optional `ph73`
extra. [Generate pH 7.3 forms](../how-to/protonation.md) shows how.
