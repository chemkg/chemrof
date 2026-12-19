# Blind test: could ChEMROF add new leaf entries if ChEBI went away?

`chemrof add` (prototype, this branch) was given only the structures of 22
entries that ChEBI curators added between release 250 (March 2026) and
release 258 (December 2026). It checked them and placed them against ChEBI 250
alone. Its records were then scored against what the curators actually wrote
in release 258.

**Short answer.** The mechanical half is close to ready. Structure handling,
descriptors, duplicate checks, form generation and ids all worked with no
human input. The duplicate check found a genuine ChEBI error that the curators
fixed in this same batch. The curatorial half is not ready. Parent placement
was fully right for about half of the entries and had at least one wrong
proposal for most of the rest. Names were right for about half (with an LLM
step); the other half were new trade or ISO names that cannot be derived from a
structure. Definitions read well when the genus was right. Today a human would
still have to review placement and naming for every entry. Review would be
fast, though: the record proposes forms, ids, a duplicate verdict and a
definition draft, and the reviewer mostly confirms them.

## How the entries were chosen

- Reference ("the world before"): ChEBI flat files, **release 250**
  (2026-03-12, `archive/rel250/flat_files`). The ChEBI 2.0 flat files have no
  creation date, so "new" means *absent from rel250 but present in rel258*
  (the current `flat_files/`, 2026-12-04). That is the same as choosing by
  highest id, except that it also catches a few re-added old ids.
- Pool: 3-star entries with a structure and no R-group: **78 entries**
  (`pool.tsv`, built by `select_entries.py`). Only 87 3-star entries of any
  kind were added in those nine months. Most are status SUBMITTED, not yet
  CHECKED.
- I chose 22 by hand to spread across kinds (`CHOSEN` in `select_entries.py`,
  output in `test_entries.tsv`):
  - lipid anions: resolvin E3(1−), an HpEPE anion, eoxin D4(1−);
  - an acyl-CoA: trans-geranoyl-CoA;
  - amino-acid derivatives: L-thiocystine, Nα-acetyl-L-arginine zwitterion;
  - a peptide drug: oprozomib;
  - a sugar derivative: glycitein 4'-O-glucuronide(1−);
  - natural products: sparsomycin, flupyropen;
  - drug stereoisomers and salts: (S,S)-darolutamide, (S)-oxprenolol,
    (S)-oxprenolol hydrochloride, (S)-rebamipide, cychlorphine;
  - acids and bases where the pH 7.3 form matters: bromoacetic acid,
    N-β-alanyldopamine quinone(1+);
  - Rhea participants: 2-bromoethanol, N-acetyldopamine quinone, and T19;
  - a pesticide: metoxypropaziflam;
  - an E/Z isomer: (E)-nitrofurazone;
  - a small heterocycle: 2-ethyl-1H-imidazole.
- The window had no plain sugars and no plain amino acids or peptides; ChEBI
  did not add any. The only sugar is a glucuronide.

## Leakage controls

- The pipeline's only input is `blind_input.tsv`: an opaque label (T01–T22)
  and the path to ChEBI's molfile for that entry. The molfile name lines are
  empty, so there are no ChEBI ids, names, parents, definitions or links.
- Reference data is rel250, which predates every test entry. `exclude.txt`
  also drops the test ids and every form ChEBI linked to them that is new
  since rel250. None of these are in rel250 anyway, so the file only documents
  intent. Old linked forms, such as the neutral acid resolvin E3, stay in:
  they existed when the curator made the new entry.
- Truth (rel258 names, parents, links and definitions, plus Rhea's
  `chebi_pH7_3_mapping.tsv` of November 2026) is read only by `compare.py`.
- Remaining leak: the LLM step may know some of these molecules from its
  training data. It recognised oprozomib, sparsomycin, darolutamide and
  oxprenolol, and once said "ChEBI lists it as …". So the LLM name scores are
  an upper bound for well-known drugs and natural products. They are a fair
  score for the ISO pesticide names, which it did not know.

