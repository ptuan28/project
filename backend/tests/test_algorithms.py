"""Comprehensive Algorithm Correctness Tests (T1–T7, Diversity MILP, Dorm Grouping)."""

from __future__ import annotations

import random

import numpy as np
from scipy.optimize import linear_sum_assignment

from app.algorithms.diversity_milp import solve_diversity_milp
from app.algorithms.dorm_grouping import partition_and_assign_rooms
from app.algorithms.gale_shapley import gale_shapley_one_to_one
from app.algorithms.hopcroft_karp import hopcroft_karp, hopcroft_karp_many_to_one
from app.algorithms.hospital_residents import (
    explain_internship_matching,
    hospital_residents_student_proposing,
    verify_rural_hospitals_theorem,
)
from app.algorithms.hungarian import hungarian_max_weight, hungarian_min_cost
from app.algorithms.manipulation import analyze_manipulation
from app.algorithms.metrics import (
    find_blocking_pairs_many_to_one,
    generate_mallows_preferences,
)
from app.algorithms.rotations import (
    enumerate_all_stable_matchings,
    find_egalitarian_via_rotations,
)
from app.algorithms.stable_roommates import (
    brute_force_stable_roommates,
    find_roommates_blocking_pairs,
    irving_stable_roommates,
    min_blocking_pairs_roommates,
)


def test_t1_gale_shapley_stability_and_bound():
    rng = random.Random(123)
    for n in (5, 10, 20):
        s_prefs = {i: rng.sample(range(n), n) for i in range(n)}
        p_prefs = {j: rng.sample(range(n), n) for j in range(n)}
        m, stats = gale_shapley_one_to_one(s_prefs, p_prefs)
        assert len(m) == n
        assert stats["proposals"] <= n * n
        bps = find_blocking_pairs_many_to_one(m, s_prefs, p_prefs, {j: 1 for j in range(n)})
        assert len(bps) == 0


def test_t2_hopcroft_karp_max_cardinality():
    left = [1, 2, 3, 4]
    right = [10, 20, 30, 40]
    adj = {
        1: [10, 20],
        2: [10],
        3: [20, 30],
        4: [30, 40],
    }
    m, stats = hopcroft_karp(left, right, adj)
    assert len(m) == 4
    assert len(set(m.values())) == 4
    assert stats["matching_size"] == 4


def test_t2_hopcroft_karp_many_to_one_respects_quota():
    s_prefs = {1: [10], 2: [10], 3: [10], 4: [20]}
    p_prefs = {10: [1, 2, 3], 20: [4]}
    quotas = {10: 2, 20: 1}
    m, _ = hopcroft_karp_many_to_one(s_prefs, p_prefs, quotas)
    assert len(m) == 3
    assert sum(1 for p in m.values() if p == 10) == 2


def test_t3_hungarian_matches_scipy_200_random_matrices():
    rng = np.random.default_rng(42)
    for trial in range(200):
        rows = int(rng.integers(2, 20))
        cols = int(rng.integers(2, 20))
        cost = rng.integers(0, 1000, size=(rows, cols)).astype(np.float64)
        pairs, total, _ = hungarian_min_cost(cost)
        r_ind, c_ind = linear_sum_assignment(cost)
        scipy_total = float(cost[r_ind, c_ind].sum())
        assert abs(total - scipy_total) < 1e-6, f"Mismatch on trial {trial}"
        assert len(pairs) == min(rows, cols)


def test_t3_hungarian_max_weight_unbalanced():
    util = np.array([[10, 1, 1], [1, 20, 5]], dtype=np.float64)
    pairs, total, _ = hungarian_max_weight(util)
    assert total == 30.0
    assert len(pairs) == 2


def test_t4_manipulation_analysis():
    res = analyze_manipulation()
    assert res["receiver_manipulation_example"]["p1_improved"] is True
    assert res["proposer_lie_check"]["s1_improved"] is False


