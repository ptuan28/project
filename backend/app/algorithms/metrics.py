"""Common metrics, blocking pair detection, and synthetic Mallows preference generator."""

from __future__ import annotations

import bisect
import random
from typing import Any


def find_blocking_pairs_many_to_one(
    matching: dict[int, int],
    student_prefs: dict[int, list[int]],
    position_prefs: dict[int, list[int]],
    quotas: dict[int, int],
) -> list[dict[str, Any]]:
    """Detect all blocking pairs (s, p) for a many-to-one matching.

    A pair (s, p) blocks matching mu if:
    1. s prefers p over mu(s) (or s is unmatched and finds p acceptable), AND
    2. p has unfilled quota and finds s acceptable, OR p prefers s over its
       worst currently assigned student.
    """
    pos_rank_map: dict[int, dict[int, int]] = {
        p: {s: idx for idx, s in enumerate(plist)} for p, plist in position_prefs.items()
    }
    stu_rank_map: dict[int, dict[int, int]] = {
        s: {p: idx for idx, p in enumerate(slist)} for s, slist in student_prefs.items()
    }

    assigned: dict[int, list[int]] = {p: [] for p in quotas}
    for s, p in matching.items():
        if p in assigned:
            assigned[p].append(s)

    worst_info: dict[int, tuple[int, int] | None] = {}
    for p, slist in assigned.items():
        q = quotas.get(p, 0)
        if len(slist) < q:
            worst_info[p] = None
        else:
            pr = pos_rank_map.get(p, {})
            # Worst student has largest rank index (or inf if unacceptable)
            worst_s = max(slist, key=lambda s: pr.get(s, float("inf")))
            worst_r = pr.get(worst_s, -1)
            worst_info[p] = (worst_s, worst_r)

    blocking: list[dict[str, Any]] = []
    for s, sprefs in student_prefs.items():
        current_p = matching.get(s)
        current_r = stu_rank_map[s].get(current_p, len(sprefs) + 1) if current_p is not None else len(sprefs) + 1
        for p in sprefs:
            if p == current_p:
                break  # Only positions strictly preferred over current match
            if stu_rank_map[s][p] >= current_r:
                continue
            pr = pos_rank_map.get(p, {})
            if s not in pr:
                continue  # p does not find s acceptable
            s_rank_at_p = pr[s]
            q = quotas.get(p, 0)
            if q <= 0:
                continue
            wi = worst_info.get(p)
            if wi is None:
                blocking.append(
                    {
                        "student_id": s,
                        "position_id": p,
                        "reason": (
                            f"Sinh viên #{s} ưu tiên vị trí #{p} hơn kết quả hiện tại, "
                            f"và vị trí #{p} vẫn còn chỉ tiêu trống."
                        ),
                    }
                )
            else:
                worst_s, worst_r = wi
                if worst_r == -1 or s_rank_at_p < worst_r:
                    blocking.append(
                        {
                            "student_id": s,
                            "position_id": p,
                            "reason": (
                                f"Sinh viên #{s} ưu tiên vị trí #{p} hơn kết quả hiện tại, "
                                f"và vị trí #{p} xếp #{s} (hạng {s_rank_at_p + 1}) cao hơn "
                                f"ứng viên hiện tại #{worst_s} (hạng {worst_r + 1 if worst_r >= 0 else 'N/A'})."
                            ),
                        }
                    )
    return blocking


def compute_internship_metrics(
    matching: dict[int, int],
    student_ids: list[int],
    student_prefs: dict[int, list[int]],
    position_prefs: dict[int, list[int]],
    quotas: dict[int, int],
    weights: dict[tuple[int, int], float] | None = None,
) -> dict[str, Any]:
    """Compute standardized evaluation metrics for an internship matching."""
    stu_rank_map = {
        s: {p: idx + 1 for idx, p in enumerate(plist)} for s, plist in student_prefs.items()
    }
    pos_rank_map = {
        p: {s: idx + 1 for idx, s in enumerate(slist)} for p, slist in position_prefs.items()
    }

    matched_count = len(matching)
    total_students = len(student_ids)
    unmatched_count = total_students - matched_count

    total_utility = 0.0
    student_ranks: list[int] = []
    pos_ranks: list[int] = []
    first_choice_count = 0

    max_len = max((len(v) for v in student_prefs.values()), default=1)
    for s, p in matching.items():
        sr = stu_rank_map.get(s, {}).get(p)
        pr = pos_rank_map.get(p, {}).get(s)
        if sr is not None:
            student_ranks.append(sr)
            if sr == 1:
                first_choice_count += 1
        if pr is not None:
            pos_ranks.append(pr)
        if weights is not None:
            total_utility += float(weights.get((s, p), 0.0))
        else:
            s_score = (max_len + 1 - sr) if sr is not None else 0.0
            p_score = (max(len(position_prefs.get(p, [])), 1) + 1 - pr) if pr is not None else 0.0
            total_utility += float(s_score + p_score)

    blocking = find_blocking_pairs_many_to_one(matching, student_prefs, position_prefs, quotas)
    total_quota = sum(quotas.values())
    avg_student_rank = sum(student_ranks) / len(student_ranks) if student_ranks else 0.0
    avg_position_rank = sum(pos_ranks) / len(pos_ranks) if pos_ranks else 0.0
    avg_utility = total_utility / matched_count if matched_count else 0.0
    first_choice_rate = (first_choice_count / total_students) * 100.0 if total_students else 0.0

    return {
        "total_students": total_students,
        "total_positions": len(quotas),
        "total_quota": total_quota,
        "matched_count": matched_count,
        "unmatched_count": unmatched_count,
        "match_rate_pct": round((matched_count / total_students) * 100.0, 2) if total_students else 0.0,
        "total_utility": round(total_utility, 2),
        "avg_utility": round(avg_utility, 2),
        "blocking_pairs_count": len(blocking),
        "is_stable": len(blocking) == 0,
        "avg_student_rank": round(avg_student_rank, 3),
        "avg_position_rank": round(avg_position_rank, 3),
        "first_choice_count": first_choice_count,
        "first_choice_rate_pct": round(first_choice_rate, 2),
        "egalitarian_cost": sum(student_ranks) + sum(pos_ranks),
    }


def generate_mallows_preferences(
    items: list[int],
    num_agents: int,
    phi: float = 0.6,
    list_length: int | None = None,
    seed: int = 42,
) -> list[list[int]]:
    """Generate correlated preference lists using the Repeated Insertion Model for Mallows."""
    rng = random.Random(seed)
    n = len(items)
    k = n if list_length is None else min(n, list_length)
    reference = list(items)
    rng.shuffle(reference)

    # Precompute cumulative insertion probabilities (CDF) for O(log n) bisect lookup
    cdf_table: list[list[float]] = []
    for i in range(n):
        ws = [phi ** (i - j) for j in range(i + 1)]
        total = sum(ws)
        cum = 0.0
        cdf: list[float] = []
        for w in ws:
            cum += w / total
            cdf.append(cum)
        cdf[-1] = 1.0
        cdf_table.append(cdf)

    rand = rng.random
    bisect_left = bisect.bisect_left
    all_prefs: list[list[int]] = []
    for _ in range(num_agents):
        perm: list[int] = []
        insert = perm.insert
        for i in range(n):
            pos = bisect_left(cdf_table[i], rand())
            insert(pos, reference[i])
        all_prefs.append(perm[:k])
    return all_prefs
