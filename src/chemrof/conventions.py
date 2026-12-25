"""Class membership conventions: open questions about ChEBI's classes, as named settings.

Each convention is a question that a class's text and a structure do not settle, with a
fixed set of options. The option in force is chosen in the ``conventions:`` section of
``config.yaml``. Reviewed labels record an answer for every option, so changing a setting
re-derives the labels without a new review (see :func:`chemrof.reviewed_labels.resolve`).

>>> ConventionSettings().selected("CHARGE_STATE")
'recorded_scope'
>>> ConventionSettings(charge="agnostic").selected("CHARGE_STATE")
'agnostic'
>>> ConventionSettings(charge="no_such_option")
Traceback (most recent call last):
...
ValueError: charge: no_such_option is not one of ['recorded_scope', 'follow_source_split', 'agnostic']

The canonical tautomer keeps stereochemistry, so a verdict cannot change for that reason alone:

>>> canonical_tautomer("OC(=CC(=O)C)C", TautomerSettings())
'CC(=O)CC(C)=O'
>>> canonical_tautomer("C[C@H](N)C(=O)O", TautomerSettings())
'C[C@H](N)C(=O)O'
"""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path

import yaml
from rdkit import Chem
from rdkit.Chem.MolStandardize import rdMolStandardize

DEFAULT_CONFIG = Path("config.yaml")

#: setting -> (key used in reviewed labels, {option: rule shown to reviewers}). The first option is the default.
CONVENTIONS: dict[str, tuple[str, dict[str, str]]] = {
    "charge": ("CHARGE_STATE", {
        # the class's recorded charge scope decides (src/data/charge_scope/), and the structure is judged as for "agnostic"
        "recorded_scope": "Decide from the class's name and definition which charge forms it covers (neutral, anion, cation, zwitterion, "
                          "permanently charged), and exclude the others. Neutral means no ion made by gaining or losing a proton and no "
                          "zwitterion; whether ions that no proton transfer can neutralise count is decided for each class.",
        "follow_source_split": "ChEBI keeps neutral compounds, anions, cations and zwitterions in separate classes. A class named or "
                               "defined for the neutral compound excludes species with a net charge; a class named for an ion excludes "
                               "the neutral form, zwitterions and other charge states. Only a class whose name or text covers entities "
                               "of any charge (such as 'X molecular entity', or a complex) takes them all.",
        "agnostic": "Protonation state and net charge are ignored: judge the species as if it were in the state the class describes.",
    }),
    "derivative": ("DERIVATIVE_SCOPE", {
        "keep_group_or_skeleton": "A derivative belongs only if it keeps the group or skeleton the class is named for, intact. If that group "
                                  "is masked, replaced or lost, it is out.",
        "include_derivatives": "Any derivative formally obtained from a member belongs.",
    }),
    "fused_rings": ("FUSED_OR_EMBEDDED", {
        "count_unless_excluded": "A ring or group counts when it is fused into, or embedded in, something larger, unless the class text or "
                                 "name says otherwise.",
        "standalone_only": "A ring or group counts only when it is not fused into a larger ring system or polymer.",
    }),
    "salts_and_mixtures": ("SALT_OR_MIXTURE", {
        # the class's recorded salt scope decides (src/data/charge_scope/salts.tsv), and its component is judged as for "include_by_component"
        "recorded_scope": "Decide from the class's name and definition whether a salt, solvate or mixture is a member because its main component would be.",
        "exclude": "A salt, solvate, co-crystal or mixture has its components as parts and is not a member of their classes. It "
                   "belongs only to a class that is itself about salts, mixtures or entities of any composition.",
        "include_by_component": "A salt, solvate or mixture belongs if its main organic component would.",
    }),
    "text_vs_name": ("TEXT_VS_NAME", {
        "text": "Where the text definition and the class name or parents disagree, the class's own text definition decides.",
        "name": "Where the text definition and the class name or parents disagree, the usual meaning of the name decides.",
    }),
    "tautomer": ("TAUTOMER_OR_DRAWING", {
        "canonical": "Judge the structure given as canonical_tautomer, exactly as drawn there, and ignore the original drawing.",
        "as_drawn": "Judge the structure in smiles exactly as drawn.",
    }),
    "origin_or_use": ("ORIGIN_OR_USE", {
        "separate_track": "",  # not judged: left out of the structural score
        "structural_proxy": "Ignore origin and use, and judge whether the structure is of the type the class describes.",
    }),
}
KEYS = {key: setting for setting, (key, _) in CONVENTIONS.items()}

#: Options that are not asked as open questions: they are worked out from the recorded scope.
DERIVED_OPTIONS = {("charge", "recorded_scope"), ("salts_and_mixtures", "recorded_scope")}


class TautomerSettings:
    """Parameters of the fixed canonicaliser."""

    def __init__(self, max_tautomers: int = 200, max_transforms: int = 200, max_heavy_atoms: int = 120):
        self.max_tautomers, self.max_transforms, self.max_heavy_atoms = max_tautomers, max_transforms, max_heavy_atoms


class ConventionSettings:
    """The option in force for each convention."""

    def __init__(self, tautomer_canonicaliser: dict | None = None, **chosen: str):
        unknown = set(chosen) - set(CONVENTIONS)
        if unknown:
            raise ValueError(f"unknown conventions: {sorted(unknown)}")
        self.options = {setting: chosen.get(setting, next(iter(options))) for setting, (_, options) in CONVENTIONS.items()}
        for setting, option in self.options.items():
            if option not in CONVENTIONS[setting][1]:
                raise ValueError(f"{setting}: {option} is not one of {list(CONVENTIONS[setting][1])}")
        self.tautomer_canonicaliser = TautomerSettings(**(tautomer_canonicaliser or {}))

    @classmethod
    def load(cls, path: Path = DEFAULT_CONFIG) -> "ConventionSettings":
        return cls(**yaml.safe_load(Path(path).read_text()).get("conventions", {}))

    def selected(self, key: str) -> str:
        """The option in force for a reviewed-label convention key."""
        return self.options[KEYS[key]]

    def rules(self) -> list[str]:
        """The rules in force, in words."""
        return [rule for setting, option in self.options.items() if (rule := CONVENTIONS[setting][1][option])]


@lru_cache(maxsize=None)
def _enumerator(max_tautomers: int, max_transforms: int) -> rdMolStandardize.TautomerEnumerator:
    params = rdMolStandardize.CleanupParameters()
    params.maxTautomers, params.maxTransforms = max_tautomers, max_transforms
    params.tautomerRemoveSp3Stereo = params.tautomerRemoveBondStereo = False
    return rdMolStandardize.TautomerEnumerator(params)


def canonical_tautomer(smiles: str, settings: TautomerSettings) -> str:
    """SMILES of RDKit's canonical tautomer. Molecules above ``max_heavy_atoms`` are returned as drawn.

    So are those with a hydrogen written as an atom (deuterium, for example): the canonicaliser
    moves double bonds but not such atoms, which leaves impossible valences.

    >>> canonical_tautomer("OC=C", TautomerSettings()), canonical_tautomer("[2H]OC(C)=O", TautomerSettings())
    ('CC=O', '[2H]OC(C)=O')
    """
    mol = Chem.MolFromSmiles(smiles)
    if mol.GetNumHeavyAtoms() > settings.max_heavy_atoms or any(a.GetAtomicNum() == 1 for a in mol.GetAtoms()):
        return Chem.MolToSmiles(mol)
    return Chem.MolToSmiles(_enumerator(settings.max_tautomers, settings.max_transforms).Canonicalize(mol))
