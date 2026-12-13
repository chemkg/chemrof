"""Generate grouping definition YAMLs (definitions only; examples are added later)."""
import sys, yaml, pathlib
OUT = pathlib.Path(sys.argv[1])
ROOT = "CHEBI:23367"
ORG = "CHEBI:50860"
STEROID = "[#6]1~[#6]~[#6]~[#6]2~[#6](~[#6]~1)~[#6]~[#6]~[#6]1~[#6]~2~[#6]~[#6]~[#6]2~[#6]~[#6]~[#6]~[#6]~1~2"
COA = "C(=O)SCCNC(=O)CCNC(=O)C(O)C(C)(C)COP(=O)([OX2H1])OP(=O)([OX2H1])OCC1OC(n2cnc3c(N)ncnc32)C(O)C1OP(=O)([OX2H1])[OX2H1]"
PURINE_N9 = "[#7;R1]2~[#6]~[#7]~[#6]3~[#6]~2~[#7]~[#6]~[#7]~[#6]~3"
PYRIMIDINE_N1 = "[#7;R1]2~[#6;R1]~[#7;R1]~[#6;R1]~[#6;R1]~[#6;R1]~2"
GLYC_SN3 = "OC[CH1](O[CX3](=O)[#6])CO[CX3](=O)[#6]"
D = []
def add(meta, fname, id, name, desc, **kw):
    D.append((meta, fname, dict(id=id, name=name, description=desc, **kw)))
def g(id, name, smarts, desc, fname):
    add("MolecularComponentGroupingClass", fname, id, name, desc, smarts_string=smarts)
def sm(fname, id, name, genus, smarts, desc):
    add("GroupingBySmarts", fname, id, name, desc, genus=genus, smarts_string=smarts)
def gc(fname, id, name, genus, group, lo, hi, desc):
    kw = dict(genus=genus, counted_group=group)
    if lo is not None: kw["min_value"] = lo
    if hi is not None: kw["max_value"] = hi
    add("GroupingByGenusAndGroupCount", fname, id, name, desc, **kw)
def rr(fname, id, name, genus, prop, lo, hi, desc):
    kw = dict(genus=genus, on_property=prop)
    if lo is not None: kw["min_value"] = lo
    if hi is not None: kw["max_value"] = hi
    add("GroupingByGenusAndRangeRestriction", fname, id, name, desc, **kw)
def pv(fname, id, name, genus, prop, value, dt, desc):
    kw = dict(genus=genus, on_property=prop, value=value)
    if dt: kw["value_datatype"] = dt
    add("GroupingByGenusAndPropertyValue", fname, id, name, desc, **kw)
def df(fname, id, name, genus, diffs, desc):
    add("GroupingByGenusAndDifferentiae", fname, id, name, desc, genus=genus, differentiae=diffs)
def ix(fname, id, name, classes, desc):
    add("GroupingByIntersection", fname, id, name, desc, intersection_of_classes=classes)
def un(fname, id, name, classes, desc):
    add("GroupingByUnion", fname, id, name, desc, union_of_classes=classes)
def an(fname, id, name, ref, desc):
    add("AcidAnionGroupingClass", fname, id, name, desc, conjugate_base_of=ref)
def ca(fname, id, name, ref, desc):
    add("BaseCationGroupingClass", fname, id, name, desc, conjugate_acid_of=ref)
def zw(fname, id, name, ref, desc):
    add("ZwitterionGroupingClass", fname, id, name, desc, zwitterion_of=ref)
def R(prop, lo=None, hi=None):
    d = {"on_property": prop}
    if lo is not None: d["min_value"] = lo
    if hi is not None: d["max_value"] = hi
    return d
def C(group, lo=None, hi=None):
    d = {"counted_group": group}
    if lo is not None: d["min_value"] = lo
    if hi is not None: d["max_value"] = hi
    return d
def V(prop, value, dt=None):
    d = {"on_property": prop, "value": value}
    if dt: d["value_datatype"] = dt
    return d

