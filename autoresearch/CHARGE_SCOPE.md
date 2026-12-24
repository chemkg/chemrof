# Charge scope of the mirrored ChEBI classes

2026-12-23, ChEBI release 255. The project decided to work out what each ChEBI class is meant to cover, apply that reading
consistently, and show what it changes. **All readings are made by agents. No curator or chemist has checked them.**

## What ChEBI means

Every one of the 267 mirrored classes now has a recorded scope with its evidence (`src/data/charge_scope/chebi.tsv`):
**223 neutral, 21 anion, 6 cation, 4 zwitterion, 3 salt and 10 of any charge**.

1. **Ions made by proton transfer are out of nearly every neutral class, broad ones included.** Where a member's carboxylate or
   ammonium is also in ChEBI, aromatic compound lists it in 63 of 2,464 cases and carboxylic acid in 22 of 3,274. Organic molecular
   entity lists 7,643 of 7,957. So aromatic compound follows carboxylic acid here, and only "molecular entity" classes, coordination entities, hemes and
   elemental pnictogen take any charge.
2. **Ions that no proton transfer can neutralise are mostly in.** Quaternary ammoniums, flavyliums and similar have no neutral entry
   to stand for them, and ChEBI files them under the structural class about 0.8 times as often as neutral molecules: glycoside 226 of 239, steroid 11 of 11,
   organic phosphate 94 of 118. A plain "net charge zero" rule would have removed them.
   Some classes do leave them out: benzopyran (7 of 291; ChEBI files most of them under anthocyanin classes and has separate chromenylium classes), secondary alcohol, polyol, monocarboxylic acid.
3. **Zwitterions are out of every neutral class.** Aromatic compound lists none of its members' 90 zwitterions, carboxylic acid 4 of 361. Betaines and nitro
   compounds have no uncharged tautomer and count as neutral.
4. **Ions without a neutral entry are listed more often.** Relative to neutral molecules of the same structure, ChEBI lists a proton-transfer ion 0.05 times as often when the neutral
   compound is an entry too, and 0.25 times as often when it is not (zwitterions: 0.07 and 0.34). So even unpartnered ions are mostly left out.

**ChEBI's texts seldom say this.** Reading only name and text, the blind reviewer accepted 161 of 240 proton-transfer ions and 213 of 229 zwitterions that
had the right structure. The scopes rest on how ChEBI files molecules, not on its wording.

### How each scope was decided

Evidence per class: text, name, sibling ion classes, conjugate links, members by charge form against the ChEBI-wide rate, how often a member's ion or zwitterion is a member too,
and how often ChEBI lists each charge form among molecules with the right structure. Fixed thresholds and 15 overrides with reasons are in
`src/data/charge_scope/policy.yaml`. A second agent read the same evidence without seeing the decision: it chose the same scope for 262 of 267 classes.
Smaller classes have few or no cases of their own, so 64 neutral scopes and 148 permanent-ion readings are `PRESUMED`, not clear.

## Applied as policy

- Definitions follow the record through their genus, a differentia or an intersection. No score was consulted. 136 definitions changed, helpers included.
- `tests/test_charge_scope.py` checks each class on real molecules of every charge form (1,928 in all), and fails if a definition contradicts its scope in either direction.
  Loosening either charge genus fails every class that uses it.
- `loop.py try` refuses a change that contradicts a scope, whatever the score.
- Over all 189,597 structures, no definition now contradicts its scope.

## Consequences

Counts are class memberships, so one molecule can count in several classes.

| | before | after |
|---|---|---|
| accepted outside the scope | 52,141 in 128 classes | 0 |
| rejected although the scope covers it | 5,441 | 0 |

| ChEBI's own members that | 3-star | 2-star | 1-star | total |
|---|---|---|---|---|
| **left**: proton-transfer ions | 117 | 330 | 29 | 476 |
| **left**: zwitterions | 60 | 98 | 5 | 163 |
| **left**: permanent ions | 16 | 4 | 2 | 22 |
| **left**: salts, hydrates and mixtures | 289 | 2,588 | 2 | 2,879 |
| **joined**: permanent ions | 616 | 899 | 62 | 1,577 |

**Four fifths of the members that left are salts, not ions.** They follow the "salts are out" convention in force at that point, which these classes had not applied. [SALT_SCOPE.md](SALT_SCOPE.md) has since replaced it.
ChEBI's practice on salts is mixed: it lists 1,553 of 4,059 salts with a ring under cyclic compound (38%, against 58% of neutral ones).

### The refused neutral-genus tries

**The leak was not small.** The 60 classes refused in run 2 accepted 31,955 memberships wrongly, 6.4% of the 499,664 they accepted, covering 13,508 different molecules:
6,920 anions, 1,181 cations, 693 permanent ions, 546 zwitterions and 4,168 salts or mixtures.

