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
  lowModes.Nodup ∧ highModes.Nodup ∧ lowModes.length = 11 ∧ highModes.length = 36 ∧
  (∀ v : Mode, v ∈ lowModes ↔ allowedMode 10 v) ∧
  (∀ v : Mode, v ∈ highModes ↔ allowedMode 214 v) ∧
  (∀ x y z : Int, (x ≠ 0 ∨ y ≠ 0 ∨ z ≠ 0) →
    (firstPositive (-x, -y, -z) ↔ ¬ firstPositive (x, y, z)))

theorem desiShellCertificate : DesiShellCertificate := by sorry
