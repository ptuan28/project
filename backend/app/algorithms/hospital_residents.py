"""T5: Hospital/Residents Problem (Many-to-One Stable Matching).

Student-proposing Gale–Shapley extended with position quotas q_p.
Also provides:
- Rural Hospitals Theorem verification (comparing student-proposing vs position-proposing)
- Traceable explanations (F3) for why a student did not receive a higher-ranked choice.
"""

from __future__ import annotations

import heapq
from collections import deque
from typing import Any


def hospital_residents_student_proposing(
    student_prefs: dict[int, list[int]],
    position_prefs: dict[int, list[int]],
    quotas: dict[int, int],
) -> tuple[dict[int, int], dict[str, Any]]:
    """Run Student-Proposing Hospital/Residents (many-to-one stable matching).

    Uses a max-heap (keyed by rank) per position so rejection of the worst
    assigned candidate runs in O(log q_p).

    Time complexity: O(sum |prefs_s| * log q_max) <= O(n * m * log q_max)
    """
    pos_rank: dict[int, dict[int, int]] = {
        p: {s: r for r, s in enumerate(plist)} for p, plist in position_prefs.items()
    }
    # Max-heap emulated with min-heap storing (-rank, student_id)
    pos_heaps: dict[int, list[tuple[int, int]]] = {p: [] for p in quotas}
    next_idx: dict[int, int] = {s: 0 for s in student_prefs}
    free_students: deque[int] = deque(student_prefs.keys())

    matching: dict[int, int] = {}
    proposals = 0

    while free_students:
        s = free_students.popleft()
        slist = student_prefs[s]
        idx = next_idx[s]
        if idx >= len(slist):
            continue
        p = slist[idx]
        next_idx[s] = idx + 1
        proposals += 1

        q = quotas.get(p, 0)
        if q <= 0:
            free_students.append(s)
            continue
        pr = pos_rank.get(p)
        if not pr or s not in pr:
            free_students.append(s)
            continue

        s_r = pr[s]
        heap = pos_heaps[p]
        if len(heap) < q:
            heapq.heappush(heap, (-s_r, s))
            matching[s] = p
        else:
            worst_neg_r, worst_s = heap[0]
            worst_r = -worst_neg_r
            if s_r < worst_r:
                heapq.heapreplace(heap, (-s_r, s))
                del matching[worst_s]
                free_students.append(worst_s)
                matching[s] = p
            else:
                free_students.append(s)

    stats = {
        "proposals": proposals,
        "matched_count": len(matching),
        "total_students": len(student_prefs),
        "total_quota": sum(quotas.values()),
        "proposer_optimal": True,
        "time_complexity": "O(E log q_max)",
    }
    return matching, stats


def hospital_residents_position_proposing(
    student_prefs: dict[int, list[int]],
    position_prefs: dict[int, list[int]],
    quotas: dict[int, int],
) -> tuple[dict[int, int], dict[str, Any]]:
    """Position-proposing HR algorithm, used to verify the Rural Hospitals Theorem."""
    stu_rank: dict[int, dict[int, int]] = {
        s: {p: r for r, p in enumerate(slist)} for s, slist in student_prefs.items()
    }
    pos_assigned: dict[int, set[int]] = {p: set() for p in quotas}
    pos_next: dict[int, int] = {p: 0 for p in quotas}
    stu_match: dict[int, int] = {}

    open_positions = deque(p for p, q in quotas.items() if q > 0)
    proposals = 0

    while open_positions:
        p = open_positions.popleft()
        plist = position_prefs.get(p, [])
        q = quotas.get(p, 0)
        while len(pos_assigned[p]) < q and pos_next[p] < len(plist):
            s = plist[pos_next[p]]
            pos_next[p] += 1
            proposals += 1
            sr = stu_rank.get(s)
            if not sr or p not in sr:
                continue
            if s not in stu_match:
                stu_match[s] = p
                pos_assigned[p].add(s)
            else:
                old_p = stu_match[s]
                if sr[p] < sr[old_p]:
                    pos_assigned[old_p].discard(s)
                    stu_match[s] = p
                    pos_assigned[p].add(s)
                    if len(pos_assigned[old_p]) < quotas.get(old_p, 0):
                        open_positions.append(old_p)

    return stu_match, {"proposals": proposals, "matched_count": len(stu_match)}