## The prototype: `chemrof add`

```
chemrof add "CCC(=O)[O-]" -r <chebi flat-file dir>          # one structure
chemrof add -i blind_input.tsv -r data/rel250 --exclude exclude.txt [--llm|--no-llm] -c config.yaml -o records.yaml
```

Code is in `src/chemrof/add/`: `policy.py`, `reference.py`, `pipeline.py`
and `llm.py`. The CLI is in `src/chemrof/cli/main.py`. Tests are in
`tests/test_add.py` (pytest, including a CLI test on a miniature ChEBI) plus
doctests. Every choice is in the new `add:` section of `config.yaml`:
generators, rounds, stereoisomer cap, fingerprint, neighbour count and
thresholds, charge and fragment matching, stereo-parent rules, duplicate
scope, LLM model and key, groupings directory and namer order. Ids come from
the `identifiers:` policy (`IdentifierPolicy.molecule_curie`), never from code.

Steps for each structure:

1. **Read and sanitise.** Reads SMILES, InChI or a molfile and records the
   MolVS validation messages. The structure is kept as drawn. RDKit's
   normaliser was dropped because it redraws sulfoxides as `[S+][O-]`, which
   the saturate code then read as a zwitterion (sparsomycin, T08).
2. **Descriptors.** Formula, average and monoisotopic mass, charge, InChI,
   InChIKey, canonical SMILES and zwitterion status, via the existing
   `ChemConverter`.
3. **Forms.** The existing saturate generators (`stereo`, `salt`,
   `protonation`; `tautomer` available), one round. A multi-fragment input
   (ChEBI draws hydrochlorides as `B.Cl`, not as ions) also seeds each
   fragment, so salt components and their forms appear.
4. **Duplicates.** The input and every generated form are looked up in the
   reference by full InChIKey and by first block. Each hit gets a verdict:
   - exact duplicate;
   - same InChIKey but a different structure (zwitterion or tautomer twin);
   - stereo-agnostic form;
   - stereoisomer;
   - protonation variant.
5. **Ids.** `chemrof.inchikey:<KEY>`, with a `.zwitterion` or `.racemate`
   qualifier where the policy says so. An exact duplicate keeps the existing id
   and gets status `duplicate`.
6. **Placement.** Two separate sources:
   - all 121 grouping definitions, evaluated and reduced to the most specific
     classes;
   - **parents voted by neighbours**: the 10 most similar 3-star reference
     molecules (Morgan r=2, 2048 bits, Tanimoto ≥ 0.35) with the same charge
     sign and fragment count. Each votes for its own is_a parents, weighted by
     similarity². A parent needs ≥ 25 % of the vote, at most 3 are kept, and
     redundant ancestors are dropped.

   If a stereo-agnostic form of the input exists, it becomes the only parent,
   as in ChEBI.
7. **Names.** Tried in order (configurable):
   - the reference name, for an exact duplicate;
   - a name derived from a named relative (conjugate acid or base, stereo
     parent, zwitterion partner), using the existing `derive_names` and
     `stereo_name`;
   - the LLM proposal;
   - an IUPAC name from openclatura.

   All candidates are kept in the record.