# ---- counted groups
g("CHEBI:46883", "carboxy group", "[CX3](=O)[OX2H1]", "The -C(=O)OH group. One occurrence per carboxy carbon.", "carboxy_group")
g("chemrof:CarboxylateGroup", "carboxylate group", "[CX3](=O)[OX1-]", "A deprotonated carboxy group, -C(=O)O(-).", "carboxylate_group")
g("CHEBI:43176", "hydroxy group", "[OX2H1][#6;!$([#6]=[O,S,N])]", "An -OH group on a carbon atom that is not an acyl carbon (so the OH of a carboxy group is not counted).", "hydroxy_group")
g("chemrof:AminoGroup", "amino group", "[NX3;!$(N[#6]=[O,S,N]);!$(N~[!#6;!#1])]", "An amine nitrogen (primary, secondary or tertiary): trivalent, bonded only to carbon or hydrogen, and not an amide or imide nitrogen.", "amino_group")
g("chemrof:CarboxylicEsterGroup", "carboxylic ester group", "[CX3;$(C[#6]),$([CH1])](=O)[OX2][#6]", "The acyl carbon of a carboxylic ester, -C(=O)O-C.", "carboxylic_ester_group")
g("chemrof:PhosphoGroup", "phospho group", "[PX4](=O)([OX2])[OX2]", "A phosphorus(V) oxoacid centre, P(=O)(O)O, counted once per phosphorus atom.", "phospho_group")
g("chemrof:AlphaAminoAcidMotif", "alpha-amino acid motif", "[CX3](=O)([OX2H1])[CX4][NX3;!$(N[#6]=[O,S,N])]", "A carboxy group whose alpha carbon carries an amino group. Counted (as zero) to exclude alpha-amino acids from fatty acid.", "alpha_amino_acid_motif")
g("chemrof:OxoGroup", "oxo group", "[OX1]=[#6;!$([#6]-[OX2,OX1-,NX3,SX2])]", "A carbonyl oxygen on a carbon that carries no single-bonded O, N or S (aldehyde or ketone, not acid, ester or amide).", "oxo_group")

# ---- roots and functional classes
sm("organic_molecular_entity", ORG, "organic molecular entity", ROOT, "[#6]", "A molecular entity that contains at least one carbon atom.")
sm("carboxylic_acid", "CHEBI:33575", "carboxylic acid", ORG, "[CX3](=O)[OX2H1]", "A carbon oxoacid acid carrying at least one -C(=O)OH group.")
gc("monocarboxylic_acid", "CHEBI:25384", "monocarboxylic acid", "CHEBI:33575", "CHEBI:46883", 1, 1, "A carboxylic acid with exactly one carboxy group.")
gc("dicarboxylic_acid", "CHEBI:35692", "dicarboxylic acid", "CHEBI:33575", "CHEBI:46883", 2, 2, "A carboxylic acid with exactly two carboxy groups.")
gc("tricarboxylic_acid", "CHEBI:27093", "tricarboxylic acid", "CHEBI:33575", "CHEBI:46883", 3, 3, "A carboxylic acid with exactly three carboxy groups.")
gc("tetracarboxylic_acid", "CHEBI:35742", "tetracarboxylic acid", "CHEBI:33575", "CHEBI:46883", 4, 4, "A carboxylic acid with exactly four carboxy groups.")
an("carboxylic_acid_anion", "CHEBI:29067", "carboxylic acid anion", "CHEBI:33575", "The conjugate base of a carboxylic acid (any deprotonated form).")
an("monocarboxylic_acid_anion", "CHEBI:35757", "monocarboxylic acid anion", "CHEBI:25384", "The conjugate base of a monocarboxylic acid.")
an("dicarboxylic_acid_anion", "chemrof:DicarboxylicAcidAnion", "dicarboxylic acid anion", "CHEBI:35692", "The conjugate base of a dicarboxylic acid, in any protonation state below the neutral acid. Helper genus for the charge-specific ChEBI classes.")
gc("dicarboxylic_acid_dianion", "CHEBI:28965", "dicarboxylic acid dianion", "chemrof:DicarboxylicAcidAnion", "chemrof:CarboxylateGroup", 2, 2, "A dicarboxylic acid anion in which both carboxy groups are deprotonated.")
an("tricarboxylic_acid_anion", "chemrof:TricarboxylicAcidAnion", "tricarboxylic acid anion", "CHEBI:27093", "The conjugate base of a tricarboxylic acid. Helper genus for the charge-specific ChEBI classes.")
gc("tricarboxylic_acid_trianion", "CHEBI:27092", "tricarboxylic acid trianion", "chemrof:TricarboxylicAcidAnion", "chemrof:CarboxylateGroup", 3, 3, "A tricarboxylic acid anion in which all three carboxy groups are deprotonated.")
sm("2_oxo_monocarboxylic_acid", "CHEBI:35910", "2-oxo monocarboxylic acid", "CHEBI:25384", "[CX3;$(C[#6]),$([CH1])](=O)[CX3](=O)[OX2H1]", "A monocarboxylic acid with an oxo group on the carbon alpha to the carboxy group.")
gc("hydroxy_monocarboxylic_acid", "CHEBI:35868", "hydroxy monocarboxylic acid", "CHEBI:25384", "CHEBI:43176", 1, None, "A monocarboxylic acid that also carries at least one hydroxy group.")
sm("organosulfonic_acid", "CHEBI:33551", "organosulfonic acid", ORG, "[#6][SX4](=O)(=O)[OX2H1]", "A compound with a -S(=O)(=O)OH group attached to carbon.")
sm("carboxylic_ester", "CHEBI:33308", "carboxylic ester", ORG, "[CX3;$(C[#6]),$([CH1])](=O)[OX2][#6]", "A compound containing a carboxylic ester linkage, R-C(=O)O-R'.")
sm("organic_phosphate", "CHEBI:25703", "organic phosphate", ORG, "[PX4](=O)([OX2,OX1-])([OX2,OX1-])[OX2][#6]", "An organic compound containing a phosphoric ester (P bonded to O-C).")

