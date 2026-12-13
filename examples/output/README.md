## GroupingByGenusAndDifferentiae-cycloalkane
### Input
```yaml
classification_examples:
- example_entity: CHEBI:30365
  expected_member: true
  name: cyclopropane
  smiles_string: C1CC1
- example_entity: CHEBI:30377
  expected_member: true
  name: cyclobutane
  smiles_string: C1CCC1
- example_entity: CHEBI:48086
  expected_member: false
  name: propyne
  smiles_string: C#CC
- example_entity: CHEBI:37830
  expected_member: false
  name: pentane
  smiles_string: CCCCC
- example_entity: CHEBI:760644
  expected_member: true
  known_definition_disagreement: true
  name: bromocyclohexane
  smiles_string: BrC1CCCCC1
- example_entity: CHEBI:36549
  expected_member: false
  known_definition_disagreement: true
  name: tetrahedrane
  smiles_string: C12C3C1C23
  upstream_finding: chemrof.finding:7abjsqgujj
description: A saturated cyclic hydrocarbon.
differentiae:
- min_value: 1
  on_property: chemrof:ring_count
- max_value: 0
  min_value: 0
  on_property: chemrof:carbon_carbon_double_bond_count
- max_value: 0
  min_value: 0
  on_property: chemrof:carbon_carbon_triple_bond_count
- max_value: 0
  min_value: 0
  on_property: chemrof:aromatic_ring_count
genus: CHEBI:24632
id: CHEBI:23453
name: cycloalkane

```
## MolecularAnion-acetate
### Input
```yaml
elemental_charge: -1
empirical_formula: C2H3O2
has_atom_occurrences:
- name: acetate-c1
  occurrence_of: C
- name: acetate-c2
  occurrence_of: C
- name: acetate-h1
  occurrence_of: H
- name: acetate-h2
  occurrence_of: H
- name: acetate-h3
  occurrence_of: H
- name: acetate-o1
  occurrence_of: O
- name: acetate-o2
  occurrence_of: O
has_atoms:
- C
- C
- H
- H
- H
- O
- O
has_bonds:
- bond_order: 1
  bond_type: covalent
  object: acetate-h1
  subject: acetate-c1
- bond_order: 1
  bond_type: covalent
  object: acetate-h2
  subject: acetate-c1
- bond_order: 1
  bond_type: covalent
  object: acetate-h3
  subject: acetate-c1
- bond_order: 1
  bond_type: covalent
  object: acetate-c2
  subject: acetate-c1
- bond_order: 2
  bond_type: covalent
  object: acetate-o1
  subject: acetate-c2
- bond_order: 1
  bond_type: covalent
  object: acetate-o2
  subject: acetate-c2
id: CHEBI:30089
is_organic: true
name: acetate
smiles_string: CC(=O)[O-]
type: chemrof:MolecularAnion

```
## GroupingByGenusAndGroupCount-dicarboxylic_acid
### Input
```yaml
classification_examples:
- example_entity: CHEBI:30794
  expected_member: true
  name: malonic acid
  smiles_string: O=C(O)CC(=O)O
- example_entity: CHEBI:15741
  expected_member: true
  name: succinic acid
  smiles_string: O=C(O)CCC(=O)O
- example_entity: CHEBI:15366
  expected_member: false
  name: acetic acid
  smiles_string: CC(=O)O
- example_entity: CHEBI:30065
  expected_member: false
  name: thioglycolic acid
  smiles_string: O=C(O)CS
- example_entity: CHEBI:179992
  expected_member: true
  known_definition_disagreement: true
  name: formyl hexanoate
  smiles_string: CCCCCC(=O)OC=O
- example_entity: CHEBI:173786
  expected_member: false
  known_definition_disagreement: true
  name: trans-3-Octenedioic acid
  smiles_string: O=C(O)C/C=C/CCCC(=O)O
  upstream_finding: chemrof.finding:s7ka45mf72
counted_group: CHEBI:46883
description: A carboxylic acid with exactly two carboxy groups.
genus: CHEBI:33575
id: CHEBI:35692
max_value: 2
min_value: 2
name: dicarboxylic acid

```
## GroupingByGenusAndRangeRestriction-very_long_chain_fatty_acyl_coa
### Input
```yaml
classification_examples:
- example_entity: CHEBI:90266
  expected_member: true
  name: tricosanoyl-CoA
  smiles_string: CCCCCCCCCCCCCCCCCCCCCCC(=O)SCCNC(=O)CCNC(=O)[C@H](O)C(C)(C)COP(=O)(O)OP(=O)(O)OC[C@H]1O[C@@H](n2cnc3c(N)ncnc32)[C@H](O)[C@@H]1OP(=O)(O)O
- example_entity: CHEBI:52974
  expected_member: true
  name: tetracosanoyl-CoA
  smiles_string: CCCCCCCCCCCCCCCCCCCCCCCC(=O)SCCNC(=O)CCNC(=O)[C@H](O)C(C)(C)COP(=O)(O)OP(=O)(O)OC[C@H]1O[C@@H](n2cnc3c(N)ncnc32)[C@H](O)[C@@H]1OP(=O)(O)O
- example_entity: CHEBI:185551
  expected_member: false
  name: 4-({[({[5-(6-amino-9H-purin-9-yl)-4-hydroxy-3-(phosphonooxy)oxolan-2-yl]methoxy}(hydroxy)phosphoryl)oxy](hydroxy)phosphoryl}oxy)-2-hydroxy-N-[2-({2-[(3-hydroxytetradec-8-enoyl)sulfanyl]ethyl}-C-hydroxycarbonimidoyl)ethyl]-3,3-dimethylbutanimidic
    acid
  smiles_string: CCCCCC=CCCCCC(O)CC(=O)SCCNC(=O)CCNC(=O)C(O)C(C)(C)COP(=O)(O)OP(=O)(O)OCC1OC(n2cnc3c(N)ncnc32)C(O)C1OP(=O)(O)O
- example_entity: CHEBI:180733
  expected_member: false
  name: Palmitelaidoyl-CoA
  smiles_string: CCCCCC/C=C/CCCCCCCC(=O)SCCNC(=O)CCNC(=O)C(O)C(C)(C)COP(=O)(O)OP(=O)(O)OCC1OC(n2cnc3c(N)ncnc32)C(O)C1OP(=O)(O)O
- example_entity: CHEBI:65088
  expected_member: true
  known_definition_disagreement: true
  name: docosanoyl-CoA
  smiles_string: CCCCCCCCCCCCCCCCCCCCCC(=O)SCCNC(=O)CCNC(=O)[C@H](O)C(C)(C)COP(=O)(O)OP(=O)(O)OC[C@H]1O[C@@H](n2cnc3c(N)ncnc32)[C@H](O)[C@@H]1OP(=O)(O)O
- example_entity: CHEBI:64972
  expected_member: false
  known_definition_disagreement: true
  name: 3-hydroxyhexacosanoyl-CoA
  smiles_string: CCCCCCCCCCCCCCCCCCCCCCCC(O)CC(=O)SCCNC(=O)CCNC(=O)[C@H](O)C(C)(C)COP(=O)(O)OP(=O)(O)OC[C@H]1O[C@@H](n2cnc3c(N)ncnc32)[C@H](O)[C@@H]1OP(=O)(O)O
  upstream_finding: chemrof.finding:xuemkreqbk
description: A linear fatty acyl-CoA in which the fatty acyl group has a chain length
  greater than C22.
genus: CHEBI:37554
id: CHEBI:61910
min_value: 23
name: very long-chain fatty acyl-CoA
on_property: chemrof:carbon_number
subtype_of:
- chemrof:LinearFattyAcylCoA

```
## GroupingByGenusAndGroupCount-polyol
### Input
```yaml
classification_examples:
- example_entity: CHEBI:30742
  expected_member: true
  name: ethylene glycol
  smiles_string: OCCO
- example_entity: CHEBI:16109
  expected_member: true
  name: propane-1,3-diol
  smiles_string: OCCCO
- example_entity: CHEBI:41218
  expected_member: false
  name: mercaptoethanol
  smiles_string: OCCS
- example_entity: CHEBI:21763
  expected_member: false
  name: N-methylethanolamine
  smiles_string: CNCCO
- example_entity: CHEBI:81355
  expected_member: true
  known_definition_disagreement: true
  name: 2,4,5-Trimethoxytoluene
  smiles_string: COc1cc(OC)c(OC)cc1C
- example_entity: CHEBI:195415
  expected_member: false
  known_definition_disagreement: true
  name: 1,3-decanediol
  smiles_string: CCCCCCCC(O)CCO
  upstream_finding: chemrof.finding:f4xbgesa7j
counted_group: CHEBI:43176
description: A compound with two or more hydroxy groups.
genus: CHEBI:33822
id: CHEBI:26191
min_value: 2
name: polyol

```
## GroupingByGenusAndGroupCount-hydroxy_monocarboxylic_acid
### Input
```yaml
classification_examples:
- example_entity: CHEBI:30830
  expected_member: true
  name: 4-hydroxybutyric acid
  smiles_string: O=C(O)CCCO
- example_entity: CHEBI:1148
  expected_member: true
  name: 2-hydroxybutyric acid
  smiles_string: CCC(O)C(=O)O
- example_entity: CHEBI:30768
  expected_member: false
  name: propionic acid
  smiles_string: CCC(=O)O
- example_entity: CHEBI:15887
  expected_member: false
  name: 5-aminopentanoic acid
  smiles_string: NCCCCC(=O)O
- example_entity: CHEBI:188962
  expected_member: true
  known_definition_disagreement: true
  name: 2-hydroxy-2-pentenedioic acid
  smiles_string: O=C(O)CC=C(O)C(=O)O
- example_entity: CHEBI:64368
  expected_member: false
  known_definition_disagreement: true
  name: 3-hydroxyproline
  smiles_string: O=C(O)C1NCCC1O
  upstream_finding: chemrof.finding:yujqs7yasr
counted_group: CHEBI:43176
description: A monocarboxylic acid that also carries at least one hydroxy group.
genus: CHEBI:25384
id: CHEBI:35868
min_value: 1
name: hydroxy monocarboxylic acid

```
## GroupingBySmarts-nucleoside_5_monophosphate
### Input
```yaml
classification_examples:
- example_entity: CHEBI:181501
  expected_member: true
  name: 9-(5-O-Phosphonopentofuranosyl)-9H-purin-6-amine
  smiles_string: Nc1ncnc2c1ncn2C1OC(COP(=O)(O)O)C(O)C1O
- example_entity: CHEBI:181630
  expected_member: true
  name: Cytidine 5'-(dihydrogen phosphate)
  smiles_string: Nc1ccn(C2CC(O)C(COP(=O)(O)O)O2)c(=O)n1
- example_entity: CHEBI:175195
  expected_member: false
  name: Adenosine 2',3'-cyclic phosphate
  smiles_string: Nc1ncnc2c1ncn2C1OC(CO)C2OP(=O)(O)OC21
- example_entity: CHEBI:181564
  expected_member: false
  name: 4-Amino-1-[2-hydroxy-6-(hydroxymethyl)-2-oxidotetrahydrofuro[3,4-d][1,3,2]dioxaphosphol-4-yl]pyrimidin-2(1H)-one
  smiles_string: Nc1ccn(C2OC(CO)C3OP(=O)(O)OC32)c(=O)n1
- example_entity: CHEBI:580387
  expected_member: true
  known_definition_disagreement: true
  name: 2'-deoxyadenosine 3'-monophosphate
  smiles_string: Nc1ncnc2c1ncn2[C@H]1C[C@H](OP(=O)(O)O)[C@@H](CO)O1
  upstream_finding: chemrof.finding:tu37syi4by
- example_entity: CHEBI:27488
  expected_member: false
  known_definition_disagreement: true
  name: 3'-amino-3'-deoxy-AMP
  smiles_string: Nc1ncnc2c1ncn2[C@@H]1O[C@H](COP(=O)(O)O)[C@@H](N)[C@H]1O
  upstream_finding: chemrof.finding:rtozpwosll
description: A nucleotide with a single phosphate (free acid form) on the 5' oxygen.
genus: CHEBI:36976
id: CHEBI:17188
name: nucleoside 5'-monophosphate
smarts_string: '[n,N;R][CH1]1O[CH1](COP(=O)([OX2H1])[OX2H1])[CH1,CH2][CH1,CH2]1'

```
## AcidAnionGroupingClass-long_chain_fatty_acid_anion
### Input
```yaml
classification_examples:
- example_entity: CHEBI:125832
  expected_member: true
  name: tridecanoate
  smiles_string: CCCCCCCCCCCCC(=O)[O-]
- example_entity: CHEBI:30807
  expected_member: true
  name: tetradecanoate
  smiles_string: CCCCCCCCCCCCCC(=O)[O-]
- example_entity: CHEBI:45919
  expected_member: false
  name: tridecanoic acid
  smiles_string: CCCCCCCCCCCCC(=O)O
- example_entity: CHEBI:184283
  expected_member: false
  name: 13-amino-tridecanoic acid
  smiles_string: NCCCCCCCCCCCCC(=O)O
- example_entity: CHEBI:60957
  expected_member: true
  known_definition_disagreement: true
  name: colneleate
  smiles_string: CCCCC/C=CC=CO/C=C/CCCCCCC(=O)[O-]
- example_entity: CHEBI:167845
  expected_member: false
  known_definition_disagreement: true
  name: 9-nitrooleate
  smiles_string: CCCCCCCCC=C(CCCCCCCC(=O)[O-])[N+](=O)[O-]
  upstream_finding: chemrof.finding:oyvnx4yvcu
conjugate_base_of: CHEBI:15904
description: The conjugate base of a long-chain fatty acid.
id: CHEBI:57560
name: long-chain fatty acid anion

```
## GroupingBySmarts-deoxyribonucleotide
### Input
```yaml
classification_examples:
- example_entity: CHEBI:46563
  expected_member: true
  name: 2'-deoxyzebularine 5'-phosphate
  smiles_string: O=c1ncccn1[C@H]1C[C@H](O)[C@@H](COP(=O)(O)O)O1
- example_entity: CHEBI:8676
  expected_member: true
  name: pyrimidine 2'-deoxyriboside 5'-phosphate
  smiles_string: O=P(O)(O)OC[C@H]1O[C@@H]([n+]2cccnc2)C[C@@H]1O
- example_entity: CHEBI:175195
  expected_member: false
  name: Adenosine 2',3'-cyclic phosphate
  smiles_string: Nc1ncnc2c1ncn2C1OC(CO)C2OP(=O)(O)OC21
- example_entity: CHEBI:181564
  expected_member: false
  name: 4-Amino-1-[2-hydroxy-6-(hydroxymethyl)-2-oxidotetrahydrofuro[3,4-d][1,3,2]dioxaphosphol-4-yl]pyrimidin-2(1H)-one
  smiles_string: Nc1ccn(C2OC(CO)C3OP(=O)(O)OC32)c(=O)n1
- example_entity: CHEBI:27488
  expected_member: true
  known_definition_disagreement: true
  name: 3'-amino-3'-deoxy-AMP
  smiles_string: Nc1ncnc2c1ncn2[C@@H]1O[C@H](COP(=O)(O)O)[C@@H](N)[C@H]1O
- example_entity: CHEBI:28074
  expected_member: false
  known_definition_disagreement: true
  name: 3',5'-cyclic dAMP
  smiles_string: Nc1ncnc2c1ncn2[C@H]1C[C@@H]2OP(=O)(O)OC[C@H]2O1
  upstream_finding: chemrof.finding:bqjpi7gagh
description: A nucleotide whose sugar is 2'-deoxy.
genus: CHEBI:36976
id: CHEBI:4431
name: deoxyribonucleotide
smarts_string: '[n,N;R][CH1]1O[CX4][CX4][CH2]1'

```
## GroupingByIntersection-aromatic_amino_acid
### Input
```yaml
classification_examples:
- example_entity: CHEBI:30754
  expected_member: true
  name: anthranilic acid
  smiles_string: Nc1ccccc1C(=O)O
- example_entity: CHEBI:68572
  expected_member: true
  name: 2-aminonicotinic acid
  smiles_string: Nc1ncccc1C(=O)O
- example_entity: CHEBI:45379
  expected_member: false
  name: methylcarbamic acid
  smiles_string: CNC(=O)O
- example_entity: CHEBI:40823
  expected_member: false
  name: (aminooxy)acetic acid
  smiles_string: NOCC(=O)O
- example_entity: CHEBI:25618
  expected_member: true
  known_definition_disagreement: true
  name: 2-hydroxylaminobenzoic acid
  smiles_string: O=C(O)c1ccccc1NO
- example_entity: CHEBI:137012
  expected_member: false
  known_definition_disagreement: true
  name: N-phenylserine
  smiles_string: O=C(O)C(CO)Nc1ccccc1
  upstream_finding: chemrof.finding:zerk6y7olk
description: An amino acid that is also an aromatic compound.
id: CHEBI:33856
intersection_of_classes:
- CHEBI:33709
- CHEBI:33655
name: aromatic amino acid

```
## GroupingBySmarts-2_oxo_monocarboxylic_acid
### Input
```yaml
classification_examples:
- example_entity: CHEBI:32816
  expected_member: true
  name: pyruvic acid
  smiles_string: CC(=O)C(=O)O
- example_entity: CHEBI:16208
  expected_member: true
  name: 3-mercaptopyruvic acid
  smiles_string: O=C(O)C(=O)CS
- example_entity: CHEBI:16135
  expected_member: false
  name: isobutyric acid
  smiles_string: CC(C)C(=O)O
- example_entity: CHEBI:17869
  expected_member: false
  name: 6-hydroxyhexanoic acid
  smiles_string: O=C(O)CCCCCO
- example_entity: CHEBI:88526
  expected_member: true
  known_definition_disagreement: true
  name: Vanillactic acid
  smiles_string: COc1cc(CC(O)C(=O)O)ccc1O
- example_entity: CHEBI:180094
  expected_member: false
  known_definition_disagreement: true
  name: 2-oxo-tetradecanoic acid
  smiles_string: CCCCCCCCCCCCC(=O)C(=O)O
  upstream_finding: chemrof.finding:iujeyuwogz
description: A monocarboxylic acid with an oxo group on the carbon alpha to the carboxy
  group.
genus: CHEBI:25384
id: CHEBI:35910
name: 2-oxo monocarboxylic acid
smarts_string: '[CX3;$(C[#6]),$([CH1])](=O)[CX3](=O)[OX2H1]'

```
## GroupingByGenusAndGroupCount-dicarboxylic_acid_dianion
### Input
```yaml
classification_examples:
- example_entity: CHEBI:30623
  expected_member: true
  name: oxalate(2-)
  smiles_string: O=C([O-])C(=O)[O-]
- example_entity: CHEBI:15792
  expected_member: true
  name: malonate(2-)
  smiles_string: O=C([O-])CC(=O)[O-]
- example_entity: CHEBI:15741
  expected_member: false
  name: succinic acid
  smiles_string: O=C(O)CCC(=O)O
- example_entity: CHEBI:179992
  expected_member: false
  name: formyl hexanoate
  smiles_string: CCCCCC(=O)OC=O
- example_entity: CHEBI:38714
  expected_member: true
  known_definition_disagreement: true
  name: 3-carboxy-2-sulfidopropanoate
  smiles_string: O=C(O)CC([S-])C(=O)[O-]
- example_entity: CHEBI:233743
  expected_member: false
  known_definition_disagreement: true
  name: 3,7-dimethyldecanedioic acid
  smiles_string: CC(CCCC(C)CC(=O)[O-])CCC(=O)[O-]
  upstream_finding: chemrof.finding:d3ynodjcaj
counted_group: chemrof:CarboxylateGroup
description: A dicarboxylic acid anion in which both carboxy groups are deprotonated.
genus: chemrof:DicarboxylicAcidAnion
id: CHEBI:28965
max_value: 2
min_value: 2
name: dicarboxylic acid dianion

```
## GroupingByGenusAndGroupCount-nucleotide
### Input
```yaml
classification_examples:
- example_entity: CHEBI:175195
  expected_member: true
  name: Adenosine 2',3'-cyclic phosphate
  smiles_string: Nc1ncnc2c1ncn2C1OC(CO)C2OP(=O)(O)OC21
- example_entity: CHEBI:181564
  expected_member: true
  name: 4-Amino-1-[2-hydroxy-6-(hydroxymethyl)-2-oxidotetrahydrofuro[3,4-d][1,3,2]dioxaphosphol-4-yl]pyrimidin-2(1H)-one
  smiles_string: Nc1ccn(C2OC(CO)C3OP(=O)(O)OC32)c(=O)n1
- example_entity: CHEBI:47851
  expected_member: false
  name: 3H-phosphole
  smiles_string: C1=CP=CC1
- example_entity: CHEBI:1438
  expected_member: false
  name: 3-(methylthio)propionic acid
  smiles_string: CSCCC(=O)O
- example_entity: CHEBI:28722
  expected_member: true
  known_definition_disagreement: true
  name: 3'-dehydro-AMP
  smiles_string: Nc1ncnc2c1ncn2[C@@H]1O[C@H](COP(=O)(O)O)C(=O)[C@H]1O
- example_entity: CHEBI:230327
  expected_member: false
  known_definition_disagreement: true
  name: CDP-DG(i-14:0/18:2(10E,12Z)+=O(9))
  smiles_string: CCCCC/C=CC=CC(=O)CCCCCCCC(=O)O[C@H](COC(=O)CCCCCCCCCCC(C)C)COP(=O)(O)OP(=O)(O)OC[C@H]1O[C@@H](n2ccc(N)nc2=O)[C@H](O)[C@@H]1O
  upstream_finding: chemrof.finding:rnhfeiqvtq
counted_group: chemrof:PhosphoGroup
description: A nucleobase pentofuranoside carrying one or more phosphate groups.
genus: chemrof:NucleobasePentofuranoside
id: CHEBI:36976
min_value: 1
name: nucleotide

```
## AcidAnionGroupingClass-carboxylic_acid_anion
### Input
```yaml
classification_examples:
- example_entity: CHEBI:13941
  expected_member: true
  name: carbamate
  smiles_string: NC(=O)[O-]
- example_entity: CHEBI:17272
  expected_member: true
  name: propionate
  smiles_string: CCC(=O)[O-]
- example_entity: CHEBI:37755
  expected_member: false
  name: 4-(methylamino)butyric acid
  smiles_string: CNCCCC(=O)O
- example_entity: CHEBI:747602
  expected_member: false
  name: isopropylcarbamic acid
  smiles_string: CC(C)NC(=O)O
- example_entity: CHEBI:38290
  expected_member: true
  known_definition_disagreement: true
  name: L-ascorbate
  smiles_string: '[H][C@]1([C@@H](O)CO)OC(=O)C(O)=C1[O-]'
- example_entity: CHEBI:760541
  expected_member: false
  known_definition_disagreement: true
  name: nizaracianine
  smiles_string: CC1(C)C(=CC=C2CCCC(C=CC3=[N+](CCC[N+](C)(C)C)c4ccc(S(=O)(=O)[O-])cc4C3(C)C)=C2Oc2ccc(CCC(=O)O)cc2)N(CCC[N+](C)(C)C)c2ccc(S(=O)(=O)[O-])cc21
  upstream_finding: chemrof.finding:meya55f6u3
conjugate_base_of: CHEBI:33575
description: The conjugate base of a carboxylic acid (any deprotonated form).
id: CHEBI:29067
name: carboxylic acid anion

```
## GroupingBySmarts-carboxylic_acid
### Input
```yaml
classification_examples:
- example_entity: CHEBI:15366
  expected_member: true
  name: acetic acid
  smiles_string: CC(=O)O
- example_entity: CHEBI:173365
  expected_member: true
  name: Ethoxyacetic acid
  smiles_string: CCOCC(=O)O
- example_entity: CHEBI:39870
  expected_member: false
  name: propylamine
  smiles_string: CCCN
- example_entity: CHEBI:36958
  expected_member: false
  name: carbonothioic O,O-acid
  smiles_string: OC(O)=S
- example_entity: CHEBI:81147
  expected_member: true
  known_definition_disagreement: true
  name: N-Methylanthranilamide
  smiles_string: CNC(=O)c1ccccc1N
  upstream_finding: chemrof.finding:nnqhl6m7pv
- example_entity: CHEBI:194633
  expected_member: false
  known_definition_disagreement: true
  name: 2-(5-Chlorobenzo[b]thiophen-3-yl)acetic acid
  smiles_string: O=C(O)Cc1csc2ccc(Cl)cc12
  upstream_finding: chemrof.finding:gvaykwpmka
description: A carbon oxoacid acid carrying at least one -C(=O)OH group.
genus: CHEBI:50860
id: CHEBI:33575
name: carboxylic acid
smarts_string: '[CX3](=O)[OX2H1]'

```
## Reaction-atp_phosphohydrolase
### Input
```yaml
direction: l->r
has_thermodynamic_estimate:
- estimation_method: component_contribution
  ionic_strength: 0.25
  p_h: 7.5
  p_mg: 3.0
  quantity_type: standard_transformed_gibbs_free_energy_change
  source: eQuilibrator (equilibrator-api 0.8.1)
  standard_error: 0.304278
  temperature: 298.15
  unit: kJ/mol
  value: -29.641753
- estimation_method: component_contribution
  ionic_strength: 0.25
  p_h: 7.5
  p_mg: 3.0
  quantity_type: physiological_transformed_gibbs_free_energy_change
  source: eQuilibrator (equilibrator-api 0.8.1)
  standard_error: 0.304278
  temperature: 298.15
  unit: kJ/mol
  value: -46.756591
- estimation_method: component_contribution
  ionic_strength: 0.25
  p_h: 7.5
  p_mg: 3.0
  quantity_type: ln_reversibility_index
  source: eQuilibrator (equilibrator-api 0.8.1)
  standard_error: 0.081873
  temperature: 298.15
  value: -12.581017
id: RHEA:13065
is_balanced: true
left_participants:
- participant: CHEBI:30616
  stoichiometry: 1.0
- participant: CHEBI:15377
  stoichiometry: 1.0
name: ATP phosphohydrolase reaction
reaction_type: hydrolysis
right_participants:
- participant: CHEBI:456216
  stoichiometry: 1.0
- participant: CHEBI:43474
  stoichiometry: 1.0
type: chemrof:Reaction

```
## GroupingBySmarts-phosphatidic_acid
### Input
```yaml
classification_examples:
- example_entity: CHEBI:131508
  expected_member: true
  name: 1,2-dihexanoyl-sn-glycero-3-phosphate
  smiles_string: CCCCCC(=O)OC[C@H](COP(=O)(O)O)OC(=O)CCCCC
- example_entity: CHEBI:79075
  expected_member: true
  name: 1,2-dioctanoyl-sn-glycero-3-phosphate
  smiles_string: CCCCCCCC(=O)OC[C@H](COP(=O)(O)O)OC(=O)CCCCCCC
- example_entity: CHEBI:170122
  expected_member: false
  name: CPA(18:0/0:0)
  smiles_string: CCCCCCCCCCCCCCCCCC(=O)OCC1COP(=O)(O)O1
- example_entity: CHEBI:143245
  expected_member: false
  name: glycerophospho-N-palmitoyl ethanolamine
  smiles_string: CCCCCCCCCCCCCCCC(=O)NCCOP(=O)(O)OCC(O)CO
- example_entity: CHEBI:177016
  expected_member: true
  known_definition_disagreement: true
  name: O-Arachidonoyl Glycidol
  smiles_string: CCCCCC=CCC=CCC=CCC=CCCCC(=O)OCC1CO1
description: A 1,2-diacylglycerol 3-phosphate, uncharged.
genus: CHEBI:37739
id: CHEBI:16337
name: phosphatidic acid
smarts_string: '[OX2H1]P(=O)([OX2H1])OC[CH1](O[CX3](=O)[#6])CO[CX3](=O)[#6]'

```
## AcidAnionGroupingClass-hydroxy_fatty_acid_anion
### Input
```yaml
classification_examples:
- example_entity: CHEBI:16724
  expected_member: true
  name: 4-hydroxybutyrate
  smiles_string: O=C([O-])CCCO
- example_entity: CHEBI:32383
  expected_member: true
  name: 6-hydroxyhexanoate
  smiles_string: O=C([O-])CCCCCO
- example_entity: CHEBI:33404
  expected_member: false
  name: 3-hydroxypropionic acid
  smiles_string: O=C(O)CCO
- example_entity: CHEBI:1148
  expected_member: false
  name: 2-hydroxybutyric acid
  smiles_string: CCC(O)C(=O)O
- example_entity: CHEBI:747489
  expected_member: true
  known_definition_disagreement: true
  name: N-[(3S)-3-hydroxy-3-methylglutaryl]glycinate
  smiles_string: C[C@@](O)(CC(=O)[O-])CC(=O)NCC(=O)[O-]
- example_entity: CHEBI:747175
  expected_member: false
  known_definition_disagreement: true
  name: 9,1,13-TriHOME(1-)
  smiles_string: CCCCCC(O)/C=C/C(O)C(O)CCCCCCCC(=O)[O-]
  upstream_finding: chemrof.finding:laernomohx
conjugate_base_of: CHEBI:24654
description: The conjugate base of a hydroxy fatty acid.
id: CHEBI:59835
name: hydroxy fatty acid anion

```
## GroupingBySmarts-l_alpha_amino_acid
### Input
```yaml
classification_examples:
- example_entity: CHEBI:16977
  expected_member: true
  name: L-alanine
  smiles_string: C[C@H](N)C(=O)O
- example_entity: CHEBI:16303
  expected_member: true
  name: 3-amino-L-alanine
  smiles_string: NC[C@H](N)C(=O)O
- example_entity: CHEBI:15428
  expected_member: false
  name: glycine
  smiles_string: NCC(=O)O
- example_entity: CHEBI:15611
  expected_member: false
  name: sarcosine
  smiles_string: CNCC(=O)O
- example_entity: CHEBI:30653
  expected_member: true
  known_definition_disagreement: true
  name: homoserine
  smiles_string: NC(CCO)C(=O)O
- example_entity: CHEBI:18314
  expected_member: false
  known_definition_disagreement: true
  name: L-2-aminopentanoic acid
  smiles_string: CCC[C@H](N)C(=O)O
  upstream_finding: chemrof.finding:gsjl4iw5e5
description: An alpha-amino acid with L configuration at the alpha carbon (written
  geometrically, so L-cysteine is included despite being R).
genus: CHEBI:33704
id: CHEBI:15705
name: L-alpha-amino acid
smarts_string: '[#6][C@H]([NX3;!$(N[#6]=[O,S,N])])C(=O)[OX2H1]'

```
## GroupingByGenusAndGroupCount-monocarboxylic_acid
### Input
```yaml
classification_examples:
- example_entity: CHEBI:180388
  expected_member: true
  name: delta-hexenoic acid
  smiles_string: C=CCCCC(=O)O
- example_entity: CHEBI:166883
  expected_member: true
  name: 3-methylvaleric acid
  smiles_string: CCC(C)CC(=O)O
- example_entity: CHEBI:15741
  expected_member: false
  name: succinic acid
  smiles_string: O=C(O)CCC(=O)O
- example_entity: CHEBI:169983
  expected_member: false
  name: Diglycolic acid
  smiles_string: O=C(O)COCC(=O)O
- example_entity: CHEBI:89192
  expected_member: true
  known_definition_disagreement: true
  name: 2-Octenedioic acid
  smiles_string: O=C(O)/C=C/CCCCC(=O)O
- example_entity: CHEBI:30065
  expected_member: false
  known_definition_disagreement: true
  name: thioglycolic acid
  smiles_string: O=C(O)CS
  upstream_finding: chemrof.finding:uqqdztimz2
counted_group: CHEBI:46883
description: A carboxylic acid with exactly one carboxy group.
genus: CHEBI:33575
id: CHEBI:25384
max_value: 1
min_value: 1
name: monocarboxylic acid

```
## AcidAnionGroupingClass-saturated_fatty_acid_anion
### Input
```yaml
classification_examples:
- example_entity: CHEBI:17272
  expected_member: true
  name: propionate
  smiles_string: CCC(=O)[O-]
- example_entity: CHEBI:17968
  expected_member: true
  name: butyrate
  smiles_string: CCCC(=O)[O-]
- example_entity: CHEBI:30768
  expected_member: false
  name: propionic acid
  smiles_string: CCC(=O)O
- example_entity: CHEBI:30772
  expected_member: false
  name: butyric acid
  smiles_string: CCCC(=O)O
- example_entity: CHEBI:183234
  expected_member: true
  known_definition_disagreement: true
  name: (3R)-4-(dimethylammonio)-3-hydroxybutanoate
  smiles_string: C[NH+](C)C[C@H](O)CC(=O)[O-]
conjugate_base_of: CHEBI:26607
description: The conjugate base of a saturated fatty acid.
id: CHEBI:58953
name: saturated fatty acid anion

```
## SubatomicParticle-electron
### Input
```yaml
id: CHEBI:10545
name: electron
subatomic_particle_type: electron
type: chemrof:SubatomicParticle

```
## GroupingBySmarts-primary_alcohol
### Input
```yaml
classification_examples:
- example_entity: CHEBI:17790
  expected_member: true
  name: methanol
  smiles_string: CO
- example_entity: CHEBI:41218
  expected_member: true
  name: mercaptoethanol
  smiles_string: OCCS
- example_entity: CHEBI:135970
  expected_member: false
  name: diiodohydroxypropane
  smiles_string: OC(CI)CI
- example_entity: CHEBI:144331
  expected_member: false
  name: 1-bromo-2-propanol
  smiles_string: CC(O)CBr
- example_entity: CHEBI:132899
  expected_member: true
  known_definition_disagreement: true
  name: beta-terpineol
  smiles_string: C=C(C)C1CCC(C)(O)CC1
- example_entity: CHEBI:46793
  expected_member: false
  known_definition_disagreement: true
  name: poly(ethylene glycol)
  smiles_string: '[H]OCCO'
  upstream_finding: chemrof.finding:y7ibtl3xnu
description: An alcohol whose hydroxy group is on a carbon bonded to at most one other
  carbon (CH2OH or CH3OH).
genus: CHEBI:30879
id: CHEBI:15734
name: primary alcohol
smarts_string: '[OX2H1][CX4;H2,H3]'

```
## MoleculeGroupingClass-ferriheme
### Input
```yaml
description: Any iron(III)-porphyrin coordination complex. The differentia is the
  +3 oxidation state of the iron. The formal charge written on the iron in SMILES
  does not show it (ChEBI draws ferriheme b with an Fe(+1) centre), but it can be
  computed from the structure, for example with RDKit's CalcOxidationNumbers, and
  it equals the Fe charge in the standard InChI. It is a property of the iron atom
  rather than of the molecule, so none of the current grouping patterns can define
  this class. Members state it on their iron AtomOccurrence via oxidation_number.
id: CHEBI:38574
name: ferriheme
subtype_of:
- CHEBI:30413

```
## GroupingBySmarts-fatty_acyl_coa
### Input
```yaml
classification_examples:
- example_entity: CHEBI:185551
  expected_member: true
  name: 4-({[({[5-(6-amino-9H-purin-9-yl)-4-hydroxy-3-(phosphonooxy)oxolan-2-yl]methoxy}(hydroxy)phosphoryl)oxy](hydroxy)phosphoryl}oxy)-2-hydroxy-N-[2-({2-[(3-hydroxytetradec-8-enoyl)sulfanyl]ethyl}-C-hydroxycarbonimidoyl)ethyl]-3,3-dimethylbutanimidic
    acid
  smiles_string: CCCCCC=CCCCCC(O)CC(=O)SCCNC(=O)CCNC(=O)C(O)C(C)(C)COP(=O)(O)OP(=O)(O)OCC1OC(n2cnc3c(N)ncnc32)C(O)C1OP(=O)(O)O
- example_entity: CHEBI:180733
  expected_member: true
  name: Palmitelaidoyl-CoA
  smiles_string: CCCCCC/C=C/CCCCCCCC(=O)SCCNC(=O)CCNC(=O)C(O)C(C)(C)COP(=O)(O)OP(=O)(O)OCC1OC(n2cnc3c(N)ncnc32)C(O)C1OP(=O)(O)O
- example_entity: CHEBI:179298
  expected_member: false
  name: N-Mononitrosopiperazine
  smiles_string: O=NN1CCNCC1
- example_entity: CHEBI:194598
  expected_member: false
  name: 1-Acetylpiperazine
  smiles_string: CC(=O)N1CCNCC1
- example_entity: CHEBI:231432
  expected_member: true
  known_definition_disagreement: true
  name: 3-hydroxypentanoyl-CoA(4-)
  smiles_string: CCC(O)CC(=O)SCCNC(=O)CCNC(=O)[C@H](O)C(C)(C)COP(=O)([O-])OP(=O)([O-])OC[C@H]1O[C@@H](n2cnc3c(N)ncnc32)[C@H](O)[C@@H]1OP(=O)([O-])[O-]
- example_entity: CHEBI:15351
  expected_member: false
  known_definition_disagreement: true
  name: acetyl-CoA
  smiles_string: CC(=O)SCCNC(=O)CCNC(=O)[C@H](O)C(C)(C)COP(=O)(O)OP(=O)(O)OC[C@H]1O[C@@H](n2cnc3c(N)ncnc32)[C@H](O)[C@@H]1OP(=O)(O)O
  upstream_finding: chemrof.finding:36yex7u372
description: A fatty acyl-CoA results from the formal condensation of the thiol group
  of coenzyme A with the carboxy group of a fatty acid. It is the genus for the fatty
  acid beta-oxidation substrate classification; membership is recognised structurally
  by the coenzyme A thioester substructure.
genus: CHEBI:17984
id: CHEBI:37554
name: fatty acyl-CoA
smarts_string: '[#6]C(=O)SCCNC(=O)CCNC(=O)C(O)C(C)(C)COP(O)(O)=O'

```
## GroupingByGenusAndGroupCount-organic_hydroxy_compound
### Input
```yaml
classification_examples:
- example_entity: CHEBI:144331
  expected_member: true
  name: 1-bromo-2-propanol
  smiles_string: CC(O)CBr
- example_entity: CHEBI:18721
  expected_member: true
  name: 3-chloropropane-1,2-diol
  smiles_string: OCC(O)CCl
- example_entity: CHEBI:169461
  expected_member: false
  name: Heptane-1-thiol
  smiles_string: CCCCCCCS
- example_entity: CHEBI:180667
  expected_member: false
  name: isovaleronitrile
  smiles_string: CC(C)CC#N
- example_entity: CHEBI:179912
  expected_member: true
  known_definition_disagreement: true
  name: 4-Methylphenyl 3-methylbutanoate
  smiles_string: Cc1ccc(OC(=O)CC(C)C)cc1
- example_entity: CHEBI:17071
  expected_member: false
  known_definition_disagreement: true
  name: glycolaldehyde
  smiles_string: '[H]C(=O)CO'
  upstream_finding: chemrof.finding:drq2i4gj6y
counted_group: CHEBI:43176
description: An organic compound with at least one hydroxy group on carbon.
genus: CHEBI:50860
id: CHEBI:33822
min_value: 1
name: organic hydroxy compound

```
## AcidAnionGroupingClass-polyunsaturated_fatty_acid_anion
### Input
```yaml
classification_examples:
- example_entity: CHEBI:67152
  expected_member: true
  name: (2Z)-2-hydroxypenta-2,4-dienoate
  smiles_string: C=C/C=C(O)C(=O)[O-]
- example_entity: CHEBI:77869
  expected_member: true
  name: (E,E)-sorbate
  smiles_string: C/C=C/C=C/C(=O)[O-]
- example_entity: CHEBI:37331
  expected_member: false
  name: (E)-penta-2,4-dienoic acid
  smiles_string: C=C/C=C/C(=O)O
- example_entity: CHEBI:38361
  expected_member: false
  name: (2E,4Z)-hexa-2,4-dienoic acid
  smiles_string: C/C=CC=CC(=O)O
- example_entity: CHEBI:60957
  expected_member: true
  known_definition_disagreement: true
  name: colneleate
  smiles_string: CCCCC/C=CC=CO/C=C/CCCCCCC(=O)[O-]
conjugate_base_of: CHEBI:26208
description: The conjugate base of a polyunsaturated fatty acid.
id: CHEBI:76567
name: polyunsaturated fatty acid anion

```
## GroupingBySmarts-heme_a
### Input
```yaml
classification_examples:
- example_entity: CHEBI:36163
  expected_member: true
  name: ferroheme a
  smiles_string: '[H]C(=O)C1=C(CCC(=O)O)C2=[N]3C1=Cc1c(C)c([C@@H](O)CC/C=C(\C)CC/C=C(\C)CCC=C(C)C)c4[n]1[Fe]31[N]3=C(C=c5c(C)c(CCC(=O)O)c([n]51)=C2)C(C=C)=C(C)C3=C4'
- example_entity: CHEBI:17627
  expected_member: false
  name: ferroheme b
  smiles_string: C=CC1=C(C)C2=Cc3c(C=C)c(C)c4[n]3[Fe-2]35[n]6c(c(C)c(CCC(=O)O)c6=CC6=[N+]3C(=C4)C(C)=C6CCC(=O)O)=CC1=[N+]25
- example_entity: CHEBI:36301
  expected_member: false
  name: ferroheme o
  smiles_string: C=CC1=C(C)C2=Cc3c([C@@H](O)CC/C=C(\C)CC/C=C(\C)CCC=C(C)C)c(C)c4[n]3[Fe]35[N]2=C1C=c1c(C)c(CCC(=O)O)c([n]13)=CC1=[N]5C(=C4)C(C)=C1CCC(=O)O
description: A heme whose porphyrin carries a formyl group at position 17 and a (1S,4E,8E)-1-hydroxy-5,9,13-trimethyltetradeca-4,8,12-trien-1-yl
  (hydroxyethylfarnesyl) chain at position 12; the heme of cytochrome c oxidase (cytochromes
  a and a3). The oxidation-state-neutral parent of ferroheme a and ferriheme a. The
  SMARTS pins every heavy atom of the iron-porphyrin skeleton and its substituents
  by element and heavy-atom degree, so no extra or missing substituents are allowed.
  Ring, Fe-N and C-O bonds are '~', so Kekule or aromatic, dative or charge-separated,
  and acid or carboxylate drawings all match. Acyclic C-C bonds keep their order.
  Iron is left unconstrained, so axial ligands are allowed and the grouping spans
  both oxidation states. Stereochemistry is not constrained.
genus: CHEBI:30413
id: CHEBI:24479
name: heme a
smarts_string: '[#6D1]-[#6D3](-[#6D1])=[#6D2]-[#6D2]-[#6D2]-[#6D3](-[#6D1])=[#6D2]-[#6D2]-[#6D2]-[#6D3](-[#6D1])=[#6D2]-[#6D2]-[#6D2]-[#6D3](~[#8D1])-[#6D3]1~[#6D3](-[#6D1])~[#6D3]2~[#6D2]~[#6D3]3~[#6D3](-[#6D2]~[#8D1])~[#6D3](-[#6D2]-[#6D2]-[#6D3](~[#8D1])~[#8D1])~[#6D3]4~[#6D2]~[#6D3]5~[#6D3](-[#6D2]-[#6D2]-[#6D3](~[#8D1])~[#8D1])~[#6D3](-[#6D1])~[#6D3]6~[#6D2]~[#6D3]7~[#6D3](-[#6D2]=[#6D1])~[#6D3](-[#6D1])~[#6D3]8~[#6D2]~[#6D3]~1~[#7D3]~2~[Fe](~[#7D3]~3~4)(~[#7D3]~8~7)~[#7D3]~6~5'
subtype_of:
- CHEBI:30413

```
## GroupingBySmarts-glycerophospholipid
### Input
```yaml
classification_examples:
- example_entity: CHEBI:62840
  expected_member: true
  name: 1-lauroyl-sn-glycerol 3-phosphate
  smiles_string: CCCCCCCCCCCC(=O)OC[C@@H](O)COP(=O)(O)O
- example_entity: CHEBI:185097
  expected_member: true
  name: PA(O-18:1/0:0)
  smiles_string: CCCCCCCC/C=C/CCCCCCCCOC[C@@H](O)COP(=O)(O)O
- example_entity: CHEBI:30363
  expected_member: false
  name: isobutane
  smiles_string: CC(C)C
- example_entity: CHEBI:44884
  expected_member: false
  name: pentan-1-ol
  smiles_string: CCCCCO
- example_entity: CHEBI:138527
  expected_member: true
  known_definition_disagreement: true
  name: D-myo-Ins(1,4,5)P3 hexakis(butyryloxymethyl) ester
  smiles_string: CCCC(=O)OCOP(=O)(OCOC(=O)CCC)O[C@@H]1[C@H](O)[C@H](O)[C@@H](OP(=O)(OCOC(=O)CCC)OCOC(=O)CCC)[C@H](OP(=O)(OCOC(=O)CCC)OCOC(=O)CCC)[C@H]1O
- example_entity: CHEBI:230063
  expected_member: false
  known_definition_disagreement: true
  name: CDP-DG(20:4(5Z,8Z,11Z,14Z)/PGF2alpha)
  smiles_string: CCCCC/C=CC/C=CC/C=CC/C=CCCCC(=O)OC[C@@H]1COP(=O)(O)OP(=O)(O)OC[C@H]2O[C@@H](n3ccc(N)nc3=O)[C@@H](CC=CCCCC(=O)O1)[C@@H](O)C[C@@H](O)[C@H](/C=C[C@@H](O)CCCCC)[C@H](O)[C@@H]2O
  upstream_finding: chemrof.finding:ulfynjni57
description: A glycerol phosphate in which at least one other glycerol hydroxy group
  is acylated or alkylated.
genus: CHEBI:50860
id: CHEBI:37739
name: glycerophospholipid
smarts_string: '[$([PX4]O[CH2][CH1]([OX2][#6])[CH2][OX2]),$([PX4]O[CH2][CH1]([OX2])[CH2][OX2][#6])]'

```
## FunctionalGroup-carboxyl
### Input
```yaml
empirical_formula: CO2H
id: CHEBI:46883
name: carboxy group
type: chemrof:FunctionalGroup

```
## ZwitterionGroupingClass-l_alpha_amino_acid_zwitterion
### Input
```yaml
classification_examples:
- example_entity: CHEBI:74359
  expected_member: true
  name: L-alpha-aminobutyrate zwitterion
  smiles_string: CC[C@H]([NH3+])C(=O)[O-]
- example_entity: CHEBI:133743
  expected_member: true
  name: N-methylproline zwitterion
  smiles_string: C[NH+]1CCC[C@H]1C(=O)[O-]
- example_entity: CHEBI:30653
  expected_member: false
  name: homoserine
  smiles_string: NC(CCO)C(=O)O
- example_entity: CHEBI:16977
  expected_member: false
  name: L-alanine
  smiles_string: C[C@H](N)C(=O)O
- example_entity: CHEBI:59947
  expected_member: true
  known_definition_disagreement: true
  name: (S)-2-ureidoglycine zwitterion
  smiles_string: NC(=O)N[C@H]([NH3+])C(=O)[O-]
- example_entity: CHEBI:143076
  expected_member: false
  known_definition_disagreement: true
  name: N(pros)-methyl-L-histidine zwitterion
  smiles_string: Cn1cncc1C[C@H]([NH3+])C(=O)[O-]
  upstream_finding: chemrof.finding:vwzcfp4kv7
description: The zwitterionic tautomer of an L-alpha-amino acid.
id: CHEBI:59869
name: L-alpha-amino acid zwitterion
zwitterion_of: CHEBI:15705

```
## GroupingBySmarts-cyclic_ketone
### Input
```yaml
classification_examples:
- example_entity: CHEBI:17854
  expected_member: true
  name: cyclohexanone
  smiles_string: O=C1CCCCC1
- example_entity: CHEBI:195391
  expected_member: true
  name: 3-methylcyclohexanone
  smiles_string: CC1CCCC(=O)C1
- example_entity: CHEBI:179438
  expected_member: false
  name: (Methylthio)acetone
  smiles_string: CSCC(C)=O
- example_entity: CHEBI:48058
  expected_member: false
  name: buten-2-one
  smiles_string: C=CC(C)=O
- example_entity: CHEBI:1581
  expected_member: true
  known_definition_disagreement: true
  name: 3-Methoxytropolone
  smiles_string: COc1ccccc(=O)c1O
- example_entity: CHEBI:234523
  expected_member: false
  known_definition_disagreement: true
  name: 2-hydroxycyclopenta-2,4-dien-1-one
  smiles_string: O=C1C=CC=C1O
  upstream_finding: chemrof.finding:3hymlqedxs
description: A ketone whose carbonyl carbon is a ring atom.
genus: CHEBI:17087
id: CHEBI:3992
name: cyclic ketone
smarts_string: '[#6][CX3;R](=O)[#6]'

```
## BaseCationGroupingClass-amino_acid_cation
### Input
```yaml
classification_examples:
- example_entity: CHEBI:32507
  expected_member: true
  name: glycinium
  smiles_string: '[NH3+]CC(=O)O'
- example_entity: CHEBI:32440
  expected_member: true
  name: alaninium
  smiles_string: CC([NH3+])C(=O)O
- example_entity: CHEBI:45379
  expected_member: false
  name: methylcarbamic acid
  smiles_string: CNC(=O)O
- example_entity: CHEBI:15611
  expected_member: false
  name: sarcosine
  smiles_string: CNCC(=O)O
- example_entity: CHEBI:156246
  expected_member: true
  known_definition_disagreement: true
  name: Se-methylselenomethionine
  smiles_string: C[Se+](C)CCC(N)C(=O)O
- example_entity: CHEBI:229593
  expected_member: false
  known_definition_disagreement: true
  name: (3R)-3-methyl-L-arginine zwitterion
  smiles_string: C[C@H](CCNC(N)=[NH2+])[C@H]([NH3+])C(=O)[O-]
  upstream_finding: chemrof.finding:yocw434w67
conjugate_acid_of: CHEBI:33709
description: The conjugate acid of an amino acid.
id: CHEBI:33703
name: amino-acid cation

```
## MolecularComponentGroupingClass-carboxylate_group
### Input
```yaml
description: A deprotonated carboxy group, -C(=O)O(-).
id: chemrof:CarboxylateGroup
name: carboxylate group
smarts_string: '[CX3](=O)[OX1-]'

```
## Isotope-deuterium
### Input
```yaml
atomic_number: 1
has_element: H
id: CHEBI:29237
isotope_of: CHEBI:49637
name: deuterium atom
neutron_number: 1
symbol: H
type: chemrof:Isotope

```
## UnchargedAtom-hydrogen
### Input
```yaml
atomic_number: 1
elemental_charge: 0
id: CHEBI:49637
name: hydrogen atom
symbol: H
type: chemrof:UnchargedAtom

```
## AtomCation-calcium2
### Input
```yaml
elemental_charge: 2
has_element: Ca
id: CHEBI:29108
inchi_chemical_sublayer: Ca
inchi_string: InChI=1S/Ca/q+2
name: calcium(2+)
type: chemrof:AtomCation

```
## ZwitterionGroupingClass-alpha_amino_acid_zwitterion
### Input
```yaml
classification_examples:
- example_entity: CHEBI:133584
  expected_member: true
  name: thioproline zwitterion
  smiles_string: O=C([O-])C1CSC[NH2+]1
- example_entity: CHEBI:133223
  expected_member: true
  name: 2-aminoheptanoic acid zwitterion
  smiles_string: CCCCCC([NH3+])C(=O)[O-]
- example_entity: CHEBI:15428
  expected_member: false
  name: glycine
  smiles_string: NCC(=O)O
- example_entity: CHEBI:15620
  expected_member: false
  name: N-ethylglycine
  smiles_string: CCNCC(=O)O
- example_entity: CHEBI:29991
  expected_member: true
  known_definition_disagreement: true
  name: L-aspartate(1-)
  smiles_string: '[NH3+][C@@H](CC(=O)[O-])C(=O)[O-]'
- example_entity: CHEBI:143210
  expected_member: false
  known_definition_disagreement: true
  name: N(delta)-hydroxy-N(omega)-methyl-L-citrulline zwitterion
  smiles_string: CNC(=O)N(O)CCC[C@H]([NH3+])C(=O)[O-]
  upstream_finding: chemrof.finding:up2ruejf33
description: The zwitterionic tautomer of an alpha-amino acid.
id: CHEBI:78608
name: alpha-amino-acid zwitterion
zwitterion_of: CHEBI:33704

```
## GroupingBySmarts-iron_coordination_entity
### Input
```yaml
classification_examples:
- example_entity: CHEBI:17627
  expected_member: true
  name: ferroheme b
  smiles_string: C=CC1=C(C)C2=Cc3c(C=C)c(C)c4[n]3[Fe-2]35[n]6c(c(C)c(CCC(=O)O)c6=CC6=[N+]3C(=C4)C(C)=C6CCC(=O)O)=CC1=[N+]25
- example_entity: CHEBI:15430
  expected_member: false
  name: protoporphyrin IX
  smiles_string: CC1=C(C2=CC3=C(C(=C(N3)C=C4C(=C(C(=N4)C=C5C(=C(C(=N5)C=C1N2)C)C=C)C)C=C)C)CCC(=O)O)CCC(=O)O
- example_entity: CHEBI:15428
  expected_member: false
  name: glycine
  smiles_string: NCC(=O)O
description: 'A coordination entity containing iron. Genus of the heme classes. The
  SMARTS only requires an iron atom bonded to a nitrogen, oxygen, sulfur or carbon
  atom, so it is an approximation: it accepts any iron compound with a bond to iron,
  and rejects iron-free porphyrins and isolated iron ions.'
genus: CHEBI:23367
id: CHEBI:33892
name: iron coordination entity
smarts_string: '[Fe]~[#6,#7,#8,#16]'

```
## GroupingBySmarts-aldose_unit
### Input
```yaml
classification_examples:
- example_entity: CHEBI:15903
  expected_member: true
  name: beta-D-glucose
  smiles_string: OC[C@H]1O[C@@H](O)[C@H](O)[C@@H](O)[C@@H]1O
- example_entity: CHEBI:48095
  expected_member: false
  name: keto-D-fructose
  smiles_string: O=C(CO)[C@@H](O)[C@H](O)[C@H](O)CO
- example_entity: CHEBI:17754
  expected_member: false
  name: glycerol
  smiles_string: OCC(O)CO
description: 'A polyhydroxy aldehyde (open-chain) or cyclic hemiacetal motif: an aldehyde
  or hemiacetal CH next to a CH(OH). Helper.'
genus: CHEBI:50860
id: chemrof:AldoseUnit
name: aldose unit
smarts_string: '[$([CH1](=O)[CX4H1][OX2H1]),$([CX4H1;R]([OX2H1])([OX2;R][CX4;R])[CX4H1;R][OX2H1])]'

```
## GroupingByGenusAndRangeRestriction-unsaturated_fatty_acyl_coa
### Input
```yaml
classification_examples:
- example_entity: CHEBI:15513
  expected_member: true
  name: acryloyl-CoA
  smiles_string: C=CC(=O)SCCNC(=O)CCNC(=O)[C@H](O)C(C)(C)COP(=O)(O)OP(=O)(O)OC[C@H]1O[C@@H](n2cnc3c(N)ncnc32)[C@H](O)[C@@H]1OP(=O)(O)O
- example_entity: CHEBI:15543
  expected_member: true
  name: vinylacetyl-CoA
  smiles_string: C=CCC(=O)SCCNC(=O)CCNC(=O)[C@H](O)C(C)(C)COP(=O)(O)OP(=O)(O)OC[C@H]1O[C@@H](n2cnc3c(N)ncnc32)[C@H](O)[C@@H]1OP(=O)(O)O
- example_entity: CHEBI:15517
  expected_member: false
  name: butyryl-CoA
  smiles_string: CCCC(=O)SCCNC(=O)CCNC(=O)[C@H](O)C(C)(C)COP(=O)(O)OP(=O)(O)OC[C@H]1O[C@@H](n2cnc3c(N)ncnc32)[C@H](O)[C@@H]1OP(=O)(O)O
- example_entity: CHEBI:15536
  expected_member: false
  name: pentanoyl-CoA
  smiles_string: CCCCC(=O)SCCNC(=O)CCNC(=O)[C@H](O)C(C)(C)COP(=O)(O)OP(=O)(O)OC[C@H]1O[C@@H](n2cnc3c(N)ncnc32)[C@H](O)[C@@H]1OP(=O)(O)O
- example_entity: CHEBI:233828
  expected_member: true
  known_definition_disagreement: true
  name: (3E,5Z,8Z)-tetradecatrienoyl-CoA(4-)
  smiles_string: CCCCC/C=CC/C=CC=CCC(=O)SCCNC(=O)CCNC(=O)[C@H](O)C(C)(C)COP(=O)([O-])OP(=O)([O-])OC[C@H]1O[C@@H](n2cnc3c(N)ncnc32)[C@H](O)[C@@H]1OP(=O)([O-])[O-]
- example_entity: CHEBI:185551
  expected_member: false
  known_definition_disagreement: true
  name: 4-({[({[5-(6-amino-9H-purin-9-yl)-4-hydroxy-3-(phosphonooxy)oxolan-2-yl]methoxy}(hydroxy)phosphoryl)oxy](hydroxy)phosphoryl}oxy)-2-hydroxy-N-[2-({2-[(3-hydroxytetradec-8-enoyl)sulfanyl]ethyl}-C-hydroxycarbonimidoyl)ethyl]-3,3-dimethylbutanimidic
    acid
  smiles_string: CCCCCC=CCCCCC(O)CC(=O)SCCNC(=O)CCNC(=O)C(O)C(C)(C)COP(=O)(O)OP(=O)(O)OCC1OC(n2cnc3c(N)ncnc32)C(O)C1OP(=O)(O)O
  upstream_finding: chemrof.finding:jxn75z4efu
description: A fatty acyl-CoA in which the fatty acyl chain contains one or more carbon-carbon
  double bonds.
genus: CHEBI:37554
id: CHEBI:51006
min_value: 1
name: unsaturated fatty acyl-CoA
on_property: chemrof:carbon_carbon_double_bond_number
smarts_string: '[CX3;!$(C=O)]=[CX3;!$(C=O)]'
subtype_of:
- CHEBI:37554

```
## FunctionalGroup-hydroxyl
### Input
```yaml
empirical_formula: OH
id: CHEBI:43176
name: hydroxy group
type: chemrof:FunctionalGroup

```
## GroupingBySmarts-organic_phosphate
### Input
```yaml
classification_examples:
- example_entity: CHEBI:16463
  expected_member: true
  name: N-methylethanolamine phosphate
  smiles_string: CNCCOP(=O)(O)O
- example_entity: CHEBI:192163
  expected_member: true
  name: DL-Glyceraldehyde 2-Phosphate
  smiles_string: O=CC(CO)OP(=O)(O)O
- example_entity: CHEBI:230339
  expected_member: false
  name: O-Butylhydroxylamine
  smiles_string: CCCCON
- example_entity: CHEBI:30976
  expected_member: false
  name: thiirene
  smiles_string: C1=CS1
- example_entity: CHEBI:82114
  expected_member: true
  known_definition_disagreement: true
  name: Demephion-O
  smiles_string: COP(=S)(OC)OCCSC
- example_entity: CHEBI:57508
  expected_member: false
  known_definition_disagreement: true
  name: D-erythritol 4-phosphate(2-)
  smiles_string: O=P([O-])([O-])OC[C@@H](O)[C@@H](O)CO
  upstream_finding: chemrof.finding:5ajwvdz2w3
description: An organic compound containing a phosphoric ester (P bonded to O-C).
genus: CHEBI:50860
id: CHEBI:25703
name: organic phosphate
smarts_string: '[PX4](=O)([OX2,OX1-])([OX2,OX1-])[OX2][#6]'

```
## Protein-insulin
### Input
```yaml
empirical_formula: C257H383N65O77S6
id: UniProtKB:P01308
is_organic: true
name: insulin
type: chemrof:Protein

```
## GroupingBySmarts-alcohol
### Input
```yaml
classification_examples:
- example_entity: CHEBI:21763
  expected_member: true
  name: N-methylethanolamine
  smiles_string: CNCCO
- example_entity: CHEBI:183092
  expected_member: true
  name: 4-hydroxybutylnitrile
  smiles_string: N#CCCCO
- example_entity: CHEBI:39472
  expected_member: false
  name: 1,3,4-thiadiazole
  smiles_string: c1nncs1
- example_entity: CHEBI:29779
  expected_member: false
  name: isoselenocyanic acid
  smiles_string: N=C=[Se]
- example_entity: CHEBI:199463
  expected_member: true
  known_definition_disagreement: true
  name: Etrogol acetate
  smiles_string: CC(=O)OCCc1ccc(OCC=C(C)C)cc1
- example_entity: CHEBI:180614
  expected_member: false
  known_definition_disagreement: true
  name: Methyl 4,4,4-trifluoro-3-hydroxy-3-methoxybutanoate
  smiles_string: COC(=O)CC(O)(OC)C(F)(F)F
  upstream_finding: chemrof.finding:xr3dw3o5zj
description: An organic compound with a hydroxy group on a saturated carbon.
genus: CHEBI:50860
id: CHEBI:30879
name: alcohol
smarts_string: '[OX2H1][CX4]'

```
## MolecularCation-ferriheme_b
### Input
```yaml
IUPAC_name: (protoporphyrinato)iron(III)
classified_by:
- CHEBI:26355
- CHEBI:38574
elemental_charge: 1
has_atom_occurrences:
- coordination_number: 4
  name: ferriheme_b-fe1
  occurrence_of: Fe
  oxidation_number: 3
- name: ferriheme_b-n21
  occurrence_of: N
- name: ferriheme_b-n22
  occurrence_of: N
- name: ferriheme_b-n23
  occurrence_of: N
- name: ferriheme_b-n24
  occurrence_of: N
has_bonds:
- bond_order: 1
  object: ferriheme_b-n21
  subject: ferriheme_b-fe1
- bond_order: 1
  object: ferriheme_b-n22
  subject: ferriheme_b-fe1
- bond_order: 1
  object: ferriheme_b-n23
  subject: ferriheme_b-fe1
- bond_order: 1
  object: ferriheme_b-n24
  subject: ferriheme_b-fe1
id: CHEBI:36144
inchi_key_string: GGIDWJQWCUJYRY-RGGAHWMASA-L
inchi_string: InChI=1S/C34H34N4O4.Fe/c1-7-21-17(3)25-13-26-19(5)23(9-11-33(39)40)31(37-26)16-32-24(10-12-34(41)42)20(6)28(38-32)15-30-22(8-2)18(4)27(36-30)14-29(21)35-25;/h7-8,13-16H,1-2,9-12H2,3-6H3,(H4,35,36,37,38,39,40,41,42);/q;+3/p-2/b25-13-,26-13-,27-14-,28-15-,29-14-,30-15-,31-16-,32-16-;
is_organic: true
molecular_formula: C34H32FeN4O4
molecular_mass: 616.499
name: ferriheme b
smiles_string: C=CC1=C(C)C2=Cc3c(C=C)c(C)c4[n]3[Fe+]35[N]2=C1C=c1c(C)c(CCC(=O)O)c([n]13)=CC1=[N]5C(=C4)C(C)=C1CCC(=O)O
type: chemrof:MolecularCation

```
## ImpreciseChemicalMixture-RCH2_alphaKG_medium
### Input
```yaml
has_proportional_parts:
- composed_of: CHEBI:30915
  concentration:
    unit: mM
    value: 20.0
  has_ingredient_role:
    role_type: carbon_source
    source_element: CHEBI:27594
- composed_of: CHEBI:31206
  concentration:
    unit: g/L
    value: 0.25
  has_ingredient_role:
    role_type: nitrogen_source
    source_element: CHEBI:25555
- composed_of: CHEBI:32588
  concentration:
    unit: g/L
    value: 0.1
  has_ingredient_role:
    role_type: mineral
- composed_of: CHEBI:37585
  concentration:
    unit: g/L
    value: 0.6
  has_ingredient_role:
    role_type: phosphorus_source
    source_element: CHEBI:28659
- composed_of: CHEBI:44872
  concentration:
    unit: mM
    value: 30.0
  has_ingredient_role:
    role_type: buffer
- composed_of: ex:wolfes_mineral_mix
  has_ingredient_role:
    role_type: trace_element
- composed_of: ex:wolfes_vitamin_mix
  has_ingredient_role:
    role_type: vitamin
id: ex:RCH2_alphaKG_medium
name: RCH2 defined medium with alpha-ketoglutaric acid
ph: 7.0
type: chemrof:ImpreciseChemicalMixture

```
## GroupingByGenusAndDifferentiae-sesquiterpene
### Input
```yaml
classification_examples:
- example_entity: CHEBI:36756
  expected_member: true
  name: farnesane
  smiles_string: CCC(C)CCCC(C)CCCC(C)C
- example_entity: CHEBI:36480
  expected_member: true
  name: bisabolane
  smiles_string: CC(C)CCCC(C)C1CCC(C)CC1
- example_entity: CHEBI:16052
  expected_member: false
  name: propene
  smiles_string: C=CC
- example_entity: CHEBI:37808
  expected_member: false
  name: butane
  smiles_string: CCCC
- example_entity: CHEBI:74322
  expected_member: true
  known_definition_disagreement: true
  name: 4,8,12-trimethyltrideca 1,3,7,11-tetraene
  smiles_string: C=C/C=C(C)CC/C=C(C)CCC=C(C)C
- example_entity: CHEBI:28897
  expected_member: false
  known_definition_disagreement: true
  name: pentadecane
  smiles_string: CCCCCCCCCCCCCCC
description: 'A C15 hydrocarbon (approximation: the isoprene-unit origin is not expressible
  as a structural property).'
differentiae:
- max_value: 15
  min_value: 15
  on_property: chemrof:carbon_atom_count
genus: CHEBI:24632
id: CHEBI:35189
name: sesquiterpene

```
## GroupingByGenusAndGroupCount-tricarboxylic_acid_trianion
### Input
```yaml
classification_examples:
- example_entity: CHEBI:62517
  expected_member: true
  name: tricarballylate
  smiles_string: O=C([O-])CC(CC(=O)[O-])C(=O)[O-]
- example_entity: CHEBI:22210
  expected_member: true
  name: aconitate(3-)
  smiles_string: O=C([O-])C=C(CC(=O)[O-])C(=O)[O-]
- example_entity: CHEBI:45969
  expected_member: false
  name: tricarballylic acid
  smiles_string: O=C(O)CC(CC(=O)O)C(=O)O
- example_entity: CHEBI:17040
  expected_member: false
  name: (carboxymethoxy)succinic acid
  smiles_string: O=C(O)COC(CC(=O)O)C(=O)O
counted_group: chemrof:CarboxylateGroup
description: A tricarboxylic acid anion in which all three carboxy groups are deprotonated.
genus: chemrof:TricarboxylicAcidAnion
id: CHEBI:27092
max_value: 3
min_value: 3
name: tricarboxylic acid trianion

```
## GroupingByGenusAndRangeRestriction-short_chain_fatty_acid
### Input
```yaml
classification_examples:
- example_entity: CHEBI:30768
  expected_member: true
  name: propionic acid
  smiles_string: CCC(=O)O
- example_entity: CHEBI:30772
  expected_member: true
  name: butyric acid
  smiles_string: CCCC(=O)O
- example_entity: CHEBI:16586
  expected_member: false
  name: 6-aminohexanoic acid
  smiles_string: NCCCCCC(=O)O
- example_entity: CHEBI:17869
  expected_member: false
  name: 6-hydroxyhexanoic acid
  smiles_string: O=C(O)CCCCCO
- example_entity: CHEBI:166883
  expected_member: true
  known_definition_disagreement: true
  name: 3-methylvaleric acid
  smiles_string: CCC(C)CC(=O)O
- example_entity: CHEBI:30830
  expected_member: false
  known_definition_disagreement: true
  name: 4-hydroxybutyric acid
  smiles_string: O=C(O)CCCO
description: A fatty acid with a chain of at most five carbons.
genus: CHEBI:35366
id: CHEBI:26666
max_value: 5
name: short-chain fatty acid
on_property: chemrof:carbon_number

```
## GroupingByGenusAndDifferentiae-alkane
### Input
```yaml
classification_examples:
- example_entity: CHEBI:42266
  expected_member: true
  name: ethane
  smiles_string: CC
- example_entity: CHEBI:32879
  expected_member: true
  name: propane
  smiles_string: CCC
- example_entity: CHEBI:18153
  expected_member: false
  name: ethene
  smiles_string: C=C
- example_entity: CHEBI:230334
  expected_member: false
  name: 1-pentene
  smiles_string: C=CCCC
- example_entity: CHEBI:48937
  expected_member: false
  known_definition_disagreement: true
  name: phytane
  smiles_string: CCC(C)CCCC(C)CCCC(C)CCCC(C)C
  upstream_finding: chemrof.finding:m2lp73ghin
description: An acyclic saturated hydrocarbon (CnH2n+2).
differentiae:
- max_value: 0
  min_value: 0
  on_property: chemrof:ring_count
- max_value: 0
  min_value: 0
  on_property: chemrof:carbon_carbon_double_bond_count
- max_value: 0
  min_value: 0
  on_property: chemrof:carbon_carbon_triple_bond_count
genus: CHEBI:24632
id: CHEBI:18310
name: alkane

```
## Ester-ethyl_acetate
### Input
```yaml
empirical_formula: C2H4O
has_atoms:
- C
- C
- C
- C
- H
- H
- H
- H
- H
- H
- H
- H
- O
- O
id: CHEBI:27750
is_organic: true
molecular_formula: C4H8O2
name: ethyl acetate
smiles_string: CC(=O)OCC
type: chemrof:Ester

```
## AtomCation-copper2
### Input
```yaml
IUPAC_name: cupric ion
elemental_charge: 2
has_element: Cu
id: CHEBI:29036
inchi_chemical_sublayer: Cu
inchi_string: InChI=1S/Cu/q+2
name: copper(2+)
type: chemrof:AtomCation

```
## GroupingBySmarts-3_hydroxy_steroid
### Input
```yaml
classification_examples:
- example_entity: CHEBI:95212
  expected_member: true
  name: 3-hydroxy-10,13-dimethyl-1,2,3,4,7,8,9,11,12,14,15,16-dodecahydrocyclopenta[a]phenanthren-17-one
  smiles_string: CC12CCC3C(CC=C4CC(O)CCC43C)C1CCC2=O
- example_entity: CHEBI:110197
  expected_member: true
  name: 10,13-dimethyl-17-phenyl-2,3,4,5,6,7,8,9,11,12,14,15-dodecahydro-1H-cyclopenta[a]phenanthren-3-ol
  smiles_string: CC12CCC3C(CCC4CC(O)CCC43C)C1CC=C2c1ccccc1
- example_entity: CHEBI:61313
  expected_member: false
  name: C21-steroid
  smiles_string: CCC1CCC2C3CCC4CCCCC4(C)C3CCC12C
- example_entity: CHEBI:79827
  expected_member: false
  name: 6-Azaequilenin
  smiles_string: '[H][C@@]12CCC(=O)[C@@]1(C)CCc1c2cnc2cc(O)ccc12'
- example_entity: CHEBI:91957
  expected_member: true
  known_definition_disagreement: true
  name: LSM-1903
  smiles_string: CN1C2CC3C[C@H]1C(O3)C2O
- example_entity: CHEBI:125402
  expected_member: false
  known_definition_disagreement: true
  name: 17-ethynyl-13-methyl-7,8,9,11,12,14,15,16-octahydro-6H-cyclopenta[a]phenanthrene-3,17-diol
  smiles_string: C#CC1(O)CCC2C3CCc4cc(O)ccc4C3CCC21C
  upstream_finding: chemrof.finding:uespgcvjr2
description: A steroid with a hydroxy group at position 3.
genus: CHEBI:35341
id: CHEBI:36834
name: 3-hydroxy steroid
smarts_string: '[OX2H1][#6]1~[#6]~[#6]~[#6]2~[#6](~[#6]~1)~[#6]~[#6]~[#6]1~[#6]~2~[#6]~[#6]~[#6]2~[#6]~[#6]~[#6]~[#6]~1~2'

```
## GroupingByGenusAndRangeRestriction-hexose
### Input
```yaml
classification_examples:
- example_entity: CHEBI:231571
  expected_member: true
  name: 6-deoxy-hexose
  smiles_string: CC1OC(O)C(O)C(O)C1O
- example_entity: CHEBI:167473
  expected_member: true
  name: hexopyranose
  smiles_string: OCC1OC(O)C(O)C(O)C1O
- example_entity: CHEBI:16016
  expected_member: false
  name: dihydroxyacetone
  smiles_string: O=C(CO)CO
- example_entity: CHEBI:197142
  expected_member: false
  name: b-Mercaptolactic acid
  smiles_string: O=C(O)C(O)CS
- example_entity: CHEBI:168820
  expected_member: true
  known_definition_disagreement: true
  name: 2-O-Methyl-L-fucose
  smiles_string: COC1C(O)OC(C)C(O)C1O
- example_entity: CHEBI:189238
  expected_member: false
  known_definition_disagreement: true
  name: 3-o-methyl-l-xylose
  smiles_string: CO[C@@H]([C@H](O)C=O)[C@@H](O)CO
  upstream_finding: chemrof.finding:fc4gvut5ri
description: A monosaccharide with six carbon atoms.
genus: CHEBI:35381
id: CHEBI:18133
max_value: 6
min_value: 6
name: hexose
on_property: chemrof:carbon_atom_count

```
## AcidAnionGroupingClass-tricarboxylic_acid_anion
### Input
```yaml
classification_examples:
- example_entity: CHEBI:16947
  expected_member: true
  name: citrate(3-)
  smiles_string: O=C([O-])CC(O)(CC(=O)[O-])C(=O)[O-]
- example_entity: CHEBI:30769
  expected_member: false
  name: citric acid
  smiles_string: O=C(O)CC(O)(CC(=O)O)C(=O)O
- example_entity: CHEBI:30031
  expected_member: false
  name: succinate(2-)
  smiles_string: O=C([O-])CCC(=O)[O-]
conjugate_base_of: CHEBI:27093
description: The conjugate base of a tricarboxylic acid. Helper genus for the charge-specific
  ChEBI classes.
id: chemrof:TricarboxylicAcidAnion
name: tricarboxylic acid anion

```
## AtomCation-sodium
### Input
```yaml
elemental_charge: 1
has_element: Na
id: CHEBI:29101
name: sodium (1+)
type: chemrof:AtomCation

```
## GroupingByGenusAndGroupCount-tetracarboxylic_acid
### Input
```yaml
classification_examples:
- example_entity: CHEBI:45165
  expected_member: true
  name: pyromellitic acid
  smiles_string: O=C(O)c1cc(C(=O)O)c(C(=O)O)cc1C(=O)O
- example_entity: CHEBI:4735
  expected_member: true
  name: ethylenediaminetetraacetic acid
  smiles_string: O=C(O)CN(CCN(CC(=O)O)CC(=O)O)CC(=O)O
- example_entity: CHEBI:15366
  expected_member: false
  name: acetic acid
  smiles_string: CC(=O)O
- example_entity: CHEBI:35936
  expected_member: false
  name: pent-4-enoic acid
  smiles_string: C=CCCC(=O)O
counted_group: CHEBI:46883
description: A carboxylic acid with exactly four carboxy groups.
genus: CHEBI:33575
id: CHEBI:35742
max_value: 4
min_value: 4
name: tetracarboxylic acid

```
## GroupingBySmarts-ketone
### Input
```yaml
classification_examples:
- example_entity: CHEBI:179438
  expected_member: true
  name: (Methylthio)acetone
  smiles_string: CSCC(C)=O
- example_entity: CHEBI:41268
  expected_member: true
  name: 4-hydroxybutan-2-one
  smiles_string: CC(=O)CCO
- example_entity: CHEBI:39322
  expected_member: false
  name: 1,2,3,4-tetrazine
  smiles_string: c1cnnnn1
- example_entity: CHEBI:88429
  expected_member: false
  name: methylcyclopentane
  smiles_string: CC1CCCC1
- example_entity: CHEBI:197958
  expected_member: true
  known_definition_disagreement: true
  name: Cordytropolone
  smiles_string: O=c1cc(O)c2c(cc1O)COC2
- example_entity: CHEBI:185190
  expected_member: false
  known_definition_disagreement: true
  name: 1-(1,2-Dithiolan-3-yl)ethan-1-one
  smiles_string: CC(=O)C1CCSS1
  upstream_finding: chemrof.finding:cs3ejupdjp
description: A compound with a carbonyl group bonded to two carbon atoms.
genus: CHEBI:50860
id: CHEBI:17087
name: ketone
smarts_string: '[#6][CX3](=O)[#6]'

```
## BaseCationGroupingClass-alpha_amino_acid_cation
### Input
```yaml
classification_examples:
- example_entity: CHEBI:32507
  expected_member: true
  name: glycinium
  smiles_string: '[NH3+]CC(=O)O'
- example_entity: CHEBI:32440
  expected_member: true
  name: alaninium
  smiles_string: CC([NH3+])C(=O)O
- example_entity: CHEBI:15428
  expected_member: false
  name: glycine
  smiles_string: NCC(=O)O
- example_entity: CHEBI:38049
  expected_member: false
  name: N-hydroxyglycine
  smiles_string: O=C(O)CNO
- example_entity: CHEBI:156246
  expected_member: true
  known_definition_disagreement: true
  name: Se-methylselenomethionine
  smiles_string: C[Se+](C)CCC(N)C(=O)O
- example_entity: CHEBI:143207
  expected_member: false
  known_definition_disagreement: true
  name: N(delta)-hydroxy-N(omega)-methyl-L-argininium
  smiles_string: CNC(=[NH2+])N(O)CCC[C@H]([NH3+])C(=O)[O-]
  upstream_finding: chemrof.finding:kh35zevwbg
conjugate_acid_of: CHEBI:33704
description: The conjugate acid of an alpha-amino acid.
id: CHEBI:33719
name: alpha-amino-acid cation

```
## SmallMolecule-acetic-acid-with-pka
### Input
```yaml
IUPAC_name: acetic acid
empirical_formula: CH2O
id: CHEBI:15365
molecular_formula: C2H4O2
molecular_mass: 60.05
name: acetic acid
pka_ionization_constant:
- 4.74
smiles_string: CC(=O)O
type: chemrof:SmallMolecule
water_solubility: 1000000.0

```
## GroupingByGenusAndDifferentiae-alkyne
### Input
```yaml
classification_examples:
- example_entity: CHEBI:27518
  expected_member: true
  name: acetylene
  smiles_string: C#C
- example_entity: CHEBI:48086
  expected_member: true
  name: propyne
  smiles_string: C#CC
- example_entity: CHEBI:42266
  expected_member: false
  name: ethane
  smiles_string: CC
- example_entity: CHEBI:32879
  expected_member: false
  name: propane
  smiles_string: CCC
- example_entity: CHEBI:48088
  expected_member: false
  known_definition_disagreement: true
  name: butenyne
  smiles_string: C#CC=C
  upstream_finding: chemrof.finding:56vhy5m6uo
description: An acyclic hydrocarbon with at least one C#C triple bond.
differentiae:
- max_value: 0
  min_value: 0
  on_property: chemrof:ring_count
- min_value: 1
  on_property: chemrof:carbon_carbon_triple_bond_count
genus: CHEBI:24632
id: CHEBI:22339
name: alkyne

```
## GroupingBySmarts-secondary_alcohol
### Input
```yaml
classification_examples:
- example_entity: CHEBI:180907
  expected_member: true
  name: 2-hydroxyputrescine
  smiles_string: NCCC(O)CN
- example_entity: CHEBI:179170
  expected_member: true
  name: heptan-3-ol
  smiles_string: CCCCC(O)CC
- example_entity: CHEBI:46791
  expected_member: false
  name: methoxymethanol
  smiles_string: COCO
- example_entity: CHEBI:16605
  expected_member: false
  name: allyl alcohol
  smiles_string: C=CCO
- example_entity: CHEBI:210375
  expected_member: true
  known_definition_disagreement: true
  name: G2201-C
  smiles_string: O=C1C=CC(=O)C1(O)CO
- example_entity: CHEBI:16133
  expected_member: false
  known_definition_disagreement: true
  name: cyclopentanol
  smiles_string: OC1CCCC1
  upstream_finding: chemrof.finding:cnvii6e4zn
description: An alcohol whose hydroxy group is on a carbon bonded to two carbons.
genus: CHEBI:30879
id: CHEBI:35681
name: secondary alcohol
smarts_string: '[OX2H1][CX4H1]([#6])[#6]'

```
## GroupingBySmarts-ribonucleotide
### Input
```yaml
classification_examples:
- example_entity: CHEBI:17489
  expected_member: true
  name: 3',5'-cyclic AMP
  smiles_string: Nc1ncnc2c1ncn2[C@@H]1O[C@@H]2COP(=O)(O)O[C@H]2[C@H]1O
- example_entity: CHEBI:84607
  expected_member: true
  name: 7-deaza-cAMP
  smiles_string: Nc1ncnc2c1ccn2[C@@H]1O[C@@H]2COP(=O)(O)O[C@H]2[C@H]1O
- example_entity: CHEBI:46563
  expected_member: false
  name: 2'-deoxyzebularine 5'-phosphate
  smiles_string: O=c1ncccn1[C@H]1C[C@H](O)[C@@H](COP(=O)(O)O)O1
- example_entity: CHEBI:8676
  expected_member: false
  name: pyrimidine 2'-deoxyriboside 5'-phosphate
  smiles_string: O=P(O)(O)OC[C@H]1O[C@@H]([n+]2cccnc2)C[C@@H]1O
- example_entity: CHEBI:28722
  expected_member: true
  known_definition_disagreement: true
  name: 3'-dehydro-AMP
  smiles_string: Nc1ncnc2c1ncn2[C@@H]1O[C@H](COP(=O)(O)O)C(=O)[C@H]1O
- example_entity: CHEBI:175195
  expected_member: false
  known_definition_disagreement: true
  name: Adenosine 2',3'-cyclic phosphate
  smiles_string: Nc1ncnc2c1ncn2C1OC(CO)C2OP(=O)(O)OC21
  upstream_finding: chemrof.finding:sqgn5gllkg
description: A nucleotide whose sugar carries a 2'-oxygen (ribose).
genus: CHEBI:36976
id: CHEBI:26561
name: ribonucleotide
smarts_string: '[n,N;R][CH1]1O[CH1][CH1][CH1]1[OX2]'

```
## GroupingByGenusAndDifferentiae-tetraterpenoid
### Input
```yaml
classification_examples:
- example_entity: CHEBI:80196
  expected_member: true
  name: Isorenieratene
  smiles_string: CC(/C=C/C=C(C)/C=C/c1c(C)ccc(C)c1C)=CC=CC=C(C)C=CC=C(C)C=Cc1c(C)ccc(C)c1C
- example_entity: CHEBI:175991
  expected_member: true
  name: (15Z,9'Z)-7,7',8,8',11,12-Hexahydrolycopene
  smiles_string: CC(C)=CCC/C(C)=C/CC/C(C)=C/C=CC(C)=C/C=C/C=C(/C)CC/C=C(C)CC/C=C(C)CCC=C(C)C
- example_entity: CHEBI:234504
  expected_member: false
  name: 3-hydroxypropanonitrile
  smiles_string: N#CCCO
- example_entity: CHEBI:198081
  expected_member: false
  name: Bromodiiodomethane
  smiles_string: BrC(I)I
- example_entity: CHEBI:3918
  expected_member: true
  known_definition_disagreement: true
  name: crocetin
  smiles_string: CC(/C=C/C=C(C)C(=O)O)=CC=CC=C(C)C=CC=C(/C)C(=O)O
- example_entity: CHEBI:177613
  expected_member: false
  known_definition_disagreement: true
  name: Diadinoxanthin
  smiles_string: CC1=C(C#C/C(C)=C/C=C/C(C)=C/C=C/C=C(C)/C=C/C=C(C)/C=C/[C@@]23O[C@]2(C)C[C@@H](O)CC3(C)C)C(C)(C)C[C@H](O)C1
description: A C40 polyene (approximation of a terpenoid built from eight isoprene
  units).
differentiae:
- max_value: 40
  min_value: 40
  on_property: chemrof:carbon_atom_count
- min_value: 7
  on_property: chemrof:carbon_carbon_double_bond_count
genus: CHEBI:50860
id: CHEBI:26935
name: tetraterpenoid

```
## GroupingBySmarts-glycoside
### Input
```yaml
classification_examples:
- example_entity: CHEBI:168818
  expected_member: true
  name: Glucosylisomaltol
  smiles_string: CC(=O)c1occc1OC1OC(CO)C(O)C(O)C1O
- example_entity: CHEBI:188420
  expected_member: true
  name: 3,4,5-trihydroxy-6-(2-hydroxyphenoxy)oxane-2-carboxylic acid
  smiles_string: O=C(O)C1OC(Oc2ccccc2O)C(O)C(O)C1O
- example_entity: CHEBI:47859
  expected_member: false
  name: 2-piperideine
  smiles_string: C1=CNCCC1
- example_entity: CHEBI:47083
  expected_member: false
  name: 2-chlorophenol
  smiles_string: Oc1ccccc1Cl
- example_entity: CHEBI:65137
  expected_member: true
  known_definition_disagreement: true
  name: N-hydroxydebrisoquine O-glucuronide
  smiles_string: NC(=NO[C@@H]1O[C@H](C(=O)O)[C@@H](O)[C@H](O)[C@H]1O)N1CCc2ccccc2C1
- example_entity: CHEBI:176088
  expected_member: false
  known_definition_disagreement: true
  name: Glucoemodin
  smiles_string: Cc1cc(O)c2c(c1)C(=O)c1cc(OC3OC(CO)C(O)C(O)C3O)cc(O)c1C2=O
  upstream_finding: chemrof.finding:it5q7cwthl
description: A compound in which a sugar ring's anomeric carbon is bonded through
  O, N or S to another group.
genus: CHEBI:50860
id: CHEBI:24400
name: glycoside
smarts_string: '[#6][OX2,NX3,SX2;!R][CX4;R]([#1,#6])[OX2;R][CX4;R]'

```
## NetUnchargedMolecule-ferroheme_o
### Input
```yaml
IUPAC_name: '[3,3''-{7-ethenyl-12-[(1S,4E,8E)-1-hydroxy-5,9,13-trimethyltetradeca-4,8,12-trien-1-yl]-3,8,13,17-tetramethylporphyrin-2,18-diyl-kappa(4)N(21),N(22),N(23),N(24)}dipropanoato(2-)]iron'
classified_by:
- CHEBI:24480
- CHEBI:38573
elemental_charge: 0
has_atom_occurrences:
- coordination_number: 4
  name: ferroheme_o-fe1
  occurrence_of: Fe
  oxidation_number: 2
- name: ferroheme_o-n21
  occurrence_of: N
- name: ferroheme_o-n22
  occurrence_of: N
- name: ferroheme_o-n23
  occurrence_of: N
- name: ferroheme_o-n24
  occurrence_of: N
has_bonds:
- bond_order: 1
  object: ferroheme_o-n21
  subject: ferroheme_o-fe1
- bond_order: 1
  object: ferroheme_o-n22
  subject: ferroheme_o-fe1
- bond_order: 1
  object: ferroheme_o-n23
  subject: ferroheme_o-fe1
- bond_order: 1
  object: ferroheme_o-n24
  subject: ferroheme_o-fe1
id: CHEBI:36301
inchi_key_string: FISPASSVCDRERW-ARQJTVBPSA-L
inchi_string: InChI=1S/C49H60N4O5.Fe/c1-10-35-31(6)40-26-45-49(46(54)19-13-18-30(5)17-12-16-29(4)15-11-14-28(2)3)34(9)41(53-45)24-38-32(7)36(20-22-47(55)56)43(51-38)27-44-37(21-23-48(57)58)33(8)39(52-44)25-42(35)50-40;/h10,14,16,18,24-27,46,54H,1,11-13,15,17,19-23H2,2-9H3,(H4,50,51,52,53,55,56,57,58);/q;+2/p-2/b29-16+,30-18+,38-24-,39-25-,40-26-,41-24-,42-25-,43-27-,44-27-,45-26-;/t46-;/m0./s1
is_organic: true
molecular_formula: C49H58FeN4O5
molecular_mass: 838.871
name: ferroheme o
smiles_string: C=CC1=C(C)C2=Cc3c([C@@H](O)CC/C=C(\C)CC/C=C(\C)CCC=C(C)C)c(C)c4[n]3[Fe]35[N]2=C1C=c1c(C)c(CCC(=O)O)c([n]13)=CC1=[N]5C(=C4)C(C)=C1CCC(=O)O
type: chemrof:NetUnchargedMolecule

```
## IsomeraseReaction-glucose_isomerase
### Input
```yaml
id: RHEA:28549
name: glucose isomerase reaction
type: chemrof:IsomeraseReaction

```
## GroupingBySmarts-phenols
### Input
```yaml
classification_examples:
- example_entity: CHEBI:34264
  expected_member: true
  name: 2-bromophenol
  smiles_string: Oc1ccccc1Br
- example_entity: CHEBI:748624
  expected_member: true
  name: 2-(aminomethyl)phenol
  smiles_string: NCc1ccccc1O
- example_entity: CHEBI:173654
  expected_member: false
  name: Methyl propyl trisulfide
  smiles_string: CCCSSSC
- example_entity: CHEBI:760638
  expected_member: false
  name: 2-chloropropane
  smiles_string: CC(C)Cl
- example_entity: CHEBI:16370
  expected_member: true
  known_definition_disagreement: true
  name: dihydrophloroglucinol
  smiles_string: O=C1C=C(O)CC(O)C1
- example_entity: CHEBI:173645
  expected_member: false
  known_definition_disagreement: true
  name: 3',5'-Dihydroxyacetophenone
  smiles_string: CC(=O)c1cc(O)cc(O)c1
  upstream_finding: chemrof.finding:xoqxzeumuw
description: An organic compound with a hydroxy group attached directly to an aromatic
  ring carbon.
genus: CHEBI:50860
id: CHEBI:33853
name: phenols
smarts_string: '[OX2H1]c'

```
## GroupingByGenusAndGroupCount-hydroxy_fatty_acid
### Input
```yaml
classification_examples:
- example_entity: CHEBI:30830
  expected_member: true
  name: 4-hydroxybutyric acid
  smiles_string: O=C(O)CCCO
- example_entity: CHEBI:137232
  expected_member: true
  name: 4-hydroxycrotonic acid
  smiles_string: O=C(O)C=CCO
- example_entity: CHEBI:1438
  expected_member: false
  name: 3-(methylthio)propionic acid
  smiles_string: CSCCC(=O)O
- example_entity: CHEBI:187067
  expected_member: false
  name: 4-hexynoic acid
  smiles_string: CC#CCCC(=O)O
- example_entity: CHEBI:184617
  expected_member: true
  known_definition_disagreement: true
  name: Hydroxymethylsuccinic acid
  smiles_string: O=C(O)CC(CO)C(=O)O
- example_entity: CHEBI:179444
  expected_member: false
  known_definition_disagreement: true
  name: delta-hydroxy enanthoic acid
  smiles_string: CCC(O)CCCC(=O)O
  upstream_finding: chemrof.finding:q3nctvsznv
counted_group: CHEBI:43176
description: A fatty acid carrying at least one hydroxy group.
genus: CHEBI:35366
id: CHEBI:24654
min_value: 1
name: hydroxy fatty acid

```
## GroupingByGenusAndDifferentiae-monoterpene
### Input
```yaml
classification_examples:
- example_entity: CHEBI:25826
  expected_member: true
  name: p-menthane
  smiles_string: CC1CCC(C(C)C)CC1
- example_entity: CHEBI:28768
  expected_member: true
  name: p-cymene
  smiles_string: Cc1ccc(C(C)C)cc1
- example_entity: CHEBI:30365
  expected_member: false
  name: cyclopropane
  smiles_string: C1CC1
- example_entity: CHEBI:48362
  expected_member: false
  name: but-1-ene
  smiles_string: C=CCC
- example_entity: CHEBI:232438
  expected_member: true
  known_definition_disagreement: true
  name: 3,7-dimethyloct-6-en-3-ol
  smiles_string: CCC(C)(O)CCC=C(C)C
- example_entity: CHEBI:37817
  expected_member: false
  known_definition_disagreement: true
  name: cyclodecyne
  smiles_string: C1#CCCCCCCCC1
description: 'A C10 hydrocarbon (approximation: the isoprene-unit origin is not expressible
  as a structural property).'
differentiae:
- max_value: 10
  min_value: 10
  on_property: chemrof:carbon_atom_count
genus: CHEBI:24632
id: CHEBI:35187
name: monoterpene

```
## Molecule-water
### Input
```yaml
empirical_formula: H2O
has_atom_occurrences:
- name: water-o1
  occurrence_of: O
- name: water-h1
  occurrence_of: H
- name: water-h2
  occurrence_of: H
has_atoms:
- H
- H
- O
has_bonds:
- bond_order: 1
  bond_type: polar covalent
  object: water-h1
  subject: water-o1
- bond_order: 1
  bond_type: polar covalent
  object: water-h2
  subject: water-o1
id: CHEBI:15377
is_organic: false
name: water
smiles_string: O
type: chemrof:Molecule

```
## GroupingByGenusAndPropertyValue-branched_chain_fatty_acid
### Input
```yaml
classification_examples:
- example_entity: CHEBI:16135
  expected_member: true
  name: isobutyric acid
  smiles_string: CC(C)C(=O)O
- example_entity: CHEBI:28484
  expected_member: true
  name: isovaleric acid
  smiles_string: CC(C)CC(=O)O
- example_entity: CHEBI:30776
  expected_member: false
  name: hexanoic acid
  smiles_string: CCCCCC(=O)O
- example_entity: CHEBI:35936
  expected_member: false
  name: pent-4-enoic acid
  smiles_string: C=CCCC(=O)O
- example_entity: CHEBI:166925
  expected_member: true
  known_definition_disagreement: true
  name: Allylmalonic acid
  smiles_string: C=CCC(C(=O)O)C(=O)O
- example_entity: CHEBI:193953
  expected_member: false
  known_definition_disagreement: true
  name: 4-hydroxy-2-methylbutanoic acid
  smiles_string: CC(CCO)C(=O)O
  upstream_finding: chemrof.finding:quqopidv7o
description: A fatty acid whose chain carries one or more alkyl branches.
genus: CHEBI:35366
id: CHEBI:35819
name: branched-chain fatty acid
on_property: chemrof:is_branched
value: 'true'
value_datatype: xsd:boolean

```
## PolyatomicIon-ammonium
### Input
```yaml
conjugate_base_of: CHEBI:16134
empirical_formula: NH+4
has_atom_occurrences:
- name: ammonium-n
  occurrence_of: N
- name: ammonium-h1
  occurrence_of: H
- name: ammonium-h2
  occurrence_of: H
- name: ammonium-h3
  occurrence_of: H
- name: ammonium-h4
  occurrence_of: H
has_bonds:
- bond_order: 1
  bond_type: polar covalent
  object: ammonium-h1
  subject: ammonium-n
- bond_order: 1
  bond_type: polar covalent
  object: ammonium-h2
  subject: ammonium-n
- bond_order: 1
  bond_type: polar covalent
  object: ammonium-h3
  subject: ammonium-n
- bond_order: 1
  bond_type: polar covalent
  object: ammonium-h4
  subject: ammonium-n
id: CHEBI:28938
name: ammonium
smiles_string: '[NH4+]'
type: chemrof:PolyatomicIon

```
## Glycan-lewis_x
### Input
```yaml
IUPAC_name: beta-D-Galp-(1->4)[alpha-L-Fucp-(1->3)]-D-GlcNAc
empirical_formula: C20H35NO15
has_glycosidic_linkages:
- acceptor_position: 3
  anomeric_configuration: alpha
  donor_position: 1
  object: chemrof:lewis_x.GlcNAc
  subject: chemrof:lewis_x.Fuc
- acceptor_position: 4
  anomeric_configuration: beta
  donor_position: 1
  object: chemrof:lewis_x.GlcNAc
  subject: chemrof:lewis_x.Gal
has_monosaccharide_residues:
- anomeric_configuration: unknown
  dl_configuration: D
  id: chemrof:lewis_x.GlcNAc
  name: GlcNAc
  residue_of: CHEBI:506227
  ring_form: pyranose
  type: chemrof:MonosaccharideResidue
- anomeric_configuration: alpha
  dl_configuration: L
  id: chemrof:lewis_x.Fuc
  name: Fuc
  residue_of: CHEBI:42548
  ring_form: pyranose
  type: chemrof:MonosaccharideResidue
- anomeric_configuration: beta
  dl_configuration: D
  id: chemrof:lewis_x.Gal
  name: Gal
  residue_of: CHEBI:27667
  ring_form: pyranose
  type: chemrof:MonosaccharideResidue
has_reducing_end: chemrof:lewis_x.GlcNAc
id: GLYTOUCAN:G39995KJ
inchi_chemical_sublayer: C20H35NO15
is_branched: true
is_organic: true
iupac_condensed_representation: Gal(b1-4)[Fuc(a1-3)]GlcNAc
molecular_formula: C20H35NO15
molecular_mass: 529.49
name: Lewis X trisaccharide
type: chemrof:Glycan
wurcs_representation: WURCS=2.0/3,3,2/[u2122h_2*NCC/3=O][a1221m-1a_1-5][a2112h-1b_1-5]/1-2-3/a3-b1_a4-c1

```
## GroupingByGenusAndRangeRestriction-c21_steroid
### Input
```yaml
classification_examples:
- example_entity: CHEBI:138142
  expected_member: true
  name: 21-hydroxy-C21-steroid
  smiles_string: CC12CCCCC1CCC1C2CCC2(C)C(CCO)CCC12
- example_entity: CHEBI:138141
  expected_member: true
  name: 17alpha-hydroxy-C21-steroid
  smiles_string: CC[C@@]1(O)CCC2C3CCC4CCCCC4(C)C3CCC21C
- example_entity: CHEBI:181415
  expected_member: false
  name: 3-Hydroperoxy-10,13-dimethyl-2,3,4,5,6,7,8,9,11,12,14,15,16,17-tetradecahydro-1H-cyclopenta[a]phenanthrene
  smiles_string: CC12CCCC1C1CCC3CC(OO)CCC3(C)C1CC2
- example_entity: CHEBI:177019
  expected_member: false
  name: 5,9-hexacosadienoic acid
  smiles_string: CCCCCCCCCCCCCCCC/C=C/CC/C=C/CCCC(=O)O
- example_entity: CHEBI:229017
  expected_member: false
  known_definition_disagreement: true
  name: 5alpha-Pregnane-3beta,20beta-diol
  smiles_string: CC(O)C1CCC2C3CCC4CC(O)CCC4(C)C3CCC12C
  upstream_finding: chemrof.finding:5pcsylnbfm
description: A steroid with 21 carbon atoms.
genus: CHEBI:35341
id: CHEBI:61313
max_value: 21
min_value: 21
name: C21-steroid
on_property: chemrof:carbon_atom_count

```
## ChemicalElement-carbon
### Input
```yaml
atomic_number: 6
id: CHEBI:27594
inchi_string: InChI=1S/C
name: carbon
smiles_string: '[C]'
symbol: C

```
## NetUnchargedMolecule-ferroheme_c
### Input
```yaml
IUPAC_name: '{3,3''-[3,7,12,17-tetramethyl-8,13-bis(1-sulfanylethyl)porphyrin-2,18-diyl-kappa(4)N(21),N(22),N(23),N(24)]dipropanoato(2-)}iron'
classified_by:
- CHEBI:38573
elemental_charge: 0
has_atom_occurrences:
- coordination_number: 4
  name: ferroheme_c-fe1
  occurrence_of: Fe
  oxidation_number: 2
- name: ferroheme_c-n21
  occurrence_of: N
- name: ferroheme_c-n22
  occurrence_of: N
- name: ferroheme_c-n23
  occurrence_of: N
- name: ferroheme_c-n24
  occurrence_of: N
has_bonds:
- bond_order: 1
  object: ferroheme_c-n21
  subject: ferroheme_c-fe1
- bond_order: 1
  object: ferroheme_c-n22
  subject: ferroheme_c-fe1
- bond_order: 1
  object: ferroheme_c-n23
  subject: ferroheme_c-fe1
- bond_order: 1
  object: ferroheme_c-n24
  subject: ferroheme_c-fe1
has_major_microspecies_at_pH7_3:
- CHEBI:61717
id: CHEBI:60562
inchi_key_string: XSWPXBWSKQRBRZ-IDTMDVKXSA-L
inchi_string: InChI=1S/C34H38N4O4S2.Fe/c1-15-21(7-9-31(39)40)27-14-28-22(8-10-32(41)42)16(2)24(36-28)12-29-34(20(6)44)18(4)26(38-29)13-30-33(19(5)43)17(3)25(37-30)11-23(15)35-27;/h11-14,19-20H,7-10H2,1-6H3,(H6,35,36,37,38,39,40,41,42,43,44);/q;+2/p-2/b23-11-,24-12-,25-11-,26-13-,27-14-,28-14-,29-12-,30-13-;
is_organic: true
molecular_formula: C34H36FeN4O4S2
molecular_mass: 684.665
name: ferroheme c
smiles_string: CC1=C(CCC(=O)O)C2=[N+]3C1=Cc1c(C)c(C(C)S)c4[n]1[Fe-2]31[n]3c(c(C)c(CCC(=O)O)c3=C2)=CC2=[N+]1C(=C4)C(C)=C2C(C)S
type: chemrof:NetUnchargedMolecule

```
## GroupingByGenusAndRangeRestriction-medium_chain_fatty_acyl_coa
### Input
```yaml
classification_examples:
- example_entity: CHEBI:27540
  expected_member: true
  name: hexanoyl-CoA
  smiles_string: CCCCCC(=O)SCCNC(=O)CCNC(=O)[C@H](O)C(C)(C)COP(=O)(O)OP(=O)(O)OC[C@H]1O[C@@H](n2cnc3c(N)ncnc32)[C@H](O)[C@@H]1OP(=O)(O)O
- example_entity: CHEBI:37283
  expected_member: true
  name: heptanoyl-CoA
  smiles_string: CCCCCCC(=O)SCCNC(=O)CCNC(=O)[C@H](O)C(C)(C)COP(=O)(O)OP(=O)(O)OC[C@H]1O[C@@H](n2cnc3c(N)ncnc32)[C@H](O)[C@@H]1OP(=O)(O)O
- example_entity: CHEBI:185551
  expected_member: false
  name: 4-({[({[5-(6-amino-9H-purin-9-yl)-4-hydroxy-3-(phosphonooxy)oxolan-2-yl]methoxy}(hydroxy)phosphoryl)oxy](hydroxy)phosphoryl}oxy)-2-hydroxy-N-[2-({2-[(3-hydroxytetradec-8-enoyl)sulfanyl]ethyl}-C-hydroxycarbonimidoyl)ethyl]-3,3-dimethylbutanimidic
    acid
  smiles_string: CCCCCC=CCCCCC(O)CC(=O)SCCNC(=O)CCNC(=O)C(O)C(C)(C)COP(=O)(O)OP(=O)(O)OCC1OC(n2cnc3c(N)ncnc32)C(O)C1OP(=O)(O)O
- example_entity: CHEBI:180733
  expected_member: false
  name: Palmitelaidoyl-CoA
  smiles_string: CCCCCC/C=C/CCCCCCCC(=O)SCCNC(=O)CCNC(=O)C(O)C(C)(C)COP(=O)(O)OP(=O)(O)OCC1OC(n2cnc3c(N)ncnc32)C(O)C1OP(=O)(O)O
- example_entity: CHEBI:41611
  expected_member: true
  known_definition_disagreement: true
  name: 3-thiaoctanoyl-CoA
  smiles_string: CCCCCSCC(=O)SCCNC(=O)CCNC(=O)[C@H](O)C(C)(C)COP(=O)(O)OP(=O)(O)OC[C@H]1O[C@@H](n2cnc3c(N)ncnc32)[C@H](O)[C@@H]1OP(=O)(O)O
- example_entity: CHEBI:131951
  expected_member: false
  known_definition_disagreement: true
  name: 4-methylpentanoyl-CoA
  smiles_string: CC(C)CCC(=O)SCCNC(=O)CCNC(=O)[C@H](O)C(C)(C)COP(=O)(O)OP(=O)(O)OC[C@H]1O[C@@H](n2cnc3c(N)ncnc32)[C@H](O)[C@@H]1OP(=O)(O)O
  upstream_finding: chemrof.finding:y4ibjouorg
description: A linear fatty acyl-CoA in which the fatty acyl group has a medium-length
  (C6 to C12) carbon chain.
genus: CHEBI:37554
id: CHEBI:61907
max_value: 12
min_value: 6
name: medium-chain fatty acyl-CoA
on_property: chemrof:carbon_number
subtype_of:
- chemrof:LinearFattyAcylCoA

```
## GroupingByGenusAndRangeRestriction-saturated_fatty_acyl_coa
### Input
```yaml
classification_examples:
- example_entity: CHEBI:27540
  expected_member: true
  name: hexanoyl-CoA
  smiles_string: CCCCCC(=O)SCCNC(=O)CCNC(=O)[C@H](O)C(C)(C)COP(=O)(O)OP(=O)(O)OC[C@H]1O[C@@H](n2cnc3c(N)ncnc32)[C@H](O)[C@@H]1OP(=O)(O)O
- example_entity: CHEBI:37283
  expected_member: true
  name: heptanoyl-CoA
  smiles_string: CCCCCCC(=O)SCCNC(=O)CCNC(=O)[C@H](O)C(C)(C)COP(=O)(O)OP(=O)(O)OC[C@H]1O[C@@H](n2cnc3c(N)ncnc32)[C@H](O)[C@@H]1OP(=O)(O)O
- example_entity: CHEBI:185551
  expected_member: false
  name: 4-({[({[5-(6-amino-9H-purin-9-yl)-4-hydroxy-3-(phosphonooxy)oxolan-2-yl]methoxy}(hydroxy)phosphoryl)oxy](hydroxy)phosphoryl}oxy)-2-hydroxy-N-[2-({2-[(3-hydroxytetradec-8-enoyl)sulfanyl]ethyl}-C-hydroxycarbonimidoyl)ethyl]-3,3-dimethylbutanimidic
    acid
  smiles_string: CCCCCC=CCCCCC(O)CC(=O)SCCNC(=O)CCNC(=O)C(O)C(C)(C)COP(=O)(O)OP(=O)(O)OCC1OC(n2cnc3c(N)ncnc32)C(O)C1OP(=O)(O)O
- example_entity: CHEBI:180733
  expected_member: false
  name: Palmitelaidoyl-CoA
  smiles_string: CCCCCC/C=C/CCCCCCCC(=O)SCCNC(=O)CCNC(=O)C(O)C(C)(C)COP(=O)(O)OP(=O)(O)OCC1OC(n2cnc3c(N)ncnc32)C(O)C1OP(=O)(O)O
- example_entity: CHEBI:15517
  expected_member: false
  known_definition_disagreement: true
  name: butyryl-CoA
  smiles_string: CCCC(=O)SCCNC(=O)CCNC(=O)[C@H](O)C(C)(C)COP(=O)(O)OP(=O)(O)OC[C@H]1O[C@@H](n2cnc3c(N)ncnc32)[C@H](O)[C@@H]1OP(=O)(O)O
  upstream_finding: chemrof.finding:7v2o2afpy7
description: A fatty acyl-CoA in which the fatty acyl chain contains no carbon-carbon
  double bonds.
genus: CHEBI:37554
id: CHEBI:231546
max_value: 0
min_value: 0
name: saturated fatty acyl-CoA
on_property: chemrof:carbon_carbon_double_bond_number
subtype_of:
- CHEBI:37554

```
## GroupingByGenusAndRangeRestriction-monounsaturated_fatty_acid
### Input
```yaml
classification_examples:
- example_entity: CHEBI:35897
  expected_member: true
  name: but-3-enoic acid
  smiles_string: C=CCC(=O)O
- example_entity: CHEBI:35936
  expected_member: true
  name: pent-4-enoic acid
  smiles_string: C=CCCC(=O)O
- example_entity: CHEBI:30768
  expected_member: false
  name: propionic acid
  smiles_string: CCC(=O)O
- example_entity: CHEBI:17418
  expected_member: false
  name: valeric acid
  smiles_string: CCCCC(=O)O
- example_entity: CHEBI:33199
  expected_member: true
  known_definition_disagreement: true
  name: propynoic acid
  smiles_string: C#CC(=O)O
- example_entity: CHEBI:193604
  expected_member: false
  known_definition_disagreement: true
  name: 2-methylbut-3-enoic acid
  smiles_string: C=CC(C)C(=O)O
  upstream_finding: chemrof.finding:3shlrov6ot
description: A fatty acid whose chain has exactly one C=C double bond.
genus: CHEBI:35366
id: CHEBI:25413
max_value: 1
min_value: 1
name: monounsaturated fatty acid
on_property: chemrof:carbon_carbon_double_bond_number

```
## GroupingBySmarts-beta_d_glucoside
### Input
```yaml
classification_examples:
- example_entity: CHEBI:134037
  expected_member: true
  name: 2-aminoethyl beta-D-glucoside
  smiles_string: NCCO[C@@H]1O[C@H](CO)[C@@H](O)[C@H](O)[C@H]1O
- example_entity: CHEBI:131455
  expected_member: true
  name: but-3-yn-1-yl beta-D-glucoside
  smiles_string: C#CCCO[C@@H]1O[C@H](CO)[C@@H](O)[C@H](O)[C@H]1O
- example_entity: CHEBI:37657
  expected_member: false
  name: methyl D-glucoside
  smiles_string: COC1O[C@H](CO)[C@@H](O)[C@H](O)[C@H]1O
- example_entity: CHEBI:46706
  expected_member: false
  name: methyl 2-deoxy-alpha-D-glucoside
  smiles_string: CO[C@H]1C[C@@H](O)[C@H](C)[C@@H](CO)O1
- example_entity: CHEBI:65941
  expected_member: true
  known_definition_disagreement: true
  name: 6-O-galloyl-beta-D-glucose
  smiles_string: O=C(OC[C@H]1O[C@@H](O)[C@H](O)[C@@H](O)[C@@H]1O)c1cc(O)c(O)c(O)c1
- example_entity: CHEBI:145663
  expected_member: false
  known_definition_disagreement: true
  name: 2-(beta-D-glucopyranosyloxy)benzoic acid
  smiles_string: O=C(O)c1ccccc1O[C@@H]1O[C@H](CO)[C@@H](O)[C@H](O)[C@H]1O
  upstream_finding: chemrof.finding:y7ogbijw77
description: A glucoside with a beta-D-glucopyranosyl group.
genus: CHEBI:24278
id: CHEBI:22798
name: beta-D-glucoside
smarts_string: '[#6][OX2][C@@H]1O[C@H](C[OX2])[C@@H]([OX2])[C@H]([OX2])[C@H]1[OX2]'

```
## AcidAnionGroupingClass-acyl_coa_oxoanion
### Input
```yaml
classification_examples:
- example_entity: CHEBI:57288
  expected_member: true
  name: acetyl-CoA(4-)
  smiles_string: CC(=O)SCCNC(=O)CCNC(=O)[C@H](O)C(C)(C)COP(=O)([O-])OP(=O)([O-])OC[C@H]1O[C@@H](n2cnc3c(N)ncnc32)[C@H](O)[C@@H]1OP(=O)([O-])[O-]
- example_entity: CHEBI:156076
  expected_member: true
  name: 2-(methylsulfanyl)acetyl-CoA(4-)
  smiles_string: CSCC(=O)SCCNC(=O)CCNC(=O)[C@H](O)C(C)(C)COP(=O)([O-])OP(=O)([O-])OC[C@H]1O[C@@H](n2cnc3c(N)ncnc32)[C@H](O)[C@@H]1OP(=O)([O-])[O-]
- example_entity: CHEBI:194598
  expected_member: false
  name: 1-Acetylpiperazine
  smiles_string: CC(=O)N1CCNCC1
- example_entity: CHEBI:754913
  expected_member: false
  name: piperazine phosphate anhydrous
  smiles_string: C1CNCCN1.O=P(O)(O)O
- example_entity: CHEBI:139268
  expected_member: true
  known_definition_disagreement: true
  name: (S)-3-hydroxypentanoyl-CoA
  smiles_string: CC[C@H](O)CC(=O)SCCNC(=O)CCNC(=O)[C@H](O)C(C)(C)COP(=O)(O)OP(=O)(O)OC[C@H]1O[C@@H](n2cnc3c(N)ncnc32)[C@H](O)[C@@H]1OP(=O)(O)O
- example_entity: CHEBI:233718
  expected_member: false
  known_definition_disagreement: true
  name: 2-ethylhydracrylyl-Coenzyme A
  smiles_string: CCC(CO)C(=O)SCCNC(=O)CCNC(=O)[C@H](O)C(C)(C)COP(=O)([O-])OP(=O)([O-])OC[C@H]1O[C@@H](n2cnc3c(N)ncnc32)[C@H](O)[C@@H]1OP(=O)([O-])[O-]
  upstream_finding: chemrof.finding:wcmsit2odi
conjugate_base_of: CHEBI:17984
description: The conjugate base of an acyl-CoA (any deprotonated form).
id: CHEBI:58946
name: acyl-CoA oxoanion

```
## GroupingBySmarts-glycerophosphocholine_lipid
### Input
```yaml
classification_examples:
- example_entity: CHEBI:72998
  expected_member: true
  name: 1-hexadecanoyl-sn-glycero-3-phosphocholine
  smiles_string: CCCCCCCCCCCCCCCC(=O)OC[C@@H](O)COP(=O)([O-])OCC[N+](C)(C)C
- example_entity: CHEBI:72999
  expected_member: true
  name: 1,2-dihexadecanoyl-sn-glycero-3-phosphocholine
  smiles_string: CCCCCCCCCCCCCCCC(=O)OC[C@H](COP(=O)([O-])OCC[N+](C)(C)C)OC(=O)CCCCCCCCCCCCCCC
- example_entity: CHEBI:17754
  expected_member: false
  name: glycerol
  smiles_string: OCC(O)CO
- example_entity: CHEBI:15756
  expected_member: false
  name: hexadecanoic acid
  smiles_string: CCCCCCCCCCCCCCCC(=O)O
description: A glycerophospholipid with a phosphocholine head group. Helper genus.
genus: CHEBI:37739
id: chemrof:GlycerophosphocholineLipid
name: glycerophosphocholine lipid
smarts_string: C[N+](C)(C)CCOP(~O)(~O)OC[CH1]([OX2])C[OX2]

```
## Monosaccharide-alpha_D_glucopyranose
### Input
```yaml
IUPAC_name: alpha-D-glucopyranose
anomeric_configuration: alpha
dl_configuration: D
empirical_formula: CH2O
id: CHEBI:17925
inchi_chemical_sublayer: C6H12O6
inchi_key_string: WQZGKKKJIJFFOK-DVKNGEFBSA-N
inchi_string: InChI=1S/C6H12O6/c7-1-2-3(8)4(9)5(10)6(11)12-2/h2-11H,1H2/t2-,3-,4+,5-,6+/m1/s1
is_organic: true
molecular_formula: C6H12O6
molecular_mass: 180.156
name: alpha-D-glucopyranose
ring_form: pyranose
smiles_string: OC[C@H]1O[C@H](O)[C@H](O)[C@@H](O)[C@@H]1O
type: chemrof:Monosaccharide

```
## MolecularComponentGroupingClass-amino_group
### Input
```yaml
description: 'An amine nitrogen (primary, secondary or tertiary): trivalent, bonded
  only to carbon or hydrogen, and not an amide or imide nitrogen.'
id: chemrof:AminoGroup
name: amino group
smarts_string: '[NX3;!$(N[#6]=[O,S,N]);!$(N~[!#6;!#1])]'

```
## GroupingByGenusAndDifferentiae-alkene
### Input
```yaml
classification_examples:
- example_entity: CHEBI:18153
  expected_member: true
  name: ethene
  smiles_string: C=C
- example_entity: CHEBI:16052
  expected_member: true
  name: propene
  smiles_string: C=CC
- example_entity: CHEBI:42266
  expected_member: false
  name: ethane
  smiles_string: CC
- example_entity: CHEBI:30377
  expected_member: false
  name: cyclobutane
  smiles_string: C1CCC1
- example_entity: CHEBI:229726
  expected_member: true
  known_definition_disagreement: true
  name: 1,2-epoxy-9-decene
  smiles_string: C=CCCCCCCC1CO1
- example_entity: CHEBI:230295
  expected_member: false
  known_definition_disagreement: true
  name: 4-Methyl-1-pentene
  smiles_string: C=CCC(C)C
  upstream_finding: chemrof.finding:fkrqwicwjt
description: An acyclic hydrocarbon with exactly one C=C double bond (CnH2n).
differentiae:
- max_value: 0
  min_value: 0
  on_property: chemrof:ring_count
- max_value: 1
  min_value: 1
  on_property: chemrof:carbon_carbon_double_bond_count
- max_value: 0
  min_value: 0
  on_property: chemrof:carbon_carbon_triple_bond_count
genus: CHEBI:24632
id: CHEBI:32878
name: alkene

```
## GroupingByGenusAndRangeRestriction-saturated_fatty_acid
### Input
```yaml
classification_examples:
- example_entity: CHEBI:30768
  expected_member: true
  name: propionic acid
  smiles_string: CCC(=O)O
- example_entity: CHEBI:30772
  expected_member: true
  name: butyric acid
  smiles_string: CCCC(=O)O
- example_entity: CHEBI:178200
  expected_member: false
  name: Butynoate
  smiles_string: CC#CC(=O)[O-]
- example_entity: CHEBI:179637
  expected_member: false
  name: 4-hydroxy-crotonic acid
  smiles_string: O=C(O)/C=C/CO
- example_entity: CHEBI:131689
  expected_member: true
  known_definition_disagreement: true
  name: 1-hexadecanoyl-2-methyl-sn-glycero-3-phosphocholine
  smiles_string: CCCCCCCCCCCCCCCC(=O)OC[C@H](COP(=O)([O-])OCC[N+](C)(C)C)OC
- example_entity: CHEBI:16586
  expected_member: false
  known_definition_disagreement: true
  name: 6-aminohexanoic acid
  smiles_string: NCCCCCC(=O)O
  upstream_finding: chemrof.finding:4pjgzb2qz5
description: A fatty acid whose chain has no C=C double bond.
genus: CHEBI:35366
id: CHEBI:26607
max_value: 0
min_value: 0
name: saturated fatty acid
on_property: chemrof:carbon_carbon_double_bond_number

```
## GroupingBySmarts-carboxylic_ester
### Input
```yaml
classification_examples:
- example_entity: CHEBI:173323
  expected_member: true
  name: Propyl formate
  smiles_string: CCCOC=O
- example_entity: CHEBI:173499
  expected_member: true
  name: 2-Hexenyl formate
  smiles_string: CCC/C=C/COC=O
- example_entity: CHEBI:30259
  expected_member: false
  name: 1,3,5-triazine
  smiles_string: c1ncncn1
- example_entity: CHEBI:192308
  expected_member: false
  name: Benzyl methyl sulfide
  smiles_string: CSCc1ccccc1
- example_entity: CHEBI:76606
  expected_member: true
  known_definition_disagreement: true
  name: methyl carbamate
  smiles_string: COC(N)=O
- example_entity: CHEBI:227177
  expected_member: false
  known_definition_disagreement: true
  name: Lahorenoic acid B
  smiles_string: COC(=O)CCCCCc1ccccc1/C=C/C(C)=O
  upstream_finding: chemrof.finding:rzdxbuiu5o
description: A compound containing a carboxylic ester linkage, R-C(=O)O-R'.
genus: CHEBI:50860
id: CHEBI:33308
name: carboxylic ester
smarts_string: '[CX3;$(C[#6]),$([CH1])](=O)[OX2][#6]'

```
## GroupingBySmarts-glyceride
### Input
```yaml
classification_examples:
- example_entity: CHEBI:173631
  expected_member: true
  name: Glycerol 1-propanoate
  smiles_string: CCC(=O)OCC(O)CO
- example_entity: CHEBI:173246
  expected_member: true
  name: Glycerol 1,2-diacetate
  smiles_string: CC(=O)OCC(CO)OC(C)=O
- example_entity: CHEBI:167064
  expected_member: false
  name: Bis(methylthio)methane
  smiles_string: CSCSC
- example_entity: CHEBI:198081
  expected_member: false
  name: Bromodiiodomethane
  smiles_string: BrC(I)I
- example_entity: CHEBI:72998
  expected_member: false
  known_definition_disagreement: true
  name: 1-hexadecanoyl-sn-glycero-3-phosphocholine
  smiles_string: CCCCCCCCCCCCCCCC(=O)OC[C@@H](O)COP(=O)([O-])OCC[N+](C)(C)C
  upstream_finding: chemrof.finding:s7fknd33ak
description: An ester of glycerol with one or more carboxylic acids.
genus: CHEBI:50860
id: CHEBI:47778
name: glyceride
smarts_string: '[$([CX3](=O)([#6])O[CH2][CH1]([OX2])[CH2][OX2]),$([CX3](=O)([#6])O[CH1]([CH2][OX2])[CH2][OX2])]'

```
## GroupingBySmarts-aldehyde
### Input
```yaml
classification_examples:
- example_entity: CHEBI:27976
  expected_member: true
  name: prop-2-ynal
  smiles_string: C#CC=O
- example_entity: CHEBI:173453
  expected_member: true
  name: 4-(Methylthio)butanal
  smiles_string: CSCCCC=O
- example_entity: CHEBI:77400
  expected_member: false
  name: 2-aminopentanenitrile
  smiles_string: CCCC(N)C#N
- example_entity: CHEBI:194864
  expected_member: false
  name: 2-Methoxypyridin-3-amine
  smiles_string: COc1ncccc1N
- example_entity: CHEBI:5583
  expected_member: true
  known_definition_disagreement: true
  name: gyromitrin
  smiles_string: '[H]C(=O)N(C)N=C([H])C'
- example_entity: CHEBI:80409
  expected_member: false
  known_definition_disagreement: true
  name: 3-Chloro-2-hydroxymuconic semialdehyde
  smiles_string: O=C/C=CC(Cl)=C(O)C(=O)O
  upstream_finding: chemrof.finding:oefj5n4qif
description: A compound with a -CH=O group bonded to carbon, or formaldehyde.
genus: CHEBI:50860
id: CHEBI:17478
name: aldehyde
smarts_string: '[$([CX3H1](=O)[#6]),$([CX3H2]=O)]'

```
## GroupingByGenusAndRangeRestriction-c27_steroid
### Input
```yaml
classification_examples:
- example_entity: CHEBI:188919
  expected_member: true
  name: a C27-steroid
  smiles_string: CC(C)CCCC(C)C1CCC2C3CCC4CCCCC4(C)C3CCC12C
- example_entity: CHEBI:188920
  expected_member: true
  name: a (22S)-22-hydroxy C27-steroid
  smiles_string: CC(C)CC[C@H](O)C(C)C1CCC2C3CCC4CCCCC4(C)C3CCC21C
- example_entity: CHEBI:182567
  expected_member: false
  name: 10,13-Dimethyl-7,8,9,11,12,14,15,16-octahydro-6H-cyclopenta[a]phenanthrene-3,17-dione
  smiles_string: CC12C=CC(=O)C=C1CCC1C2CCC2(C)C(=O)CCC12
- example_entity: CHEBI:110197
  expected_member: false
  name: 10,13-dimethyl-17-phenyl-2,3,4,5,6,7,8,9,11,12,14,15-dodecahydro-1H-cyclopenta[a]phenanthren-3-ol
  smiles_string: CC12CCC3C(CCC4CC(O)CCC43C)C1CC=C2c1ccccc1
- example_entity: CHEBI:228291
  expected_member: true
  known_definition_disagreement: true
  name: astropectenol A
  smiles_string: '[H]C(=O)C1C2C[C@@H](O)CC[C@]2(C)C2CC[C@@]3(C)C(CC[C@]3([H])[C@H](C)CCCC(C)C)[C@]12O'
- example_entity: CHEBI:180953
  expected_member: false
  known_definition_disagreement: true
  name: 10,13-Dimethyl-17-(6-methylheptan-2-yl)-1,2,6,7,8,9,11,12,14,15,16,17-dodecahydrocyclopenta[a]phenanthren-3-one
  smiles_string: CC(C)CCCC(C)C1CCC2C3CCC4=CC(=O)CCC4(C)C3CCC12C
  upstream_finding: chemrof.finding:ypu3b3emzs
description: A steroid with 27 carbon atoms.
genus: CHEBI:35341
id: CHEBI:131619
max_value: 27
min_value: 27
name: C27-steroid
on_property: chemrof:carbon_atom_count

```
## GroupingByGenusAndDifferentiae-fatty_acid
### Input
```yaml
classification_examples:
- example_entity: CHEBI:17418
  expected_member: true
  name: valeric acid
  smiles_string: CCCCC(=O)O
- example_entity: CHEBI:16135
  expected_member: true
  name: isobutyric acid
  smiles_string: CC(C)C(=O)O
- example_entity: CHEBI:139369
  expected_member: false
  name: ethylphosphonic acid
  smiles_string: CCP(=O)(O)O
- example_entity: CHEBI:30845
  expected_member: false
  name: 2-furoic acid
  smiles_string: O=C(O)c1ccco1
- example_entity: CHEBI:138367
  expected_member: true
  known_definition_disagreement: true
  name: 3-hydroxymethylglutaric acid
  smiles_string: O=C(O)CC(CO)CC(=O)O
- example_entity: CHEBI:27869
  expected_member: false
  known_definition_disagreement: true
  name: chloroacetic acid
  smiles_string: O=C(O)CCl
  upstream_finding: chemrof.finding:g2ahg3sxbj
description: 'An aliphatic monocarboxylic acid: a monocarboxylic acid with no aromatic
  ring that is not an alpha-amino acid.'
differentiae:
- max_value: 0
  min_value: 0
  on_property: chemrof:aromatic_ring_count
- counted_group: chemrof:AlphaAminoAcidMotif
  max_value: 0
  min_value: 0
genus: CHEBI:25384
id: CHEBI:35366
name: fatty acid

```
## NaturalProduct-caffeine
### Input
```yaml
empirical_formula: C4H5N2O
has_atoms:
- C
- C
- C
- C
- C
- C
- C
- C
- H
- H
- H
- H
- H
- H
- H
- H
- H
- H
- N
- N
- N
- N
- O
- O
id: CHEBI:27732
is_organic: true
molecular_formula: C8H10N4O2
name: caffeine
pka_ionization_constant:
- 10.4
smiles_string: CN1C=NC2=C1C(=O)N(C(=O)N2C)C
type: chemrof:NaturalProduct
water_solubility: 20.0

```
## GroupingByGenusAndPropertyValue-straight_chain_fatty_acid
### Input
```yaml
classification_examples:
- example_entity: CHEBI:30772
  expected_member: true
  name: butyric acid
  smiles_string: CCCC(=O)O
- example_entity: CHEBI:17418
  expected_member: true
  name: valeric acid
  smiles_string: CCCCC(=O)O
- example_entity: CHEBI:193604
  expected_member: false
  name: 2-methylbut-3-enoic acid
  smiles_string: C=CC(C)C(=O)O
- example_entity: CHEBI:37127
  expected_member: false
  name: 3-methylbut-2-enoic acid
  smiles_string: CC(C)=CC(=O)O
- example_entity: CHEBI:178200
  expected_member: true
  known_definition_disagreement: true
  name: Butynoate
  smiles_string: CC#CC(=O)[O-]
- example_entity: CHEBI:38357
  expected_member: false
  known_definition_disagreement: true
  name: cis-hex-4-enoic acid
  smiles_string: C/C=CCCC(=O)O
  upstream_finding: chemrof.finding:wxjsny3wmz
description: A fatty acid whose chain is unbranched.
genus: CHEBI:35366
id: CHEBI:59202
name: straight-chain fatty acid
on_property: chemrof:is_branched
value: 'false'
value_datatype: xsd:boolean

```
## MolecularComponentGroupingClass-phospho_group
### Input
```yaml
description: A phosphorus(V) oxoacid centre, P(=O)(O)O, counted once per phosphorus
  atom.
id: chemrof:PhosphoGroup
name: phospho group
smarts_string: '[PX4](=O)([OX2])[OX2]'

```
## Peptide-glycylglycine
### Input
```yaml
empirical_formula: C4H8N2O3
has_atoms:
- C
- C
- C
- C
- H
- H
- H
- H
- H
- H
- H
- H
- N
- N
- O
- O
- O
id: CHEBI:17201
is_organic: true
name: glycylglycine
smiles_string: C(C(=O)NCC(=O)O)N
type: chemrof:Peptide

```
## NetUnchargedMolecule-ferroheme_b
### Input
```yaml
IUPAC_name: (protoporphyrinato)iron(II)
classified_by:
- CHEBI:26355
- CHEBI:38573
elemental_charge: 0
has_atom_occurrences:
- coordination_number: 4
  name: ferroheme_b-fe1
  occurrence_of: Fe
  oxidation_number: 2
- name: ferroheme_b-n21
  occurrence_of: N
- name: ferroheme_b-n22
  occurrence_of: N
- name: ferroheme_b-n23
  occurrence_of: N
- name: ferroheme_b-n24
  occurrence_of: N
has_bonds:
- bond_order: 1
  object: ferroheme_b-n21
  subject: ferroheme_b-fe1
- bond_order: 1
  object: ferroheme_b-n22
  subject: ferroheme_b-fe1
- bond_order: 1
  object: ferroheme_b-n23
  subject: ferroheme_b-fe1
- bond_order: 1
  object: ferroheme_b-n24
  subject: ferroheme_b-fe1
has_major_microspecies_at_pH7_3:
- CHEBI:60344
id: CHEBI:17627
inchi_key_string: KABFMIBPWCXCRK-RGGAHWMASA-L
inchi_string: InChI=1S/C34H34N4O4.Fe/c1-7-21-17(3)25-13-26-19(5)23(9-11-33(39)40)31(37-26)16-32-24(10-12-34(41)42)20(6)28(38-32)15-30-22(8-2)18(4)27(36-30)14-29(21)35-25;/h7-8,13-16H,1-2,9-12H2,3-6H3,(H4,35,36,37,38,39,40,41,42);/q;+2/p-2/b25-13-,26-13-,27-14-,28-15-,29-14-,30-15-,31-16-,32-16-;
is_organic: true
molecular_formula: C34H32FeN4O4
molecular_mass: 616.499
name: ferroheme b
smiles_string: C=CC1=C(C)C2=Cc3c(C=C)c(C)c4[n]3[Fe-2]35[n]6c(c(C)c(CCC(=O)O)c6=CC6=[N+]3C(=C4)C(C)=C6CCC(=O)O)=CC1=[N+]25
type: chemrof:NetUnchargedMolecule

```
## GroupingByIntersection-ketohexose
### Input
```yaml
classification_examples:
- example_entity: CHEBI:37715
  expected_member: true
  name: L-fructopyranose
  smiles_string: OCC1(O)OC[C@H](O)[C@H](O)[C@H]1O
- example_entity: CHEBI:48670
  expected_member: true
  name: D-sorbofuranose
  smiles_string: OC[C@H]1OC(O)(CO)[C@H](O)[C@H]1O
- example_entity: CHEBI:16016
  expected_member: false
  name: dihydroxyacetone
  smiles_string: O=C(CO)CO
- example_entity: CHEBI:23958
  expected_member: false
  name: erythrulose
  smiles_string: O=C(CO)C(O)CO
- example_entity: CHEBI:50070
  expected_member: true
  known_definition_disagreement: true
  name: ascopyrone M
  smiles_string: O=C1CO[C@H](CO)C=C1O
description: A hexose that is a ketose.
id: CHEBI:24973
intersection_of_classes:
- CHEBI:24978
- CHEBI:18133
name: ketohexose

```
## GroupingByGenusAndPropertyValue-even_numbered_fatty_acyl_coa
### Input
```yaml
classification_examples:
- example_entity: CHEBI:15525
  expected_member: true
  name: palmitoyl-CoA
  smiles_string: CCCCCCCCCCCCCCCC(=O)SCCNC(=O)CCNC(=O)[C@H](O)C(C)(C)COP(=O)(O)OP(=O)(O)OC[C@H]1O[C@@H](n2cnc3c(N)ncnc32)[C@H](O)[C@@H]1OP(=O)(O)O
- example_entity: CHEBI:15517
  expected_member: true
  name: butyryl-CoA
  smiles_string: CCCC(=O)SCCNC(=O)CCNC(=O)[C@H](O)C(C)(C)COP(=O)(O)OP(=O)(O)OC[C@H]1O[C@@H](n2cnc3c(N)ncnc32)[C@H](O)[C@@H]1OP(=O)(O)O
- example_entity: CHEBI:15539
  expected_member: false
  name: propionyl-CoA
  smiles_string: CCC(=O)SCCNC(=O)CCNC(=O)[C@H](O)C(C)(C)COP(=O)(O)OP(=O)(O)OC[C@H]1O[C@@H](n2cnc3c(N)ncnc32)[C@H](O)[C@@H]1OP(=O)(O)O
- example_entity: CHEBI:15756
  expected_member: false
  name: hexadecanoic acid
  smiles_string: CCCCCCCCCCCCCCCC(=O)O
description: A fatty acyl-CoA whose fatty acyl chain has an even number of carbon
  atoms. Complete beta-oxidation yields acetyl-CoA only.
genus: CHEBI:37554
id: chemrof:EvenNumberedFattyAcylCoA
name: even-numbered fatty acyl-CoA
on_property: chemrof:carbon_number_parity
subtype_of:
- CHEBI:37554
value: even

```
## GroupingBySmarts-pentofuranosyl_nucleobase
### Input
```yaml
classification_examples:
- example_entity: CHEBI:16335
  expected_member: true
  name: adenosine
  smiles_string: Nc1ncnc2c1ncn2[C@@H]1O[C@H](CO)[C@@H](O)[C@H]1O
- example_entity: CHEBI:16027
  expected_member: true
  name: adenosine 5'-monophosphate
  smiles_string: Nc1ncnc2c1ncn2[C@@H]1O[C@H](COP(=O)(O)O)[C@@H](O)[C@H]1O
- example_entity: CHEBI:16708
  expected_member: false
  name: adenine
  smiles_string: Nc1ncnc2[nH]cnc12
- example_entity: CHEBI:15903
  expected_member: false
  name: beta-D-glucose
  smiles_string: OC[C@H]1O[C@@H](O)[C@H](O)[C@@H](O)[C@@H]1O
description: A furanose ring (with a C4' carbon substituent) N-glycosidically linked
  at C1' to a ring nitrogen. Helper genus for nucleosides and nucleotides.
genus: CHEBI:50860
id: chemrof:NucleobasePentofuranoside
name: nucleobase pentofuranoside
smarts_string: '[n,N;R][CH1;R]1O[CX4]([#6])[CX4][CX4]1'

```
## AcidAnionGroupingClass-dicarboxylic_acid_anion
### Input
```yaml
classification_examples:
- example_entity: CHEBI:30031
  expected_member: true
  name: succinate(2-)
  smiles_string: O=C([O-])CCC(=O)[O-]
- example_entity: CHEBI:15741
  expected_member: false
  name: succinic acid
  smiles_string: O=C(O)CCC(=O)O
- example_entity: CHEBI:30089
  expected_member: false
  name: acetate
  smiles_string: CC(=O)[O-]
conjugate_base_of: CHEBI:35692
description: The conjugate base of a dicarboxylic acid, in any protonation state below
  the neutral acid. Helper genus for the charge-specific ChEBI classes.
id: chemrof:DicarboxylicAcidAnion
name: dicarboxylic acid anion

```
## GroupingByGenusAndDifferentiae-bile_acid
### Input
```yaml
classification_examples:
- example_entity: CHEBI:176828
  expected_member: true
  name: 3-Ketocholanic Acid
  smiles_string: CC(CCC(=O)O)C1CCC2C3CCC4CC(=O)CCC4(C)C3CCC12C
- example_entity: CHEBI:181892
  expected_member: true
  name: 4-(3-Hydroxy-10,13-dimethyl-2,3,4,5,6,7,8,9,14,15,16,17-dodecahydro-1H-cyclopenta[a]phenanthren-17-yl)pentanoic
    acid
  smiles_string: CC(CCC(=O)O)C1CCC2C3CCC4CC(O)CCC4(C)C3C=CC12C
- example_entity: CHEBI:125457
  expected_member: false
  name: 13-methyl-6,7,8,9,11,12,14,15,16,17-decahydrocyclopenta[a]phenanthrene-3,16,17-triol
  smiles_string: CC12CCC3c4ccc(O)cc4CCC3C1CC(O)C2O
- example_entity: CHEBI:95212
  expected_member: false
  name: 3-hydroxy-10,13-dimethyl-1,2,3,4,7,8,9,11,12,14,15,16-dodecahydrocyclopenta[a]phenanthren-17-one
  smiles_string: CC12CCC3C(CC=C4CC(O)CCC43C)C1CCC2=O
- example_entity: CHEBI:177019
  expected_member: true
  known_definition_disagreement: true
  name: 5,9-hexacosadienoic acid
  smiles_string: CCCCCCCCCCCCCCCC/C=C/CC/C=C/CCCC(=O)O
- example_entity: CHEBI:181126
  expected_member: false
  known_definition_disagreement: true
  name: Hyodeoxycholylglycine
  smiles_string: CC(CCC(=O)NCC(=O)O)C1CCC2C3CC(O)C4CC(O)CCC4(C)C3CCC12C
description: A steroid monocarboxylic acid with a C24 to C27 cholanic or cholestanoic
  skeleton.
differentiae:
- counted_group: CHEBI:46883
  max_value: 1
  min_value: 1
- max_value: 27
  min_value: 24
  on_property: chemrof:carbon_atom_count
genus: CHEBI:35341
id: CHEBI:3098
name: bile acid

```
## GroupingByGenusAndGroupCount-diglyceride
### Input
```yaml
classification_examples:
- example_entity: CHEBI:173246
  expected_member: true
  name: Glycerol 1,2-diacetate
  smiles_string: CC(=O)OCC(CO)OC(C)=O
- example_entity: CHEBI:76537
  expected_member: true
  name: 1,2-dibutyrin
  smiles_string: CCCC(=O)OCC(CO)OC(=O)CCC
- example_entity: CHEBI:76503
  expected_member: false
  name: monobutyrin
  smiles_string: CCCC(=O)OCC(O)CO
- example_entity: CHEBI:173558
  expected_member: false
  name: (R)-glycerol 1-acetate
  smiles_string: CC(=O)OC[C@@H](O)CO
- example_entity: CHEBI:52638
  expected_member: true
  known_definition_disagreement: true
  name: 1-O-hexadecyl-2-O-lauroyl-sn-glycerol
  smiles_string: CCCCCCCCCCCCCCCCOC[C@H](CO)OC(=O)CCCCCCCCCCC
- example_entity: CHEBI:77681
  expected_member: false
  known_definition_disagreement: true
  name: 1-palmityl-2-acetyl-3-lauroyl-sn-glycerol
  smiles_string: CCCCCCCCCCCCCCCCOC[C@H](COC(=O)CCCCCCCCCCC)OC(C)=O
  upstream_finding: chemrof.finding:kfqep7xbhi
counted_group: chemrof:CarboxylicEsterGroup
description: A glyceride with exactly two acyl esters.
genus: CHEBI:47778
id: CHEBI:18035
max_value: 2
min_value: 2
name: diglyceride

```
## GroupingByGenusAndRangeRestriction-polyunsaturated_fatty_acyl_coa
### Input
```yaml
classification_examples:
- example_entity: CHEBI:15530
  expected_member: true
  name: linoleoyl-CoA
  smiles_string: CCCCC/C=CC/C=CCCCCCCCC(=O)SCCNC(=O)CCNC(=O)[C@H](O)C(C)(C)COP(=O)(O)OP(=O)(O)OC[C@H]1O[C@@H](n2cnc3c(N)ncnc32)[C@H](O)[C@@H]1OP(=O)(O)O
- example_entity: CHEBI:15534
  expected_member: false
  name: oleoyl-CoA
  smiles_string: CCCCCCCC/C=CCCCCCCCC(=O)SCCNC(=O)CCNC(=O)[C@H](O)C(C)(C)COP(=O)(O)OP(=O)(O)OC[C@H]1O[C@@H](n2cnc3c(N)ncnc32)[C@H](O)[C@@H]1OP(=O)(O)O
- example_entity: CHEBI:15525
  expected_member: false
  name: palmitoyl-CoA
  smiles_string: CCCCCCCCCCCCCCCC(=O)SCCNC(=O)CCNC(=O)[C@H](O)C(C)(C)COP(=O)(O)OP(=O)(O)OC[C@H]1O[C@@H](n2cnc3c(N)ncnc32)[C@H](O)[C@@H]1OP(=O)(O)O
description: An unsaturated fatty acyl-CoA in which the fatty acyl chain contains
  two or more carbon-carbon double bonds (e.g. linolenoyl-CoA, 18:3).
genus: CHEBI:37554
id: chemrof:PolyunsaturatedFattyAcylCoA
min_value: 2
name: polyunsaturated fatty acyl-CoA
on_property: chemrof:carbon_carbon_double_bond_number
smarts_string: '[CX3;!$(C=O)]=[CX3;!$(C=O)]'
subtype_of:
- CHEBI:51006

```
## Collection-nitrites
### Input
```yaml
entities:
- empirical_formula: "NO\u22122"
  has_atom_occurrences:
  - name: _:nitrite-o1
    occurrence_of: oxygen
  - name: _:nitrite-o2
    occurrence_of: oxygen
  - name: _:nitrite-n1
    occurrence_of: nitrogen
  has_bonds:
  - bond_order: 2
    bond_type: sigma
    object: _:nitrite-n1
    subject: _:nitrite-o1
  - bond_order: 1
    bond_type: sigma
    object: _:nitrite-n1
    subject: _:nitrite-o2
  id: CHEBI:16301
  molecular_mass: 46.005
  name: nitrite
  smiles_string: N(=O)[O-]
  type: chemrof:PolyatomicIon
- empirical_formula: HNO2
  has_atom_occurrences:
  - name: _:nitrous_acid-o1
    occurrence_of: oxygen
  - name: _:nitrous_acid-o2
    occurrence_of: oxygen
  - name: _:nitrous_acid-n1
    occurrence_of: nitrogen
  - name: _:nitrous_acid-h1
    occurrence_of: hydrogen
  has_bonds:
  - bond_order: 2
    object: _:nitrous_acid-n1
    subject: _:nitrous_acid-o1
  - bond_order: 1
    object: _:nitrous_acid-n1
    subject: _:nitrous_acid-o2
  - bond_order: 1
    object: _:nitrous_acid-h1
    subject: _:nitrous_acid-o2
  id: CHEBI:25567
  molecular_mass: 47.013
  name: nitrous acid
  smiles_string: N(=O)O
  type: chemrof:PolyatomicIon

```
## GroupingByGenusAndPropertyValue-branched_chain_fatty_acyl_coa
### Input
```yaml
classification_examples:
- example_entity: CHEBI:15479
  expected_member: true
  name: isobutyryl-CoA
  smiles_string: CC(C)C(=O)SCCNC(=O)CCNC(=O)[C@H](O)C(C)(C)COP(=O)(O)OP(=O)(O)OC[C@H]1O[C@@H](n2cnc3c(N)ncnc32)[C@H](O)[C@@H]1OP(=O)(O)O
- example_entity: CHEBI:15477
  expected_member: true
  name: 2-methylbutanoyl-CoA
  smiles_string: CCC(C)C(=O)SCCNC(=O)CCNC(=O)[C@H](O)C(C)(C)COP(=O)(O)OP(=O)(O)OC[C@H]1O[C@@H](n2cnc3c(N)ncnc32)[C@H](O)[C@@H]1OP(=O)(O)O
- example_entity: CHEBI:185551
  expected_member: false
  name: 4-({[({[5-(6-amino-9H-purin-9-yl)-4-hydroxy-3-(phosphonooxy)oxolan-2-yl]methoxy}(hydroxy)phosphoryl)oxy](hydroxy)phosphoryl}oxy)-2-hydroxy-N-[2-({2-[(3-hydroxytetradec-8-enoyl)sulfanyl]ethyl}-C-hydroxycarbonimidoyl)ethyl]-3,3-dimethylbutanimidic
    acid
  smiles_string: CCCCCC=CCCCCC(O)CC(=O)SCCNC(=O)CCNC(=O)C(O)C(C)(C)COP(=O)(O)OP(=O)(O)OCC1OC(n2cnc3c(N)ncnc32)C(O)C1OP(=O)(O)O
- example_entity: CHEBI:180733
  expected_member: false
  name: Palmitelaidoyl-CoA
  smiles_string: CCCCCC/C=C/CCCCCCCC(=O)SCCNC(=O)CCNC(=O)C(O)C(C)(C)COP(=O)(O)OP(=O)(O)OCC1OC(n2cnc3c(N)ncnc32)C(O)C1OP(=O)(O)O
- example_entity: CHEBI:233751
  expected_member: true
  known_definition_disagreement: true
  name: 3-Hydroxy-4-methylhex-2-enedioic acid CoA
  smiles_string: CC(CC(=O)[O-])C(O)CC(=O)SCCNC(=O)CCNC(=O)[C@H](O)C(C)(C)COP(=O)([O-])OP(=O)([O-])OC[C@H]1O[C@@H](n2cnc3c(N)ncnc32)[C@H](O)[C@@H]1OP(=O)([O-])[O-]
- example_entity: CHEBI:15481
  expected_member: false
  known_definition_disagreement: true
  name: 3-hydroxy-2-methylpropanoyl-CoA
  smiles_string: CC(CO)C(=O)SCCNC(=O)CCNC(=O)[C@H](O)C(C)(C)COP(=O)(O)OP(=O)(O)OC[C@H]1O[C@@H](n2cnc3c(N)ncnc32)[C@H](O)[C@@H]1OP(=O)(O)O
  upstream_finding: chemrof.finding:4uikq7ilzv
description: A fatty acyl-CoA whose fatty acyl chain carries one or more alkyl substituents.
  Processed by peroxisomal (partial) beta-oxidation.
genus: CHEBI:37554
id: CHEBI:61912
name: branched-chain fatty acyl-CoA
on_property: chemrof:is_branched
subtype_of:
- CHEBI:37554
value: 'true'
value_datatype: xsd:boolean

```
## MolecularComponentGroupingClass-carboxy_group
### Input
```yaml
description: The -C(=O)OH group. One occurrence per carboxy carbon.
id: CHEBI:46883
name: carboxy group
smarts_string: '[CX3](=O)[OX2H1]'

```
## MoleculeGroupingClass-ferroheme
### Input
```yaml
description: Any iron(II)-porphyrin coordination complex. The differentia is the +2
  oxidation state of the iron. The formal charge written on the iron in SMILES does
  not show it (ChEBI draws ferroheme b with an Fe(-2) centre and ferroheme a with
  a neutral one), but it can be computed from the structure, for example with RDKit's
  CalcOxidationNumbers, and it equals the Fe charge in the standard InChI. It is a
  property of the iron atom rather than of the molecule, so none of the current grouping
  patterns can define this class. Members state it on their iron AtomOccurrence via
  oxidation_number.
id: CHEBI:38573
name: ferroheme
subtype_of:
- CHEBI:30413

```
## GroupingByGenusAndRangeRestriction-very_long_chain_fatty_acid
### Input
```yaml
classification_examples:
- example_entity: CHEBI:42394
  expected_member: true
  name: tricosanoic acid
  smiles_string: CCCCCCCCCCCCCCCCCCCCCCC(=O)O
- example_entity: CHEBI:28866
  expected_member: true
  name: tetracosanoic acid
  smiles_string: CCCCCCCCCCCCCCCCCCCCCCCC(=O)O
- example_entity: CHEBI:45564
  expected_member: false
  name: 5-hydroxypentanoic acid
  smiles_string: O=C(O)CCCCO
- example_entity: CHEBI:38369
  expected_member: false
  name: cis-pent-3-enoic acid
  smiles_string: C/C=CCC(=O)O
- example_entity: CHEBI:180031
  expected_member: true
  known_definition_disagreement: true
  name: 22:1(9Z)
  smiles_string: CCCCCCCCCCCC/C=CCCCCCCCC(=O)O
- example_entity: CHEBI:84878
  expected_member: false
  known_definition_disagreement: true
  name: 20-methyldocosanoic acid
  smiles_string: CCC(C)CCCCCCCCCCCCCCCCCCC(=O)O
description: A fatty acid with a chain longer than 22 carbons.
genus: CHEBI:35366
id: CHEBI:27283
min_value: 23
name: very long-chain fatty acid
on_property: chemrof:carbon_number

```
## SubatomicParticle-proton
### Input
```yaml
id: CHEBI:24636
name: proton
subatomic_particle_type: proton
type: chemrof:SubatomicParticle

```
## AtomAnion-chloride
### Input
```yaml
atomic_number: 17
elemental_charge: -1
id: CHEBI:17996
name: chloride
symbol: Cl
type: chemrof:AtomAnion

```
## Reaction-methionine_adenosyltransferase
### Input
```yaml
direction: l->r
has_allosteric_regulation:
- effector: INCHIKEY:MEFKEPWMEQBLKI-AIRLBKTGSA-O
  modification_type: activation
  regulated_enzyme: MAT3
has_competitive_inhibition:
- effector: INCHIKEY:MEFKEPWMEQBLKI-AIRLBKTGSA-O
  regulated_enzyme: MAT1
id: RHEA:21080
left_participants:
- participant: INCHIKEY:FFEARJCKVFRZRR-BYPYZUCNSA-N
  stoichiometry: 1.0
- participant: INCHIKEY:ZKHQWZAMYRWXGA-KQYNXXCUSA-J
  stoichiometry: 1.0
name: methionine adenosyltransferase reaction
reaction_mechanism: irreversible_michaelis_menten
right_participants:
- participant: INCHIKEY:MEFKEPWMEQBLKI-AIRLBKTGSA-O
  stoichiometry: 1.0
- participant: INCHIKEY:NBIIXXVUZAFLBC-UHFFFAOYSA-L
  stoichiometry: 1.0
- participant: INCHIKEY:XPPKVPWEQAFLFU-UHFFFAOYSA-K
  stoichiometry: 1.0
type: chemrof:Reaction

```
## ImpreciseChemicalMixture-wolfes_vitamin_mix
### Input
```yaml
has_proportional_parts:
- composed_of: CHEBI:16709
  concentration:
    unit: mg/L
    value: 10.0
- composed_of: CHEBI:30753
  concentration:
    unit: mg/L
    value: 5.0
- composed_of: CHEBI:30314
  concentration:
    unit: mg/L
    value: 5.0
- composed_of: CHEBI:15940
  concentration:
    unit: mg/L
    value: 5.0
- composed_of: CHEBI:17015
  concentration:
    unit: mg/L
    value: 5.0
- composed_of: CHEBI:49105
  concentration:
    unit: mg/L
    value: 5.0
- composed_of: CHEBI:7916
  concentration:
    unit: mg/L
    value: 5.0
- composed_of: CHEBI:15956
  concentration:
    unit: mg/L
    value: 2.0
- composed_of: CHEBI:27470
  concentration:
    unit: mg/L
    value: 2.0
- composed_of: CHEBI:17439
  concentration:
    unit: mg/L
    value: 0.1
id: ex:wolfes_vitamin_mix
name: Wolfe's vitamin mix
type: chemrof:ImpreciseChemicalMixture

```
## GroupingBySmarts-organic_molecular_entity
### Input
```yaml
classification_examples:
- example_entity: CHEBI:49019
  expected_member: true
  name: 3-methylthiopropanol
  smiles_string: CSCCCO
- example_entity: CHEBI:30321
  expected_member: true
  name: 2-hydroxyacetamide
  smiles_string: NC(=O)CO
- example_entity: CHEBI:30236
  expected_member: false
  name: difluorine
  smiles_string: FF
- example_entity: CHEBI:27698
  expected_member: false
  name: vanadium atom
  smiles_string: '[V]'
- example_entity: CHEBI:194541
  expected_member: false
  known_definition_disagreement: true
  name: oganesson atom
  smiles_string: '[C]'
  upstream_finding: chemrof.finding:iwzho6yzpp
description: A molecular entity that contains at least one carbon atom.
genus: CHEBI:23367
id: CHEBI:50860
name: organic molecular entity
smarts_string: '[#6]'

```
## AtomAnion-fluoride
### Input
```yaml
elemental_charge: -1
has_element: F
id: CHEBI:17051
name: fluoride
type: chemrof:AtomAnion

```
## AcidAnionGroupingClass-amino_acid_anion
### Input
```yaml
classification_examples:
- example_entity: CHEBI:32508
  expected_member: true
  name: glycinate
  smiles_string: NCC(=O)[O-]
- example_entity: CHEBI:46915
  expected_member: true
  name: sarcosinate
  smiles_string: CNCC(=O)[O-]
- example_entity: CHEBI:40823
  expected_member: false
  name: (aminooxy)acetic acid
  smiles_string: NOCC(=O)O
- example_entity: CHEBI:143299
  expected_member: false
  name: propylcarbamic acid
  smiles_string: CCCNC(=O)O
- example_entity: CHEBI:13941
  expected_member: true
  known_definition_disagreement: true
  name: carbamate
  smiles_string: NC(=O)[O-]
  upstream_finding: chemrof.finding:eqpfbvirrm
conjugate_base_of: CHEBI:33709
description: The conjugate base of an amino acid.
id: CHEBI:37022
name: amino-acid anion

```
## GroupingByGenusAndRangeRestriction-short_chain_fatty_acyl_coa
### Input
```yaml
classification_examples:
- example_entity: CHEBI:15517
  expected_member: true
  name: butyryl-CoA
  smiles_string: CCCC(=O)SCCNC(=O)CCNC(=O)[C@H](O)C(C)(C)COP(=O)(O)OP(=O)(O)OC[C@H]1O[C@@H](n2cnc3c(N)ncnc32)[C@H](O)[C@@H]1OP(=O)(O)O
- example_entity: CHEBI:15536
  expected_member: true
  name: pentanoyl-CoA
  smiles_string: CCCCC(=O)SCCNC(=O)CCNC(=O)[C@H](O)C(C)(C)COP(=O)(O)OP(=O)(O)OC[C@H]1O[C@@H](n2cnc3c(N)ncnc32)[C@H](O)[C@@H]1OP(=O)(O)O
- example_entity: CHEBI:185551
  expected_member: false
  name: 4-({[({[5-(6-amino-9H-purin-9-yl)-4-hydroxy-3-(phosphonooxy)oxolan-2-yl]methoxy}(hydroxy)phosphoryl)oxy](hydroxy)phosphoryl}oxy)-2-hydroxy-N-[2-({2-[(3-hydroxytetradec-8-enoyl)sulfanyl]ethyl}-C-hydroxycarbonimidoyl)ethyl]-3,3-dimethylbutanimidic
    acid
  smiles_string: CCCCCC=CCCCCC(O)CC(=O)SCCNC(=O)CCNC(=O)C(O)C(C)(C)COP(=O)(O)OP(=O)(O)OCC1OC(n2cnc3c(N)ncnc32)C(O)C1OP(=O)(O)O
- example_entity: CHEBI:180733
  expected_member: false
  name: Palmitelaidoyl-CoA
  smiles_string: CCCCCC/C=C/CCCCCCCC(=O)SCCNC(=O)CCNC(=O)C(O)C(C)(C)COP(=O)(O)OP(=O)(O)OCC1OC(n2cnc3c(N)ncnc32)C(O)C1OP(=O)(O)O
- example_entity: CHEBI:131951
  expected_member: true
  known_definition_disagreement: true
  name: 4-methylpentanoyl-CoA
  smiles_string: CC(C)CCC(=O)SCCNC(=O)CCNC(=O)[C@H](O)C(C)(C)COP(=O)(O)OP(=O)(O)OC[C@H]1O[C@@H](n2cnc3c(N)ncnc32)[C@H](O)[C@@H]1OP(=O)(O)O
- example_entity: CHEBI:15513
  expected_member: false
  known_definition_disagreement: true
  name: acryloyl-CoA
  smiles_string: C=CC(=O)SCCNC(=O)CCNC(=O)[C@H](O)C(C)(C)COP(=O)(O)OP(=O)(O)OC[C@H]1O[C@@H](n2cnc3c(N)ncnc32)[C@H](O)[C@@H]1OP(=O)(O)O
  upstream_finding: chemrof.finding:alquxylb6t
description: A linear fatty acyl-CoA in which the fatty acyl group has a short (up
  to C5) carbon chain.
genus: CHEBI:37554
id: CHEBI:61905
max_value: 5
min_value: 2
name: short-chain fatty acyl-CoA
on_property: chemrof:carbon_number
subtype_of:
- chemrof:LinearFattyAcylCoA

```
## MolecularComponentGroupingClass-oxo_group
### Input
```yaml
description: A carbonyl oxygen on a carbon that carries no single-bonded O, N or S
  (aldehyde or ketone, not acid, ester or amide).
id: chemrof:OxoGroup
name: oxo group
smarts_string: '[OX1]=[#6;!$([#6]-[OX2,OX1-,NX3,SX2])]'

```
## GroupingByGenusAndRangeRestriction-medium_chain_fatty_acid
### Input
```yaml
classification_examples:
- example_entity: CHEBI:30776
  expected_member: true
  name: hexanoic acid
  smiles_string: CCCCCC(=O)O
- example_entity: CHEBI:17869
  expected_member: true
  name: 6-hydroxyhexanoic acid
  smiles_string: O=C(O)CCCCCO
- example_entity: CHEBI:30768
  expected_member: false
  name: propionic acid
  smiles_string: CCC(=O)O
- example_entity: CHEBI:17418
  expected_member: false
  name: valeric acid
  smiles_string: CCCCC(=O)O
- example_entity: CHEBI:176776
  expected_member: true
  known_definition_disagreement: true
  name: cis-3-hexenylacetate
  smiles_string: CC/C=CCCCC(=O)[O-]
- example_entity: CHEBI:16586
  expected_member: false
  known_definition_disagreement: true
  name: 6-aminohexanoic acid
  smiles_string: NCCCCCC(=O)O
description: A fatty acid with a chain of 6 to 12 carbons.
genus: CHEBI:35366
id: CHEBI:59554
max_value: 12
min_value: 6
name: medium-chain fatty acid
on_property: chemrof:carbon_number

```
## GroupingBySmarts-alpha_amino_acid
### Input
```yaml
classification_examples:
- example_entity: CHEBI:15428
  expected_member: true
  name: glycine
  smiles_string: NCC(=O)O
- example_entity: CHEBI:15620
  expected_member: true
  name: N-ethylglycine
  smiles_string: CCNCC(=O)O
- example_entity: CHEBI:45379
  expected_member: false
  name: methylcarbamic acid
  smiles_string: CNC(=O)O
- example_entity: CHEBI:16958
  expected_member: false
  name: beta-alanine
  smiles_string: NCCC(=O)O
- example_entity: CHEBI:17123
  expected_member: true
  known_definition_disagreement: true
  name: 2-aminoacrylic acid
  smiles_string: C=C(N)C(=O)O
- example_entity: CHEBI:38108
  expected_member: false
  known_definition_disagreement: true
  name: azetidine-2-carboxylic acid
  smiles_string: O=C(O)C1CCN1
  upstream_finding: chemrof.finding:eyigi2qipb
description: An amino acid with an amino group on the carbon alpha to a carboxy group.
genus: CHEBI:33709
id: CHEBI:33704
name: alpha-amino acid
smarts_string: '[NX3;!$(N[#6]=[O,S,N])][CX4][CX3](=O)[OX2H1]'

```
## GroupingByGenusAndGroupCount-nucleoside
### Input
```yaml
classification_examples:
- example_entity: CHEBI:110174
  expected_member: true
  name: '[5-(6-aminopurin-9-yl)-2-oxolanyl]methanol'
  smiles_string: Nc1ncnc2c1ncn2C1CCC(CO)O1
- example_entity: CHEBI:181069
  expected_member: true
  name: 4-Amino-1-[5-(hydroxymethyl)oxolan-2-yl]pyrimidin-2-one
  smiles_string: Nc1ccn(C2CCC(CO)O2)c(=O)n1
- example_entity: CHEBI:15882
  expected_member: false
  name: phenol
  smiles_string: Oc1ccccc1
- example_entity: CHEBI:193948
  expected_member: false
  name: Thiiranepropanenitrile
  smiles_string: N#CCCC1CS1
- example_entity: CHEBI:156331
  expected_member: true
  known_definition_disagreement: true
  name: 3'-deoxy-3',4'-didehydro-cytidine
  smiles_string: Nc1ccn([C@@H]2OC(CO)=C[C@H]2O)c(=O)n1
- example_entity: CHEBI:58245
  expected_member: false
  known_definition_disagreement: true
  name: 2'-deoxyadenosine 5'-monophosphate(2-)
  smiles_string: Nc1ncnc2c1ncn2[C@H]1C[C@H](O)[C@@H](COP(=O)([O-])[O-])O1
  upstream_finding: chemrof.finding:lsuezlc4zq
counted_group: chemrof:PhosphoGroup
description: A nucleobase pentofuranoside with no phosphate.
genus: chemrof:NucleobasePentofuranoside
id: CHEBI:33838
max_value: 0
min_value: 0
name: nucleoside

```
## GroupingBySmarts-deoxyribonucleoside
### Input
```yaml
classification_examples:
- example_entity: CHEBI:110174
  expected_member: true
  name: '[5-(6-aminopurin-9-yl)-2-oxolanyl]methanol'
  smiles_string: Nc1ncnc2c1ncn2C1CCC(CO)O1
- example_entity: CHEBI:181069
  expected_member: true
  name: 4-Amino-1-[5-(hydroxymethyl)oxolan-2-yl]pyrimidin-2-one
  smiles_string: Nc1ccn(C2CCC(CO)O2)c(=O)n1
- example_entity: CHEBI:181606
  expected_member: false
  name: 4-Amino-1-[4-hydroxy-5-(hydroxymethyl)-3-methoxyoxolan-2-yl]pyrimidin-2-one
  smiles_string: COC1C(O)C(CO)OC1n1ccc(N)nc1=O
- example_entity: CHEBI:93913
  expected_member: false
  name: 2-(6-aminopurin-9-yl)-5-(hydroxymethyl)oxolane-3,4-diol
  smiles_string: Nc1ncnc2c1ncn2C1OC(CO)C(O)C1O
- example_entity: CHEBI:230781
  expected_member: true
  known_definition_disagreement: true
  name: 4-Amino-1-[(2R,5R)-5-(aminomethyl)-3,4-dihydroxyoxolan-2-yl]pyrimidin-2-one
  smiles_string: NCC1OC(n2ccc(N)nc2=O)C(O)C1O
- example_entity: CHEBI:750481
  expected_member: false
  known_definition_disagreement: true
  name: ropidoxuridine
  smiles_string: O=c1ncc(I)cn1[C@H]1C[C@H](O)[C@@H](CO)O1
description: A nucleoside whose sugar is 2'-deoxy (including 2',3'-dideoxy).
genus: CHEBI:33838
id: CHEBI:23636
name: deoxyribonucleoside
smarts_string: '[n,N;R][CH1]1O[CX4][CX4][CH2]1'

```
## GroupingByGenusAndRangeRestriction-hydrocarbon
### Input
```yaml
classification_examples:
- example_entity: CHEBI:42266
  expected_member: true
  name: ethane
  smiles_string: CC
- example_entity: CHEBI:27518
  expected_member: true
  name: acetylene
  smiles_string: C#C
- example_entity: CHEBI:173654
  expected_member: false
  name: Methyl propyl trisulfide
  smiles_string: CCCSSSC
- example_entity: CHEBI:30954
  expected_member: false
  name: pyridazine
  smiles_string: c1ccnnc1
- example_entity: CHEBI:33831
  expected_member: true
  known_definition_disagreement: true
  name: 2-methoxycyclohexa-1,3-dien-5-yne
  smiles_string: COc1cc#ccc1
  upstream_finding: chemrof.finding:siocnunhs3
- example_entity: CHEBI:175002
  expected_member: false
  known_definition_disagreement: true
  name: 1,2,3,4-Tetrahydro-1-phenyl-4-(2-phenylethyl)naphthalene
  smiles_string: c1ccc(CCC2CCC(c3ccccc3)c3ccccc32)cc1
  upstream_finding: chemrof.finding:y6jdajs5ox
description: A compound consisting of carbon and hydrogen only.
genus: CHEBI:50860
id: CHEBI:24632
max_value: 0
min_value: 0
name: hydrocarbon
on_property: chemrof:heteroatom_count

```
## GroupingBySmarts-diacyl_sn_glycero_3_phosphocholine
### Input
```yaml
classification_examples:
- example_entity: CHEBI:179505
  expected_member: true
  name: PC(2:0/2:0)
  smiles_string: CC(=O)OC[C@H](COP(=O)([O-])OCC[N+](C)(C)C)OC(C)=O
- example_entity: CHEBI:168873
  expected_member: true
  name: PC(5:0/5:0)
  smiles_string: CCCCC(=O)OC[C@H](COP(=O)([O-])OCC[N+](C)(C)C)OC(=O)CCCC
- example_entity: CHEBI:241349
  expected_member: false
  name: dimyristoyl phosphatidylcholine
  smiles_string: CCCCCCCCCCCCCC(=O)OCC(COP(=O)([O-])OCC[N+](C)(C)C)OC(=O)CCCCCCCCCCCCC
- example_entity: CHEBI:194707
  expected_member: true
  known_definition_disagreement: true
  name: 2-[2,3-Di(hexanoyloxy)propoxy-hydroxyphosphoryl]oxyethyl-trimethylazanium
  smiles_string: CCCCCC(=O)OC[C@@H](COP(=O)(O)OCC[N+](C)(C)C)OC(=O)CCCCC
description: A phosphatidylcholine with sn-glycerol 3-phosphate stereochemistry.
genus: CHEBI:64482
id: CHEBI:57643
name: 1,2-diacyl-sn-glycero-3-phosphocholine
smarts_string: '[#6]C(=O)OC[C@H](COP(~O)(~O)OCC[N+](C)(C)C)OC(=O)[#6]'

```
## GroupingByGenusAndGroupCount-diol
### Input
```yaml
classification_examples:
- example_entity: CHEBI:16109
  expected_member: true
  name: propane-1,3-diol
  smiles_string: OCCCO
- example_entity: CHEBI:131198
  expected_member: true
  name: (Z)-1,2-ethenediol
  smiles_string: O/C=CO
- example_entity: CHEBI:760845
  expected_member: false
  name: 3-iodo-1-propanol
  smiles_string: OCCCI
- example_entity: CHEBI:183092
  expected_member: false
  name: 4-hydroxybutylnitrile
  smiles_string: N#CCCCO
- example_entity: CHEBI:229029
  expected_member: true
  known_definition_disagreement: true
  name: 6-Gingediol
  smiles_string: CCCCCC(O)CC(O)CCc1ccc(O)c(OC)c1
- example_entity: CHEBI:133842
  expected_member: false
  known_definition_disagreement: true
  name: toluquinol
  smiles_string: Cc1cc(O)ccc1O
counted_group: CHEBI:43176
description: A compound with exactly two hydroxy groups.
genus: CHEBI:33822
id: CHEBI:23824
max_value: 2
min_value: 2
name: diol

```
## GroupingByIntersection-ketose
### Input
```yaml
classification_examples:
- example_entity: CHEBI:16016
  expected_member: true
  name: dihydroxyacetone
  smiles_string: O=C(CO)CO
- example_entity: CHEBI:23958
  expected_member: true
  name: erythrulose
  smiles_string: O=C(CO)C(O)CO
- example_entity: CHEBI:197142
  expected_member: false
  name: b-Mercaptolactic acid
  smiles_string: O=C(O)C(O)CS
- example_entity: CHEBI:179307
  expected_member: false
  name: 2-Hydroxyhexan-3-one
  smiles_string: CCCC(=O)C(C)O
- example_entity: CHEBI:50070
  expected_member: true
  known_definition_disagreement: true
  name: ascopyrone M
  smiles_string: O=C1CO[C@H](CO)C=C1O
- example_entity: CHEBI:165240
  expected_member: false
  known_definition_disagreement: true
  name: Lyxulose
  smiles_string: OCC1(O)OC[C@H](O)[C@H]1O
  upstream_finding: chemrof.finding:m5vdblrf36
description: A monosaccharide that is a polyhydroxy ketone or its cyclic hemiketal.
id: CHEBI:24978
intersection_of_classes:
- CHEBI:35381
- chemrof:KetoseUnit
name: ketose

```
## NetUnchargedMolecule-ferroheme_a
### Input
```yaml
IUPAC_name: '[3,3''-{7-ethenyl-17-formyl-12-[(1S,4E,8E)-1-hydroxy-5,9,13-trimethyltetradeca-4,8,12-trien-1-yl]-3,8,13-trimethylporphyrin-2,18-diyl-kappa(4)N(21),N(22),N(23),N(24)}dipropanoato(2-)]iron'
classified_by:
- CHEBI:24479
- CHEBI:38573
elemental_charge: 0
has_atom_occurrences:
- coordination_number: 4
  name: ferroheme_a-fe1
  occurrence_of: Fe
  oxidation_number: 2
- name: ferroheme_a-n21
  occurrence_of: N
- name: ferroheme_a-n22
  occurrence_of: N
- name: ferroheme_a-n23
  occurrence_of: N
- name: ferroheme_a-n24
  occurrence_of: N
has_bonds:
- bond_order: 1
  object: ferroheme_a-n21
  subject: ferroheme_a-fe1
- bond_order: 1
  object: ferroheme_a-n22
  subject: ferroheme_a-fe1
- bond_order: 1
  object: ferroheme_a-n23
  subject: ferroheme_a-fe1
- bond_order: 1
  object: ferroheme_a-n24
  subject: ferroheme_a-fe1
id: CHEBI:36163
inchi_key_string: ZGGYGTCPXNDTRV-PRYGPKJJSA-L
inchi_string: InChI=1S/C49H58N4O6.Fe/c1-9-34-31(6)39-25-45-49(46(55)18-12-17-30(5)16-11-15-29(4)14-10-13-28(2)3)33(8)40(52-45)24-44-37(27-54)36(20-22-48(58)59)43(53-44)26-42-35(19-21-47(56)57)32(7)38(51-42)23-41(34)50-39;/h9,13,15,17,23-27,46,55H,1,10-12,14,16,18-22H2,2-8H3,(H4,50,51,52,53,54,56,57,58,59);/q;+2/p-2/b29-15+,30-17+,38-23-,39-25-,40-24-,41-23-,42-26-,43-26-,44-24-,45-25-;/t46-;/m0./s1
is_organic: true
molecular_formula: C49H56FeN4O6
molecular_mass: 852.854
name: ferroheme a
smiles_string: '[H]C(=O)C1=C(CCC(=O)O)C2=[N]3C1=Cc1c(C)c([C@@H](O)CC/C=C(\C)CC/C=C(\C)CCC=C(C)C)c4[n]1[Fe]31[N]3=C(C=c5c(C)c(CCC(=O)O)c([n]51)=C2)C(C=C)=C(C)C3=C4'
type: chemrof:NetUnchargedMolecule

```
## GroupingBySmarts-ketose_unit
### Input
```yaml
classification_examples:
- example_entity: CHEBI:48095
  expected_member: true
  name: keto-D-fructose
  smiles_string: O=C(CO)[C@@H](O)[C@H](O)[C@H](O)CO
- example_entity: CHEBI:16016
  expected_member: true
  name: dihydroxyacetone
  smiles_string: O=C(CO)CO
- example_entity: CHEBI:15903
  expected_member: false
  name: beta-D-glucose
  smiles_string: OC[C@H]1O[C@@H](O)[C@H](O)[C@@H](O)[C@@H]1O
- example_entity: CHEBI:15366
  expected_member: false
  name: acetic acid
  smiles_string: CC(=O)O
description: A polyhydroxy ketone (open-chain, carbonyl flanked by two hydroxylated
  carbons) or cyclic hemiketal motif. Helper.
genus: CHEBI:50860
id: chemrof:KetoseUnit
name: ketose unit
smarts_string: '[$([CX3;!R](=O)([CX4][OX2H1])[CX4][OX2H1]),$([CX4H0;R]([OX2H1])([OX2;R][CX4;R])([CX4;!R][OX2])[CX4H1;R][OX2H1])]'

```
## AcidAnionGroupingClass-alpha_amino_acid_anion
### Input
```yaml
classification_examples:
- example_entity: CHEBI:32508
  expected_member: true
  name: glycinate
  smiles_string: NCC(=O)[O-]
- example_entity: CHEBI:46915
  expected_member: true
  name: sarcosinate
  smiles_string: CNCC(=O)[O-]
- example_entity: CHEBI:15611
  expected_member: false
  name: sarcosine
  smiles_string: CNCC(=O)O
- example_entity: CHEBI:213462
  expected_member: false
  name: N-(2-aminoethyl)-glycine
  smiles_string: NCCNCC(=O)O
- example_entity: CHEBI:58020
  expected_member: true
  known_definition_disagreement: true
  name: 2-aminoacrylate
  smiles_string: C=C(N)C(=O)[O-]
- example_entity: CHEBI:144484
  expected_member: false
  known_definition_disagreement: true
  name: (2R)-2-ammonio-2-carboxylatoethyl-disulfanyl-oxopropanoate
  smiles_string: '[NH3+][C@@H](CSSCC(=O)C(=O)[O-])C(=O)[O-]'
  upstream_finding: chemrof.finding:e6qcila6gj
conjugate_base_of: CHEBI:33704
description: The conjugate base of an alpha-amino acid.
id: CHEBI:33558
name: alpha-amino-acid anion

```
## GroupingByGenusAndGroupCount-oxo_fatty_acid
### Input
```yaml
classification_examples:
- example_entity: CHEBI:15344
  expected_member: true
  name: acetoacetic acid
  smiles_string: CC(=O)CC(=O)O
- example_entity: CHEBI:2490
  expected_member: true
  name: 6-oxohexanoic acid
  smiles_string: O=CCCCCC(=O)O
- example_entity: CHEBI:17418
  expected_member: false
  name: valeric acid
  smiles_string: CCCCC(=O)O
- example_entity: CHEBI:16135
  expected_member: false
  name: isobutyric acid
  smiles_string: CC(C)C(=O)O
- example_entity: CHEBI:179404
  expected_member: false
  known_definition_disagreement: true
  name: 4-propionyl butyric acid
  smiles_string: CCC(=O)CCCC(=O)O
  upstream_finding: chemrof.finding:bf67fnwppr
counted_group: chemrof:OxoGroup
description: A fatty acid carrying at least one aldehydic or ketonic oxo group.
genus: CHEBI:35366
id: CHEBI:59644
min_value: 1
name: oxo fatty acid

```
## MolecularCation-methylammonium
### Input
```yaml
elemental_charge: 1
empirical_formula: CH6N
has_atom_occurrences:
- name: methylammonium-c1
  occurrence_of: C
- name: methylammonium-n1
  occurrence_of: N
- name: methylammonium-h1
  occurrence_of: H
- name: methylammonium-h2
  occurrence_of: H
- name: methylammonium-h3
  occurrence_of: H
- name: methylammonium-h4
  occurrence_of: H
- name: methylammonium-h5
  occurrence_of: H
- name: methylammonium-h6
  occurrence_of: H
has_atoms:
- C
- H
- H
- H
- N
- H
- H
- H
has_bonds:
- bond_order: 1
  bond_type: covalent
  object: methylammonium-h1
  subject: methylammonium-c1
- bond_order: 1
  bond_type: covalent
  object: methylammonium-h2
  subject: methylammonium-c1
- bond_order: 1
  bond_type: covalent
  object: methylammonium-h3
  subject: methylammonium-c1
- bond_order: 1
  bond_type: covalent
  object: methylammonium-n1
  subject: methylammonium-c1
- bond_order: 1
  bond_type: polar covalent
  object: methylammonium-h4
  subject: methylammonium-n1
- bond_order: 1
  bond_type: polar covalent
  object: methylammonium-h5
  subject: methylammonium-n1
- bond_order: 1
  bond_type: polar covalent
  object: methylammonium-h6
  subject: methylammonium-n1
id: CHEBI:59338
is_organic: true
name: methylammonium
smiles_string: C[NH3+]
type: chemrof:MolecularCation

```
## GroupingBySmarts-steroid
### Input
```yaml
classification_examples:
- example_entity: CHEBI:94444
  expected_member: true
  name: 17-hydroxy-10,13-dimethyl-1,2,6,7,8,9,11,12,14,15,16,17-dodecahydrocyclopenta[a]phenanthren-3-one
  smiles_string: CC12CCC(=O)C=C1CCC1C2CCC2(C)C(O)CCC12
- example_entity: CHEBI:95119
  expected_member: true
  name: LSM-6384
  smiles_string: C#C[C@]1(O)CCC2C3CCC4=Cc5oncc5CC4(C)C3CCC21C
- example_entity: CHEBI:30064
  expected_member: false
  name: dioxidanedicarbonitrile
  smiles_string: N#COOC#N
- example_entity: CHEBI:30772
  expected_member: false
  name: butyric acid
  smiles_string: CCCC(=O)O
- example_entity: CHEBI:215330
  expected_member: true
  known_definition_disagreement: true
  name: Kobutimycin B
  smiles_string: CCC(C)C(=O)OC(/C=C1/C=C(C)C2=NCCC3OC213)C(C)OC(C)=O
- example_entity: CHEBI:201063
  expected_member: false
  known_definition_disagreement: true
  name: 3-o-acetyl-16alpha-hydroxydehydrotrametenolic acid
  smiles_string: CC(=O)O[C@H]1CC[C@]2(C)C3=CC[C@]4(C)[C@@H](C(CCC=C(C)C)C(=O)O)[C@H](O)C[C@@]4(C)C3=CC[C@H]2C1(C)C
  upstream_finding: chemrof.finding:hiseodqawc
description: A compound with a cyclopenta[a]phenanthrene (gonane) carbon skeleton,
  at any level of saturation.
genus: CHEBI:50860
id: CHEBI:35341
name: steroid
smarts_string: '[#6]1~[#6]~[#6]~[#6]2~[#6](~[#6]~1)~[#6]~[#6]~[#6]1~[#6]~2~[#6]~[#6]~[#6]2~[#6]~[#6]~[#6]~[#6]~1~2'

```
## GroupingByGenusAndGroupCount-amino_acid
### Input
```yaml
classification_examples:
- example_entity: CHEBI:16865
  expected_member: true
  name: gamma-aminobutyric acid
  smiles_string: NCCCC(=O)O
- example_entity: CHEBI:15887
  expected_member: true
  name: 5-aminopentanoic acid
  smiles_string: NCCCCC(=O)O
- example_entity: CHEBI:1148
  expected_member: false
  name: 2-hydroxybutyric acid
  smiles_string: CCC(O)C(=O)O
- example_entity: CHEBI:165414
  expected_member: false
  name: 6-Hydroxy-2-hexynoic acid
  smiles_string: O=C(O)C#CCCCO
- example_entity: CHEBI:45379
  expected_member: true
  known_definition_disagreement: true
  name: methylcarbamic acid
  smiles_string: CNC(=O)O
- example_entity: CHEBI:181437
  expected_member: false
  known_definition_disagreement: true
  name: 2-Amino-5-hydroxybenzoic acid
  smiles_string: Nc1ccc(O)cc1C(=O)O
  upstream_finding: chemrof.finding:2bbz5n7ub4
counted_group: chemrof:AminoGroup
description: A carboxylic acid that contains at least one amino group.
genus: CHEBI:33575
id: CHEBI:33709
min_value: 1
name: amino acid

```
## MolecularComponentGroupingClass-carboxylic_ester_group
### Input
```yaml
description: The acyl carbon of a carboxylic ester, -C(=O)O-C.
id: chemrof:CarboxylicEsterGroup
name: carboxylic ester group
smarts_string: '[CX3;$(C[#6]),$([CH1])](=O)[OX2][#6]'

```
## GroupingBySmarts-heme
### Input
```yaml
classification_examples:
- example_entity: CHEBI:17627
  expected_member: true
  name: ferroheme b
  smiles_string: C=CC1=C(C)C2=Cc3c(C=C)c(C)c4[n]3[Fe-2]35[n]6c(c(C)c(CCC(=O)O)c6=CC6=[N+]3C(=C4)C(C)=C6CCC(=O)O)=CC1=[N+]25
- example_entity: CHEBI:36144
  expected_member: true
  name: ferriheme b
  smiles_string: C=CC1=C(C)C2=Cc3c(C=C)c(C)c4[n]3[Fe+]35[N]2=C1C=c1c(C)c(CCC(=O)O)c([n]13)=CC1=[N]5C(=C4)C(C)=C1CCC(=O)O
- example_entity: CHEBI:36163
  expected_member: true
  name: ferroheme a
  smiles_string: '[H]C(=O)C1=C(CCC(=O)O)C2=[N]3C1=Cc1c(C)c([C@@H](O)CC/C=C(\C)CC/C=C(\C)CCC=C(C)C)c4[n]1[Fe]31[N]3=C(C=c5c(C)c(CCC(=O)O)c([n]51)=C2)C(C=C)=C(C)C3=C4'
- example_entity: CHEBI:60562
  expected_member: true
  name: ferroheme c
  smiles_string: CC1=C(CCC(=O)O)C2=[N+]3C1=Cc1c(C)c(C(C)S)c4[n]1[Fe-2]31[n]3c(c(C)c(CCC(=O)O)c3=C2)=CC2=[N+]1C(=C4)C(C)=C2C(C)S
- example_entity: CHEBI:15430
  expected_member: false
  name: protoporphyrin IX
  smiles_string: CC1=C(C2=CC3=C(C(=C(N3)C=C4C(=C(C(=N4)C=C5C(=C(C(=N5)C=C1N2)C)C=C)C)C=C)C)CCC(=O)O)CCC(=O)O
description: 'A heme is any tetrapyrrolic chelate of iron. Membership is recognised
  structurally: an iron atom bonded to four five-membered-ring nitrogens. The SMARTS
  does not constrain the oxidation state, formal charges or axial ligands of the iron,
  nor how the Fe-N bonds are drawn, so it matches ferrohemes, ferrihemes, hemin and
  hematin alike, while zinc, magnesium and cobalt tetrapyrroles, free-base porphyrins
  and ferrocene do not match.'
genus: CHEBI:33892
id: CHEBI:30413
name: heme
smarts_string: '[Fe](~[#7;r5])(~[#7;r5])(~[#7;r5])~[#7;r5]'

```
## SubatomicParticle-neutron
### Input
```yaml
id: CHEBI:30222
name: neutron
subatomic_particle_type: neutron
type: chemrof:SubatomicParticle

```
## BaseCationGroupingClass-primary_ammonium_ion
### Input
```yaml
classification_examples:
- example_entity: CHEBI:57603
  expected_member: true
  name: ethanolaminium(1+)
  smiles_string: '[NH3+]CCO'
- example_entity: CHEBI:195458
  expected_member: true
  name: butan-1-aminium
  smiles_string: CCCC[NH3+]
- example_entity: CHEBI:16830
  expected_member: false
  name: methylamine
  smiles_string: CN
- example_entity: CHEBI:15862
  expected_member: false
  name: ethylamine
  smiles_string: CCN
conjugate_acid_of: CHEBI:32877
description: The conjugate acid of a primary amine.
id: CHEBI:65296
name: primary ammonium ion

```
## GroupingByGenusAndDifferentiae-sterol
### Input
```yaml
classification_examples:
- example_entity: CHEBI:144052
  expected_member: true
  name: cholestan-3-ol
  smiles_string: CC(C)CCC[C@@H](C)C1CCC2C3CCC4CC(O)CC[C@]4(C)C3CC[C@@]21C
- example_entity: CHEBI:86131
  expected_member: true
  name: 5alpha-cholesta-8,14-dien-3beta-ol
  smiles_string: '[H][C@@]12CCC3=C(CC[C@@]4(C)C3=CC[C@]4([H])[C@H](C)CCCC(C)C)[C@@]1(C)CC[C@H](O)C2'
- example_entity: CHEBI:206271
  expected_member: false
  name: Latumcidin
  smiles_string: C/C=C1C=CC2=NCCC3OC213
- example_entity: CHEBI:91957
  expected_member: false
  name: LSM-1903
  smiles_string: CN1C2CC3C[C@H]1C(O3)C2O
- example_entity: CHEBI:228303
  expected_member: true
  known_definition_disagreement: true
  name: YXG-158
  smiles_string: Cc1cn(C2=CCC3C4CC=C5C[C@@H](NC(=O)c6ccc(F)cc6)CC[C@]5(C)C4CC[C@]23C)cn1
- example_entity: CHEBI:202929
  expected_member: false
  known_definition_disagreement: true
  name: Mer-NF8054A
  smiles_string: CC(C)C(C)C(O)C1CC23CCC4(O)C(=C2CCC3C1C)C=CC1(O)CC(O)CCC14C
  upstream_finding: chemrof.finding:m3uq3vcy3p
description: A 3-hydroxy steroid with a cholestane-like C27 to C30 skeleton (oxysterols
  and sterol acids included).
differentiae:
- max_value: 30
  min_value: 27
  on_property: chemrof:carbon_atom_count
genus: CHEBI:36834
id: CHEBI:15889
name: sterol

```
## Isotope-protium
### Input
```yaml
atomic_number: 1
has_element: H
id: CHEBI:29236
isotope_of: CHEBI:49637
name: protium atom
neutron_number: 0
symbol: H
type: chemrof:Isotope

```
## Macromolecule-polyethylene
### Input
```yaml
empirical_formula: CH2
has_submolecules:
- ethylene
id: CHEBI:60034
is_organic: true
name: polyethylene polymer
type: chemrof:Macromolecule

```
## GroupingByGenusAndPropertyValue-linear_fatty_acyl_coa
### Input
```yaml
classification_examples:
- example_entity: CHEBI:15525
  expected_member: true
  name: palmitoyl-CoA
  smiles_string: CCCCCCCCCCCCCCCC(=O)SCCNC(=O)CCNC(=O)[C@H](O)C(C)(C)COP(=O)(O)OP(=O)(O)OC[C@H]1O[C@@H](n2cnc3c(N)ncnc32)[C@H](O)[C@@H]1OP(=O)(O)O
- example_entity: CHEBI:15534
  expected_member: true
  name: oleoyl-CoA
  smiles_string: CCCCCCCC/C=CCCCCCCCC(=O)SCCNC(=O)CCNC(=O)[C@H](O)C(C)(C)COP(=O)(O)OP(=O)(O)OC[C@H]1O[C@@H](n2cnc3c(N)ncnc32)[C@H](O)[C@@H]1OP(=O)(O)O
- example_entity: CHEBI:15479
  expected_member: false
  name: isobutyryl-CoA
  smiles_string: CC(C)C(=O)SCCNC(=O)CCNC(=O)[C@H](O)C(C)(C)COP(=O)(O)OP(=O)(O)OC[C@H]1O[C@@H](n2cnc3c(N)ncnc32)[C@H](O)[C@@H]1OP(=O)(O)O
- example_entity: CHEBI:15756
  expected_member: false
  name: hexadecanoic acid
  smiles_string: CCCCCCCCCCCCCCCC(=O)O
description: A fatty acyl-CoA whose fatty acyl chain is unbranched. The canonical
  substrate of mitochondrial fatty acid beta-oxidation.
genus: CHEBI:37554
id: chemrof:LinearFattyAcylCoA
name: linear fatty acyl-CoA
on_property: chemrof:is_branched
subtype_of:
- CHEBI:37554
value: 'false'
value_datatype: xsd:boolean

```
## GroupingByGenusAndRangeRestriction-aromatic_compound
### Input
```yaml
classification_examples:
- example_entity: CHEBI:193947
  expected_member: true
  name: 4,5-Dimethylthiazole
  smiles_string: Cc1ncsc1C
- example_entity: CHEBI:27986
  expected_member: true
  name: nitrosobenzene
  smiles_string: O=Nc1ccccc1
- example_entity: CHEBI:167060
  expected_member: false
  name: Methanethial
  smiles_string: C=S
- example_entity: CHEBI:167061
  expected_member: false
  name: Methanetriol
  smiles_string: OC(O)O
- example_entity: CHEBI:62462
  expected_member: true
  known_definition_disagreement: true
  name: isoguanine
  smiles_string: Nc1nc(=O)nc2ncnc12
- example_entity: CHEBI:34871
  expected_member: false
  known_definition_disagreement: true
  name: N-hydroxynaphthalen-1-amine
  smiles_string: ONc1cccc2ccccc12
  upstream_finding: chemrof.finding:foy23pqogm
description: An organic compound with at least one aromatic ring.
genus: CHEBI:50860
id: CHEBI:33655
min_value: 1
name: aromatic compound
on_property: chemrof:aromatic_ring_count

```
## SmallMolecule-glucose
### Input
```yaml
has_atoms:
- C
- C
- C
- C
- C
- C
- H
- H
- H
- H
- H
- H
- H
- H
- H
- H
- H
- H
- O
- O
- O
- O
- O
- O
id: CHEBI:17234
is_organic: true
name: glucose
type: chemrof:SmallMolecule

```
## GroupingByGenusAndRangeRestriction-unsaturated_fatty_acid
### Input
```yaml
classification_examples:
- example_entity: CHEBI:35897
  expected_member: true
  name: but-3-enoic acid
  smiles_string: C=CCC(=O)O
- example_entity: CHEBI:35936
  expected_member: true
  name: pent-4-enoic acid
  smiles_string: C=CCCC(=O)O
- example_entity: CHEBI:30768
  expected_member: false
  name: propionic acid
  smiles_string: CCC(=O)O
- example_entity: CHEBI:16586
  expected_member: false
  name: 6-aminohexanoic acid
  smiles_string: NCCCCCC(=O)O
- example_entity: CHEBI:33199
  expected_member: true
  known_definition_disagreement: true
  name: propynoic acid
  smiles_string: C#CC(=O)O
- example_entity: CHEBI:137232
  expected_member: false
  known_definition_disagreement: true
  name: 4-hydroxycrotonic acid
  smiles_string: O=C(O)C=CCO
  upstream_finding: chemrof.finding:q5nzrc4atg
description: A fatty acid whose chain has at least one C=C double bond.
genus: CHEBI:35366
id: CHEBI:27208
min_value: 1
name: unsaturated fatty acid
on_property: chemrof:carbon_carbon_double_bond_number

```
## GroupingByIntersection-purine_ribonucleoside
### Input
```yaml
classification_examples:
- example_entity: CHEBI:18255
  expected_member: true
  name: nebularine
  smiles_string: OC[C@H]1O[C@@H](n2cnc3cncnc32)[C@H](O)[C@@H]1O
- example_entity: CHEBI:12060
  expected_member: true
  name: 5'-deoxy-5'-fluoroadenosine
  smiles_string: Nc1ncnc2c1ncn2[C@@H]1O[C@H](CF)[C@@H](O)[C@H]1O
- example_entity: CHEBI:110174
  expected_member: false
  name: '[5-(6-aminopurin-9-yl)-2-oxolanyl]methanol'
  smiles_string: Nc1ncnc2c1ncn2C1CCC(CO)O1
- example_entity: CHEBI:91901
  expected_member: false
  name: 5-(6-amino-2-chloro-9-purinyl)-4-fluoro-2-(hydroxymethyl)-3-oxolanol
  smiles_string: Nc1nc(Cl)nc2c1ncn2C1OC(CO)C(O)C1F
- example_entity: CHEBI:91207
  expected_member: true
  known_definition_disagreement: true
  name: 2',3'-dideoxyadenosine
  smiles_string: Nc1ncnc2c1ncn2[C@H]1CC[C@@H](CO)O1
- example_entity: CHEBI:93913
  expected_member: false
  known_definition_disagreement: true
  name: 2-(6-aminopurin-9-yl)-5-(hydroxymethyl)oxolane-3,4-diol
  smiles_string: Nc1ncnc2c1ncn2C1OC(CO)C(O)C1O
  upstream_finding: chemrof.finding:v2mhcunmf6
description: A purine nucleoside that is a ribonucleoside.
id: CHEBI:26399
intersection_of_classes:
- CHEBI:26394
- CHEBI:18254
name: purine ribonucleoside

```
## GroupingByGenusAndGroupCount-tricarboxylic_acid
### Input
```yaml
classification_examples:
- example_entity: CHEBI:45969
  expected_member: true
  name: tricarballylic acid
  smiles_string: O=C(O)CC(CC(=O)O)C(=O)O
- example_entity: CHEBI:17040
  expected_member: true
  name: (carboxymethoxy)succinic acid
  smiles_string: O=C(O)COC(CC(=O)O)C(=O)O
- example_entity: CHEBI:15620
  expected_member: false
  name: N-ethylglycine
  smiles_string: CCNCC(=O)O
- example_entity: CHEBI:139369
  expected_member: false
  name: ethylphosphonic acid
  smiles_string: CCP(=O)(O)O
- example_entity: CHEBI:757128
  expected_member: false
  known_definition_disagreement: true
  name: citrulline malate
  smiles_string: NC(=O)NCCC[C@H](N)C(=O)O.O=C(O)CC(O)C(=O)O
  upstream_finding: chemrof.finding:qid74liqsi
counted_group: CHEBI:46883
description: A carboxylic acid with exactly three carboxy groups.
genus: CHEBI:33575
id: CHEBI:27093
max_value: 3
min_value: 3
name: tricarboxylic acid

```
## GroupingBySmarts-ribonucleoside_5_triphosphate
### Input
```yaml
classification_examples:
- example_entity: CHEBI:15422
  expected_member: true
  name: ATP
  smiles_string: Nc1ncnc2c1ncn2[C@@H]1O[C@H](COP(=O)(O)OP(=O)(O)OP(=O)(O)O)[C@@H](O)[C@H]1O
- example_entity: CHEBI:17677
  expected_member: true
  name: CTP
  smiles_string: Nc1ccn([C@@H]2O[C@H](COP(=O)(O)OP(=O)(O)OP(=O)(O)O)[C@@H](O)[C@H]2O)c(=O)n1
- example_entity: CHEBI:175195
  expected_member: false
  name: Adenosine 2',3'-cyclic phosphate
  smiles_string: Nc1ncnc2c1ncn2C1OC(CO)C2OP(=O)(O)OC21
- example_entity: CHEBI:181564
  expected_member: false
  name: 4-Amino-1-[2-hydroxy-6-(hydroxymethyl)-2-oxidotetrahydrofuro[3,4-d][1,3,2]dioxaphosphol-4-yl]pyrimidin-2(1H)-one
  smiles_string: Nc1ccn(C2OC(CO)C3OP(=O)(O)OC32)c(=O)n1
- example_entity: CHEBI:52316
  expected_member: true
  known_definition_disagreement: true
  name: cordycepin triphosphate
  smiles_string: Nc1ncnc2c1ncn2[C@@H]1O[C@H](COP(=O)(O)OP(=O)(O)OP(=O)(O)O)C[C@H]1O
- example_entity: CHEBI:140314
  expected_member: false
  known_definition_disagreement: true
  name: 5'-triphosphoadenylyl-(2'->5')-adenosine
  smiles_string: Nc1ncnc2c1ncn2[C@@H]1O[C@H](COP(=O)(O)O[C@@H]2[C@H](O)[C@@H](COP(=O)(O)OP(=O)(O)OP(=O)(O)O)O[C@H]2n2cnc3c(N)ncnc32)[C@@H](O)[C@H]1O
  upstream_finding: chemrof.finding:4f3oztgigc
description: A ribonucleotide carrying a triphosphate (free acid form) on the 5' oxygen.
genus: CHEBI:36976
id: CHEBI:37076
name: ribonucleoside 5'-triphosphate
smarts_string: '[n,N;R][CH1]1O[CH1](COP(=O)([OX2H1])OP(=O)([OX2H1])OP(=O)([OX2H1])[OX2H1])[CH1][CH1]1[OX2]'

```
## GroupingByGenusAndGroupCount-triol
### Input
```yaml
classification_examples:
- example_entity: CHEBI:17754
  expected_member: true
  name: glycerol
  smiles_string: OCC(O)CO
- example_entity: CHEBI:88063
  expected_member: true
  name: 1,2,4-butanetriol
  smiles_string: OCCC(O)CO
- example_entity: CHEBI:48397
  expected_member: false
  name: methanediol
  smiles_string: OCO
- example_entity: CHEBI:17497
  expected_member: false
  name: glycolic acid
  smiles_string: O=C(O)CO
- example_entity: CHEBI:193965
  expected_member: true
  known_definition_disagreement: true
  name: benzene-1,2,3,4-tetrol
  smiles_string: Oc1ccc(O)c(O)c1O
- example_entity: CHEBI:171754
  expected_member: false
  known_definition_disagreement: true
  name: 2,6-Dimethyl-7-octene-2,3,6-triol
  smiles_string: C=CC(C)(O)CCC(O)C(C)(C)O
counted_group: CHEBI:43176
description: A compound with exactly three hydroxy groups.
genus: CHEBI:33822
id: CHEBI:27136
max_value: 3
min_value: 3
name: triol

```
## Monosaccharide-N_acetyl_D_glucosamine
### Input
```yaml
IUPAC_name: 2-acetamido-2-deoxy-D-glucopyranose
anomeric_configuration: unknown
dl_configuration: D
empirical_formula: C8H15NO6
id: CHEBI:506227
inchi_chemical_sublayer: C8H15NO6
inchi_key_string: OVRNDRQMDRJTHS-RTRLPJTCSA-N
inchi_string: InChI=1S/C8H15NO6/c1-3(11)9-5-7(13)6(12)4(2-10)15-8(5)14/h4-8,10,12-14H,2H2,1H3,(H,9,11)/t4-,5-,6-,7-,8?/m1/s1
is_organic: true
molecular_formula: C8H15NO6
molecular_mass: 221.209
name: N-acetyl-D-glucosamine
ring_form: pyranose
smiles_string: CC(=O)N[C@H]1C(O)O[C@H](CO)[C@@H](O)[C@@H]1O
type: chemrof:Monosaccharide

```
## Collection-methionine_cycle_excerpt
### Input
```yaml
entities:
- id: INCHIKEY:FFEARJCKVFRZRR-BYPYZUCNSA-N
  inchi_key_string: FFEARJCKVFRZRR-BYPYZUCNSA-N
  name: methionine
  type: chemrof:SmallMolecule
- id: INCHIKEY:ZKHQWZAMYRWXGA-KQYNXXCUSA-J
  inchi_key_string: ZKHQWZAMYRWXGA-KQYNXXCUSA-J
  name: adenosine triphosphate
  type: chemrof:SmallMolecule
- id: INCHIKEY:MEFKEPWMEQBLKI-AIRLBKTGSA-O
  inchi_key_string: MEFKEPWMEQBLKI-AIRLBKTGSA-O
  name: S-adenosyl-L-methionine
  type: chemrof:SmallMolecule
- direction: l->r
  has_competitive_inhibition:
  - effector: INCHIKEY:MEFKEPWMEQBLKI-AIRLBKTGSA-O
    regulated_enzyme: MAT1
  id: RHEA:21080
  left_participants:
  - participant: INCHIKEY:FFEARJCKVFRZRR-BYPYZUCNSA-N
    stoichiometry: 1.0
  - participant: INCHIKEY:ZKHQWZAMYRWXGA-KQYNXXCUSA-J
    stoichiometry: 1.0
  name: methionine adenosyltransferase reaction
  reaction_mechanism: irreversible_michaelis_menten
  right_participants:
  - participant: INCHIKEY:MEFKEPWMEQBLKI-AIRLBKTGSA-O
    stoichiometry: 1.0
  type: chemrof:Reaction

```
## GroupingBySmarts-3_oxo_steroid
### Input
```yaml
classification_examples:
- example_entity: CHEBI:231594
  expected_member: true
  name: 17-ethynyl-17-hydroxy-18a-homoestr-4-en-3-one
  smiles_string: C#CC1(O)CCC2C3CCC4=CC(=O)CCC4C3CCC21CC
- example_entity: CHEBI:233713
  expected_member: true
  name: 5alpha,20alpha-tetrahydroprogesterone
  smiles_string: CC(O)C1CCC2C3CCC4CC(=O)CCC4(C)C3CCC12C
- example_entity: CHEBI:137337
  expected_member: false
  name: sterone-ring
  smiles_string: C1CCC2C(C1)CCC1C3CCCC3CCC21
- example_entity: CHEBI:95191
  expected_member: false
  name: 13-methyl-6,7,8,9,11,12,14,15,16,17-decahydrocyclopenta[a]phenanthrene-3,17-diol
  smiles_string: CC12CCC3c4ccc(O)cc4CCC3C1CCC2O
- example_entity: CHEBI:18084
  expected_member: true
  known_definition_disagreement: true
  name: testololactone
  smiles_string: '[H][C@@]12CCC3=CC(=O)CC[C@]3(C)[C@@]1([H])CC[C@]1(C)OC(=O)CC[C@@]21[H]'
- example_entity: CHEBI:125362
  expected_member: false
  known_definition_disagreement: true
  name: 17-hydroxy-10,13,17-trimethyl-2,6,7,8,9,11,12,14,15,16-decahydro-1H-cyclopenta[a]phenanthren-3-one
  smiles_string: CC12CCC(=O)C=C1CCC1C2CCC2(C)C1CCC2(C)O
  upstream_finding: chemrof.finding:lakdsiuhcr
description: A steroid with an oxo group at position 3.
genus: CHEBI:35341
id: CHEBI:47788
name: 3-oxo steroid
smarts_string: '[OX1]=[#6]1~[#6]~[#6]~[#6]2~[#6](~[#6]~1)~[#6]~[#6]~[#6]1~[#6]~2~[#6]~[#6]~[#6]2~[#6]~[#6]~[#6]~[#6]~1~2'

```
## Molecule-dioxygen
### Input
```yaml
empirical_formula: O
has_atom_occurrences:
- name: dioxygen-o1
  occurrence_of: O
- name: dioxygen-o2
  occurrence_of: O
has_atoms:
- O
- O
has_bonds:
- bond_order: 2
  bond_type: covalent
  object: dioxygen-o2
  subject: dioxygen-o1
id: CHEBI:15379
is_organic: false
molecular_formula: O2
name: dioxygen
smiles_string: O=O
type: chemrof:Molecule

```
## AtomCation-helium2
### Input
```yaml
atomic_number: 2
elemental_charge: 2
id: CHEBI:33316
name: helium(2+)
symbol: He
type: chemrof:AtomCation

```
## GroupingByIntersection-aldose
### Input
```yaml
classification_examples:
- example_entity: CHEBI:5445
  expected_member: true
  name: glyceraldehyde
  smiles_string: '[H]C(=O)C(O)CO'
- example_entity: CHEBI:17378
  expected_member: true
  name: D-glyceraldehyde
  smiles_string: '[H]C(=O)[C@H](O)CO'
- example_entity: CHEBI:16016
  expected_member: false
  name: dihydroxyacetone
  smiles_string: O=C(CO)CO
- example_entity: CHEBI:197142
  expected_member: false
  name: b-Mercaptolactic acid
  smiles_string: O=C(O)C(O)CS
- example_entity: CHEBI:32485
  expected_member: true
  known_definition_disagreement: true
  name: L-rhodinose
  smiles_string: C[C@H](O)[C@@H](O)CCC=O
- example_entity: CHEBI:111514
  expected_member: false
  known_definition_disagreement: true
  name: pentofuranose
  smiles_string: OCC1OC(O)C(O)C1O
  upstream_finding: chemrof.finding:muzxszwky7
description: A monosaccharide that is a polyhydroxy aldehyde or its cyclic hemiacetal.
id: CHEBI:15693
intersection_of_classes:
- CHEBI:35381
- chemrof:AldoseUnit
name: aldose

```
## GroupingByGenusAndGroupCount-triglyceride
### Input
```yaml
classification_examples:
- example_entity: CHEBI:172473
  expected_member: true
  name: Glycerol 1-propanoate diacetate
  smiles_string: CCC(=O)OCC(COC(C)=O)OC(C)=O
- example_entity: CHEBI:77386
  expected_member: true
  name: tricaproin
  smiles_string: CCCCCC(=O)OCC(COC(=O)CCCCC)OC(=O)CCCCC
- example_entity: CHEBI:760836
  expected_member: false
  name: 2-acetylglycerol
  smiles_string: CC(=O)OC(CO)CO
- example_entity: CHEBI:173631
  expected_member: false
  name: Glycerol 1-propanoate
  smiles_string: CCC(=O)OCC(O)CO
counted_group: chemrof:CarboxylicEsterGroup
description: A glyceride with exactly three acyl esters.
genus: CHEBI:47778
id: CHEBI:17855
max_value: 3
min_value: 3
name: triglyceride

```
## GroupingBySmarts-purine_nucleoside
### Input
```yaml
classification_examples:
- example_entity: CHEBI:110174
  expected_member: true
  name: '[5-(6-aminopurin-9-yl)-2-oxolanyl]methanol'
  smiles_string: Nc1ncnc2c1ncn2C1CCC(CO)O1
- example_entity: CHEBI:93913
  expected_member: true
  name: 2-(6-aminopurin-9-yl)-5-(hydroxymethyl)oxolane-3,4-diol
  smiles_string: Nc1ncnc2c1ncn2C1OC(CO)C(O)C1O
- example_entity: CHEBI:181069
  expected_member: false
  name: 4-Amino-1-[5-(hydroxymethyl)oxolan-2-yl]pyrimidin-2-one
  smiles_string: Nc1ccn(C2CCC(CO)O2)c(=O)n1
- example_entity: CHEBI:186744
  expected_member: false
  name: Endalin
  smiles_string: Nc1nc(=O)n(C2CCC(CO)O2)cc1F
- example_entity: CHEBI:110169
  expected_member: true
  known_definition_disagreement: true
  name: 2-[2-chloro-6-(cyclopentylamino)-9-purinyl]-5-(hydroxymethyl)-3-methyloxolane-3,4-diol
  smiles_string: CC1(O)C(O)C(CO)OC1n1cnc2c(NC3CCCC3)nc(Cl)nc21
- example_entity: CHEBI:93820
  expected_member: false
  known_definition_disagreement: true
  name: 5-(6-aminopurin-9-yl)-2-methyl-3-oxolanol
  smiles_string: CC1OC(n2cnc3c(N)ncnc32)CC1O
  upstream_finding: chemrof.finding:k4xz4mv5qu
description: A nucleoside whose base is a purine attached at N9.
genus: CHEBI:33838
id: CHEBI:26394
name: purine nucleoside
smarts_string: '[CH1]1([#7;R1]2~[#6]~[#7]~[#6]3~[#6]~2~[#7]~[#6]~[#7]~[#6]~3)O[CH1][CH1,CH2][CH1,CH2]1'

```
## AtomCation-copper1
### Input
```yaml
IUPAC_name: cuprous ion
elemental_charge: 1
has_element: Cu
id: CHEBI:49552
inchi_chemical_sublayer: Cu
inchi_string: InChI=1S/Cu/q+1
name: copper(1+)
type: chemrof:AtomCation

```
## GroupingBySmarts-heme_o
### Input
```yaml
classification_examples:
- example_entity: CHEBI:36301
  expected_member: true
  name: ferroheme o
  smiles_string: C=CC1=C(C)C2=Cc3c([C@@H](O)CC/C=C(\C)CC/C=C(\C)CCC=C(C)C)c(C)c4[n]3[Fe]35[N]2=C1C=c1c(C)c(CCC(=O)O)c([n]13)=CC1=[N]5C(=C4)C(C)=C1CCC(=O)O
- example_entity: CHEBI:36163
  expected_member: false
  name: ferroheme a
  smiles_string: '[H]C(=O)C1=C(CCC(=O)O)C2=[N]3C1=Cc1c(C)c([C@@H](O)CC/C=C(\C)CC/C=C(\C)CCC=C(C)C)c4[n]1[Fe]31[N]3=C(C=c5c(C)c(CCC(=O)O)c([n]51)=C2)C(C=C)=C(C)C3=C4'
- example_entity: CHEBI:17627
  expected_member: false
  name: ferroheme b
  smiles_string: C=CC1=C(C)C2=Cc3c(C=C)c(C)c4[n]3[Fe-2]35[n]6c(c(C)c(CCC(=O)O)c6=CC6=[N+]3C(=C4)C(C)=C6CCC(=O)O)=CC1=[N+]25
description: A heme that is heme a with a methyl group in place of the 17-formyl group;
  the biosynthetic precursor of heme a and the heme of cytochrome bo3 ubiquinol oxidase.
  The SMARTS pins every heavy atom of the iron-porphyrin skeleton and its substituents
  by element and heavy-atom degree, so no extra or missing substituents are allowed.
  Ring, Fe-N and C-O bonds are '~', so Kekule or aromatic, dative or charge-separated,
  and acid or carboxylate drawings all match. Acyclic C-C bonds keep their order.
  Iron is left unconstrained, so axial ligands are allowed and the grouping spans
  both oxidation states. Stereochemistry is not constrained.
genus: CHEBI:30413
id: CHEBI:24480
name: heme o
smarts_string: '[#6D1]-[#6D3](-[#6D1])=[#6D2]-[#6D2]-[#6D2]-[#6D3](-[#6D1])=[#6D2]-[#6D2]-[#6D2]-[#6D3](-[#6D1])=[#6D2]-[#6D2]-[#6D2]-[#6D3](~[#8D1])-[#6D3]1~[#6D3](-[#6D1])~[#6D3]2~[#6D2]~[#6D3]3~[#6D3](-[#6D1])~[#6D3](-[#6D2]-[#6D2]-[#6D3](~[#8D1])~[#8D1])~[#6D3]4~[#6D2]~[#6D3]5~[#6D3](-[#6D2]-[#6D2]-[#6D3](~[#8D1])~[#8D1])~[#6D3](-[#6D1])~[#6D3]6~[#6D2]~[#6D3]7~[#6D3](-[#6D2]=[#6D1])~[#6D3](-[#6D1])~[#6D3]8~[#6D2]~[#6D3]~1~[#7D3]~2~[Fe](~[#7D3]~3~4)(~[#7D3]~8~7)~[#7D3]~6~5'
subtype_of:
- CHEBI:30413

```
## GroupingBySmarts-organosulfonic_acid
### Input
```yaml
classification_examples:
- example_entity: CHEBI:27376
  expected_member: true
  name: methanesulfonic acid
  smiles_string: CS(=O)(=O)O
- example_entity: CHEBI:134912
  expected_member: true
  name: methiodal
  smiles_string: O=S(=O)(O)CI
- example_entity: CHEBI:173322
  expected_member: false
  name: 1-Pentanethiol
  smiles_string: CCCCCS
- example_entity: CHEBI:176608
  expected_member: false
  name: potassium-39(1+)
  smiles_string: '[39K+]'
- example_entity: CHEBI:760651
  expected_member: true
  known_definition_disagreement: true
  name: 2-hydroxyethyl-coenzyme M
  smiles_string: O=S(=O)([O-])CCSCCO
- example_entity: CHEBI:747750
  expected_member: false
  known_definition_disagreement: true
  name: (E)-4-((5-amino-2-hydroxyphenyl)diazenyl)benzenesulfonic acid
  smiles_string: Nc1ccc(O)c(/N=N/c2ccc(S(=O)(=O)O)cc2)c1
  upstream_finding: chemrof.finding:y47po4jihg
description: A compound with a -S(=O)(=O)OH group attached to carbon.
genus: CHEBI:50860
id: CHEBI:33551
name: organosulfonic acid
smarts_string: '[#6][SX4](=O)(=O)[OX2H1]'

```
## GroupingByGenusAndGroupCount-monoacylglycerol
### Input
```yaml
classification_examples:
- example_entity: CHEBI:760836
  expected_member: true
  name: 2-acetylglycerol
  smiles_string: CC(=O)OC(CO)CO
- example_entity: CHEBI:173631
  expected_member: true
  name: Glycerol 1-propanoate
  smiles_string: CCC(=O)OCC(O)CO
- example_entity: CHEBI:177077
  expected_member: false
  name: 1,2-dihexanoylglycerol
  smiles_string: CCCCCC(=O)OCC(CO)OC(=O)CCCCC
- example_entity: CHEBI:172681
  expected_member: false
  name: 2,3-Diacetoxypropyl stearate
  smiles_string: CCCCCCCCCCCCCCCCCC(=O)OCC(COC(C)=O)OC(C)=O
- example_entity: CHEBI:207751
  expected_member: true
  known_definition_disagreement: true
  name: Cladosporester C
  smiles_string: COC(=O)CCCCCC/C=C/C(=O)OC[C@@H](O)CO
- example_entity: CHEBI:183502
  expected_member: false
  known_definition_disagreement: true
  name: 4-[2-hydroxy-3-[(Z)-octadec-9-enoyl]oxypropoxy]-2-(trimethylazaniumyl)butanoate
  smiles_string: CCCCCCCC/C=CCCCCCCCC(=O)OCC(O)COCCC(C(=O)[O-])[N+](C)(C)C
  upstream_finding: chemrof.finding:lnc3e2h2ee
counted_group: chemrof:CarboxylicEsterGroup
description: A glyceride with exactly one acyl ester.
genus: CHEBI:47778
id: CHEBI:17408
max_value: 1
min_value: 1
name: monoacylglycerol

```
## GroupingByUnion-aldose_or_ketose
### Input
```yaml
classification_examples:
- example_entity: CHEBI:15903
  expected_member: true
  name: beta-D-glucose
  smiles_string: OC[C@H]1O[C@@H](O)[C@H](O)[C@@H](O)[C@@H]1O
- example_entity: CHEBI:48095
  expected_member: true
  name: keto-D-fructose
  smiles_string: O=C(CO)[C@@H](O)[C@H](O)[C@H](O)CO
- example_entity: CHEBI:17754
  expected_member: false
  name: glycerol
  smiles_string: OCC(O)CO
description: A compound containing an aldose or ketose unit. Helper genus.
id: chemrof:AldoseOrKetose
name: aldose or ketose unit
union_of_classes:
- chemrof:AldoseUnit
- chemrof:KetoseUnit

```
## MolecularComponentGroupingClass-hydroxy_group
### Input
```yaml
description: An -OH group on a carbon atom that is not an acyl carbon (so the OH of
  a carboxy group is not counted).
id: CHEBI:43176
name: hydroxy group
smarts_string: '[OX2H1][#6;!$([#6]=[O,S,N])]'

```
## GroupingByGenusAndGroupCount-lysophosphatidylcholine
### Input
```yaml
classification_examples:
- example_entity: CHEBI:176829
  expected_member: true
  name: LPC 8:0
  smiles_string: CCCCCCCC(=O)OCC(O)COP(=O)([O-])OCC[N+](C)(C)C
- example_entity: CHEBI:179167
  expected_member: true
  name: PC(3:0/0:0)
  smiles_string: CCC(=O)OC[C@@H](O)COP(=O)([O-])OCC[N+](C)(C)C
- example_entity: CHEBI:78512
  expected_member: false
  name: 1-decanoyl-sn-glycero-3-phosphate
  smiles_string: CCCCCCCCCC(=O)OC[C@@H](O)COP(=O)(O)O
- example_entity: CHEBI:131508
  expected_member: false
  name: 1,2-dihexanoyl-sn-glycero-3-phosphate
  smiles_string: CCCCCC(=O)OC[C@H](COP(=O)(O)O)OC(=O)CCCCC
- example_entity: CHEBI:177006
  expected_member: true
  known_definition_disagreement: true
  name: PC(18:0/20:5(9Z,11Z,13Z,15Z,17Z))
  smiles_string: CC/C=CC=C/C=CC=C/C=CCCCCCCCC(=O)O[C@H](COC(=O)CCCCCCCCCCCCCCCCC)COP(=O)([O-])OCC[N+](C)(C)C
- example_entity: CHEBI:183982
  expected_member: false
  known_definition_disagreement: true
  name: 1-o-hexadecyl-2-o-butanoyl-sn-glyceryl-3-phosphocholine
  smiles_string: CCCCCCCCCCCCCCCCOCC(COP(=O)([O-])OCC[N+](C)(C)C)OC(=O)CCC
  upstream_finding: chemrof.finding:r67tw4wsbl
counted_group: chemrof:CarboxylicEsterGroup
description: A glycerophosphocholine with exactly one acyl ester.
genus: chemrof:GlycerophosphocholineLipid
id: CHEBI:60479
max_value: 1
min_value: 1
name: lysophosphatidylcholine

```
## GroupingBySmarts-phosphatidylcholine
### Input
```yaml
classification_examples:
- example_entity: CHEBI:179505
  expected_member: true
  name: PC(2:0/2:0)
  smiles_string: CC(=O)OC[C@H](COP(=O)([O-])OCC[N+](C)(C)C)OC(C)=O
- example_entity: CHEBI:191257
  expected_member: true
  name: PC(3:0/3:0)
  smiles_string: CCC(=O)OC[C@H](COP(=O)([O-])OCC[N+](C)(C)C)OC(=O)CC
- example_entity: CHEBI:177016
  expected_member: false
  name: O-Arachidonoyl Glycidol
  smiles_string: CCCCCC=CCC=CCC=CCC=CCCCC(=O)OCC1CO1
- example_entity: CHEBI:170119
  expected_member: false
  name: CPA(18:1(11Z)/0:0)
  smiles_string: CCCCCC/C=CCCCCCCCCCC(=O)OCC1COP(=O)(O)O1
- example_entity: CHEBI:34084
  expected_member: true
  known_definition_disagreement: true
  name: 1-hexadecanoyl-2-[(Z)-octadec-9-enoyl]-sn-glycerol 3-(2-trimethylaminoethylphosphonate)
  smiles_string: CCCCCCCC/C=CCCCCCCCC(=O)OC(COC(=O)CCCCCCCCCCCCCCC)COP(=O)(O)CC[N+](C)(C)C
description: A 1,2-diacylglycerol 3-phosphocholine.
genus: CHEBI:37739
id: CHEBI:64482
name: phosphatidylcholine
smarts_string: C[N+](C)(C)CCOP(~O)(~O)OC[CH1](O[CX3](=O)[#6])CO[CX3](=O)[#6]

```
## ChemicalElement-berkelium
### Input
```yaml
atomic_number: 97
id: CHEBI:33391
inchi_string: InChI=1S/Bk
name: berkelium
smiles_string: '[Bk]'
symbol: Bk

```
## GroupingBySmarts-acyl_coa
### Input
```yaml
classification_examples:
- example_entity: CHEBI:185551
  expected_member: true
  name: 4-({[({[5-(6-amino-9H-purin-9-yl)-4-hydroxy-3-(phosphonooxy)oxolan-2-yl]methoxy}(hydroxy)phosphoryl)oxy](hydroxy)phosphoryl}oxy)-2-hydroxy-N-[2-({2-[(3-hydroxytetradec-8-enoyl)sulfanyl]ethyl}-C-hydroxycarbonimidoyl)ethyl]-3,3-dimethylbutanimidic
    acid
  smiles_string: CCCCCC=CCCCCC(O)CC(=O)SCCNC(=O)CCNC(=O)C(O)C(C)(C)COP(=O)(O)OP(=O)(O)OCC1OC(n2cnc3c(N)ncnc32)C(O)C1OP(=O)(O)O
- example_entity: CHEBI:180733
  expected_member: true
  name: Palmitelaidoyl-CoA
  smiles_string: CCCCCC/C=C/CCCCCCCC(=O)SCCNC(=O)CCNC(=O)C(O)C(C)(C)COP(=O)(O)OP(=O)(O)OCC1OC(n2cnc3c(N)ncnc32)C(O)C1OP(=O)(O)O
- example_entity: CHEBI:760618
  expected_member: false
  name: 1-chloro-2-fluoroethane
  smiles_string: FCCCl
- example_entity: CHEBI:195477
  expected_member: false
  name: 2-aminopropan-1-ol
  smiles_string: CC(N)CO
- example_entity: CHEBI:179298
  expected_member: true
  known_definition_disagreement: true
  name: N-Mononitrosopiperazine
  smiles_string: O=NN1CCNCC1
  upstream_finding: chemrof.finding:sbpa3uskz7
description: A thioester of coenzyme A with a carboxylic acid, in the uncharged (fully
  protonated) form.
genus: CHEBI:50860
id: CHEBI:17984
name: acyl-CoA
smarts_string: '[#6]C(=O)SCCNC(=O)CCNC(=O)C(O)C(C)(C)COP(=O)([OX2H1])OP(=O)([OX2H1])OCC1OC(n2cnc3c(N)ncnc32)C(O)C1OP(=O)([OX2H1])[OX2H1]'

```
## ChemicalSalt-sodium_carbonate
### Input
```yaml
empirical_formula: Na2CO3
id: CHEBI:29377
name: sodium carbonate
type: chemrof:ChemicalSalt

```
## GroupingByGenusAndPropertyValue-acyl_coa_4minus
### Input
```yaml
classification_examples:
- example_entity: CHEBI:57392
  expected_member: true
  name: propionyl-CoA(4-)
  smiles_string: CCC(=O)SCCNC(=O)CCNC(=O)[C@H](O)C(C)(C)COP(=O)([O-])OP(=O)([O-])OC[C@H]1O[C@@H](n2cnc3c(N)ncnc32)[C@H](O)[C@@H]1OP(=O)([O-])[O-]
- example_entity: CHEBI:57367
  expected_member: true
  name: acryloyl-CoA(4-)
  smiles_string: C=CC(=O)SCCNC(=O)CCNC(=O)[C@H](O)C(C)(C)COP(=O)([O-])OP(=O)([O-])OC[C@H]1O[C@@H](n2cnc3c(N)ncnc32)[C@H](O)[C@@H]1OP(=O)([O-])[O-]
- example_entity: CHEBI:57362
  expected_member: false
  name: beta-alanyl-CoA(3-)
  smiles_string: CC(C)(COP(=O)([O-])OP(=O)([O-])OC[C@H]1O[C@@H](n2cnc3c(N)ncnc32)[C@H](O)[C@@H]1OP(=O)([O-])[O-])[C@@H](O)C(=O)NCCC(=O)NCCSC(=O)CC[NH3+]
- example_entity: CHEBI:57352
  expected_member: false
  name: 4-aminobutanoyl-CoA(3-)
  smiles_string: CC(C)(COP(=O)([O-])OP(=O)([O-])OC[C@H]1O[C@@H](n2cnc3c(N)ncnc32)[C@H](O)[C@@H]1OP(=O)([O-])[O-])[C@@H](O)C(=O)NCCC(=O)NCCSC(=O)CCC[NH3+]
- example_entity: CHEBI:87779
  expected_member: true
  known_definition_disagreement: true
  name: (3S)-3-hydroxytetracosanoyl-CoA
  smiles_string: CCCCCCCCCCCCCCCCCCCCC[C@H](O)CC(=O)SCCNC(=O)CCNC(=O)[C@H](O)C(C)(C)COP(=O)(O)OP(=O)(O)OC[C@H]1O[C@@H](n2cnc3c(N)ncnc32)[C@H](O)[C@@H]1OP(=O)(O)O
- example_entity: CHEBI:62500
  expected_member: false
  known_definition_disagreement: true
  name: methacrylyl-CoA(4-)
  smiles_string: C=C(C)C(=O)SCCNC(=O)CCNC(=O)[C@H](O)C(C)(C)COP(=O)([O-])OP(=O)([O-])OC[C@H]1O[C@@H](n2cnc3c(N)ncnc32)[C@H](O)[C@@H]1OP(=O)([O-])[O-]
  upstream_finding: chemrof.finding:jlp2ipc5js
description: An acyl-CoA oxoanion with net charge -4 (phosphate and diphosphate OH
  groups deprotonated); the major species at pH 7.3.
genus: CHEBI:58946
id: CHEBI:58342
name: acyl-CoA(4-)
on_property: chemrof:elemental_charge
value: '-4'
value_datatype: xsd:integer

```
## GroupingBySmarts-primary_amine
### Input
```yaml
classification_examples:
- example_entity: CHEBI:16830
  expected_member: true
  name: methylamine
  smiles_string: CN
- example_entity: CHEBI:15862
  expected_member: true
  name: ethylamine
  smiles_string: CCN
- example_entity: CHEBI:179050
  expected_member: false
  name: Diethyl disulfide
  smiles_string: CCSSCC
- example_entity: CHEBI:137674
  expected_member: false
  name: benzyl thiol
  smiles_string: SCc1ccccc1
- example_entity: CHEBI:8060
  expected_member: true
  known_definition_disagreement: true
  name: Phenelzine
  smiles_string: NNCCc1ccccc1
- example_entity: CHEBI:165858
  expected_member: false
  known_definition_disagreement: true
  name: Ethiin
  smiles_string: CCS(=O)CC(N)C(=O)O
  upstream_finding: chemrof.finding:vtqlap6yhc
description: A compound with an -NH2 group on a carbon that is not an acyl or imidoyl
  carbon.
genus: CHEBI:50860
id: CHEBI:32877
name: primary amine
smarts_string: '[NX3H2][#6;!$([#6]=[O,S,N])]'

```
## GroupingByGenusAndDifferentiae-monosaccharide
### Input
```yaml
classification_examples:
- example_entity: CHEBI:16016
  expected_member: true
  name: dihydroxyacetone
  smiles_string: O=C(CO)CO
- example_entity: CHEBI:23958
  expected_member: true
  name: erythrulose
  smiles_string: O=C(CO)C(O)CO
- example_entity: CHEBI:77700
  expected_member: false
  name: methyl acetate
  smiles_string: COC(C)=O
- example_entity: CHEBI:144044
  expected_member: false
  name: pyrazine-2,5-diol
  smiles_string: Oc1cnc(O)cn1
- example_entity: CHEBI:197142
  expected_member: true
  known_definition_disagreement: true
  name: b-Mercaptolactic acid
  smiles_string: O=C(O)C(O)CS
  upstream_finding: chemrof.finding:ndtgrt7ael
description: 'A single aldose or ketose unit: at most one ring, 3 to 9 carbons, only
  the heteroatoms of one sugar, and no carboxy or carboxylate group (uronic and aldonic
  acids are excluded).'
differentiae:
- max_value: 1
  min_value: 0
  on_property: chemrof:ring_count
- max_value: 9
  min_value: 3
  on_property: chemrof:carbon_atom_count
- max_value: 9
  min_value: 2
  on_property: chemrof:heteroatom_count
- counted_group: CHEBI:46883
  max_value: 0
  min_value: 0
- counted_group: chemrof:CarboxylateGroup
  max_value: 0
  min_value: 0
genus: chemrof:AldoseOrKetose
id: CHEBI:35381
name: monosaccharide

```
## ZwitterionGroupingClass-amino_acid_zwitterion
### Input
```yaml
classification_examples:
- example_entity: CHEBI:57305
  expected_member: true
  name: glycine zwitterion
  smiles_string: '[NH3+]CC(=O)[O-]'
- example_entity: CHEBI:57433
  expected_member: true
  name: sarcosine zwitterion
  smiles_string: C[NH2+]CC(=O)[O-]
- example_entity: CHEBI:45379
  expected_member: false
  name: methylcarbamic acid
  smiles_string: CNC(=O)O
- example_entity: CHEBI:16958
  expected_member: false
  name: beta-alanine
  smiles_string: NCCC(=O)O
- example_entity: CHEBI:64779
  expected_member: true
  known_definition_disagreement: true
  name: 2-amino-Delta(2)-thiazoline-4-carboxylic acid zwitterion
  smiles_string: NC1=[NH+]C(C(=O)[O-])CS1
- example_entity: CHEBI:143076
  expected_member: false
  known_definition_disagreement: true
  name: N(pros)-methyl-L-histidine zwitterion
  smiles_string: Cn1cncc1C[C@H]([NH3+])C(=O)[O-]
  upstream_finding: chemrof.finding:vzzpwsoki3
description: The zwitterionic tautomer of an amino acid.
id: CHEBI:35238
name: amino-acid zwitterion
zwitterion_of: CHEBI:33709

```
## GroupingByGenusAndRangeRestriction-long_chain_fatty_acid
### Input
```yaml
classification_examples:
- example_entity: CHEBI:168416
  expected_member: true
  name: 9-tridecynoic acid
  smiles_string: CCCC#CCCCCCCCC(=O)O
- example_entity: CHEBI:186884
  expected_member: true
  name: 12-tridecenoic acid
  smiles_string: C=CCCCCCCCCCCC(=O)O
- example_entity: CHEBI:33199
  expected_member: false
  name: propynoic acid
  smiles_string: C#CC(=O)O
- example_entity: CHEBI:30830
  expected_member: false
  name: 4-hydroxybutyric acid
  smiles_string: O=C(O)CCCO
- example_entity: CHEBI:177664
  expected_member: true
  known_definition_disagreement: true
  name: 9,10-Dihydrojasmonic acid
  smiles_string: CCCCCC1C(=O)CCC1CC(=O)O
- example_entity: CHEBI:180110
  expected_member: false
  known_definition_disagreement: true
  name: 3-methyl lauric acid
  smiles_string: CCCCCCCCCC(C)CC(=O)O
  upstream_finding: chemrof.finding:oumkbvqjp6
description: A fatty acid with a chain of 13 to 22 carbons.
genus: CHEBI:35366
id: CHEBI:15904
max_value: 22
min_value: 13
name: long-chain fatty acid
on_property: chemrof:carbon_number

```
## GroupingBySmarts-ribonucleoside
### Input
```yaml
classification_examples:
- example_entity: CHEBI:142416
  expected_member: true
  name: 5-aminoimidazole ribonucleoside
  smiles_string: Nc1cncn1[C@@H]1O[C@H](CO)[C@@H](O)[C@H]1O
- example_entity: CHEBI:46938
  expected_member: true
  name: zebularine
  smiles_string: O=c1ncccn1[C@@H]1O[C@H](CO)[C@@H](O)[C@H]1O
- example_entity: CHEBI:110174
  expected_member: false
  name: '[5-(6-aminopurin-9-yl)-2-oxolanyl]methanol'
  smiles_string: Nc1ncnc2c1ncn2C1CCC(CO)O1
- example_entity: CHEBI:181069
  expected_member: false
  name: 4-Amino-1-[5-(hydroxymethyl)oxolan-2-yl]pyrimidin-2-one
  smiles_string: Nc1ccn(C2CCC(CO)O2)c(=O)n1
- example_entity: CHEBI:91207
  expected_member: true
  known_definition_disagreement: true
  name: 2',3'-dideoxyadenosine
  smiles_string: Nc1ncnc2c1ncn2[C@H]1CC[C@@H](CO)O1
- example_entity: CHEBI:230781
  expected_member: false
  known_definition_disagreement: true
  name: 4-Amino-1-[(2R,5R)-5-(aminomethyl)-3,4-dihydroxyoxolan-2-yl]pyrimidin-2-one
  smiles_string: NCC1OC(n2ccc(N)nc2=O)C(O)C1O
  upstream_finding: chemrof.finding:oqmcfeo5lk
description: A nucleoside whose sugar carries a 2'-oxygen (ribose).
genus: CHEBI:33838
id: CHEBI:18254
name: ribonucleoside
smarts_string: '[n,N;R][CH1]1O[CH1][CH1][CH1]1[OX2]'

```
## NeutralMolecule-water
### Input
```yaml
elemental_charge: 0
has_atoms:
- H
- H
- O
id: CHEBI:15377
is_organic: false
name: water
type: chemrof:NeutralMolecule

```
## GroupingByIntersection-aldopentose
### Input
```yaml
classification_examples:
- example_entity: CHEBI:146758
  expected_member: true
  name: D-xylofuranose
  smiles_string: OC[C@H]1OC(O)[C@H](O)[C@H]1O
- example_entity: CHEBI:17535
  expected_member: true
  name: L-arabinopyranose
  smiles_string: OC1OC[C@H](O)[C@H](O)[C@H]1O
- example_entity: CHEBI:5445
  expected_member: false
  name: glyceraldehyde
  smiles_string: '[H]C(=O)C(O)CO'
- example_entity: CHEBI:17378
  expected_member: false
  name: D-glyceraldehyde
  smiles_string: '[H]C(=O)[C@H](O)CO'
- example_entity: CHEBI:28994
  expected_member: true
  known_definition_disagreement: true
  name: beta-D-hamamelose
  smiles_string: OC[C@]1(O)[C@H](O)OC[C@@H](O)[C@H]1O
description: A pentose that is an aldose.
id: CHEBI:33916
intersection_of_classes:
- CHEBI:15693
- CHEBI:25901
name: aldopentose

```
## GroupingBySmarts-phosphatidylethanolamine
### Input
```yaml
classification_examples:
- example_entity: CHEBI:138923
  expected_member: true
  name: 1-heptanoyl-2-hexanoyl-sn-glycero-3-phosphoethanolamine
  smiles_string: CCCCCCC(=O)OC[C@H](COP(=O)(O)OCCN)OC(=O)CCCCC
- example_entity: CHEBI:186312
  expected_member: true
  name: PE(8:0/8:0)
  smiles_string: CCCCCCCC(=O)OC[C@H](COP(=O)(O)OCCN)OC(=O)CCCCCCC
- example_entity: CHEBI:190552
  expected_member: false
  name: LPA 6:0
  smiles_string: CCCCCC(=O)OCC(O)COP(=O)(O)O
- example_entity: CHEBI:64023
  expected_member: false
  name: 1-palmitoylglycerol 3-phosphate
  smiles_string: CCCCCCCCCCCCCCCC(=O)OCC(O)COP(=O)(O)O
- example_entity: CHEBI:60287
  expected_member: true
  known_definition_disagreement: true
  name: 1-oleoyl phosphatidylethanolamine
  smiles_string: CCCCCCCC/C=CCCCCCCCC(=O)OCC(O)COP(=O)(O)OCCN
description: A 1,2-diacylglycerol 3-phosphoethanolamine, including N-methyl and N-acyl
  ethanolamine head groups (not choline).
genus: CHEBI:37739
id: CHEBI:16038
name: phosphatidylethanolamine
smarts_string: '[NX3,NX4H1+,NX4H2+,NX4H3+][CH2][CH2]OP(~O)(~O)OC[CH1](O[CX3](=O)[#6])CO[CX3](=O)[#6]'

```
## GroupingByGenusAndRangeRestriction-c19_steroid
### Input
```yaml
classification_examples:
- example_entity: CHEBI:89268
  expected_member: true
  name: 2-hydroxyestradiol 3-methyl ether
  smiles_string: '[H][C@@]12CCc3cc(OC)c(O)cc3[C@@]1([H])CC[C@]1(C)[C@@H](O)CC[C@@]21[H]'
- example_entity: CHEBI:141179
  expected_member: true
  name: 17beta-hydroxy-5-androsten-3-one
  smiles_string: '[H][C@@]12CC=C3CC(=O)CC[C@]3(C)[C@@]1([H])CC[C@]1(C)[C@@H](O)CC[C@@]21[H]'
- example_entity: CHEBI:95191
  expected_member: false
  name: 13-methyl-6,7,8,9,11,12,14,15,16,17-decahydrocyclopenta[a]phenanthrene-3,17-diol
  smiles_string: CC12CCC3c4ccc(O)cc4CCC3C1CCC2O
- example_entity: CHEBI:9270
  expected_member: false
  name: Steryl sulfate
  smiles_string: O=S(=O)(O)OC1CCC2C(CCC3C4CCCC4CCC23)C1
- example_entity: CHEBI:79710
  expected_member: false
  known_definition_disagreement: true
  name: Androsta-4,9(11)-diene-3,17-dione
  smiles_string: '[H][C@@]12CCC(=O)[C@@]1(C)CC=C1[C@@]3(C)CCC(=O)C=C3CC[C@]12[H]'
  upstream_finding: chemrof.finding:c66747lej3
description: A steroid with 19 carbon atoms.
genus: CHEBI:35341
id: CHEBI:131621
max_value: 19
min_value: 19
name: C19-steroid
on_property: chemrof:carbon_atom_count

```
## GroupingByGenusAndRangeRestriction-pentose
### Input
```yaml
classification_examples:
- example_entity: CHEBI:111514
  expected_member: true
  name: pentofuranose
  smiles_string: OCC1OC(O)C(O)C1O
- example_entity: CHEBI:143528
  expected_member: true
  name: 2,3,4,5-tetrahydroxypentanal
  smiles_string: O=CC(O)C(O)C(O)CO
- example_entity: CHEBI:16016
  expected_member: false
  name: dihydroxyacetone
  smiles_string: O=C(CO)CO
- example_entity: CHEBI:197142
  expected_member: false
  name: b-Mercaptolactic acid
  smiles_string: O=C(O)C(O)CS
- example_entity: CHEBI:230111
  expected_member: true
  known_definition_disagreement: true
  name: (3R,4R,5R)-3-Fluoro-5-(hydroxymethyl)oxolane-2,3,4-triol
  smiles_string: OCC1OC(O)C(O)(F)C1O
- example_entity: CHEBI:16689
  expected_member: false
  known_definition_disagreement: true
  name: D-apiose
  smiles_string: O=C[C@H](O)C(O)(CO)CO
  upstream_finding: chemrof.finding:inp5sgm33g
description: A monosaccharide with five carbon atoms.
genus: CHEBI:35381
id: CHEBI:25901
max_value: 5
min_value: 5
name: pentose
on_property: chemrof:carbon_atom_count

```
## GroupingBySmarts-alpha_amino_acid_ester
### Input
```yaml
classification_examples:
- example_entity: CHEBI:87375
  expected_member: true
  name: methyl glycinate
  smiles_string: COC(=O)CN
- example_entity: CHEBI:173465
  expected_member: true
  name: Hydroxyethyl glycine
  smiles_string: NCC(=O)OCCO
- example_entity: CHEBI:42639
  expected_member: false
  name: gamma-butyrolactone
  smiles_string: O=C1CCCO1
- example_entity: CHEBI:179998
  expected_member: false
  name: Hexyl formate
  smiles_string: CCCCCCOC=O
- example_entity: CHEBI:233605
  expected_member: true
  known_definition_disagreement: true
  name: N-acetylcysteine methyl ester
  smiles_string: COC(=O)C(CS)NC(C)=O
- example_entity: CHEBI:219126
  expected_member: false
  known_definition_disagreement: true
  name: Enniatin O2
  smiles_string: CCC(C)[C@H]1OC(=O)[C@H](C(C)C)N(C)C(=O)[C@@H](C(C)C)OC(=O)[C@H](CC(C)C)N(C)C(O)[C@@H](C(C)C)OC(=O)[C@H](C(C)C)N(C)C1=O
  upstream_finding: chemrof.finding:5ttnfhjsui
description: A carboxylic ester of an alpha-amino acid.
genus: CHEBI:33308
id: CHEBI:46874
name: alpha-amino acid ester
smarts_string: '[NX3;!$(N[#6]=[O,S,N])][CX4][CX3](=O)[OX2][#6]'

```
## GroupingByGenusAndRangeRestriction-monounsaturated_fatty_acyl_coa
### Input
```yaml
classification_examples:
- example_entity: CHEBI:15534
  expected_member: true
  name: oleoyl-CoA
  smiles_string: CCCCCCCC/C=CCCCCCCCC(=O)SCCNC(=O)CCNC(=O)[C@H](O)C(C)(C)COP(=O)(O)OP(=O)(O)OC[C@H]1O[C@@H](n2cnc3c(N)ncnc32)[C@H](O)[C@@H]1OP(=O)(O)O
- example_entity: CHEBI:15530
  expected_member: false
  name: linoleoyl-CoA
  smiles_string: CCCCC/C=CC/C=CCCCCCCCC(=O)SCCNC(=O)CCNC(=O)[C@H](O)C(C)(C)COP(=O)(O)OP(=O)(O)OC[C@H]1O[C@@H](n2cnc3c(N)ncnc32)[C@H](O)[C@@H]1OP(=O)(O)O
- example_entity: CHEBI:15525
  expected_member: false
  name: palmitoyl-CoA
  smiles_string: CCCCCCCCCCCCCCCC(=O)SCCNC(=O)CCNC(=O)[C@H](O)C(C)(C)COP(=O)(O)OP(=O)(O)OC[C@H]1O[C@@H](n2cnc3c(N)ncnc32)[C@H](O)[C@@H]1OP(=O)(O)O
description: An unsaturated fatty acyl-CoA in which the fatty acyl chain contains
  exactly one carbon-carbon double bond (e.g. oleoyl-CoA, 18:1).
genus: CHEBI:37554
id: chemrof:MonounsaturatedFattyAcylCoA
max_value: 1
min_value: 1
name: monounsaturated fatty acyl-CoA
on_property: chemrof:carbon_carbon_double_bond_number
smarts_string: '[CX3;!$(C=O)]=[CX3;!$(C=O)]'
subtype_of:
- CHEBI:51006

```
## GroupingBySmarts-tertiary_alcohol
### Input
```yaml
classification_examples:
- example_entity: CHEBI:131845
  expected_member: true
  name: 2-methylpropane-1,2-diol
  smiles_string: CC(C)(O)CO
- example_entity: CHEBI:132750
  expected_member: true
  name: 2-methylbutan-2-ol
  smiles_string: CCC(C)(C)O
- example_entity: CHEBI:28905
  expected_member: false
  name: prop-2-yn-1-ol
  smiles_string: C#CCO
- example_entity: CHEBI:27444
  expected_member: false
  name: but-3-yn-1-ol
  smiles_string: C#CCCO
- example_entity: CHEBI:156546
  expected_member: true
  known_definition_disagreement: true
  name: terreic acid
  smiles_string: CC1=C(O)C(=O)[C@@H]2O[C@@H]2C1=O
- example_entity: CHEBI:227599
  expected_member: false
  known_definition_disagreement: true
  name: Aspergone K
  smiles_string: C=C/C=CC=C[C@@](O)(CO)CCC
  upstream_finding: chemrof.finding:wgelxfhcjc
description: An alcohol whose hydroxy group is on a carbon bonded to three carbons.
genus: CHEBI:30879
id: CHEBI:26878
name: tertiary alcohol
smarts_string: '[OX2H1][CX4H0]([#6])([#6])[#6]'

```
## GroupingBySmarts-heme_b
### Input
```yaml
classification_examples:
- example_entity: CHEBI:17627
  expected_member: true
  name: ferroheme b
  smiles_string: C=CC1=C(C)C2=Cc3c(C=C)c(C)c4[n]3[Fe-2]35[n]6c(c(C)c(CCC(=O)O)c6=CC6=[N+]3C(=C4)C(C)=C6CCC(=O)O)=CC1=[N+]25
- example_entity: CHEBI:36144
  expected_member: true
  name: ferriheme b
  smiles_string: C=CC1=C(C)C2=Cc3c(C=C)c(C)c4[n]3[Fe+]35[N]2=C1C=c1c(C)c(CCC(=O)O)c([n]13)=CC1=[N]5C(=C4)C(C)=C1CCC(=O)O
- example_entity: CHEBI:36163
  expected_member: false
  name: ferroheme a
  smiles_string: '[H]C(=O)C1=C(CCC(=O)O)C2=[N]3C1=Cc1c(C)c([C@@H](O)CC/C=C(\C)CC/C=C(\C)CCC=C(C)C)c4[n]1[Fe]31[N]3=C(C=c5c(C)c(CCC(=O)O)c([n]51)=C2)C(C=C)=C(C)C3=C4'
- example_entity: CHEBI:60562
  expected_member: false
  name: ferroheme c
  smiles_string: CC1=C(CCC(=O)O)C2=[N+]3C1=Cc1c(C)c(C(C)S)c4[n]1[Fe-2]31[n]3c(c(C)c(CCC(=O)O)c3=C2)=CC2=[N+]1C(=C4)C(C)=C2C(C)S
description: A heme in which iron is chelated by protoporphyrin IX (3,8,13,17-tetramethyl-7,12-divinylporphyrin-2,18-dipropanoate);
  the most abundant heme and the oxidation-state-neutral parent of ferroheme b and
  ferriheme b. The SMARTS pins every heavy atom of the iron-porphyrin skeleton and
  its substituents by element and heavy-atom degree, so no extra or missing substituents
  are allowed. Ring, Fe-N and C-O bonds are '~', so Kekule or aromatic, dative or
  charge-separated, and acid or carboxylate drawings all match. Acyclic C-C bonds
  keep their order. Iron is left unconstrained, so axial ligands are allowed and the
  grouping spans both oxidation states. Vinyl (not ethyl) at positions 7 and 12 distinguishes
  it from mesoheme.
genus: CHEBI:30413
id: CHEBI:26355
name: heme b
smarts_string: '[#6D1]-[#6D3]1~[#6D3]2~[#6D2]~[#6D3]3~[#6D3](-[#6D1])~[#6D3](-[#6D2]=[#6D1])~[#6D3]4~[#6D2]~[#6D3]5~[#6D3](-[#6D1])~[#6D3](-[#6D2]=[#6D1])~[#6D3]6~[#6D2]~[#6D3]7~[#6D3](-[#6D1])~[#6D3](-[#6D2]-[#6D2]-[#6D3](~[#8D1])~[#8D1])~[#6D3]8~[#6D2]~[#6D3](~[#6D3]~1-[#6D2]-[#6D2]-[#6D3](~[#8D1])~[#8D1])~[#7D3]~2~[Fe](~[#7D3]~5~6)(~[#7D3]~3~4)~[#7D3]~7~8'
subtype_of:
- CHEBI:30413

```
## GroupingByGenusAndRangeRestriction-long_chain_fatty_acyl_coa
### Input
```yaml
classification_examples:
- example_entity: CHEBI:185551
  expected_member: true
  name: 4-({[({[5-(6-amino-9H-purin-9-yl)-4-hydroxy-3-(phosphonooxy)oxolan-2-yl]methoxy}(hydroxy)phosphoryl)oxy](hydroxy)phosphoryl}oxy)-2-hydroxy-N-[2-({2-[(3-hydroxytetradec-8-enoyl)sulfanyl]ethyl}-C-hydroxycarbonimidoyl)ethyl]-3,3-dimethylbutanimidic
    acid
  smiles_string: CCCCCC=CCCCCC(O)CC(=O)SCCNC(=O)CCNC(=O)C(O)C(C)(C)COP(=O)(O)OP(=O)(O)OCC1OC(n2cnc3c(N)ncnc32)C(O)C1OP(=O)(O)O
- example_entity: CHEBI:180733
  expected_member: true
  name: Palmitelaidoyl-CoA
  smiles_string: CCCCCC/C=C/CCCCCCCC(=O)SCCNC(=O)CCNC(=O)C(O)C(C)(C)COP(=O)(O)OP(=O)(O)OCC1OC(n2cnc3c(N)ncnc32)C(O)C1OP(=O)(O)O
- example_entity: CHEBI:15513
  expected_member: false
  name: acryloyl-CoA
  smiles_string: C=CC(=O)SCCNC(=O)CCNC(=O)[C@H](O)C(C)(C)COP(=O)(O)OP(=O)(O)OC[C@H]1O[C@@H](n2cnc3c(N)ncnc32)[C@H](O)[C@@H]1OP(=O)(O)O
- example_entity: CHEBI:15517
  expected_member: false
  name: butyryl-CoA
  smiles_string: CCCC(=O)SCCNC(=O)CCNC(=O)[C@H](O)C(C)(C)COP(=O)(O)OP(=O)(O)OC[C@H]1O[C@@H](n2cnc3c(N)ncnc32)[C@H](O)[C@@H]1OP(=O)(O)O
- example_entity: CHEBI:180814
  expected_member: true
  known_definition_disagreement: true
  name: 10Z-heptadecenoyl-CoA
  smiles_string: CCCCCC/C=CCCCCCCCCC(=O)SCCNC(=O)CCNC(=O)[C@H](O)C(C)(C)COP(=O)([O-])OP(=O)([O-])OC[C@H]1O[C@@H](n2cnc3c(N)ncnc32)[C@H](O)[C@@H]1OP(=O)([O-])[O-]
- example_entity: CHEBI:139392
  expected_member: false
  known_definition_disagreement: true
  name: 3-methyldodecanoyl-CoA
  smiles_string: CCCCCCCCCC(C)CC(=O)SCCNC(=O)CCNC(=O)[C@H](O)C(C)(C)COP(=O)(O)OP(=O)(O)OC[C@H]1O[C@@H](n2cnc3c(N)ncnc32)[C@H](O)[C@@H]1OP(=O)(O)O
  upstream_finding: chemrof.finding:5y6bwd4khy
description: A linear fatty acyl-CoA in which the fatty acyl group has a long (C13
  to C22) carbon chain.
genus: CHEBI:37554
id: CHEBI:33184
max_value: 22
min_value: 13
name: long-chain fatty acyl-CoA
on_property: chemrof:carbon_number
subtype_of:
- chemrof:LinearFattyAcylCoA

```
## GroupingByGenusAndDifferentiae-monoterpenoid
### Input
```yaml
classification_examples:
- example_entity: CHEBI:229283
  expected_member: true
  name: 1-methyl-3-(1-methylethyl)-Cyclohexane
  smiles_string: CC1CCCC(C(C)C)C1
- example_entity: CHEBI:229292
  expected_member: true
  name: 2,6-Octadiene, 2,6-dimethyl-
  smiles_string: C/C=C(C)CCC=C(C)C
- example_entity: CHEBI:37808
  expected_member: false
  name: butane
  smiles_string: CCCC
- example_entity: CHEBI:36966
  expected_member: false
  name: carbonodithioic S,S-acid
  smiles_string: O=C(S)S
- example_entity: CHEBI:195703
  expected_member: true
  known_definition_disagreement: true
  name: Santene hydrate
  smiles_string: CC1C2CCC(C2)C1(C)O
- example_entity: CHEBI:142681
  expected_member: false
  known_definition_disagreement: true
  name: N-octanoylglycinate
  smiles_string: CCCCCCCC(=O)NCC(=O)[O-]
description: A C10 compound (approximation; ChEBI's definition is biogenetic - derived
  from a monoterpene, possibly with rearranged or lost carbons).
differentiae:
- max_value: 10
  min_value: 10
  on_property: chemrof:carbon_atom_count
- max_value: 1
  min_value: 0
  on_property: chemrof:aromatic_ring_count
genus: CHEBI:50860
id: CHEBI:25409
name: monoterpenoid

```
## Molecule-citric_acid_with_pka_context
### Input
```yaml
empirical_formula: C6H8O7
id: CHEBI:30769
inchi_string: InChI=1S/C6H8O7/c7-3(8)1-6(13,5(11)12)2-4(9)10/h13H,1-2H2,(H,7,8)(H,9,10)(H,11,12)
molecular_mass: 192.124
name: citric acid
pka_ionic_strength: 0.0
pka_ionization_constant:
- 3.13
- 4.76
- 6.4
pka_pressure: 1.0
pka_solvent: water
pka_temperature: 25.0
smiles_string: OC(=O)CC(O)(C(=O)O)CC(=O)O
type: chemrof:Molecule

```
## GroupingByIntersection-aldohexose
### Input
```yaml
classification_examples:
- example_entity: CHEBI:78771
  expected_member: true
  name: ascarylopyranose
  smiles_string: C[C@@H]1OC(O)[C@H](O)C[C@H]1O
- example_entity: CHEBI:59992
  expected_member: true
  name: alpha-abequopyranose
  smiles_string: C[C@H]1O[C@H](O)[C@H](O)C[C@H]1O
- example_entity: CHEBI:5445
  expected_member: false
  name: glyceraldehyde
  smiles_string: '[H]C(=O)C(O)CO'
- example_entity: CHEBI:17378
  expected_member: false
  name: D-glyceraldehyde
  smiles_string: '[H]C(=O)[C@H](O)CO'
- example_entity: CHEBI:32485
  expected_member: true
  known_definition_disagreement: true
  name: L-rhodinose
  smiles_string: C[C@H](O)[C@@H](O)CCC=O
description: A hexose that is an aldose.
id: CHEBI:33917
intersection_of_classes:
- CHEBI:15693
- CHEBI:18133
name: aldohexose

```
## GroupingBySmarts-glucoside
### Input
```yaml
classification_examples:
- example_entity: CHEBI:37657
  expected_member: true
  name: methyl D-glucoside
  smiles_string: COC1O[C@H](CO)[C@@H](O)[C@H](O)[C@H]1O
- example_entity: CHEBI:320055
  expected_member: true
  name: methyl beta-D-glucopyranoside
  smiles_string: CO[C@@H]1O[C@H](CO)[C@@H](O)[C@H](O)[C@H]1O
- example_entity: CHEBI:169752
  expected_member: false
  name: 2-(hydroxymethyl)-6-(2,4,6-trihydroxyphenyl)oxane-3,4,5-triol
  smiles_string: OCC1OC(c2c(O)cc(O)cc2O)C(O)C(O)C1O
- example_entity: CHEBI:212247
  expected_member: false
  name: 11'-[2-amino-3-(4"-O-methyl-alpha-rhamnopyranosyloxy)phenyl]undecanoic acid
  smiles_string: COC1C(C)OC(Oc2cccc(CCCCCCCCCCC(=O)O)c2N)C(O)C1O
- example_entity: CHEBI:46706
  expected_member: true
  known_definition_disagreement: true
  name: methyl 2-deoxy-alpha-D-glucoside
  smiles_string: CO[C@H]1C[C@@H](O)[C@H](C)[C@@H](CO)O1
- example_entity: CHEBI:168761
  expected_member: false
  known_definition_disagreement: true
  name: 3-Furanmethanol glucoside
  smiles_string: OCC1OC(OCc2ccoc2)C(O)C(O)C1O
  upstream_finding: chemrof.finding:e3dcatmn4z
description: A glycoside in which the glycosyl group is a glucopyranosyl group (any
  stereo).
genus: CHEBI:24400
id: CHEBI:24278
name: glucoside
smarts_string: '[#6][OX2]C1OC(C[OX2])C([OX2])C([OX2])C1[OX2]'

```
## GroupingByGenusAndRangeRestriction-polyunsaturated_fatty_acid
### Input
```yaml
classification_examples:
- example_entity: CHEBI:38361
  expected_member: true
  name: (2E,4Z)-hexa-2,4-dienoic acid
  smiles_string: C/C=CC=CC(=O)O
- example_entity: CHEBI:38359
  expected_member: true
  name: (2Z,4Z)-hexa-2,4-dienoic acid
  smiles_string: C/C=CC=C/C(=O)O
- example_entity: CHEBI:30830
  expected_member: false
  name: 4-hydroxybutyric acid
  smiles_string: O=C(O)CCCO
- example_entity: CHEBI:35897
  expected_member: false
  name: but-3-enoic acid
  smiles_string: C=CCC(=O)O
- example_entity: CHEBI:32380
  expected_member: true
  known_definition_disagreement: true
  name: cis-4-decenoic acid
  smiles_string: CCCCC/C=CCCC(=O)O
- example_entity: CHEBI:228973
  expected_member: false
  known_definition_disagreement: true
  name: 2,4-Nonadienic acid
  smiles_string: CCCCC=CC=CC(=O)O
  upstream_finding: chemrof.finding:qxcwzskj7j
description: A fatty acid whose chain has two or more C=C double bonds.
genus: CHEBI:35366
id: CHEBI:26208
min_value: 2
name: polyunsaturated fatty acid
on_property: chemrof:carbon_carbon_double_bond_number

```
## MoleculeGroupingClass-phosphatidylinositol_3_phosphate_r1_r2
### Input
```yaml
cxsmiles_string: '[H][C@@](COC([*])=O)(COP(O)(=O)O[C@H]1[C@H](O)[C@@H](O)[C@H](O)[C@@H](OP(O)(O)=O)[C@H]1O)OC([*])=O
  |$;;;;;_R1;;;;;;;;;;;;;;;;;;;;;;;;;_R2$|'
id: wd:Q46220488
name: 1-phosphatidyl-1D-myo-inositol 3-phosphate (R1,R2)

```
## GroupingByGenusAndPropertyValue-odd_numbered_fatty_acyl_coa
### Input
```yaml
classification_examples:
- example_entity: CHEBI:15539
  expected_member: true
  name: propionyl-CoA
  smiles_string: CCC(=O)SCCNC(=O)CCNC(=O)[C@H](O)C(C)(C)COP(=O)(O)OP(=O)(O)OC[C@H]1O[C@@H](n2cnc3c(N)ncnc32)[C@H](O)[C@@H]1OP(=O)(O)O
- example_entity: CHEBI:15525
  expected_member: false
  name: palmitoyl-CoA
  smiles_string: CCCCCCCCCCCCCCCC(=O)SCCNC(=O)CCNC(=O)[C@H](O)C(C)(C)COP(=O)(O)OP(=O)(O)OC[C@H]1O[C@@H](n2cnc3c(N)ncnc32)[C@H](O)[C@@H]1OP(=O)(O)O
- example_entity: CHEBI:15517
  expected_member: false
  name: butyryl-CoA
  smiles_string: CCCC(=O)SCCNC(=O)CCNC(=O)[C@H](O)C(C)(C)COP(=O)(O)OP(=O)(O)OC[C@H]1O[C@@H](n2cnc3c(N)ncnc32)[C@H](O)[C@@H]1OP(=O)(O)O
description: A fatty acyl-CoA whose fatty acyl chain has an odd number of carbon atoms.
  Beta-oxidation yields acetyl-CoA plus a terminal propionyl-CoA.
genus: CHEBI:37554
id: chemrof:OddNumberedFattyAcylCoA
name: odd-numbered fatty acyl-CoA
on_property: chemrof:carbon_number_parity
subtype_of:
- CHEBI:37554
value: odd

```
## GroupingBySmarts-pyrimidine_nucleoside
### Input
```yaml
classification_examples:
- example_entity: CHEBI:181069
  expected_member: true
  name: 4-Amino-1-[5-(hydroxymethyl)oxolan-2-yl]pyrimidin-2-one
  smiles_string: Nc1ccn(C2CCC(CO)O2)c(=O)n1
- example_entity: CHEBI:186744
  expected_member: true
  name: Endalin
  smiles_string: Nc1nc(=O)n(C2CCC(CO)O2)cc1F
- example_entity: CHEBI:110174
  expected_member: false
  name: '[5-(6-aminopurin-9-yl)-2-oxolanyl]methanol'
  smiles_string: Nc1ncnc2c1ncn2C1CCC(CO)O1
- example_entity: CHEBI:93820
  expected_member: false
  name: 5-(6-aminopurin-9-yl)-2-methyl-3-oxolanol
  smiles_string: CC1OC(n2cnc3c(N)ncnc32)CC1O
- example_entity: CHEBI:93766
  expected_member: true
  known_definition_disagreement: true
  name: 4-amino-1-[3,3-difluoro-4-hydroxy-5-(hydroxymethyl)-2-oxolanyl]-2-pyrimidinone
  smiles_string: Nc1ccn(C2OC(CO)C(O)C2(F)F)c(=O)n1
- example_entity: CHEBI:230781
  expected_member: false
  known_definition_disagreement: true
  name: 4-Amino-1-[(2R,5R)-5-(aminomethyl)-3,4-dihydroxyoxolan-2-yl]pyrimidin-2-one
  smiles_string: NCC1OC(n2ccc(N)nc2=O)C(O)C1O
  upstream_finding: chemrof.finding:hjnmfo4fmd
description: A nucleoside whose base is a pyrimidine attached at N1.
genus: CHEBI:33838
id: CHEBI:26440
name: pyrimidine nucleoside
smarts_string: '[CH1]1([#7;R1]2~[#6;R1]~[#7;R1]~[#6;R1]~[#6;R1]~[#6;R1]~2)O[CH1][CH1,CH2][CH1,CH2]1'

```
## AcidAnionGroupingClass-monocarboxylic_acid_anion
### Input
```yaml
classification_examples:
- example_entity: CHEBI:192408
  expected_member: true
  name: bromoacetate
  smiles_string: O=C([O-])CBr
- example_entity: CHEBI:23123
  expected_member: true
  name: chloroacetate
  smiles_string: O=C([O-])CCl
- example_entity: CHEBI:15366
  expected_member: false
  name: acetic acid
  smiles_string: CC(=O)O
- example_entity: CHEBI:1148
  expected_member: false
  name: 2-hydroxybutyric acid
  smiles_string: CCC(O)C(=O)O
- example_entity: CHEBI:28961
  expected_member: true
  known_definition_disagreement: true
  name: 2-hydroxy-6-oxo-7-methylocta-2,4-dienoate
  smiles_string: CC(C)C(=O)/C=CC=C(O)C(=O)O
- example_entity: CHEBI:193964
  expected_member: false
  known_definition_disagreement: true
  name: 5-Hydroxymethyl-2-furanoate
  smiles_string: O=C([O-])c1ccc(CO)o1
  upstream_finding: chemrof.finding:d24varplnf
conjugate_base_of: CHEBI:25384
description: The conjugate base of a monocarboxylic acid.
id: CHEBI:35757
name: monocarboxylic acid anion

```
## SmallMolecule-glucose-with-solubility
### Input
```yaml
IUPAC_name: (2R,3S,4R,5R)-2,3,4,5,6-pentahydroxyhexanal
empirical_formula: CH2O
id: CHEBI:17234
molecular_formula: C6H12O6
molecular_mass: 180.16
name: glucose
smiles_string: C([C@@H]1[C@H]([C@@H]([C@H](C(O1)O)O)O)O)O
type: chemrof:SmallMolecule
water_solubility: 909.0

```
## MonoatomicIon-copper2
### Input
```yaml
elemental_charge: 2
has_element: Cu
id: CHEBI:29036
name: copper(2+)
type: chemrof:MonoatomicIon

```
## MolecularComponentGroupingClass-alpha_amino_acid_motif
### Input
```yaml
description: A carboxy group whose alpha carbon carries an amino group. Counted (as
  zero) to exclude alpha-amino acids from fatty acid.
id: chemrof:AlphaAminoAcidMotif
name: alpha-amino acid motif
smarts_string: '[CX3](=O)([OX2H1])[CX4][NX3;!$(N[#6]=[O,S,N])]'

```
## GroupingBySmarts-phosphatidyl_l_serine
### Input
```yaml
classification_examples:
- example_entity: CHEBI:191271
  expected_member: true
  name: PS(6:0/6:0)
  smiles_string: CCCCCC(=O)OC[C@H](COP(=O)(O)OC[C@H](N)C(=O)O)OC(=O)CCCCC
- example_entity: CHEBI:65246
  expected_member: true
  name: 1,2-dioctanoyl-sn-glycero-3-phosphoserine
  smiles_string: CCCCCCCC(=O)OC[C@H](COP(=O)(O)OC[C@H](N)C(=O)O)OC(=O)CCCCCCC
- example_entity: CHEBI:177016
  expected_member: false
  name: O-Arachidonoyl Glycidol
  smiles_string: CCCCCC=CCC=CCC=CCC=CCCCC(=O)OCC1CO1
- example_entity: CHEBI:156038
  expected_member: false
  name: phosphatidylglycerol 42:9
  smiles_string: CC(=O)OCC(COP(=O)(O)OCC(O)CO)OC(C)=O
- example_entity: CHEBI:192272
  expected_member: true
  known_definition_disagreement: true
  name: 1,2-Distearoyl phosphatidyl serine
  smiles_string: CCCC(=O)O[C@H](COC(=O)CC)COP(=O)(O)OC[C@@H](N)C(=O)O
- example_entity: CHEBI:183178
  expected_member: false
  known_definition_disagreement: true
  name: PS(O-18:0/18:3(6Z,9Z,12Z))
  smiles_string: CCCCC/C=CC/C=CC/C=CCCCCC(=O)O[C@H](COCCCCCCCCCCCCCCCCCC)COP(=O)(O)OC[C@H](N)C(=O)O
  upstream_finding: chemrof.finding:6hxop7hrgs
description: A 1,2-diacylglycerol 3-phospho-L-serine.
genus: CHEBI:37739
id: CHEBI:18303
name: phosphatidyl-L-serine
smarts_string: '[#6][OX2]C[CH1]([OX2][#6])COP(~O)(~O)OC[C@H]([NX3H2,NX4H3+])C(=O)[OX2H1,OX1-]'

```
## AcidAnionGroupingClass-fatty_acid_anion
### Input
```yaml
classification_examples:
- example_entity: CHEBI:17272
  expected_member: true
  name: propionate
  smiles_string: CCC(=O)[O-]
- example_entity: CHEBI:15364
  expected_member: true
  name: propynoate
  smiles_string: C#CC(=O)[O-]
- example_entity: CHEBI:30768
  expected_member: false
  name: propionic acid
  smiles_string: CCC(=O)O
- example_entity: CHEBI:35897
  expected_member: false
  name: but-3-enoic acid
  smiles_string: C=CCC(=O)O
- example_entity: CHEBI:84860
  expected_member: true
  known_definition_disagreement: true
  name: 2-hydroxypentacosanoic acid
  smiles_string: CCCCCCCCCCCCCCCCCCCCCCCC(O)C(=O)O
conjugate_base_of: CHEBI:35366
description: The conjugate base of a fatty acid.
id: CHEBI:28868
name: fatty acid anion

```
## ImpreciseChemicalMixture-wolfes_mineral_mix
### Input
```yaml
has_proportional_parts:
- composed_of: CHEBI:31795
  concentration:
    unit: g/L
    value: 3.0
- composed_of: CHEBI:44557
  concentration:
    unit: g/L
    value: 1.5
- composed_of: CHEBI:26710
  concentration:
    unit: g/L
    value: 1.0
- composed_of: CHEBI:86364
  concentration:
    unit: g/L
    value: 0.5
- composed_of: CHEBI:53503
  concentration:
    unit: g/L
    value: 0.1
- composed_of: CHEBI:32312
  concentration:
    unit: g/L
    value: 0.1
- composed_of: CHEBI:86158
  concentration:
    unit: g/L
    value: 0.1
- composed_of: CHEBI:75836
  concentration:
    unit: g/L
    value: 0.1
- composed_of: CHEBI:33118
  concentration:
    unit: g/L
    value: 0.01
- composed_of: CHEBI:75213
  concentration:
    unit: g/L
    value: 0.01
id: ex:wolfes_mineral_mix
name: Wolfe's mineral mix
type: chemrof:ImpreciseChemicalMixture

```
