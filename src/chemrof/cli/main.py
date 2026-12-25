"""chemrof CLI -- convert chemical structures to chemrof YAML/JSON/OWL."""

from __future__ import annotations

import json
import tempfile
from enum import Enum
from pathlib import Path
from typing import Optional

import typer
import yaml

from chemrof.converter.convert import ChemConverter
from chemrof.converter.enrichers.base import (
    ReactionEnrichmentContext,
    get_enricher,
    get_reaction_enricher,
    list_reaction_enrichers,
)
from chemrof.converter.enrichers.chemont import (
    ChemOntEnricher,
    build_chemont_duckdb,
    build_chemont_parquet,
    download_chemont_zenodo,
)
from chemrof.converter.parse import parse_input
from chemrof.converter.saturate import DEFAULT_GENERATORS
from chemrof.converter.siblings import DEFAULT_MAX_SIBLINGS

app = typer.Typer(
    name="chemrof",
    help="Chemical Entities, Materials, and Reactions Ontological Framework -- CLI tools.",
    no_args_is_help=True,
    invoke_without_command=True,
)


@app.callback()
def _main_callback() -> None:
    """chemrof CLI entry point."""


class OutputFormat(str, Enum):
    yaml = "yaml"
    json = "json"
    owl = "owl"


_ENRICHER_HELP = """Optionally pull extra data from external databases.

Pass a comma-separated list of source names. Available sources:

  pubchem   -- Look up the compound in PubChem by InChIKey.
               Fills in the preferred IUPAC name and PubChem CID.

  chemont   -- Look up ClassyFire/ChemOnt labels by InChIKey from a
               local DuckDB, Parquet, or TSV source and fills classified_by.

  openclatura -- Derive a systematic IUPAC name locally from the structure
               (no network). Fills IUPAC_name. Requires
               `pip install 'chemrof[openclatura]'`.

  orthonym  -- Derive a verified Preferred IUPAC Name locally (needs Java).
               Requires `pip install 'chemrof[orthonym]'`.

  nispo     -- Derive an IUPAC name locally; widest coverage, longer names.
               Requires `pip install 'chemrof[nispo]'`.

               The local namers only fill IUPAC_name when it is still empty,
               so they chain: e.g. pubchem,orthonym,openclatura,nispo.

  chebi     -- Resolve atoms, monoatomic ions and isotopes to CHEBI ids
               (offline, from a bundled table). Replaces id and name.
               Other entity types are left unchanged.

  wikidata  -- (stub) Will resolve Wikidata QIDs via SPARQL.

Example: --enrichers pubchem"""

_CLASSES_HELP = """Target chemrof classes to generate (hint-based).

Pass a comma-separated list. Supported: RacemicMixture, Enantiomer, ChemicalSalt, Tautomer.
Implies --autochain. Requesting RacemicMixture automatically generates
Enantiomer entities and the chirality-agnostic form. ChemicalSalt decomposes
a salt into its cation and anion components. Tautomer enumerates tautomeric
forms and links them via tautomer_of.

Example: --classes RacemicMixture"""


_SIBLINGS_HELP = """Also generate the input's siblings.

For an atom (neutral, ion or isotope): every species of that element -- neutral
atom, naturally occurring isotopes, and the ions and isotopes known to ChEBI.
For a molecule with stereo elements: the stereo-agnostic parent and all
stereoisomers (Enantiomer when chiral, Stereoisomer otherwise), with each
mirror-image pair grouped as a RacemicMixture. Cannot be combined with
--classes or --autochain."""


def _do_convert(
    inputs: list[str],
    format: OutputFormat,
    enrichers: Optional[str],
    classes: Optional[str],
    autochain: bool,
    chemont_source: Optional[Path] = None,
    chemont_dictionary: Optional[Path] = None,
    siblings: bool = False,
    max_siblings: int = DEFAULT_MAX_SIBLINGS,
) -> None:
    """Shared implementation for convert and from-smiles commands."""
    if siblings and (classes or autochain):
        raise typer.BadParameter("--siblings cannot be combined with --classes or --autochain")
    enricher_instances = _build_enrichers(enrichers, chemont_source, chemont_dictionary)

    target_classes: set[str] = set()
    if classes:
        target_classes = {c.strip() for c in classes.split(",")}
        autochain = True

    # Don't pass enrichers to converter — we run them after autochain
    # so that generated entities also get enriched
    converter = ChemConverter()

    all_results = []
    for raw in inputs:
        parsed = parse_input(raw)

        # Non-standard racemic InChI auto-triggers autochain
        if parsed.is_racemic:
            target_classes.add("RacemicMixture")
            autochain = True

        result = converter.convert_parsed(parsed)

        if siblings:
            from chemrof.converter.siblings import siblings as make_siblings

            all_results.extend(make_siblings(result, parsed.mol, max_siblings))
            continue

        # Salt input auto-triggers autochain
        if result.get("type") == "chemrof:ChemicalSalt":
            target_classes.add("ChemicalSalt")
            autochain = True

        if autochain and target_classes:
            from chemrof.converter.autochain import autochain as do_autochain

            chain = do_autochain(result, target_classes, parsed.mol)
            all_results.extend(chain)
        else:
            all_results.append(result)

    # Run enrichers on all entities (including autochain-generated ones)
    _run_enrichers(all_results, enricher_instances)

    _emit(all_results, format)


def _build_enrichers(
    enrichers: Optional[str],
    chemont_source: Optional[Path] = None,
    chemont_dictionary: Optional[Path] = None,
) -> list:
    instances = []
    for name in (enrichers or "").split(","):
        name = name.strip()
        if not name:
            continue
        if name == "chemont":
            instances.append(
                ChemOntEnricher(source=chemont_source, dictionary_source=chemont_dictionary)
            )
        else:
            instances.append(get_enricher(name))
    return instances


