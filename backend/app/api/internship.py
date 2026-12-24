"""Internship Cycles, Positions, Preferences, and Diversity Quotas."""

from __future__ import annotations

from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, require_roles
from app.core.database import get_db
from app.models.models import (
    Company,
    CompanyDepartmentQuota,
    CompanyMember,
    Department,
    InternshipCycle,
    InternshipPosition,
    PositionPreference,
    Student,
    StudentPreference,
    User,
)
from app.schemas.schemas import (
    CompanyDeptQuotaCreate,
    CompanyDeptQuotaOut,
    InternshipCycleCreate,
    InternshipCycleOut,
    InternshipCycleUpdate,
    InternshipPositionCreate,
    InternshipPositionOut,
    InternshipPositionUpdate,
    PositionPreferencesBulk,
    StudentPreferencesBulk,
)

router = APIRouter(tags=["Internship"])


def _check_cycle_open_for_submission(cycle: InternshipCycle) -> None:
    if cycle.status not in ("open",):
        raise HTTPException(status_code=400, detail=f"Kỳ tuyển dụng đang ở trạng thái '{cycle.status}', không thể nộp nguyện vọng.")
    if cycle.deadline is not None:
        dl = cycle.deadline if cycle.deadline.tzinfo else cycle.deadline.replace(tzinfo=timezone.utc)
        if datetime.now(timezone.utc) > dl:
            raise HTTPException(status_code=400, detail="Đã quá hạn chót nộp nguyện vọng của kỳ này.")


# --- Cycles ---
@router.get("/internship-cycles", response_model=list[InternshipCycleOut])
def list_cycles(db: Session = Depends(get_db)):
    return db.query(InternshipCycle).order_by(InternshipCycle.id.desc()).all()


@router.post("/internship-cycles", response_model=InternshipCycleOut, status_code=status.HTTP_201_CREATED)
def create_cycle(
    payload: InternshipCycleCreate,
    _admin: User = Depends(require_roles("admin")),
    db: Session = Depends(get_db),
):
    if payload.end_date < payload.start_date:
        raise HTTPException(status_code=400, detail="end_date phải >= start_date")
    c = InternshipCycle(**payload.model_dump())
    db.add(c)
    db.commit()
    db.refresh(c)
    return c


@router.put("/internship-cycles/{cycle_id}", response_model=InternshipCycleOut)
def update_cycle(
    cycle_id: int,
    payload: InternshipCycleUpdate,
    _admin: User = Depends(require_roles("admin")),
    db: Session = Depends(get_db),
):
    c = db.query(InternshipCycle).filter(InternshipCycle.id == cycle_id).first()
    if not c:
        raise HTTPException(status_code=404, detail="Cycle not found")
    for field, val in payload.model_dump(exclude_unset=True).items():
        setattr(c, field, val)
    db.commit()
    db.refresh(c)
    return c


# --- Positions ---
def _serialize_pos(p: InternshipPosition) -> InternshipPositionOut:
    return InternshipPositionOut(
        id=p.id,
        company_id=p.company_id,
        cycle_id=p.cycle_id,
        title=p.title,
        description=p.description,
        requirements=p.requirements,
        location=p.location,
        quota=p.quota,
        status=p.status,
        company_name=p.company.name if p.company else None,
    )


@router.get("/internship-positions", response_model=list[InternshipPositionOut])
def list_positions(
    cycle_id: int | None = None,
    company_id: int | None = None,
    search: str | None = None,
    db: Session = Depends(get_db),
):
    q = db.query(InternshipPosition)
    if cycle_id is not None:
        q = q.filter(InternshipPosition.cycle_id == cycle_id)
    if company_id is not None:
        q = q.filter(InternshipPosition.company_id == company_id)
    if search:
        q = q.filter(InternshipPosition.title.ilike(f"%{search}%"))
    return [_serialize_pos(p) for p in q.order_by(InternshipPosition.id).all()]