# ---- alcohols, amines, carbonyls
sm("alcohol", "CHEBI:30879", "alcohol", ORG, "[OX2H1][CX4]", "An organic compound with a hydroxy group on a saturated carbon.")
sm("primary_alcohol", "CHEBI:15734", "primary alcohol", "CHEBI:30879", "[OX2H1][CX4;H2,H3]", "An alcohol whose hydroxy group is on a carbon bonded to at most one other carbon (CH2OH or CH3OH).")
sm("secondary_alcohol", "CHEBI:35681", "secondary alcohol", "CHEBI:30879", "[OX2H1][CX4H1]([#6])[#6]", "An alcohol whose hydroxy group is on a carbon bonded to two carbons.")
sm("tertiary_alcohol", "CHEBI:26878", "tertiary alcohol", "CHEBI:30879", "[OX2H1][CX4H0]([#6])([#6])[#6]", "An alcohol whose hydroxy group is on a carbon bonded to three carbons.")
gc("organic_hydroxy_compound", "CHEBI:33822", "organic hydroxy compound", ORG, "CHEBI:43176", 1, None, "An organic compound with at least one hydroxy group on carbon.")
gc("diol", "CHEBI:23824", "diol", "CHEBI:33822", "CHEBI:43176", 2, 2, "A compound with exactly two hydroxy groups.")
gc("triol", "CHEBI:27136", "triol", "CHEBI:33822", "CHEBI:43176", 3, 3, "A compound with exactly three hydroxy groups.")
gc("polyol", "CHEBI:26191", "polyol", "CHEBI:33822", "CHEBI:43176", 2, None, "A compound with two or more hydroxy groups.")
sm("phenols", "CHEBI:33853", "phenols", ORG, "[OX2H1]c", "An organic compound with a hydroxy group attached directly to an aromatic ring carbon.")
sm("ketone", "CHEBI:17087", "ketone", ORG, "[#6][CX3](=O)[#6]", "A compound with a carbonyl group bonded to two carbon atoms.")
sm("cyclic_ketone", "CHEBI:3992", "cyclic ketone", "CHEBI:17087", "[#6][CX3;R](=O)[#6]", "A ketone whose carbonyl carbon is a ring atom.")
sm("aldehyde", "CHEBI:17478", "aldehyde", ORG, "[$([CX3H1](=O)[#6]),$([CX3H2]=O)]", "A compound with a -CH=O group bonded to carbon, or formaldehyde.")
sm("primary_amine", "CHEBI:32877", "primary amine", ORG, "[NX3H2][#6;!$([#6]=[O,S,N])]", "A compound with an -NH2 group on a carbon that is not an acyl or imidoyl carbon.")
ca("primary_ammonium_ion", "CHEBI:65296", "primary ammonium ion", "CHEBI:32877", "The conjugate acid of a primary amine.")
rr("aromatic_compound", "CHEBI:33655", "aromatic compound", ORG, "chemrof:aromatic_ring_count", 1, None, "An organic compound with at least one aromatic ring.")

