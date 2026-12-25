"""T6: Rotations, Rotation Poset, Min-Cut Egalitarian Optimization, and Enumeration.

Implements:
- Extended Gale–Shapley shortlist reduction.
- Exact rotation discovery & elimination (Gusfield & Irving, 1989).
- Rotation poset construction (Type 1 and Type 2 predecessor edges).
- Exact egalitarian stable matching via maximum-weight closed subset reduced to
  s-t minimum cut (Irving, Leather & Gusfield, 1987) using Edmonds–Karp max-flow.
- Exact backtracking enumeration of all stable matchings for small instances (n <= 10).
"""

from __future__ import annotations

from collections import deque
from typing import Any

from app.algorithms.gale_shapley import gale_shapley_one_to_one

_INF = 10**9


def _is_stable_1to1(
    matching: dict[int, int],
    student_prefs: dict[int, list[int]],
    position_prefs: dict[int, list[int]],
) -> bool:
    stu_rank = {s: {p: i for i, p in enumerate(pl)} for s, pl in student_prefs.items()}
    pos_rank = {p: {s: i for i, s in enumerate(sl)} for p, sl in position_prefs.items()}
    inv = {p: s for s, p in matching.items()}

    for s, slist in student_prefs.items():
        cur_p = matching.get(s)
        cur_sr = stu_rank[s].get(cur_p, len(slist) + 1) if cur_p is not None else len(slist) + 1
        for p in slist:
            if stu_rank[s][p] >= cur_sr:
                break
            if s not in pos_rank.get(p, {}):
                continue
            cur_s = inv.get(p)
            if cur_s is None or pos_rank[p][s] < pos_rank[p].get(cur_s, _INF):
                return False
    return True


def _egalitarian_cost(
    matching: dict[int, int],
    student_prefs: dict[int, list[int]],
    position_prefs: dict[int, list[int]],
) -> int:
    stu_rank = {s: {p: i + 1 for i, p in enumerate(pl)} for s, pl in student_prefs.items()}
    pos_rank = {p: {s: i + 1 for i, s in enumerate(sl)} for p, sl in position_prefs.items()}
    return sum(stu_rank[s][p] + pos_rank[p][s] for s, p in matching.items())


def _extended_gs_lists(
    student_prefs: dict[int, list[int]],
    position_prefs: dict[int, list[int]],
) -> tuple[dict[int, list[int]], dict[int, list[int]], dict[int, int], dict[int, int]]:
    """Compute student-proposing extended GS-lists and M_0 (student-optimal matching)."""
    pos_rank = {p: {s: i for i, s in enumerate(sl)} for p, sl in position_prefs.items()}
    stu_lists: dict[int, list[int]] = {
        s: [p for p in sl if p in pos_rank and s in pos_rank[p]]
        for s, sl in student_prefs.items()
    }
    pos_lists: dict[int, list[int]] = {
        p: [s for s in pl if s in stu_lists and p in stu_lists[s]]
        for p, pl in position_prefs.items()
    }

    free = deque(s for s, lst in stu_lists.items() if lst)
    cur_stu_match: dict[int, int] = {}
    cur_pos_match: dict[int, int] = {}

    def delete_pair(s: int, p: int) -> None:
        if p in stu_lists[s]:
            stu_lists[s].remove(p)
        if s in pos_lists[p]:
            pos_lists[p].remove(s)

    while free:
        s = free.popleft()
        if not stu_lists[s]:
            continue
        p = stu_lists[s][0]
        if p in cur_pos_match:
            old_s = cur_pos_match[p]
            if pos_rank[p][s] < pos_rank[p][old_s]:
                del cur_stu_match[old_s]
                free.append(old_s)
            else:
                delete_pair(s, p)
                free.append(s)
                continue
        cur_stu_match[s] = p
        cur_pos_match[p] = s
        # Delete all successors of s in p's list
        idx = pos_lists[p].index(s)
        for t in list(pos_lists[p][idx + 1 :]):
            delete_pair(t, p)

    return stu_lists, pos_lists, cur_stu_match, cur_pos_match