@router.post("/internship-positions", response_model=InternshipPositionOut, status_code=status.HTTP_201_CREATED)
def create_position(
    payload: InternshipPositionCreate,
    user: User = Depends(require_roles("admin", "company")),
    db: Session = Depends(get_db),
):
    company_id = payload.company_id
    if user.role == "company":
        cm = db.query(CompanyMember).filter(CompanyMember.user_id == user.id).first()
        if not cm or cm.company_id != company_id:
            raise HTTPException(status_code=403, detail="Cannot create position for another company")
    p = InternshipPosition(**payload.model_dump())
    db.add(p)
    db.commit()
    db.refresh(p)
    return _serialize_pos(p)


@router.put("/internship-positions/{pos_id}", response_model=InternshipPositionOut)
def update_position(
    pos_id: int,
    payload: InternshipPositionUpdate,
    user: User = Depends(require_roles("admin", "company")),
    db: Session = Depends(get_db),
):
    p = db.query(InternshipPosition).filter(InternshipPosition.id == pos_id).first()
    if not p:
        raise HTTPException(status_code=404, detail="Position not found")
    if user.role == "company":
        cm = db.query(CompanyMember).filter(CompanyMember.user_id == user.id, CompanyMember.company_id == p.company_id).first()
        if not cm:
            raise HTTPException(status_code=403, detail="Cannot edit position of another company")
    for field, val in payload.model_dump(exclude_unset=True).items():
        setattr(p, field, val)
    db.commit()
    db.refresh(p)
    return _serialize_pos(p)


@router.delete("/internship-positions/{pos_id}")
def delete_position(
    pos_id: int,
    user: User = Depends(require_roles("admin", "company")),
    db: Session = Depends(get_db),
):
    p = db.query(InternshipPosition).filter(InternshipPosition.id == pos_id).first()
    if not p:
        raise HTTPException(status_code=404, detail="Position not found")
    if user.role == "company":
        cm = db.query(CompanyMember).filter(CompanyMember.user_id == user.id, CompanyMember.company_id == p.company_id).first()
        if not cm:
            raise HTTPException(status_code=403, detail="Cannot delete position of another company")
    db.delete(p)
    db.commit()
    return {"deleted": True}


