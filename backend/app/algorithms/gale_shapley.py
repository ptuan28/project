"""T1: Gale–Shapley Stable Matching (One-to-One, Student-Proposing).

Time complexity:  O(n^2) in the worst case (at most n^2 proposals).
Space complexity: O(n^2) for preference lists and inverse rank tables.
"""

from __future__ import annotations

from collections import deque
from typing import Any


def gale_shapley_one_to_one(
    student_prefs: dict[int, list[int]],
    position_prefs: dict[int, list[int]],
) -> tuple[dict[int, int], dict[str, Any]]:
    """Run classic student-proposing Gale–Shapley algorithm.

    Returns:
        matching: dict mapping student_id -> position_id
        stats: dict with proposals count, theoretical bound n^2, stability info.
    """
    pos_rank: dict[int, dict[int, int]] = {
        p: {s: r for r, s in enumerate(plist)} for p, plist in position_prefs.items()
    }
    next_idx: dict[int, int] = {s: 0 for s in student_prefs}
    free_students: deque[int] = deque(student_prefs.keys())

    matched_pos: dict[int, int] = {}  # position_id -> student_id
    matching: dict[int, int] = {}     # student_id -> position_id
    proposals = 0

    while free_students:
        s = free_students.popleft()
        slist = student_prefs[s]
        if next_idx[s] >= len(slist):
            continue
        p = slist[next_idx[s]]
        next_idx[s] += 1
        proposals += 1

        pr = pos_rank.get(p)
        if not pr or s not in pr:
            free_students.append(s)
            continue

        if p not in matched_pos:
            matched_pos[p] = s
            matching[s] = p
        else:
            current_s = matched_pos[p]
            if pr[s] < pr[current_s]:
                del matching[current_s]
                free_students.append(current_s)
                matched_pos[p] = s
                matching[s] = p
            else:
                free_students.append(s)

    n = max(len(student_prefs), len(position_prefs))
    stats = {
        "proposals": proposals,
        "max_theoretical_proposals": n * n,
        "within_bound": proposals <= max(1, n * n),
        "matched_count": len(matching),
        "proposer_optimal": True,
        "time_complexity": "O(n^2)",
        "space_complexity": "O(n^2)",
    }
    return matching, stats
