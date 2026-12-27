# Classification decisions

A ChEMROF grouping definition answers a membership question about a structure.
Start with a genus and state what distinguishes the class from its parent.
For example, a chain-length range can share its genus and its carbon-counting
algorithm with several other classes. A curator can then change a boundary
without changing the algorithm for every class. Most grouping metaclasses
also render to OWL. A SMARTS match is executable in the evaluator, while
its OWL rendering records the pattern as an annotation and asserts the genus.
[Grouping metaclass reference](../grouping-definitions.md) · [Original design and coverage study](https://github.com/chemkg/chemrof/pull/109)

## Where a computation belongs

| What the class requires | How to express it |
|---|---|
| A known measurement or group count | Name the property or counted group and give its range in the definition. |
| Several conditions or alternatives | Use differentiae, an intersection or a union of named classes. Each part remains available for reuse. |
| A recurring structural measurement | Specify its inputs, units, treatment of ambiguous structures and counterexamples. Implement it once as a shared property or library predicate. Each consuming definition supplies its own threshold. |
| An exceptional algorithm | Use the library’s `FreeCode` escape hatch with a reason explaining why the available compositions are inadequate. Evaluate its effects on every consuming class. |

The evaluator implements operations such as counting, comparing a property
to a threshold, testing a genus and matching a component. Which genus to use,
which threshold defines a particular class and which forms a resource includes
are decisions about the definition. Baking those decisions into a shared
operation would silently change other classes that use it.
[Authoring guide](../how-to/add-grouping-definition.md) · [Design decision #126](https://github.com/chemkg/chemrof/issues/126)

## Two meanings of tier

The original metaclass tiers distinguish a single restriction from a composition.
The benchmark tiers describe the machinery needed to evaluate a definition.
Its **direct tier** is 1 for data using built-in operations, 2 for a named
library predicate, and 3 for a predicate using free code. A composed predicate
takes the highest tier of its parts. A union of named classes can therefore
have direct tier 1 even when a member class calls a tier 3 helper.

The **effective tier** is the highest tier reached by following the definition's
dependencies, including genera, helpers, component classes and compositions.
A library edit can change a sibling class that shares the helper. Comparing
only the edited class, or only the mean F1, can hide a swapped false positive
and false negative. A tier-only rewrite should preserve individual verdicts
for all affected targets, including targets reached before or after the edit.
[Decision and proposed checks](https://github.com/chemkg/chemrof/issues/126)