# --- Student Preferences ---
@router.get("/student-preferences")
def get_student_preferences(
    cycle_id: int = Query(...),
    student_id: int | None = None,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    q = db.query(StudentPreference).filter(StudentPreference.cycle_id == cycle_id)
    if user.role == "student":
        st = db.query(Student).filter(Student.user_id == user.id).first()
        if not st:
            return []
        q = q.filter(StudentPreference.student_id == st.id)
    elif student_id is not None:
        q = q.filter(StudentPreference.student_id == student_id)

    rows = q.order_by(StudentPreference.student_id, StudentPreference.rank).all()
    pos_map = {p.id: p for p in db.query(InternshipPosition).filter(InternshipPosition.cycle_id == cycle_id).all()}
    stu_map = {s.id: s for s in db.query(Student).all()}
    return [
        {
            "id": r.id,
            "student_id": r.student_id,
            "student_name": stu_map[r.student_id].full_name if r.student_id in stu_map else None,
            "cycle_id": r.cycle_id,
            "position_id": r.position_id,
            "position_title": pos_map[r.position_id].title if r.position_id in pos_map else None,
            "company_name": pos_map[r.position_id].company.name if r.position_id in pos_map and pos_map[r.position_id].company else None,
            "rank": r.rank,
        }
        for r in rows
    ]


@router.put("/student-preferences")
def save_student_preferences(
    payload: StudentPreferencesBulk,
    user: User = Depends(require_roles("student", "admin")),
    db: Session = Depends(get_db),
):
    cycle = db.query(InternshipCycle).filter(InternshipCycle.id == payload.cycle_id).first()
    if not cycle:
        raise HTTPException(status_code=404, detail="Cycle not found")
    if user.role != "admin":
        _check_cycle_open_for_submission(cycle)

    if user.role == "student":
        st = db.query(Student).filter(Student.user_id == user.id).first()
        if not st:
            raise HTTPException(status_code=404, detail="Student profile not found")
        target_student_id = st.id
    else:
        if payload.student_id is None:
            raise HTTPException(status_code=400, detail="student_id required for admin")
        target_student_id = payload.student_id

    pos_ids = [item.position_id for item in payload.preferences]
    ranks = [item.rank for item in payload.preferences]
    if len(pos_ids) != len(set(pos_ids)):
        raise HTTPException(status_code=400, detail="Danh sách nguyện vọng không được trùng vị trí.")
    if len(ranks) != len(set(ranks)):
        raise HTTPException(status_code=400, detail="Danh sách nguyện vọng không được trùng thứ hạng.")

    valid_positions = {
        p.id for p in db.query(InternshipPosition).filter(InternshipPosition.cycle_id == payload.cycle_id).all()
    }
    for pid in pos_ids:
        if pid not in valid_positions:
            raise HTTPException(status_code=400, detail=f"Vị trí #{pid} không thuộc kỳ tuyển dụng này.")

    db.query(StudentPreference).filter(
        StudentPreference.student_id == target_student_id,
        StudentPreference.cycle_id == payload.cycle_id,
    ).delete()
    db.flush()

    for item in payload.preferences:
        db.add(
            StudentPreference(
                student_id=target_student_id,
                cycle_id=payload.cycle_id,
                position_id=item.position_id,
                rank=item.rank,
            )
        )
    db.commit()
    return {"saved": len(payload.preferences), "student_id": target_student_id, "cycle_id": payload.cycle_id}


# --- Company / Position Preferences ---
@router.get("/company-preferences")
def get_company_preferences(
    position_id: int = Query(...),
    user: User = Depends(require_roles("admin", "company")),
    db: Session = Depends(get_db),
):
    pos = db.query(InternshipPosition).filter(InternshipPosition.id == position_id).first()
    if not pos:
        raise HTTPException(status_code=404, detail="Position not found")
    if user.role == "company":
        cm = db.query(CompanyMember).filter(CompanyMember.user_id == user.id, CompanyMember.company_id == pos.company_id).first()
        if not cm:
            raise HTTPException(status_code=403, detail="Access denied")
    rows = (
        db.query(PositionPreference)
        .filter(PositionPreference.position_id == position_id)
        .order_by(PositionPreference.rank)
        .all()
    )
    stu_map = {s.id: s for s in db.query(Student).all()}
    return [
        {
            "id": r.id,
            "position_id": r.position_id,
            "student_id": r.student_id,
            "student_name": stu_map[r.student_id].full_name if r.student_id in stu_map else None,
            "student_code": stu_map[r.student_id].student_code if r.student_id in stu_map else None,
            "gpa": stu_map[r.student_id].gpa if r.student_id in stu_map else None,
            "rank": r.rank,
            "score": r.score,
        }
        for r in rows
    ]


@router.put("/company-preferences")
def save_company_preferences(
    payload: PositionPreferencesBulk,
    user: User = Depends(require_roles("admin", "company")),
    db: Session = Depends(get_db),
):
    pos = db.query(InternshipPosition).filter(InternshipPosition.id == payload.position_id).first()
    if not pos:
        raise HTTPException(status_code=404, detail="Position not found")
    cycle = db.query(InternshipCycle).filter(InternshipCycle.id == pos.cycle_id).first()
    if user.role == "company":
        cm = db.query(CompanyMember).filter(CompanyMember.user_id == user.id, CompanyMember.company_id == pos.company_id).first()
        if not cm:
            raise HTTPException(status_code=403, detail="Access denied")
        if cycle:
            _check_cycle_open_for_submission(cycle)

    s_ids = [item.student_id for item in payload.preferences]
    ranks = [item.rank for item in payload.preferences]
    if len(s_ids) != len(set(s_ids)):
        raise HTTPException(status_code=400, detail="Không được trùng ứng viên.")
    if len(ranks) != len(set(ranks)):
        raise HTTPException(status_code=400, detail="Không được trùng thứ hạng.")

    db.query(PositionPreference).filter(PositionPreference.position_id == payload.position_id).delete()
    db.flush()
    for item in payload.preferences:
        db.add(
            PositionPreference(
                position_id=payload.position_id,
                student_id=item.student_id,
                rank=item.rank,
                score=item.score,
            )
        )
    db.commit()
    return {"saved": len(payload.preferences), "position_id": payload.position_id}


# --- Company applicants list (students who ranked this position) ---
@router.get("/internship-positions/{pos_id}/applicants")
def get_position_applicants(
    pos_id: int,
    user: User = Depends(require_roles("admin", "company")),
    db: Session = Depends(get_db),
):
    pos = db.query(InternshipPosition).filter(InternshipPosition.id == pos_id).first()
    if not pos:
        raise HTTPException(status_code=404, detail="Position not found")
    if user.role == "company":
        cm = db.query(CompanyMember).filter(CompanyMember.user_id == user.id, CompanyMember.company_id == pos.company_id).first()
        if not cm:
            raise HTTPException(status_code=403, detail="Access denied")
    sps = (
        db.query(StudentPreference)
        .filter(StudentPreference.position_id == pos_id, StudentPreference.cycle_id == pos.cycle_id)
        .all()
    )
    existing_ranks = {
        r.student_id: r.rank
        for r in db.query(PositionPreference).filter(PositionPreference.position_id == pos_id).all()
    }
    result = []
    for sp in sps:
        s = db.query(Student).filter(Student.id == sp.student_id).first()
        if s:
            result.append(
                {
                    "student_id": s.id,
                    "student_code": s.student_code,
                    "full_name": s.full_name,
                    "gpa": s.gpa,
                    "skills": s.skills,
                    "department_name": s.department.name if s.department else None,
                    "student_choice_rank": sp.rank,
                    "company_rank": existing_ranks.get(s.id),
                }
            )
    result.sort(key=lambda x: (x["company_rank"] is None, x["company_rank"] or 999, -x["gpa"]))
    return result


# --- Diversity Quotas (F6) ---
@router.get("/diversity-quotas", response_model=list[CompanyDeptQuotaOut])
def list_diversity_quotas(cycle_id: int | None = None, db: Session = Depends(get_db)):
    q = db.query(CompanyDepartmentQuota)
    if cycle_id is not None:
        q = q.filter(CompanyDepartmentQuota.cycle_id == cycle_id)
    rows = q.all()
    cmap = {c.id: c.name for c in db.query(Company).all()}
    dmap = {d.id: d.name for d in db.query(Department).all()}
    return [
        CompanyDeptQuotaOut(
            id=r.id,
            company_id=r.company_id,
            cycle_id=r.cycle_id,
            department_id=r.department_id,
            min_count=r.min_count,
            min_ratio=r.min_ratio,
            company_name=cmap.get(r.company_id),
            department_name=dmap.get(r.department_id),
        )
        for r in rows
    ]


@router.post("/diversity-quotas", response_model=CompanyDeptQuotaOut, status_code=status.HTTP_201_CREATED)
def upsert_diversity_quota(
    payload: CompanyDeptQuotaCreate,
    _admin: User = Depends(require_roles("admin")),
    db: Session = Depends(get_db),
):
    existing = (
        db.query(CompanyDepartmentQuota)
        .filter(
            CompanyDepartmentQuota.company_id == payload.company_id,
            CompanyDepartmentQuota.cycle_id == payload.cycle_id,
            CompanyDepartmentQuota.department_id == payload.department_id,
        )
        .first()
    )
    if existing:
        existing.min_count = payload.min_count
        existing.min_ratio = payload.min_ratio
        db.commit()
        db.refresh(existing)
        r = existing
    else:
        r = CompanyDepartmentQuota(**payload.model_dump())
        db.add(r)
        db.commit()
        db.refresh(r)
    c = db.query(Company).filter(Company.id == r.company_id).first()
    d = db.query(Department).filter(Department.id == r.department_id).first()
    return CompanyDeptQuotaOut(
        id=r.id,
        company_id=r.company_id,
        cycle_id=r.cycle_id,
        department_id=r.department_id,
        min_count=r.min_count,
        min_ratio=r.min_ratio,
        company_name=c.name if c else None,
        department_name=d.name if d else None,
    )