def find_rotations_and_poset(
    student_prefs: dict[int, list[int]],
    position_prefs: dict[int, list[int]],
) -> dict[str, Any]:
    """Discover all rotations and construct the rotation poset (Gusfield & Irving, 1989).

    Returns rotations (with egalitarian weight savings), poset precedence edges (u -> v
    meaning rotation u must be eliminated before rotation v), M_0 (student-optimal),
    and M_z (position-optimal).
    """
    stu_rank = {s: {p: i + 1 for i, p in enumerate(pl)} for s, pl in student_prefs.items()}
    pos_rank = {p: {s: i + 1 for i, s in enumerate(sl)} for p, sl in position_prefs.items()}

    # Compute M_0 via extended GS-lists and M_z via position-proposing GS
    s_lists, p_lists, m0, p_inv = _extended_gs_lists(student_prefs, position_prefs)
    mz_rev, _ = gale_shapley_one_to_one(position_prefs, student_prefs)
    mz = {s: p for p, s in mz_rev.items()}

    # Snapshot initial GS-lists for poset edge construction
    init_s_lists = {s: list(lst) for s, lst in s_lists.items()}

    # Keep mutable working copies
    cur_s = dict(m0)
    cur_p = dict(p_inv)
    work_s = {s: list(lst) for s, lst in s_lists.items()}
    work_p = {p: list(lst) for p, lst in p_lists.items()}

    def delete_pair(s: int, p: int) -> None:
        if p in work_s[s]:
            work_s[s].remove(p)
        if s in work_p[p]:
            work_p[p].remove(s)

    rotations: list[dict[str, Any]] = []
    # For poset construction:
    # type1_label[(s, p)] = rot_id where s leaves p
    # type2_label[(s, p)] = rot_id where p rejects s (deletes (s, p)) during elimination
    type1_label: dict[tuple[int, int], int] = {}
    type2_label: dict[tuple[int, int], int] = {}

    def next_candidate(s: int) -> int | None:
        if s not in cur_s or s not in mz or cur_s[s] == mz[s]:
            return None
        lst = work_s[s]
        if len(lst) < 2:
            return None
        # First position strictly after current match in reduced GS-list
        return lst[1]

    while True:
        # Find any student whose current match is not yet their position-optimal match
        start = next((s for s in sorted(cur_s) if s in mz and cur_s[s] != mz[s]), None)
        if start is None:
            break

        path: list[int] = []
        pos_in_path: dict[int, int] = {}
        cur = start
        cycle_start: int | None = None

        while cur is not None:
            if cur in pos_in_path:
                cycle_start = pos_in_path[cur]
                break
            nxt_p = next_candidate(cur)
            if nxt_p is None or nxt_p not in cur_p:
                break
            pos_in_path[cur] = len(path)
            path.append(cur)
            cur = cur_p[nxt_p]

        if cycle_start is None:
            break

        cycle_students = path[cycle_start:]
        k = len(cycle_students)
        rot_id = len(rotations)
        pairs: list[tuple[int, int]] = [(s, cur_s[s]) for s in cycle_students]
        # Each s_i moves from p_i to p_{(i+1) mod k}
        weight_saving = 0
        for i in range(k):
            s_i, p_i = pairs[i]
            _, p_next = pairs[(i + 1) % k]
            old_cost = stu_rank[s_i][p_i] + pos_rank[p_i][s_i]
            new_cost = stu_rank[s_i][p_next] + pos_rank[p_next][s_i]
            weight_saving += old_cost - new_cost

        rotations.append(
            {
                "id": rot_id,
                "pairs": pairs,
                "weight_saving": weight_saving,
            }
        )

        # Eliminate the rotation
        for i in range(k):
            s_i, p_i = pairs[i]
            type1_label[(s_i, p_i)] = rot_id
            _, p_next = pairs[(i + 1) % k]
            # Remove old match (s_i, p_i) from s_i's list head
            delete_pair(s_i, p_i)
            # Assign s_i to p_next
            cur_s[s_i] = p_next
            cur_p[p_next] = s_i
            # Delete all successors of s_i in p_next's list (type 2 labels)
            if s_i in work_p[p_next]:
                idx = work_p[p_next].index(s_i)
                for t in list(work_p[p_next][idx + 1 :]):
                    if (t, p_next) not in type2_label:
                        type2_label[(t, p_next)] = rot_id
                    delete_pair(t, p_next)

    # Build directed precedence edges u -> v (u must precede v)
    edges_set: set[tuple[int, int]] = set()
    for s, lst in init_s_lists.items():
        # Rule 1: consecutive type-1 labels along s's GS-list
        prev_t1: int | None = None
        for p in lst:
            r1 = type1_label.get((s, p))
            if r1 is not None:
                if prev_t1 is not None and prev_t1 != r1:
                    edges_set.add((prev_t1, r1))
                prev_t1 = r1
        # Rule 2: if (s, p) has type-2 label r2, it must precede the first type-1 label r1 after p
        next_t1: int | None = None
        for p in reversed(lst):
            r2 = type2_label.get((s, p))
            if r2 is not None and next_t1 is not None and r2 != next_t1:
                edges_set.add((r2, next_t1))
            r1 = type1_label.get((s, p))
            if r1 is not None:
                next_t1 = r1

    return {
        "student_optimal": m0,
        "position_optimal": mz,
        "rotations": rotations,
        "poset_edges": sorted(edges_set),
    }