- 13 of the 60 did not leak at all, because their structure already needs protonated groups (phosphatidylglycerol, inositol phosphate, neuraminic acids).
- Carboxylic acid leaked 1,165 of 38,902 (3%), and 937 of those were salts: needing an OH does keep most carboxylates out.
- The leak is large where the charged group is not the one the class is about. The median class leaked 2.8%, and 20 classes more than 5%.

| refused class | wrongly accepted | of accepted | anions, cations | zwitterions | permanent ions | salts |
|---|---|---|---|---|---|---|
| aromatic compound | 8,584 | 110,829 | 4,706 | 291 | 0 | 3,587 |
| organic hydroxy compound | 8,382 | 113,727 | 6,403 | 310 | 0 | 1,669 |
| alcohol | 7,712 | 97,188 | 5,545 | 234 | 566 | 1,367 |
| phenols | 1,843 | 28,217 | 1,197 | 107 | 0 | 539 |
| carboxylic acid | 1,165 | 38,902 | 213 | 15 | 0 | 937 |
| secondary amino compound | 1,161 | 11,319 | 312 | 20 | 69 | 760 |
| anilines | 575 | 4,168 | 160 | 10 | 61 | 344 |
| pyridines | 464 | 8,043 | 125 | 3 | 0 | 336 |
| aldehyde | 292 | 3,506 | 246 | 17 | 0 | 29 |
| organic heterotetracyclic compound | 240 | 5,725 | 114 | 4 | 0 | 122 |

### ChEBI members that left, by class

| class | left | 3 / 2 / 1 star | of them salts | examples |
|---|---|---|---|---|
| cyclic compound | 1585 | 166 / 1415 / 4 | 1540 | CHEBI:76600 2-(chloromethyl)pyridine hydrochloride; CHEBI:31280 betazole dihydrochloride; CHEBI:131531 pyridoxamine hydrochloride |
| aromatic compound | 1064 | 115 / 931 / 18 | 814 | CHEBI:33140 pyrazolium; CHEBI:31280 betazole dihydrochloride; CHEBI:23248 cinnamate |
| organic hydroxy compound | 204 | 35 / 168 / 1 | 119 | CHEBI:46097 Htris; CHEBI:39067 [bis(2-hydroxyethyl)amino]acetate; CHEBI:63469 3-hydroxy-3-phenylpropionate |
| carboxylic acid | 131 | 12 / 119 / 0 | 123 | CHEBI:3395 carbidopa; CHEBI:44480 4-nitrophenyl (4-carboxybutyl)phosphonate; CHEBI:52795 ATTO 520-2(1+) |
| pyridines | 101 | 31 / 68 / 2 | 85 | CHEBI:76600 2-(chloromethyl)pyridine hydrochloride; CHEBI:131531 pyridoxamine hydrochloride; CHEBI:30961 pyridoxine hydrochloride |
| alcohol | 74 | 25 / 49 / 0 | 30 | CHEBI:63035 sulfocholine; CHEBI:15870 betaine aldehyde hydrate; CHEBI:63469 3-hydroxy-3-phenylpropionate |
| phenols | 53 | 5 / 47 / 1 | 31 | CHEBI:32804 4-hydroxymandelate; CHEBI:27996 (R)-4-hydroxymandelate; CHEBI:17210 (S)-4-hydroxymandelate |
| monocarboxylic acid | 27 | 8 / 19 / 0 | 21 | CHEBI:18306 thiamine(1+) carboxylic acid; CHEBI:3395 carbidopa; CHEBI:52792 ATTO 465-2(1+) |
| benzimidazoles | 23 | 1 / 18 / 4 | 17 | CHEBI:50358 pantoprazole(1-); CHEBI:228250 N-(1H-1,3-benzodiazol-2-yl)carbamate; CHEBI:31409 Clemizole hydrochloride |
| quinone | 23 | 1 / 21 / 1 | 4 | CHEBI:58417 3-demethylubiquinone-9(1-); CHEBI:231825 3-demethylubiquinone(1-); CHEBI:192516 polyporic acid anion(1-) |
| secondary alcohol | 21 | 5 / 16 / 0 | 6 | CHEBI:3134 bitolterol mesylate; CHEBI:59191 (S)-bitolterol mesylate; CHEBI:59190 (R)-bitolterol mesylate |
| isoindoles | 16 | 0 / 16 / 0 | 5 | CHEBI:234542 (8R)-6-chloro-2,4-dihydroxy-8-methyl isoindolinone(1-); CHEBI:135514 chlorisondamine; CHEBI:760463 ly-3143921 monohydrate |

### ChEBI members that joined, by class

