# Salts, solvates and mixtures of the mirrored ChEBI classes

2026-12-24, ChEBI release 255. This replaces the blanket rule that salts are never members. Each of the 267 mirrored classes now has a recorded reading
for four kinds of entity with several components, applied as policy like the [charge scopes](CHARGE_SCOPE.md).
**All readings are made by agents. No curator or chemist has checked them.**

## What ChEBI does

**There is no single pattern across ChEBI. The difference is by star rating, not by class.** Take an entity whose main component is itself an entry and a member of a neutral class. How often
is the entity a member of that class too?

| kind | 3-star entries | 2-star entries |
|---|---|---|
| salts | 188 of 4,946 (4%) | 2,804 of 5,373 (52%) |
| salts of permanent ions | 95 of 275 (35%) | 240 of 298 (81%) |
| solvates | 15 of 154 (10%) | 83 of 148 (56%) |
| other mixtures | 3 of 293 (1%) | 90 of 205 (44%) |

- **3-star entries mostly leave salts, solvates and mixtures out.** They link the entity to its components instead: 1,657 of 2,018 have a `has part` link, against 22 of 2,938 at 2 stars.
- **2-star entries are classified about half the time as if they were the component.**
- **Salts of permanent ions are the middle case.** They are salts of ions such as quaternary ammoniums, which no proton transfer neutralises. A third are members even at 3 stars.
- Solvates and other mixtures are few: 154 and 293 cases at 3 stars, summed over classes, so most classes have none to judge by.

The readings follow the 3-star entries, because those are the ones checked by ChEBI's curators. That is a choice, and it decides most of the outcome. It is one setting (`decide_by_stars` in
`src/data/charge_scope/policy.yaml`). **Counting all entries alike would take in more kinds for 33 classes**, 18 of them for ordinary salts, including steroid, cyclic compound
and aromatic compound, and would cover about 7,800 more ChEBI memberships.

## The readings

| kind | classes that take it in |
|---|---|
| salts | halogen molecular entity (unclear), iron coordination entity |
| salts of permanent ions | benzopyrrole, halogen molecular entity, pyridines, carbon group molecular entity, cyclic compound (unclear), aromatic compound (unclear), xanthenes, organic molecular entity |
| solvates | halogen molecular entity (unclear) |
| other mixtures | carboxylic acid anion, carbon group molecular entity, organic molecular entity |

Everything else leaves them out. Hydrochloride, nitrate salt and quaternary ammonium salt are about salts themselves and hold salts of both kinds.

| kind | in | out, clear | out, presumed | unclear, either way |
|---|---|---|---|---|
| salts | 5 | 79 | 150 | 35 |
| salts of permanent ions | 11 | 19 | 226 | 13 |
| solvates | 1 | 8 | 245 | 14 |
| other mixtures | 3 | 20 | 239 | 5 |

- **Evidence** (`src/data/charge_scope/salts.tsv`, `salt_evidence.tsv`): the class text and name, sibling salt classes, the rate above for each class, and how often ChEBI lists
  entities with a fitting component against how often it lists single molecules that fit. Where both rates have enough cases they must agree, or the class is unclear.
- **Presumed** means too few 3-star cases. A class is also **unclear** when 2-star entries put a kind in that 3-star entries leave out, or the second reader disagrees.
- A second agent read the same evidence blind. It contradicts the value in force in 5 classes for salts, 1 for permanent-ion salts, 3 for solvates and 2 for mixtures. It often answered "unclear", mostly where there are few cases.
- A subclass cannot take in what its parent leaves out. So xanthenes keeps ordinary salts out although 8 of 14 are listed, because cyclic compound and organic molecular entity leave them out.

## In the definitions

A class that takes a kind in is a union of its single molecules and one helper class per kind. For example, xanthenes = `chemrof:XanthenesSingleMolecule` or `chemrof:XanthenesPermanentIonSalts`. The second is
a salt of a permanent ion *with a component that is a xanthene*. Removing it from the union takes those salts out again.

- **One new metaclass:** `GroupingByGenusAndComponent` (a genus, plus the class one component belongs to), with one new slot, `component_in_class`. It renders to OWL as genus and `has part` some class. Nothing in the
  schema could state this. No existing metaclass changed. Generated schema files were not regenerated.
- **Shared predicates:** five new ones, about the kind of entity: `is_salt`, `is_ordinary_salt`, `is_permanent_ion_salt`, `is_solvate` and `is_mixture`. The two charge predicates now share their code and give the same results. None is specific to a class.
- The test and the loop's guard now cover salts: a definition fails if it accepts a kind its record leaves out, rejects one the record takes in, or accepts one for any reason other than a component.

