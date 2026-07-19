# Extracted Paper Figures

## Figure 1，page 2，near-related-section，confidence=high

![Figure 1: Our Lean Refactor can be controlled to refac-tor Lean proofs for multiple objectives: proof length,compilat...](figures/figure-1-p002.png)

*Figure 1: Our Lean Refactor can be controlled to refac-tor Lean proofs for multiple objectives: proof length,compilation time cost, and compatibility across Leanversions.*

## Figure 2，page 2，near-related-section，confidence=high

![Figure 2: Weak correlation between prooflength and compilation time. Token lengthfails to predict compilation cost be...](figures/figure-2-p002.png)

*Figure 2: Weak correlation between prooflength and compilation time. Token lengthfails to predict compilation cost because ofshort, heavy tactics, a factor often overlookedin previous Lean refactoring research.*

## Figure 3，page 3，near-related-section，confidence=high

![Figure 3: Knowledge cutoff lag in LLMs: Most LLMsmisalign with Lean/Mathlib versions due to static knowl-edge cutoff.](figures/figure-3-p003.png)

*Figure 3: Knowledge cutoff lag in LLMs: Most LLMsmisalign with Lean/Mathlib versions due to static knowl-edge cutoff.*

## Figure 4，page 4，method，confidence=high

![Figure 4: Overview of Lean Refactor framework. 1. We first summarize raw long-short proof pairs sourcedfrom diverse L...](figures/figure-4-p004.png)

*Figure 4: Overview of Lean Refactor framework. 1. We first summarize raw long-short proof pairs sourcedfrom diverse Lean code sources into well-structured reusable strategies, and more importantly, we annotate eachstrategy with code refactoring metadata, including compilation time cost and version compatibility (Section 3.1).2. We then train a strategy retrieval model that maps Lean code (that can be potentially optimized) to one or morerefactoring strategies, with multi-objective re-rank and filtering (Section 3.2). 3. Finally, we design an agentworkflow that intelligently plans refactoring, generates shortened proofs, and debugs (Section 3.3). Componentsin our agent workflow (planner, refactor, debugger) are frontier LLMs.• Version compatibility. For all non-Mathlib pairs (Mathlib is locked to its toolchain), we recompileeach shortened proof under three additional Lean toolchains beyond the original v4.24.0: v4.14.0,v4.16.0, and v4.22.0. A strategy’s compatibility set is the intersection of toolchains under whichall of its shortened proofs continue to compile, certifying that the transformation is robust acrossthe interval rather than merely syntactically plausible in a single snapshot. This metadata is whatmakes the bank version-aware at inference time (Section 3.2) and is the primary lever by which wemitigate the misalignment between the LLM’s training cutoff and Lean/Mathlib release cycles.*

## Figure 5，page 5，near-related-section，confidence=high

![Figure 5: Multi-objective Lean proof refactoring. A single strategy bank adapts to diverse user objectives atinferenc...](figures/figure-5-p005.png)

*Figure 5: Multi-objective Lean proof refactoring. A single strategy bank adapts to diverse user objectives atinference without retraining. Top: for shortest proofs, top-K strategies by cosine similarity are used directly.Middle: to balance faster compilation, candidates are reranked by annotated compile-cost reduction. Bottom: fora target toolchain (e.g., v4.16.0), incompatible strategies are filtered out. The agent outputs (right) reflect thesedistinct trade-offs. Metadata-driven objectives are fully composable and easily extensible to new criteria.*

## Figure 6，page 22，experiments，confidence=high

![Figure 6: Distribution of original proof lengths across three competition style evaluation sets (miniF2F,PutnamBench,...](figures/figure-6-p022.png)

*Figure 6: Distribution of original proof lengths across three competition style evaluation sets (miniF2F,PutnamBench, Putnam 2025).*

## Figure 7，page 22，experiments，confidence=high

![Figure 7: Distribution of original proof lengths across four research-level evaluation sets (Analysis, FLT, PFR,PhysL...](figures/figure-7-p022.png)

*Figure 7: Distribution of original proof lengths across four research-level evaluation sets (Analysis, FLT, PFR,PhysLean).*

## Figure 8，page 33，experiments，confidence=high

![Figure 8: Average relative length reduction across research-level datasets over successive API calls. Wecompare the b...](figures/figure-8-p033.png)

*Figure 8: Average relative length reduction across research-level datasets over successive API calls. Wecompare the base agent against our proposed Lean Refactor agent, alongside ablation variants (without retrievaland with random sampling). The Lean Refactor agent converges to a higher relative reduction compared to allother variants.*

## Figure 9，page 33，experiments，confidence=high

![Figure 9: Average relative length reduction across competition-style datasets over successive API calls. Wecompare th...](figures/figure-9-p033.png)

*Figure 9: Average relative length reduction across competition-style datasets over successive API calls. Wecompare the base agent against our proposed Lean Refactor agent, alongside ablation variants (without retrievaland with random sampling). The Lean Refactor agent converges to a higher relative reduction compared to allother variants.*