def test_t5_hospital_residents_stability_and_rural_hospitals():
    rng = random.Random(7)
    s_prefs = {i: rng.sample(range(6), 4) for i in range(15)}
    p_prefs = {j: rng.sample(range(15), 15) for j in range(6)}
    quotas = {0: 3, 1: 2, 2: 4, 3: 1, 4: 3, 5: 2}
    m, _ = hospital_residents_student_proposing(s_prefs, p_prefs, quotas)
    # Check quota
    for j, q in quotas.items():
        assert sum(1 for p in m.values() if p == j) <= q
    # Check zero blocking pairs
    assert len(find_blocking_pairs_many_to_one(m, s_prefs, p_prefs, quotas)) == 0
    # Verify Rural Hospitals Theorem
    rht = verify_rural_hospitals_theorem(s_prefs, p_prefs, quotas)
    assert rht["theorem_holds"] is True

    # Explanation F3 check
    ex = explain_internship_matching(0, m, s_prefs, p_prefs, quotas)
    assert isinstance(ex, list)


def test_t6_rotations_and_egalitarian():
    s_prefs = {1: [1, 2, 3, 4], 2: [2, 1, 4, 3], 3: [3, 4, 1, 2], 4: [4, 3, 2, 1]}
    p_prefs = {1: [2, 1, 4, 3], 2: [1, 2, 3, 4], 3: [4, 3, 2, 1], 4: [3, 4, 1, 2]}
    res = enumerate_all_stable_matchings(s_prefs, p_prefs)
    assert res["complete_enumeration"] is True
    assert res["count"] >= 2
    assert res["egalitarian"] is not None
    # Verify rotation poset min-cut egalitarian matches exact brute-force minimum
    min_c = min(item["egalitarian_cost"] for item in res["matchings"])
    assert res["egalitarian"]["egalitarian_cost"] == min_c
    assert res["brute_force_egalitarian_cost"] == min_c

    # Randomized verification for n = 4, 5, 6 against brute force (N3)
    rng = random.Random(2026)
    for n in (4, 5, 6):
        for _ in range(15):
            sp = {i: rng.sample(range(n), n) for i in range(n)}
            pp = {j: rng.sample(range(n), n) for j in range(n)}
            r = enumerate_all_stable_matchings(sp, pp, max_results=500)
            assert r["egalitarian"]["egalitarian_cost"] == r["brute_force_egalitarian_cost"]

    # Polynomial-time test for n = 20 (beyond brute-force limit)
    sp20 = {i: rng.sample(range(20), 20) for i in range(20)}
    pp20 = {j: rng.sample(range(20), 20) for j in range(20)}
    m20, info20 = find_egalitarian_via_rotations(sp20, pp20)
    assert len(m20) == 20
    assert info20["is_stable"] is True


def test_f6_diversity_milp_min_blocking_pairs_and_warning():
    # S1 (dept 1) and S2 (dept 2) both prefer P1 > P2; P1 (quota=1) prefers S1 > S2.
    # Require min 1 student from dept 2 at company 100 (only P1 belongs to company 100).
    # Stable matching assigns S1 -> P1 (dept 1), violating diversity!
    # So diversity forces (S1, P1) to be a blocking pair (min bp = 1).
    s_prefs = {1: [10, 20], 2: [10, 20]}
    p_prefs = {10: [1, 2], 20: [1, 2]}
    quotas = {10: 1, 20: 1}
    s_dept = {1: 1, 2: 2}
    p_comp = {10: 100, 20: 200}

    m, info = solve_diversity_milp(
        s_prefs,
        p_prefs,
        quotas,
        s_dept,
        p_comp,
        [{"company_id": 100, "department_id": 2, "min_count": 1, "min_ratio": 0.0}],
        minimize_blocking_pairs=True,
    )
    assert info["feasible"] is True
    assert m is not None and m[2] == 10
    assert info["conflicts_with_stability"] is True
    assert info["blocking_pairs_count"] == 1
    assert info["stability_warning"] is not None