8. **Definition.** A deterministic genus–differentia template (conjugate
   base/acid of X; zwitterion of X; X with S configuration; otherwise "A
   <genus> that is also …"). Optionally, the LLM also drafts one from the
   same context: computed name candidates, proposed parents, grouping classes
   and neighbour names.

The LLM step is wired to the Anthropic Messages API (`claude-sonnet-5-5`) and
is off by default. `ANTHROPIC_API_KEY` in this environment returns 401, so
`config_llm.yaml` points `api_key_env` at `CMUNGALL_ANTHROPIC_API_KEY`. The
run made 44 calls. LLM output is not deterministic: two runs gave T04 and T14
different names.

A full run of 22 entries takes about 45 s without the LLM, most of it loading
and fingerprinting rel250.

## Results

| | |
|---|---|
| structures read | 22/22 from molfile (the SMILES of T08 and a reference entry cannot be kekulised by RDKit; the molfile can) |
| exact duplicates flagged | 1 (T02). It was a real ChEBI error, see below |
| ChEBI form links recovered (conjugate acid/base, enantiomer, tautomer, has part; both directions) | **24 / 28** |
| pH 7.3 major microspecies vs Rhea's mapping | 3 / 3 agree (only 3 test entries are in Rhea's mapping) |
| entries with ≥1 exact ChEBI parent proposed | **13 / 22** (best per entry: 13 exact, 3 more specific, 1 more general, 3 wrong, 2 none) |
| all proposed parents | 14 exact, 3 more specific, 2 more general, 13 not ChEBI's |
| ChEBI parents hit (exactly or by a proposal below them) | 17 / 49 |
| grouping memberships entailed by ChEBI's own classification | 66 / 122 (most of the rest are true but unasserted, see below) |
| names identical to ChEBI's | 4 / 22 deterministic only; **12 / 22** with the LLM (3 more are equivalent spellings) |

The two main placement thresholds were swept without the LLM
(`sweep/summary.txt`; configs in `sweep/`).

| min stars | min Tanimoto | entries with exact parent | exact / not-ChEBI proposals |
|---|---|---|---|
| 3 | 0.35 (default) | 13 | 14 / 13 |
| 3 | 0.25 | 15 | 16 / 14 |
| 2 | 0.35 | **14** | **16 / 8** |
| 2 | 0.25 | 14 | 16 / 10 |

Letting 2-star entries vote is better on both counts: more exact parents and
fewer wrong ones, mainly because small molecules then get neighbours. I left
the default at 3 stars / 0.35 because 22 entries is too few to retune on.
`neighbours.min_stars: 2` is the first setting to try on a larger test.

### Per-entry comparison

Key: ✓ = ChEBI's own parent; ↓ = more specific than ChEBI's parent; ↑ = more
general; ✗ = not ChEBI's. My notes on chemical correctness are in *italics*.
Names in the "name" column come from the default namer chain with the LLM on.
Full detail is in `records.comparison.tsv`, and the records themselves are in
`records.yaml` (LLM) and `records_nollm.yaml`.

