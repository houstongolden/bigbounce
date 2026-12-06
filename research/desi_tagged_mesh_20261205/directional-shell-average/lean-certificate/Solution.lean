import Lean

abbrev Mode := Int × Int × Int

def firstPositive (v : Mode) : Prop :=
  0 < v.1 ∨ (v.1 = 0 ∧ 0 < v.2.1) ∨ (v.1 = 0 ∧ v.2.1 = 0 ∧ 0 < v.2.2)

def radiusSquared (v : Mode) : Nat :=
  v.1.natAbs * v.1.natAbs + v.2.1.natAbs * v.2.1.natAbs + v.2.2.natAbs * v.2.2.natAbs

abbrev allowedMode (n : Nat) (v : Mode) := radiusSquared v = n ∧ firstPositive v

def axis (limit : Nat) (index : Fin (2 * limit + 1)) : Int :=
  (index.val : Int) - limit

def atIndex (limit : Nat) (i j k : Fin (2 * limit + 1)) : Mode :=
  (axis limit i, axis limit j, axis limit k)

instance (v : Mode) : Decidable (firstPositive v) :=
  inferInstanceAs (Decidable (0 < v.1 ∨ (v.1 = 0 ∧ 0 < v.2.1) ∨
    (v.1 = 0 ∧ v.2.1 = 0 ∧ 0 < v.2.2)))

def lowModes : List Mode := [(0, 1, -3), (0, 1, 3), (0, 3, -1), (0, 3, 1), (1, -3, 0), (1, 0, -3), (1, 0, 3), (1, 3, 0), (3, -1, 0), (3, 0, -1), (3, 0, 1), (3, 1, 0)]

def highModes : List Mode := [(3, -14, -3), (3, -14, 3), (3, -13, -6), (3, -13, 6), (3, -6, -13), (3, -6, 13), (3, -3, -14), (3, -3, 14), (3, 3, -14), (3, 3, 14), (3, 6, -13), (3, 6, 13), (3, 13, -6), (3, 13, 6), (3, 14, -3), (3, 14, 3), (6, -13, -3), (6, -13, 3), (6, -3, -13), (6, -3, 13), (6, 3, -13), (6, 3, 13), (6, 13, -3), (6, 13, 3), (13, -6, -3), (13, -6, 3), (13, -3, -6), (13, -3, 6), (13, 3, -6), (13, 3, 6), (13, 6, -3), (13, 6, 3), (14, -3, -3), (14, -3, 3), (14, 3, -3), (14, 3, 3)]

def DesiShellCertificate : Prop :=
  lowModes.Nodup ∧ highModes.Nodup ∧ lowModes.length = 12 ∧ highModes.length = 36 ∧
  (∀ v : Mode, v ∈ lowModes ↔ allowedMode 10 v) ∧
  (∀ v : Mode, v ∈ highModes ↔ allowedMode 214 v) ∧
  (∀ x y z : Int, (x ≠ 0 ∨ y ≠ 0 ∨ z ≠ 0) →
    (firstPositive (-x, -y, -z) ↔ ¬ firstPositive (x, y, z)))

private theorem absBound (v : Mode) {n bound : Nat}
    (h : radiusSquared v = n) (hb : n < bound * bound) :
    v.1.natAbs < bound ∧ v.2.1.natAbs < bound ∧ v.2.2.natAbs < bound := by
  unfold radiusSquared at h
  constructor
  · by_cases lt : v.1.natAbs < bound
    · exact lt
    · have big : bound * bound ≤ v.1.natAbs * v.1.natAbs :=
        Nat.mul_le_mul (by omega) (by omega)
      omega
  · constructor
    · by_cases lt : v.2.1.natAbs < bound
      · exact lt
      · have big : bound * bound ≤ v.2.1.natAbs * v.2.1.natAbs :=
          Nat.mul_le_mul (by omega) (by omega)
        omega
    · by_cases lt : v.2.2.natAbs < bound
      · exact lt
      · have big : bound * bound ≤ v.2.2.natAbs * v.2.2.natAbs :=
          Nat.mul_le_mul (by omega) (by omega)
        omega

private theorem axisCoverage (limit : Nat) (x : Int) (h : x.natAbs < limit + 1) :
    ∃ i : Fin (2 * limit + 1), axis limit i = x := by
  have hx : -(limit : Int) ≤ x ∧ x ≤ limit := by
    cases x with
    | ofNat magnitude =>
        change magnitude < limit + 1 at h
        change -(limit : Int) ≤ (magnitude : Int) ∧ (magnitude : Int) ≤ limit
        omega
    | negSucc magnitude =>
        change magnitude + 1 < limit + 1 at h
        rw [Int.negSucc_eq]
        omega
  have hnon : 0 ≤ x + (limit : Int) := by omega
  have hconvert : ((x + (limit : Int)).toNat : Int) = x + limit := Int.toNat_of_nonneg hnon
  have hsize : (x + (limit : Int)).toNat < 2 * limit + 1 := by omega
  exact ⟨⟨(x + (limit : Int)).toNat, hsize⟩, by simp [axis, hconvert]⟩

private theorem liftCoverage {n limit : Nat} {modes : List Mode}
    (radius_bound : n < (limit + 1) * (limit + 1))
    (found : ∀ i j k : Fin (2*limit+1), allowedMode n (atIndex limit i j k) → atIndex limit i j k ∈ modes)
    (v : Mode) (h : allowedMode n v) : v ∈ modes := by
  rcases v with ⟨x,y,z⟩
  obtain ⟨a,b,c⟩ := absBound (x,y,z) h.1 radius_bound
  obtain ⟨i,hi⟩ := axisCoverage limit x a
  obtain ⟨j,hj⟩ := axisCoverage limit y b
  obtain ⟨k,hk⟩ := axisCoverage limit z c
  have decode : atIndex limit i j k = (x,y,z) := by simp [atIndex, hi, hj, hk]
  exact decode ▸ (found i j k (decode.symm ▸ h))

private theorem memberSound {n : Nat} {modes : List Mode}
    (checked : modes.all (fun v => decide (allowedMode n v)) = true)
    (v : Mode) (h : v ∈ modes) : allowedMode n v :=
  of_decide_eq_true ((List.all_eq_true.mp checked) v h)

set_option maxRecDepth 100000 in
set_option maxHeartbeats 5000000 in
private theorem highGrid :
    ∀ i j k : Fin 29, allowedMode 214 (atIndex 14 i j k) → atIndex 14 i j k ∈ highModes := by
  decide

private theorem lowGrid :
    ∀ i j k : Fin 7, allowedMode 10 (atIndex 3 i j k) → atIndex 3 i j k ∈ lowModes := by
  decide

theorem desiShellCertificate : DesiShellCertificate := by
  refine ⟨by decide, by decide, by decide, by decide, ?_, ?_, ?_⟩
  · intro v
    exact ⟨memberSound (by decide) v, liftCoverage (limit := 3) (by decide) lowGrid v⟩
  · intro v
    exact ⟨memberSound (by decide) v, liftCoverage (limit := 14) (by decide) highGrid v⟩
  · intro x y z h
    simp only [firstPositive]
    omega

#print axioms desiShellCertificate
