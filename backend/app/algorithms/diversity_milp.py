"""F6: Diversity-Constrained Internship Matching via HiGHS MILP (scipy.optimize.milp).

Formulation:
- Binary variable x_{s,p} in {0, 1} for every admissible edge (s, p).
- Binary variable b_{s,p} in {0, 1} indicating whether (s, p) is a blocking pair.
- Hard constraints:
  1. Each student s assigned to at most 1 position: sum_p x_{s,p} <= 1
  2. Each position p receives at most quota_p students: sum_s x_{s,p} <= quota_p
  3. Department diversity per company c and department d:
       sum_{s in dept d, p in company c} x_{s,p} >= min_count_{c,d}
       sum_{s in dept d, p in company c} x_{s,p} - min_ratio_{c,d} * sum_{all s, p in company c} x_{s,p} >= 0
  4. Linearized stability (Rothblum 1992):
       q_p * sum_{p' >=_s p} x_{s,p'} + sum_{s' >_p s} x_{s',p} + q_p * b_{s,p} >= q_p
- Primary objective (when minimize_blocking_pairs=True, default for F6):
    minimize sum_{s,p} b_{s,p} - eps * sum_{s,p} w_{s,p} * x_{s,p}
  (finds a feasible diversity-respecting matching with the MINIMUM number of
  blocking pairs, breaking ties by maximum utility).
- Detects both hard infeasibility AND conflict with stability, returning clear diagnostics.
"""

from __future__ import annotations

from typing import Any

import numpy as np
from scipy.optimize import Bounds, LinearConstraint, milp  # type: ignore[import-untyped]

from app.algorithms.metrics import find_blocking_pairs_many_to_one