def _run_enrichers(all_results: list[dict], enricher_instances: list) -> None:
    """Enrich every entity in place, keeping cross-references valid."""
    if not enricher_instances:
        return
    from chemrof.converter.enrichers.base import EnrichmentContext, rewrite_references

    id_remap: dict[str, str] = {}
    for i, obj in enumerate(all_results):
        old_id = obj.get("id", "")
        inchikey = old_id.replace("INCHIKEY:", "")
        context = EnrichmentContext(
            mol=None,
            inchikey=inchikey if obj.get("id", "").startswith("INCHIKEY:") else "",
            smiles=obj.get("smiles_string", ""),
            inchi=obj.get("inchi_string", ""),
        )
        for enricher in enricher_instances:
            obj = enricher.enrich(obj, context)
        all_results[i] = obj
        if obj.get("id") != old_id:
            id_remap[old_id] = obj["id"]

    # An enricher may have replaced ids (e.g. InChIKey -> CHEBI); keep links intact
    rewrite_references(all_results, id_remap)

    # Update RacemicMixture names from agnostic form's enriched name
    by_id = {r["id"]: r for r in all_results}
    for obj in all_results:
        if obj.get("type") == "chemrof:RacemicMixture":
            agnostic = by_id.get(obj.get("chirality_agnostic_form"))
            if agnostic and agnostic.get("name") != agnostic.get("empirical_formula"):
                obj["name"] = f"rac-{agnostic['name']}"


def _emit(
    all_results: list[dict], format: OutputFormat, output: Optional[Path] = None, workers: int = 1
) -> None:
    """Write entities as YAML, JSON or OWL to *output* (stdout if None)."""

    def write(text: str) -> None:
        if output is None:
            typer.echo(text)
        else:
            output.write_text(text + "\n")

    if format == OutputFormat.owl:
        from chemrof.converter.owl_output import dicts_to_owl, dicts_to_owl_parallel

        if workers > 1:
            write(dicts_to_owl_parallel(all_results, workers))
        else:
            write(dicts_to_owl(all_results))
        return

    data = all_results if len(all_results) > 1 else all_results[0]

    if format == OutputFormat.json:
        write(json.dumps(data, indent=2))
    elif isinstance(data, list):
        # Multi-document YAML
        write(yaml.dump_all(data, default_flow_style=False, sort_keys=False).rstrip())
    else:
        write(yaml.dump(data, default_flow_style=False, sort_keys=False).rstrip())


@app.command()
def convert(
    inputs: list[str] = typer.Argument(
        help="One or more SMILES or InChI strings.",
    ),
    format: OutputFormat = typer.Option(
        OutputFormat.yaml, "--format", "-f", help="Output format.",
    ),
    enrichers: Optional[str] = typer.Option(
        None, "--enrichers", "-e", help=_ENRICHER_HELP,
    ),
    classes: Optional[str] = typer.Option(
        None, "--classes", "-c", help=_CLASSES_HELP,
    ),
    autochain: bool = typer.Option(
        False, "--autochain", help="Generate interlinked dependent entities.",
    ),
    siblings: bool = typer.Option(False, "--siblings", help=_SIBLINGS_HELP),
    max_siblings: int = typer.Option(
        DEFAULT_MAX_SIBLINGS,
        "--max-siblings",
        min=1,
        help="With --siblings, the most stereoisomers to generate for one molecule.",
    ),
    chemont_source: Optional[Path] = typer.Option(
        None,
        "--chemont-source",
        help="Local ChemOnt labels source: indexed DuckDB, Parquet, or Zenodo TSV/ZST.",
    ),
    chemont_dictionary: Optional[Path] = typer.Option(
        None,
        "--chemont-dictionary",
        help="Local ChemOnt dictionary TSV/Parquet, required unless bundled in the DuckDB.",
    ),
):
    """Convert chemical inputs to chemrof data.

    Parses each input string (SMILES or InChI, auto-detected) with RDKit,
    classifies the entity type, and outputs chemrof-compliant records.

    Examples:

        chemrof convert CCO

        chemrof convert "InChI=1S/C2H6O/c1-2-3/h3H,2H2,1H3" --format json

        chemrof convert "CC(N)C(=O)O" --classes RacemicMixture

        chemrof convert "[Ca+2]" --enrichers pubchem

        chemrof convert "[Fe]" --siblings --enrichers chebi

        chemrof convert "CC(O)C(C)O" --siblings
    """
    _do_convert(
        inputs,
        format,
        enrichers,
        classes,
        autochain,
        chemont_source=chemont_source,
        chemont_dictionary=chemont_dictionary,
        siblings=siblings,
        max_siblings=max_siblings,
    )


@app.command(hidden=True)
def from_smiles(
    smiles: list[str] = typer.Argument(
        help="One or more SMILES strings.",
    ),
    format: OutputFormat = typer.Option(
        OutputFormat.yaml, "--format", "-f", help="Output format.",
    ),
    enrichers: Optional[str] = typer.Option(
        None, "--enrichers", "-e", help=_ENRICHER_HELP,
    ),
    chemont_source: Optional[Path] = typer.Option(
        None,
        "--chemont-source",
        help="Local ChemOnt labels source: indexed DuckDB, Parquet, or Zenodo TSV/ZST.",
    ),
    chemont_dictionary: Optional[Path] = typer.Option(
        None,
        "--chemont-dictionary",
        help="Local ChemOnt dictionary TSV/Parquet, required unless bundled in the DuckDB.",
    ),
):
    """(Deprecated) Convert SMILES to chemrof data. Use 'convert' instead."""
    _do_convert(
        smiles,
        format,
        enrichers,
        classes=None,
        autochain=False,
        chemont_source=chemont_source,
        chemont_dictionary=chemont_dictionary,
    )


