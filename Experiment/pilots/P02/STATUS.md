status: DEFERRED
contract: Experiment/pilots/P02/EXPERIMENT_CONTRACT.yaml
last_update: 2026-07-17
decision: "Deferred. Retrieval and repository repair start only after P00 exposes stable identifier or API-mapping failures. No model calls have run."
blocking_checks:
  - SorryDB split and task checksum verification
  - per-task repository/toolchain build
  - local index hash
  - exact model endpoint metadata
