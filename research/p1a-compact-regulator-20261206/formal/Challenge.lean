import Init.Data.Rat.Lemmas

structure HubifyQuadratureNode where
  radiusSquared : Rat
  weight : Rat
  radiusNonnegative : 0 ≤ radiusSquared
  weightNonnegative : 0 ≤ weight

def hubifyScalarKernel (y : Rat) (nodes : List HubifyQuadratureNode) : Rat :=
  nodes.foldr (fun node acc =>
    node.weight * node.radiusSquared / (node.radiusSquared + y) + acc) 0

theorem hubify_scalar_gap_no_unit (g y : Rat) (hg : g ≤ 0) (hy : 0 < y)
    (nodes : List HubifyQuadratureNode) : g * hubifyScalarKernel y nodes ≠ 1 := by sorry