@app.command(name="convert-maud")
def convert_maud(
    input: Path = typer.Argument(
        help="A Maud kinetic-model TOML file, or a Maud config.toml that "
        "references one via 'kinetic_model_file'.",
    ),
    format: OutputFormat = typer.Option(
        OutputFormat.yaml, "--format", "-f", help="Output format (yaml or json).",
    ),
    output: Optional[Path] = typer.Option(
        None, "--output", "-o", help="Write to a file instead of stdout.",
    ),
):
    """Convert a Maud kinetic model (TOML) into a chemrof Collection.

    Maps metabolites to SmallMolecule (keyed by InChIKey), reactions to Reaction
    with left/right ReactionParticipants, the reaction mechanism, and any
    allosteric / competitive-inhibition regulation. Bayesian priors and
    experiment measurements are not part of this structural mapping.

    Example:

        chemrof convert-maud data/methionine/methionine_cycle.toml
    """
    from chemrof.converter.maud import MaudConverter

    if format == OutputFormat.owl:
        raise typer.BadParameter("convert-maud supports only yaml or json output.")

    collection = MaudConverter().convert_file(input)
    if format == OutputFormat.json:
        text = json.dumps(collection, indent=2)
    else:
        text = yaml.safe_dump(collection, sort_keys=False)

    if output is not None:
        output.write_text(text)
    else:
        typer.echo(text)


def _read_seeds(path: Path) -> list[dict]:
    """Read seed structures: one per line, ``structure[<TAB>name[<TAB>id]]``.

    Blank lines and lines starting with ``#`` are skipped. ``-`` reads stdin.
    """
    import sys

    text = sys.stdin.read() if str(path) == "-" else path.read_text()
    seeds = []
    for line in text.splitlines():
        if not line.strip() or line.startswith("#"):
            continue
        fields = line.rstrip("\n").split("\t")
        seed = {"structure": fields[0].strip()}
        if len(fields) > 1 and fields[1].strip():
            seed["name"] = fields[1].strip()
        if len(fields) > 2 and fields[2].strip():
            seed["id"] = fields[2].strip()
        seeds.append(seed)
    return seeds


_GENERATORS_HELP = """Comma-separated generators to saturate under.

  stereo       stereo-agnostic parent, stereoisomers and racemates of a
               molecule; neutral atom, isotopes and ions of an element
  salt         cationic and anionic components of a salt
  protonation  uncharged parent and pH 7.3 major microspecies, linked by
               has_major_microspecies_at_pH7_3 (and conjugate_acid_of /
               conjugate_base_of or tautomer_of where one step apart)
  tautomer     RDKit-enumerated tautomers (off by default; grows fast)"""


@app.command()
def saturate(
    seeds: Path = typer.Argument(
        help="File of seed structures, one SMILES or InChI per line, optionally "
        "followed by a tab and a name and a tab and an id to use (e.g. CHEBI:16977). '-' for stdin.",
    ),
    generators: str = typer.Option(
        ",".join(DEFAULT_GENERATORS), "--generators", "-g", help=_GENERATORS_HELP,
    ),
    max_entities: int = typer.Option(
        100_000, "--max-entities", min=1, help="Stop expanding past this many entities.",
    ),
    max_rounds: Optional[int] = typer.Option(
        None, "--max-rounds", min=0, help="Stop this many generations from the seeds "
        "(default: run to fixpoint).",
    ),
    max_siblings: int = typer.Option(
        DEFAULT_MAX_SIBLINGS, "--max-siblings", min=1,
        help="The most stereoisomers to generate for one molecule.",
    ),
    workers: int = typer.Option(
        1, "--workers", "-w", min=1,
        help="Processes to use. Seeds are split into chunks saturated independently "
        "and merged; --max-entities then applies per chunk.",
    ),
    format: OutputFormat = typer.Option(
        OutputFormat.yaml, "--format", "-f", help="Output format.",
    ),
    output: Optional[Path] = typer.Option(
        None, "--output", "-o", help="Write to a file instead of stdout.",
    ),
    enrichers: Optional[str] = typer.Option(
        None, "--enrichers", "-e", help=_ENRICHER_HELP,
    ),
    chemont_source: Optional[Path] = typer.Option(
        None, "--chemont-source", help="Local ChemOnt labels source (see convert).",
    ),
    chemont_dictionary: Optional[Path] = typer.Option(
        None, "--chemont-dictionary", help="Local ChemOnt dictionary (see convert).",
    ),
):
    """Generate a closed, ChEBI-like entity graph from seed structures.

    Every seed, and every structure generated from it, is run through the
    generators until no new structure appears: e.g. L-alanine yields D-alanine,
    alanine, rac-alanine and the zwitterion of each. Structures reached by
    several routes are merged by id (InChIKey; zwitterions, which share their
    uncharged form's InChIKey, get chemrof:zwitterion-<InChIKey>).

    Examples:

        chemrof saturate seeds.tsv -o graph.yaml

        chemrof saturate seeds.tsv -f owl -o graph.owl --enrichers chebi

        echo "OC(=O)CC(O)(CC(O)=O)C(O)=O" | chemrof saturate - -g protonation
    """
    import logging

    from rdkit import RDLogger

    from chemrof.converter.saturate import (
        ALL_GENERATORS,
        SaturationStats,
        saturate as do_saturate,
        saturate_parallel,
    )

    RDLogger.DisableLog("rdApp.*")
    logging.basicConfig(level=logging.WARNING, format="%(levelname)s %(message)s")

    gens = [g.strip() for g in generators.split(",") if g.strip()]
    if set(gens) - set(ALL_GENERATORS):
        raise typer.BadParameter(f"unknown generators {sorted(set(gens) - set(ALL_GENERATORS))}; "
                                 f"choose from {', '.join(ALL_GENERATORS)}")
    kwargs = dict(
        generators=gens, max_entities=max_entities, max_rounds=max_rounds, max_siblings=max_siblings
    )
    stats = SaturationStats()
    seed_list = _read_seeds(seeds)
    if workers > 1:
        results = saturate_parallel(
            seed_list,
            workers,
            stats=stats,
            progress=lambda done, total: typer.echo(f"{done}/{total} seeds", err=True),
            **kwargs,
        )
    else:
        results = do_saturate(seed_list, stats=stats, **kwargs)
    if not results:
        raise typer.BadParameter("no parseable seed structures")

    _run_enrichers(results, _build_enrichers(enrichers, chemont_source, chemont_dictionary))
    _emit(results, format, output, workers)
    typer.echo(
        f"{stats.seeds} seeds -> {len(results)} entities in {stats.rounds} rounds"
        + (f"; {len(stats.failed)} seeds unparseable" if stats.failed else "")
        + ("; truncated at --max-entities" if stats.truncated else ""),
        err=True,
    )


