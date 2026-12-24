"""T7: Irving's (1985) Stable Roommates Algorithm (O(n^2) non-bipartite matching).

Includes:
- Phase 1: Proposal/reduction table
- Phase 2: All-or-nothing rotation elimination
- Exact blocking pair checker
- Brute-force oracle for small even n <= 10
- Min-blocking-pairs heuristic fallback when NO stable matching exists.
"""

from __future__ import annotations

import itertools
import random
from typing import Any


def find_roommates_blocking_pairs(
    matching: dict[int, int],
    prefs: dict[int, list[int]],
) -> list[tuple[int, int]]:
    """Return all blocking pairs (a, b) with a < b for a roommate matching."""
    rank = {u: {v: i for i, v in enumerate(lst)} for u, lst in prefs.items()}
    bps: list[tuple[int, int]] = []
    agents = sorted(prefs.keys())
    for i, a in enumerate(agents):
        ma = matching.get(a)
        ra = rank[a].get(ma, len(prefs[a]) + 1) if ma is not None else len(prefs[a]) + 1
        for b in agents[i + 1 :]:
            if matching.get(a) == b:
                continue
            if b not in rank[a] or a not in rank[b]:
                continue
            mb = matching.get(b)
            rb = rank[b].get(mb, len(prefs[b]) + 1) if mb is not None else len(prefs[b]) + 1
            if rank[a][b] < ra and rank[b][a] < rb:
                bps.append((a, b))
    return bps


def irving_stable_roommates(prefs: dict[int, list[int]]) -> tuple[dict[int, int] | None, dict[str, Any]]:
    """Run Irving's (1985) algorithm for the Stable Roommates problem.

    Works for complete strict preference lists over an even number of agents.
    Returns (matching, info) where matching is None if no stable matching exists.
    """
    agents = list(prefs.keys())
    n = len(agents)
    if n == 0:
        return {}, {"stable_exists": True, "phase": 0, "time_complexity": "O(n^2)"}
    if n % 2 != 0:
        return None, {
            "stable_exists": False,
            "reason": f"Số lượng sinh viên ({n}) lẻ nên không thể ghép thành các cặp đầy đủ.",
            "time_complexity": "O(n^2)",
        }

    # Copy mutable reduced preference lists
    table: dict[int, list[int]] = {u: list(prefs[u]) for u in agents}
    rank: dict[int, dict[int, int]] = {
        u: {v: i for i, v in enumerate(prefs[u])} for u in agents
    }

    def remove_pair(a: int, b: int) -> None:
        if b in table[a]:
            table[a].remove(b)
        if a in table[b]:
            table[b].remove(a)

    # --- Phase 1: Proposals ---
    holds: dict[int, int | None] = {u: None for u in agents}
    free_proposers = list(agents)
    idx = 0
    while free_proposers:
        p = free_proposers.pop(0)
        if not table[p]:
            return None, {
                "stable_exists": False,
                "phase": 1,
                "reason": f"Danh sách rút gọn của sinh viên #{p} trở nên rỗng trong Pha 1.",
                "time_complexity": "O(n^2)",
            }
        # Propose to first person in reduced list
        target = table[p][0]
        cur_holder = holds[target]
        if cur_holder is None:
            holds[target] = p
        elif rank[target].get(p, 10**9) < rank[target].get(cur_holder, 10**9):
            holds[target] = p
            free_proposers.append(cur_holder)
        else:
            remove_pair(p, target)
            free_proposers.append(p)
            continue

        # Delete all successors of holds[target] in target's list (symmetrically)
        chosen = holds[target]
        if chosen is not None and chosen in table[target]:
            cut = table[target].index(chosen)
            to_remove = list(table[target][cut + 1 :])
            for r in to_remove:
                remove_pair(target, r)
        idx += 1

    # Check if any list is empty after Phase 1
    if any(len(lst) == 0 for lst in table.values()):
        return None, {
            "stable_exists": False,
            "phase": 1,
            "reason": "Tồn tại danh sách ưu tiên rỗng sau Pha 1.",
            "time_complexity": "O(n^2)",
        }

    # --- Phase 2: All-or-nothing cycle (rotation) elimination ---
    rotations_eliminated = 0
    while True:
        # Find an agent with list length >= 2
        start = next((u for u in agents if len(table[u]) >= 2), None)
        if start is None:
            break  # Every list has length 1 -> stable matching found!

        # Build sequence p_0, q_0, p_1, q_1, ...
        p_seq: list[int] = [start]
        q_seq: list[int] = []
        p_pos: dict[int, int] = {start: 0}

        while True:
            cur_p = p_seq[-1]
            if len(table[cur_p]) < 2:
                return None, {
                    "stable_exists": False,
                    "phase": 2,
                    "reason": "Không tìm được chu trình luân chuyển hợp lệ trong Pha 2.",
                    "rotations_eliminated": rotations_eliminated,
                    "time_complexity": "O(n^2)",
                }
            q = table[cur_p][1]  # second choice
            q_seq.append(q)
            next_p = table[q][-1]  # last choice in q's list
            if next_p in p_pos:
                cycle_start = p_pos[next_p]
                break
            p_pos[next_p] = len(p_seq)
            p_seq.append(next_p)

        # Eliminate the rotation cycle
        cycle_p = p_seq[cycle_start:]
        cycle_q = q_seq[cycle_start:]
        k = len(cycle_p)
        rotations_eliminated += 1

        for i in range(k):
            qi = cycle_q[i]
            pi_plus = cycle_p[(i + 1) % k]
            # Wait: remove (q_i, p_i) and every successor of p_i in q_i's list
            # In standard Irving Phase 2: q_i rejects p_{i+1} (which is at the end)
            # and all successors of p_i in q_i's table.
            pi = cycle_p[i]
            if pi in table[qi]:
                pos_pi = table[qi].index(pi)
                # Remove all strictly after pos_pi
                for r in list(table[qi][pos_pi + 1 :]):
                    remove_pair(qi, r)
            else:
                # Fallback: explicitly remove (q_i, p_{i+1})
                remove_pair(qi, pi_plus)

        if any(len(lst) == 0 for lst in table.values()):
            return None, {
                "stable_exists": False,
                "phase": 2,
                "reason": "Chu trình lẻ (odd rotation) làm rỗng danh sách -> Không tồn tại ghép cặp ổn định.",
                "rotations_eliminated": rotations_eliminated,
                "time_complexity": "O(n^2)",
            }

    matching: dict[int, int] = {}
    for u in agents:
        partner = table[u][0]
        matching[u] = partner

    # Verify symmetry and zero blocking pairs
    symmetric = all(matching.get(matching[u]) == u for u in agents)
    bps = find_roommates_blocking_pairs(matching, prefs)
    if not symmetric or len(bps) > 0:
        return None, {
            "stable_exists": False,
            "phase": 2,
            "reason": "Không tìm được nghiệm ổn định sau khi khử chu trình.",
            "rotations_eliminated": rotations_eliminated,
            "time_complexity": "O(n^2)",
        }

    return matching, {
        "stable_exists": True,
        "rotations_eliminated": rotations_eliminated,
        "blocking_pairs_count": 0,
        "time_complexity": "O(n^2)",
        "space_complexity": "O(n^2)",
    }


