"""Matching execution, runs history, blocking pairs, explanations, and algorithm labs (T1–T7)."""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.algorithms.hospital_residents import verify_rural_hospitals_theorem
from app.algorithms.manipulation import analyze_manipulation
from app.algorithms.registry import ALGORITHMS_CATALOG
from app.algorithms.rotations import enumerate_all_stable_matchings
from app.algorithms.stable_roommates import (
    brute_force_stable_roommates,
    irving_stable_roommates,
    min_blocking_pairs_roommates,
)
from app.api.deps import get_current_user, require_roles
from app.core.database import get_db
from app.models.models import (
    BlockingPair,
    CompanyMember,
    DormMatchingResult,
    InternshipMatch,
    InternshipPosition,
    MatchingRun,
    Room,
    Student,
    User,
)
from app.schemas.schemas import MatchingRunOut, RunDormMatchingRequest, RunInternshipMatchingRequest
from app.services.matching_service import (
    _load_internship_data,
    get_student_explanation_for_run,
    run_dorm_matching,
    run_internship_matching,
)

router = APIRouter(tags=["Matching"])


@router.get("/algorithms")
def get_algorithms_catalog():
    return ALGORITHMS_CATALOG


@router.post("/matching/internship/run", response_model=MatchingRunOut)
def api_run_internship_matching(
    payload: RunInternshipMatchingRequest,
    admin: User = Depends(require_roles("admin")),
    db: Session = Depends(get_db),
):
    try:
        run = run_internship_matching(
            db,
            cycle_id=payload.cycle_id,
            algorithm=payload.algorithm,
            user_id=admin.id,
            use_diversity_constraints=payload.use_diversity_constraints,
            notes=payload.notes,
        )
        return run
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/matching/dorm/run", response_model=MatchingRunOut)
def api_run_dorm_matching(
    payload: RunDormMatchingRequest,
    admin: User = Depends(require_roles("admin")),
    db: Session = Depends(get_db),
):
    try:
        run = run_dorm_matching(
            db,
            cycle_id=payload.cycle_id,
            algorithm=payload.algorithm,
            group_policy=payload.group_policy,
            user_id=admin.id,
            notes=payload.notes,
        )
        return run
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/matching-runs", response_model=list[MatchingRunOut])
def list_matching_runs(
    run_type: str | None = None,
    internship_cycle_id: int | None = None,
    dorm_cycle_id: int | None = None,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    q = db.query(MatchingRun)
    if run_type:
        q = q.filter(MatchingRun.run_type == run_type)
    if internship_cycle_id is not None:
        q = q.filter(MatchingRun.internship_cycle_id == internship_cycle_id)
    if dorm_cycle_id is not None:
        q = q.filter(MatchingRun.dorm_cycle_id == dorm_cycle_id)
    if user.role in ("student", "company"):
        # Non-admins can view published runs or latest completed demo runs if none published
        published = q.filter(MatchingRun.is_published == True).order_by(MatchingRun.id.desc()).all()  # noqa: E712
        if published:
            return published
        return q.filter(MatchingRun.status == "completed").order_by(MatchingRun.id.desc()).limit(5).all()
    return q.order_by(MatchingRun.id.desc()).all()


@router.post("/matching-runs/{run_id}/publish", response_model=MatchingRunOut)
def publish_matching_run(
    run_id: int,
    _admin: User = Depends(require_roles("admin")),
    db: Session = Depends(get_db),
):
    run = db.query(MatchingRun).filter(MatchingRun.id == run_id).first()
    if not run:
        raise HTTPException(status_code=404, detail="Matching run not found")
    # Mark other runs in the same cycle unpublished while preserving history
    if run.run_type == "internship" and run.internship_cycle_id is not None:
        db.query(MatchingRun).filter(
            MatchingRun.internship_cycle_id == run.internship_cycle_id
        ).update({"is_published": False})
    elif run.run_type == "dorm" and run.dorm_cycle_id is not None:
        db.query(MatchingRun).filter(
            MatchingRun.dorm_cycle_id == run.dorm_cycle_id
        ).update({"is_published": False})
    run.is_published = True
    run.status = "published"
    db.commit()
    db.refresh(run)
    return run


@router.get("/matching-runs/{run_id}/results")
def get_matching_run_results(
    run_id: int,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    run = db.query(MatchingRun).filter(MatchingRun.id == run_id).first()
    if not run:
        raise HTTPException(status_code=404, detail="Matching run not found")

    if run.run_type == "internship":
        q = db.query(InternshipMatch).filter(InternshipMatch.matching_run_id == run_id)
        if user.role == "student":
            st = db.query(Student).filter(Student.user_id == user.id).first()
            q = q.filter(InternshipMatch.student_id == (st.id if st else -1))
        elif user.role == "company":
            cm = db.query(CompanyMember).filter(CompanyMember.user_id == user.id).first()
            comp_pos_ids = (
                [p.id for p in db.query(InternshipPosition).filter(InternshipPosition.company_id == cm.company_id).all()]
                if cm
                else []
            )
            q = q.filter(InternshipMatch.position_id.in_(comp_pos_ids) if comp_pos_ids else False)
        rows = q.all()
        smap = {s.id: s for s in db.query(Student).all()}
        pmap = {p.id: p for p in db.query(InternshipPosition).all()}
        return {
            "run": MatchingRunOut.model_validate(run),
            "matches": [
                {
                    "id": m.id,
                    "student_id": m.student_id,
                    "student_code": smap[m.student_id].student_code if m.student_id in smap else None,
                    "student_name": smap[m.student_id].full_name if m.student_id in smap else None,
                    "department_code": smap[m.student_id].department.code if m.student_id in smap and smap[m.student_id].department else None,
                    "position_id": m.position_id,
                    "position_title": pmap[m.position_id].title if m.position_id in pmap else None,
                    "company_name": pmap[m.position_id].company.name if m.position_id in pmap and pmap[m.position_id].company else None,
                    "student_rank": m.student_rank,
                    "position_rank": m.position_rank,
                    "total_score": m.total_score,
                }
                for m in rows
            ],
        }
    else:
        q = db.query(DormMatchingResult).filter(DormMatchingResult.matching_run_id == run_id)
        if user.role == "student":
            st = db.query(Student).filter(Student.user_id == user.id).first()
            q = q.filter(DormMatchingResult.student_id == (st.id if st else -1))
        rows = q.all()
        smap = {s.id: s for s in db.query(Student).all()}
        rmap = {r.id: r for r in db.query(Room).all()}
        return {
            "run": MatchingRunOut.model_validate(run),
            "dorm_results": [
                {
                    "id": r.id,
                    "student_id": r.student_id,
                    "student_code": smap[r.student_id].student_code if r.student_id in smap else None,
                    "student_name": smap[r.student_id].full_name if r.student_id in smap else None,
                    "gender": smap[r.student_id].gender if r.student_id in smap else None,
                    "room_id": r.room_id,
                    "room_number": rmap[r.room_id].room_number if r.room_id in rmap else None,
                    "building_name": rmap[r.room_id].building.name if r.room_id in rmap and rmap[r.room_id].building else None,
                    "capacity": rmap[r.room_id].capacity if r.room_id in rmap else None,
                    "room_gender_policy": rmap[r.room_id].gender_policy if r.room_id in rmap else None,
                    "has_gender_mismatch": (
                        r.room_id in rmap
                        and r.student_id in smap
                        and rmap[r.room_id].gender_policy != "mixed"
                        and smap[r.student_id].gender != rmap[r.room_id].gender_policy
                    ),
                    "status": r.status,
                    "reason": r.reason,
                }
                for r in rows
            ],
        }


@router.get("/matching-runs/{run_id}/explain")
def explain_run_for_student(
    run_id: int,
    student_id: int | None = None,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if user.role == "student":
        st = db.query(Student).filter(Student.user_id == user.id).first()
        if not st:
            raise HTTPException(status_code=404, detail="Student not found")
        target_sid = st.id
    else:
        if student_id is None:
            raise HTTPException(status_code=400, detail="student_id is required")
        target_sid = student_id
    try:
        return get_student_explanation_for_run(db, run_id, target_sid)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.get("/blocking-pairs")
def list_blocking_pairs(
    matching_run_id: int = Query(...),
    _user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    bps = db.query(BlockingPair).filter(BlockingPair.matching_run_id == matching_run_id).all()
    smap = {s.id: s for s in db.query(Student).all()}
    pmap = {p.id: p for p in db.query(InternshipPosition).all()}
    return [
        {
            "id": bp.id,
            "matching_run_id": bp.matching_run_id,
            "student_id": bp.student_id,
            "student_name": smap[bp.student_id].full_name if bp.student_id in smap else None,
            "position_id": bp.position_id,
            "position_title": pmap[bp.position_id].title if bp.position_id in pmap else None,
            "other_student_id": bp.other_student_id,
            "other_student_name": smap[bp.other_student_id].full_name if bp.other_student_id in smap else None,
            "reason": bp.reason,
        }
        for bp in bps
    ]


# --- Interactive Algorithm Lab endpoints (T4, T5, T6, T7) ---
@router.get("/algorithms/lab/t4-manipulation")
def lab_t4_manipulation():
    return analyze_manipulation()


@router.get("/algorithms/lab/t5-rural-hospitals")
def lab_t5_rural_hospitals(cycle_id: int = Query(...), db: Session = Depends(get_db)):
    data = _load_internship_data(db, cycle_id)
    # Fill empty position prefs by id order for verification consistency
    pos_prefs = {}
    for pid, plist in data["position_prefs"].items():
        pos_prefs[pid] = plist if plist else [s for s, sp in data["student_prefs"].items() if pid in sp]
    return verify_rural_hospitals_theorem(data["student_prefs"], pos_prefs, data["quotas"])


@router.post("/algorithms/lab/t6-rotations")
def lab_t6_rotations():
    """Run T6 rotation & egalitarian enumeration on a canonical 4x4 instance."""
    s_prefs = {
        1: [1, 2, 3, 4],
        2: [2, 1, 4, 3],
        3: [3, 4, 1, 2],
        4: [4, 3, 2, 1],
    }
    p_prefs = {
        1: [2, 1, 4, 3],
        2: [1, 2, 3, 4],
        3: [4, 3, 2, 1],
        4: [3, 4, 1, 2],
    }
    return enumerate_all_stable_matchings(s_prefs, p_prefs)


@router.post("/algorithms/lab/t7-roommates-demo")
def lab_t7_roommates_demo():
    """Run T7 Irving algorithm on both a solvable 4-person instance and the classic unsolvable 4-person instance."""
    solvable = {
        1: [2, 3, 4],
        2: [3, 1, 4],
        3: [1, 2, 4],
        4: [1, 2, 3],
    }
    #Wait: let's double-check whether solvable actually has a stable matching!
    unsolvable = {
        1: [2, 3, 4],
        2: [3, 1, 4],
        3: [1, 2, 4],
        4: [1, 2, 3],
    }
    solvable_ok = {
        1: [4, 2, 3],
        2: [3, 4, 1],
        3: [2, 4, 1],
        4: [1, 3, 2],
    }
    m1, i1 = irving_stable_roommates(solvable_ok)
    o1 = brute_force_stable_roommates(solvable_ok)

    m2, i2 = irving_stable_roommates(unsolvable)
    o2 = brute_force_stable_roommates(unsolvable)
    fb2, fb2_bps = min_blocking_pairs_roommates(unsolvable)

    return {
        "solvable_case": {
            "preferences": solvable_ok,
            "irving_matching": m1,
            "irving_info": i1,
            "brute_force_oracle": o1,
            "matches_oracle": (m1 is not None) == (o1 is not None),
        },
        "unsolvable_case": {
            "preferences": unsolvable,
            "irving_matching": m2,
            "irving_info": i2,
            "brute_force_oracle": o2,
            "matches_oracle": (m2 is None) and (o2 is None),
            "min_bp_fallback": fb2,
            "fallback_blocking_pairs": fb2_bps,
        },
    }
