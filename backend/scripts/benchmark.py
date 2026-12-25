"""Real performance benchmark script for MatchHub algorithms.

Targets from specification (Topic 23):
- N1: Gale-Shapley / HR on 10,000 students, 1,000 positions with quotas (< 1s target).
- N2: Hungarian vs scipy.optimize.linear_sum_assignment on 200 random matrices +
      pure-Python 2,000 x 2,000 matrix (< 30s target).
- N3: Irving Stable Roommates AND T6 rotation poset/egalitarian vs brute-force oracle for small n +
      larger n timing.
- N4: Full mode comparison (GS student-optimal, GS position-optimal, Egalitarian min-cut,
      Hopcroft-Karp, Hungarian) on matched_count, total_utility, blocking_pairs, avg ranks.
"""

from __future__ import annotations

import json
import random
import sys
import time
from pathlib import Path

import numpy as np
from scipy.optimize import linear_sum_assignment

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app.algorithms.gale_shapley import gale_shapley_one_to_one
from app.algorithms.hopcroft_karp import hopcroft_karp_many_to_one
from app.algorithms.hospital_residents import hospital_residents_student_proposing
from app.algorithms.hungarian import hungarian_max_weight, hungarian_min_cost
from app.algorithms.metrics import (
    compute_internship_metrics,
    find_blocking_pairs_many_to_one,
    generate_mallows_preferences,
)
from app.algorithms.rotations import enumerate_all_stable_matchings, find_egalitarian_via_rotations
from app.algorithms.stable_roommates import brute_force_stable_roommates, irving_stable_roommates


def bench_hr_10k_1k() -> dict:
    num_students = 10_000
    num_positions = 1_000
    quotas = {p: 10 for p in range(num_positions)}
    rng = random.Random(2026)

    t0 = time.perf_counter()
    pos_ids = list(range(num_positions))
    s_lists = generate_mallows_preferences(pos_ids, num_agents=num_students, phi=0.75, list_length=15, seed=42)
    student_prefs = {s: s_lists[s] for s in range(num_students)}

    applicants_by_pos: list[list[int]] = [[] for _ in range(num_positions)]
    for s, plist in student_prefs.items():
        for p in plist:
            applicants_by_pos[p].append(s)
    position_prefs = {}
    for p, apps in enumerate(applicants_by_pos):
        rng.shuffle(apps)
        position_prefs[p] = apps
    gen_ms = (time.perf_counter() - t0) * 1000.0

    t1 = time.perf_counter()
    matching, stats = hospital_residents_student_proposing(student_prefs, position_prefs, quotas)
    run_s = time.perf_counter() - t1

    t2 = time.perf_counter()
    bps = find_blocking_pairs_many_to_one(matching, student_prefs, position_prefs, quotas)
    verify_s = time.perf_counter() - t2

    return {
        "students": num_students,
        "positions": num_positions,
        "total_quota": sum(quotas.values()),
        "matched_count": len(matching),
        "proposals": stats["proposals"],
        "data_gen_ms": round(gen_ms, 2),
        "runtime_sec": round(run_s, 4),
        "verify_sec": round(verify_s, 4),
        "blocking_pairs": len(bps),
        "target_under_1s": run_s < 1.0,
    }


def bench_hungarian() -> dict:
    rng = np.random.default_rng(123)
    max_diff = 0.0
    t0 = time.perf_counter()
    for _ in range(200):
        m = int(rng.integers(2, 25))
        n = int(rng.integers(2, 25))
        mat = rng.integers(0, 1000, size=(m, n)).astype(np.float64)
        _, total, _ = hungarian_min_cost(mat)
        r, c = linear_sum_assignment(mat)
        diff = abs(total - float(mat[r, c].sum()))
        max_diff = max(max_diff, diff)
    batch_s = time.perf_counter() - t0

    # Measure our OWN pure-Python Hungarian directly on 2,000 x 2,000 (N2 target < 30s)
    mat_2000 = rng.integers(0, 10000, size=(2000, 2000)).astype(np.float64)
    t1 = time.perf_counter()
    _, py_2000_cost, _ = hungarian_min_cost(mat_2000)
    py_2000_s = time.perf_counter() - t1

    t2 = time.perf_counter()
    r2, c2 = linear_sum_assignment(mat_2000)
    scipy_2000_s = time.perf_counter() - t2
    scipy_2000_cost = float(mat_2000[r2, c2].sum())

    return {
        "random_200_max_diff_vs_scipy": max_diff,
        "random_200_total_sec": round(batch_s, 4),
        "python_hungarian_2000x2000_sec": round(py_2000_s, 4),
        "scipy_lsa_2000x2000_sec": round(scipy_2000_s, 4),
        "python_2000_checksum": py_2000_cost,
        "scipy_2000_checksum": scipy_2000_cost,
        "diff_2000x2000": abs(py_2000_cost - scipy_2000_cost),
        "target_under_30s": py_2000_s < 30.0,
    }