| # | ChEBI entry | duplicate check | forms (ChEBI links recovered) | proposed parents vs ChEBI | name | definition (LLM) |
|---|---|---|---|---|---|---|
| T01 | CHEBI:747565 resolvin E3(1−) | new; acid resolvin E3 (CHEBI:138477) found as its conjugate acid | 2/2 | dihydroxyicosatetraenoate ↓ *(wrong: it is a pentaenoate)*; docosanoid anion ✗. ChEBI: hydroxy PUFA anion | resolvin E3(1-) ✓ (derived) | right pattern, wrong genus |
| T02 | CHEBI:747450 trans-geranoyl-CoA | **flagged exact duplicate of CHEBI:15523 "cis-geranoyl-CoA"**, plus stereo variant CHEBI:80509 "trans-Geranyl-CoA" | n/a | 2-enoyl-CoA ↑ (ChEBI: trans-2-enoyl-CoA) | took the duplicate's name *(wrong, because the duplicate was wrong)* | good |
| T03 | CHEBI:747570 18R-HpEPE(1−) | new; acid found | 2/2 | hydroperoxyicosapentaenoate ✓; HPETE anion ✗ | "…icosapentaenoic acid(1-)" (derived); LLM: "18(R)-HPEPE(1−)". ChEBI: "…icosapentaenoate" | HPETE genus wrong |
| T04 | CHEBI:760776 L-thiocystine | new | ChEBI has none; 5 generated | L-cysteine derivative ✓; non-proteinogenic L-α-amino acid ✗ *(true)*; cystine ✗ *(wrong)*. Missed organic trisulfide | "3,3'-trisulfanediylbis(L-alanine)" / "L-cystine trisulfide" | **better than ChEBI's** "The L-enantiomer of … thiocystine" |
| T05 | CHEBI:761026 Nα-acetyl-L-arginine zwitterion | shares its InChIKey with the neutral CHEBI:40521. Correctly *not* a duplicate; id gets `.zwitterion` | 3/5: missed conjugate base (argininate) | amino-acid zwitterion ✓ | ✓ (derived) | ✓ template matches ChEBI's pattern |
| T06 | CHEBI:747352 oprozomib | new | ChEBI has none | dipeptide ✗ (ChEBI: tripeptide + 5 group classes) | oprozomib ✓ (LLM; known drug) | poor genus |
| T07 | CHEBI:747564 glycitein 4'-O-glucuronide(1−) | new; acid found | 2/2 | monocarboxylic acid anion ✓; carbohydrate acid derivative anion ↑; flavonoid oxoanion ✗ *(true)*. Missed β-D-glucosiduronate | "glycitein 4'-O-β-D-glucuronide(1-)" *(more specific than ChEBI's)* | acceptable |
| T08 | CHEBI:45728 sparsomycin | new | ChEBI has none; 12 generated (2 centres, S stereo, E/Z) | pyrimidone ✓; nucleobase analogue ✗ | sparsomycin ✓ (LLM) | good |
| T09 | CHEBI:760679 flupyropen | new | ChEBI has none | heterotetracyclic ✓; pyridines ✓; sesquiterpenoid ✗ *(debatable: it is a meroterpenoid)* | "5'-fluoroafidopyropen" (ISO name unknowable) | good ("afidopyropen with F") |
| T10 | CHEBI:747583 eoxin D4(1−) | new; eoxin D4 found | 2/2 | leukotriene anion ↓ *(plausible: eoxins are 14,15-LTs)*; peptide anion ✗; dicarboxylic acid monoanion ✗ | ✓ (derived) | good |
| T11 | CHEBI:747482 (S,S)-darolutamide | new; no relative in rel250 | ChEBI has none; 6 generated, **including the stereo-agnostic form ChEBI created as its new parent (747484)** | none above threshold | (S,S)-darolutamide ✓ (LLM) | weak genus |
| T12 | CHEBI:747561 (S)-oxprenolol | stereo-agnostic oxprenolol (CHEBI:91704) found | 4/4 | 91704 ✓ | derived from 91704's systematic label; LLM gave "(S)-oxprenolol" ✓ | good |
| T13 | CHEBI:747617 (S)-oxprenolol hydrochloride | new | 1/3: missed enantiomeric salt | hydrochloride ✓ | ✓ (LLM) | good |
| T14 | CHEBI:747741 (S)-rebamipide | stereo-agnostic rebamipide (CHEBI:93814) found | 2/2 | 93814 ✓ | stereo-prefixed systematic name (derived); LLM once said "rebamipide" (drops S) | good |
| T15 | CHEBI:761044 cychlorphine | new | 2/2 (R and S) | none above threshold (ChEBI: 5 group classes) | systematic (ISO name unknowable) | ChEBI has no definition |
| T16 | CHEBI:47264 bromoacetic acid | new; bromoacetate found | 2/2 | α,ω-dicarboxylic acid ✗ | ✓ | LLM ≈ ChEBI's |
| T17 | CHEBI:47263 2-bromoethanol | new | none | glycol ✗ | ✓ | good (genus primary alcohol vs ChEBI ethanols) |
| T18 | CHEBI:747719 N-acetyldopamine quinone | new | none | acetamides ✓. Missed 1,2-benzoquinones, secondary carboxamide | ✓ | good |
| T19 | CHEBI:747716 N-β-alanyldopamine quinone(1+) | new | 2/2 (conjugate base generated; also new in ChEBI) | primary ammonium ion ✓ | "N-beta-alanyldopamine quinone(1+)" ≈ | ≈ ChEBI's |
| T20 | CHEBI:761261 metoxypropaziflam | new | none | a sibling *molecule* (a triaziflam analogue) proposed as parent ✗ | systematic (ISO name unknowable) | "triaziflam analogue…" |
| T21 | CHEBI:747591 (E)-nitrofurazone | nitrofurazone found | none | nitrofurazone ✓ | ✓ (LLM) | good |
| T22 | CHEBI:39790 2-ethyl-1H-imidazole | new | none | imidazoles ✓; monocarboxylic acid ✗ | "2-ethylimidazole" ≈ (openclatura gave ChEBI's exact name) | good |

### Where ChEMROF looked more correct than ChEBI

- **T02 trans-geranoyl-CoA.** In rel250, CHEBI:15523 "cis-geranoyl-CoA"
  carried the (2E), i.e. *trans*, structure. CHEBI:80509 "trans-Geranyl-CoA"
  (2-star, pantoate stereo unspecified) was a near-duplicate.
  `chemrof add` reported both: an exact InChIKey duplicate with a mismatched
  name, and a stereo variant. In rel258 the curators redrew 15523 as Z and
  merged 80509 into the new entry (80509 is now a secondary id of 747450).
  So the duplicate check found a real error. It still needs a human, though:
  the pipeline cannot tell whether the old structure or the old name is wrong,
  and here it wrongly reused the old name.
- **Group classes ChEBI does not assert.** The grouping definitions put
  oprozomib under *ketone* (it is an epoxyketone), the glucuronide under
  *glycoside* and *phenols*, the dopamine quinones under *cyclic ketone*, and
  many entries under *secondary alcohol* or *polyol*. These are true
  statements that ChEBI's is_a graph leaves out. Of the 56 memberships not
  entailed by ChEBI, most are of this kind.
- **Definitions.** ChEBI's definition of T04 is circular ("the L-enantiomer
  of … thiocystine"), and T15 has none. The drafted definitions state the
  structure, for example "L-cystine in which the disulfide is replaced by a
  trisulfide".
- **T07 name.** "glycitein 4'-O-β-D-glucuronide(1−)" states the anomer,
  which ChEBI's name leaves out (ChEBI's parent is β-D-glucosiduronate).

