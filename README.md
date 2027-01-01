# Chemical Entities, Materials and Reactions Ontological Framework (ChEMROF)

A [LinkML](https://linkml.io/linkml) data model for chemical entities and the
classes that group them, with tools to convert structures, generate ChEBI-like
entity graphs, evaluate declarative grouping definitions and record errors
found in upstream resources.

Documentation: <https://chemkg.github.io/chemrof/>

- [Getting started](https://chemkg.github.io/chemrof/getting-started/)
- How-to guides, e.g. [Classify a structure](https://chemkg.github.io/chemrof/how-to/classify-a-structure/)
  and [Add a grouping definition](https://chemkg.github.io/chemrof/how-to/add-grouping-definition/)
- Reference: [CLI](https://chemkg.github.io/chemrof/cli/),
  [Schema](https://chemkg.github.io/chemrof/),
  [Metaclasses](https://chemkg.github.io/chemrof/metaclasses/),
  [Identifier policy](https://chemkg.github.io/chemrof/identifiers/)
- Background: [The problem](https://chemkg.github.io/chemrof/background/problem/),
  [Talks](https://chemkg.github.io/chemrof/background/talks/),
  [References](https://chemkg.github.io/chemrof/background/references/)

Quick start:

```bash
git clone https://github.com/chemkg/chemrof && cd chemrof
uv sync
uv run chemrof convert "CCO"
uv run chemrof classify-groupings "CCCCCCCCCCCCCCCC(=O)O"
```

Repository layout:

- schema: [src/chemrof/schema/chemrof.yaml](src/chemrof/schema/chemrof.yaml)
  (the other files in that directory are generated)
- grouping definitions and other examples: [src/data/examples/valid](src/data/examples/valid)
- [Compile grouping records to OWL with an explicit IRI map](examples/grouping-owl/README.md)
- upstream findings: [src/data/findings](src/data/findings)
- documentation source: [src/docs](src/docs)
- 2021–2024 exemplar database (frozen): [database](database)
- proof-of-concept OWL ontology (frozen): [ontology](ontology)
- the schema on BioPortal: [CHEMROF](https://bioportal.bioontology.org/ontologies/CHEMROF?p=classes)

Build the documentation locally with `make docs-strict` (or `make gendoc` then
`uv run mkdocs serve`), and run the examples embedded in it with `make test-docs`.
