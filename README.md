# CSC/ECE 569 — Final Report

## Pauli-Based Computation for Magic-State Distillation: Circuit Compression and Resource Analysis

**Authors:** Yongxiang Lyu, Sheng Chen, and Zhuozi Xie

This repository contains the final paper for the existing Overleaf project. The LaTeX entry point remains **`main.tex`**. The original proposal is retained in [proposal.md](proposal.md), and the earlier LaTeX proposal remains in Git history.

**Read the compiled paper:** [final_report.pdf](final_report.pdf)

The paper contains the required Abstract, Introduction, Related Work, Design, Implementation, Experimental Setup, Results, and Conclusion, followed by references. It includes an injection/factory schematic, factory-performance and primitive-noise figures, and tables of injection validation, factory results, and acceptance-adjusted resource costs.

## Evidence and main findings

The implementation and numerical evidence come from the separate [Pauli-based-QEC-Simulation repository](https://github.com/cream-sketch/Pauli-based-QEC-Simulation/tree/302b378e6663e54a71bacdd37a74bb46e495ebee), pinned to commit `302b378e6663e54a71bacdd37a74bb46e495ebee`. The report distinguishes hardware-derived **input-state** histograms from **simulated factory** outputs.

| Model | Factory | Plus-probe acceptance | Accepted output-state fidelity |
| --- | --- | ---: | ---: |
| Physical | Original | 0.6509% | 84.49% |
| Physical | Compressed | 39.0163% | 93.71% |
| Composed encoded | Original | 0.6360% | 48.51% |
| Composed encoded | Compressed | 6.4127% | 50.63% |

These fidelities use the factory target `T†|+⟩`. The raw logical resource is compared with `T|+⟩`, with measured fidelity **74.72%**; the targets differ by a Clifford operation. Compression reduces working width from 15 to five wires while retaining **15 raw magic states per attempt**. Higher acceptance reduces expected raw-state use per accepted output by about **59.94×** in the physical model and **10.08×** in the encoded model. The encoded output does not improve on the raw logical resource, so the report does not claim successful logical purification.

The final evaluation covers a **single distillation round**, its acceptance and fidelity, and resources per accepted output. Systematic multi-round sweeps over algorithmic T count, target fidelity, and factory parallelism remain future work. The five-wire protocol is attributed to prior work; this project implements, verifies, and evaluates its representation and noise-dependent costs.

## Update the existing Overleaf project

1. Open the existing Overleaf project linked to this GitHub repository.
2. Open **Integrations → GitHub**, then pull the GitHub changes into the project. GitHub synchronization is manual.
3. Keep **`main.tex`** as the main document, use **pdfLaTeX**, and select **Recompile**.

If Overleaf reports a synchronization conflict, review the affected files before resolving it; preserve any newer edits made in Overleaf. See the [official GitHub synchronization instructions](https://docs.overleaf.com/integrations-and-add-ons/git-integration-and-github-synchronization/github-synchronization).

## Build locally

Use a recent TeX Live installation with pdfLaTeX, BibTeX, and the packages declared in `main.tex`:

```sh
latexmk -pdf -interaction=nonstopmode -halt-on-error -outdir=build main.tex
```

Alternatively, the checked build was produced with Tectonic:

```sh
mkdir -p build
tectonic -X compile main.tex --outdir build --keep-logs --keep-intermediates
```

The resulting document is `build/main.pdf`. The tracked `final_report.pdf` is the checked snapshot accompanying the LaTeX source; recompile after any subsequent text changes.

## Repository contents

| Path | Purpose |
| --- | --- |
| `main.tex` | Existing Overleaf entry point and paper layout |
| `sections/` | Eight required report sections |
| `references.bib` | Verified primary literature and source-repository citation |
| `figures/` | Vector PDF figures used by the paper |
| `scripts/` | Figure regeneration and exact phase-pattern verification |
| `REPRODUCIBILITY.md` | Source snapshot, artifact provenance, commands, checks, and limitations |
| `final_report.pdf` | Compiled and visually checked paper |
| `proposal.md` | Original project plan retained for context |

See [REPRODUCIBILITY.md](REPRODUCIBILITY.md) for the simulation source location, archived versus freshly checked evidence, and commands to reproduce the tables, figures, and algebraic checks. The simulation source is maintained in its own repository rather than duplicated here.