## What is ready and what needs a human

| step | status |
|---|---|
| read and sanitise, descriptors, InChI/InChIKey | **ready**. Use the molfile, not ChEBI's SMILES |
| duplicate check (full key and first block, against all generated forms) | **ready** as a flagging step. The verdicts are useful: it caught a ChEBI error, and it kept the zwitterion and its neutral twin apart. A human must judge exact hits |
| generate forms (conjugates, pH 7.3 form, enantiomers, salt parts) | **mostly ready**: 24/28 ChEBI links recovered, 3/3 pH 7.3 forms agree with Rhea. Two gaps below |
| ids via identifier policy | **ready** |
| stereo-parent placement (input is a stereoisomer of a known entry) | **ready**: 5/5 where the agnostic form existed (T12, T14, T21, and T05 after the zwitterion check). When it did not exist, the generated agnostic form is what ChEBI created (T11). Proposing it automatically (`generated_stereo_parent`) made things worse for chiral lipids and natural products, so it is off |
| parent placement otherwise | **needs a human**: about half right. Typical errors: wrong chain length or unsaturation (T01, T03), a sibling molecule proposed as a class (T20), and nonsense for tiny molecules (T16, T17) |
| grouping classes | useful as differentiae and for checking, not as placement. Coverage is narrow (121 definitions, none for trisulfides, quinones, haloacetic acids, …) and some are wrong (*monoterpenoid* by C10 count for N-acetyldopamine quinone, *fatty acid* for bromoacetic acid) |
| naming | **needs a human**. Derived names are reliable for conjugates and zwitterions. The LLM got 12/22 exactly, but new INN and ISO names (flupyropen, cychlorphine, metoxypropaziflam) cannot come from structure |
| definition | **draft for a human**. Good when the genus is right and for conjugate, zwitterion and stereo entries |

## Top gaps to close before ChEMROF could take over new leaf entries

