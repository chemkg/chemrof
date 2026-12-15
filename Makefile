MAKEFLAGS += --warn-undefined-variables
SHELL := bash
.SHELLFLAGS := -eu -o pipefail -c
.DEFAULT_GOAL := help
.DELETE_ON_ERROR:
.SUFFIXES:
.SECONDARY:

RUN = uv run
SRC_DIR = src
SCHEMA_DIR = $(SRC_DIR)/chemrof/schema
SOURCE_FILES := $(shell find $(SCHEMA_DIR) -name '*.yaml')
SCHEMA_NAMES = $(patsubst $(SCHEMA_DIR)/%.yaml, %, $(SOURCE_FILES))

SCHEMA_NAME = chemrof
SCHEMA_SRC = $(SCHEMA_DIR)/$(SCHEMA_NAME).yaml
TGTS = graphql jsonschema docs shex owl csv graphql python

#GEN_OPTS = --no-mergeimports
GEN_OPTS =

# environment variables
include config.env


GEN_PARGS =
ifdef LINKML_GENERATORS_PROJECT_ARGS
GEN_PARGS = ${LINKML_GENERATORS_PROJECT_ARGS}
endif

GEN_DARGS =
ifdef LINKML_GENERATORS_MARKDOWN_ARGS
GEN_DARGS = ${LINKML_GENERATORS_MARKDOWN_ARGS}
endif


all: gen
gen: project
clean:
	rm -rf target/
	rm -rf docs/

t:
	echo $(SCHEMA_NAMES)

echo:
	echo $(patsubst %,gen-%,$(TGTS))

#test: all
test: gen test-examples

# Upstream findings: validate, then regenerate the KGCL change requests (src/docs/upstream-findings.md)
findings:
	$(RUN) chemrof findings validate
	$(RUN) chemrof findings kgcl
.PHONY: findings

install:
	. environment.sh
	pip install -r requirements.txt

tdir-%:
	mkdir -p target/$*

gendoc: docs docs/index.md

docs:
	mkdir -p $@

docs/index.md: $(SOURCE_FILES) src/docs
	cp -pr src/docs/*.md docs/ ; \
	find src/docs -mindepth 1 -type d -exec sh -c 'mkdir -p docs/$$(basename "{}") && cp -pr "{}/"*.md docs/$$(basename "{}")/' \; ; \
	$(RUN) gen-doc -d docs $(SCHEMA_SRC)


MKDOCS = $(RUN) mkdocs
mkd-%:
	$(MKDOCS) $*

# Regenerate the site sources and fail on any mkdocs warning (run in CI).
# Removing docs/index.md forces gendoc to copy src/docs again.
docs-strict:
	rm -f docs/index.md
	$(MAKE) gendoc
	$(MKDOCS) build --strict

# Run the >>> examples embedded in src/docs/**/*.md
test-docs:
	$(RUN) pytest tests/test_docs.py
.PHONY: docs-strict test-docs


#project: project1 schema/owl/chemrof.owl.ttl
project: $(SOURCE_FILES)
#	gen-project -A 'owl: {metaclasses: false, type_objects: false}' -d schema $<
	$(RUN) gen-project ${GEN_PARGS} -d schema $<

#schema/owl/$(SCHEMA_NAME).owl.ttl: $(SOURCE_FILES)
#	$(RUN) gen-owl --no-metaclasses --no-type-objects $< > $@.tmp && mv $@.tmp $@


test-examples: examples/output

examples/output: $(SCHEMA_SRC)
	mkdir -p $@
	$(RUN) linkml-run-examples \
		--output-formats json \
		--output-formats yaml \
		--counter-example-input-directory src/data/examples/invalid \
		--input-directory src/data/examples/valid \
		--output-directory $@ \
		--schema $< > $@/README.md
.PHONY: examples/output


schema/sssom/chemrof.sssom.tsv: src/chemrof/schema/chemrof.yaml
	$(RUN) gen-sssom $< -o $@


# -- DuckDB analysis databases over semsql ontology builds (see views/) --
SEMSQL_URL = https://s3.amazonaws.com/bbop-sqlite
DUCKDB = duckdb

db/%.db:
	mkdir -p db
	curl -L -s $(SEMSQL_URL)/$*.db.gz | gzip -dc > $@.tmp && mv $@.tmp $@

# Copy the semsql base tables into a fresh duckdb file and recreate the semsql
# views that views/*.sql rely on. Only tables are copied because the duckdb
# sqlite scanner cannot parse every semsql view definition.
define semsql2duckdb
rm -f $@
$(DUCKDB) $@ -c "INSTALL sqlite; LOAD sqlite; ATTACH '$<' AS src (TYPE sqlite, READ_ONLY); CREATE TABLE statements AS FROM src.statements; CREATE TABLE entailed_edge AS FROM src.entailed_edge;"
$(DUCKDB) $@ < views/semsql-core.sql
endef

database/go.ddb: db/go.db views/semsql-core.sql
	$(semsql2duckdb)

# CHEBI ids used in GO annotations (input to chebi-views.sql)
database/go-chebi-used.csv: database/go.ddb views/go-views.sql
	$(DUCKDB) $< < views/go-views.sql

# ChEBI analysis tables and views: physiological stable forms, salts,
# racemates, conjugate acid/base charges, ... (writes tmp/stable_xrefs.csv)
database/chebi.ddb: db/chebi.db views/semsql-core.sql views/chebi-views.sql database/chebi_pH7_3_mapping.tsv database/go-chebi-used.csv
	$(semsql2duckdb)
	mkdir -p tmp
	$(DUCKDB) $@ < views/chebi-views.sql

# test docs locally.
docserve:
	$(RUN) mkdocs serve

gh-deploy:
	$(RUN) mkdocs gh-deploy

# Rhea's mapping of CHEBI ids to their physiological (pH 7.3) stable form,
# rewritten with CHEBI: CURIEs and a header (input to views/chebi-views.sql)
# The mapping is read from a cached copy of release 143, the last release
# covering all of ChEBI (see external/rhea/README.md).
RHEA_PH73_RELEASE = 143
RHEA_PH73 = external/rhea/chebi_pH7_3_mapping-r$(RHEA_PH73_RELEASE).tsv.gz

database/chebi_pH7_3_mapping.tsv: $(RHEA_PH73)
	gzip -dc $< | perl -npe 's@@CHEBI:@;s@\t@\tCHEBI:@;s@^CHEBI:CHEBI.*@id\thas_physiological_stable_form\tsource@' > $@.tmp && mv $@.tmp $@

# Snapshot the pH 7.3 mapping from a Rhea release archive (~400 MB download).
external/rhea/chebi_pH7_3_mapping-r%.tsv.gz:
	curl -L -s -f https://ftp.expasy.org/databases/rhea/old_releases/$*.tar.bz2 | tar -xjOf - --wildcards '*/tsv/chebi_pH7_3_mapping.tsv' | gzip -9n > $@.tmp && mv $@.tmp $@ || { rm -f $@.tmp; false; }
.PRECIOUS: external/rhea/chebi_pH7_3_mapping-r%.tsv.gz