_REACTION_ENRICHER_HELP = """Reaction-level enrichment sources.

Pass a comma-separated list. Available sources:

  equilibrator -- Estimate standard and physiological transformed Gibbs free
                  energies with eQuilibrator's component contribution method,
                  and fill is_balanced. Needs the optional 'thermo' extra, and
                  downloads a large compound cache on first use.

Example: --enrichers equilibrator"""


@app.command(name="enrich-reactions")
def enrich_reactions(
    input: Path = typer.Argument(
        help="A chemrof YAML or JSON file: a Collection, a list of entities, "
        "or a single Reaction.",
    ),
    enrichers: str = typer.Option(
        "equilibrator", "--enrichers", "-e", help=_REACTION_ENRICHER_HELP,
    ),
    p_h: float = typer.Option(
        7.5, "--p-h", help="pH to estimate at.",
    ),
    ionic_strength: float = typer.Option(
        0.25, "--ionic-strength", help="Ionic strength in mol/L.",
    ),
    p_mg: float = typer.Option(
        3.0,
        "--p-mg",
        help="Negative log of free Mg2+ activity. Use 14 for a magnesium-free "
        "solution.",
    ),
    temperature: float = typer.Option(
        298.15, "--temperature", help="Temperature in kelvin.",
    ),
    reversibility_index: bool = typer.Option(
        False,
        "--reversibility-index",
        help="Also estimate the reversibility index.",
    ),
    format: OutputFormat = typer.Option(
        OutputFormat.yaml, "--format", "-f", help="Output format (yaml or json).",
    ),
    output: Optional[Path] = typer.Option(
        None, "--output", "-o", help="Write to a file instead of stdout.",
    ),
):
    """Add thermodynamic estimates to the reactions in a chemrof document.

    Reactions must be written without balancing protons: the transformed
    ("primed") quantities absorb the proton contribution into the conditions, so
    an explicit H+ participant would be counted twice. Participants are resolved
    by their chemrof id -- an INCHIKEY: id is matched ignoring its protonation
    block, since eQuilibrator holds one compound per pseudoisomer group.

    Examples:

        chemrof enrich-reactions src/data/examples/valid/Collection-methionine_cycle_excerpt.yaml

        chemrof enrich-reactions reactions.yaml --p-h 7.0 --p-mg 14 --ionic-strength 0.1
    """
    if format == OutputFormat.owl:
        raise typer.BadParameter("enrich-reactions supports only yaml or json output.")

    from chemrof.converter.enrich_reactions import count_estimates, enrich_document

    names = [name.strip() for name in enrichers.split(",") if name.strip()]
    instances = []
    for name in names:
        kwargs = {}
        if name == "equilibrator":
            kwargs["include_reversibility_index"] = reversibility_index
        try:
            instances.append(get_reaction_enricher(name, **kwargs))
        except KeyError:
            raise typer.BadParameter(
                f"Unknown reaction enricher {name!r}. "
                f"Available: {list_reaction_enrichers()}"
            ) from None

    document = yaml.safe_load(input.read_text())
    context = ReactionEnrichmentContext(
        p_h=p_h,
        ionic_strength=ionic_strength,
        p_mg=p_mg,
        temperature=temperature,
    )
    document = enrich_document(document, instances, context)

    if format == OutputFormat.json:
        text = json.dumps(document, indent=2)
    else:
        text = yaml.safe_dump(document, sort_keys=False)

    if output is not None:
        output.write_text(text)
        typer.echo(
            f"Wrote {output} with {count_estimates(document)} thermodynamic estimate(s).",
            err=True,
        )
    else:
        typer.echo(text)


class ChemOntStoreFormat(str, Enum):
    duckdb = "duckdb"
    parquet = "parquet"


@app.command()
def prepare_chemont(
    enriched_tsv: Path = typer.Argument(
        help="Zenodo classyfire_dedup_inchikey_smiles.enriched.tsv.zst or TSV file.",
    ),
    dictionary_tsv: Path = typer.Argument(
        help="Zenodo chemont_dictionary.tsv file.",
    ),
    output: Path = typer.Argument(
        help="Output DuckDB file or Parquet directory.",
    ),
    format: ChemOntStoreFormat = typer.Option(
        ChemOntStoreFormat.duckdb,
        "--format",
        "-f",
        help="Storage format to create.",
    ),
    overwrite: bool = typer.Option(
        False,
        "--overwrite",
        help="Replace an existing output file.",
    ),
):
    """Prepare the ClassyFire/ChemOnt Zenodo table for fast local lookups."""
    if format == ChemOntStoreFormat.duckdb:
        path = build_chemont_duckdb(
            enriched_tsv,
            dictionary_tsv,
            output,
            overwrite=overwrite,
        )
        typer.echo(str(path))
        return

    labels_path, dictionary_path = build_chemont_parquet(
        enriched_tsv,
        dictionary_tsv,
        output,
        overwrite=overwrite,
    )
    typer.echo(str(labels_path))
    typer.echo(str(dictionary_path))