1. **Placement by structure, not just by neighbours.** Check every voted
   parent: the input must satisfy the parent's grouping definition, or contain
   the parent molecule as a substructure. Never propose a leaf molecule as a
   class unless it is the stereo-agnostic or functional parent. Most of the
   wrong votes (T01, T03, T16, T17, T20, T22) would be removed by that check.
2. **Many more grouping definitions,** especially functional-group classes
   such as carboxamide, ether, epoxide, organohalogen, trisulfide,
   1,2-benzoquinone and nitrile. ChEBI uses them as parents for drugs and
   pesticides (T06, T15, T18, T20), and there are no neighbours with useful
   parents for them. In this sample, functional-group parents were ChEBI's
   main way of placing a novel synthetic molecule.
3. **Name sources beyond structure:** INN/ISO/USAN lists, PubChem synonyms,
   and the names of the stereo-agnostic or conjugate relative (synonyms as
   well as the ChEBI label, so "oxprenolol" is found as well as its systematic
   label). Keep the LLM as a fallback that proposes, not decides.
4. **Two generator gaps in saturate:**
   - the stereo generator skips multi-fragment structures, so the enantiomer
     of a hydrochloride is never made (T13);
   - the protonation generator does not make the conjugate base or acid of a
     zwitterion (T05: the argininate).

   Also, `is_zwitterion` treats any charge-separated drawing InChI drops as a
   zwitterion (sulfoxide `[S+][O-]`).
5. **A review queue for duplicate verdicts.** A name/structure conflict with
   an existing entry (T02) should block the new entry until someone decides
   which side is wrong.
6. **Read ChEBI molfiles, not SMILES.** Some ChEBI SMILES cannot be read by
   RDKit. The reference loader now falls back to the molfile, which turned
   two "no parent" results into correct ones (T08, T14).

## Follow-up: placement by rules alone

Question: if ChEMROF had grouping definitions for every class these entries need, how many
would deterministic rules place correctly, with no similarity voting? Files are in `rules/`;
`rules/results.md` has the full per-entry table.

### What was added

- **40 grouping definitions** for the ChEBI parents of the 22 entries that had none
  (`parents_todo.py` lists all 51 parent links: 49 distinct parents, of which 4 are molecules,
  i.e. stereo-agnostic or functional parents, and 5 were already defined). Plus 3 helper ChEBI
  classes they refer to (icosanoid, hydroperoxyicosapentaenoic acid, β-D-glucosiduronic acid) and
  3 counted groups (ether linkage, α-peptide linkage, hydroperoxy group). All use the existing
  metaclasses: 32 `GroupingBySmarts`, 3 `GroupingByGenusAndGroupCount`, 2
  `GroupingByGenusAndRangeRestriction`, 2 `GroupingByGenusAndDifferentiae`, 3
  `AcidAnionGroupingClass`, 1 `GroupingByIntersection`.
- **Two new computed properties** (schema slots + `properties.py`), because no existing one could
  express the class:
  - `heterocyclic_ring_system_size`, for *organic heterotetracyclic compound* (rings are counted
    per ring system, not per molecule);
  - `longest_chain_carbon_number`, for *icosanoid*: `carbon_number` is undefined when a molecule
    has two acyl skeletons, as eoxin D4 (a cysteinylglycine conjugate) has.
- **Policy switches** in the `add:` section of `config.yaml`, all off or empty by default except
  the exclusion list:
  - `neighbours.vote` turns similarity voting on or off;
  - `grouping_parents` proposes the most specific grouping classes as parents;
  - `grouping_parent_prefixes` (default `[CHEBI]`) keeps chemrof helper classes out;
  - `grouping_parent_exclude` (default: monoterpenoid and tetraterpenoid, the two definitions that
    did not fit in `../groupings/coverage.md`).
