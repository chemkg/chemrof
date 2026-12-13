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
	$(RUN) gen-doc -d docs $<


MKDOCS = $(RUN) mkdocs
mkd-%:
	$(MKDOCS) $*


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

include etl.mk