# ---- hydrocarbons
rr("hydrocarbon", "CHEBI:24632", "hydrocarbon", ORG, "chemrof:heteroatom_count", 0, 0, "A compound consisting of carbon and hydrogen only.")
df("alkane", "CHEBI:18310", "alkane", "CHEBI:24632", [R("chemrof:ring_count", 0, 0), R("chemrof:carbon_carbon_double_bond_count", 0, 0), R("chemrof:carbon_carbon_triple_bond_count", 0, 0)], "An acyclic saturated hydrocarbon (CnH2n+2).")
df("alkene", "CHEBI:32878", "alkene", "CHEBI:24632", [R("chemrof:ring_count", 0, 0), R("chemrof:carbon_carbon_double_bond_count", 1, 1), R("chemrof:carbon_carbon_triple_bond_count", 0, 0)], "An acyclic hydrocarbon with exactly one C=C double bond (CnH2n).")
df("alkyne", "CHEBI:22339", "alkyne", "CHEBI:24632", [R("chemrof:ring_count", 0, 0), R("chemrof:carbon_carbon_triple_bond_count", 1, None)], "An acyclic hydrocarbon with at least one C#C triple bond.")
df("cycloalkane", "CHEBI:23453", "cycloalkane", "CHEBI:24632", [R("chemrof:ring_count", 1, None), R("chemrof:carbon_carbon_double_bond_count", 0, 0), R("chemrof:carbon_carbon_triple_bond_count", 0, 0), R("chemrof:aromatic_ring_count", 0, 0)], "A saturated cyclic hydrocarbon.")

# ---- fatty acids
df("fatty_acid", "CHEBI:35366", "fatty acid", "CHEBI:25384", [R("chemrof:aromatic_ring_count", 0, 0), C("chemrof:AlphaAminoAcidMotif", 0, 0)], "An aliphatic monocarboxylic acid: a monocarboxylic acid with no aromatic ring that is not an alpha-amino acid.")
an("fatty_acid_anion", "CHEBI:28868", "fatty acid anion", "CHEBI:35366", "The conjugate base of a fatty acid.")
rr("saturated_fatty_acid", "CHEBI:26607", "saturated fatty acid", "CHEBI:35366", "chemrof:carbon_carbon_double_bond_number", 0, 0, "A fatty acid whose chain has no C=C double bond.")
rr("unsaturated_fatty_acid", "CHEBI:27208", "unsaturated fatty acid", "CHEBI:35366", "chemrof:carbon_carbon_double_bond_number", 1, None, "A fatty acid whose chain has at least one C=C double bond.")
rr("monounsaturated_fatty_acid", "CHEBI:25413", "monounsaturated fatty acid", "CHEBI:35366", "chemrof:carbon_carbon_double_bond_number", 1, 1, "A fatty acid whose chain has exactly one C=C double bond.")
rr("polyunsaturated_fatty_acid", "CHEBI:26208", "polyunsaturated fatty acid", "CHEBI:35366", "chemrof:carbon_carbon_double_bond_number", 2, None, "A fatty acid whose chain has two or more C=C double bonds.")
rr("short_chain_fatty_acid", "CHEBI:26666", "short-chain fatty acid", "CHEBI:35366", "chemrof:carbon_number", None, 5, "A fatty acid with a chain of at most five carbons.")
rr("medium_chain_fatty_acid", "CHEBI:59554", "medium-chain fatty acid", "CHEBI:35366", "chemrof:carbon_number", 6, 12, "A fatty acid with a chain of 6 to 12 carbons.")
rr("long_chain_fatty_acid", "CHEBI:15904", "long-chain fatty acid", "CHEBI:35366", "chemrof:carbon_number", 13, 22, "A fatty acid with a chain of 13 to 22 carbons.")
rr("very_long_chain_fatty_acid", "CHEBI:27283", "very long-chain fatty acid", "CHEBI:35366", "chemrof:carbon_number", 23, None, "A fatty acid with a chain longer than 22 carbons.")
pv("straight_chain_fatty_acid", "CHEBI:59202", "straight-chain fatty acid", "CHEBI:35366", "chemrof:is_branched", "false", "xsd:boolean", "A fatty acid whose chain is unbranched.")
pv("branched_chain_fatty_acid", "CHEBI:35819", "branched-chain fatty acid", "CHEBI:35366", "chemrof:is_branched", "true", "xsd:boolean", "A fatty acid whose chain carries one or more alkyl branches.")
gc("hydroxy_fatty_acid", "CHEBI:24654", "hydroxy fatty acid", "CHEBI:35366", "CHEBI:43176", 1, None, "A fatty acid carrying at least one hydroxy group.")
gc("oxo_fatty_acid", "CHEBI:59644", "oxo fatty acid", "CHEBI:35366", "chemrof:OxoGroup", 1, None, "A fatty acid carrying at least one aldehydic or ketonic oxo group.")
an("hydroxy_fatty_acid_anion", "CHEBI:59835", "hydroxy fatty acid anion", "CHEBI:24654", "The conjugate base of a hydroxy fatty acid.")
an("long_chain_fatty_acid_anion", "CHEBI:57560", "long-chain fatty acid anion", "CHEBI:15904", "The conjugate base of a long-chain fatty acid.")
an("saturated_fatty_acid_anion", "CHEBI:58953", "saturated fatty acid anion", "CHEBI:26607", "The conjugate base of a saturated fatty acid.")
an("polyunsaturated_fatty_acid_anion", "CHEBI:76567", "polyunsaturated fatty acid anion", "CHEBI:26208", "The conjugate base of a polyunsaturated fatty acid.")

