# Credits

ChEMROF is developed in the [chemkg](https://github.com/chemkg) GitHub
organisation. The contributors are listed in the repository's
[commit history](https://github.com/chemkg/chemrof/graphs/contributors).

It builds on:

- [LinkML](https://linkml.io/linkml), the schema language and generators;
  [linkml-owl](https://linkml.io/linkml-owl) for OWL output;
- [RDKit](https://www.rdkit.org/) for parsing structures, SMARTS matching and
  computed properties;
- [ChEBI](https://www.ebi.ac.uk/chebi/) for identifiers, names, structures and
  the classification that the grouping definitions are tested against;
- [Rhea](https://www.rhea-db.org/) for the pH 7.3 mapping (CC BY 4.0; release 143
  is cached in `external/rhea/`);
- [ClassyFire and ChemOnt](https://doi.org/10.1186/s13321-016-0174-y) for the
  `chemont` enricher;
- [PubChem](https://pubchem.ncbi.nlm.nih.gov/), openclatura, Orthonym and NISPO
  for names, and [eQuilibrator](https://equilibrator.weizmann.ac.il/) for
  thermodynamic estimates.

Literature that ChEMROF draws on is listed in the [References](background/references.md).
