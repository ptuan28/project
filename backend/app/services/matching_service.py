"""Orchestration service for running internship & dormitory matching algorithms
and persisting results atomically inside database transactions."""

from __future__ import annotations

import time
from typing import Any

import numpy as np
from sqlalchemy.orm import Session

from app.algorithms.diversity_milp import solve_diversity_milp
from app.algorithms.dorm_grouping import partition_and_assign_rooms
from app.algorithms.gale_shapley import gale_shapley_one_to_one
from app.algorithms.hopcroft_karp import hopcroft_karp_many_to_one
from app.algorithms.hospital_residents import (
    explain_internship_matching,
    hospital_residents_student_proposing,
)
from app.algorithms.hungarian import hungarian_max_weight
from app.algorithms.metrics import (
    compute_internship_metrics,
    find_blocking_pairs_many_to_one,
)
from app.algorithms.stable_roommates import (
    find_roommates_blocking_pairs,
    irving_stable_roommates,
    min_blocking_pairs_roommates,
)
from app.models.models import (
    BlockingPair,
    CompanyDepartmentQuota,
    DormApplication,
    DormCycle,
    DormMatchingResult,
    InternshipCycle,
    InternshipMatch,
    InternshipPosition,
    MatchingConstraint,
    MatchingRun,
    PositionPreference,
    Room,
    RoomAssignment,
    RoommatePreference,
    Student,
    StudentPreference,
)


def _load_internship_data(db: Session, cycle_id: int) -> dict[str, Any]:
    positions = (
        db.query(InternshipPosition)
        .filter(InternshipPosition.cycle_id == cycle_id)
        .order_by(InternshipPosition.id)
        .all()
    )
    pos_ids = [p.id for p in positions]
    quotas = {p.id: p.quota for p in positions}
    pos_company = {p.id: p.company_id for p in positions}
    pos_names = {p.id: p.title for p in positions}

    sp_rows = (
        db.query(StudentPreference)
        .filter(StudentPreference.cycle_id == cycle_id)
        .order_by(StudentPreference.student_id, StudentPreference.rank)
        .all()
    )
    student_prefs: dict[int, list[int]] = {}
    for row in sp_rows:
        if row.position_id in quotas:
            student_prefs.setdefault(row.student_id, []).append(row.position_id)

    pp_rows = (
        db.query(PositionPreference)
        .filter(PositionPreference.position_id.in_(pos_ids) if pos_ids else False)
        .order_by(PositionPreference.position_id, PositionPreference.rank)
        .all()
    )
    position_prefs: dict[int, list[int]] = {pid: [] for pid in pos_ids}
    score_map: dict[tuple[int, int], float] = {}
    for row in pp_rows:
        position_prefs.setdefault(row.position_id, []).append(row.student_id)
        score_map[(row.student_id, row.position_id)] = row.score

    # For positions with no explicit company ranking yet, allow empty list to be noted
    students = db.query(Student).order_by(Student.id).all()
    student_ids = [s.id for s in students if s.id in student_prefs]
    student_dept = {s.id: s.department_id for s in students}
    student_names = {s.id: s.full_name for s in students}

    dq_rows = (
        db.query(CompanyDepartmentQuota)
        .filter(CompanyDepartmentQuota.cycle_id == cycle_id)
        .all()
    )
    dept_quotas = [
        {
            "company_id": d.company_id,
            "department_id": d.department_id,
            "min_count": d.min_count,
            "min_ratio": d.min_ratio,
        }
        for d in dq_rows
    ]

    return {
        "positions": positions,
        "quotas": quotas,
        "pos_company": pos_company,
        "pos_names": pos_names,
        "student_prefs": student_prefs,
        "position_prefs": position_prefs,
        "score_map": score_map,
        "student_ids": student_ids,
        "student_dept": student_dept,
        "student_names": student_names,
        "dept_quotas": dept_quotas,
    }