def bench_irving_and_t6() -> dict:
    rng = random.Random(7)
    oracle_trials = 40
    matches = 0
    for n in (4, 6, 8):
        agents = list(range(1, n + 1))
        for _ in range(oracle_trials if n <= 6 else 10):
            prefs = {a: rng.sample([b for b in agents if b != a], n - 1) for a in agents}
            im, _ = irving_stable_roommates(prefs)
            bf = brute_force_stable_roommates(prefs)
            if (im is not None) == (bf is not None):
                matches += 1
    total_oracle = oracle_trials * 2 + 10

    # Large n = 200 for Irving
    n = 200
    agents = list(range(1, n + 1))
    prefs_200 = {a: rng.sample([b for b in agents if b != a], n - 1) for a in agents}
    t0 = time.perf_counter()
    im200, _ = irving_stable_roommates(prefs_200)
    irv_200_s = time.perf_counter() - t0

    # T6 rotation poset min-cut vs exact backtracking oracle (n = 4, 5, 6, 7)
    t6_trials = 0
    t6_agreements = 0
    for k in (4, 5, 6, 7):
        for _ in range(25 if k <= 6 else 10):
            sp = {i: rng.sample(range(k), k) for i in range(k)}
            pp = {j: rng.sample(range(k), k) for j in range(k)}
            res = enumerate_all_stable_matchings(sp, pp, max_results=500)
            t6_trials += 1
            if res["egalitarian"]["egalitarian_cost"] == res["brute_force_egalitarian_cost"]:
                t6_agreements += 1

    # Cross-check against reference `matching` library (Wilde, Knight & Gillard, 2020)
    matching_lib_check: dict[str, Any] = {"installed": False}
    try:
        import warnings
        from matching.games import StableMarriage, StableRoommates  # type: ignore[import-untyped]

        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            gs_ok = 0
            for _ in range(30):
                k = 10
                sp = {i: rng.sample(range(k), k) for i in range(k)}
                pp = {j: rng.sample(range(k), k) for j in range(k)}
                m_ours, _ = gale_shapley_one_to_one(sp, pp)
                sol = StableMarriage.create_from_dictionaries(sp, pp).solve(optimal="suitor")
                m_lib = {s.name: p.name for s, p in sol.items()}
                if m_ours == m_lib:
                    gs_ok += 1

            sr_ok = 0
            for _ in range(30):
                k = 10
                ag = list(range(k))
                prefs_sr = {a: rng.sample([b for b in ag if b != a], k - 1) for a in ag}
                m_ours_sr, _ = irving_stable_roommates(prefs_sr)
                sol_sr = StableRoommates.create_from_dictionary(prefs_sr).solve()
                lib_exists = bool(sol_sr) and all(v is not None for v in sol_sr.values())
                if (m_ours_sr is not None) == lib_exists:
                    sr_ok += 1

            matching_lib_check = {
                "installed": True,
                "t1_vs_stable_marriage": f"{gs_ok}/30",
                "t7_vs_stable_roommates": f"{sr_ok}/30",
            }
    except ImportError:
        pass

    return {
        "irving_oracle_trials": total_oracle,
        "irving_oracle_agreements": matches,
        "irving_n_200_runtime_sec": round(irv_200_s, 4),
        "irving_n_200_stable_exists": im200 is not None,
        "t6_egalitarian_oracle_trials": t6_trials,
        "t6_egalitarian_oracle_agreements": t6_agreements,
        "matching_library_crosscheck": matching_lib_check,
    }


def bench_n4_mode_comparison() -> dict:
    """N4: Compare all matching modes + egalitarian vs student-optimal vs position-optimal."""
    n = 40
    rng = random.Random(2026)
    s_prefs = {i: rng.sample(range(n), n) for i in range(n)}
    p_prefs = {j: rng.sample(range(n), n) for j in range(n)}
    quotas = {j: 1 for j in range(n)}
    student_ids = list(range(n))

    m_s_opt, _ = gale_shapley_one_to_one(s_prefs, p_prefs)
    m_p_rev, _ = gale_shapley_one_to_one(p_prefs, s_prefs)
    m_p_opt = {s: p for p, s in m_p_rev.items()}
    m_egal, eg_info = find_egalitarian_via_rotations(s_prefs, p_prefs)
    m_hk, _ = hopcroft_karp_many_to_one(s_prefs, p_prefs, quotas)

    # Hungarian utility matrix matching metrics.py default scoring
    mat = np.zeros((n, n), dtype=np.float64)
    for s in range(n):
        for sr, p in enumerate(s_prefs[s]):
            pr = p_prefs[p].index(s)
            mat[s, p] = float((n - sr) + (n - pr))
    pairs, _, _ = hungarian_max_weight(mat)
    m_hung = {r: c for r, c in pairs}

    modes = {
        "student_optimal_gs": m_s_opt,
        "position_optimal_gs": m_p_opt,
        "egalitarian_min_cut": m_egal,
        "hopcroft_karp": m_hk,
        "hungarian_max_utility": m_hung,
    }
    summary = {}
    for name, m in modes.items():
        met = compute_internship_metrics(m, student_ids, s_prefs, p_prefs, quotas)
        summary[name] = {
            "matched_count": met["matched_count"],
            "total_utility": met["total_utility"],
            "blocking_pairs_count": met["blocking_pairs_count"],
            "avg_student_rank": met["avg_student_rank"],
            "avg_position_rank": met["avg_position_rank"],
            "egalitarian_cost": met["egalitarian_cost"],
        }
    summary["rotations_count"] = eg_info["rotations_count"]
    return summary


if __name__ == "__main__":
    results = {
        "hospital_residents_10k_1k": bench_hr_10k_1k(),
        "hungarian": bench_hungarian(),
        "irving_and_t6": bench_irving_and_t6(),
        "n4_mode_comparison_40x40": bench_n4_mode_comparison(),
    }
    print(json.dumps(results, indent=2))
    out_file = ROOT.parent / "docs" / "benchmark_results.json"
    out_file.parent.mkdir(parents=True, exist_ok=True)
    out_file.write_text(json.dumps(results, indent=2), encoding="utf-8")
