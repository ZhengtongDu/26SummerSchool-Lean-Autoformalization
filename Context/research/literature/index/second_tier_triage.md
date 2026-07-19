# Second-Tier Metadata and Relevance Triage

Audit date: 2026-07-16. Metadata were checked against the current arXiv API. “Upgrade” means a full PDF/read-paper analysis is required before the affected project can be frozen.

| ID | Current version/status | Relevance | Upgrade criterion | Decision |
|---|---|---|---|---|
| P0013 Formal Conjectures | arXiv:2605.13171v1, 2026-05-13; 2,615 statements, 1,029 open/836 solved per abstract | P08 discovery/library-growth benchmark; P09 evolving repo | Would matter only if P08 enters top five | **Metadata only / hold** |
| P0030 Beyond the Library | arXiv:2606.31134v2, updated 2026-07-01; preprint | Direct P08/P09 research autoformalization and auxiliary-lemma prior | P09 is already no-go; P08 is reserve | **Metadata + relevance only / hold**, upgrade if P08 revived |
| P0014 Lean Refactor | arXiv:2605.20244v1, 2026-05-18 | Version-aware retrieval of refactoring strategies; direct P06/P09 collision and P05 predecessor | Changes novelty and provides version-aware baseline | **Full read complete**; artifact URL/hash remains unresolved |
| P0026 Premise Selection for a Lean Hammer | arXiv:2506.07477v2, updated 2026-02-25; public LeanPremise/LeanHammer repos | Key non-agent/symbolic baseline for P05/P10; evaluates downstream solving, not recall only | Required strongest public baseline for retrieval pilot | **Full read complete** |
| P0027 Combining Textual and Structural Information for Premise Selection in Lean | arXiv:2510.23637v2, 2025-11-28 | Direct graph/text retrieval baseline; closest to LeanSpec and P05 | Changes “structure-aware routing” novelty and baseline set | **Full read complete** |
| P0029 Construction-Verification / AMBER | arXiv:2602.01291v1, 2026-02-01 | Non-theorem constructive tasks; general models reportedly beat specialized provers | Negative result and P04/P10 external-validity benchmark, but not a top-three pilot dependency | **Metadata + negative-result triage**, upgrade only if P04 enters pilots |

## Immediate implications

- P05 has now been jointly compared against P0014/P0026/P0027 and must-read P0001/P0025/P0037/P0012; its score is conditional because P0014's promised bank artifact is not independently released.
- P08 remains reserve; P0013/P0030/MathlibLemma are sufficient to establish a high novelty bar without spending full-read budget yet.
- AMBER is valuable as an out-of-distribution validation set, not as the 72-hour primary dataset.
