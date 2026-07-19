# Extracted Paper Figures

## Figure 1，page 2，examples，confidence=high

![Figure 1: A hypothetical Lean 4 theorem illustrating the extraction of the graph components. (a) Thetheorem premise_e...](figures/figure-1-p002.png)

*Figure 1: A hypothetical Lean 4 theorem illustrating the extraction of the graph components. (a) Thetheorem premise_example becomes a premise node. (b) Signature hypotheses (with edges topremises Or, Not) and (c) the goal (with edges to premises And, Not) define signature dependencyedges. (d) The tactic application creates a proof-dependency edge to premise not_or. The proofstates (e.g., after the by keyword, Figure 2) become graph nodes linked to premises in their localhypotheses and goals.*

## Figure 3，page 2，near-related-section，confidence=high

![Figure 3: The updated proof state obtainedafter applying the tactic rw [←not_or].](figures/figure-3-p002.png)

*Figure 3: The updated proof state obtainedafter applying the tactic rw [←not_or].*

## Figure 2，page 2，near-related-section，confidence=high

![Figure 2: Initial proof state immediately afterby. State nodes are created for proof states.The initial state after b...](figures/figure-2-p002.png)

*Figure 2: Initial proof state immediately afterby. State nodes are created for proof states.The initial state after by (in Figure 2) is linkedto its local hypotheses ([Or, Not]) and goalpremises ([And, Not]).*