def _min_cut_closed_subset(
    weights: list[int],
    edges: list[tuple[int, int]],
) -> tuple[set[int], int]:
    """Find a downward-closed subset C of nodes maximizing sum(weights[i] for i in C).

    Reduction (Irving, Leather & Gusfield, 1987):
    - Edge S -> i of capacity w_i if w_i > 0.
    - Edge i -> T of capacity -w_i if w_i < 0.
    - Edge v -> u of capacity INF for every precedence edge u -> v (u precedes v).
    Returns (selected_rotation_ids, total_weight_saving).
    """
    num_r = len(weights)
    if num_r == 0:
        return set(), 0

    src = num_r
    snk = num_r + 1
    total_nodes = num_r + 2

    cap: list[dict[int, int]] = [{} for _ in range(total_nodes)]

    def add_edge(u: int, v: int, c: int) -> None:
        cap[u][v] = cap[u].get(v, 0) + c
        cap[v].setdefault(u, 0)

    pos_sum = 0
    for i, w in enumerate(weights):
        if w > 0:
            add_edge(src, i, w)
            pos_sum += w
        elif w < 0:
            add_edge(i, snk, -w)

    for u, v in edges:
        # u precedes v: if v in C then u in C => infinite edge v -> u
        add_edge(v, u, _INF)

    # Edmonds–Karp max flow
    max_flow = 0
    while True:
        parent: list[int] = [-1] * total_nodes
        parent[src] = src
        q: deque[int] = deque([src])
        while q and parent[snk] == -1:
            u = q.popleft()
            for v, c in cap[u].items():
                if c > 0 and parent[v] == -1:
                    parent[v] = u
                    q.append(v)
        if parent[snk] == -1:
            break
        # Find bottleneck
        flow = _INF
        v = snk
        while v != src:
            u = parent[v]
            flow = min(flow, cap[u][v])
            v = u
        # Augment
        v = snk
        while v != src:
            u = parent[v]
            cap[u][v] -= flow
            cap[v][u] += flow
            v = u
        max_flow += flow

    # Nodes reachable from src in residual graph form the optimal closed subset
    reachable: set[int] = set()
    q2: deque[int] = deque([src])
    reachable.add(src)
    while q2:
        u = q2.popleft()
        for v, c in cap[u].items():
            if c > 0 and v not in reachable:
                reachable.add(v)
                q2.append(v)

    chosen = {i for i in range(num_r) if i in reachable}
    total_saving = sum(weights[i] for i in chosen)
    return chosen, total_saving


def find_egalitarian_via_rotations(
    student_prefs: dict[int, list[int]],
    position_prefs: dict[int, list[int]],
) -> tuple[dict[int, int], dict[str, Any]]:
    """Compute an exact egalitarian stable matching in polynomial time via
    rotation poset + min-cut (Irving, Leather & Gusfield, 1987)."""
    poset = find_rotations_and_poset(student_prefs, position_prefs)
    m0 = poset["student_optimal"]
    rotations = poset["rotations"]
    edges = poset["poset_edges"]

    weights = [r["weight_saving"] for r in rotations]
    chosen, saving = _min_cut_closed_subset(weights, edges)

    # Apply chosen rotations in topological order (rotations are already discovered in topo order)
    matching = dict(m0)
    for r in rotations:
        if r["id"] in chosen:
            pairs = r["pairs"]
            k = len(pairs)
            for i in range(k):
                s_i, _ = pairs[i]
                _, p_next = pairs[(i + 1) % k]
                matching[s_i] = p_next

    cost = _egalitarian_cost(matching, student_prefs, position_prefs)
    return matching, {
        "method": "rotation_poset_min_cut",
        "student_optimal": m0,
        "position_optimal": poset["position_optimal"],
        "egalitarian_cost": cost,
        "weight_saving_from_m0": saving,
        "rotations_count": len(rotations),
        "chosen_rotation_ids": sorted(chosen),
        "rotations": rotations,
        "poset_edges": edges,
        "is_stable": _is_stable_1to1(matching, student_prefs, position_prefs),
    }


