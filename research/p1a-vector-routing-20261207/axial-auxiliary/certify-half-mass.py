"""Integer certificate for the temporal potential slope at m=Λ/2, N=9."""
from fractions import Fraction
from math import isqrt
import json

FIELD_CELLS = 64
QUAD_PARTS = 128
KERNEL_SCALE = 10**8


def lower_slope_integrals():
    xy_denominator = FIELD_CELLS * QUAD_PARTS
    mass_numerator = xy_denominator//2
    kernel_numerator = mass_numerator**2 * xy_denominator * KERNEL_SCALE
    sums = []
    # Rescale so Λ=1. Cover b/Λ∈[0,1], t∈[0,1], p/Λ∈[-1,1].
    for field in range(FIELD_CELLS):
        total = 0
        for longitudinal in range(-QUAD_PARTS, QUAD_PARTS):
            p_lower = longitudinal * FIELD_CELLS
            p_upper = p_lower + FIELD_CELLS
            min_p_squared = min(longitudinal**2, (longitudinal+1)**2)
            for fraction in range(QUAD_PARTS):
                lowest = p_lower - (fraction+1)*(field+1)
                highest = p_upper - fraction*field
                max_difference = max(abs(lowest), abs(highest))
                squared = max_difference**2 + mass_numerator**2
                root_bound = isqrt(squared-1) + 1
                kernel_bound = kernel_numerator // (squared*root_bound)
                total += min_p_squared * kernel_bound
        denominator = QUAD_PARTS**4 * KERNEL_SCALE
        sums.append(Fraction(total, denominator))
    return sums


def main():
    per_cell = lower_slope_integrals()
    # With π<22/7 this sufficient comparison stays entirely rational.
    slope_threshold = Fraction(44, 189)
    minimum = min(per_cell)
    assert minimum > slope_threshold
    index = per_cell.index(minimum)
    print(json.dumps(dict(
        field_subintervals=FIELD_CELLS,
        radial_time_subdivisions=QUAD_PARTS,
        weakest_field_interval=[f"{index}/{FIELD_CELLS}", f"{index+1}/{FIELD_CELLS}"],
        certified_lower_integral_fraction=str(minimum),
        certified_lower_integral=float(minimum),
        strict_upper_for_target_fraction=str(slope_threshold),
        strict_upper_for_target=float(slope_threshold),
        conclusion="For 0<b<=Λ, U'(b)/b<0 at m=Λ/2 with nine copies and maximal bare contact."
    ), indent=2))


if __name__ == "__main__":
    main()
