"""Dormitory Group Partitioning & Room Assignment Layer (capacities 2, 4, 6).

Explicitly separated from Irving Stable Roommates (which only pairs students 2-by-2).
Handles:
- Gender policies (male / female / mixed)
- Room capacities strictly in {2, 4, 6}
- Mutual roommate preferences (derived from both A->B and B->A records)
- Configurable group compatibility policy for 4/6-person rooms:
    * 'clique_mutual' (default): every pair in the room must mutually select each other.
    * 'connected_mutual': the room forms a connected component of mutual edges.
    * 'majority_mutual': at least half of possible pairs are mutual.
"""

from __future__ import annotations

from typing import Any


def _mutual_edges(roommate_prefs: dict[int, list[int]]) -> set[tuple[int, int]]:
    edges: set[tuple[int, int]] = set()
    for a, targets in roommate_prefs.items():
        for b in targets:
            if a != b and a in roommate_prefs.get(b, []):
                edges.add((min(a, b), max(a, b)))
    return edges


def _is_group_compatible(
    group: list[int],
    mutual: set[tuple[int, int]],
    policy: str,
) -> bool:
    k = len(group)
    if k <= 1:
        return True
    pairs = [(min(group[i], group[j]), max(group[i], group[j])) for i in range(k) for j in range(i + 1, k)]
    present = [p for p in pairs if p in mutual]
    if policy == "clique_mutual":
        return len(present) == len(pairs)
    if policy == "connected_mutual":
        adj: dict[int, set[int]] = {u: set() for u in group}
        for a, b in present:
            adj[a].add(b)
            adj[b].add(a)
        seen = {group[0]}
        stack = [group[0]]
        while stack:
            u = stack.pop()
            for v in adj[u]:
                if v not in seen:
                    seen.add(v)
                    stack.append(v)
        return len(seen) == k
    if policy == "majority_mutual":
        return len(present) * 2 >= len(pairs)
    return True


def _find_mutual_cliques(
    students: list[int],
    mutual: set[tuple[int, int]],
    target_size: int,
) -> list[list[int]]:
    """Greedy maximal clique extraction of up to target_size from mutual graph."""
    remaining = set(students)
    adj: dict[int, set[int]] = {u: set() for u in students}
    for a, b in mutual:
        if a in adj and b in adj:
            adj[a].add(b)
            adj[b].add(a)

    groups: list[list[int]] = []
    while remaining:
        # Pick node with highest mutual degree among remaining
        u = max(remaining, key=lambda x: len(adj[x] & remaining))
        group = [u]
        candidates = sorted(adj[u] & remaining, key=lambda x: -len(adj[x] & remaining))
        for c in candidates:
            if len(group) >= target_size:
                break
            if all((min(c, g), max(c, g)) in mutual for g in group):
                group.append(c)
        if len(group) == target_size:
            groups.append(group)
            remaining -= set(group)
        else:
            break
    return groups


