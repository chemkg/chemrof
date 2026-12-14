# Database

The repository holds two kinds of database: a frozen snapshot of exemplar
ChEMROF instances (below), and DuckDB analysis databases built from semsql
releases of ChEBI and GO (see [Analysis databases](#analysis-databases-duckdb)).

ChEMROF is primarily a [schema](index.md) for chemical entities. The exemplar
entries are a partial (*very* partial) set, ETL-ed from different sources.

The database can be found in the
[database](https://github.com/chemkg/chemrof/tree/main/database)
directory of the GitHub repo.

## ETL

The files in `database/` were produced between 2021 and 2024 by a
pipeline of SPARQL CONSTRUCT queries against Wikidata and CHEBI. That
pipeline was retired in September 2026 (it lives on in git history as
`etl.mk` and `sparql/`), so the files are a frozen snapshot.

Only a very small set of types was ETL'd, as a proof of principle:

 - [ChemicalElement](ChemicalElement.md)
 - Isotope
 - MonoatomicIon

The current route from external data into chemrof instances is the
`chemrof convert` command, which builds instances from SMILES strings
and can enrich them from PubChem and ChemOnt; see the
[converter](converter.md) and [CLI](cli.md) pages.

## Identifiers

This section describes the identifiers of the 2021–2024 snapshot. Current
policy is on the [Identifier policy](identifiers.md) page.

Rather than using numeric IDs as in OBO, we aim to use InChi
strings as identifiers for almost all ChemicalEntity classes (except
for the Atom branch). This facilitates integration between different
sources - e.g. whether we ingest from chembl, pubchem, chebi, or
wikidata.

For the Atom branch, we use the standard symbols and nomenclature, e.g. Cu/2-

For the ChemicalGrouping branch, there is no appropriate InChi, since
these group chemical entities via abstraction. Here we use CHEBI IDs.

## Database file organization

The database is organized according to the schema. We will provide the
following formats:

 * RDF/Turtle (`.ttl`)
 * JSON-LD (`.jsonld)
 * CSVs (todo)
 * YAML (todo)
 * SQL dumps (todo)

Depending on the serialization, the data may be available in different
files, one file per class/table in the schema.

For example:

 * [ChemicalElement.ttl](https://github.com/chemkg/chemrof/blob/main/database/wd/ChemicalElement.ttl) from Wikidata

## Example

the file ChemicalElement.ttl is derived from Wikidata and includes instances such as:

```turtle
chem:MonoatomicIon/Mn a chem:ChemicalElement ;
        rdfs:label "manganese"@en ;
        chem:symbol "Mn" ;
        chem:atomic_number 25.0 .
```

This is referenced in instances in the file MonoatomicIon.ttl, which is derived from CHEBI.
For example:

```turtle
chem:MonoatomicIon/Mn/+4       rdf:type        chem:MonoatomicIon ;
        rdfs:label      "manganese(4+)" ;
        chem:chebi_iri   CHEBI:25158 ;
        chem:charge      4 ;
        chem:has_element chem:Mn ;
        chem:inchi_string        "InChI=1S/Mn/q+4"^^xsd:string .
```

Similarly the file Isotope.ttl references the elements:

```turtle
chem:Isotope/Mn/21 a chem:Isotope ;
        rdfs:label "manganese-46m"@en ;
        chem:neutron_number 21.0 ;
        chem:has_element <https://w3id.org/chemrof/ChemicalElement/Mn> .
```


## Merged Database

The per-source files are merged into a single
[all.jsonld](https://github.com/chemkg/chemrof/blob/main/database/all.jsonld).

This data can be transformed into a more OBO-like OWL file, see the
[ontology](ontology.md) page.

## Analysis databases (DuckDB)

For analyses over the whole of ChEBI, the `Makefile` builds DuckDB files from
the [semsql](https://github.com/INCATools/semantic-sql) SQLite releases of
ChEBI and GO, and adds the views in `views/`:

```bash
make database/chebi.ddb     # downloads db/chebi.db (several GB) and db/go.db
```

| file | built from | contents |
|---|---|---|
| `database/go.ddb` | `db/go.db`, `views/semsql-core.sql` | semsql base tables for GO |
| `database/go-chebi-used.csv` | `database/go.ddb`, `views/go-views.sql` | CHEBI IDs used in GO |
| `database/chebi.ddb` | `db/chebi.db`, `views/semsql-core.sql`, `views/chebi-views.sql` | ChEBI tables, plus views over its properties (`smiles_string`, `inchi_string`, `mass`, ...), conjugate acid/base links with charges, and the Rhea pH 7.3 mapping (`has_physiological_stable_form`) |

The pH 7.3 mapping comes from the copy of Rhea release 143 in
`external/rhea/` (see [Protonation and Rhea](background/protonation-rhea.md)).
`duckdb` must be on the path. The `db/` downloads and the `.ddb` files are not
committed.

Example query:

```sql
-- pH 7.3 mapping rows whose target is also the target of another entry
SELECT * FROM has_physiological_stable_form_non_trivial LIMIT 5;
```
