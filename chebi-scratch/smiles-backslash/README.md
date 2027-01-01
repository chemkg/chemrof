# SMILES backslashes dropped by the ChEBI ontology release

ChEBI writes double-bond configuration in SMILES with `/` and `\`. The database (REST API and
flat files) keeps both. The ontology release drops every `\`: `chebi.obo`, `chebi.owl`, and
what OLS and the semsql build serve from them. A SMILES that needs a `\` to fix an E/Z
configuration loses it.

This is finding `chemrof.finding:viof52v6il` in `src/data/findings/chebi.tsv`.

## Example

Ferriheme a (CHEBI:36183):

| source | SMILES (side chain) |
|---|---|
| REST API, flat files | `…CC/C=C(\C)CC/C=C(\C)CCC=C(C)C…` |
| chebi.obo, chebi.owl | `…CC/C=C(C)CC/C=C(C)CCC=C(C)C…` |

With only one `/` left on each double bond, neither has a configuration any more.

## Results, release 258 (17 December 2026)

`measure.py` compares the default SMILES of every non-deleted record in the flat files with the
`chemrof:smiles_string` of the same record in `chebi.obo`, both from release 258. RDKit 2025.03.

| | records |
|---|---|
| SMILES in both | 201,866 |
| identical in both | 181,102 |
| differ, and the difference is only the dropped backslashes | **20,764** (every database SMILES that has a `\`) |
| differ in any other way | 0 |
| backslashes in the release SMILES (obo; also checked in owl) | 0 |

Effect on the 20,764, comparing the number of double bonds with a defined E/Z configuration:

| effect | records | of which 3-star |
|---|---|---|
| all E/Z configuration lost | 14,938 | 3,817 |
| some E/Z configuration lost | 5,202 | 1,609 |
| not parseable by RDKit (mostly the aromatic N–H problem, #101) | 620 | 160 |
| configuration kept (the remaining `/` still fix it) | 4 | 4 |

For 19,308 of them, the database SMILES reproduces the record's own standard InChIKey and the
release SMILES does not.

Dropping a `\` can only remove information: the remaining `/` marks are a subset of a
consistent set, so they either still fix the configuration or leave it undefined. They never
give the opposite configuration.

## Effect on ChEMROF

Grouping examples whose SMILES were taken from a semsql build of ChEBI carry the stripped form.
68 classification examples, across 54 groupings, had fewer defined E/Z configurations than
ChEBI's database: 36 were exact copies of the release SMILES, and 32 were the release SMILES
rewritten. Each is the same molecule as the database record once stereo is ignored, and none of the
68 verdicts changes with the database SMILES, because no current grouping depends on E/Z.
`chemrof_examples.tsv` lists them as found. They now carry ChEBI's database SMILES, so re-running
`measure.py` writes an empty table.

Other ChEMROF data sampled from the release still carry stripped SMILES (release 258, rows whose
SMILES has fewer defined E/Z configurations than the database record):

| file | rows | affected |
|---|---|---|
| `src/data/reviewed_labels/chebi.tsv` | 11,981 | 1,695 |
| `src/data/charge_scope/probes.tsv` | 2,629 | 107 |

The reviewed labels were judged against these structures, so a label for a class that depends on
E/Z may need reviewing again, not only its SMILES replacing.

## Files

| file | contents |
|---|---|
| `measure.py` | the comparison; run it on a directory holding `chebi.obo.gz`, `structures.tsv.gz` and `compounds.tsv.gz` from one release |
| `chebi_backslash_loss.tsv.gz` | the 20,764 records: id, name, stars, effect, E/Z counts, standard InChIKey, the InChIKey of the release SMILES, and the database SMILES (the release SMILES is the same with every `\` removed) |
| `chemrof_examples.tsv` | the 68 ChEMROF examples, with their verdicts on both SMILES |

```bash
mkdir -p ~/chebi-258 && cd ~/chebi-258
for f in ontology/chebi.obo.gz flat_files/structures.tsv.gz flat_files/compounds.tsv.gz; do
  curl -sSO "https://ftp.ebi.ac.uk/pub/databases/chebi/$f"
done
cd - && uv run python chebi-scratch/smiles-backslash/measure.py ~/chebi-258
```