def solve_diversity_milp(
    student_prefs: dict[int, list[int]],
    position_prefs: dict[int, list[int]],
    quotas: dict[int, int],
    student_dept: dict[int, int | None],
    position_company: dict[int, int],
    dept_quotas: list[dict[str, Any]],
    minimize_blocking_pairs: bool = True,
) -> tuple[dict[int, int] | None, dict[str, Any]]:
    """Solve internship matching with company department diversity quotas using HiGHS."""
    edges: list[tuple[int, int]] = []
    weights: list[float] = []

    pos_accepts = {p: set(sl) for p, sl in position_prefs.items()}
    pos_rank = {p: {s: idx for idx, s in enumerate(sl)} for p, sl in position_prefs.items()}
    stu_rank = {s: {p: idx for idx, p in enumerate(pl)} for s, pl in student_prefs.items()}
    max_s_len = max((len(v) for v in student_prefs.values()), default=1)

    for s, plist in student_prefs.items():
        for sr_idx, p in enumerate(plist):
            if p not in quotas or quotas[p] <= 0:
                continue
            accepted = pos_accepts.get(p)
            if accepted is not None and len(accepted) > 0 and s not in accepted:
                continue
            edges.append((s, p))
            pr_idx = pos_rank.get(p, {}).get(s, max_s_len)
            s_score = max_s_len + 1 - (sr_idx + 1)
            p_score = max(len(position_prefs.get(p, [])), 1) + 1 - (pr_idx + 1)
            weights.append(float(s_score + p_score))

    num_edges = len(edges)
    if num_edges == 0:
        return {}, {
            "feasible": True,
            "solver": "HiGHS (scipy.optimize.milp)",
            "matched_count": 0,
            "blocking_pairs_count": 0,
            "conflicts_with_stability": False,
            "stability_warning": None,
        }

    # Index mappings
    edge_by_student: dict[int, list[int]] = {}
    edge_by_position: dict[int, list[int]] = {}
    edge_by_company: dict[int, list[int]] = {}
    edge_by_company_dept: dict[tuple[int, int], list[int]] = {}

    for idx, (s, p) in enumerate(edges):
        edge_by_student.setdefault(s, []).append(idx)
        edge_by_position.setdefault(p, []).append(idx)
        c = position_company.get(p, -1)
        edge_by_company.setdefault(c, []).append(idx)
        d = student_dept.get(s)
        if d is not None:
            edge_by_company_dept.setdefault((c, d), []).append(idx)

    # Pre-check obvious infeasibilities for clear diagnostics
    conflicts: list[str] = []
    for dq in dept_quotas:
        cid = dq["company_id"]
        did = dq["department_id"]
        mc = int(dq.get("min_count", 0))
        available_edges = edge_by_company_dept.get((cid, did), [])
        available_students = len({edges[i][0] for i in available_edges})
        company_total_quota = sum(quotas[p] for p, c in position_company.items() if c == cid)
        if mc > available_students:
            conflicts.append(
                f"Doanh nghiệp #{cid} yêu cầu tối thiểu {mc} SV ngành #{did}, nhưng chỉ có {available_students} ứng viên hợp lệ."
            )
        if mc > company_total_quota:
            conflicts.append(
                f"Doanh nghiệp #{cid} yêu cầu tối thiểu {mc} SV ngành #{did}, vượt tổng chỉ tiêu ({company_total_quota})."
            )

    # Variables: [x_0, ..., x_{m-1}] (+ [b_0, ..., b_{m-1}] when minimize_blocking_pairs)
    num_vars = num_edges * 2 if minimize_blocking_pairs else num_edges

    rows_A: list[list[float]] = []
    lb_list: list[float] = []
    ub_list: list[float] = []

    def add_constraint(coeffs: dict[int, float], lb: float, ub: float) -> None:
        row = [0.0] * num_vars
        for col, val in coeffs.items():
            row[col] = val
        rows_A.append(row)
        lb_list.append(lb)
        ub_list.append(ub)

    # 1. Student <= 1
    for _s, idxs in edge_by_student.items():
        add_constraint({i: 1.0 for i in idxs}, 0.0, 1.0)

    # 2. Position <= quota
    for p, idxs in edge_by_position.items():
        add_constraint({i: 1.0 for i in idxs}, 0.0, float(quotas[p]))

    # 3. Diversity constraints
    for dq in dept_quotas:
        cid = dq["company_id"]
        did = dq["department_id"]
        mc = int(dq.get("min_count", 0))
        mr = float(dq.get("min_ratio", 0.0))

        cd_idxs = edge_by_company_dept.get((cid, did), [])
        c_idxs = edge_by_company.get(cid, [])

        if mc > 0:
            add_constraint({i: 1.0 for i in cd_idxs}, float(mc), np.inf)
        if mr > 0.0 and c_idxs:
            coeffs: dict[int, float] = {}
            for i in c_idxs:
                coeffs[i] = -mr
            for i in cd_idxs:
                coeffs[i] = coeffs.get(i, 0.0) + 1.0
            add_constraint(coeffs, 0.0, np.inf)

    # 4. Stability linearization constraints for blocking pairs
    if minimize_blocking_pairs:
        for idx, (s, p) in enumerate(edges):
            q_p = float(quotas[p])
            s_r = stu_rank[s][p]
            p_r_map = pos_rank.get(p, {})
            # Only enforce when p actually ranks s (or if position has no explicit ranking, skip blocking check)
            if p_r_map and s not in p_r_map:
                continue
            s_r_at_p = p_r_map.get(s, 0)
            c_map: dict[int, float] = {}
            # Student s gets p or better: q_p * sum_{p' >=_s p} x_{s,p'}
            for e_i in edge_by_student.get(s, ()):
                _, p_prime = edges[e_i]
                if stu_rank[s][p_prime] <= s_r:
                    c_map[e_i] = c_map.get(e_i, 0.0) + q_p
            # Position p filled by strictly better students: sum_{s' >_p s} x_{s',p}
            for e_j in edge_by_position.get(p, ()):
                s_prime, _ = edges[e_j]
                if p_r_map and p_r_map.get(s_prime, 10**9) < s_r_at_p:
                    c_map[e_j] = c_map.get(e_j, 0.0) + 1.0
            # Blocking pair slack variable: q_p * b_{s,p}
            c_map[num_edges + idx] = q_p
            add_constraint(c_map, q_p, np.inf)

    A = np.array(rows_A, dtype=np.float64)
    c_obj = np.zeros(num_vars, dtype=np.float64)
    if minimize_blocking_pairs:
        total_possible_w = sum(weights) + 1.0
        eps = 1.0 / (total_possible_w * 10.0)
        for i, w in enumerate(weights):
            c_obj[i] = -eps * w
            c_obj[num_edges + i] = 1.0
    else:
        for i, w in enumerate(weights):
            c_obj[i] = -w

    constraints = LinearConstraint(A, lb_list, ub_list)
    bounds = Bounds(0.0, 1.0)
    integrality = np.ones(num_vars)

    res = milp(c=c_obj, integrality=integrality, bounds=bounds, constraints=constraints)

    if not res.success or res.x is None:
        return None, {
            "feasible": False,
            "solver": "HiGHS (scipy.optimize.milp)",
            "solver_status": int(res.status),
            "solver_message": str(res.message),
            "conflicts": conflicts
            or ["Các ràng buộc đa dạng ngành học mâu thuẫn nhau hoặc không đủ ứng viên để thỏa mãn."],
            "conflicts_with_stability": True,
            "stability_warning": "Không tồn tại ghép cặp nào thỏa mãn đồng thời các ràng buộc đa dạng ngành học.",
        }

    matching: dict[int, int] = {}
    utility = 0.0
    for idx, val in enumerate(res.x[:num_edges]):
        if val > 0.5:
            s, p = edges[idx]
            matching[s] = p
            utility += weights[idx]

    bps = find_blocking_pairs_many_to_one(matching, student_prefs, position_prefs, quotas)
    bp_count = len(bps)
    conflicts_with_stability = bp_count > 0
    warning = (
        f"Ràng buộc đa dạng ngành học mâu thuẫn với tính ổn định: "
        f"ghép cặp ít cặp chặn nhất vẫn còn {bp_count} cặp chặn."
        if conflicts_with_stability
        else None
    )

    return matching, {
        "feasible": True,
        "solver": "HiGHS (scipy.optimize.milp)",
        "solver_status": int(res.status),
        "objective_mode": "min_blocking_pairs" if minimize_blocking_pairs else "max_utility",
        "objective_utility": round(float(utility), 2),
        "matched_count": len(matching),
        "blocking_pairs_count": bp_count,
        "conflicts_with_stability": conflicts_with_stability,
        "stability_warning": warning,
        "constraints_count": len(rows_A),
        "conflicts": [],
    }