def run_internship_matching(
    db: Session,
    cycle_id: int,
    algorithm: str,
    user_id: int | None = None,
    use_diversity_constraints: bool = False,
    notes: str | None = None,
) -> MatchingRun:
    cycle = db.query(InternshipCycle).filter(InternshipCycle.id == cycle_id).first()
    if not cycle:
        raise ValueError(f"Internship cycle {cycle_id} not found")

    data = _load_internship_data(db, cycle_id)
    student_prefs = data["student_prefs"]
    position_prefs = data["position_prefs"]
    quotas = data["quotas"]
    student_ids = data["student_ids"]
    pos_company = data["pos_company"]
    student_dept = data["student_dept"]
    dept_quotas = data["dept_quotas"]

    # If a position has no rankings, default to GPA order among students who applied
    # and record this note explicitly.
    auto_ranked_positions: list[int] = []
    if algorithm in ("gale_shapley", "hospital_residents", "diversity_milp"):
        all_students_gpa = {
            s.id: s.gpa for s in db.query(Student).filter(Student.id.in_(student_ids) if student_ids else False).all()
        }
        for pid, plist in list(position_prefs.items()):
            if not plist:
                applicants = [s for s, sp in student_prefs.items() if pid in sp]
                applicants.sort(key=lambda s: (-all_students_gpa.get(s, 0.0), s))
                position_prefs[pid] = applicants
                auto_ranked_positions.append(pid)

    start_t = time.perf_counter()
    algo_stats: dict[str, Any] = {}
    matching: dict[int, int] | None = {}
    run_status = "completed"

    if algorithm == "gale_shapley":
        # 1-to-1 Gale-Shapley: cap quotas to 1 per position
        one_to_one_quotas = {p: 1 for p in quotas}
        matching, algo_stats = gale_shapley_one_to_one(student_prefs, position_prefs)
        eval_quotas = one_to_one_quotas
    elif algorithm == "hospital_residents":
        matching, algo_stats = hospital_residents_student_proposing(
            student_prefs, position_prefs, quotas
        )
        eval_quotas = quotas
    elif algorithm == "hopcroft_karp":
        matching, algo_stats = hopcroft_karp_many_to_one(
            student_prefs, position_prefs, quotas
        )
        eval_quotas = quotas
    elif algorithm == "hungarian":
        # Build student x expanded_slots utility matrix
        slot_to_pos: list[int] = []
        for p, q in quotas.items():
            slot_to_pos.extend([p] * q)
        if student_ids and slot_to_pos:
            max_len = max((len(v) for v in student_prefs.values()), default=1)
            stu_rank_m = {
                s: {p: i + 1 for i, p in enumerate(pl)} for s, pl in student_prefs.items()
            }
            pos_rank_m = {
                p: {s: i + 1 for i, s in enumerate(sl)} for p, sl in position_prefs.items()
            }
            mat = np.zeros((len(student_ids), len(slot_to_pos)), dtype=np.float64)
            for ri, s in enumerate(student_ids):
                sr_map = stu_rank_m.get(s, {})
                for ci, p in enumerate(slot_to_pos):
                    if p not in sr_map:
                        continue
                    pr_map = pos_rank_m.get(p, {})
                    if pr_map and s not in pr_map:
                        continue
                    s_score = max_len + 1 - sr_map[p]
                    p_score = (len(pr_map) + 1 - pr_map[s]) if pr_map else 1
                    mat[ri, ci] = float(s_score + p_score)
            pairs, total_u, algo_stats = hungarian_max_weight(mat, forbid_zero_or_neg=True)
            matching = {student_ids[r]: slot_to_pos[c] for r, c in pairs}
            algo_stats["total_utility"] = total_u
        else:
            matching = {}
            algo_stats = {"matched_count": 0, "total_utility": 0.0}
        eval_quotas = quotas
    elif algorithm == "diversity_milp" or use_diversity_constraints:
        matching, algo_stats = solve_diversity_milp(
            student_prefs, position_prefs, quotas, student_dept, pos_company, dept_quotas
        )
        if matching is None:
            run_status = "infeasible"
            matching = {}
        eval_quotas = quotas
    else:
        raise ValueError(f"Unsupported algorithm: {algorithm}")

    runtime_ms = (time.perf_counter() - start_t) * 1000.0
    metrics = compute_internship_metrics(
        matching, student_ids, student_prefs, position_prefs, eval_quotas
    )
    metrics["algorithm_stats"] = algo_stats
    if auto_ranked_positions:
        metrics["auto_ranked_positions_by_gpa"] = auto_ranked_positions
    if algorithm == "gale_shapley":
        metrics["note"] = "T1 Gale–Shapley 1–1 giới hạn mỗi vị trí nhận tối đa 1 sinh viên."

    blocking = find_blocking_pairs_many_to_one(matching, student_prefs, position_prefs, eval_quotas)

    # Atomic persistence
    run = MatchingRun(
        internship_cycle_id=cycle_id,
        dorm_cycle_id=None,
        run_type="internship",
        algorithm=algorithm,
        status=run_status,
        is_published=False,
        created_by=user_id,
        runtime_ms=round(runtime_ms, 3),
        metrics=metrics,
        notes=notes,
    )
    db.add(run)
    db.flush()

    stu_rank_lookup = {
        s: {p: i + 1 for i, p in enumerate(pl)} for s, pl in student_prefs.items()
    }
    pos_rank_lookup = {
        p: {s: i + 1 for i, s in enumerate(sl)} for p, sl in position_prefs.items()
    }
    max_s_len = max((len(v) for v in student_prefs.values()), default=1)

    for s, p in matching.items():
        sr = stu_rank_lookup.get(s, {}).get(p)
        pr = pos_rank_lookup.get(p, {}).get(s)
        s_score = (max_s_len + 1 - sr) if sr else 0
        p_score = (max(len(position_prefs.get(p, [])), 1) + 1 - pr) if pr else 0
        db.add(
            InternshipMatch(
                matching_run_id=run.id,
                student_id=s,
                position_id=p,
                student_rank=sr,
                position_rank=pr,
                total_score=float(s_score + p_score),
            )
        )

    for bp in blocking:
        db.add(
            BlockingPair(
                matching_run_id=run.id,
                student_id=bp["student_id"],
                position_id=bp["position_id"],
                reason=bp["reason"],
            )
        )

    if use_diversity_constraints or algorithm == "diversity_milp":
        for dq in dept_quotas:
            db.add(
                MatchingConstraint(
                    matching_run_id=run.id,
                    constraint_type="company_department_quota",
                    constraint_value=dq,
                    is_hard_constraint=True,
                )
            )

    db.commit()
    db.refresh(run)
    return run


