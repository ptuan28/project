"""T3: Hungarian Algorithm (Kuhn–Munkres) for Assignment Problem.

Implements the classic O(n^3) potential-based shortest augmenting path variant
(Tomizawa / Jonker–Volgenant style) from scratch. Handles rectangular/unbalanced
matrices by padding with dummy rows/columns.

Time complexity:  O(n^3) where n = max(rows, cols)
Space complexity: O(n^2)
"""

from __future__ import annotations

from typing import Any

import numpy as np


def hungarian_min_cost(cost_matrix: np.ndarray | list[list[float]]) -> tuple[list[tuple[int, int]], float, dict[str, Any]]:
    """Solve minimum-cost assignment for any (m x k) matrix.

    Returns:
        assignments: list of (row, col) pairs within the original matrix bounds
        total_cost: sum of cost_matrix[r, c] for assigned pairs
        stats: metadata including dual potentials u, v for optimality verification.
    """
    mat = np.asarray(cost_matrix, dtype=np.float64)
    if mat.ndim != 2:
        raise ValueError("cost_matrix must be 2D")
    orig_m, orig_k = mat.shape
    if orig_m == 0 or orig_k == 0:
        return [], 0.0, {"n": 0, "time_complexity": "O(n^3)"}

    transposed = False
    if orig_m > orig_k:
        work = mat.T
        transposed = True
    else:
        work = mat

    m, n = work.shape  # guaranteed m <= n
    # 1-indexed arrays for classic O(m^2 * n) <= O(n^3) Kuhn-Munkres
    u = [0.0] * (m + 1)
    v = [0.0] * (n + 1)
    p = [0] * (n + 1)
    way = [0] * (n + 1)

    work_list = work.tolist()
    inf = float("inf")

    for i in range(1, m + 1):
        p[0] = i
        j0 = 0
        minv = [inf] * (n + 1)
        used = [False] * (n + 1)
        row_i = work_list[i - 1]
        while True:
            used[j0] = True
            i0 = p[j0]
            delta = inf
            j1 = 0
            row_i0 = work_list[i0 - 1]
            ui0 = u[i0]
            for j in range(1, n + 1):
                if not used[j]:
                    cur = row_i0[j - 1] - ui0 - v[j]
                    if cur < minv[j]:
                        minv[j] = cur
                        way[j] = j0
                    if minv[j] < delta:
                        delta = minv[j]
                        j1 = j
            for j in range(0, n + 1):
                if used[j]:
                    u[p[j]] += delta
                    v[j] -= delta
                else:
                    minv[j] -= delta
            j0 = j1
            if p[j0] == 0:
                break
        while True:
            j1 = way[j0]
            p[j0] = p[j1]
            j0 = j1
            if j0 == 0:
                break

    assignments: list[tuple[int, int]] = []
    total_cost = 0.0
    for j in range(1, n + 1):
        i = p[j]
        if i != 0:
            r, c = (j - 1, i - 1) if transposed else (i - 1, j - 1)
            assignments.append((r, c))
            total_cost += float(mat[r, c])

    assignments.sort()
    stats = {
        "rows": orig_m,
        "cols": orig_k,
        "n_padded": max(orig_m, orig_k),
        "transposed": transposed,
        "total_cost": float(total_cost),
        "time_complexity": "O(n^3)",
        "space_complexity": "O(n^2)",
        "dual_u": u[1:],
        "dual_v": v[1:],
    }
    return assignments, float(total_cost), stats


def hungarian_max_weight(
    utility_matrix: np.ndarray | list[list[float]],
    forbid_zero_or_neg: bool = False,
) -> tuple[list[tuple[int, int]], float, dict[str, Any]]:
    """Solve maximum-weight assignment by transforming cost = max_val - utility."""
    mat = np.asarray(utility_matrix, dtype=np.float64)
    if mat.ndim != 2:
        raise ValueError("utility_matrix must be 2D")
    orig_m, orig_k = mat.shape
    if orig_m == 0 or orig_k == 0:
        return [], 0.0, {"n": 0, "total_utility": 0.0}

    max_val = float(np.max(mat))
    cost = max_val - mat
    raw_pairs, _, stats = hungarian_min_cost(cost)
    if forbid_zero_or_neg:
        pairs = [(r, c) for r, c in raw_pairs if mat[r, c] > 0]
    else:
        pairs = raw_pairs
    total_utility = sum(float(mat[r, c]) for r, c in pairs)
    stats["total_utility"] = float(total_utility)
    return pairs, float(total_utility), stats
