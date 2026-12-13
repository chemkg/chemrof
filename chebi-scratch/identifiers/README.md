# Grouping definition hashes: evidence for the identifier policy

Supports [src/docs/identifiers.md](../../src/docs/identifiers.md).

- `round0_defs.py`: the generator that wrote the first version of the grouping
  definitions in the previous round, before the sterol and monosaccharide fixes. It
  is copied here unchanged as the baseline for measuring hash churn.
- `analyse.py`: hashes every definition (Merkle and id-reference modes), checks for
  collisions, finds extensional duplicates on the benchmark reference set, and
  counts hashes changed since round 0.
- `hashes.tsv`, `extensional_duplicates.tsv`, `analysis.txt`: its output.

```bash
uv run python chebi-scratch/identifiers/round0_defs.py ROUND0_DIR
uv run python chebi-scratch/identifiers/analyse.py src/data/examples/valid CHEBI_EXPORT_DIR \
    --round0 ROUND0_DIR -o chebi-scratch/identifiers
```

`CHEBI_EXPORT_DIR` is the export described in `chebi-scratch/groupings/README.md`.
The full run (133 groupings over 43k molecules) takes about 15 minutes.
