/-
Copyright 2025 The Formal Conjectures Authors.
Licensed under the Apache License, Version 2.0. See LICENSE-Apache-2.0.

Modified for this check. Only the two question bodies are retained from
FormalConjectures/ErdosProblems/686.lean in each of two revisions.
The declarations below are propositions, followed by two proofs of equality.
No answers or conjecture declarations are imported.
-/
import Batteries.Util.ExtendedBinder
import Mathlib.Algebra.BigOperators.Intervals
import Mathlib.Algebra.Group.Even
import Mathlib.Data.Rat.Cast.Order
import Mathlib.Order.Interval.Finset.Nat

set_option autoImplicit false
namespace Review686

-- Formal Conjectures d4399c9755950c03b62b547218037120d8d73865
abbrev oldMain : Prop :=
    ∀ N ≥ (2 : ℕ), ∃ᵉ (k ≥ 2) (n : ℕ) (m ≥ n + k),
      (N : ℚ) = (∏ i ∈ Finset.Icc 1 k, (m + i)) / (∏ i ∈ Finset.Icc 1 k, (n + i))

abbrev oldSquare : Prop :=
    ∀ N ≥ (2 : ℕ),  (IsSquare N) → ∃ᵉ (k ≥ 2) (n : ℕ) (m ≥ n + k),
      (N : ℚ) = (∏ i ∈ Finset.Icc 1 k, (m + i)) / (∏ i ∈ Finset.Icc 1 k, (n + i))


-- Formal Conjectures 5f2098d5aa4410777edbbc2d49b5b8671eec7835
abbrev newMain : Prop :=
    ∀ N ≥ (2 : ℕ), ∃ k ≥ 2, ∃ n : ℕ, ∃ m ≥ n + k,
      (N : ℚ) = (∏ i ∈ Finset.Icc 1 k, (m + i)) / (∏ i ∈ Finset.Icc 1 k, (n + i))

abbrev newSquare : Prop :=
    ∀ N ≥ (2 : ℕ),  (IsSquare N) → ∃ k ≥ 2, ∃ n : ℕ, ∃ m ≥ n + k,
      (N : ℚ) = (∏ i ∈ Finset.Icc 1 k, (m + i)) / (∏ i ∈ Finset.Icc 1 k, (n + i))

theorem main_same : oldMain = newMain := rfl
theorem square_same : oldSquare = newSquare := rfl

end Review686
