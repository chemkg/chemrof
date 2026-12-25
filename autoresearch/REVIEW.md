# Follow-up to the code reviews

2026-12-24, ChEBI release 255. Up to "Scores" this page is about the first review; the second has a section at the end.

The first review of the pull request made five claims without running any code. Each was reproduced with the evaluator and RDKit first.
**Four hold and are fixed. The isoflavonoid one is right about the labels, but the definition keeps its reading and now says so.** As before, agents did all of this and no chemist has checked it.

| claim | reproduced | outcome |
|---|---|---|
| quaternary ammonium salt takes only halides | yes: 3 reviewed members rejected | any counter-anion; the cation is now a class of its own |
| hydrochloride lets in quaternary chlorides | yes: carbachol, thiamine chloride and 119 more | the base must have taken up the proton |
| isoflavonoid rejects fused types | yes: 2 reviewed labels | kept, stated in the description, marked as a known disagreement |
| component matching differs from its OWL axiom | yes: 38 class–entry pairs in ChEBI | the evaluator now matches a component as it is |
| permanent ion depends on the drawing | yes, and class verdicts did too | one resonance form is chosen before anything is evaluated |

## Component groupings: evaluator and OWL axiom

The axiom says `has part some C`. The evaluator also accepted a component whose *neutral parent* is in C. Tetramethylammonium fluoresceinate counted as a xanthene salt, although its
part is a dianion that the class for xanthenes leaves out.

| option | consequence |
|---|---|
| **A. Match the component as it is (done, recommended)** | Evaluator and axiom agree exactly. 38 class–entry pairs (18 entries) leave five classes, mostly choline salts of aromatic acids; ChEBI lists 16 of them. A definition that wants the salts of an acid's anion must say so, with an `AcidAnionGroupingClass` in `component_in_class`. |
| B. Keep neutral-parent matching and put it in the axiom | `has part some (C or conjugate base of some C or ...)`. Nothing leaves, but every use of the metaclass takes in ions of members, also where the recorded charge scope leaves them out. |
| C. Keep both and call the axiom an approximation | No change now. A reasoner and the evaluator would keep giving different members, and work built on the metaclass inherits that. |

A was chosen because nothing in the schema is lost: B can be written for one class with the existing metaclasses, and A cannot be recovered from B. It is a separate change, so it can be reversed alone.
To get the 16 memberships back, add the conjugate bases to the component class of cyclic and aromatic compound.

## Permanent ions and resonance forms

Of ChEBI's entries, 1,582 have a positive charge that can be drawn on more than one atom.

- **88 entries change their form.** 25 cations become permanent (pyranoanthocyanins and rhodamines drawn with `=[OH+]` or `=[NH2+]`), 27 permanent ions become cations (guanidinium, tetrazolium and Victoria blue
  types drawn with the charge on a nitrogen without hydrogen), 19 neutral entries become zwitterions (betalains) and 4 the reverse, and 13 salts change kind.
- **About 520 entries had a verdict on some class that depended on the drawing**, some 850 class–entry pairs, mostly ether (243) and diether (134). Now none does. This is a new kind in `chemrof check-invariance`: `resonance`.
- **The rule:** take the form with the most intact aromatic rings. If its charge can be lost as a proton, the ion is not permanent. Flavyliums stay permanent, with or without hydroxy groups.
  Asking only whether some proton can be lost would have made every hydroxyflavylium, and ethidium, an ordinary cation.
- No recorded charge or salt scope changed; eight charge and two salt certainties did. The second readings were made on the earlier counts, which differ by a few entries.