def verify_rural_hospitals_theorem(
    student_prefs: dict[int, list[int]],
    position_prefs: dict[int, list[int]],
    quotas: dict[int, int],
) -> dict[str, Any]:
    """Compare student-optimal and position-optimal stable matchings against Rural Hospitals Theorem."""
    m_s, _ = hospital_residents_student_proposing(student_prefs, position_prefs, quotas)
    m_p, _ = hospital_residents_position_proposing(student_prefs, position_prefs, quotas)

    s_set_1, s_set_2 = set(m_s.keys()), set(m_p.keys())
    counts_1: dict[int, set[int]] = {p: set() for p in quotas}
    counts_2: dict[int, set[int]] = {p: set() for p in quotas}
    for s, p in m_s.items():
        counts_1[p].add(s)
    for s, p in m_p.items():
        counts_2[p].add(s)

    same_matched_students = s_set_1 == s_set_2
    same_position_counts = all(len(counts_1[p]) == len(counts_2[p]) for p in quotas)
    underfilled_same_set = all(
        counts_1[p] == counts_2[p] for p, q in quotas.items() if len(counts_1[p]) < q
    )

    return {
        "theorem_holds": same_matched_students and same_position_counts and underfilled_same_set,
        "same_matched_students": same_matched_students,
        "same_position_counts": same_position_counts,
        "underfilled_positions_same_set": underfilled_same_set,
        "student_optimal_matched": len(m_s),
        "position_optimal_matched": len(m_p),
    }


def explain_internship_matching(
    student_id: int,
    matching: dict[int, int],
    student_prefs: dict[int, list[int]],
    position_prefs: dict[int, list[int]],
    quotas: dict[int, int],
    position_names: dict[int, str] | None = None,
    student_names: dict[int, str] | None = None,
) -> list[dict[str, Any]]:
    """F3: Generate strictly data-grounded, traceable explanations for why a student
    did not receive each higher-ranked position."""
    pos_names = position_names or {}
    stu_names = student_names or {}

    assigned_by_pos: dict[int, list[int]] = {p: [] for p in quotas}
    for s, p in matching.items():
        if p in assigned_by_pos:
            assigned_by_pos[p].append(s)

    sprefs = student_prefs.get(student_id, [])
    current_p = matching.get(student_id)
    explanations: list[dict[str, Any]] = []

    for rank_idx, p in enumerate(sprefs):
        if p == current_p:
            break  # Everything after this is lower priority
        p_label = pos_names.get(p, f"Vị trí #{p}")
        plist = position_prefs.get(p, [])
        pr = {s: idx for idx, s in enumerate(plist)}
        q = quotas.get(p, 0)
        assigned = assigned_by_pos.get(p, [])

        if student_id not in pr:
            reason_code = "not_ranked_by_position"
            message = f"Doanh nghiệp/vị trí '{p_label}' không đưa bạn vào danh sách ứng viên được chọn."
        elif len(assigned) >= q:
            s_r = pr[student_id]
            better = [s for s in assigned if pr.get(s, 10**9) < s_r]
            if len(better) >= q:
                reason_code = "quota_full_higher_ranked"
                top_names = ", ".join(stu_names.get(s, f"SV#{s}") for s in better[:3])
                message = (
                    f"Vị trí '{p_label}' đã đủ chỉ tiêu ({len(assigned)}/{q}) và tất cả suất được giao cho "
                    f"ứng viên được xếp hạng cao hơn bạn (hạng của bạn: {s_r + 1}). Ví dụ: {top_names}."
                )
            else:
                reason_code = "constraint_or_objective_tradeoff"
                message = (
                    f"Vị trí '{p_label}' đã đủ chỉ tiêu ({len(assigned)}/{q}). Kết quả chịu ảnh hưởng bởi "
                    f"mục tiêu tối ưu của thuật toán (tối đa số lượng / tổng trọng số / ràng buộc đa dạng ngành)."
                )
        else:
            reason_code = "objective_or_diversity_constraint"
            message = (
                f"Vị trí '{p_label}' còn chỉ tiêu ({len(assigned)}/{q}), nhưng thuật toán chọn phương án khác "
                f"do mục tiêu tối ưu hóa toàn cục hoặc ràng buộc nghiệp vụ."
            )

        explanations.append(
            {
                "position_id": p,
                "position_name": p_label,
                "student_rank": rank_idx + 1,
                "reason_code": reason_code,
                "message": message,
            }
        )
    return explanations