def brute_force_stable_roommates(prefs: dict[int, list[int]]) -> dict[int, int] | None:
    """Exact brute-force oracle for small even n <= 10."""
    agents = sorted(prefs.keys())
    n = len(agents)
    if n == 0:
        return {}
    if n % 2 != 0 or n > 10:
        raise ValueError("brute_force_stable_roommates only supports even n <= 10")

    def backtrack(remaining: list[int], cur: dict[int, int]) -> dict[int, int] | None:
        if not remaining:
            if not find_roommates_blocking_pairs(cur, prefs):
                return dict(cur)
            return None
        first = remaining[0]
        for i in range(1, len(remaining)):
            second = remaining[i]
            cur[first] = second
            cur[second] = first
            nxt = remaining[1:i] + remaining[i + 1 :]
            res = backtrack(nxt, cur)
            if res is not None:
                return res
            del cur[first]
            del cur[second]
        return None

    return backtrack(agents, {})


def min_blocking_pairs_roommates(
    prefs: dict[int, list[int]],
    restarts: int = 120,
    seed: int = 42,
) -> tuple[dict[int, int], list[tuple[int, int]]]:
    """Heuristic (local search with random restarts) to minimize blocking pairs
    when no stable roommates matching exists."""
    rng = random.Random(seed)
    agents = list(prefs.keys())
    n = len(agents)
    if n < 2:
        return {}, []

    best_m: dict[int, int] = {}
    best_bps: list[tuple[int, int]] = []
    best_count = 10**9

    for _ in range(restarts):
        order = list(agents)
        rng.shuffle(order)
        m: dict[int, int] = {}
        for i in range(0, n - 1, 2):
            m[order[i]] = order[i + 1]
            m[order[i + 1]] = order[i]

        bps = find_roommates_blocking_pairs(m, prefs)
        # Simple 2-opt swap on blocking pair edges
        for _step in range(30):
            if not bps:
                break
            a, b = rng.choice(bps)
            ma, mb = m.get(a), m.get(b)
            if ma is None or mb is None or ma == b:
                continue
            cand = dict(m)
            cand[a] = b
            cand[b] = a
            cand[ma] = mb
            cand[mb] = ma
            cbps = find_roommates_blocking_pairs(cand, prefs)
            if len(cbps) < len(bps):
                m, bps = cand, cbps

        if len(bps) < best_count:
            best_m, best_bps, best_count = m, bps, len(bps)
            if best_count == 0:
                break

    return best_m, best_bps