| class | joined | 3 / 2 / 1 star | examples |
|---|---|---|---|
| cyclic compound | 569 | 195 / 350 / 24 | CHEBI:15761 N-methylpyridinium; CHEBI:50947 1,1-dimethylaziridinium; CHEBI:36119 isochromenylium |
| glycoside | 226 | 57 / 169 / 0 | CHEBI:31967 pelargonidin 3-O-beta-D-glucoside; CHEBI:74793 peonidin 3-O-beta-D-glucoside; CHEBI:27475 cyanidin 3-O-beta-D-galactoside |
| carboxylic ester | 100 | 35 / 64 / 1 | CHEBI:15355 acetylcholine; CHEBI:145653 carpronium; CHEBI:6804 methacholine |
| organic phosphate | 94 | 50 / 39 / 5 | CHEBI:18132 phosphocholine; CHEBI:4753 ecothiopate; CHEBI:61809 6-(O-phosphocholine)oxyhexanoic acid |
| organic amino compound | 84 | 31 / 49 / 4 | CHEBI:145698 amezinium; CHEBI:83553 N(4)-bis(aminopropyl)spermidine(1+); CHEBI:11222 1-[(4-amino-2-methylpyrimidin-5-yl)methyl]pyridinium |
| ether | 42 | 20 / 22 / 0 | CHEBI:145698 amezinium; CHEBI:166833 dodeclonium; CHEBI:65346 aclidinium |
| beta-D-glucoside | 39 | 39 / 0 / 0 | CHEBI:31967 pelargonidin 3-O-beta-D-glucoside; CHEBI:74793 peonidin 3-O-beta-D-glucoside; CHEBI:28426 cyanidin 3-O-beta-D-glucoside |
| glucoside | 39 | 39 / 0 / 0 | CHEBI:31967 pelargonidin 3-O-beta-D-glucoside; CHEBI:74793 peonidin 3-O-beta-D-glucoside; CHEBI:28426 cyanidin 3-O-beta-D-glucoside |
| nucleotide | 28 | 23 / 3 / 2 | CHEBI:14648 NMN(+); CHEBI:15763 nicotinic acid D-ribonucleotide; CHEBI:137395 pyridinium-3,5-biscarboxylic acid mononucleotide |
| aromatic amine | 26 | 15 / 7 / 4 | CHEBI:145698 amezinium; CHEBI:11222 1-[(4-amino-2-methylpyrimidin-5-yl)methyl]pyridinium; CHEBI:18385 thiamine(1+) |

All 267 classes: `charge_consequences.tsv`.

### Score

Both columns use the new labels, so they compare definitions only. Macro averages over the 259 structural classes; the star rows cover 196 classes.

| F1 | run 2 definitions | with charge scopes |
|---|---|---|
| **reviewed labels** | 0.973 | **0.982** |
| reviewed, 3-star | 0.906 | 0.968 |
| reviewed, 2-star | 0.968 | 0.974 |
| ChEBI labels | 0.541 | 0.544 |
| ChEBI, 3-star | 0.692 | 0.706 |
| ChEBI, 2-star | 0.377 | 0.378 |
| origin track (8 classes), reviewed | 0.821 | 0.845 |

- Run 2's definitions scored 0.978 on the old labels and 0.973 on these: the old sample could not see the charge errors.
- **The gain in the reviewed score is partly by construction.** A label's charge half now comes from the recorded scope, and only its structure half from the blind reviewer.
  The ChEBI score does not depend on that, and it rose slightly too, most on 3-star entries.

## Labels added

944 ions, zwitterions and neutral counterparts for 175 classes that had none of a kind, where ChEBI has any. They were reviewed blind, and 872 open charge questions were answered under
both charge options ($12.69). There are 11,279 labels. Charged and uncharged molecules are weighted separately, so the extra ones do not skew the score.

## Unclear classes

32 classes are unclear on at least one point. The value in force is a fallback, not a finding.

