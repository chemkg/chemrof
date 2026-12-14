# Generate pH 7.3 forms

ChEMROF predicts the major microspecies of a molecule at pH 7.3, the form Rhea
uses for reaction participants (see [Protonation and Rhea](../background/protonation-rhea.md)).
The prediction is used by the `protonation` generator of `chemrof saturate`,
which adds the charged form to the entity graph and links it to its neutral
parent. It is not one of the `--enrichers`; enrichers annotate an entity,
while generators add new entities.

## From the command line

```bash
echo "OC(=O)CC(O)(CC(O)=O)C(O)=O	citric acid	CHEBI:30769" | chemrof saturate - -g protonation
```

```yaml
id: CHEBI:30769
name: citric acid
type: chemrof:SmallMolecule
smiles_string: O=C(O)CC(O)(CC(=O)O)C(=O)O
...
has_major_microspecies_at_pH7_3:
- INCHIKEY:KRKNYBCHXYNGOX-UHFFFAOYSA-K
---
id: INCHIKEY:KRKNYBCHXYNGOX-UHFFFAOYSA-K
name: citric acid(3-)
type: chemrof:MolecularAnion
smiles_string: O=C([O-])CC(O)(CC(=O)[O-])C(=O)[O-]
...
elemental_charge: -3
```

The seed line is a structure, then optionally a tab and a name, then a tab and
an ID to use in place of the InChIKey. The generated form is named after its
parent (`citric acid(3-)`) and keyed by its own InChIKey, because ChEMROF does
not know its ChEBI ID (citrate(3−) is
[CHEBI:16947](http://purl.obolibrary.org/obo/CHEBI_16947)). Run the `chebi`
enricher or map IDs afterwards if you need them.

`-g protonation` runs only this generator. The default set,
`stereo,salt,protonation`, also generates stereoisomers, racemates and salt
components, and saturates each of them in turn. A charged seed also yields
its uncharged parent, so citrate(3−) as a seed gives the same two entities as
citric acid. A molecule whose neutral form is already its pH 7.3 form gets no
extra entity. Salts and single atoms are skipped. When the neutral and pH 7.3 forms are one
proton apart they are also linked by `conjugate_acid_of`/`conjugate_base_of`,
and a zwitterion is linked to its neutral tautomer with `tautomer_of`. Other
command options are in the [CLI reference](../cli.md#chemrof-saturate).

## From Python

```pycon
>>> from chemrof.converter.protonation import major_microspecies
>>> major_microspecies("NCC(O)=O")                       # glycine
'[NH3+]CC(=O)[O-]'
>>> major_microspecies("OC(=O)CC(O)(CC(O)=O)C(O)=O")     # citric acid
'O=C([O-])CC(O)(CC(=O)[O-])C(=O)[O-]'
>>> major_microspecies("CC(O)COP(O)(O)=O")               # a phosphate monoester
'CC(O)COP(=O)([O-])[O-]'

```

`major_microspecies` returns a canonical SMILES, or `None` if the input cannot
be parsed. Single atoms and metal-containing species are returned unchanged.

## Use ph73-predict (the `ph73` extra)

ChEMROF contains a frozen copy of the original rule set
(`chemrof.converter.protonation.predict_major_microspecies`). The rules are now
maintained and benchmarked in [chemkg/ph73-predict](https://github.com/chemkg/ph73-predict).
Install the optional `ph73` extra and `major_microspecies`, and therefore
`chemrof saturate`, use ph73-predict instead:

```bash
uv sync --extra ph73
```

The extra needs Python 3.11 or later. ph73-predict is not on PyPI yet, so uv
takes it from its GitHub tag (`[tool.uv.sources]` in `pyproject.toml`). In an
environment managed with pip, install it directly:
`pip install git+https://github.com/chemkg/ph73-predict@v0.1.0`.

To see which predictor is in use:

```pycon
>>> from chemrof.converter import protonation
>>> isinstance(protonation.HAS_PH73_PREDICT, bool)
True

```

`HAS_PH73_PREDICT` is `True` when ph73-predict is importable. The two
predictors agree on common cases such as amino acids and carboxylic acids, and
can differ on less common groups, where ph73-predict's rules have been revised
against measured pKa values.

## Limits

- Only the major microspecies is generated, not the intermediate charge states.
  A triprotic acid gets its fully deprotonated form, but no mono- or dianion.
- The prediction comes from rules over functional groups, not from computed
  pKa values. Groups that influence each other through the molecule are
  handled only where a rule covers the case, so the predicted form can be wrong
  for unusual molecules. ph73-predict's benchmark reports how often.
- Metal complexes are not handled.
- Thermodynamic estimates from `chemrof enrich-reactions` use a different
  convention: eQuilibrator works with pseudoisomer groups, and reactions are
  written without explicit protons (see
  [Reaction thermodynamics](../explanations/thermodynamics.md)).