@app.command()
def prepare_chemont_from_zenodo(
    output: Path = typer.Argument(
        help="Output DuckDB file or Parquet directory.",
    ),
    format: ChemOntStoreFormat = typer.Option(
        ChemOntStoreFormat.duckdb,
        "--format",
        "-f",
        help="Storage format to create.",
    ),
    download_dir: Optional[Path] = typer.Option(
        None,
        "--download-dir",
        help="Directory for downloaded Zenodo files. Defaults to a temporary directory.",
    ),
    overwrite: bool = typer.Option(
        False,
        "--overwrite",
        help="Replace an existing output and re-download existing files.",
    ),
):
    """Download the ChemOnt Zenodo release and prepare a local lookup store."""
    if download_dir is None:
        with tempfile.TemporaryDirectory(prefix="chemrof-chemont-") as temp_dir:
            _prepare_downloaded_chemont(
                Path(temp_dir),
                output,
                format=format,
                overwrite=overwrite,
            )
        return

    _prepare_downloaded_chemont(
        download_dir,
        output,
        format=format,
        overwrite=overwrite,
    )


def _prepare_downloaded_chemont(
    download_dir: Path,
    output: Path,
    *,
    format: ChemOntStoreFormat,
    overwrite: bool,
) -> None:
    labels_path, dictionary_path = download_chemont_zenodo(
        download_dir,
        overwrite=overwrite,
    )
    if format == ChemOntStoreFormat.duckdb:
        path = build_chemont_duckdb(
            labels_path,
            dictionary_path,
            output,
            overwrite=overwrite,
        )
        typer.echo(str(path))
        return

    labels_parquet, dictionary_parquet = build_chemont_parquet(
        labels_path,
        dictionary_path,
        output,
        overwrite=overwrite,
    )
    typer.echo(str(labels_parquet))
    typer.echo(str(dictionary_parquet))


_DEFINITIONS_HELP = "Directory of grouping definition files named <Metaclass>-<name>.yaml."


@app.command(name="classify-groupings")
def classify_groupings(
    inputs: list[str] = typer.Argument(help="One or more SMILES strings."),
    definitions: Path = typer.Option(
        Path("src/data/examples/valid"), "--definitions", "-d", help=_DEFINITIONS_HELP,
    ),
):
    """List the grouping classes each molecule is a member of.

    Applies every declarative grouping definition (GroupingBySmarts,
    GroupingByGenusAndRangeRestriction, AcidAnionGroupingClass, ...) in the
    definitions directory to each input structure.

    Example:

        chemrof classify-groupings "CCCCCCCCCCCCCCCC(=O)O"
    """
    from chemrof.grouping.evaluate import GroupingRegistry

    registry = GroupingRegistry.from_directory(definitions)
    for smiles in inputs:
        for class_id in registry.classes():
            if registry.is_member(class_id, smiles):
                name = registry.definitions[class_id].get("name", "")
                typer.echo(f"{smiles}\t{class_id}\t{name}")


@app.command(name="check-groupings")
def check_groupings(
    definitions: Path = typer.Option(
        Path("src/data/examples/valid"), "--definitions", "-d", help=_DEFINITIONS_HELP,
    ),
    verbose: bool = typer.Option(False, "--verbose", "-v", help="Print every example, not only failures."),
):
    """Check grouping definitions against their classification examples.

    Each definition's classification_examples lists molecules with the expected
    membership outcome. Prints a summary and exits non-zero if any example fails
    (a recorded known_definition_disagreement that holds is not a failure).
    """
    from chemrof.grouping.evaluate import GroupingRegistry, check_examples

    rows = check_examples(GroupingRegistry.from_directory(definitions))
    for r in rows:
        if verbose or r["status"] == "FAIL":
            typer.echo(
                f"{r['status']}\t{r['class_id']}\t{r['class_name']}\t{r['example_entity']}\t"
                f"{r['example_name']}\texpected={r['expected_member']}\tgot={r['evaluated_member']}"
            )
    counts = {s: sum(1 for r in rows if r["status"] == s) for s in ("pass", "known_disagreement", "FAIL")}
    typer.echo(f"{len(rows)} examples: {counts['pass']} pass, "
               f"{counts['known_disagreement']} known disagreements, {counts['FAIL']} fail")
    if counts["FAIL"]:
        raise typer.Exit(code=1)


@app.command(name="check-invariance")
def check_invariance(
    definitions: Path = typer.Option(
        Path("src/data/examples/valid"), "--definitions", "-d", help=_DEFINITIONS_HELP,
    ),
    grouping: Optional[list[str]] = typer.Option(
        None, "--grouping", "-g", help="Check only this grouping class (repeatable).",
    ),
    variants: Optional[str] = typer.Option(
        None, "--variants",
        help="Comma-separated variant kinds: renumber, kekule, aromatic, random_smiles, explicit_h, resonance, inchi.",
    ),
    n: Optional[int] = typer.Option(None, "--n", help="Random renumberings and random SMILES per molecule."),
    seed: Optional[int] = typer.Option(None, "--seed", help="Seed for the random variants."),
    sample: Optional[int] = typer.Option(
        None, "--sample", help="Check a reproducible sample of this many examples (default: all).",
    ),
    config: Optional[Path] = typer.Option(
        None, "--config", "-c",
        help="Config file whose 'invariance:' section sets the defaults (default: ./config.yaml if present).",
    ),
    verbose: bool = typer.Option(False, "--verbose", "-v", help="Print every variant, not only failures."),
):
    """Check that grouping verdicts do not depend on how a molecule is written.

    Each classification example is rewritten (atoms renumbered, Kekulé and aromatic
    forms, random-rooted SMILES, explicit hydrogens, InChI round trip) and the
    verdict on each variant is compared with the verdict on the original. Prints
    one line per failure (grouping, molecule, variant, both verdicts) and a summary
    by variant kind. Exits non-zero on a failure; InChI round-trip failures are
    reported apart (weak_fail) and do not count, since InChI normalises tautomers
    and charges.

    Example:

        chemrof check-invariance --grouping CHEBI:33853 --variants kekule,explicit_h
    """
    from collections import Counter

    from rdkit import RDLogger

    from chemrof.grouping.evaluate import GroupingRegistry
    from chemrof.grouping.invariance import InvarianceConfig, check_invariance as run_check

    RDLogger.DisableLog("rdApp.*")  # InChI round trips warn about every lost stereocentre
    if config is None and Path("config.yaml").exists():
        config = Path("config.yaml")
    settings = InvarianceConfig.load(
        config, n=n, seed=seed, variants=tuple(variants.split(",")) if variants else None,
    )
    registry = GroupingRegistry.from_directory(definitions, cache=False)
    unknown = set(grouping or []) - set(registry.definitions)
    if unknown:
        raise typer.BadParameter(f"no grouping definition for {', '.join(sorted(unknown))}")
    rows = run_check(registry, settings, set(grouping) if grouping else None, sample)
    for r in rows:
        if verbose or r["status"] != "pass":
            typer.echo(
                f"{r['status']}\t{r['class_id']}\t{r['class_name']}\t{r['example_entity']}\t"
                f"{r['example_name']}\t{r['variant']}\toriginal={r['original_member']}\t"
                f"variant={r['variant_member']}\t{r['variant_smiles']}"
            )
    statuses = ("pass", "FAIL", "weak_fail", "expected_fail")
    by_kind = Counter((r["variant_kind"], r["status"]) for r in rows)
    typer.echo("variant\t" + "\t".join(statuses))
    for kind in settings.variants:
        typer.echo(kind + "\t" + "\t".join(str(by_kind[(kind, s)]) for s in statuses))
    totals = Counter(r["status"] for r in rows)
    examples = len({(r["class_id"], r["example_entity"], r["smiles"]) for r in rows})
    typer.echo(f"{len(rows)} variants of {examples} examples: " + ", ".join(f"{totals[s]} {s}" for s in statuses))
    if totals["FAIL"]:
        raise typer.Exit(code=1)


