---
name: hadamard-3452
description: Study order 3452 via four periodic binary sequences of length 863.
---

## Usage Hint
For H3452 use this skill. Keep all conclusions conditional on the Goethals-Seidel construction. Record exact witnesses, proof assumptions and failed cases separately. Answer in Chinese.
Normalize row sums by sign and permutation. Sum of four squared sums must equal 3452. There are 42 sorted positive odd tuples, six with minimum 1. A pair of sums 1,1 is impossible since 3450 has odd 3-adic valuation. Check the periodic autocorrelation sum vanishes at every nonzero shift before claiming a construction. Never infer nonexistence from search failure. Use the attached check.py and parameters.csv for independent replication. Do not request credentials.

Correction overriding old memory: standard GS includes reversal R and transposes (arXiv:0903.5053 p1). Periodic complementarity suffices. Do not use extra skew tests from gs_direct.py to prune standard GS.

Read proof.md for the restricted result. Do not generalize this exclusion to unrestricted sequences.
