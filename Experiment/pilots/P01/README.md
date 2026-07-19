# P01: Typed Sketch Pilot

This pilot tests a representation hypothesis, not a new general autoformalizer. It uses the exact Lean-GAP v7 environment and compares raw text, grammar-constrained text, a SAF-style typed JSON IR and typed holes under one fixed model and budget. The contract is the gate; no result is valid until checksums, split and environment build are recorded.

Run order: preflight five items, freeze prompt/model metadata, run all conditions on the same item IDs, then perform the blind semantic audit before looking at aggregate results.
