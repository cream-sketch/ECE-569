# ECE 569 — Pauli-Based QEC Simulation

Course project repository for **CSC/ECE 569 Quantum Computing**.

## Project

**QEC Simulation-(3) Pauli-Based Computation — T-State Injection and Resource Estimation**

Team members: Yongxiang Lyu, Sheng Chen, and Zhuozi Xie.

This project intentionally focuses on two concrete problems at the stabilizer/non-Clifford boundary:

1. implement and validate T-state preparation / magic-state injection;
2. estimate the distillation resources needed to supply the T states required by a Clifford+T circuit.

The baseline resource model uses 15-to-1 T-state distillation and reports required rounds, output error, and raw-state demand as functions of T-count and target fidelity.

## Proposal

See [proposal.md](proposal.md) for the focused project proposal.

## Weeks 1 and 2

See [Week 1 reading notes](week1_notes.md) for PBC, T-state injection, encoded magic-state preparation, and 15-to-1 distillation.

The Week 2 experiment uses a two-qubit injection circuit to test the T gate on a single data qubit. The ideal statevector run compares each corrected measurement branch with a direct T gate. The Aer density-matrix run reports output infidelity with a configurable ancilla phase-flip probability `p_raw`. Use `--ibm-noise` to also include calibration-derived gate and readout noise from the local `FakeManilaV2` snapshot. This noise also applies to the compiled data and ancilla preparation gates.

With ideal injection operations, the ancilla phase error propagates to the data as a Z error. At `p_raw=0.01`, the expected output infidelity is `0.01` for `|+>` and `|->` and zero for `|0>` and `|1>`. The device-noise column reports the combined effect of the resource and the modeled operations. With 4096 shots and seed 42, the `|+>` output infidelity was about `0.0204` with the Manila model at `p_raw=0` and `0.0300` at `p_raw=0.01`.

From the repository root, run these commands with Python 3.11.

```sh
python -m pip install -r requirements.txt
python -m unittest -v
python run_injection.py --ibm-noise --p-raw 0 0.01
```
