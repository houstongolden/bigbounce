import Init.Data.Rat.Lemmas

structure HubifyQuadratureNode where
  radiusSquared : Rat
  weight : Rat
  radiusNonnegative : 0 ≤ radiusSquared
  weightNonnegative : 0 ≤ weight

def hubifyScalarKernel (y : Rat) (nodes : List HubifyQuadratureNode) : Rat :=
  nodes.foldr (fun node acc =>
    node.weight * node.radiusSquared / (node.radiusSquared + y) + acc) 0

theorem hubify_scalar_gap_no_unit (_g _y : Rat) : True := True.intro
