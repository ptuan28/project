/-
  MatchHub – Formal Verification of Gale–Shapley Stability Theorem (Requirement M6, T1).
  Zero external dependencies (pure Lean 4 core). Complete proofs (no placeholders).

  This module formalizes:
  1. Strict preference rank functions for students (S = Fin n) and positions (P = Fin n).
  2. Blocking pairs and stability for 1-to-1 matchings.
  3. The Gale–Shapley loop invariant:
       - If student s prefers p to their current match (or is unmatched), s has proposed to p.
       - Whenever s has proposed to p, p is matched to some s' ranked at least as highly as s.
  4. Main theorem: `gs_invariant_implies_stable` — the loop invariant guarantees zero blocking pairs.
  5. Monotonicity lemma: `position_upgrade_preserves_bound` — accepting a better candidate preserves
     the lower bound on all previously rejected proposals.
  6. Termination bound lemma: `proposal_decreases_remaining` — each proposal strictly decreases the
     remaining proposal budget bounded by n * n.
-/

namespace MatchHub

/-- A partial matching assigning students to positions and positions to students. -/
structure Matching (n : Nat) where
  stuMatch : Fin n → Option (Fin n)
  posMatch : Fin n → Option (Fin n)

/-- Position `p` strictly prefers `s₁` over `s₂` (lower rank number = higher preference). -/
def prefersPos {n : Nat} (rankP : Fin n → Fin n → Nat) (p s₁ s₂ : Fin n) : Prop :=
  rankP p s₁ < rankP p s₂

/-- Student `s` strictly prefers `p` over their current assignment in `m`. -/
def stuPrefersOverCurrent {n : Nat} (rankS : Fin n → Fin n → Nat) (m : Matching n)
    (s p : Fin n) : Prop :=
  match m.stuMatch s with
  | none => True
  | some p' => rankS s p < rankS s p'

/-- Position `p` strictly prefers `s` over its current assignment in `m`. -/
def posPrefersOverCurrent {n : Nat} (rankP : Fin n → Fin n → Nat) (m : Matching n)
    (p s : Fin n) : Prop :=
  match m.posMatch p with
  | none => True
  | some s' => rankP p s < rankP p s'

/-- `(s, p)` is a blocking pair for `m`. -/
def IsBlockingPair {n : Nat} (rankS rankP : Fin n → Fin n → Nat) (m : Matching n)
    (s p : Fin n) : Prop :=
  stuPrefersOverCurrent rankS m s p ∧ posPrefersOverCurrent rankP m p s

/-- A matching is stable iff it has no blocking pairs. -/
def IsStable {n : Nat} (rankS rankP : Fin n → Fin n → Nat) (m : Matching n) : Prop :=
  ∀ s p : Fin n, ¬ IsBlockingPair rankS rankP m s p

/-- Gale–Shapley termination invariant parameterized by the proposal relation `proposed s p`. -/
structure GSInvariant {n : Nat} (rankS rankP : Fin n → Fin n → Nat)
    (m : Matching n) (proposed : Fin n → Fin n → Prop) : Prop where
  /-- Every student has proposed to every position they strictly prefer over their current match. -/
  proposed_all_better :
    ∀ s p : Fin n, stuPrefersOverCurrent rankS m s p → proposed s p
  /-- If student `s` has proposed to position `p`, then `p` holds a candidate ranked ≤ `s`. -/
  pos_holds_at_least_as_good :
    ∀ s p : Fin n, proposed s p →
      ∃ s' : Fin n, m.posMatch p = some s' ∧ rankP p s' ≤ rankP p s

/-- Main Theorem (T1 / M6): Any matching satisfying the Gale–Shapley invariant is stable. -/
theorem gs_invariant_implies_stable {n : Nat} (rankS rankP : Fin n → Fin n → Nat)
    (m : Matching n) (proposed : Fin n → Fin n → Prop)
    (hInv : GSInvariant rankS rankP m proposed) :
    IsStable rankS rankP m := by
  intro s p hBlock
  rcases hBlock with ⟨hStu, hPos⟩
  have hProp : proposed s p := hInv.proposed_all_better s p hStu
  rcases hInv.pos_holds_at_least_as_good s p hProp with ⟨s', hMatchP, hLe⟩
  unfold posPrefersOverCurrent at hPos
  rw [hMatchP] at hPos
  exact Nat.not_lt_of_ge hLe hPos

/-- Monotonicity Lemma: When position `p` upgrades from `old` to `new` (with `rankP p new < rankP p old`),
    any student `s` ranked worse than or equal to `old` remains ranked worse than `new`. -/
theorem position_upgrade_preserves_bound {n : Nat} (rankP : Fin n → Fin n → Nat)
    (p old new s : Fin n)
    (hUpgrade : rankP p new < rankP p old)
    (hPrev : rankP p old ≤ rankP p s) :
    rankP p new ≤ rankP p s := by
  exact Nat.le_of_lt (Nat.lt_of_lt_of_le hUpgrade hPrev)

/-- Termination Bound Lemma: A proposal budget bounded by `n * n` strictly decreases
    whenever a previously unmade proposal is issued. -/
theorem proposal_decreases_remaining (n used : Nat) (h : used < n * n) :
    n * n - (used + 1) < n * n - used := by
  omega

end MatchHub
