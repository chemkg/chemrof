# Identifier policy

This page sets out how ChEMROF identifies molecules and grouping classes. It
answers [issue #85](https://github.com/chemkg/chemrof/issues/85) ("Make rules for
IRI selection"). The policy has three rules:

1. **Keep ChEBI IDs** wherever a ChEBI entry exists.
2. **New molecules** (for example the ~279k entities that `chemrof saturate`
   generates and ChEBI lacks) get deterministic IRIs built from their standard
   InChIKey. No minting authority is involved.
3. **Grouping classes** get a content-based hash of their logical definition
   instead of a minted serial number.

Rules 2 and 3 are deterministic: anyone with the structure or the definition can
compute the identifier without asking a registry.

## Configuration

None of the choices on this page are fixed in the schema or in code. They are set
in the `identifiers:` section of the repository's `config.yaml`, next to the
LinkML `generator_args` (`gen-project` ignores the extra section). The section
lists every option with its default, the way the file already "illustrates" the
generator defaults. `chemrof.identifier_policy.IdentifierPolicy` reads it, and
rejects unknown keys. `chemrof grouping-id --config FILE` uses it, and options
such as `--references`, `--id-mode` and `--hash-length` override single settings.
The schema stays generic: it may gain plain slots such as `definition_hash` and
`exact_match`, but it holds no prefixes, ID patterns or policy choices.

| setting | default | alternatives / meaning |
|---|---|---|
| `molecule.prefix`, `molecule.namespace` | `chemrof.inchikey`, `https://w3id.org/chemrof/inchikey/` | any prefix and namespace |
| `molecule.inchikey` | `standard` | `any` also accepts non-standard keys |
| `molecule.qualifiers`, `molecule.qualifier_separator` | `{zwitterion: zwitterion, racemate: racemate}`, `.` | add, rename or drop qualifiers |
| `molecule.collision_fallback_namespace` | `https://w3id.org/chemrof/ChemicalEntity/` (InChI IRIs) | another namespace, or `null` for no fallback |
| `grouping.prefix`, `grouping.namespace` | `chemrof.grouping`, `https://w3id.org/chemrof/grouping/` | any prefix and namespace |
| `grouping.id_mode` | `stable_id` | `hash_as_id` (see [mode choice](#1-edits-change-the-hash-new-class-or-stable-id-plus-versioned-hash)) |
| `grouping.references` | `id` | `hash` (Merkle over the genus chain) |
| `grouping.preserve_id_prefixes` | `[CHEBI]` | ids with these prefixes are never replaced |
| `grouping.include_metaclass` | `true` | `false` hashes the slots only |
| `grouping.hash.version` | `g1` | the tag in front of every hash; change it when any rule changes |
| `grouping.hash.algorithm` | `sha256` | any `hashlib` algorithm |
| `grouping.hash.encoding`, `lowercase` | `base32`, `true` | `hex`; upper case |
| `grouping.hash.length` | `20` (100 bits with base32) | characters kept after the tag |
| `grouping.hash.domain_tag` | `chemrof-grouping` | hashed before the canonical form |
| `grouping.slots.*` | see [canonical form](#the-definition-hash) | the role of each definition slot, including `excluded` |
| `extra_prefixes` | `{xsd: ...}` | prefixes used in definitions but not declared by the schema |

Other prefixes (`CHEBI`, `chemrof`) come from the schema's prefix map.

Two settings change what an ID *means*, and Chris may choose either combination:

- **stable ID plus versioned hash** (`id_mode: stable_id`, `references: id`, the
  default). A class keeps its ID through edits. The current hash is a property, and
  an edit changes only that class's hash.
- **hash as the ID** (`id_mode: hash_as_id`, usually with `references: hash`). The
  ID is the current content hash. Every edit makes a new class (the old one gets
  `replaced_by`), and with Merkle references the change cascades to all
  descendants.

## Identifier forms

| what | CURIE | IRI |
|---|---|---|
| molecule in ChEBI | `CHEBI:16977` | `http://purl.obolibrary.org/obo/CHEBI_16977` |
| molecule not in ChEBI | `chemrof.inchikey:QNAYBMKLOCPYGJ-REOHCLBHSA-N` | `https://w3id.org/chemrof/inchikey/QNAYBMKLOCPYGJ-REOHCLBHSA-N` |
| zwitterion not in ChEBI | `chemrof.inchikey:QNAYBMKLOCPYGJ-REOHCLBHSA-N.zwitterion` | `https://w3id.org/chemrof/inchikey/QNAYBMKLOCPYGJ-REOHCLBHSA-N.zwitterion` |
| racemate not in ChEBI | `chemrof.inchikey:QNAYBMKLOCPYGJ-REOHCLBHSA-N.racemate` | `https://w3id.org/chemrof/inchikey/QNAYBMKLOCPYGJ-REOHCLBHSA-N.racemate` |
| grouping class in ChEBI | `CHEBI:15889` | `http://purl.obolibrary.org/obo/CHEBI_15889` |
| grouping class not in ChEBI | `chemrof.grouping:g165l5umsf4o73rno3qmvq` | `https://w3id.org/chemrof/grouping/g165l5umsf4o73rno3qmvq` |
| schema element (class, slot, enum) | `chemrof:carbon_atom_count` | `https://w3id.org/chemrof/carbon_atom_count` |

### Prefixes

Two new prefixes are proposed as the defaults (`molecule.prefix` and
`grouping.prefix` in the config), both sub-namespaces of `chemrof`:

| prefix | expansion |
|---|---|
| `chemrof.inchikey` | `https://w3id.org/chemrof/inchikey/` |
| `chemrof.grouping` | `https://w3id.org/chemrof/grouping/` |

On 2026-12-12 neither prefix existed in [Bioregistry](https://bioregistry.io)
(`/api/registry/chemrof.inchikey` and `/api/registry/chemrof.grouping` return
"Prefix not found"). Neither did `chemrof.ik`, `chemrof.molecule`, `chemrof.g`,
`chemrofg` or `chemrofik`. `chemrof` itself is registered, with
`rdf_uri_format` `https://w3id.org/chemrof/$1`, so the two sub-namespaces sit
inside an IRI space ChEMROF already controls. Both need a w3id redirect rule and
a Bioregistry entry (`part_of: chemrof`). The prefixes live in the config, not in
the schema's prefix map. The code adds them to the schema's prefixes when it
expands CURIEs.

**Why not reuse `INCHIKEY:`?** The converter and `chemrof saturate` currently write
`INCHIKEY:<key>`. Bioregistry's `inchikey` prefix has no RDF IRI form (its
`uri_format` is a ChemSpider search), and it names a hash of a standard InChI, not
a ChEMROF entity. ChEMROF needs entities that one standard InChIKey cannot tell
apart (a zwitterion and its uncharged tautomer, a racemate and the stereo-unspecified
compound). So ChEMROF IRIs live in its own namespace, and the plain key is kept as
the value of `inchi_key_string` and as a mapping (below).

## Molecules

### Which InChIKey

The IRI uses the **standard InChIKey** (InChI version 1, standard flag `S` in the
second block, as in `...-UHFFFAOYSA-N`). Never use a non-standard InChIKey: its
`N` flag does not record which InChI options made it, so one structure can get
several non-standard keys.

Standard InChI fixes what the key does and does not distinguish:

- **Stereoisomers** get different keys. The second block hashes the stereo layers,
  so L-alanine (`QNAYBMKLOCPYGJ-REOHCLBHSA-N`), D-alanine
  (`QNAYBMKLOCPYGJ-UWTATZPHSA-N`) and stereo-unspecified alanine
  (`QNAYBMKLOCPYGJ-UHFFFAOYSA-N`) have different IRIs.
- **Stereo-unspecified** means the key has no stereo layers (`UHFFFAOYSA`). That is
  also how a structure drawn without wedges comes out, which matches ChEBI's
  stereo-agnostic parent classes ("alanine").
- **Racemates** cannot be expressed in standard InChI: a racemate drawn flat gets the
  stereo-unspecified key. ChEMROF models a racemate as a `RacemicMixture` of two
  enantiomers. Its IRI is the IRI of the enantiomer with the lexicographically
  smaller key plus `.racemate`. `chemrof saturate` already does this
  (`chemrof:rac-<key>`). With several stereocentres each enantiomer pair gets its own
  racemate, which is why the key is an enantiomer's and not the stereo-agnostic
  parent's.
- **Zwitterions** share their standard InChI with the uncharged tautomer, because
  standard InChI normalises the mobile proton. For example, `C[C@H]([NH3+])C([O-])=O`
  and L-alanine both give `QNAYBMKLOCPYGJ-REOHCLBHSA-N`. A zwitterion gets the uncharged form's
  key plus `.zwitterion`. `chemrof saturate` already does this
  (`chemrof:zwitterion-<key>`).
- **Other tautomers** that standard InChI merges share an IRI. This is accepted:
  ChEMROF's tautomer generator is off by default. If two such tautomers must be kept
  apart, the second one uses the InChI fallback below.
- **Structures with no InChI** (for example dative bonds to a metal) keep the
  current `chemrof:smiles-<sha1 of SMILES, 16 hex>` fallback.

The qualifier comes after the 27-character key, so the key can always be read back
from the IRI. The qualifiers and their separator are configured
(`molecule.qualifiers`, `molecule.qualifier_separator`), and
`IdentifierPolicy.molecule_curie(key, qualifier)` builds the CURIE. A qualifier
that is not configured is an error.

### InChIKey collisions

An InChIKey is a hash, and real collisions are known (they are very rare: the
first block is a 65-bit hash of the connectivity layer). Every molecule record
stores its full standard InChI (`inchi_string`) next to `inchi_key_string`, and
loading checks that a key maps to one InChI. On a collision both entities fall back
to the existing InChI-based IRI scheme (see [URI Encoding of InChIs](uris.md)):
`https://w3id.org/chemrof/ChemicalEntity/<percent-encoded InChI>`. That scheme
stays deterministic and lossless, but its IRIs are long, which is why it is no
longer the default.

### ChEBI IDs and InChIKey IRIs

- **A molecule in ChEBI** keeps its CHEBI ID as primary IRI. ChEMROF does not create
  a second node for it. Its key goes in `inchi_key_string`, and the SSSOM mappings
  that ship with ChEMROF state `CHEBI:16977 skos:exactMatch
  chemrof.inchikey:QNAYBMKLOCPYGJ-REOHCLBHSA-N`. So anyone who computed the
  InChIKey IRI for a structure can find its ChEBI ID.
- **A molecule only in ChEMROF** has the InChIKey IRI as primary. It maps to the
  plain key with `chemrof.inchikey:K skos:exactMatch inchikey:K`. The `.zwitterion`
  and `.racemate` forms map to the plain key with `skos:relatedMatch`.
- **When ChEBI later adds a molecule** ChEMROF already has under an InChIKey IRI, the
  CHEBI ID becomes primary. The InChIKey IRI is obsoleted with `replaced_by` the
  CHEBI ID and kept in the mappings. Because the IRI is deterministic, other people
  may have computed and used it, so it must keep resolving.
- **ChEBI duplicates**: when several CHEBI entries share a standard InChIKey (ChEBI's
  own duplicates, or a zwitterion and its neutral form), the mapping is
  one-to-many. Only the entry whose charge state and qualifier match gets
  `exactMatch`, and the others get `relatedMatch`.

## Grouping classes

A grouping class is defined by data: an instance of a grouping metaclass such as
`GroupingBySmarts` or `GroupingByGenusAndRangeRestriction` (see
[Grouping Definitions](grouping-definitions.md)). Its **definition hash** is
computed from that data.

### The definition hash

`chemrof grouping-id` computes it, in `chemrof.grouping.identifier`. All of the
settings below come from `grouping.*` in the config. The values shown are the
defaults (version `g1`).

**Canonical form.** It holds the metaclass and the logical slots only. Which slot
is which is configured under `grouping.slots`: the roles `reference`,
`reference_set`, `number`, `iri`, `string`, `value`, `nested_set` and `excluded`.

| included | excluded |
|---|---|
| metaclass; `genus`, `subtype_of`; `smarts_string`; `on_property`, `min_value`, `max_value`, `value`, `value_datatype`; `counted_group`; `differentiae`; `intersection_of_classes`, `union_of_classes`; `conjugate_base_of`, `conjugate_acid_of`, `zwitterion_of`; `component_in_class` | `id`, `name`, `description`, `classification_examples`, `cxsmiles_string`, mappings, `replaced_by` |

A definition with a slot that has no role is an error, so a newly added
logical slot cannot be left out of the hash by accident. The normalisation rules
are:

- set-valued slots (`subtype_of`, `intersection_of_classes`, `union_of_classes`,
  `differentiae`) are sorted and de-duplicated;
- numbers are written as plain decimals (`16`, `16.0` and `"16"` are equal), and
  booleans as `true`/`false`;
- CURIEs are expanded to IRIs with the schema's prefix map, so the hash does not
  depend on which prefix a file used;
- a reference to another grouping is that grouping's IRI (`references: id`, the
  default). With `references: hash` (Merkle) it is that grouping's own hash, so
  the hash covers the whole genus chain;
- SMARTS strings are used as written, with surrounding whitespace stripped (see the
  SMARTS section below).

**Encoding.** The canonical form is serialised as JSON (sorted keys, no
whitespace, UTF-8) and prefixed with `<domain_tag>-<version>\n`
(`chemrof-grouping-g1\n`). It is hashed with `algorithm` (SHA-256), and the hash
is `version` followed by the first `length` characters of the encoded digest. By
default that is `g1` plus 20 characters of lower-case RFC 4648 base32: 100 bits,
22 characters. The `g1` tag
names the canonicalisation rules. A rule change means a new tag (`g2`), and both
hashes can be carried during a transition.

The output columns are id, name, definition hash, the ID the policy assigns, and
(with `--canonical`) the hashed form:

```console
$ chemrof grouping-id --only CHEBI:15889 --only chemrof:AldoseOrKetose
CHEBI:15889             sterol                 g1ue4n55tp3keatgsi6ors  CHEBI:15889
chemrof:AldoseOrKetose  aldose or ketose unit  g165l5umsf4o73rno3qmvq  chemrof:AldoseOrKetose
$ chemrof grouping-id --only CHEBI:15889 --only chemrof:AldoseOrKetose --id-mode hash_as_id --references hash
CHEBI:15889             sterol                 g1jnd2o7b7na3j3x7aysy2  CHEBI:15889
chemrof:AldoseOrKetose  aldose or ketose unit  g1mjzclghfliyskorsjv6s  chemrof.grouping:g1mjzclghfliyskorsjv6s
$ chemrof grouping-id --only CHEBI:15889 --canonical
CHEBI:15889  sterol  g1ue4n55tp3keatgsi6ors  CHEBI:15889  {"differentiae":[{"max_value":"30","min_value":"27","on_property":"https://w3id.org/chemrof/carbon_atom_count"}],"genus":"http://purl.obolibrary.org/obo/CHEBI_36834","metaclass":"GroupingByGenusAndDifferentiae"}
```

The CHEBI ID is kept in both modes, because `CHEBI` is in
`preserve_id_prefixes`.

## Evidence: the 141 grouping definitions

`chebi-scratch/identifiers/analyse.py` hashes the 141 definitions in
`src/data/examples/valid` (121 ChEBI classes, 12 ChEMROF helper classes and 8
counted groups). It also evaluates them on the benchmark reference set and
compares them with the first version of the same definitions from the previous
round (`chebi-scratch/identifiers/round0_defs.py`). The output is in
`chebi-scratch/identifiers/` (`hashes.tsv`, `extensional_duplicates.tsv`,
`analysis.txt`).

**Hash examples** (stable-reference mode `--references id`, and Merkle mode):

| class | definition (abridged) | id references | Merkle |
|---|---|---|---|
| CHEBI:46883 carboxy group | `MolecularComponentGroupingClass`, SMARTS `[CX3](=O)[OX2H1]` | `g1vgvpu52dla3lckn6hl6a` | `g1vgvpu52dla3lckn6hl6a` |
| CHEBI:33575 carboxylic acid | `GroupingBySmarts`, genus organic molecular entity | `g1u65zed2m3uw2depihgcf` | `g15gwnnzcbriidbhc7oh3t` |
| CHEBI:35692 dicarboxylic acid | genus carboxylic acid, exactly 2 carboxy groups | `g1vv5jpzipdiwyzfxnrjqp` | `g1ebhsjamns7nb5gadprwi` |
| CHEBI:15889 sterol | genus 3-hydroxy steroid, 27 to 30 carbons | `g1ue4n55tp3keatgsi6ors` | `g1jnd2o7b7na3j3x7aysy2` |
| CHEBI:35381 monosaccharide | genus aldose-or-ketose, ring, carbon, heteroatom and carboxy limits | `g1xpulaqc4advmq6h2exun` | `g14exdq5xcs3ourwdogi4x` |
| chemrof:AldoseOrKetose | union of aldose unit and ketose unit | `g165l5umsf4o73rno3qmvq` | `g1mjzclghfliyskorsjv6s` |

A counted group with no references has the same hash in both modes.

**1. Collisions: none.** All 141 definitions have distinct hashes in both modes.
At 100 bits, an accidental collision is expected only after about 2^50 definitions.

**2. Extensional duplicates: 1 pair.** The reference set is the benchmark's sample
(up to 500 ChEBI members and 500 genus non-members per ChEBI class, seed 42) plus
every classification example. That is 44,889 molecules, of which 42,999 parse in
RDKit. All 133 molecule groupings (the 8 counted groups excluded) were evaluated on
the full set. One pair hashes differently but has identical members:

| class | hash (id refs) | members |
|---|---|---|
| CHEBI:17984 acyl-CoA | `g1z3miy6dftehyqgbprien` | 764 |
| CHEBI:37554 fatty acyl-CoA | `g1qqd7zrwnynfja26ncxus` | 764 |

The two are logically, not just extensionally, equivalent. Fatty acyl-CoA's genus
is acyl-CoA, and its SMARTS (`[#6]C(=O)SCCNC(=O)CCNC(=O)C(O)C(C)(C)COP(O)(O)=O`)
is a sub-pattern of acyl-CoA's SMARTS, so the differentia excludes nothing. This
definition predates this round; it needs a real differentia, such as a fatty
acyl chain property. No hash can see this, because it depends on what the two
SMARTS match. It is the kind of case the extensional check exists for.

**3. Churn from the previous round's edits.** Between the first version of the
definitions and the committed one, two definitions had their own logical slots
edited:

- sterol: the `heteroatom_count = 1` differentia was dropped;
- monosaccharide: zero counts of carboxy and carboxylate groups were added (so that uronic and aldonic acids
  are excluded from hexose).

| reference mode | hashes changed (of 141) |
|---|---|
| stable id references | **2** (sterol, monosaccharide) |
| Merkle (hash) references | **9** |

The 7 extra under Merkle references changed only through the genus chain below
monosaccharide: hexose, pentose, aldose, ketose, aldohexose, aldopentose and
ketohexose. Nothing has sterol as its genus, so the sterol fix did not cascade.
Under pure content addressing, with a new class and `replaced_by` on every edit,
this one round of two bug fixes would have obsoleted 9 class IRIs, 7 of them for
classes nobody touched. On ChEBI's full grouping hierarchy (about 17k classes,
deeper chains) the cascade from a fix near the top, such as `carboxylic acid` or
`organic molecular entity`, would reach thousands of classes.

## Open questions and recommendations

### 1. Edits change the hash: new class, or stable ID plus versioned hash?

This is the `grouping.id_mode` setting. Both modes are implemented:

| | `stable_id` (default) | `hash_as_id` |
|---|---|---|
| ID of a ChEBI grouping | CHEBI ID | CHEBI ID (`preserve_id_prefixes`) |
| ID of a native grouping | its birth hash, frozen (or an existing id) | `chemrof.grouping:<current hash>` |
| effect of an edit | `definition_hash` changes, ID stays | new class; old one gets `replaced_by` |
| finding a class from a definition | look up `definition_hash` | build the IRI from the hash |
| last round's two fixes | 0 IDs change | 9 IDs change with Merkle references, 2 with ID references |

**Recommendation: a stable ID plus a versioned definition hash** (the default). Do
not make each edit a new class with `replaced_by`.

- A **ChEBI grouping** keeps its CHEBI ID whatever its definition does. The definition
  is ChEMROF's attempt to capture ChEBI's class, so an edit improves the
  approximation and the class itself is unchanged.
- A **ChEMROF-native grouping** gets the IRI `chemrof.grouping:<hash>` computed from
  its *first released* definition (its "birth hash"). The IRI is then frozen. This
  needs no minting authority: the ID is still computed from content, only once. On
  each edit the `definition_hash` property is recomputed, and git holds the history.
- **A new class with `replaced_by`** is reserved for a change of intent, where the
  curator means a different set of molecules (name, description or the documented
  examples change meaning). Fixes that move a definition toward its documented intent
  keep the ID. The sterol fix and the monosaccharide fix are both of this kind.
- **Before a new native ID is minted**, its birth hash is checked against existing
  IDs and against every current `definition_hash`. If it equals a current definition
  hash, the "new" class is a duplicate of an existing one and is not minted. If it
  equals a retired or frozen ID, the definition reproduces an older version of some
  class: the class is flagged for a curator, and no second class gets that IRI.

The cost is that a native grouping's IRI and its current hash can differ. A user
who recomputes a definition finds the class through the `definition_hash` index,
not by building the IRI. That is acceptable. The alternative churns IRIs on every
fix (see the numbers above): every fix would obsolete the class and every class
below it.

### 2. Should genus references be Merkle (by hash) or by stable ID?

This is the `grouping.references` setting. **Recommendation: by stable ID**
(`references: id`, the default) for the stored `definition_hash`. Merkle hashing
stays available, as a config choice or from the command line with
`chemrof grouping-id --references hash`.

With Merkle references an edit cascades to every descendant, even though their own
definitions did not change and their meaning only changes through the genus. The
numbers above show this for the monosaccharide fix. Under stable references, two
definitions with equal hashes are equivalent provided their referenced classes are
the same, which they are, since they have the same IRIs. Two definitions written
against different but equivalent genera hash differently at first. Equivalence
detection catches that bottom-up: merge equivalent genera first, then recompute.
The Merkle mode gives the same answer in one pass, which is why it is kept for
analysis.

### 3. SMARTS has no reliable canonical form

**Recommendation: hash SMARTS as written (whitespace stripped), and catch equivalent
SMARTS extensionally.**

- RDKit's `MolFromSmarts` / `MolToSmarts` round trip is not a canonicaliser. On
  RDKit 2025.03.3 it rewrites 53 of the 56 SMARTS in the definitions (for example
  `[CX3](=O)[OX2H1]` becomes `[C&X3](=O)[O&X2&H1]`). It merges none of them. It
  keeps atom order, so `[CX3](=O)[OX2H1]` and `[OX2H1][CX3]=O` still differ. Its
  output can also change between RDKit releases, and an identifier must not depend
  on a toolkit version.
- A lint may rewrite SMARTS to a house style when a definition is written (for
  example no redundant `&`, no default `-` bonds). The hash then covers what is
  stored, and the hash function never calls a toolkit.
- **Extensional duplicate detection** catches the rest: evaluate every grouping on a
  fixed reference set, the benchmark sample above, and report pairs with identical
  members and different hashes (`analyse.py` does this). Run it in CI as a report, not
  a failure, and let curators review each pair. A pair can be equivalent (merge: one
  class gets `replaced_by`, or `exact_match` if both are ChEBI classes). It can also
  be different but untested (add a classification example that separates them), or
  a genus-subclass pair whose differentia excludes nothing on the reference set
  (add a negative example).

### 4. Groupings that have a ChEBI ID

**Recommendation, as proposed:** the CHEBI ID is the primary ID, and the hash is
carried as a property (`definition_hash: g1...`), together with the hash version.
Two independently written definitions with the same `definition_hash` are then
logically equivalent and can be found by an index lookup. When a ChEMROF-native
grouping turns out to have the same hash as a ChEBI grouping, the native class gets
`replaced_by` the CHEBI ID if it was a duplicate, or `exact_match` if both are kept.
This needs two generic schema slots: `definition_hash` (a plain string on grouping
classes, with no pattern) and `exact_match` (a mapping). Neither exists yet. The
form of the hash stays in the config.

### 5. Stereo, racemates and InChIKey forms

See [Which InChIKey](#which-inchikey). In short: standard InChIKey only, stereo
distinguished by the key itself, `.racemate` and `.zwitterion` qualifiers for the
two cases standard InChI cannot express, and the InChI-based IRI as the fallback on
a key collision.

## Summary of actions

- Register `chemrof.inchikey` and `chemrof.grouping` in Bioregistry and add w3id
  redirects.
- Add the generic slots `definition_hash` (on grouping classes) and `exact_match` to
  the schema. Prefixes and ID forms stay in `config.yaml`.
- Change the converter and `chemrof saturate` from their hard-coded
  `INCHIKEY:<key>`, `chemrof:zwitterion-<key>` and `chemrof:rac-<key>` ids to
  `IdentifierPolicy.molecule_curie`, so that they follow the config.
- Emit SSSOM mappings from CHEBI IDs to InChIKey IRIs.
- Add a `definition_hash` to every grouping definition, computed by
  `chemrof grouping-id`. Run the extensional duplicate report in CI.