# ---------------------------------------------------------------------------
# Upstream findings (src/docs/upstream-findings.md)
# ---------------------------------------------------------------------------

findings_app = typer.Typer(help="Record, check and render errors found in upstream resources.", no_args_is_help=True)
app.add_typer(findings_app, name="findings")

_IDENTIFIER_CONFIG_OPT = typer.Option(
    None, "--config", "-c",
    help="Config file whose 'identifiers:' section sets the identifier policy "
         "(default: ./config.yaml if present, else built-in defaults).",
)


def _identifier_policy(config: Optional[Path], **overrides):
    """The identifier policy from *config*, or ./config.yaml if present, else the defaults."""
    from chemrof.identifier_policy import IdentifierPolicy

    if config is None and Path("config.yaml").exists():
        config = Path("config.yaml")
    return IdentifierPolicy.load(config, **overrides)


_FINDINGS_DIR_OPT = typer.Option(Path("src/data/findings"), "--findings-dir", help="Directory of <resource>.tsv findings files.")
_POLICY_OPT = typer.Option(Path("src/data/findings/policy.yaml"), "--policy", help="Findings policy file.")


@findings_app.command("validate")
def findings_validate(findings_dir: Path = _FINDINGS_DIR_OPT, policy_path: Path = _POLICY_OPT):
    """Check every findings file against the schema and the policy (IDs, enums, KGCL).

    Exits non-zero if any finding has a problem.
    """
    from chemrof.findings.model import FindingsPolicy, load_all, validate_directory

    policy = FindingsPolicy.load(policy_path)
    problems = validate_directory(findings_dir, policy)
    for p in problems:
        typer.echo(p, err=True)
    typer.echo(f"{len(load_all(findings_dir, policy))} findings, {len(problems)} problems")
    if problems:
        raise typer.Exit(code=1)


@findings_app.command("ids")
def findings_ids(findings_dir: Path = _FINDINGS_DIR_OPT, policy_path: Path = _POLICY_OPT):
    """Compute or refresh finding_id for every finding, and rewrite the files sorted."""
    from chemrof.findings.model import FindingsPolicy, findings_files, read_findings, refresh_ids, write_findings

    policy = FindingsPolicy.load(policy_path)
    for resource, path in findings_files(findings_dir, policy).items():
        findings = read_findings(path, policy)
        changed = refresh_ids(findings, policy)
        write_findings(path, findings, policy)
        typer.echo(f"{path}: {len(findings)} findings, {changed} IDs set")


@findings_app.command("kgcl")
def findings_kgcl(
    findings_dir: Path = _FINDINGS_DIR_OPT,
    policy_path: Path = _POLICY_OPT,
    output_dir: Optional[Path] = typer.Option(None, "--output-dir", "-o", help="Default: the policy's kgcl.output_dir."),
):
    """Render open findings to KGCL change-request files, one per resource and topic."""
    from chemrof.findings.kgcl import render_all
    from chemrof.findings.model import FindingsPolicy, load_all

    policy = FindingsPolicy.load(policy_path)
    written, removed = render_all(load_all(findings_dir, policy), policy,
                                  output_dir or Path(policy.kgcl.output_dir), findings_dir)
    for path in written:
        typer.echo(f"wrote {path}")
    for path in removed:
        typer.echo(f"removed {path}")


@findings_app.command("summary")
def findings_summary(
    findings_dir: Path = _FINDINGS_DIR_OPT,
    policy_path: Path = _POLICY_OPT,
    by: str = typer.Option("resource,defect_type,report_status", "--by", help="Comma-separated fields to count by."),
):
    """Count findings by resource x defect type x report status (or other fields)."""
    from chemrof.findings.model import FindingsPolicy, load_all, summarize

    policy = FindingsPolicy.load(policy_path)
    fields = tuple(by.split(","))
    counts = summarize(load_all(findings_dir, policy), fields)
    typer.echo("\t".join([*fields, "count"]))
    for key, n in sorted(counts.items()):
        typer.echo("\t".join([*key, str(n)]))
    typer.echo("\t".join(["total", *[""] * (len(fields) - 1), str(sum(counts.values()))]))