| class | unclear | in force | second reader |
|---|---|---|---|
| CHEBI:15734 primary alcohol | permanent ions | neutral, permanent ions out, zwitterions out | neutral; permanent ions yes; zwitterions unclear |
| CHEBI:17478 aldehyde | permanent ions | neutral, permanent ions in, zwitterions out | neutral; permanent ions yes; zwitterions no |
| CHEBI:18303 phosphatidyl-L-serine | scope | neutral, permanent ions in, zwitterions out | neutral; permanent ions unclear; zwitterions unclear |
| CHEBI:18379 nitrile | scope | neutral, permanent ions in, zwitterions out | neutral; permanent ions unclear; zwitterions unclear |
| CHEBI:22063 sulfoxide | scope | neutral, permanent ions in, zwitterions out | neutral; permanent ions unclear; zwitterions no |
| CHEBI:22715 benzimidazoles | permanent ions | neutral, permanent ions in, zwitterions out | neutral; permanent ions yes; zwitterions unclear |
| CHEBI:22728 benzopyrrole | zwitterions | neutral, permanent ions in, zwitterions out | neutral; permanent ions yes; zwitterions unclear |
| CHEBI:24480 heme o | scope | either | neutral; permanent ions unclear; zwitterions unclear |
| CHEBI:24897 isoindoles | permanent ions, zwitterions | neutral, permanent ions out, zwitterions out | neutral; permanent ions unclear; zwitterions yes |
| CHEBI:25384 monocarboxylic acid | permanent ions | neutral, permanent ions out, zwitterions out | neutral; permanent ions yes; zwitterions no |
| CHEBI:25409 monoterpenoid | permanent ions | neutral, permanent ions in, zwitterions out | neutral; permanent ions yes; zwitterions unclear |
| CHEBI:25698 ether | zwitterions | neutral, permanent ions in, zwitterions out | neutral; permanent ions yes; zwitterions yes |
| CHEBI:26191 polyol | zwitterions | neutral, permanent ions out, zwitterions out | neutral; permanent ions unclear; zwitterions yes |
| CHEBI:26513 quinolines | permanent ions | neutral, permanent ions in, zwitterions out | neutral; permanent ions yes; zwitterions unclear |
| CHEBI:26878 tertiary alcohol | permanent ions, zwitterions | neutral, permanent ions out, zwitterions out | neutral; permanent ions yes; zwitterions yes |
| CHEBI:26935 tetraterpenoid | zwitterions | neutral, permanent ions in, zwitterions out | neutral; permanent ions unclear; zwitterions yes |
| CHEBI:27136 triol | permanent ions, zwitterions | neutral, permanent ions out, zwitterions out | neutral; permanent ions yes; zwitterions yes |
| CHEBI:27933 beta-lactam antibiotic | zwitterions | neutral, permanent ions in, zwitterions out | neutral; permanent ions yes; zwitterions yes |
| CHEBI:30879 alcohol | permanent ions | neutral, permanent ions out, zwitterions out | neutral; permanent ions unclear; zwitterions unclear |
| CHEBI:33575 carboxylic acid | permanent ions | neutral, permanent ions in, zwitterions out | neutral; permanent ions yes; zwitterions no |
| CHEBI:33822 organic hydroxy compound | permanent ions | neutral, permanent ions in, zwitterions out | neutral; permanent ions yes; zwitterions no |
| CHEBI:33853 phenols | permanent ions | neutral, permanent ions in, zwitterions out | neutral; permanent ions yes; zwitterions no |
| CHEBI:35273 quaternary ammonium salt | scope | salt | salt |
| CHEBI:37141 organobromine compound | scope, permanent ions | neutral, permanent ions out, zwitterions out | either |
| CHEBI:37143 organofluorine compound | scope | neutral, permanent ions in, zwitterions out | either |
| CHEBI:38163 organic heterotetracyclic compound | scope | neutral, permanent ions in, zwitterions out | neutral; permanent ions yes; zwitterions unclear |
| CHEBI:38337 pyrimidone | scope | neutral, permanent ions in, zwitterions out | neutral; permanent ions unclear; zwitterions unclear |
| CHEBI:50994 primary amino compound | permanent ions | neutral, permanent ions out, zwitterions out | neutral; permanent ions unclear; zwitterions no |
| CHEBI:50996 tertiary amino compound | scope | neutral, permanent ions in, zwitterions out | neutral; permanent ions yes; zwitterions no |
| CHEBI:51323 cinchona alkaloid | scope | neutral, permanent ions in, zwitterions out | either |
| CHEBI:62552 polyacyl alpha,alpha-trehalose derivative | scope | neutral, permanent ions in, zwitterions out | either |
| CHEBI:83403 monochlorobenzenes | permanent ions | neutral, permanent ions out, zwitterions out | neutral; permanent ions unclear; zwitterions unclear |

The largest open cases are organobromine and organofluorine compound: their ions are listed as often as neutral molecules when judged by structure (13 of 64 anions for fluorine), but rarely when the
neutral partner is an entry too (5 of 73).

## Decided since

- Whether an ion is permanent no longer depends on the resonance form drawn ([REVIEW.md](REVIEW.md)). 88 entries changed form, so counts on this page differ slightly from the record. No scope changed.
- Permanent ions stay in neutral classes as recorded. "Neutral" means no ion made by gaining or losing a proton and no zwitterion; it does not mean "no net charge".
- Salts are read class by class as well: [SALT_SCOPE.md](SALT_SCOPE.md). That replaces the blanket "salts are out" rule used on this page.
- The three further unsupported findings are withdrawn with a reason, like the first 17.

## Files

`src/data/charge_scope/` (record, policy, test molecules, README); `charge_evidence.tsv`, `charge_consequences.tsv`; scripts `charge_evidence.py`, `charge_scopes.py`,
`apply_charge_scopes.py`, `charge_consequences.py`.
