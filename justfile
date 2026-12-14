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
    uv run pytest --doctest-modules src/chemrof/grouping src/chemrof/identifier_policy.py

# Check grouping definitions against their classification examples
check-groupings:
    uv run chemrof check-groupings

# Full representation-invariance sweep: every classification example, every variant in config.yaml
check-invariance *args:
    uv run chemrof check-invariance {{args}}