def get_student_explanation_for_run(
    db: Session, run_id: int, student_id: int
) -> dict[str, Any]:
    run = db.query(MatchingRun).filter(MatchingRun.id == run_id).first()
    if not run or run.run_type != "internship" or run.internship_cycle_id is None:
        raise ValueError("Internship matching run not found")

    data = _load_internship_data(db, run.internship_cycle_id)
    matches = (
        db.query(InternshipMatch)
        .filter(InternshipMatch.matching_run_id == run_id)
        .all()
    )
    matching = {m.student_id: m.position_id for m in matches}
    quotas = {p: 1 for p in data["quotas"]} if run.algorithm == "gale_shapley" else data["quotas"]

    reasons = explain_internship_matching(
        student_id=student_id,
        matching=matching,
        student_prefs=data["student_prefs"],
        position_prefs=data["position_prefs"],
        quotas=quotas,
        position_names=data["pos_names"],
        student_names=data["student_names"],
    )
    assigned_pos_id = matching.get(student_id)
    return {
        "matching_run_id": run_id,
        "algorithm": run.algorithm,
        "student_id": student_id,
        "assigned_position_id": assigned_pos_id,
        "assigned_position_name": data["pos_names"].get(assigned_pos_id) if assigned_pos_id else None,
        "explanations": reasons,
    }


