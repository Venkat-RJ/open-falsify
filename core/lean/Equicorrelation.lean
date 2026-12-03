import Std

set_option autoImplicit false

namespace OpenFalsify

/-- Cleared-denominator sum identity for an equicorrelation block. -/
theorem scaledSum (a b m k : Int) :
    (a + b*m)*k - m*(b*k) = a*k := by
  rw [Int.add_mul]
  have h : (b*m)*k = m*(b*k) := by ac_rfl
  rw [h]
  omega

/-- Row equation after clearing the denominator of the candidate inverse action. -/
theorem scaledRow (a b m k x : Int) :
    a*((a + b*m)*x - b*k) + b*(a*k) = a*((a + b*m)*x) := by
  rw [Int.mul_sub]
  have h : a*(b*k) = b*(a*k) := by ac_rfl
  rw [h]
  omega

/-- Exact rational squared-distance certificate with positive denominator. -/
def distanceCertificate (m k d n numerator denominator : Int) : Prop :=
  0 < m ∧ 0 ≤ k ∧ k ≤ m ∧ 0 < d ∧ 0 ≤ n ∧ n < d ∧
  0 < denominator ∧
  d*k*((d-n)+n*m-n*k)*denominator = numerator*(d-n)*((d-n)+n*m)

-- Synthetic smoke test; not evidence about any research paper.
theorem demoDistance : distanceCertificate 4 2 2 1 12 5 := by
  unfold distanceCertificate
  decide

#print axioms scaledSum
#print axioms scaledRow
#print axioms demoDistance

/-- A score depending on a discarded coordinate need not factor through a projection. -/
theorem noQuadraticFactorization (a : Int) (ha : a ≠ 0) :
    ¬ ∃ f : Int → Int, ∀ x y : Int, f x = a*(x*x+y*y) := by
  intro h
  obtain ⟨f, hf⟩ := h
  have h0 := hf 0 0
  have h1 := hf 0 1
  simp at h0 h1
  omega

/-- Two inputs with identical retained features and opposite labels prevent exact reduction. -/
theorem noReducedDecision (a t y : Int) (ht : 0 ≤ t) (hy : t < a*(y*y)) :
    ¬ ∃ f : Int → Bool, ∀ x z : Int, f x = decide (a*(x*x+z*z) ≤ t) := by
  intro h
  obtain ⟨f, hf⟩ := h
  have h0 : f 0 = true := by simpa [ht] using hf 0 0
  have hn : ¬ a*(y*y) ≤ t := by omega
  have h1 : f 0 = false := by simpa [hn] using hf 0 y
  rw [h0] at h1
  contradiction

#print axioms noQuadraticFactorization
#print axioms noReducedDecision

end OpenFalsify
