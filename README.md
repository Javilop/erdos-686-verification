# Checking ZeHua Lu’s negative answer to Erdős problem 686

[ZeHua Lu](https://orcid.org/0009-0000-2307-5599) is the author of the proof and accompanying Lean development in [*Prime divisors of quotients of consecutive products and a problem of Erdős*](https://doi.org/10.5281/zenodo.25519038), 22 December 2026. This repository provides a separate verification procedure and statement adapters. No claim of mathematical priority is made here.

[Problem 686](https://www.erdosproblems.com/686) asks whether every integer $N$ ≥ 2 is the ratio of products of two disjoint blocks of consecutive positive integers of the same length $k$ ≥ 2. Lu gives a **negative answer**, including when $N$ is restricted to squares. His stronger theorem excludes all powers $p^{2Mr}$ for one positive integer $M$, every prime $p$ and every positive integer $r$. No numerical value of $M$ is given. This leaves 4 and 25 undecided.

## How to verify

Use a fresh checkout with Python 3.10+, Git, curl, a working C toolchain, zstd and [Lean 4.34.1](https://github.com/leanprover/lean4/releases/tag/v4.34.1) on PATH. With elan installed the included `lean-toolchain` selects that release. Run from this directory.

```sh
python3 -u verify.py --jobs 3
```

Use `--jobs 1` to reduce peak memory. A full run can take hours. The [GitHub Actions workflow](.github/workflows/replay.yml) uses the same command on Ubuntu, with a SHA-256 check of the Lean distribution. A successful full run ends with `PASS fresh kernel replay of Review686 and imports.` Check the run for the specific commit you are reviewing.

The following commands perform narrower checks.

```sh
# Download and hash the sources and compare the four statement bodies, without Lean.
python3 inputs.py

# Also check statement equality and both negative controls, without proving any result.
python3 -u verify.py --preflight

# Compile the complete proof and audit its axioms, omitting the additional kernel replay.
python3 -u verify.py --jobs 3 --skip-fresh
```

For a pre-existing clean, compiled [mathlib checkout](https://github.com/leanprover-community/mathlib4/tree/d13f23b723b8a846827a245b89c10fc7d3f11612) with the pinned packages, add `--mathlib /absolute/path/to/mathlib`. Otherwise the script downloads mathlib, checks all nine Git revisions and uses mathlib’s binary cache for external dependencies. Inputs, generated objects and diagnostic logs stay under `.work/`. For a new full run use a clean checkout or move the previous `.work/` aside. Proof objects from an earlier run are never reused.

## What the checks establish

1. [inputs.py](inputs.py) fetches Lu’s [versioned archive](https://zenodo.org/records/25519038) and checks SHA-256 `08c18b38691397a44900a85e86a6ff9fe95a80b991cb2c4877b7619e008d0150`. The [author’s mirror](https://github.com/ZEHUALU22/mathematics-research/tree/e26e46022572b1e6081d1c3fcb0303a93d725470/number-theory/erdos-686) is a fallback subject to the same digest. The script checks both checksum lists, all 754 source hashes and the recursive digest of the 751 modules imported by [BlockATG.Erdos686](https://github.com/ZEHUALU22/mathematics-research/blob/e26e46022572b1e6081d1c3fcb0303a93d725470/number-theory/erdos-686/Erdos686/BlockATG/src/BlockATG/Erdos686.lean#L35-L45). The archived verification reports are never used as proof.
2. [Questions.lean](Questions.lean) contains just the two question bodies from each of the [earlier](https://github.com/google-deepmind/formal-conjectures/blob/d4399c9755950c03b62b547218037120d8d73865/FormalConjectures/ErdosProblems/686.lean#L36-L49) and [later](https://github.com/google-deepmind/formal-conjectures/blob/5f2098d5aa4410777edbbc2d49b5b8671eec7835/FormalConjectures/ErdosProblems/686.lean#L36-L49) Formal Conjectures revisions. The script compares the exact bodies with the pinned files. Lean checks the equalities by reflexivity before loading Lu’s development. In particular, `∃ᵉ` and the later nested `∃` expand to the same proposition here. The blocks may be adjacent, the lower one may start at 1, and division is rational.
3. [Controls.lean.in](Controls.lean.in) must produce precisely two type mismatches. It tries to use a refutation as a positive answer and to change the square question’s lower bound from 2 to 1. Neither control enters the proof.
4. [verify.py](verify.py) invokes Lean directly on all 751 reachable source files, in dependency order. [Review686.lean](Review686.lean) applies Lu’s `BlockATG.not_erdos_686` and `BlockATG.not_erdos_686_square` directly to the four negated propositions. Neither the Formal Conjectures package nor its unfinished proofs are imported.
5. [Audit.lean](Audit.lean) prints ten transitive axiom reports. The driver permits only `propext`, `Classical.choice` and `Quot.sound`. Lean follows dependencies in the proposition types as well as the proofs, even for equalities proved by reflexivity. It fails on missing reports or any other axiom, including `sorryAx`. Finally [Lean’s own leanchecker](https://github.com/leanprover/lean4/blob/5045d0056413266e57c625dcd7c365b10e377c52/src/LeanChecker.lean) replays the module and its imports in an empty environment. This uses the same Lean kernel. It does not certify the other claims in the manuscript or provide a second kernel implementation.

## Credits and source terms

Lu’s archive credits [Singmaster Lean](https://github.com/famininoo/singmaster-lean/tree/d645e6b0d695ce6121d4e5594a84c00d60c6ecdd), the [OpenAI mathematical library](https://github.com/openai/math/tree/d8a83e95f2784780115951f4e26343f0de305676/lean), the [interior argument of Matomäki, Radziwiłł, Shao, Tao and Teräväinen](https://doi.org/10.1093/qmath/haac006), [Mohammad Razeghi’s SingmasterBounds](https://github.com/razeghi71/SingmasterBounds/tree/6bbbb9385706b1188192799e5a863deb31f4d0e1) and [Kontorovich, Tao and contributors’ Prime Number Theorem and More](https://github.com/AlexKontorovich/PrimeNumberTheoremAnd/tree/471f10c8164d59ed782680c5cd5d884e632e43c9). See Lu’s [supplement README](https://github.com/ZEHUALU22/mathematics-research/blob/e26e46022572b1e6081d1c3fcb0303a93d725470/number-theory/erdos-686/Erdos686/BlockATG/README.md) for his acknowledgements, including assistance from OpenAI Codex. The research files are supplied for review and remain with their original authors. This repository does not redistribute them.

The adapted statements in `Questions.lean` are © 2025 The Formal Conjectures Authors, under the [Apache License 2.0](LICENSE-Apache-2.0). Changes are identified in the file. The modified-bound control derives from those same statements.

## Verification credit

Javi Lopez coordinated this check. OpenAI Codex (GPT-6) prepared the verification files and automated tests. The original authors retain full credit for the mathematical result and its formalization. This is a reproducibility check, with no claim to a first solution or to human peer review.

## Additional proof-term check

After the full build, the workflow exports only the proof terms required by the ten checked declarations. It discards the proof build, prepares fresh library files, elaborates [the propositions](bundle/targets/Expected686.lean) and rechecks the terms with a fresh empty kernel. Both steps run on the same hosted machine. This provides a cross-check on the source audit. The workflow retains no proof packet or project object files. The [local instructions](bundle/INTEGRATION.md#produce-686-from-lus-originals) show how to generate and verify the data from ZeHua Lu's sources. The underlying result and formalization remain Lu's.

See [the checker](bundle/README.md), [trust assumptions](bundle/README.md#trust-boundary) and [input format](bundle/FORMAT.md). Javi Lopez coordinated this additional check, prepared with OpenAI Codex (GPT-6). It uses the same Lean kernel as the source audit.