# ---- acyl-CoA
sm("acyl_coa", "CHEBI:17984", "acyl-CoA", ORG, "[#6]" + COA, "A thioester of coenzyme A with a carboxylic acid, in the uncharged (fully protonated) form.")
an("acyl_coa_oxoanion", "CHEBI:58946", "acyl-CoA oxoanion", "CHEBI:17984", "The conjugate base of an acyl-CoA (any deprotonated form).")
pv("acyl_coa_4minus", "CHEBI:58342", "acyl-CoA(4-)", "CHEBI:58946", "chemrof:elemental_charge", "-4", "xsd:integer", "An acyl-CoA oxoanion with net charge -4 (phosphate and diphosphate OH groups deprotonated); the major species at pH 7.3.")

# ---- glycerolipids
sm("glyceride", "CHEBI:47778", "glyceride", ORG,
   "[$([CX3](=O)([#6])O[CH2][CH1]([OX2])[CH2][OX2]),$([CX3](=O)([#6])O[CH1]([CH2][OX2])[CH2][OX2])]",
   "An ester of glycerol with one or more carboxylic acids.")
gc("monoacylglycerol", "CHEBI:17408", "monoacylglycerol", "CHEBI:47778", "chemrof:CarboxylicEsterGroup", 1, 1, "A glyceride with exactly one acyl ester.")
gc("diglyceride", "CHEBI:18035", "diglyceride", "CHEBI:47778", "chemrof:CarboxylicEsterGroup", 2, 2, "A glyceride with exactly two acyl esters.")
gc("triglyceride", "CHEBI:17855", "triglyceride", "CHEBI:47778", "chemrof:CarboxylicEsterGroup", 3, 3, "A glyceride with exactly three acyl esters.")
sm("glycerophospholipid", "CHEBI:37739", "glycerophospholipid", ORG,
   "[$([PX4]O[CH2][CH1]([OX2][#6])[CH2][OX2]),$([PX4]O[CH2][CH1]([OX2])[CH2][OX2][#6])]",
   "A glycerol phosphate in which at least one other glycerol hydroxy group is acylated or alkylated.")
sm("phosphatidic_acid", "CHEBI:16337", "phosphatidic acid", "CHEBI:37739", "[OX2H1]P(=O)([OX2H1])" + GLYC_SN3, "A 1,2-diacylglycerol 3-phosphate, uncharged.")
sm("phosphatidylcholine", "CHEBI:64482", "phosphatidylcholine", "CHEBI:37739", "C[N+](C)(C)CCOP(~O)(~O)" + GLYC_SN3, "A 1,2-diacylglycerol 3-phosphocholine.")
sm("diacyl_sn_glycero_3_phosphocholine", "CHEBI:57643", "1,2-diacyl-sn-glycero-3-phosphocholine", "CHEBI:64482",
   "[#6]C(=O)OC[C@H](COP(~O)(~O)OCC[N+](C)(C)C)OC(=O)[#6]", "A phosphatidylcholine with sn-glycerol 3-phosphate stereochemistry.")
sm("phosphatidylethanolamine", "CHEBI:16038", "phosphatidylethanolamine", "CHEBI:37739", "[NX3,NX4H1+,NX4H2+,NX4H3+][CH2][CH2]OP(~O)(~O)" + GLYC_SN3, "A 1,2-diacylglycerol 3-phosphoethanolamine, including N-methyl and N-acyl ethanolamine head groups (not choline).")
sm("phosphatidyl_l_serine", "CHEBI:18303", "phosphatidyl-L-serine", "CHEBI:37739", "[#6][OX2]C[CH1]([OX2][#6])COP(~O)(~O)OC[C@H]([NX3H2,NX4H3+])C(=O)[OX2H1,OX1-]", "A 1,2-diacylglycerol 3-phospho-L-serine.")
sm("glycerophosphocholine_lipid", "chemrof:GlycerophosphocholineLipid", "glycerophosphocholine lipid", "CHEBI:37739", "C[N+](C)(C)CCOP(~O)(~O)OC[CH1]([OX2])C[OX2]", "A glycerophospholipid with a phosphocholine head group. Helper genus.")
gc("lysophosphatidylcholine", "CHEBI:60479", "lysophosphatidylcholine", "chemrof:GlycerophosphocholineLipid", "chemrof:CarboxylicEsterGroup", 1, 1, "A glycerophosphocholine with exactly one acyl ester.")