def test_t7_irving_roommates_vs_brute_force():
    # Classic unsolvable 4-person instance
    unsolvable = {1: [2, 3, 4], 2: [3, 1, 4], 3: [1, 2, 4], 4: [1, 2, 3]}
    m, info = irving_stable_roommates(unsolvable)
    oracle = brute_force_stable_roommates(unsolvable)
    assert m is None and oracle is None
    assert info["stable_exists"] is False
    fb, fb_bps = min_blocking_pairs_roommates(unsolvable)
    assert len(fb) == 4
    assert len(fb_bps) >= 1

    # Random even n = 4 and n = 6 instances verified against brute-force oracle
    rng = random.Random(99)
    for n in (4, 6):
        agents = list(range(1, n + 1))
        for _ in range(15):
            prefs = {}
            for a in agents:
                others = [b for b in agents if b != a]
                rng.shuffle(others)
                prefs[a] = others
            im, _ = irving_stable_roommates(prefs)
            bf = brute_force_stable_roommates(prefs)
            assert (im is not None) == (bf is not None)
            if im is not None:
                assert len(find_roommates_blocking_pairs(im, prefs)) == 0


def test_f6_diversity_milp_feasible_and_infeasible():
    s_prefs = {1: [10, 20], 2: [10, 20], 3: [10, 20], 4: [10, 20]}
    p_prefs = {10: [1, 2, 3, 4], 20: [1, 2, 3, 4]}
    quotas = {10: 2, 20: 2}
    s_dept = {1: 1, 2: 1, 3: 2, 4: 2}
    p_comp = {10: 100, 20: 100}

    # Feasible: min 2 from dept 1, min 2 from dept 2
    m, info = solve_diversity_milp(
        s_prefs, p_prefs, quotas, s_dept, p_comp,
        [{"company_id": 100, "department_id": 1, "min_count": 2, "min_ratio": 0.4},
         {"company_id": 100, "department_id": 2, "min_count": 2, "min_ratio": 0.4}],
    )
    assert info["feasible"] is True
    assert m is not None and len(m) == 4

    # Infeasible: ask for 3 from dept 1 when only 2 exist
    m2, info2 = solve_diversity_milp(
        s_prefs, p_prefs, quotas, s_dept, p_comp,
        [{"company_id": 100, "department_id": 1, "min_count": 3, "min_ratio": 0.0}],
    )
    assert info2["feasible"] is False
    assert m2 is None
    assert len(info2["conflicts"]) >= 1


def test_dorm_grouping_clique_mutual_and_capacity():
    applicants = [
        {"student_id": i, "gender": "male", "preferred_capacity": 4, "priority": 1}
        for i in range(1, 5)
    ]
    rooms = [
        {"room_id": 10, "capacity": 2, "gender_policy": "male", "room_number": "A101"},
        {"room_id": 11, "capacity": 2, "gender_policy": "male", "room_number": "A102"},
        {"room_id": 1, "capacity": 4, "gender_policy": "male", "room_number": "A201"},
    ]
    # Complete mutual 4-clique MUST be placed intact into the 4-person room (room_id=1),
    # NOT split into the two 2-person rooms!
    prefs = {i: [j for j in range(1, 5) if j != i] for i in range(1, 5)}
    res = partition_and_assign_rooms(applicants, rooms, prefs, policy="clique_mutual")
    assert res["metrics"]["assigned_count"] == 4
    assert res["metrics"]["policy_compatible_rooms"] == 1
    assert res["metrics"]["mutual_pairs_satisfied"] == 6
    assert all(rid == 1 for rid in res["assignments"].values())


def test_mallows_generator():
    prefs = generate_mallows_preferences(list(range(10)), num_agents=20, phi=0.5, list_length=5, seed=1)
    assert len(prefs) == 20
    assert all(len(p) == 5 and len(set(p)) == 5 for p in prefs)