def partition_and_assign_rooms(
    applicants: list[dict[str, Any]],
    rooms: list[dict[str, Any]],
    roommate_prefs: dict[int, list[int]],
    policy: str = "clique_mutual",
) -> dict[str, Any]:
    """Assign applicants to rooms respecting gender policy, capacity, and mutual prefs.

    applicants: [{"student_id": int, "gender": str, "preferred_capacity": int|None, "priority": int}]
    rooms: [{"room_id": int, "capacity": int, "gender_policy": str, "room_number": str}]
    """
    mutual = _mutual_edges(roommate_prefs)
    assigned_student_to_room: dict[int, int] = {}
    room_occupants: dict[int, list[int]] = {r["room_id"]: [] for r in rooms}
    room_info: dict[int, dict[str, Any]] = {r["room_id"]: r for r in rooms}

    unassigned = set(a["student_id"] for a in applicants)
    app_by_id = {a["student_id"]: a for a in applicants}

    def gender_compatible(student_gender: str, room_policy: str) -> bool:
        if room_policy == "mixed":
            return True
        return student_gender == room_policy

    # Sort rooms: specific gender policy first, LARGER capacity first (6 -> 4 -> 2)
    # so 6-cliques and 4-cliques are kept intact instead of being split into 2-person rooms.
    sorted_rooms = sorted(
        rooms,
        key=lambda r: (0 if r["gender_policy"] != "mixed" else 1, -r["capacity"], r["room_id"]),
    )

    # Pass 1: Place mutually compatible groups matching exact room capacity (cliques: 6, then 4, then 2)
    for r in sorted_rooms:
        rid = r["room_id"]
        cap = r["capacity"]
        gpol = r["gender_policy"]
        eligible = [sid for sid in unassigned if gender_compatible(app_by_id[sid]["gender"], gpol)]
        if len(eligible) < cap:
            continue
        cliques = _find_mutual_cliques(eligible, mutual, cap)
        if cliques:
            chosen = cliques[0]
            # Keep exact capacity match only for 2-person rooms if preferred, or any exact clique
            room_occupants[rid].extend(chosen)
            for sid in chosen:
                assigned_student_to_room[sid] = rid
                unassigned.discard(sid)

    # Pass 2: Place remaining mutual pairs into rooms with >= 2 free slots (prefer smallest fitting room first)
    rooms_asc = sorted(
        rooms,
        key=lambda r: (0 if r["gender_policy"] != "mixed" else 1, r["capacity"], r["room_id"]),
    )
    for r in rooms_asc:
        rid = r["room_id"]
        cap = r["capacity"]
        gpol = r["gender_policy"]
        free_slots = cap - len(room_occupants[rid])
        if free_slots < 2:
            continue
        for a, b in list(mutual):
            if free_slots < 2:
                break
            if a in unassigned and b in unassigned:
                if gender_compatible(app_by_id[a]["gender"], gpol) and gender_compatible(app_by_id[b]["gender"], gpol):
                    room_occupants[rid].extend([a, b])
                    assigned_student_to_room[a] = rid
                    assigned_student_to_room[b] = rid
                    unassigned.discard(a)
                    unassigned.discard(b)
                    free_slots -= 2

    # Pass 3: Fill remaining available rooms respecting gender policy and capacity
    for r in rooms_asc:
        rid = r["room_id"]
        cap = r["capacity"]
        gpol = r["gender_policy"]
        free_slots = cap - len(room_occupants[rid])
        if free_slots <= 0:
            continue
        eligible = sorted(
            [sid for sid in unassigned if gender_compatible(app_by_id[sid]["gender"], gpol)],
            key=lambda sid: (
                0 if app_by_id[sid].get("preferred_capacity") == cap else 1,
                app_by_id[sid].get("priority", 1),
                sid,
            ),
        )
        for sid in eligible[:free_slots]:
            room_occupants[rid].append(sid)
            assigned_student_to_room[sid] = rid
            unassigned.discard(sid)

    # Audit compatibility & mutual satisfaction
    mutual_pairs_satisfied = 0
    for a, b in mutual:
        if a in assigned_student_to_room and assigned_student_to_room.get(a) == assigned_student_to_room.get(b):
            mutual_pairs_satisfied += 1

    rooms_summary = []
    compatible_rooms_count = 0
    for r in sorted_rooms:
        rid = r["room_id"]
        occ = room_occupants[rid]
        if not occ:
            continue
        comp = _is_group_compatible(occ, mutual, policy)
        if comp:
            compatible_rooms_count += 1
        rooms_summary.append(
            {
                "room_id": rid,
                "room_number": r.get("room_number", str(rid)),
                "capacity": r["capacity"],
                "gender_policy": r["gender_policy"],
                "occupants": occ,
                "occupied_count": len(occ),
                "is_group_compatible": comp,
            }
        )

    return {
        "policy": policy,
        "assignments": assigned_student_to_room,
        "unassigned_students": sorted(unassigned),
        "rooms_summary": rooms_summary,
        "metrics": {
            "total_applicants": len(applicants),
            "assigned_count": len(assigned_student_to_room),
            "unassigned_count": len(unassigned),
            "total_mutual_pairs": len(mutual),
            "mutual_pairs_satisfied": mutual_pairs_satisfied,
            "mutual_satisfaction_pct": (
                round((mutual_pairs_satisfied / len(mutual)) * 100.0, 2) if mutual else 100.0
            ),
            "rooms_used": len(rooms_summary),
            "policy_compatible_rooms": compatible_rooms_count,
            "policy_note": (
                "Chính sách 'clique_mutual' yêu cầu MỌI cặp sinh viên trong phòng 4/6 đều có nguyện vọng "
                "tương hỗ. Giới hạn: số clique đầy đủ kích thước 4 hoặc 6 trong dữ liệu thực tế thường ít."
            ),
        },
    }