# ---- amino acids
gc("amino_acid", "CHEBI:33709", "amino acid", "CHEBI:33575", "chemrof:AminoGroup", 1, None, "A carboxylic acid that contains at least one amino group.")
sm("alpha_amino_acid", "CHEBI:33704", "alpha-amino acid", "CHEBI:33709", "[NX3;!$(N[#6]=[O,S,N])][CX4][CX3](=O)[OX2H1]", "An amino acid with an amino group on the carbon alpha to a carboxy group.")
sm("l_alpha_amino_acid", "CHEBI:15705", "L-alpha-amino acid", "CHEBI:33704", "[#6][C@H]([NX3;!$(N[#6]=[O,S,N])])C(=O)[OX2H1]", "An alpha-amino acid with L configuration at the alpha carbon (written geometrically, so L-cysteine is included despite being R).")
an("amino_acid_anion", "CHEBI:37022", "amino-acid anion", "CHEBI:33709", "The conjugate base of an amino acid.")
an("alpha_amino_acid_anion", "CHEBI:33558", "alpha-amino-acid anion", "CHEBI:33704", "The conjugate base of an alpha-amino acid.")
ca("amino_acid_cation", "CHEBI:33703", "amino-acid cation", "CHEBI:33709", "The conjugate acid of an amino acid.")
ca("alpha_amino_acid_cation", "CHEBI:33719", "alpha-amino-acid cation", "CHEBI:33704", "The conjugate acid of an alpha-amino acid.")
zw("amino_acid_zwitterion", "CHEBI:35238", "amino-acid zwitterion", "CHEBI:33709", "The zwitterionic tautomer of an amino acid.")
zw("alpha_amino_acid_zwitterion", "CHEBI:78608", "alpha-amino-acid zwitterion", "CHEBI:33704", "The zwitterionic tautomer of an alpha-amino acid.")
zw("l_alpha_amino_acid_zwitterion", "CHEBI:59869", "L-alpha-amino acid zwitterion", "CHEBI:15705", "The zwitterionic tautomer of an L-alpha-amino acid.")
ix("aromatic_amino_acid", "CHEBI:33856", "aromatic amino acid", ["CHEBI:33709", "CHEBI:33655"], "An amino acid that is also an aromatic compound.")
sm("alpha_amino_acid_ester", "CHEBI:46874", "alpha-amino acid ester", "CHEBI:33308", "[NX3;!$(N[#6]=[O,S,N])][CX4][CX3](=O)[OX2][#6]", "A carboxylic ester of an alpha-amino acid.")

# ---- carbohydrates
sm("aldose_unit", "chemrof:AldoseUnit", "aldose unit", ORG,
   "[$([CH1](=O)[CX4H1][OX2H1]),$([CX4H1;R]([OX2H1])([OX2;R][CX4;R])[CX4H1;R][OX2H1])]",
   "A polyhydroxy aldehyde (open-chain) or cyclic hemiacetal motif: an aldehyde or hemiacetal CH next to a CH(OH). Helper.")
sm("ketose_unit", "chemrof:KetoseUnit", "ketose unit", ORG,
   "[$([CX3;!R](=O)([CX4][OX2H1])[CX4][OX2H1]),$([CX4H0;R]([OX2H1])([OX2;R][CX4;R])([CX4;!R][OX2])[CX4H1;R][OX2H1])]",
   "A polyhydroxy ketone (open-chain, carbonyl flanked by two hydroxylated carbons) or cyclic hemiketal motif. Helper.")
un("aldose_or_ketose", "chemrof:AldoseOrKetose", "aldose or ketose unit", ["chemrof:AldoseUnit", "chemrof:KetoseUnit"], "A compound containing an aldose or ketose unit. Helper genus.")
df("monosaccharide", "CHEBI:35381", "monosaccharide", "chemrof:AldoseOrKetose",
   [R("chemrof:ring_count", 0, 1), R("chemrof:carbon_atom_count", 3, 9), R("chemrof:heteroatom_count", 2, 9)],
   "A single aldose or ketose unit: at most one ring, 3 to 9 carbons, and only the heteroatoms of one sugar.")
