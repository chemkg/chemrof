# Stereodescriptors in GO labels: evaluation of the 2026-12-07 proposal, and chemrof's naming tested against it

Date: 2026-12-07.
Proposal: GO ontology call 2026-12-07, section "Stereodescriptors in GO term labels and definitions: D/L vs R/S"
(https://wiki.geneontology.org/Ontology_meeting_2026-12-07). This evaluation used a copy of the wiki text
taken the same day. The wiki is the authoritative version.
Test set: `tests/data/stereodescriptors/go_stereodescriptor_examples.tsv` (92 rows). Results:
`results_before.tsv` and `results_after.tsv` in the same directory.

## Summary

The proposal's main principle is sound and matches IUPAC and ChEBI. Use D/L for amino acids and
carbohydrates, sn- for glycerolipids, and CIP R/S for everything else. Take R/S from ChEBI, never by
analogy. All three R/S claims in the proposal check out against ChEBI structures: L-lactate is (S),
L-carnitine is (R), and L-erythro-3-methylmalyl-CoA is (2R,3S). L-methylmalonyl-CoA = (R) agrees
with enzyme usage, but ChEBI has no D/L synonym to check it against. Every class assignment in the
tables is consistent with the ChEBI label of the example.

Errors and weak points to fix before the call (details in section 2):

1. **Optical rotation signs.** The proposal calls (+)/(−) "not stereodescriptors" and drops them from
   new labels. This is only safe when a D/L or R/S descriptor is also present, as in L(+)-tartrate.
   1,433 ChEBI labels start with (+)- or (−)-, for example (+)-pinoresinol (CHEBI:40), (−)-menthol
   (CHEBI:15409) and (+)-borneol (CHEBI:15393). In these the sign is the only thing that tells the two
   enantiomers apart.
2. **D-octopine.** The non-proteinogenic row says "the D/L refers to the alpha carbon". In D-octopine
   (CHEBI:15805), D refers to the 1-carboxyethyl carbon, which is (R). The arginine alpha carbon is L
   (S). Opine trivial names do not follow the alpha-carbon rule.
3. **Locants.** "Give the locant when the name needs it" cannot be applied as written, and three
   examples disagree with ChEBI in opposite directions:
   - GO "(3S)-3-hydroxyacyl-CoA" vs ChEBI "(S)-3-hydroxyacyl-CoA" (CHEBI:15455)
   - GO "(S)-3-hydroxy-3-methylglutaryl-CoA" vs ChEBI "(3S)-…" (CHEBI:15467)
   - GO "(2S)-2-hydroxycarboxylate" vs ChEBI "(2S)-2-hydroxy monocarboxylic acid anion" (CHEBI:58123)
4. **Relabelling group classes is not exact.** "L-2-hydroxy acid" and "(S)-2-hydroxy acid" do not have
   the same members. (R)-3-sulfolactate (CHEBI:58738) has the same spatial arrangement as L-lactate,
   because its C3 sulfur outranks the carboxyl. The same is true of any 2-hydroxy acid with S, Cl or Br
   at C3. A relabelled term changes extension, and the old label should not become an EXACT synonym.
5. **Synonym policy contradicts itself.** "EC and Rhea names that use D/L stay as RELATED" conflicts
   with "L-lactate dehydrogenase … stay as EXACT synonyms": the old GO label and the EC accepted name
   are the same string.
6. **"Follow ChEBI" vs "not the inconsistent ChEBI label".** The exceptions section overrides ChEBI
   (O-acyl-L-carnitine, L-erythro-3-methylmalyl-CoA) without a stated tie-break rule.
7. **Weak or incomplete examples:**
   - "glycocholate-type conjugates" carry no D/L.
   - "gamma-glutamyl-L-cysteine" omits the glutamyl L. ChEBI has L-gamma-glutamyl-L-cysteine
     (CHEBI:17515).
   - "1D/1L with locant" is illustrated by D-pinitol, which has no locant.
   - L-sepiapterin's only stereocentre is an (S)-lactoyl, so the pterin row and the "(R)-lactoyl"
     row conflict.
8. **Gaps.** The proposal does not cover:
   - E/Z and cis/trans
   - anomeric alpha/beta
   - steroid alpha/beta
   - allo, erythro and threo outside sugars
   - meso, LL and DD diamino acids
   - racemates (DL-, rac-, (RS)-)
   - ent- and epi-
   - eicosanoid "12(S)-" style
   - partly specified stereo

**chemrof today** names a generated stereoisomer by putting the CIP label of its single stereocentre
on the parent's name, for example "(S)-glutamate" or "(R)-glycerol 3-phosphate". It gets **16 of the
86** proposal examples in the GO form. All 16 are single-centre R/S cases. It uses CIP for every
amino acid, sugar and glycerol, and leaves every multi-centre stereoisomer named by its formula.

**With this PR** chemrof chooses D/L, sn- or CIP by the type of stereocentre, the way IUPAC and ChEBI
do. It now gets **36 of 86**. Results by section:

| section | before | after |
|---|---|---|
| D/L | 0/54 | 19/54 |
| sn | 0/3 | 1/3 |
| R/S | 16/25 | 16/25 |

The 50 that still disagree fall into these groups:

- 43 are left unnamed, so chemrof does not get them wrong. 37 of these have several stereo elements;
  the other 6 are CoA esters, which chemrof's stereo generator does not produce.
- 4 have the right configuration but differ only in locant or in where the descriptor goes.
- 3 still get CIP where the GO form uses D/L or sn-: L-sepiapterin and the two acyl-sn-glycerol
  3-phosphate classes.

The PR also replaces RDKit's legacy CIP perception. The legacy code labels the sulfoxide S of
L-methionine (S)-S-oxide as (R), mislabels 1D-myo-inositol 3-phosphate and D-pinitol, and finds no
stereocentres at all in 1D-chiro-inositol.

## 1. How chemrof names things today

chemrof has no rule-based naming of whole structures. Names come from three places:

| path | code | what it does with stereo |
|---|---|---|
| derived names in `saturate` | `converter/saturate.py:derive_names` | An `Enantiomer` gets `<absolute_configuration>-<parent name>` if its parent is named. `absolute_configuration` is set only when the molecule has exactly one stereocentre, so multi-centre stereoisomers, meso forms and diastereomers keep the formula as their name. Racemates get `rac-<parent>`. Ions get `<acid>(n-)` and zwitterions `<name> zwitterion`. |
| `absolute_configuration` slot | `convert.py`, `siblings.py`, `autochain.py`, `saturate.py` | `(R)`/`(S)` from RDKit's legacy `FindMolChiralCenters` |
| openclatura enricher (optional) | `converter/enrichers/openclatura.py` | A systematic IUPAC name with full CIP descriptors and locants, for example "(2S)-2-aminopentanedioate". It goes into `IUPAC_name`, and into `name` only when the name is still the formula. |

The schema has slots for other systems but nothing fills them:

- `dl_configuration`: an enum (D/L) on monosaccharides only.
- `relative_configuration` and `optical_configuration`: free strings on `Enantiomer`.

The schema has nothing for sn-, cyclitol 1D/1L, erythro/threo or meso as a descriptor (meso compounds
are typed `Stereoisomer`). It has nothing for rotation signs either.

So for the systems in the proposal, chemrof on main:

- **D/L:** never generated. L-alanine's mirror image is named "(R)-alanine". L-cysteine comes out as
  "(R)-cysteine".
- **R/S (CIP):** single stereocentre only, and without locants: "(S)-3,6-diaminohexanoate", not "(3S)-".
- **sn-:** never. sn-glycerol 3-phosphate comes out as "(R)-glycerol 3-phosphate".
- **erythro/threo, meso, cyclitol 1D/1L:** never. These compounds have several centres, so they stay
  unnamed. openclatura gives a CIP name instead, for example "(2R,3S)-2,3-dihydroxybutanedioate" for
  meso-tartrate.
- **Optical rotation signs:** never generated. They survive only in seed names.

## 2. The proposal against IUPAC and ChEBI

### 2.1 What checks out

Each example was resolved to a ChEBI entity, and CIP labels were computed from the ChEBI structure with
RDKit's new CIP labeler (Hanson et al. 2018). The legacy labeler was not used because it is wrong in
places (see 2.6).

| claim | check |
|---|---|
| L-lactate = (S) | CHEBI:16651 (S)-lactate, synonym L-lactate |
| L-carnitine = (R) | CHEBI:16347 (R)-carnitine, synonym L-Carnitine; centre computes (R) |
| L-methylmalonyl-CoA (old usage) = (R) | ChEBI has no D/L synonym for either epimer (CHEBI:15465, 15466), so this cannot be checked against ChEBI. It agrees with the methylmalonyl-CoA epimerase/mutase literature. |
| L-erythro-3-methylmalyl-CoA = (2R,3S) | CHEBI:27855: the OH carbon (malate C2) computes R and the methyl carbon (C3) S. Correct. |
| L-tartrate = (2R,3R), meso = (2R,3S) | CHEBI:30924 computes (R,R); CHEBI:30928 (R,S). Correct. |
| D-threo-isocitrate | CHEBI:15562: (2R,3S) in the isocitrate numbering that openclatura uses |
| L-methionine (S)-S-oxide | CHEBI:49031: sulfur (S), alpha carbon (S). Correct. The legacy RDKit labeler says (R) at sulfur. |
| (R)-citramalate = D-citramalate | CHEBI:30934 D-citramalate(2-), synonym (3R)-citramalate |
| D-erythro-sphingosine | CHEBI:16393 computes (2S,3R) |
| sn-glycerol 3-phosphate | CHEBI:15978 computes (R). sn-, not L-, is right (IUPAC-IUB Lip-1.13). |
| ChEBI IDs quoted in the text | CHEBI:16659, 58272, 30924, 38290, 15562, 16347, 75659, 17490 and 27855 all have the labels the text gives |

The **class assignments** match ChEBI's label for every example. R/S is used for lactate, malate,
2-hydroxy acids, 3-hydroxy acids, carnitine, chiral acyl-CoAs, lactaldehyde and acetoin, beta-amino
acids and terpenoids. D/L is used for amino acids, sugars, alditols, sugar acids, ascorbate,
isocitrate, pterins and sphingoids.

### 2.2 Errors

**E1. Optical rotation signs (section "Not stereodescriptors").** (+)/(−) is a stereodescriptor, just
not a configurational one. It is redundant only when a D/L or R/S descriptor is also present
(L(+)-tartrate → L-tartrate is right). For many natural products, ChEBI's label uses the sign *as the
only descriptor*:

- (+)-pinoresinol (CHEBI:40)
- (−)-secoisolariciresinol (CHEBI:65004)
- (−)-menthol (CHEBI:15409)
- (+)-neomenthol (CHEBI:15402)
- (+)-borneol (CHEBI:15393)

In all, 1,433 ChEBI labels begin with "(+)-" or "(−)-". GO uses these in labels such as
"(+)-borneol dehydrogenase activity". Dropping the sign there merges two enantiomers. Proposed wording:
*"Drop (+)/(−) when the name also has a D/L or R/S descriptor that specifies the configuration.
Otherwise keep the ChEBI label, which may use the sign as the only descriptor."*

**E2. D-octopine.** The non-proteinogenic row says "the D/L refers to the alpha carbon". The
substituted row says "a second, non-amino-acid stereocentre inside the name may take R/S". D-octopine
contradicts both:

- Its CHEBI:15805 structure is N2-[(R)-1-carboxyethyl]-L-arginine.
- The arginine alpha carbon is (S), which is L.
- The trivial-name "D" describes the carboxyethyl (alanine-derived) carbon, which is (R).

L-saccharopine is L at both centres. Opine names are trivial names whose single D/L does not refer to
the amino acid's alpha carbon. The note should say "follow the ChEBI label for opines".

**E3. Locant rule.** "Give the locant when the name needs it" is not decidable, and the examples go both
ways (see Summary item 3). ChEBI itself is inconsistent, with and without locants:

| with a locant | without a locant |
|---|---|
| (3S)-3,6-diaminohexanoic acid | (R)-3-hydroxybutyrate |
| (3S)-3-hydroxy-3-methylglutaryl-CoA | (S)-3-aminoisobutyrate |

Two rules are workable:

- (a) "copy the descriptor, with or without locant, from the ChEBI label", or
- (b) "always give the locant", which follows current IUPAC practice.

Rule (a) fits the principle and is mechanically checkable. Rule (b) is cleaner but will often differ
from ChEBI.

**E4. Group-class relabelling changes membership.** D/L is spatial, by analogy with glyceraldehyde.
CIP depends on substituent priorities. For a group class, "L-x" and "(S)-x" therefore coincide only
while no member has a substituent that changes the priority order. (R)-3-sulfolactate (CHEBI:58738)
has the same spatial arrangement as L-lactate: C3 carries sulfur, so CH2SO3⁻ outranks COO⁻. 3-Chloro-
and 3-mercaptolactate behave the same way. Consequences:

- Relabelling "L-2-hydroxy acid" to "(S)-2-hydroxy acid" (ChEBI CHEBI:17375, a CIP-defined class)
  changes which substrates the term covers. The old label is not an EXACT synonym.
- The same caveat applies in principle to L-3-hydroxyacyl-CoA vs (3S)-3-hydroxyacyl-CoA, though not
  for alkyl chains.
- Curators should check the substrate list of each relabelled group term. Where the term was really
  "the L-configured ones", record the old label as a RELATED or BROAD synonym.

**E5. Synonym policy contradiction.** The principle says EC and Rhea D/L names stay RELATED. The
exceptions section keeps "L-lactate dehydrogenase" (the EC accepted name and the old GO label) as
EXACT. Make the scope depend on meaning, not on source:

- **EXACT:** the D/L name denotes exactly the same entity or activity (L-lactate = (S)-lactate).
- **RELATED (or NARROW/BROAD):** it denotes a different set (E4), or is ambiguous ("L-glycol").

ChEBI keeps D/L names as related synonyms (L-lactate on CHEBI:16651, L-Carnitine on CHEBI:16347). A GO
EXACT synonym is a stronger claim than ChEBI makes, which is fine for single entities.

**E6. "Follow ChEBI" vs "GO labels follow this convention, not the inconsistent ChEBI label".** This
needs an explicit tie-break, for example: *"Use the ChEBI label's descriptors, unless ChEBI uses D/L
for a class this convention puts under R/S. In that case use CIP, computed from the ChEBI structure,
and report it to ChEBI."* That rule also covers O-acyl-D-carnitine (CHEBI:86043), which the text does
not mention.

### 2.3 Weak or incomplete examples

- **"glycocholate-type conjugates"** (peptides row). The name carries no D/L: glycine is achiral, and
  the steroid configuration is implied by the trivial name. Replace it with a conjugate that has an
  amino acid D/L, such as N-(indol-3-ylacetyl)-L-aspartate or N-acetyl-L-glutamate.
- **"gamma-glutamyl-L-cysteine"**. Under the proposal's own rule, and in ChEBI, this is
  L-gamma-glutamyl-L-cysteine (CHEBI:17515).
- **Cyclitol row.** It says "1D/1L with locant" but gives D-pinitol. The ChEBI labels are D-pinitol
  (CHEBI:28548) and 1D-chiro-inositol (CHEBI:27372). Say: "1D/1L with locant for myo-inositol
  derivatives; trivial cyclitol names as in ChEBI."
- **L-sepiapterin vs "(R)-lactoyl".** Sepiapterin has one side-chain centre, an (S)-2-hydroxypropanoyl
  (lactoyl) group. ChEBI's L-sepiapterin (CHEBI:194527) follows the pterin convention, which conflicts
  with the "lactoyl → R/S" row. State that the pterin convention wins for pterin side chains. Also,
  "L-erythro" needs both biopterin side-chain centres: CHEBI:136570, (6R)-5,6,7,8-tetrahydrobiopterin,
  leaves the side chain unspecified.
- **Names that differ from the ChEBI label, apart from the descriptor.** Decide whether "name as ChEBI
  does" covers the whole name or only the descriptor:
  - (R)-3-hydroxybutanoate (ChEBI (R)-3-hydroxybutyrate)
  - (S)-3-amino-2-methylpropanoate (ChEBI (S)-3-aminoisobutyrate)
  - D-sorbitol (ChEBI D-glucitol)
  - (R)-carnitinyl-CoA (ChEBI (R)-carnitinyl-CoA betaine)
  - UDP-D-galactose (ChEBI UDP-alpha-D-galactose)
  - (S)-hyoscyamine (ChEBI (S)-atropine, which the text notes)
- **More "L is not S" examples.** Add L-cysteine and L-selenocysteine (both (R)) and L-tartrate
  ((2R,3R)). The amino-acid examples will matter most to curators.

### 2.4 Ambiguous boundaries

- **Sugar acids vs 2-hydroxy acids, and trioses vs hydroxy aldehydes.** D-glycerate and
  D-glyceraldehyde take D/L, while (S)-lactate and (S)-lactaldehyde take R/S. That split is ChEBI
  practice, not an IUPAC rule. 2-Carb-1.1 counts deoxy sugars as monosaccharides, so "L-lactaldehyde"
  (3-deoxy-L-glyceraldehyde) is a legitimate carbohydrate name. A criterion that reproduces every
  ChEBI label in the test set, and that chemrof now implements: *D/L when every carbon of the C3
  backbone carries oxygen (glyceraldehyde, glycerate and their phosphates); R/S otherwise.*
- **Substituted amino acids with a second stereocentre.** The row allows "R/S for a second,
  non-amino-acid stereocentre". ChEBI often uses D/L-style relative prefixes instead:
  - threo-3-methyl-L-aspartic acid (CHEBI:47980)
  - L-allothreonine (CHEBI:28718)
  - L-alloisoleucine (CHEBI:43433)
  - trans-4-hydroxy-L-proline (CHEBI:18095)
  - meso- and LL-2,6-diaminopimelic acid (CHEBI:16488, 16026)

  The proposal should list allo-, threo/erythro-, cis/trans- and meso/LL/DD for amino acids, and send
  curators to the ChEBI label.
- **Beta-amino acids.** R/S, per ChEBI ((3S)-3,6-diaminohexanoic acid). ChEBI keeps "L-beta-lysine" as
  a related synonym. State that "beta" amino acids are not alpha-amino acids even when the common name
  says L-beta-.
- **Peptides.** IUPAC writes every residue's descriptor (L-alanyl-L-alanine). GO examples sometimes
  leave one out (gamma-glutamyl-L-cysteine). Require all of them.

### 2.5 Gaps

These classes are not covered and occur in GO labels:

| class | example (ChEBI) |
|---|---|
| E/Z and cis/trans double bonds | trans-2-enoyl-CoA (CHEBI:50998), (2E)-…, cis-aconitate |
| ring cis/trans | trans-4-hydroxy-L-proline (CHEBI:18095) |
| anomeric alpha/beta | alpha-D-glucose (CHEBI:17925), UDP-alpha-D-galactose (CHEBI:67119) |
| steroid ring alpha/beta | 3beta-hydroxy-Delta(5)-steroid (CHEBI:1722), 5alpha-reductase substrates |
| ent-, epi- | ent-kaurene (CHEBI:15415); 128 ChEBI labels start "ent-" |
| eicosanoid style | 12(S)-HPETE (CHEBI:15626): locant outside the parentheses. The proposal puts oxylipins under R/S without saying which format. |
| racemates and unspecified | DL-, rac-, (RS)-, (±)- |
| meso, LL, DD | meso-2,6-diaminopimelate |
| non-carbon stereocentres | sulfoxides (covered by the mixed example), Rp/Sp phosphorothioates |
| pseudoasymmetric r/s, axial/planar (Ra/Sa, P/M) | rare in GO, but should at least be named |

## 3. Test set and results

The 92 rows hold every example in the proposal, including the "drop" forms (they are the same
entities as the "correct" ones), the exception entities and the "not stereo" S-adenosyl-L-methionine.
Six controls are added: L-cysteine, plus five gap entities marked `gap`. The proposal's own examples
number 86.

Each row was resolved to a ChEBI ID and structure from ChEBI (semsql build, 2026-12-03). Where the
named ChEBI entity has no structure (D-glucose, L-fucose, D-glucosamine, D-ribose 5-phosphate,
D-glucuronate), the open-chain (aldehydo) form was used. For each row, the stereo-free parent was
seeded into `chemrof saturate` (stereo generator only) under the parent name. The name chemrof gave the
row's stereoisomer was then compared with the GO form. openclatura's systematic names are in the TSVs.

"before" is chemrof main at 543ec2b2. "after" is this PR. "agree" compares the GO form with the
"after" name, as an exact string.

| # | section | entity (GO form) | ChEBI | ChEBI label | chemrof before | chemrof after | agree | why |
|---|---|---|---|---|---|---|---|---|
| 1 | DL:amino-acid | L-glutamate | CHEBI:29985 | L-glutamate(1-) | (S)-glutamate | L-glutamate | yes | D/L now chosen by stereocentre type |
| 2 | DL:amino-acid | D-alanine | CHEBI:15570 | D-alanine | (R)-alanine | D-alanine | yes | D/L now chosen by stereocentre type |
| 3 | DL:amino-acid | L-lysyl | CHEBI:32553 | L-lysyl group | (S)-lysyl | L-lysyl | yes | D/L now chosen by stereocentre type (residue) |
| 4 | DL:amino-acid | L-cysteine | CHEBI:17561 | L-cysteine | (R)-cysteine | L-cysteine | yes | control, not in the proposal: L is (R) |
| 5 | DL:non-proteinogenic | L-ornithine | CHEBI:15729 | L-ornithine | (S)-ornithine | L-ornithine | yes | D/L now chosen by stereocentre type |
| 6 | DL:non-proteinogenic | L-citrulline | CHEBI:16349 | L-citrulline | (S)-citrulline | L-citrulline | yes | D/L now chosen by stereocentre type |
| 7 | DL:non-proteinogenic | L-homocysteine | CHEBI:17588 | L-homocysteine | (S)-homocysteine | L-homocysteine | yes | D/L now chosen by stereocentre type |
| 8 | DL:non-proteinogenic | L-kynurenine | CHEBI:16946 | L-kynurenine | (S)-kynurenine | L-kynurenine | yes | D/L now chosen by stereocentre type |
| 9 | DL:non-proteinogenic | L-DOPA | CHEBI:15765 | L-dopa | (S)-DOPA | L-DOPA | yes | D/L now chosen by stereocentre type |
| 10 | DL:non-proteinogenic | L-pipecolate | CHEBI:30633 | L-pipecolate | (S)-pipecolate | L-pipecolate | yes | D/L now chosen by stereocentre type (ring N) |
| 11 | DL:non-proteinogenic | L-thyroxine | CHEBI:18332 | L-thyroxine | (S)-thyroxine | L-thyroxine | yes | D/L now chosen by stereocentre type |
| 12 | DL:non-proteinogenic | L-selenocysteine | CHEBI:16633 | L-selenocysteine | (R)-selenocysteine | L-selenocysteine | yes | D/L now chosen by stereocentre type; L is (R) |
| 13 | DL:substituted | L-saccharopine | CHEBI:16927 | L-saccharopine | C11H20N2O6 | C11H20N2O6 | no | two stereocentres: left unnamed |
| 14 | DL:substituted | D-octopine | CHEBI:15805 | D-octopine | C9H18N4O4 | C9H18N4O4 | no | two stereocentres: left unnamed (and D is not the alpha carbon, E2) |
| 15 | DL:substituted | L-lupinate | CHEBI:6572 | L-lupinic acid | (not generated) | (not generated) | no | `stereo_name()` gives L-lupinate. In the pipeline, the parent's C=C is also enumerated as E/Z, so the ChEBI form, whose SMILES leaves the C=C unspecified, is not generated. |
| 16 | DL:substituted | N-acetyl-L-glutamate | CHEBI:44337 | N-acetyl-L-glutamate(2-) | (S)-N-acetylglutamate | N-acetyl-L-glutamate | yes | D/L placed before the trivial stem |
| 17 | DL:substituted | gamma-glutamyl-L-cysteine | CHEBI:17515 | L-gamma-glutamyl-L-cysteine | C8H14N2O5S | C8H14N2O5S | no | two stereocentres: left unnamed. The GO form omits the glutamyl L. |
| 18 | DL:peptide | D-alanyl-D-alanine | CHEBI:16576 | D-alanyl-D-alanine | C6H12N2O3 | C6H12N2O3 | no | two stereocentres: left unnamed |
| 19 | DL:peptide | L-cysteinylglycine | CHEBI:4047 | L-cysteinylglycine | (R)-cysteinylglycine | L-cysteinylglycine | yes | D/L now chosen by stereocentre type |
| 20 | DL:peptide | glycocholate | CHEBI:29746 | glycocholate | (not generated) | (not generated) | no | 11 stereocentres; no D/L in the name at all |
| 21 | DL:carbohydrate | D-glucose | CHEBI:42758 | aldehydo-D-glucose | C6H12O6 | C6H12O6 | no | several stereocentres: left unnamed |
| 22 | DL:carbohydrate | L-fucose | CHEBI:48204 | aldehydo-L-fucose | C6H12O5 | C6H12O5 | no | several stereocentres: left unnamed |
| 23 | DL:carbohydrate | D-glucosamine | CHEBI:20993 | aldehydo-D-glucosamine | C6H13NO5 | C6H13NO5 | no | several stereocentres: left unnamed |
| 24 | DL:carbohydrate | D-ribose 5-phosphate | CHEBI:17797 | aldehydo-D-ribose 5-phosphate | C5H11O8P | C5H11O8P | no | several stereocentres: left unnamed |
| 25 | DL:carbohydrate | UDP-D-galactose | CHEBI:67119 | UDP-alpha-D-galactose | (not generated) | (not generated) | no | 9 stereocentres; the anomeric descriptor is missing from the GO form |
| 26 | DL:triose | D-glyceraldehyde | CHEBI:17378 | D-glyceraldehyde | (R)-glyceraldehyde | D-glyceraldehyde | yes | triose rule |
| 27 | DL:triose | D-glyceraldehyde 3-phosphate | CHEBI:29052 | D-glyceraldehyde 3-phosphate | (R)-glyceraldehyde 3-phosphate | D-glyceraldehyde 3-phosphate | yes | triose rule |
| 28 | DL:triose | L-glyceraldehyde 3-phosphate | CHEBI:48932 | L-glyceraldehyde 3-phosphate | (S)-glyceraldehyde 3-phosphate | L-glyceraldehyde 3-phosphate | yes | triose rule |
| 29 | DL:triose | D-glycerate | CHEBI:16659 | D-glycerate | (R)-glycerate | D-glycerate | yes | triose rule |
| 30 | DL:triose | 3-phospho-D-glycerate | CHEBI:58272 | 3-phosphonato-D-glycerate(3-) | (R)-3-phosphoglycerate | 3-phospho-D-glycerate | yes | triose rule; D/L placed before the stem |
| 31 | DL:triose | 2-phospho-D-glycerate | CHEBI:58289 | 2-phosphonato-D-glycerate(3-) | (R)-2-phosphoglycerate | 2-phospho-D-glycerate | yes | triose rule; D/L placed before the stem |
| 32 | DL:alditol | D-sorbitol | CHEBI:17924 | D-glucitol | C6H14O6 | C6H14O6 | no | several stereocentres: left unnamed |
| 33 | DL:alditol | D-mannitol | CHEBI:16899 | D-mannitol | C6H14O6 | C6H14O6 | no | several stereocentres: left unnamed |
| 34 | DL:alditol | D-arabinitol | CHEBI:18333 | D-arabinitol | C5H12O5 | C5H12O5 | no | several stereocentres: left unnamed |
| 35 | DL:alditol | ribitol | CHEBI:15963 | ribitol | C5H12O5 | C5H12O5 | no | meso: a Stereoisomer, never named from the parent |
| 36 | DL:alditol | erythritol | CHEBI:17113 | erythritol | C4H10O4 | C4H10O4 | no | meso: a Stereoisomer, never named from the parent |
| 37 | DL:sugar-acid | D-gluconate | CHEBI:18391 | D-gluconate | C6H11O7- | C6H11O7- | no | several stereocentres: left unnamed |
| 38 | DL:sugar-acid | D-glucuronate | CHEBI:142686 | aldehydo-D-glucuronate | C6H9O7- | C6H9O7- | no | several stereocentres: left unnamed |
| 39 | DL:sugar-acid | L-iduronate | CHEBI:21338 | aldehydo-L-iduronate | C6H9O7- | C6H9O7- | no | several stereocentres: left unnamed |
| 40 | DL:sugar-acid | D-glucarate | CHEBI:30612 | D-glucarate(2-) | C6H8O8-2 | C6H8O8-2 | no | several stereocentres: left unnamed |
| 41 | DL:sugar-acid | L-tartrate | CHEBI:30924 | L-tartrate(2-) | C4H4O6-2 | C4H4O6-2 | no | two stereocentres: left unnamed (L is (2R,3R)) |
| 42 | DL:sugar-acid | D-tartrate | CHEBI:30927 | D-tartrate(2-) | C4H4O6-2 | C4H4O6-2 | no | two stereocentres: left unnamed |
| 43 | DL:sugar-acid | meso-tartrate | CHEBI:30928 | meso-tartrate(2-) | C4H4O6-2 | C4H4O6-2 | no | meso: no meso- naming |
| 44 | DL:sugar-acid | D-glucono-1,5-lactone | CHEBI:16217 | D-glucono-1,5-lactone | C6H10O6 | C6H10O6 | no | several stereocentres: left unnamed |
| 45 | DL:ascorbate | L-ascorbate | CHEBI:38290 | L-ascorbate | C6H7O6- | C6H7O6- | no | two stereocentres: left unnamed |
| 46 | DL:ascorbate | L-dehydroascorbate | CHEBI:27956 | L-dehydroascorbic acid | C6H6O6 | C6H6O6 | no | two stereocentres: left unnamed |
| 47 | DL:ascorbate | L-gulono-1,4-lactone | CHEBI:17587 | L-gulono-1,4-lactone | C6H10O6 | C6H10O6 | no | several stereocentres: left unnamed |
| 48 | DL:isocitrate | D-threo-isocitrate | CHEBI:15562 | D-threo-isocitrate(3-) | C6H5O7-3 | C6H5O7-3 | no | two stereocentres: needs threo/erythro |
| 49 | DL:isocitrate | D-erythro-isocitrate | CHEBI:15563 | D-erythro-isocitrate(3-) | C6H5O7-3 | C6H5O7-3 | no | two stereocentres: needs threo/erythro |
| 50 | DL:pterin | L-erythro-7,8-dihydrobiopterin | CHEBI:43029 | L-erythro-7,8-dihydrobiopterin | C9H13N5O3 | C9H13N5O3 | no | two stereocentres: left unnamed |
| 51 | DL:pterin | L-sepiapterin | CHEBI:194527 | L-sepiapterin | (S)-sepiapterin | (S)-sepiapterin | no | pterin side-chain D/L not implemented; the CIP form is what the "(R)-lactoyl" row would give (2.3) |
| 52 | DL:pterin | (6R)-L-erythro-5,6,7,8-tetrahydrobiopterin | CHEBI:59560 | sapropterin | C9H15N5O3 | C9H15N5O3 | no | three stereocentres: left unnamed |
| 53 | DL:sphingoid | D-erythro-sphingosine | CHEBI:16393 | sphingosine | C18H37NO2 | C18H37NO2 | no | two stereocentres and a C=C: left unnamed |
| 54 | DL:cyclitol | 1D-myo-inositol 3-phosphate | CHEBI:18169 | 1D-myo-inositol 3-phosphate | C6H13O9P | C6H13O9P | no | cyclitol: left unnamed |
| 55 | DL:cyclitol | D-pinitol | CHEBI:28548 | D-pinitol | C7H14O6 | C7H14O6 | no | cyclitol: left unnamed |
| 56 | sn | sn-glycerol 3-phosphate | CHEBI:15978 | sn-glycerol 3-phosphate | (R)-glycerol 3-phosphate | sn-glycerol 3-phosphate | yes | sn rule |
| 57 | sn | 1,2-diacyl-sn-glycerol 3-phosphate | CHEBI:29089 | 1,2-diacyl-sn-glycerol 3-phosphate | (R)-1,2-diacylglycerol 3-phosphate | (R)-1,2-diacylglycerol 3-phosphate | no | sn- is derived only for a glycerol substituted at one primary carbon; CIP fallback |
| 58 | sn | 1-acyl-sn-glycerol 3-phosphate | CHEBI:16975 | 1-acyl-sn-glycerol 3-phosphate | (R)-1-acylglycerol 3-phosphate | (R)-1-acylglycerol 3-phosphate | no | as row 57 |
| 59 | RS:lactate | (S)-lactate | CHEBI:16651 | (S)-lactate | (S)-lactate | (S)-lactate | yes | single-centre CIP |
| 60 | RS:lactate | (R)-lactate | CHEBI:16004 | (R)-lactate | (R)-lactate | (R)-lactate | yes | single-centre CIP |
| 61 | RS:lactate | (R)-lactoyl | CHEBI:149487 | (R)-lactoyl group | (R)-lactoyl | (R)-lactoyl | yes | single-centre CIP |
| 62 | RS:malate | (S)-malate | CHEBI:15589 | (S)-malate(2-) | (S)-malate | (S)-malate | yes | single-centre CIP |
| 63 | RS:malate | (R)-malate | CHEBI:15588 | (R)-malate(2-) | (R)-malate | (R)-malate | yes | single-centre CIP |
| 64 | RS:2-hydroxy-acid | (R)-2-hydroxyglutarate | CHEBI:15801 | (R)-2-hydroxyglutarate(2-) | (R)-2-hydroxyglutarate | (R)-2-hydroxyglutarate | yes | single-centre CIP |
| 65 | RS:2-hydroxy-acid | (S)-mandelate | CHEBI:17756 | (S)-mandelate | (S)-mandelate | (S)-mandelate | yes | single-centre CIP |
| 66 | RS:2-hydroxy-acid | (R)-citramalate | CHEBI:30934 | D-citramalate(2-) | (R)-citramalate | (R)-citramalate | yes | single-centre CIP |
| 67 | RS:2-hydroxy-acid | (2S)-2-hydroxycarboxylate | CHEBI:58123 | (2S)-2-hydroxy monocarboxylic acid anion | (S)-2-hydroxycarboxylate | (S)-2-hydroxycarboxylate | no | same configuration; the GO form adds a locant |
| 68 | RS:2-hydroxy-acid | (R)-3-sulfolactate | CHEBI:58738 | (R)-3-sulfolactate | (R)-3-sulfolactate | (R)-3-sulfolactate | yes | single-centre CIP; spatially "L" (E4) |
| 69 | RS:3-hydroxy-acid | (R)-3-hydroxybutanoate | CHEBI:10983 | (R)-3-hydroxybutyrate | (R)-3-hydroxybutanoate | (R)-3-hydroxybutanoate | yes | single-centre CIP |
| 70 | RS:3-hydroxy-acid | (3S)-3-hydroxyacyl-CoA | CHEBI:15455 | (S)-3-hydroxyacyl-CoA | (not generated) | (not generated) | no | CoA ester (see 4b) |
| 71 | RS:carnitine | (R)-carnitine | CHEBI:16347 | (R)-carnitine | (R)-carnitine | (R)-carnitine | yes | single-centre CIP |
| 72 | RS:carnitine | (S)-carnitine | CHEBI:11060 | (S)-carnitine | (S)-carnitine | (S)-carnitine | yes | single-centre CIP |
| 73 | RS:carnitine | O-acyl-(R)-carnitine | CHEBI:75659 | O-acyl-L-carnitine | (R)-O-acylcarnitine | (R)-O-acylcarnitine | no | same configuration; GO puts the descriptor on the parent "carnitine" |
| 74 | RS:carnitine | (R)-carnitinyl-CoA | CHEBI:41482 | (R)-carnitinyl-CoA betaine | (not generated) | (not generated) | no | CoA ester |
| 75 | RS:acyl-CoA | (S)-methylmalonyl-CoA | CHEBI:15466 | (S)-methylmalonyl-CoA | (not generated) | (not generated) | no | CoA ester |
| 76 | RS:acyl-CoA | (R)-methylmalonyl-CoA | CHEBI:15465 | (R)-methylmalonyl-CoA | (not generated) | (not generated) | no | CoA ester |
| 77 | RS:hydroxy-carbonyl | (S)-lactaldehyde | CHEBI:18041 | (S)-lactaldehyde | (S)-lactaldehyde | (S)-lactaldehyde | yes | single-centre CIP |
| 78 | RS:hydroxy-carbonyl | (R)-acetoin | CHEBI:15686 | (R)-acetoin | (R)-acetoin | (R)-acetoin | yes | single-centre CIP |
| 79 | RS:non-alpha-amino-acid | (3S)-3,6-diaminohexanoate | CHEBI:15613 | (3S)-3,6-diaminohexanoic acid | (S)-3,6-diaminohexanoate | (S)-3,6-diaminohexanoate | no | same configuration; the GO form (and ChEBI) has a locant. Correctly not D/L. |
| 80 | RS:non-alpha-amino-acid | (S)-3-amino-2-methylpropanoate | CHEBI:18188 | (S)-3-aminoisobutyrate | (S)-3-amino-2-methylpropanoate | (S)-3-amino-2-methylpropanoate | yes | single-centre CIP |
| 81 | RS:terpenoid-alkaloid | (R)-mevalonate | CHEBI:36464 | (R)-mevalonate | (R)-mevalonate | (R)-mevalonate | yes | single-centre CIP |
| 82 | RS:terpenoid-alkaloid | (S)-3-hydroxy-3-methylglutaryl-CoA | CHEBI:15467 | (3S)-3-hydroxy-3-methylglutaryl-CoA | (not generated) | (not generated) | no | CoA ester |
| 83 | RS:terpenoid-alkaloid | (S)-hyoscyamine | CHEBI:17486 | (S)-atropine | C17H23NO3 | C17H23NO3 | no | tropane plus tropate centres: left unnamed |
| 84 | mixed | L-methionine (S)-S-oxide | CHEBI:49031 | L-methionine (S)-S-oxide | C5H11NO3S | C5H11NO3S | no | two stereocentres (C and S): left unnamed |
| 85 | exception | O-palmitoyl-(R)-carnitine | CHEBI:17490 | O-palmitoyl-L-carnitine | (R)-O-palmitoylcarnitine | (R)-O-palmitoylcarnitine | no | same configuration; descriptor placement as row 73 |
| 86 | exception | (2R,3S)-3-methylmalyl-CoA | CHEBI:27855 | L-erythro-3-methylmalyl-CoA | (not generated) | (not generated) | no | CoA ester |
| 87 | not-stereo | S-adenosyl-L-methionine | CHEBI:15414 | S-adenosyl-L-methionine | (not generated) | (not generated) | no | 5 stereocentres: not generated. S- is a locant, as the proposal says. |
| 88 | gap | (R)-S-lactoylglutathione | CHEBI:15694 | (R)-S-lactoylglutathione | C13H21N3O8S | C13H21N3O8S | no | not in the proposal; GO uses S-D-lactoylglutathione |
| 89 | gap | threo-3-methyl-L-aspartate | CHEBI:47980 | threo-3-methyl-L-aspartic acid | C5H9NO4 | C5H9NO4 | no | not in the proposal: threo for an amino acid |
| 90 | gap | trans-4-hydroxy-L-proline | CHEBI:18095 | trans-4-hydroxy-L-proline | C5H9NO3 | C5H9NO3 | no | not in the proposal: ring cis/trans |
| 91 | gap | meso-2,6-diaminopimelate | CHEBI:16488 | meso-2,6-diaminopimelic acid | C7H14N2O4 | C7H14N2O4 | no | not in the proposal: meso amino acid |
| 92 | gap | 1D-chiro-inositol | CHEBI:27372 | 1D-chiro-inositol | C6H12O6 | C6H12O6 | no | not in the proposal: cyclitol trivial name |

Tally over the proposal's own 86 examples (rows 4 and 88–92 are controls):

| | before | after |
|---|---|---|
| agree | 16 | 36 |
| wrong descriptor system, for example (S)-glutamate for L-glutamate | 23 | 3 (L-sepiapterin, the two acyl-sn-glycerol 3-phosphate classes) |
| right configuration, different locant or placement | 4 | 4 |
| unnamed or not generated | 43 | 43 |

## 4. Recommendations

### (a) For the GO proposal (for Pascale, at the call)

1. **Rotation signs.** Rewrite the "(+)/(−)" bullet (E1). Drop the sign only when D/L or R/S is also
   present. Otherwise keep the ChEBI label. Move the bullet out of "Not stereodescriptors".
2. **Locants.** Replace "give the locant when the name needs it" with "copy the descriptor, including
   any locant, from the ChEBI label". Fix the three examples to match ChEBI: (S)-3-hydroxyacyl-CoA,
   (3S)-3-hydroxy-3-methylglutaryl-CoA, (2S)-2-hydroxy monocarboxylate. Or adopt "always give the
   locant" and accept the divergence from ChEBI.
3. **Tie-break with ChEBI.** Add the E6 rule: use the ChEBI label's descriptors unless ChEBI uses D/L
   for a class this convention puts under R/S; then compute CIP from the ChEBI structure and report it.
4. **Synonym scope by meaning.** EXACT when the D/L name denotes the same entity or activity. RELATED
   or BROAD when it does not (E4, E5), whatever the source (GO, EC or Rhea).
5. **Check group terms before relabelling.** Before relabelling a group term (L-2-hydroxy acid,
   L-3-hydroxyacyl-CoA, …) from D/L to R/S, check that its annotated substrates keep their meaning
   (E4: 3-sulfolactate).
6. **Fix the examples:**
   - L-gamma-glutamyl-L-cysteine
   - replace "glycocholate-type conjugates"
   - D-octopine note (E2)
   - cyclitol wording (D-pinitol)
   - pterin precedence over the lactoyl rule
   - add L-cysteine, L-selenocysteine (R) and L-tartrate (2R,3R) as "L is not S" examples
7. **Make the C3 boundary explicit.** D/L when every backbone carbon carries O (glyceraldehyde,
   glycerate and phosphates); R/S otherwise (lactate, lactaldehyde).
8. **Add short rules for the gaps:**
   - E/Z and cis/trans
   - anomeric alpha/beta (UDP-alpha-D-galactose)
   - steroid alpha/beta
   - allo, threo/erythro and cis/trans on amino acids
   - meso/LL/DD
   - racemates (DL-, rac-, (RS)-)
   - ent- and epi-
   - eicosanoid "12(S)-"

   For most of them the rule is "as in the ChEBI label".
9. **Tooling.** If GO checks labels against structures, it should use a modern CIP implementation. The
   legacy RDKit labels are wrong for sulfoxides and cyclitols (2.1).

### (b) For chemrof (this PR, and follow-ups)

Done in this PR:

- **New module `chemrof.converter.stereonaming`.** It chooses the descriptor system by the type of
  stereocentre:
  - **D/L at an alpha-amino-acid centre:** a carbon bearing N, H and an acyl carbon C(=O)X, where X is
    not carbon. This covers free acids, residues, amides and N-substituted derivatives.
  - **D/L at a triose or C3 sugar-acid centre:** O, H, an acyl C1 and a CH2–O C3.
  - **sn- for a glycerol C2:** two CH2–O ends. The name is derived for glycerols substituted at one
    primary carbon, for example "glycerol 3-phosphate" → sn-glycerol 3- or 1-phosphate.
  - **CIP otherwise.**

  D/L and sn- come from the 3D arrangement compared with a reference molecule (L-alanine,
  D-glyceraldehyde), never from the CIP label. That is why L-cysteine and L-selenocysteine come out
  right. D/L is placed directly before the trivial-name stem, as ChEBI does: N-acetyl-L-glutamate,
  3-phospho-D-glycerate.
- **`saturate.derive_names` uses `stereo_name`.** Before, it prefixed `absolute_configuration`.
- **`absolute_configuration` uses RDKit's new CIP labeler** (`rdCIPLabeler`) instead of the legacy
  `FindMolChiralCenters` labels, in the converter, siblings, autochain and saturate.
- **Tests (`tests/test_stereonaming.py`):**
  - the 92-row ChEBI-derived test set; rows not yet in the GO form are strict xfails with reasons
  - invariance of every name under random SMILES atom orderings, with implicit or explicit H
  - scheme classification edge cases: beta-amino acid, ketone vs aldehyde C1, monoacylglycerol
  - CIP regressions (methionine sulfoxide, chiro-inositol)
  - saturate integration
- **Data and script:** `tests/data/stereodescriptors/compare_naming.py` regenerates the before/after
  tables.

Follow-ups, not in this PR:

1. **Multi-centre naming.** This is most of the remaining gap: sugars, alditols, sugar acids,
   tartrate, isocitrate, sphingoids, cyclitols.
   - The schema already has `dl_configuration` on `Monosaccharide`. Fill it with the same
     reference-handedness method at the highest-numbered stereocentre, numbering from the carbonyl end.
   - Add configurational prefixes (D-gluco, D-threo) for open-chain sugars and sugar acids.
   - Add erythro/threo for two-centre compounds.
   - Add meso- naming for achiral `Stereoisomer`s from a named parent.
   - Add cyclitol 1D/1L locants.
2. **Partly specified parents.** For CoA esters and other conjugates with fixed stereo in the carrier,
   the "stereo-free parent" should keep the carrier's centres. Then (R)- and (S)-methylmalonyl-CoA are
   generated as the two epimers of methylmalonyl-CoA, and named at the free centre only. Today the
   generator strips every centre, so these are never produced.
3. **Locants on CIP descriptors.** Take them from openclatura's systematic name when it is installed,
   or follow the ChEBI-label rule GO settles on (4a.2).
4. **Placement of CIP descriptors on trivial parents:** O-acyl-(R)-carnitine, the GO form.
5. **Upstream issues found along the way:**
   - ChEBI's L-lupinic acid (CHEBI:6572) SMILES does not specify the (E) double bond: it has only one
     directional bond.
   - openclatura names 1D-chiro-inositol without stereodescriptors.
   - RDKit's new CIP labeler flips the label at a centre bearing an R-group (`*`) when H is explicit,
     because `*` ranks below H. CIP descriptors on R-group classes, such as ChEBI's
     (2S)-2-hydroxy monocarboxylic acid, are a convention, not a computed property.

## Reproducing

```sh
# test set (already committed): resolved from a local semsql ChEBI (~/.data/oaklib/chebi.db)
uv run --with openclatura python tests/data/stereodescriptors/compare_naming.py > tests/data/stereodescriptors/results_after.tsv
uv run pytest tests/test_stereonaming.py --doctest-modules src/chemrof/converter/stereonaming.py
```