How it works: [representation invariance](../src/docs/representation-invariance.md#resonance-forms).

## Isoflavonoid

The class text is "any 1-benzopyran with an aryl substituent at position 3". Under the recorded convention a fused ring counts unless the class says otherwise, which gives the labels for toxicarol and lupinalbin F.
ChEBI files these types elsewhere: rotenoids, pterocarpans and coumestans are classes beside isoflavonoid, not under it. It lists 20 of 232 compounds with such a ring as isoflavonoids, and none of the 54 at 3 stars.
Taking them in lowers the ChEBI F1 from 0.876 to 0.772 and the reviewed F1 from 0.990 to 0.984.

So ChEBI's filing was followed. The labels are unchanged, because definitions must not decide labels. A chemist should settle this one: common usage groups them with the isoflavonoids.

## Why the loop kept these definitions

- **The keep rule compares a mean before and after a change.** It never asked which labels a definition contradicts. Quaternary ammonium salt scored 0.97 with three contradicted labels, because each stands for few molecules.
- **Both restrictions come from the first run**, which was scored against ChEBI and before the labels existed. The halide pattern was the first definition of its class. `!x3` raised isoflavonoid from 0.72 to 0.84.
- **The second run never tried the quaternary salt**, and tried only the charge of isoflavonoid.
- The loop did not produce the hydrochloride fault. It came with the salt scopes, which let the class take salts of permanent ions.

## Labels the definitions contradict

**785 of 11,913 decided labels (6.6%) in 162 classes**: 525 reviewed members that a definition rejects and 260 reviewed non-members that it accepts. All are in
[`disagreements.tsv`](../src/data/reviewed_labels/disagreements.tsv), and a test fails when the list is out of date. Two are kept on purpose. **The other 783 are known but were not examined one by one**; half of them have low reviewer confidence.

- Most: L-proline derivative 25, monosaccharide 19, terpenoid indole alkaloid 18, branched-chain fatty acid 17, tripeptide 16, sulfoxide, amino disaccharide 15 each.
- 38 more turn on the same fused-ring convention as isoflavonoid, in 16 classes, most in benzimidazoles (7), pyridines (6) and spiro compound (5). They deserve the same question first.
- The 6.6% is not an error rate. The sample takes far more from the cases where ChEBI and a definition disagree.

## Scores after the first review

Same labels in both columns (11,981, with 14 new blind reviews of newly accepted salts). 259 structural classes.

| F1 | before | after |
|---|---|---|
| reviewed labels | 0.981 | 0.982 |
| ChEBI labels | 0.544 | 0.544 |

| class | joined (ChEBI members) | left (ChEBI members) | reviewed F1 | ChEBI F1 |
|---|---|---|---|---|
| quaternary ammonium salt | 57 (13) | 0 | 0.971 → 1.000 | 0.502 → 0.495 |
| hydrochloride | 2 (1) | 121 (0) | 0.977 → 1.000 | 0.433 → 0.464 |
| isoflavonoid | 0 | 2 (1) | 0.984 → 0.990 | 0.876 → 0.876 |
| xanthenes | 15 (9) | 1 (0) | 0.987 → 0.999 | 0.830 → 0.833 |
| all 68 classes that changed | 375 (61) | 742 (109) | | |

297 entries have a changed verdict. Per class, with examples: `review_consequences.tsv`. The three fixed definitions were changed after seeing which labels they missed, so their reviewed scores are not independent evidence. For the salts,
12 of 12 newly accepted ones were then judged members by a reviewer who saw only the class text and the structure.

## Second review

Three further claims about how salts are recognised, again made without running code. All three hold.

| claim | reproduced | fix |
|---|---|---|
| salts of permanent organic anions count as ordinary salts | yes: sodium tetraphenylborate; 22 ChEBI entries | either sign counts. Borates, and complexes such as ferrocyanide, which contain carbon and so are organic here |
| a strong acid makes a salt without a base | yes: acetic acid with HCl; 5 ChEBI entries | something must be able to take the proton. For a strong acid that includes N-oxides, carboxylates and sulfilimines |
| the base pattern matches nitro and nitrone nitrogens | yes: nitrobenzene; no hydrochloride in ChEBI rests on one | the nitrogen must be uncharged |

- **Betaine hydrochlorides stay out of hydrochloride.** The reviewer was unsure about them. ChEBI has four whose proton is only on the acid group, and lists none under hydrochloride. The one at 3 stars, (R)-oleoylcarnitine hydrochloride,
  is filed as a quaternary ammonium salt and an organic chloride salt. The definitions agree with that.
- **Memberships:** 64 join (18 listed by ChEBI) and 3 leave (1 listed), in seven classes. Most are metal cyanide salts and borates joining organic molecular entity and carbon group molecular entity, which take in salts of permanent ions;
  ChEBI does not list the cyanides there.
- **Scores:** reviewed F1 0.982 and ChEBI F1 0.544, both unchanged. 786 labels are contradicted, one more than before: the pyronin B–FeCl3 complex under iron coordination entity, which ChEBI lists and the label leaves out.
- **One scope is worded differently.** Iron coordination entity now takes in ordinary salts and salts of permanent ions. Its cyanide complexes moved to the second kind, which left too few cases to decide the first by threshold, so an
  override keeps it: seven ordinary salts are 3-star members.
- **Left as it is:** one component that is acid and base at once, such as an amino acid, still makes a salt of any second component. That covers eight ChEBI entries, among them co-crystals of proline.