ix("aldose", "CHEBI:15693", "aldose", ["CHEBI:35381", "chemrof:AldoseUnit"], "A monosaccharide that is a polyhydroxy aldehyde or its cyclic hemiacetal.")
ix("ketose", "CHEBI:24978", "ketose", ["CHEBI:35381", "chemrof:KetoseUnit"], "A monosaccharide that is a polyhydroxy ketone or its cyclic hemiketal.")
rr("hexose", "CHEBI:18133", "hexose", "CHEBI:35381", "chemrof:carbon_atom_count", 6, 6, "A monosaccharide with six carbon atoms.")
rr("pentose", "CHEBI:25901", "pentose", "CHEBI:35381", "chemrof:carbon_atom_count", 5, 5, "A monosaccharide with five carbon atoms.")
ix("aldohexose", "CHEBI:33917", "aldohexose", ["CHEBI:15693", "CHEBI:18133"], "A hexose that is an aldose.")
ix("aldopentose", "CHEBI:33916", "aldopentose", ["CHEBI:15693", "CHEBI:25901"], "A pentose that is an aldose.")
ix("ketohexose", "CHEBI:24973", "ketohexose", ["CHEBI:24978", "CHEBI:18133"], "A hexose that is a ketose.")
sm("glycoside", "CHEBI:24400", "glycoside", ORG, "[#6][OX2,NX3,SX2;!R][CX4;R]([#1,#6])[OX2;R][CX4;R]", "A compound in which a sugar ring's anomeric carbon is bonded through O, N or S to another group.")
sm("glucoside", "CHEBI:24278", "glucoside", "CHEBI:24400", "[#6][OX2]C1OC(C[OX2])C([OX2])C([OX2])C1[OX2]", "A glycoside in which the glycosyl group is a glucopyranosyl group (any stereo).")
sm("beta_d_glucoside", "CHEBI:22798", "beta-D-glucoside", "CHEBI:24278", "[#6][OX2][C@@H]1O[C@H](C[OX2])[C@@H]([OX2])[C@H]([OX2])[C@H]1[OX2]", "A glucoside with a beta-D-glucopyranosyl group.")

# ---- nucleosides and nucleotides
sm("pentofuranosyl_nucleobase", "chemrof:NucleobasePentofuranoside", "nucleobase pentofuranoside", ORG,
   "[n,N;R][CH1;R]1O[CX4]([#6])[CX4][CX4]1", "A furanose ring (with a C4' carbon substituent) N-glycosidically linked at C1' to a ring nitrogen. Helper genus for nucleosides and nucleotides.")
gc("nucleoside", "CHEBI:33838", "nucleoside", "chemrof:NucleobasePentofuranoside", "chemrof:PhosphoGroup", 0, 0, "A nucleobase pentofuranoside with no phosphate.")
sm("ribonucleoside", "CHEBI:18254", "ribonucleoside", "CHEBI:33838", "[n,N;R][CH1]1O[CH1][CH1][CH1]1[OX2]", "A nucleoside whose sugar carries a 2'-oxygen (ribose).")
sm("deoxyribonucleoside", "CHEBI:23636", "deoxyribonucleoside", "CHEBI:33838", "[n,N;R][CH1]1O[CX4][CX4][CH2]1", "A nucleoside whose sugar is 2'-deoxy (including 2',3'-dideoxy).")
sm("purine_nucleoside", "CHEBI:26394", "purine nucleoside", "CHEBI:33838", "[CH1]1(" + PURINE_N9 + ")O[CH1][CH1,CH2][CH1,CH2]1", "A nucleoside whose base is a purine attached at N9.")
sm("pyrimidine_nucleoside", "CHEBI:26440", "pyrimidine nucleoside", "CHEBI:33838", "[CH1]1(" + PYRIMIDINE_N1 + ")O[CH1][CH1,CH2][CH1,CH2]1", "A nucleoside whose base is a pyrimidine attached at N1.")
ix("purine_ribonucleoside", "CHEBI:26399", "purine ribonucleoside", ["CHEBI:26394", "CHEBI:18254"], "A purine nucleoside that is a ribonucleoside.")
gc("nucleotide", "CHEBI:36976", "nucleotide", "chemrof:NucleobasePentofuranoside", "chemrof:PhosphoGroup", 1, None, "A nucleobase pentofuranoside carrying one or more phosphate groups.")
sm("nucleoside_5_monophosphate", "CHEBI:17188", "nucleoside 5'-monophosphate", "CHEBI:36976", "[n,N;R][CH1]1O[CH1](COP(=O)([OX2H1])[OX2H1])[CH1,CH2][CH1,CH2]1", "A nucleotide with a single phosphate (free acid form) on the 5' oxygen.")
sm("ribonucleoside_5_triphosphate", "CHEBI:37076", "ribonucleoside 5'-triphosphate", "CHEBI:36976", "[n,N;R][CH1]1O[CH1](COP(=O)([OX2H1])OP(=O)([OX2H1])OP(=O)([OX2H1])[OX2H1])[CH1][CH1]1[OX2]", "A ribonucleotide carrying a triphosphate (free acid form) on the 5' oxygen.")
sm("ribonucleotide", "CHEBI:26561", "ribonucleotide", "CHEBI:36976", "[n,N;R][CH1]1O[CH1][CH1][CH1]1[OX2]", "A nucleotide whose sugar carries a 2'-oxygen (ribose).")
sm("deoxyribonucleotide", "CHEBI:4431", "deoxyribonucleotide", "CHEBI:36976", "[n,N;R][CH1]1O[CX4][CX4][CH2]1", "A nucleotide whose sugar is 2'-deoxy.")