def run_dorm_matching(
    db: Session,
    cycle_id: int,
    algorithm: str = "dorm_grouping",
    group_policy: str | None = None,
    user_id: int | None = None,
    notes: str | None = None,
) -> MatchingRun:
    cycle = db.query(DormCycle).filter(DormCycle.id == cycle_id).first()
    if not cycle:
        raise ValueError(f"Dorm cycle {cycle_id} not found")

    policy = group_policy or cycle.group_policy or "clique_mutual"
    apps = (
        db.query(DormApplication)
        .filter(DormApplication.cycle_id == cycle_id)
        .order_by(DormApplication.priority, DormApplication.id)
        .all()
    )
    app_student_ids = [a.student_id for a in apps]
    students = (
        db.query(Student)
        .filter(Student.id.in_(app_student_ids) if app_student_ids else False)
        .all()
    )
    student_map = {s.id: s for s in students}

    applicants = [
        {
            "student_id": a.student_id,
            "gender": student_map[a.student_id].gender,
            "preferred_capacity": a.preferred_capacity,
            "priority": a.priority,
        }
        for a in apps
        if a.student_id in student_map
    ]

    rooms_orm = (
        db.query(Room)
        .filter(Room.status != "maintenance")
        .order_by(Room.capacity, Room.id)
        .all()
    )
    rooms = [
        {
            "room_id": r.id,
            "capacity": r.capacity,
            "gender_policy": r.gender_policy,
            "room_number": r.room_number,
        }
        for r in rooms_orm
    ]

    pref_rows = (
        db.query(RoommatePreference)
        .filter(RoommatePreference.cycle_id == cycle_id)
        .order_by(RoommatePreference.requester_id, RoommatePreference.rank)
        .all()
    )
    roommate_prefs: dict[int, list[int]] = {a["student_id"]: [] for a in applicants}
    for row in pref_rows:
        if row.requester_id in roommate_prefs and row.target_id in roommate_prefs:
            roommate_prefs[row.requester_id].append(row.target_id)

    start_t = time.perf_counter()
    assignments: dict[int, int] = {}
    metrics: dict[str, Any] = {}
    blocking_pairs_dorm: list[tuple[int, int]] = []
    run_status = "completed"

    if algorithm == "irving_roommates":
        # Complete preference lists per gender group using mutual prefs first, then remaining IDs
        by_gender: dict[str, list[int]] = {}
        for a in applicants:
            by_gender.setdefault(a["gender"], []).append(a["student_id"])

        total_pairs = 0
        stable_all = True
        pair_results: list[dict[str, Any]] = []
        used_room_ids: set[int] = set()

        for g, g_students in by_gender.items():
            if len(g_students) < 2:
                continue
            # Ensure even count for Irving by leaving out last student if odd
            active = list(g_students)
            leftover = None
            if len(active) % 2 == 1:
                leftover = active.pop()
                stable_all = False

            full_prefs: dict[int, list[int]] = {}
            for u in active:
                ranked = [v for v in roommate_prefs.get(u, []) if v in active and v != u]
                rest = [v for v in active if v != u and v not in ranked]
                full_prefs[u] = ranked + rest

            matching, info = irving_stable_roommates(full_prefs)
            if matching is None:
                stable_all = False
                matching, bps = min_blocking_pairs_roommates(full_prefs)
                blocking_pairs_dorm.extend(bps)
                info["fallback_min_bp"] = True
                info["fallback_blocking_pairs"] = len(bps)
            else:
                bps = find_roommates_blocking_pairs(matching, full_prefs)
                blocking_pairs_dorm.extend(bps)

            # Assign formed pairs into compatible available rooms
            seen_u: set[int] = set()
            eligible_rooms = [
                r for r in rooms
                if r["room_id"] not in used_room_ids
                and (r["gender_policy"] == "mixed" or r["gender_policy"] == g)
            ]
            room_slots_left = {r["room_id"]: r["capacity"] for r in eligible_rooms}
            room_idx = 0
            for u in active:
                if u in seen_u:
                    continue
                v = matching.get(u)
                if v is None or v in seen_u:
                    continue
                seen_u.add(u)
                seen_u.add(v)
                total_pairs += 1
                # Pick first room with >= 2 slots
                while room_idx < len(eligible_rooms) and room_slots_left[eligible_rooms[room_idx]["room_id"]] < 2:
                    room_idx += 1
                if room_idx < len(eligible_rooms):
                    rid = eligible_rooms[room_idx]["room_id"]
                    assignments[u] = rid
                    assignments[v] = rid
                    room_slots_left[rid] -= 2
                    pair_results.append({"students": [u, v], "room_id": rid})
            if leftover is not None:
                pair_results.append({"students": [leftover], "room_id": None})

        metrics = {
            "algorithm": "irving_roommates",
            "total_applicants": len(applicants),
            "assigned_count": len(assignments),
            "unassigned_count": len(applicants) - len(assignments),
            "pairs_formed": total_pairs,
            "is_stable": stable_all and len(blocking_pairs_dorm) == 0,
            "blocking_pairs_count": len(blocking_pairs_dorm),
            "pairs": pair_results,
            "note": "Irving Stable Roommates chỉ ghép từng cặp 2 người; sau đó các cặp được xếp vào phòng tương thích.",
        }
    else:
        grouped = partition_and_assign_rooms(applicants, rooms, roommate_prefs, policy=policy)
        assignments = grouped["assignments"]
        metrics = grouped["metrics"]
        metrics["rooms_summary"] = grouped["rooms_summary"]
        metrics["policy"] = policy

    runtime_ms = (time.perf_counter() - start_t) * 1000.0

    # Double-check room capacities and uniqueness before committing
    occ_check: dict[int, int] = {}
    room_cap = {r["room_id"]: r["capacity"] for r in rooms}
    for sid, rid in assignments.items():
        occ_check[rid] = occ_check.get(rid, 0) + 1
        if occ_check[rid] > room_cap.get(rid, 0):
            raise RuntimeError(f"Room capacity violated for room {rid}")

    run = MatchingRun(
        internship_cycle_id=None,
        dorm_cycle_id=cycle_id,
        run_type="dorm",
        algorithm=algorithm,
        status=run_status,
        is_published=False,
        created_by=user_id,
        runtime_ms=round(runtime_ms, 3),
        metrics=metrics,
        notes=notes,
    )
    db.add(run)
    db.flush()

    for a in applicants:
        sid = a["student_id"]
        rid = assignments.get(sid)
        if rid is not None:
            db.add(
                RoomAssignment(
                    cycle_id=cycle_id,
                    room_id=rid,
                    student_id=sid,
                    matching_run_id=run.id,
                    status="assigned",
                )
            )
            db.add(
                DormMatchingResult(
                    matching_run_id=run.id,
                    student_id=sid,
                    room_id=rid,
                    status="assigned",
                    reason="Phân phòng hợp lệ theo giới tính, sức chứa và nguyện vọng tương hỗ.",
                )
            )
        else:
            db.add(
                DormMatchingResult(
                    matching_run_id=run.id,
                    student_id=sid,
                    room_id=None,
                    status="waitlisted",
                    reason="Chưa đủ chỗ trống tương thích giới tính hoặc nhóm ưu tiên.",
                )
            )

    for a, b in blocking_pairs_dorm:
        db.add(
            BlockingPair(
                matching_run_id=run.id,
                student_id=a,
                position_id=None,
                other_student_id=b,
                reason=f"Cặp chặn bạn cùng phòng: SV#{a} và SV#{b} cùng ưu tiên nhau hơn bạn cùng cặp hiện tại.",
            )
        )

    db.add(
        MatchingConstraint(
            matching_run_id=run.id,
            constraint_type="dorm_group_policy",
            constraint_value={"policy": policy},
            is_hard_constraint=True,
        )
    )

    db.commit()
    db.refresh(run)
    return run
