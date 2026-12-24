# chemrof recipes. Schema generation and docs still live in the Makefile (`make test`, `make gendoc`).

# List recipes
default:
    @just --list

# Run the pytest suite (includes a sampled representation-invariance check).
# tests/chem_model_test.py is a 2021 sketch importing a module that no longer exists.
test:
    uv run pytest --ignore=tests/chem_model_test.py

# Run the doctests of the grouping evaluator
doctest:
    uv run pytest --doctest-modules src/chemrof/grouping src/chemrof/identifier_policy.py src/chemrof/reviewed_labels.py src/chemrof/conventions.py src/chemrof/charge_scope.py

# Check grouping definitions against their classification examples
check-groupings:
    uv run chemrof check-groupings

# Full representation-invariance sweep: every classification example, every variant in config.yaml
check-invariance *args:
    uv run chemrof check-invariance {{args}}

# Autoresearch (autoresearch/program.md): build the fixed benchmark data from a ChEBI semsql database
ar-prepare:
    uv run python autoresearch/prepare.py

# Autoresearch: score every target class against ChEBI and write a TSV
ar-eval output *args:
    uv run python autoresearch/evaluate.py {{output}} {{args}}

# Autoresearch: sample, review, assemble, conventions or redo (see autoresearch/labels.py)
ar-labels step *args:
    uv run python autoresearch/labels.py {{step}} {{args}}

# Autoresearch: show, probe, try or status (see autoresearch/program.md)
ar *args:
    uv run python autoresearch/loop.py {{args}}