# ---- steroids
sm("steroid", "CHEBI:35341", "steroid", ORG, STEROID, "A compound with a cyclopenta[a]phenanthrene (gonane) carbon skeleton, at any level of saturation.")
sm("3_hydroxy_steroid", "CHEBI:36834", "3-hydroxy steroid", "CHEBI:35341", "[OX2H1]" + STEROID, "A steroid with a hydroxy group at position 3.")
sm("3_oxo_steroid", "CHEBI:47788", "3-oxo steroid", "CHEBI:35341", "[OX1]=" + STEROID, "A steroid with an oxo group at position 3.")
rr("c19_steroid", "CHEBI:131621", "C19-steroid", "CHEBI:35341", "chemrof:carbon_atom_count", 19, 19, "A steroid with 19 carbon atoms.")
rr("c21_steroid", "CHEBI:61313", "C21-steroid", "CHEBI:35341", "chemrof:carbon_atom_count", 21, 21, "A steroid with 21 carbon atoms.")
rr("c27_steroid", "CHEBI:131619", "C27-steroid", "CHEBI:35341", "chemrof:carbon_atom_count", 27, 27, "A steroid with 27 carbon atoms.")
df("sterol", "CHEBI:15889", "sterol", "CHEBI:36834", [R("chemrof:carbon_atom_count", 27, 30), R("chemrof:heteroatom_count", 1, 1)], "A 3-hydroxy steroid with a cholestane-like C27-C30 skeleton and no other heteroatoms.")
df("bile_acid", "CHEBI:3098", "bile acid", "CHEBI:35341", [C("CHEBI:46883", 1, 1), R("chemrof:carbon_atom_count", 24, 27)], "A steroid monocarboxylic acid with a C24 to C27 cholanic or cholestanoic skeleton.")

# ---- terpenoids (limits)
df("monoterpene", "CHEBI:35187", "monoterpene", "CHEBI:24632", [R("chemrof:carbon_atom_count", 10, 10)], "A C10 hydrocarbon (approximation: the isoprene-unit origin is not expressible as a structural property).")
df("sesquiterpene", "CHEBI:35189", "sesquiterpene", "CHEBI:24632", [R("chemrof:carbon_atom_count", 15, 15)], "A C15 hydrocarbon (approximation: the isoprene-unit origin is not expressible as a structural property).")
df("tetraterpenoid", "CHEBI:26935", "tetraterpenoid", ORG, [R("chemrof:carbon_atom_count", 40, 40), R("chemrof:carbon_carbon_double_bond_count", 7, None)], "A C40 polyene (approximation of a terpenoid built from eight isoprene units).")
df("monoterpenoid", "CHEBI:25409", "monoterpenoid", ORG, [R("chemrof:carbon_atom_count", 10, 10), R("chemrof:aromatic_ring_count", 0, 1)], "A C10 compound (approximation; ChEBI's definition is biogenetic - derived from a monoterpene, possibly with rearranged or lost carbons).")

OUT.mkdir(parents=True, exist_ok=True)
for meta, fname, d in D:
    d = {k: v for k, v in d.items() if v is not None}
    path = OUT / f"{meta}-{fname}.yaml"
    path.write_text(yaml.safe_dump(d, sort_keys=False, allow_unicode=True, width=1000))
print(len(D), "definitions")
