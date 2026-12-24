"""Real performance benchmark script for MatchHub algorithms.

Targets from specification:
- N1: Gale-Shapley / HR on 10,000 students, 1,000 positions with quotas (< 1s target).
- N2: Hungarian vs scipy.optimize.linear_sum_assignment on 200 random matrices + large matrix timing.
- N3: Irving Stable Roommates vs brute-force oracle for small n + larger n timing.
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

from app.algorithms.hospital_residents import hospital_residents_student_proposing
from app.algorithms.hungarian import hungarian_min_cost
from app.algorithms.metrics import find_blocking_pairs_many_to_one, generate_mallows_preferences
from app.algorithms.stable_roommates import brute_force_stable_roommates, irving_stable_roommates


def bench_hr_10k_1k() -> dict:
    num_students = 10_000
    num_positions = 1_000
    quotas = {p: 10 for p in range(num_positions)}
    rng = random.Random(2026)

    # Generate correlated preferences (Mallows-like) of length 15 per student
    t0 = time.perf_counter()
    pos_ids = list(range(num_positions))
    s_lists = generate_mallows_preferences(pos_ids, num_agents=num_students, phi=0.75, list_length=15, seed=42)
    student_prefs = {s: s_lists[s] for s in range(num_students)}

    # Build position preference lists over students who applied (fast realistic setup)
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

    # Verify zero blocking pairs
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

    # Measure 500x500 in pure Python and 2000x2000 with SciPy C++ backend
    mat_500 = rng.integers(0, 10000, size=(500, 500)).astype(np.float64)
    t1 = time.perf_counter()
    _, t500, _ = hungarian_min_cost(mat_500)
    py_500_s = time.perf_counter() - t1

    mat_2000 = rng.integers(0, 10000, size=(2000, 2000)).astype(np.float64)
    t2 = time.perf_counter()
    r2, c2 = linear_sum_assignment(mat_2000)
    scipy_2000_s = time.perf_counter() - t2

    return {
        "random_200_max_diff_vs_scipy": max_diff,
        "random_200_total_sec": round(batch_s, 4),
        "python_hungarian_500x500_sec": round(py_500_s, 4),
        "scipy_lsa_2000x2000_sec": round(scipy_2000_s, 4),
        "python_500_checksum": t500,
        "scipy_2000_checksum": float(mat_2000[r2, c2].sum()),
    }


def bench_irving() -> dict:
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

    # Large n = 200
    n = 200
    agents = list(range(1, n + 1))
    prefs_200 = {a: rng.sample([b for b in agents if b != a], n - 1) for a in agents}
    t0 = time.perf_counter()
    im200, info200 = irving_stable_roommates(prefs_200)
    irv_200_s = time.perf_counter() - t0

    return {
        "oracle_trials": total_oracle,
        "oracle_agreements": matches,
        "n_200_runtime_sec": round(irv_200_s, 4),
        "n_200_stable_exists": im200 is not None,
    }


if __name__ == "__main__":
    results = {
        "hospital_residents_10k_1k": bench_hr_10k_1k(),
        "hungarian": bench_hungarian(),
        "irving_roommates": bench_irving(),
    }
    print(json.dumps(results, indent=2))
    out_file = ROOT.parent / "docs" / "benchmark_results.json"
    out_file.parent.mkdir(parents=True, exist_ok=True)
    out_file.write_text(json.dumps(results, indent=2), encoding="utf-8")