- **Since then** a component matches only as it is, not also by its neutral parent ([REVIEW.md](REVIEW.md)). 38 memberships left; the counts below are from before that.

- **Also since then**, salts of permanent organic *anions* count as salts of permanent ions, and an acid counts as making a salt only with something it can protonate. 22 and 5 entries
  changed kind. Iron coordination entity takes in both kinds of salt: its cyanide complexes used to count as ordinary salts.

## Consequences

Compared with the definitions after the charge scopes. Counts are class memberships.

| ChEBI memberships | 3-star | 2-star | 1-star | total |
|---|---|---|---|---|
| return | 126 | 191 | 0 | 317 |
| leave | 470 | 4,763 | 6 | 5,239 |

**The memberships that leave are almost all from two classes**, organic molecular entity and carbon group molecular entity. The blanket rule had never been applied to them. At 3 stars they list 18% of
salts with a carbon component, against 98% of single molecules. At 2 stars "organic molecular entity" serves as a default parent.

| class | return | 3 / 2 / 1 star | leave | 3 / 2 / 1 star | examples |
|---|---|---|---|---|---|
| carbon group molecular entity | 0 | 0 / 0 / 0 | 2,622 | 238 / 2,381 / 3 | CHEBI:33191 potassium cyanide; CHEBI:33192 sodium cyanide; CHEBI:55387 monosodium acetylide |
| organic molecular entity | 0 | 0 / 0 / 0 | 2,616 | 232 / 2,381 / 3 | CHEBI:33191 potassium cyanide; CHEBI:33192 sodium cyanide; CHEBI:55387 monosodium acetylide |
| cyclic compound | 183 | 65 / 118 / 0 | 0 | 0 / 0 / 0 | CHEBI:32038 pralidoxime iodide; CHEBI:8355 pralidoxime chloride; CHEBI:4290 1,1-dimethyl-4-phenylpiperazinium iodide |
| aromatic compound | 78 | 16 / 62 / 0 | 0 | 0 / 0 / 0 | CHEBI:4290 1,1-dimethyl-4-phenylpiperazinium iodide; CHEBI:33283 thiamine(1+) chloride; CHEBI:16986 1-(4-hydroxy-2-methylpyrimidin-5-ylmethyl)-3-(2-hydroxyethyl)-2-methylpyridinium bromide |
| pyridines | 20 | 13 / 7 / 0 | 0 | 0 / 0 / 0 | CHEBI:32038 pralidoxime iodide; CHEBI:8355 pralidoxime chloride; CHEBI:50240 pralidoxime mesylate |
| xanthenes | 12 | 9 / 3 / 0 | 0 | 0 / 0 / 0 | CHEBI:52315 rhodamine 110; CHEBI:52672 rhodamine 6G; CHEBI:52334 rhodamine B |
| carboxylic acid anion | 11 | 11 / 0 / 0 | 0 | 0 / 0 / 0 | CHEBI:36149 2-hydroxyglutarate(1-); CHEBI:46828 quinolinate(1-); CHEBI:36148 4-hydroxy-2-oxoglutarate(1-) |
| iron coordination entity | 8 | 8 / 0 / 0 | 0 | 0 / 0 / 0 | CHEBI:30060 potassium hexacyanoferrate(3-); CHEBI:30062 sodium hexacyanoferrate(3-); CHEBI:30059 potassium hexacyanoferrate(4-) |
| benzopyrrole | 5 | 4 / 1 / 0 | 0 | 0 / 0 / 0 | CHEBI:51898 C5-indocyanine; CHEBI:52131 mitoTracker Deep Red 633; CHEBI:52029 dilC18(3) dye |
| halogen molecular entity | 0 | 0 / 0 / 0 | 1 | 0 / 1 / 0 | CHEBI:752817 triclofenol piperazine |

Most of the 2,879 salt memberships that the charge step removed stay out: 306 salts and 11 mixtures come back. Taking a kind in also accepts entities ChEBI does not list, for example
290 salts of permanent ions under cyclic compound.

### Score

688 salts, solvates and mixtures were added to the labels for 174 classes and reviewed blind ($11.31), so there are 11,967. Same labels in both columns, 259 structural classes.

| F1 | before | after |
|---|---|---|
| reviewed labels, recorded salt scopes | 0.9815 | 0.9818 |
| reviewed labels, old blanket rule | 0.9816 | 0.9814 |
| ChEBI labels | 0.5442 | 0.5443 |
| reviewed, 3-star | 0.9671 | 0.9679 |
| reviewed, 2-star | 0.9735 | 0.9736 |
| ChEBI, 3-star | 0.7058 | 0.7061 |

