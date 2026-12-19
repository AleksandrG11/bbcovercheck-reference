# BB-CoverCheck reference verifier

A small, standard-library Python tool for validating cyclic binary CSS quantum code descriptions. It constructs the check matrices, verifies commutation, computes the logical dimension using GF(2) elimination, and checks X/Z logical witnesses. This is a reference checker and teaching fixture, not a novel code claim or a substitute for a distance solver.

## Run
Python 3.10 or newer; no third-party runtime dependencies.

```sh
PYTHONPATH=src python3 -m unittest discover -s tests -v
PYTHONPATH=src python3 -m bbcovercheck_reference fixtures/n210_k10.json
PYTHONPATH=src python3 -m bbcovercheck_reference fixtures/n210_k14.json
```

Input: `m`, `A` and `B` (three distinct cyclic terms each), optional `expected_k` and an optional X or Z logical witness with indices in 0..2m-1. The output records binary ranks, commutation, computed k, witness validity and an upper bound on distance if a valid witness is present. The lower-bound field is always null. Exit 0 means checks passed, 1 means a mismatch or invalid witness, and 2 signifies malformed input. Limit m ≤ 450 in this version.

## Reference fixtures
| Physical qubits | Logical qubits | Witness upper bound | Status |
|---:|---:|---:|---|
| 210 | 10 | 16 | Equivalent to an existing upstream code; known reference fixture |
| 210 | 14 | 12 | Local test fixture; novelty not established |

All 11 tests passed on macOS and Windows using the same source/fixture set; negative tests reject erroneous parameters, a damaged witness, and a stabilizer mistakenly presented as logical. Independent lower-bound attempts timed out. No exact distance or quantum hardware execution is claimed.

## Why this exists
Existing tools such as [qLDPC](https://qldpc.readthedocs.io/) and [QDistRnd](https://qec-pages.github.io/QDistRnd/) address broader quantum-code constructions and distance computation. The [Unitary Foundation qLDPC Challenge](https://github.com/unitaryfoundation/qldpc-challenge) has its own official validation process. This project provides a compact, separate checker for witness interpretation; it is not an official challenge verifier. Feedback on interoperability or test fixtures is welcome.

## Attribution and license
Project lead: Aleksandr Gaifi. AI tools assisted the development, testing, and writing. The reference fixture equivalent to the upstream code is credited in [PROVENANCE.md](PROVENANCE.md). Software released under [MIT](LICENSE).