- **Examples and benchmark.** Every definition has positive and negative classification
  examples, drawn by `../groupings/benchmark.py --write-examples` from **release 250**
  (`export_rel250.py`), so no blind-test entry can be an example. Recall against ChEBI is ≥ 0.9
  for 34 of the 43 ChEBI classes (`groupings_benchmark.tsv`). The weakest is *icosanoid*
  (0.42): ChEBI also files esters, amides and drug analogues there. *icosanoid anion* is 0.97.

### Runs

Same input, reference (rel250) and scoring (`compare.py`) as before; no LLM.

| run | config | placement from |
|---|---|---|
| similarity | `config.yaml` (the earlier run, re-run on this branch: identical) | similarity vote + stereo-parent rule |
| **rules** | `rules/config_rules.yaml` | grouping definitions + stereo-parent rule |
| groupings only | `rules/config_groupings_only.yaml` | grouping definitions |
| combined | `rules/config_combined.yaml` | all three |

The stereo-parent rule is deterministic: an existing entry with the same InChIKey first block
and no stereo becomes the only parent. It uses no similarity.

### Results

| run | exact | more specific | more general | wrong | none | all ChEBI parents found | ChEBI parent links found | proposals ChEBI does not make (true / convention / wrong) |
|---|---|---|---|---|---|---|---|---|
| similarity | 13 | 3 | 1 | 3 | 2 | 10/22 | 18/51 | 13 (judged in the table above) |
| **rules** | **20** | 0 | 1 | 1 | 0 | **19/22** | **48/51** | 41 (13 / 28 / 0) |
| groupings only | 17 | 0 | 4 | 1 | 0 | 16/22 | 45/51 | 45 (17 / 28 / 0) |
| combined | 19 | 2 | 1 | 0 | 0 | 20/22 | 49/51 | 51 (10 / 28 / 13 votes not judged) |

Entry columns give the best verdict over each entry's proposals. "All ChEBI parents found" means
every ChEBI parent was proposed or a class below it was. I judged every rule-proposed parent ChEBI
does not make (`rules/adjudication.tsv`): **true** means the structure meets the class definition
and ChEBI does not assert it; **convention** means it is true by the definition text but ChEBI
does not classify such entities there. Most conventions are functional-group classes for ions,
salts and the CoA part of acyl-CoAs (e.g. *secondary alcohol* for an anion). No rule proposal was
chemically wrong.

The three entries rules do not get exactly right:

- **T05** Nα-acetyl-L-arginine zwitterion: *amino-acid zwitterion* is missed. The existing
  *amino acid* definition counts amine nitrogens, and this molecule has only an amide nitrogen
  and a guanidino group. ChEBI counts it as an amino acid.
- **T06** oprozomib: *diether* is missed, correctly. It has three ether linkages (two methyl
  ethers and the epoxide), so ChEBI's parent is wrong (finding recorded).
- **T11** (S,S)-darolutamide: ChEBI's parent is the stereo-agnostic molecule it created in the
  same release. Rules give that molecule's classes (more general). Proposing the generated
  stereo-agnostic form is `generated_stereo_parent`, which stays off for the reasons above.

### How much to read into 20/22

- **The definitions were written for these entries' parents**, knowing what the parents were.
  So this measures whether ChEBI's classes can be written as rules and whether the rules then
  place new entries correctly. It does not measure coverage. Before this work, 5 of the 49
  parents had definitions; coverage is the real gap.
- Each definition was written from ChEBI's definition text and tuned only against the rel250
  benchmark, with three exceptions prompted by test-entry results:
  - the longest-chain property (eoxin D4, T10);
  - excluding acetal oxygens from *ether* (the CoA ribose, T02; ChEBI does not call glycosides
    ethers);
  - the default `grouping_parent_exclude` (*monoterpenoid* on T18, already known not to fit).

  Without them the rules run scored 19 exact, 2 wrong and 1 more general.
- Rules propose many more parents than ChEBI asserts: about 4.2 per entry, against 2.3 for ChEBI.
  About two thirds of the extras are ChEBI conventions, not errors. If ChEMROF wants to match
  ChEBI's practice, "no functional-group classes for ions and salts" can be a policy option.