**All of the reviewed gain is by construction.** The labels follow the recorded salt scopes, and the definitions were made to match them. Under the old rule the same change lowers the score slightly instead. The scores say nothing
about whether the readings are right. A mean over 259 classes also hardly moves when ten change.

## Unclear classes

48 classes are unclear on at least one kind.

| class | unclear about | takes in |
|---|---|---|
| CHEBI:15904 long-chain fatty acid | salts | none |
| CHEBI:17087 ketone | solvates | none |
| CHEBI:17188 nucleoside 5'-monophosphate | salts | none |
| CHEBI:22160 acetamides | salts | none |
| CHEBI:22715 benzimidazoles | salts | none |
| CHEBI:22727 benzopyran | salts | none |
| CHEBI:22728 benzopyrrole | salts | salts of permanent ions |
| CHEBI:23066 cephalosporin | salts | none |
| CHEBI:24400 glycoside | salts of permanent ions, solvates | none |
| CHEBI:24471 halogen molecular entity | salts, solvates | salts, salts of permanent ions, solvates |
| CHEBI:24632 hydrocarbon | salts | none |
| CHEBI:24780 imidazoles | salts | none |
| CHEBI:25384 monocarboxylic acid | salts of permanent ions, other mixtures | none |
| CHEBI:25409 monoterpenoid | salts | none |
| CHEBI:25698 ether | salts of permanent ions | none |
| CHEBI:25703 organic phosphate | salts, solvates | none |
| CHEBI:26151 piperidines | salts | none |
| CHEBI:26421 pyridines | salts | salts of permanent ions |
| CHEBI:26513 quinolines | salts, salts of permanent ions | none |
| CHEBI:33308 carboxylic ester | salts of permanent ions, solvates | none |
| CHEBI:33575 carboxylic acid | salts of permanent ions | none |
| CHEBI:33582 carbon group molecular entity | salts, solvates | salts of permanent ions, other mixtures |
| CHEBI:33595 cyclic compound | salts, salts of permanent ions, solvates, other mixtures | salts of permanent ions |
| CHEBI:33655 aromatic compound | salts, salts of permanent ions, solvates, other mixtures | salts of permanent ions |
| CHEBI:33702 polyatomic cation | other mixtures | none |
| CHEBI:33838 nucleoside | salts | none |
| CHEBI:33853 phenols | solvates | none |
| CHEBI:33860 aromatic amine | salts of permanent ions | none |
| CHEBI:33892 iron coordination entity | salts of permanent ions, solvates | salts |
| CHEBI:35259 benzofurans | salts | none |
| CHEBI:35273 quaternary ammonium salt | salts | salts, salts of permanent ions |
| CHEBI:35295 homopolycyclic compound | salts | none |
| CHEBI:35341 steroid | salts, salts of permanent ions, solvates | none |
| CHEBI:36976 nucleotide | salts | none |
| CHEBI:38163 organic heterotetracyclic compound | salts of permanent ions | none |
| CHEBI:38295 azabicycloalkane | salts | none |
| CHEBI:38304 diazolidine | salts | none |
| CHEBI:38337 pyrimidone | salts | none |
| CHEBI:38835 xanthenes | salts | salts of permanent ions |
| CHEBI:39206 dibenzopyridine | salts, other mixtures | none |
| CHEBI:46874 alpha-amino acid ester | salts | none |
| CHEBI:50047 organic amino compound | salts of permanent ions, solvates | none |
| CHEBI:50860 organic molecular entity | salts, solvates | salts of permanent ions, other mixtures |
| CHEBI:51082 nitrate salt | solvates | salts, salts of permanent ions |
| CHEBI:59554 medium-chain fatty acid | salts | none |
| CHEBI:59777 ketal | salts | none |
| CHEBI:59792 thioacetal | salts | none |
| CHEBI:65321 terpenoid indole alkaloid | salts | none |

## Open questions

1. **Is the 3-star reading the right one?** It is the setting that matters most here.
2. **Organic molecular entity and carbon group molecular entity** leave out ordinary salts but take in salts of permanent ions and mixtures. That is what the 3-star entries do, and it may not be intended.
3. A chemist or curator should check the unclear classes first.

## Files

`src/data/charge_scope/salts.tsv` (record), `policy.yaml` (`salts:`), `probes.tsv`; `salt_evidence.tsv`, `salt_consequences.tsv`; scripts `salt_evidence.py`, `salt_scopes.py`, `apply_charge_scopes.py`.
