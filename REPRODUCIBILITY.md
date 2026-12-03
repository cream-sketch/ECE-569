# Reproducing the Final Report

The report uses the simulation repository as its experimental source and this repository as its LaTeX source. The scripts here read the simulation files; they do not alter them or submit hardware jobs.

## Source version and provenance

The audited upload is [cream-sketch/Pauli-based-QEC-Simulation, commit `302b378e6663e54a71bacdd37a74bb46e495ebee`](https://github.com/cream-sketch/Pauli-based-QEC-Simulation/tree/302b378e6663e54a71bacdd37a74bb46e495ebee). Its project directory is named **`ECE-569-main ` with a trailing space**. Quote this directory in shell commands. Both scripts in this report accept either the simulation repository root or that project directory through `--source`.

The source [results README](https://github.com/cream-sketch/Pauli-based-QEC-Simulation/blob/302b378e6663e54a71bacdd37a74bb46e495ebee/ECE-569-main%20/result/README.md) records December 2, 2026, Python 3.12.14, and producer revision `770122e`. This is the recorded revision of the experiment-producing code. The public upload has a separate Git history beginning at `302b378e...`; these identifiers are not interchangeable. The report is tied to the accessible upload and its committed records, and does not independently authenticate the earlier revision.

The archive [`code/kingston_review_data.zip`](https://github.com/cream-sketch/Pauli-based-QEC-Simulation/blob/302b378e6663e54a71bacdd37a74bb46e495ebee/ECE-569-main%20/code/kingston_review_data.zip) contains `study.json`, the calibration snapshot, native schedules, hardware histograms, reference circuits, and recorded production data. Its Kingston calibration update time is `2026-12-02T07:53:59.000Z`.

| Report material | Primary source within the simulation project | Meaning |
|---|---|---|
| Main factory acceptance/fidelity and resource tables | `code/kingston_review_data.zip` → `study.json` | Archived full-size production runs and per-attempt costs |
| Replayed full-run Bell channels | `result/factory_channels_full.json`, `result/logs/8_review_full.log` | Committed rerun using the production shot counts and seeds; not independent replication |
| Distance-three primitive figure | `result/logical_gates.json`, `result/logs/5_gates.log` | Separate fresh estimates with 1,000,000 shots per primitive |
| Sensitivity to fresh primitive estimates | `result/factory_channels_gate_results.json`, `result/logs/7_review_gate_results.log` | 4,096-attempt rerun replacing the encoded primitive channels |
| Small-shot comparison using archived primitives | `result/factory_channels.json`, `result/logs/6_review_shots.log` | Separate 4,096-attempt run |
| Physical injection residual | `result/bell_probe_residual.json` | 4,096-shot Bell-probe diagnostic |
| Hardware-derived raw logical input | Archive → `hardware/one_round_counts.json` | X/Y/Z histograms, 1,000 shots per basis; designated syndrome-bit postselection |
| Ideal input-quality diagnostic | `scripts/verify_phase_patterns.py` using archived projected supports | New exact enumeration, not a new hardware or noisy factory run |

The primary factory results use the **archived** primitive channels in `study.json`. The fresh `logical_gates.json` estimates are used for the primitive figure and sensitivity discussion. These datasets are not pooled. “Fresh” describes the committed experiment records relative to the production archive; report preparation did not rerun the full LightStim study.

## Prepare the source and an audit environment

Run the following from this report repository. If the simulation clone already exists, omit `git clone` and set `QEC_SOURCE` to its location.

```sh
git clone https://github.com/cream-sketch/Pauli-based-QEC-Simulation.git ../Pauli-based-QEC-Simulation
git -C ../Pauli-based-QEC-Simulation checkout --detach 302b378e6663e54a71bacdd37a74bb46e495ebee
QEC_SOURCE="$(cd ../Pauli-based-QEC-Simulation && pwd)"
QEC_PROJECT="$QEC_SOURCE/ECE-569-main "
git -C "$QEC_SOURCE" rev-parse HEAD

python3.12 -m venv .venv-audit
. .venv-audit/bin/activate
python -m pip install -r "$QEC_PROJECT/requirements.txt" 'numpy>=2,<3' 'scipy>=1.14,<2' matplotlib
mkdir -p build/reproduction
```

The source pins Qiskit 2.6.2, Aer 0.18.2, IBM Runtime 0.52.0, and Stim 1.16.0. The local report-preparation audit used these versions with Python **3.12.16**, NumPy 2.5.5, and SciPy 1.18.1. This audit environment differs from the recorded production Python 3.12.14; it is not presented as the original execution environment. The factory requirements separately pin Clifft 0.7.0 and LightStim revision `2bbc8006764e4745cfd739c2e65e8e81db09ee20`.

## Deterministic checks and existing unit tests

```sh
PYTHONPATH="$QEC_PROJECT/code" python -m unittest discover \
  -s "$QEC_PROJECT/code/tests" -v > build/reproduction/unit_tests.log 2>&1

python "$QEC_PROJECT/code/kingston_stages.py" \
  --circuits build/reproduction/circuits > build/reproduction/stages.log
python "$QEC_PROJECT/code/kingston_review.py" > build/reproduction/review.log
python "$QEC_PROJECT/code/kingston_review.py" --resources > build/reproduction/resources.log
python "$QEC_PROJECT/code/run_injection.py" --p-raw 0 0.01 --ibm-noise \
  > build/reproduction/injection.log

python scripts/verify_phase_patterns.py --source "$QEC_SOURCE" \
  > build/reproduction/phase_patterns.log
```

These commands were executed successfully during report preparation:

- **21 existing tests passed:** eight distillation/algebra tests, six compiler tests, four injection tests, and three generic-noise tests. The recorded run took 1.527 seconds in the audit environment; this is not a benchmark of the factory simulations.
- The stage check verified fifteen encoder/rotation parity identities on **all 32,768 basis inputs**, checked the five-wire supports, and matched all three OpenQASM exports to their archived reference programs.
- The review reproduced the saved factory metrics and resource calculations without new Monte Carlo samples.
- The injection replay produced fidelity 1 in both ideal measurement branches for six inputs. With ancilla-only phase error `p=0.01`, plus/minus infidelity was 0.01 and computational-basis infidelity was numerical zero. The optional Manila column is an offline fake-backend snapshot; it is separate from Kingston hardware data.
- The independent script enumerated all **32,768 raw Z-error subsets**. No single or double error passed; 35 weight-three patterns passed as logical errors. Enumeration matched the closed-form acceptance/output-error expressions within `1e-12` at four input error values. It also checked the ideal `T-dagger` phase on all 32 active computational input words.

For the archived source fidelity `0.747213404618952`, the ideal independent-input model gives error `p=0.252786595381048`, acceptance `0.0658480147887692`, and output fidelity `0.551429944939430`. This calculation assumes perfect surrounding operations and independent twirled raw inputs. It explains why the measured input is beyond the ideal 15-to-1 improvement threshold; it is not another calibrated factory measurement.

### Scope of those checks

The 21 tests validate their stated conditions, not every possible fault-tolerant claim. In particular, the early helper in `distillation_15to1.py` specifies ten Z stabilizers and logical X but leaves four X stabilizers unconstrained. It is used as an algebraic/analytic prototype, not as evidence of complete encoded-plus preparation. The final Kingston factory uses a separate CNOT encoder.

Likewise, noiseless equivalence under ten fixed-zero inputs does not imply equality of noisy endpoints. The encoded factory composes recovered primitive channels and independent raw states; gate and preparation benchmarks assume ideal final stabilizer measurements, while measurement benchmarks infer the available syndrome from noisy destructive readout. It does not implement a globally scheduled factory with repeated noisy correction rounds.

## Rebuild the two result figures

```sh
python scripts/plot_results.py --source "$QEC_SOURCE"
```

The default output directory is this report repository's `figures/`. The script writes only `fig_factory_performance.pdf` and `fig_logical_primitives.pdf`, the two result figures used by `main.tex`. It does not regenerate the separate method illustration or write duplicate PNGs. To inspect regenerated plots before replacing the included PDFs:

```sh
python scripts/plot_results.py --source "$QEC_SOURCE" --output build/reproduction/figures
```

The plotting script first cross-checks the committed full-run Bell accepted counts and transfer matrices against `study.json` (`1e-12` absolute matrix tolerance). Factory acceptance intervals are Wilson 95% intervals computed from attempts and accepted counts. Primitive intervals are the exact binomial 95% intervals stored in `logical_gates.json`, with the recorded average-gate-infidelity scaling. Factory-fidelity intervals are not reconstructed from means because the archived summary lacks the required trajectory second moments.

## Optional new factory simulations

These commands are provided for a deliberate new simulation campaign. **They were not run during report preparation.** They require the additional LightStim/Clifft dependencies, and the source README reports approximately 29 minutes for its full campaign. Use a new output directory to preserve committed experiment records.

```sh
python -m pip install -r "$QEC_PROJECT/code/kingston-requirements.txt"
mkdir -p build/new-simulation
python "$QEC_PROJECT/code/kingston_noise.py" --shots 4096 \
  > build/new-simulation/bell_probe_residual.json
python "$QEC_PROJECT/code/kingston_gates.py" --shots 1000000 \
  --output build/new-simulation/logical_gates.json
python "$QEC_PROJECT/code/kingston_review.py" --shots 4096 \
  --channels build/new-simulation/factory_channels.json
python "$QEC_PROJECT/code/kingston_review.py" --shots 4096 \
  --gate-results build/new-simulation/logical_gates.json \
  --channels build/new-simulation/factory_channels_gate_results.json
python "$QEC_PROJECT/code/kingston_review.py" --full \
  --channels build/new-simulation/factory_channels_full.json
```

Use the per-run acceptance and conditional-fidelity definitions in the paper. The plus probe targets `T-dagger|+>`, while the raw resource targets `T|+>`; the Bell metric is an acceptance-weighted average gate fidelity. Rejected attempts contribute to resource cost, and an accepted output is not automatically an output meeting a specified fidelity requirement.
