# Negative Results and Unsupported Claims

## Audited negative or boundary evidence

| Evidence | Observation | Consequence |
|---|---|---|
| P0010 | FormalAlign relies mainly on synthetic perturbations; code revision lacks core training/eval | do not claim natural-error generalization |
| P0011 | low surface consistency is dominated by non-compilation; BEq+ is incomplete | separate API failure from semantic drift |
| P0035 | DRIFTBench count mismatch and no working download observed | do not make benchmark availability a premise |
| P0028 | no split; universally failed items and two-person review expose library/spec limits | treat failure as possible library absence, not model weakness |
| P0036 | feedback recovers TO but creates SO; judges disagree | compiler success is not faithfulness |
| P0041 | random seed split and withheld/unclear diagnosis fields | use source-group split before quoting generalization |
| P0001 | novel-premise success drops sharply | static retrieval does not solve distribution shift |
| P0037 | retrieval harms low-dependency MiniF2F | top-k context is not monotone |
| P0012 | graph transfer is negative on chained MPR | graph expansion needs task-specific routing |
| P0015 | agents rarely detect not-merge-ready snapshots | repository access is not review competence |
| P0016/P0017 | feedback/search/memory gains are budget-confounded | require matched causal ablations |
| P0018 | dummy unit-distance model passes CI | semantic source audit is mandatory |
| P0039 | oracle context is not a learned retriever and full context truncates | report retrieval quality separately |

## Claims explicitly not adopted

The following are not treated as established: that a multi-agent topology beats a single agent at equal budget; that a higher nDCG necessarily improves repository proof success; that `sorry`-free or zero-error projects are source-faithful; that historical merge labels are pure technical quality; that FormalRx/BPF labels are certificates; or that any metadata-only second-tier paper supplies a baseline number.

## Research value of failure

These failures motivate the three pilots: typed representation tests whether API errors can be reduced without semantic turnover; adaptive retrieval tests whether context decisions are the bottleneck; and AgentEvalLean tests whether architecture effects survive strict budget matching. A null result is publishable only if the manifest, controls and trajectories are released.