@findings_app.command("detect-groupings")
def findings_detect_groupings(
    definitions: Path = typer.Option(Path("src/data/examples/valid"), "--definitions", "-d", help=_DEFINITIONS_HELP),
    chebi_db: Optional[Path] = typer.Option(
        None, "--chebi-db", help="semsql ChEBI database; re-checks that each is_a is still missing."),
    verified: Optional[str] = typer.Option(
        None, "--verified", help="Date (YYYY-MM-DD) ChEBI was last checked; required without --chebi-db."),
    findings_dir: Path = _FINDINGS_DIR_OPT,
    policy_path: Path = _POLICY_OPT,
    link: bool = typer.Option(True, "--link/--no-link", help="Write upstream_finding into the definition files."),
    config: Optional[Path] = _IDENTIFIER_CONFIG_OPT,
):
    """Turn grouping-definition disagreements into SUSPECTED MISSING_IS_A findings.

    A classification example that ChEBI does not place in a class, but whose structure
    the class's definition accepts, becomes a finding. With --chebi-db each one is
    re-checked against that ChEBI build (and verified is today). Classes the policy excludes are
    skipped. Findings are merged into the resource's TSV by ID, keeping report status and
    other fields people set. With --link, each known_definition_disagreement is linked to
    the finding that explains it. Each finding's detected_by names the definition and its
    content hash under the identifier policy (see grouping-id).
    """
    from datetime import date

    from chemrof.findings.detect import grouping_missing_is_a, link_examples, semsql_is_a_checker
    from chemrof.findings.model import FindingsPolicy, load_all, merge, read_findings, write_findings
    from chemrof.grouping.evaluate import GroupingRegistry

    if chebi_db is None and verified is None:
        raise typer.BadParameter("give --chebi-db to re-check ChEBI, or --verified with the date it was checked")
    policy = FindingsPolicy.load(policy_path)
    is_a = semsql_is_a_checker(chebi_db) if chebi_db else None
    checked = date.fromisoformat(verified) if verified else date.today()
    new = grouping_missing_is_a(GroupingRegistry.from_directory(definitions), policy, checked, is_a,
                                _identifier_policy(config))
    path = findings_dir / f"{policy.detectors.grouping_missing_is_a.resource}.tsv"
    existing = read_findings(path, policy) if path.exists() else []
    merged, added, updated = merge(existing, new, policy)
    write_findings(path, merged, policy)
    typer.echo(f"{len(new)} findings detected: {added} new, {updated} updated, in {path}")
    if link:
        typer.echo(f"{link_examples(definitions, load_all(findings_dir, policy))} classification examples linked")


labels_app = typer.Typer(help="Check reviewed class membership labels.", no_args_is_help=True)
app.add_typer(labels_app, name="labels")


@labels_app.command("validate")
def labels_validate(policy_path: Path = typer.Option(
        Path("src/data/reviewed_labels/policy.yaml"), "--policy", help="Reviewed-label policy file; names the label file."),
        config: Path = typer.Option(Path("config.yaml"), "--config", "-c", help="Config file with the 'conventions:' section.")):
    """Check the reviewed labels against the schema, the policy and the convention settings. Exits non-zero on a problem."""
    from chemrof.charge_scope import read_scopes
    from chemrof.conventions import ConventionSettings
    from chemrof.reviewed_labels import LabelPolicy, derive, read_answers, read_labels, validate_answers, validate_labels

    policy = LabelPolicy.load(policy_path)
    rows, answers = read_labels(policy.labels), read_answers(policy.answers)
    problems = validate_labels(rows, policy) + validate_answers(answers, policy)
    if derive(rows, answers, ConventionSettings.load(config), read_scopes(policy.charge_scopes, policy.salt_scopes)) != rows:
        problems.append(f"resolved verdicts do not match the conventions in {config}; run `chemrof labels derive`")
    for p in problems:
        typer.echo(p, err=True)
    typer.echo(f"{len(rows)} labels, {len(problems)} problems")
    if problems:
        raise typer.Exit(code=1)


@labels_app.command("derive")
def labels_derive(policy_path: Path = typer.Option(
        Path("src/data/reviewed_labels/policy.yaml"), "--policy", help="Reviewed-label policy file; names the label file."),
        config: Path = typer.Option(Path("config.yaml"), "--config", "-c", help="Config file with the 'conventions:' section.")):
    """Re-derive every resolved verdict from the convention settings. Run after changing one."""
    from collections import Counter

    from chemrof.charge_scope import read_scopes
    from chemrof.conventions import ConventionSettings
    from chemrof.reviewed_labels import LabelPolicy, derive, read_answers, read_labels, write_labels

    policy = LabelPolicy.load(policy_path)
    rows = derive(read_labels(policy.labels), read_answers(policy.answers), ConventionSettings.load(config), read_scopes(policy.charge_scopes, policy.salt_scopes))
    write_labels(policy.labels, rows)
    typer.echo(", ".join(f"{k} {v}" for k, v in sorted(Counter(r["resolved_verdict"] for r in rows).items())))


@labels_app.command("disagreements")
def labels_disagreements(policy_path: Path = typer.Option(
        Path("src/data/reviewed_labels/policy.yaml"), "--policy", help="Reviewed-label policy file; names the label file."),
        config: Path = typer.Option(Path("config.yaml"), "--config", "-c", help="Config file with the 'conventions:' section."),
        definitions: Path = typer.Option(Path("src/data/examples/valid"), "--definitions", "-d", help=_DEFINITIONS_HELP)):
    """List every reviewed label that the current definitions contradict. Run after changing a definition or a label."""
    from collections import Counter

    from chemrof.conventions import ConventionSettings
    from chemrof.grouping.evaluate import GroupingRegistry
    from chemrof.reviewed_labels import LabelPolicy, disagreements, judged_structures, read_answers, read_labels, write_disagreements

    policy = LabelPolicy.load(policy_path)
    judged = judged_structures(read_answers(policy.answers), ConventionSettings.load(config))
    rows = disagreements(read_labels(policy.labels), judged, GroupingRegistry.from_directory(definitions), policy)
    write_disagreements(policy.disagreements, rows)
    counts = Counter((r["resolved_verdict"], r["handling"]) for r in rows)
    typer.echo(f"{len(rows)} labels contradicted in {len({r['class_id'] for r in rows})} classes: " + ", ".join(f"reviewed {v} {h} {n}" for (v, h), n in sorted(counts.items())))


