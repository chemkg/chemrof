# Getting started

This tutorial installs ChEMROF, converts a structure into a ChEMROF entity,
builds a small entity graph from it, and classifies it with the grouping
definitions. It takes about ten minutes.

## Install

ChEMROF is not on PyPI yet. Install it from a checkout with
[uv](https://docs.astral.sh/uv/):

```bash
git clone https://github.com/chemkg/chemrof
cd chemrof
uv sync
uv run chemrof --help
```

`uv sync` creates a virtual environment in `.venv` with ChEMROF and its
dependencies, including RDKit and LinkML. The commands below assume you prefix
them with `uv run`, or activate the environment with `source .venv/bin/activate`.

Optional extras add enrichers and predictors that need further packages:
`thermo` (eQuilibrator), `openclatura`, `nispo` and `orthonym` (local IUPAC
naming) and `ph73` (the ph73-predict protonation rules). Install one with, for
example, `uv sync --extra ph73`.

## 1. Convert a structure

`chemrof convert` takes a SMILES or InChI string and returns a ChEMROF entity:

```bash
chemrof convert "N[C@@H](C)C(=O)O"
```

```yaml
id: INCHIKEY:QNAYBMKLOCPYGJ-REOHCLBHSA-N
name: C3H7NO2
type: chemrof:Enantiomer
smiles_string: C[C@H](N)C(=O)O
...
```

The converter chose the type `Enantiomer` because every stereocentre is
specified, and computed the formula, mass and InChI layers with RDKit. The
`name` is only the formula: naming needs an enricher (step 4).

From Python:

```pycon
>>> from chemrof.converter.convert import ChemConverter
>>> alanine = ChemConverter().convert("N[C@@H](C)C(=O)O")
>>> alanine["type"], alanine["empirical_formula"]
('chemrof:Enantiomer', 'C3H7NO2')
>>> alanine["id"]
'INCHIKEY:QNAYBMKLOCPYGJ-REOHCLBHSA-N'

```

## 2. Build an entity graph

ChEBI does not hold L-alanine alone. It also has alanine without stereo,
D-alanine, the racemate, and the zwitterion of each. `chemrof saturate`
generates that family and links its members:

```bash
echo "N[C@@H](C)C(=O)O	L-alanine	CHEBI:16977" | chemrof saturate - -o alanine.yaml
```

```text
1 seeds -> 8 entities in 2 rounds
```

The same from Python:

```pycon
>>> from chemrof.converter.saturate import saturate
>>> graph = saturate([{"structure": "N[C@@H](C)C(=O)O", "name": "L-alanine", "id": "CHEBI:16977"}])
>>> len(graph)
8
>>> sorted(e["type"] for e in graph)
['chemrof:Enantiomer', 'chemrof:Enantiomer', 'chemrof:Enantiomer', 'chemrof:Enantiomer', 'chemrof:RacemicMixture', 'chemrof:RacemicMixture', 'chemrof:SmallMolecule', 'chemrof:SmallMolecule']
>>> [e["name"] for e in graph if e["id"] == "chemrof:zwitterion-QNAYBMKLOCPYGJ-REOHCLBHSA-N"]
['L-alanine zwitterion']

```

The seed keeps its name and ID. A generated entity is named after a named
relative where one is directly linked (`L-alanine zwitterion`); the others,
such as D-alanine, keep their formula as a placeholder name until an enricher
or a mapping names them. The links between them (`enantiomer_form_of`, `has_left_enantiomer`,
`has_major_microspecies_at_pH7_3`, ...) are slots of the entities. Use
`-f owl` to write the graph as OWL instead of YAML. [Generate pH 7.3
forms](how-to/protonation.md) explains the protonation step.

## 3. Classify it

ChEMROF holds definitions of ChEBI grouping classes as data. Ask which ones
L-alanine belongs to:

```bash
chemrof classify-groupings "N[C@@H](C)C(=O)O"
```

```pycon
>>> from pathlib import Path
>>> from chemrof.grouping.evaluate import GroupingRegistry
>>> registry = GroupingRegistry.from_directory(Path("src/data/examples/valid"))
>>> registry.is_member("CHEBI:33709", "N[C@@H](C)C(=O)O")     # amino acid
True
>>> registry.is_member("CHEBI:35238", "[NH3+][C@@H](C)C([O-])=O")   # amino-acid zwitterion
True

```

Each definition is a small YAML file in `src/data/examples/valid/`. Open
`ZwitterionGroupingClass-amino_acid_zwitterion.yaml`: the zwitterion class is
defined only as the zwitterion of *amino acid*, so it needs no structure of its
own.

## 4. Add data from other sources

Enrichers look up or compute extra slots. The `chebi` enricher works offline
for atoms and ions; `pubchem` queries PubChem by InChIKey:

```bash
chemrof convert "[Fe+3]" --enrichers chebi
chemrof convert "CCO" --enrichers pubchem
```

[Converter and enrichers](converter.md) lists all of them and what each one
changes.

## Next steps

- [Classify a structure](how-to/classify-a-structure.md) and
  [Add a grouping definition](how-to/add-grouping-definition.md).
- [The problem](background/problem.md) explains why ChEMROF exists.
- The [schema reference](index.md) documents every class and slot.
