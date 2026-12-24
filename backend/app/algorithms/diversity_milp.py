"""F6: Diversity-Constrained Internship Matching via HiGHS MILP (scipy.optimize.milp).

Formulation:
- Binary variable x_{s,p} in {0, 1} for every admissible edge (s, p).
- Maximize total utility sum_{s,p} w_{s,p} * x_{s,p}.
- Constraints:
  1. Each student s assigned to at most 1 position: sum_p x_{s,p} <= 1
  2. Each position p receives at most quota_p students: sum_s x_{s,p} <= quota_p
  3. Department diversity per company c and department d:
       sum_{s in dept d, p in company c} x_{s,p} >= min_count_{c,d}
       sum_{s in dept d, p in company c} x_{s,p} - min_ratio_{c,d} * sum_{all s, p in company c} x_{s,p} >= 0
- Detects infeasibility and diagnoses which specific diversity constraint cannot be satisfied.
"""

from __future__ import annotations

from typing import Any

import numpy as np
from scipy.optimize import Bounds, LinearConstraint, milp


def solve_diversity_milp(
    student_prefs: dict[int, list[int]],
    position_prefs: dict[int, list[int]],
    quotas: dict[int, int],
    student_dept: dict[int, int | None],
    position_company: dict[int, int],
    dept_quotas: list[dict[str, Any]],
) -> tuple[dict[int, int] | None, dict[str, Any]]:
    """Solve internship matching with company department diversity quotas using HiGHS."""
    # Build admissible edges (s, p)
    edges: list[tuple[int, int]] = []
    weights: list[float] = []

    pos_accepts = {p: set(sl) for p, sl in position_prefs.items()}
    pos_rank = {p: {s: idx for idx, s in enumerate(sl)} for p, sl in position_prefs.items()}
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

    num_vars = len(edges)
    if num_vars == 0:
        return {}, {"feasible": True, "solver": "HiGHS (scipy.optimize.milp)", "matched_count": 0}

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

    A = np.array(rows_A, dtype=np.float64)
    c_obj = -np.array(weights, dtype=np.float64)  # minimize -utility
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
            "conflicts": conflicts or ["Các ràng buộc đa dạng ngành học mâu thuẫn nhau hoặc không đủ ứng viên để thỏa mãn."],
        }

    matching: dict[int, int] = {}
    for idx, val in enumerate(res.x):
        if val > 0.5:
            s, p = edges[idx]
            matching[s] = p

    return matching, {
        "feasible": True,
        "solver": "HiGHS (scipy.optimize.milp)",
        "solver_status": int(res.status),
        "objective_utility": round(float(-res.fun), 2),
        "matched_count": len(matching),
        "constraints_count": len(rows_A),
        "conflicts": [],
    }
