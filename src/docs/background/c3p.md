# C3P

C3P, the ChEBI Chemical Class Program Ontology (C3PO in the paper), is the
direct predecessor of ChEMROF's grouping definitions
([Mungall et al. 2025](references.md#mungall2025-c3p)).

- Paper: Mungall, C. J., Malik, A., Korn, D. R., Reese, J. T., O'Boyle, N. M.,
  Hastings, J. Chemical classification program synthesis using generative
  artificial intelligence. *Journal of Cheminformatics* 17, 152 (2025).
  [doi:10.1186/s13321-025-01092-3](https://doi.org/10.1186/s13321-025-01092-3);
  preprint [arXiv:2505.18470](https://arxiv.org/abs/2505.18470).
- Code: [chemkg/c3p](https://github.com/chemkg/c3p)
- Documentation: [chemkg.github.io/c3p](https://chemkg.github.io/c3p/)

## What C3P does

C3P uses large language models to write one Python program per ChEBI class. Each
program takes a SMILES string and returns a verdict with a natural-language
reason, usually by matching SMARTS patterns and computing properties with RDKit.
The programs were generated and refined against ChEBI's own members and
non-members of each class, and the collection of programs is itself a
computable model of ChEBI's class nomenclature. Compared on ChEBI, C3P
outperformed a naive SMARTS-based classifier but did not reach the accuracy of
deep-learning classifiers. Its advantages are that every verdict can be
explained and that the programs can be read and corrected by curators.

```bash
pip install c3p
c3p -x "CC1=CC=C(C=C1)C1=C(C#N)C2=NC3=CC=CC=C3N2C(N)=C1C#N"
```

## From programs to declarative definitions

Many of C3P's programs follow a few shapes: a parent class plus a substructure, a parent class plus a carbon-chain length range, a
parent class plus a count of some group, the conjugate base of another class,
and so on. ChEMROF turns each recurring shape into a **grouping metaclass**, and
each ChEBI class into an **instance** of one of them. Where C3P has a function,
ChEMROF has a few lines of YAML:

```yaml
id: CHEBI:15904
name: long-chain fatty acid
genus: CHEBI:35366            # fatty acid
differentiae:
- counted_group: chemrof:AcylChainC13
  min_value: 1
- counted_group: chemrof:AcylChainC23
  min_value: 0
  max_value: 0
```

One evaluator (`src/chemrof/grouping/evaluate.py`) interprets every metaclass,
and the named properties are computed once, in `src/chemrof/grouping/properties.py`.
The classification examples attached to each definition, positive and negative
members taken from ChEBI, play the role of C3P's evaluation data, and `chemrof check-groupings` re-runs them all.

Moving from code to data changes what can be done with a definition:

| | C3P program | ChEMROF grouping definition |
|---|---|---|
| form | Python function | instance of a LinkML class |
| validated by | running it | schema validation and running it |
| OWL | none | `EquivalentClasses` axiom for most metaclasses (all but SMARTS) |
| identity | the ChEBI ID | the ChEBI ID plus a content-based hash of the definition ([Identifier policy](../identifiers.md)) |
| comparison of two classes | run both on examples | compare the definitions; an OWL reasoner can do it for non-SMARTS classes |
| disagreements with ChEBI | reported in benchmark tables | recorded on the example and, when ChEBI looks wrong, in the [upstream findings registry](../upstream-findings.md) |

The declarative form is less expressive. C3P's free code can express anything
RDKit can compute; a grouping definition can only use the metaclasses and
properties ChEMROF implements. In the current set of definitions, every class
fits a metaclass or a combination of them (tier 1 or tier 2), and none needs
free code. Classes defined by biosynthetic origin, such as monoterpenoid, do
not fit, and neither do "derivative of" classes, because their ChEBI
definitions are not about structure alone.

C3P remains useful as a source of candidate definitions. An LLM-written program
is a reasonable first draft of a grouping definition, and its SMARTS patterns
can often be reused directly.

## Related pages

- [Classification decisions](../explanations/classification-decisions.md) explains which repeated algorithms make candidates for shared properties.
- [Grouping metaclasses](../grouping-definitions.md): the metaclasses and their OWL rendering.
- [Add a grouping definition](../how-to/add-grouping-definition.md): writing one.
- [Related formalisation work](formalisation.md): other ways of making chemical classes computable.