### Findings

Writing and benchmarking these definitions turned up errors in ChEBI. Two kinds were recorded in
`src/data/findings/chebi.tsv`, with KGCL in
`src/data/change_requests/chebi/blind-test-parents.kgcl`:

- **15 by hand** (`topic: blind-test-parents`, PROBABLE), each re-checked against the release
  258 flat files. They are listed in the PR description.
- **33 SUSPECTED MISSING_IS_A** from `chemrof findings detect-groupings` on the new definitions'
  negative examples (e.g. (2E)-pentenoyl-CoA is not a *trans-2-enoyl-CoA* in ChEBI). Icosanoid,
  primary amino compound and acetamides are excluded in the detector policy, as approximate or
  convention-bound.

### Where this moves in chebi-next

chebi-next (cmungall/chebi-next PR #1) will hold grouping definitions and findings. These files
would move:

| here (chemrof) | chebi-next |
|---|---|
| the 46 new `src/data/examples/valid/*.yaml` definitions | `curation/groupings/<branch>/<slug>.yaml` (with a `type:` line) |
| new rows in `src/data/findings/chebi.tsv`, the detector exclusions in `policy.yaml` | `curation/findings/` |
| `src/data/change_requests/chebi/blind-test-parents.kgcl` | generated there from the findings |

The evaluator, the two new properties and their schema slots, and the `chemrof add` policy
switches are code and schema, so they stay in chemrof.

### Reproduce

```bash
E=chebi-scratch/new-entries
uv run python $E/parents_todo.py $E/data
uv run python $E/export_rel250.py $E/data/rel250 $E/data/rel250/export
uv run python chebi-scratch/groupings/benchmark.py src/data/examples/valid $E/data/rel250/export \
    -o $E/groupings_benchmark.tsv --only <the new CHEBI ids>   # add --write-examples for new files
for c in rules groupings_only combined; do
  uv run chemrof add -i $E/blind_input.tsv -r $E/data/rel250 --exclude $E/exclude.txt --no-llm \
      -c $E/rules/config_$c.yaml -o $E/rules/records_$c.yaml
  uv run python $E/compare.py $E/rules/records_$c.yaml $E/data
done
uv run chemrof add -i $E/blind_input.tsv -r $E/data/rel250 --exclude $E/exclude.txt --no-llm -o $E/rules/records_similarity.yaml
uv run python $E/compare.py $E/rules/records_similarity.yaml $E/data
uv run python $E/rules/report.py
```

## Reproduce

```bash
uv sync --extra openclatura
cd chebi-scratch/new-entries && mkdir -p data/rel250
# current release (258) and the rel250 archive
for f in compounds chemical_data relation structures names database_accession; do
  curl -s -o data/$f.tsv.gz https://ftp.ebi.ac.uk/pub/databases/chebi/flat_files/$f.tsv.gz; done
for f in compounds relation chemical_data structures; do
  curl -s -o data/rel250/$f.tsv.gz https://ftp.ebi.ac.uk/pub/databases/chebi/archive/rel250/flat_files/$f.tsv.gz; done
curl -s -o data/chebiId_name.tsv https://ftp.expasy.org/databases/rhea/tsv/chebiId_name.tsv
curl -s -o data/chebi_pH7_3_mapping.tsv https://ftp.expasy.org/databases/rhea/tsv/chebi_pH7_3_mapping.tsv
cd ../..
uv run python chebi-scratch/new-entries/select_entries.py chebi-scratch/new-entries/data
E=chebi-scratch/new-entries
uv run chemrof add -i $E/blind_input.tsv -r $E/data/rel250 --exclude $E/exclude.txt --no-llm -o $E/records_nollm.yaml
uv run chemrof add -i $E/blind_input.tsv -r $E/data/rel250 --exclude $E/exclude.txt -c $E/config_llm.yaml -o $E/records.yaml
uv run python $E/compare.py $E/records.yaml $E/data
```

`data/` (≈ 220 MB) is gitignored.