@app.command(name="grouping-id")
def grouping_id(
    definitions: Path = typer.Option(
        Path("src/data/examples/valid"), "--definitions", "-d", help=_DEFINITIONS_HELP,
    ),
    config: Optional[Path] = _IDENTIFIER_CONFIG_OPT,
    references: Optional[str] = typer.Option(
        None, "--references", "-r", help="Override grouping.references: 'id' or 'hash' (Merkle).",
    ),
    id_mode: Optional[str] = typer.Option(
        None, "--id-mode", help="Override grouping.id_mode: 'stable_id' or 'hash_as_id'.",
    ),
    hash_length: Optional[int] = typer.Option(None, "--hash-length", help="Override grouping.hash.length."),
    canonical: bool = typer.Option(False, "--canonical", help="Also print the canonical form that is hashed."),
    only: Optional[list[str]] = typer.Option(None, "--only", help="Restrict output to these class ids."),
):
    """Print the definition hash and policy-assigned id of each grouping definition.

    Columns: id, name, definition hash, assigned id (and the canonical form with
    --canonical). Every identifier choice comes from the identifier policy; see
    docs/identifiers.md.

    Example:

        chemrof grouping-id --only CHEBI:15889
    """
    from chemrof.grouping.evaluate import load_definitions
    from chemrof.grouping.identifier import assigned_id, canonical_forms, grouping_ids

    policy = _identifier_policy(config, **{
        "grouping.references": references,
        "grouping.id_mode": id_mode,
        "grouping.hash.length": hash_length,
    })
    defs = load_definitions(definitions)
    hashes = grouping_ids(defs, policy)
    forms = canonical_forms(defs, policy) if canonical else {}
    for d in defs:
        if only and d["id"] not in only:
            continue
        row = [d["id"], d.get("name", ""), hashes[d["id"]], assigned_id(d["id"], hashes[d["id"]], policy)]
        if canonical:
            row.append(json.dumps(forms[d["id"]], sort_keys=True, separators=(",", ":")))
        typer.echo("\t".join(row))


@app.command(name="add")
def add(
    structures: Optional[list[str]] = typer.Argument(
        None, help="SMILES, InChI or molfile paths. Omit and use --input for a batch."),
    input_file: Optional[Path] = typer.Option(
        None, "--input", "-i",
        help="TSV with a header: 'label' and 'structure' (SMILES, InChI, or a molfile path "
             "relative to the TSV); other columns ignored."),
    reference: Path = typer.Option(
        ..., "--reference", "-r",
        help="Directory of ChEBI flat files (compounds, structures, chemical_data, relation .tsv.gz) "
             "to check duplicates and place against."),
    exclude: Optional[Path] = typer.Option(
        None, "--exclude", help="File of ChEBI ids (one per line) to drop from the reference."),
    config: Optional[Path] = typer.Option(
        None, "--config", "-c",
        help="Config file whose 'add:' and 'identifiers:' sections set the policies "
             "(default: ./config.yaml if present, else built-in defaults)."),
    llm: Optional[bool] = typer.Option(
        None, "--llm/--no-llm", help="Override add.llm.enabled (LLM-proposed name and definition)."),
    output: Optional[Path] = typer.Option(None, "--output", "-o", help="Write YAML here instead of stdout."),
):
    """Propose a ChEMROF record for each new structure.

    Validates the structure, computes its descriptors, generates related forms,
    checks it and its forms for duplicates by InChIKey, assigns an id through
    the identifier policy, places it (grouping definitions and similarity-voted
    parents), names it and drafts a definition.

    Example:

        chemrof add "CCC(=O)[O-]" -r chebi/flat_files
    """
    from chemrof.add.llm import AnthropicLLM
    from chemrof.add.pipeline import add_structure
    from chemrof.add.policy import AddPolicy
    from chemrof.add.reference import ReferenceSet
    from chemrof.grouping.evaluate import GroupingRegistry
    from chemrof.identifier_policy import IdentifierPolicy

    if config is None and Path("config.yaml").exists():
        config = Path("config.yaml")
    policy = AddPolicy.load(config, **{"llm.enabled": llm})
    idp = IdentifierPolicy.load(config)
    items: list[tuple[str, str]] = [(s, s) for s in structures or []]
    if input_file is not None:
        import csv

        with open(input_file) as fh:
            for row in csv.DictReader(fh, delimiter="\t"):
                structure = row.get("structure") or row["smiles"]
                if (input_file.parent / structure).is_file():
                    structure = str(input_file.parent / structure)
                items.append((row["label"], structure))
    if not items:
        raise typer.BadParameter("give structures as arguments or with --input")
    excluded = Path(exclude).read_text().split() if exclude else []
    ref = ReferenceSet.from_chebi_flat_files(reference, exclude=excluded)
    registry = GroupingRegistry.from_directory(Path(policy.groupings)) if policy.groupings else None
    client = AnthropicLLM(policy.llm) if policy.llm.enabled else None
    records = []
    for label, structure in items:
        record = {"label": label, **add_structure(structure, ref, policy, idp, registry, client)}
        records.append(record)
        typer.echo(f"{label}\t{record['status']}\t{record['entity'].get('id')}\t{record['name']}", err=True)
    text = yaml.safe_dump(records, sort_keys=False, allow_unicode=True)
    if output:
        output.write_text(text)
    else:
        typer.echo(text)
