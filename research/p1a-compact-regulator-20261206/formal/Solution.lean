import Init.Data.Rat.Lemmas

structure HubifyQuadratureNode where
  radiusSquared : Rat
  weight : Rat
  radiusNonnegative : 0 ≤ radiusSquared
  weightNonnegative : 0 ≤ weight

def hubifyScalarKernel (y : Rat) (nodes : List HubifyQuadratureNode) : Rat :=
  nodes.foldr (fun node acc =>
    node.weight * node.radiusSquared / (node.radiusSquared + y) + acc) 0

theorem hubifyScalarKernel_nonnegative (y : Rat) (hy : 0 < y)
    (nodes : List HubifyQuadratureNode) : 0 ≤ hubifyScalarKernel y nodes := by
  induction nodes with
  | nil => change (0 : Rat) ≤ 0; decide
  | cons node tail ih =>
      have hd : y ≤ node.radiusSquared + y := by
        rw [Rat.le_add_iff_sub_le, Rat.sub_self]
        exact node.radiusNonnegative
      have hpos : 0 < node.radiusSquared + y := by
        apply Rat.not_le.mp
        intro bad
        exact (Rat.not_lt.mpr (Rat.le_trans hd bad)) hy
      have hn : 0 ≤ node.weight * node.radiusSquared :=
        Rat.mul_nonneg node.weightNonnegative node.radiusNonnegative
      have hterm : 0 ≤ node.weight * node.radiusSquared / (node.radiusSquared + y) := by
        rw [Rat.div_def]
        exact Rat.mul_nonneg hn (Rat.le_of_lt (Rat.inv_pos.mpr hpos))
      exact Rat.add_nonneg hterm ih

theorem hubify_scalar_gap_no_unit (g y : Rat) (hg : g ≤ 0) (hy : 0 < y)
    (nodes : List HubifyQuadratureNode) : g * hubifyScalarKernel y nodes ≠ 1 := by
  intro equation
  have hgn : 0 ≤ -g := by simpa using Rat.neg_le_neg hg
  have hp := Rat.mul_nonneg hgn (hubifyScalarKernel_nonnegative y hy nodes)
  rw [Rat.neg_mul, equation] at hp
  exact (by decide : ¬ (0 : Rat) ≤ -1) hp