def enumerate_all_stable_matchings(
    student_prefs: dict[int, list[int]],
    position_prefs: dict[int, list[int]],
    max_results: int = 100,
) -> dict[str, Any]:
    """Enumerate stable matchings for a 1-to-1 instance.

    - Runs the polynomial-time rotation poset + min-cut egalitarian solver for ALL sizes.
    - Also performs exact backtracking enumeration when n <= 10 for oracle comparison.
    """
    students = sorted(student_prefs.keys())
    positions = sorted(position_prefs.keys())

    eg_mc_matching, eg_mc_info = find_egalitarian_via_rotations(student_prefs, position_prefs)
    s_opt = eg_mc_info["student_optimal"]
    p_opt = eg_mc_info["position_optimal"]

    if len(students) > 10 or len(positions) > 10:
        matchings = [s_opt]
        if p_opt != s_opt:
            matchings.append(p_opt)
        return {
            "scope_note": (
                "Full enumeration is limited to n <= 10 to avoid exponential blowup; "
                "egalitarian matching was computed in polynomial time via rotation poset min-cut."
            ),
            "complete_enumeration": False,
            "count": len(matchings),
            "student_optimal": s_opt,
            "position_optimal": p_opt,
            "egalitarian": {
                "matching": eg_mc_matching,
                "egalitarian_cost": eg_mc_info["egalitarian_cost"],
            },
            "rotations": eg_mc_info["rotations"],
            "poset_edges": eg_mc_info["poset_edges"],
            "chosen_rotation_ids": eg_mc_info["chosen_rotation_ids"],
            "matchings": [
                {"matching": m, "egalitarian_cost": _egalitarian_cost(m, student_prefs, position_prefs)}
                for m in matchings
            ],
        }

    results: list[dict[int, int]] = []
    used_pos: set[int] = set()
    current: dict[int, int] = {}

    def backtrack(idx: int) -> None:
        if len(results) >= max_results:
            return
        if idx == len(students):
            if _is_stable_1to1(current, student_prefs, position_prefs):
                results.append(dict(current))
            return
        s = students[idx]
        for p in student_prefs[s]:
            if p in used_pos:
                continue
            if s not in position_prefs.get(p, []):
                continue
            used_pos.add(p)
            current[s] = p
            backtrack(idx + 1)
            del current[s]
            used_pos.remove(p)

    backtrack(0)

    items: list[dict[str, Any]] = [
        {"matching": m, "egalitarian_cost": _egalitarian_cost(m, student_prefs, position_prefs)}
        for m in results
    ]
    items.sort(key=lambda x: int(x["egalitarian_cost"]))

    return {
        "complete_enumeration": len(results) < max_results,
        "count": len(items),
        "student_optimal": s_opt,
        "position_optimal": p_opt,
        "egalitarian": {
            "matching": eg_mc_matching,
            "egalitarian_cost": eg_mc_info["egalitarian_cost"],
        },
        "brute_force_egalitarian_cost": items[0]["egalitarian_cost"] if items else None,
        "rotations": eg_mc_info["rotations"],
        "poset_edges": eg_mc_info["poset_edges"],
        "chosen_rotation_ids": eg_mc_info["chosen_rotation_ids"],
        "matchings": items,
        "method_note": (
            "Egalitarian matching computed via Gusfield–Irving rotation poset & "
            "Irving–Leather–Gusfield min-cut reduction; cross-checked against exact backtracking for n <= 10."
        ),
    }


def find_egalitarian_stable_matching(
    student_prefs: dict[int, list[int]],
    position_prefs: dict[int, list[int]],
) -> tuple[dict[int, int] | None, dict[str, Any]]:
    matching, info = find_egalitarian_via_rotations(student_prefs, position_prefs)
    if not matching:
        return None, info
    return matching, info
