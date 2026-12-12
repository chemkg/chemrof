"""Write the coverage table (coverage.md) from benchmark.tsv and the definitions.

    uv run python chebi-scratch/groupings/report.py src/data/examples/valid \
        chebi-scratch/groupings/benchmark.tsv > chebi-scratch/groupings/coverage.md

Tier and OWL rendering come from the metaclass annotations in the schema
(``definition_tier``, ``owl_rendering``). The verdict is "fits" when recall
against ChEBI is at least 0.9 and "fits, with gaps" otherwise, unless overridden
below by a judgement from the hand audit described in README.md.
"""

import csv
import sys
from pathlib import Path

import yaml

from chemrof.grouping.evaluate import load_definitions, metaclass_of

SCHEMA = Path(__file__).parents[2] / "src" / "chemrof" / "schema" / "chemrof.yaml"

VERDICTS = {
    "CHEBI:25409": ("did not fit", "ChEBI's definition is biogenetic (derived from a C10 terpene, carbons may be lost or rearranged); a carbon-count proxy is wrong both ways (audit 6/6 definition errors)."),
    "CHEBI:26935": ("did not fit", "Apocarotenoids and other degraded tetraterpenoids (crocetin, bixin) lose carbons; needs a biogenetic or skeleton-similarity criterion."),
    "CHEBI:35187": ("approximate", "C10 hydrocarbon proxy; non-isoprenoid C10 hydrocarbons (3,6-dimethyloctane, sec-butylbenzene) are false positives."),
    "CHEBI:35189": ("approximate", "C15 hydrocarbon proxy; pentadecane and other non-isoprenoid C15 hydrocarbons are false positives."),
    "CHEBI:3098": ("approximate", "Bile-acid conjugates (glycine/taurine) and steroid glucuronides are false positives; would need 'carboxy group on the side chain' (a positional differentia)."),
    "CHEBI:35381": ("fits, with gaps", "Amino sugars, deoxy sugars and other monosaccharide derivatives in ChEBI's class are missed; several ChEBI members are not sugars at all."),
    "CHEBI:18133": ("fits, with gaps", "As monosaccharide; methylated and deoxy hexoses change the carbon count."),
    "CHEBI:25901": ("fits, with gaps", "As monosaccharide."),
    "CHEBI:46874": ("fits, with gaps", "ChEBI includes N-acyl and lactam (5-oxoproline) esters; the definition requires a free amine. Fixable by a looser amine SMARTS."),
    "CHEBI:23636": ("fits, convention", "Definition says 2'-deoxy; ChEBI uses 'deoxy' for any position (3'-, 5'-deoxy). All sampled false positives are 2'-deoxy nucleosides ChEBI did not classify."),
    "CHEBI:17188": ("fits, with gaps", "Misses come from ChEBI mis-assertions (2'- and 3'-monophosphates under 5'-monophosphate) and oxo sugars."),
    "CHEBI:23824": ("fits, convention", "ChEBI counts phenolic OH in some diols/triols and not others; the definition counts any OH on carbon."),
    "CHEBI:27136": ("fits, convention", "As diol."),
    "CHEBI:59554": ("fits, convention", "ChEBI chain-length classes count main-chain or tail carbons inconsistently, and include dicarboxylic acids."),
    "CHEBI:26666": ("fits, convention", "As medium-chain fatty acid (ChEBI: 'fewer than six carbons in the tail')."),
    "CHEBI:27283": ("fits, convention", "As medium-chain fatty acid; ChEBI files C22 acids under both long- and very long-chain."),
    "CHEBI:37022": ("fits, with gaps", "Carbamates and amides are under amino-acid anion in ChEBI; 5-oxoprolinate has no amine."),
    "CHEBI:33558": ("fits, with gaps", "As amino-acid anion; N-hydroxy amino acids are missed (amine SMARTS excludes N-O)."),
    "CHEBI:24632": ("fits", "Recall is low because ChEBI files some alcohols, ethers and aldehydes under hydrocarbon."),
    "CHEBI:15889": ("fits", "Sterol recall rose from 0.33 to 0.88 after dropping a heteroatom restriction (oxysterols, sterol acids)."),
}


def owl_rendering(schema: dict, metaclass: str) -> str:
    ann = schema["classes"][metaclass].get("annotations", {})
    return ann.get("owl_rendering", ""), ann.get("definition_tier", "")


def main():
    definitions, tsv = Path(sys.argv[1]), Path(sys.argv[2])
    schema = yaml.safe_load(SCHEMA.read_text())
    defs = {d["id"]: d for d in load_definitions(definitions)}
    rows = list(csv.DictReader(open(tsv), delimiter="\t"))
    print("| ChEBI class | metaclass | tier | OWL | ChEBI members | recall | precision vs ChEBI | verdict | notes |")
    print("|---|---|---|---|---|---|---|---|---|")
    for r in sorted(rows, key=lambda r: r["name"].lower()):
        d = defs[r["class_id"]]
        meta = metaclass_of(d)
        owl, tier = owl_rendering(schema, meta)
        verdict, note = VERDICTS.get(
            r["class_id"], ("fits" if float(r["recall"]) >= 0.9 else "fits, with gaps", "")
        )
        print(f"| {r['class_id']} {r['name']} | {meta} | {tier} | {owl} | {r['chebi_members']} | "
              f"{r['recall']} | {r['est_precision']} | {verdict} | {note} |")


if __name__ == "__main__":
    main()
