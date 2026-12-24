# Classify a structure

ChEMROF can place a molecule in grouping classes in two ways. Its own grouping
definitions are evaluated locally from the structure; they cover the ChEBI
classes that have definitions in `src/data/examples/valid` (138 classes at the
time of writing). ChemOnt classes come from the precomputed ClassyFire release,
looked up by InChIKey.

## With ChEMROF's grouping definitions

From the command line, give one or more SMILES strings:

```bash
chemrof classify-groupings "CCCCCCCCCCCCCCCC(=O)O"
```

```text
CCCCCCCCCCCCCCCC(=O)O	CHEBI:35366	fatty acid
CCCCCCCCCCCCCCCC(=O)O	CHEBI:25384	monocarboxylic acid
CCCCCCCCCCCCCCCC(=O)O	CHEBI:59202	straight-chain fatty acid
CCCCCCCCCCCCCCCC(=O)O	CHEBI:15904	long-chain fatty acid
CCCCCCCCCCCCCCCC(=O)O	CHEBI:26607	saturated fatty acid
CCCCCCCCCCCCCCCC(=O)O	CHEBI:33575	carboxylic acid
CCCCCCCCCCCCCCCC(=O)O	CHEBI:50860	organic molecular entity
```

Each line is the input, then a class it belongs to. The list contains every
class whose definition the molecule satisfies, not only the most specific ones.
`--definitions DIR` reads definitions from another directory.

The same check from Python:

```pycon
>>> from pathlib import Path
>>> from chemrof.grouping.evaluate import GroupingRegistry
>>> registry = GroupingRegistry.from_directory(Path("src/data/examples/valid"))
>>> registry.is_member("CHEBI:15904", "CCCCCCCCCCCCCCCC(=O)O")   # long-chain fatty acid
True
>>> registry.is_member("CHEBI:15904", "CCCCCC(=O)O")             # hexanoic acid, C6
False
>>> palmitate = "CCCCCCCCCCCCCCCC(=O)[O-]"
>>> sorted(c for c in registry.classes() if registry.is_member(c, palmitate))[:3]
['CHEBI:28868', 'CHEBI:29067', 'CHEBI:33582']

```

Membership in a charged class is decided from the molecule's neutral parent, so
palmitate is a *fatty acid anion* (CHEBI:28868) and a *carboxylic acid anion*
(CHEBI:29067), but not a *fatty acid*.

### Things to know

- Only classes with a definition are tested. A molecule that belongs to a ChEBI
  class without a ChEMROF definition is not reported as a member.
- Definitions are structural. Classes that depend on biosynthetic origin or on
  a biological role are not defined (see [The problem](../background/problem.md)).
- Some definitions knowingly disagree with ChEBI on particular molecules. The
  classification examples record these; see
  [Check grouping definitions](check-groupings.md).
- The evaluator works on SMILES. Convert an InChI first, for example with
  `chemrof convert INCHI` and its `smiles_string`.

## With ChemOnt (ClassyFire)

The `chemont` enricher adds the molecule's ChemOnt path to `classified_by`. It
needs a local copy of the ChemOnt release, built once (the download is large):

```bash
chemrof prepare-chemont-from-zenodo chemont.duckdb
chemrof convert "CCO" --enrichers chemont --chemont-source chemont.duckdb
```

```yaml
classified_by:
- CHEMONTID:0000000
- CHEMONTID:0004603
- CHEMONTID:0000323
- CHEMONTID:0000129
- CHEMONTID:0000286
```

The lookup is by InChIKey, so a molecule missing from the release gets no
ChemOnt classes. See [Converter and enrichers](../converter.md) for the other
options.

## Entity type

Separately from grouping classes, `chemrof convert` assigns every structure one
ChEMROF entity type (`SmallMolecule`, `MolecularAnion`, `Enantiomer`,
`ChemicalSalt`, ...). The rules are in the
[CLI reference](../cli.md#auto-classification).
