# Extracted Paper Figures

## Figure 1，page 3，method，confidence=low

![Figure 1 gives an overview of the LEANHAMMER pipeline. In addition to LEANPREMISE itself,LEANHAMMER is built upon Aes...](figures/figure-1-p003.png)

*Figure 1 gives an overview of the LEANHAMMER pipeline. In addition to LEANPREMISE itself,LEANHAMMER is built upon Aesop, Lean-auto, and Duper. Aesop is a highly extensible proofsearch tool that can be augmented with new proof search rules and procedures. Lean-auto is atranslation tool that does not search for proofs itself, but instead translates dependently typed Leangoals into higher-order logic problems which can be solved by external automatic theorem proverssuch as Zipperposition. Finally, Duper is a less powerful but proof-producing proof search toolwhich implements many of the techniques found in automatic theorem provers, and is therefore wellsuited to rediscovering and verifying proofs found by external automatic theorem provers.*

## Figure 1，page 4，method，confidence=high

![Figure 1: Overview of the LEANHAMMER pipeline. Phases that can neither fail nor produce aterminal proof are green, ph...](figures/figure-1-p004.png)

*Figure 1: Overview of the LEANHAMMER pipeline. Phases that can neither fail nor produce aterminal proof are green, phases that can fail but cannot produce a terminal proof are yellow, andphases that can produce a terminal proof are blue. Black solid arrows indicate control flow, whilered dashed arrows indicate the transfer of information between phases.*

## Figure 2，page 18，near-related-section，confidence=high

![Figure 2: Analysis of proof rate and execution speed in different settings.](figures/figure-2-p018.png)

*Figure 2: Analysis of proof rate and execution speed in different settings.*

## Figure 3，page 19，near-related-section，confidence=high

![Figure 3: Proof rate on Mathlib-valid by number of retrieved premises under full setting.](figures/figure-3-p019.png)

*Figure 3: Proof rate on Mathlib-valid by number of retrieved premises under full setting.*

## Figure 4，page 19，background，confidence=high

![Figure 4: Analysis of theorem statistics by difficulty, on Mathlib-test with the full setting, depend-ing on if the t...](figures/figure-4-p019.png)

*Figure 4: Analysis of theorem statistics by difficulty, on Mathlib-test with the full setting, depend-ing on if the theorem was proven.*
