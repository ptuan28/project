"""MatchHub standalone Algorithm Engine (T1–T7 + HiGHS Diversity MILP + Dorm Grouping)."""

from app.algorithms.gale_shapley import gale_shapley_one_to_one
from app.algorithms.hopcroft_karp import hopcroft_karp, hopcroft_karp_many_to_one
from app.algorithms.hungarian import hungarian_max_weight, hungarian_min_cost
from app.algorithms.manipulation import analyze_manipulation
from app.algorithms.hospital_residents import (
    hospital_residents_student_proposing,
    verify_rural_hospitals_theorem,
    explain_internship_matching,
)
from app.algorithms.rotations import (
    enumerate_all_stable_matchings,
    find_egalitarian_stable_matching,
)
from app.algorithms.stable_roommates import (
    irving_stable_roommates,
    brute_force_stable_roommates,
    find_roommates_blocking_pairs,
    min_blocking_pairs_roommates,
)
from app.algorithms.dorm_grouping import partition_and_assign_rooms
from app.algorithms.diversity_milp import solve_diversity_milp
from app.algorithms.metrics import (
    find_blocking_pairs_many_to_one,
    compute_internship_metrics,
    generate_mallows_preferences,
)

__all__ = [
    "gale_shapley_one_to_one",
    "hopcroft_karp",
    "hopcroft_karp_many_to_one",
    "hungarian_max_weight",
    "hungarian_min_cost",
    "analyze_manipulation",
    "hospital_residents_student_proposing",
    "verify_rural_hospitals_theorem",
    "explain_internship_matching",
    "enumerate_all_stable_matchings",
    "find_egalitarian_stable_matching",
    "irving_stable_roommates",
    "brute_force_stable_roommates",
    "find_roommates_blocking_pairs",
    "min_blocking_pairs_roommates",
    "partition_and_assign_rooms",
    "solve_diversity_milp",
    "find_blocking_pairs_many_to_one",
    "compute_internship_metrics",
    "generate_mallows_preferences",
]
