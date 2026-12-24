"""Dormitory CRUD & application/preference routes."""

from __future__ import annotations

from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, require_roles
from app.core.database import get_db
from app.models.models import (
    DormApplication,
    DormBuilding,
    DormCycle,
    Room,
    RoomAssignment,
    RoommatePreference,
    Student,
    User,
)
from app.schemas.schemas import (
    DormApplicationCreate,
    DormBuildingCreate,
    DormBuildingOut,
    DormCycleCreate,
    DormCycleOut,
    DormCycleUpdate,
    RoomCreate,
    RoomOut,
    RoomUpdate,
    RoommatePrefsBulk,
)

router = APIRouter(tags=["Dormitory"])


@router.get("/dorm-cycles", response_model=list[DormCycleOut])
def list_dorm_cycles(db: Session = Depends(get_db)):
    return db.query(DormCycle).order_by(DormCycle.id.desc()).all()


@router.post("/dorm-cycles", response_model=DormCycleOut, status_code=status.HTTP_201_CREATED)
def create_dorm_cycle(
    payload: DormCycleCreate,
    _admin: User = Depends(require_roles("admin")),
    db: Session = Depends(get_db),
):
    if payload.end_date < payload.start_date:
        raise HTTPException(status_code=400, detail="end_date phải >= start_date")
    c = DormCycle(**payload.model_dump())
    db.add(c)
    db.commit()
    db.refresh(c)
    return c


@router.put("/dorm-cycles/{cycle_id}", response_model=DormCycleOut)
def update_dorm_cycle(
    cycle_id: int,
    payload: DormCycleUpdate,
    _admin: User = Depends(require_roles("admin")),
    db: Session = Depends(get_db),
):
    c = db.query(DormCycle).filter(DormCycle.id == cycle_id).first()
    if not c:
        raise HTTPException(status_code=404, detail="Dorm cycle not found")
    for field, val in payload.model_dump(exclude_unset=True).items():
        setattr(c, field, val)
    db.commit()
    db.refresh(c)
    return c


# --- Buildings ---
@router.get("/dorm-buildings", response_model=list[DormBuildingOut])
def list_buildings(db: Session = Depends(get_db)):
    return db.query(DormBuilding).order_by(DormBuilding.id).all()


@router.post("/dorm-buildings", response_model=DormBuildingOut, status_code=status.HTTP_201_CREATED)
def create_building(
    payload: DormBuildingCreate,
    _admin: User = Depends(require_roles("admin")),
    db: Session = Depends(get_db),
):
    b = DormBuilding(**payload.model_dump())
    db.add(b)
    db.commit()
    db.refresh(b)
    return b


# --- Rooms ---
@router.get("/rooms", response_model=list[RoomOut])
def list_rooms(building_id: int | None = None, capacity: int | None = None, db: Session = Depends(get_db)):
    q = db.query(Room)
    if building_id is not None:
        q = q.filter(Room.building_id == building_id)
    if capacity is not None:
        q = q.filter(Room.capacity == capacity)
    rows = q.order_by(Room.building_id, Room.room_number).all()
    return [
        RoomOut(
            id=r.id,
            building_id=r.building_id,
            room_number=r.room_number,
            floor=r.floor,
            capacity=r.capacity,
            gender_policy=r.gender_policy,
            status=r.status,
            building_name=r.building.name if r.building else None,
        )
        for r in rows
    ]


@router.post("/rooms", response_model=RoomOut, status_code=status.HTTP_201_CREATED)
def create_room(
    payload: RoomCreate,
    _admin: User = Depends(require_roles("admin")),
    db: Session = Depends(get_db),
):
    b = db.query(DormBuilding).filter(DormBuilding.id == payload.building_id).first()
    if not b:
        raise HTTPException(status_code=404, detail="Building not found")
    if b.gender_policy != "mixed" and payload.gender_policy != b.gender_policy:
        raise HTTPException(
            status_code=400,
            detail=f"Chính sách giới tính phòng phải khớp với tòa nhà ({b.gender_policy}).",
        )
    r = Room(**payload.model_dump())
    db.add(r)
    db.commit()
    db.refresh(r)
    return RoomOut(
        id=r.id,
        building_id=r.building_id,
        room_number=r.room_number,
        floor=r.floor,
        capacity=r.capacity,
        gender_policy=r.gender_policy,
        status=r.status,
        building_name=b.name,
    )


@router.put("/rooms/{room_id}", response_model=RoomOut)
def update_room(
    room_id: int,
    payload: RoomUpdate,
    _admin: User = Depends(require_roles("admin")),
    db: Session = Depends(get_db),
):
    r = db.query(Room).filter(Room.id == room_id).first()
    if not r:
        raise HTTPException(status_code=404, detail="Room not found")
    for field, val in payload.model_dump(exclude_unset=True).items():
        setattr(r, field, val)
    db.commit()
    db.refresh(r)
    return RoomOut(
        id=r.id,
        building_id=r.building_id,
        room_number=r.room_number,
        floor=r.floor,
        capacity=r.capacity,
        gender_policy=r.gender_policy,
        status=r.status,
        building_name=r.building.name if r.building else None,
    )


# --- Dorm Applications ---
@router.get("/dorm-applications")
def list_dorm_applications(
    cycle_id: int = Query(...),
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    q = db.query(DormApplication).filter(DormApplication.cycle_id == cycle_id)
    if user.role == "student":
        st = db.query(Student).filter(Student.user_id == user.id).first()
        q = q.filter(DormApplication.student_id == (st.id if st else -1))
    rows = q.order_by(DormApplication.id).all()
    smap = {s.id: s for s in db.query(Student).all()}
    return [
        {
            "id": a.id,
            "student_id": a.student_id,
            "student_code": smap[a.student_id].student_code if a.student_id in smap else None,
            "student_name": smap[a.student_id].full_name if a.student_id in smap else None,
            "gender": smap[a.student_id].gender if a.student_id in smap else None,
            "cycle_id": a.cycle_id,
            "preferred_capacity": a.preferred_capacity,
            "priority": a.priority,
            "note": a.note,
            "status": a.status,
        }
        for a in rows
    ]


@router.post("/dorm-applications", status_code=status.HTTP_201_CREATED)
def submit_dorm_application(
    payload: DormApplicationCreate,
    user: User = Depends(require_roles("student", "admin")),
    db: Session = Depends(get_db),
):
    cycle = db.query(DormCycle).filter(DormCycle.id == payload.cycle_id).first()
    if not cycle:
        raise HTTPException(status_code=404, detail="Dorm cycle not found")
    if user.role != "admin":
        if cycle.status != "open":
            raise HTTPException(status_code=400, detail="Kỳ đăng ký KTX đã đóng.")
        if cycle.deadline is not None:
            dl = cycle.deadline if cycle.deadline.tzinfo else cycle.deadline.replace(tzinfo=timezone.utc)
            if datetime.now(timezone.utc) > dl:
                raise HTTPException(status_code=400, detail="Đã quá hạn đăng ký KTX.")

    if user.role == "student":
        st = db.query(Student).filter(Student.user_id == user.id).first()
        if not st:
            raise HTTPException(status_code=404, detail="Student not found")
        sid = st.id
    else:
        if payload.student_id is None:
            raise HTTPException(status_code=400, detail="student_id required")
        sid = payload.student_id

    existing = (
        db.query(DormApplication)
        .filter(DormApplication.student_id == sid, DormApplication.cycle_id == payload.cycle_id)
        .first()
    )
    if existing:
        existing.preferred_capacity = payload.preferred_capacity
        existing.priority = payload.priority
        existing.note = payload.note
        db.commit()
        db.refresh(existing)
        return {"id": existing.id, "updated": True, "student_id": sid, "cycle_id": payload.cycle_id}

    app_row = DormApplication(
        student_id=sid,
        cycle_id=payload.cycle_id,
        preferred_capacity=payload.preferred_capacity,
        priority=payload.priority,
        note=payload.note,
        status="submitted",
    )
    db.add(app_row)
    db.commit()
    db.refresh(app_row)
    return {"id": app_row.id, "created": True, "student_id": sid, "cycle_id": payload.cycle_id}


# --- Roommate Preferences (derived mutual status) ---
@router.get("/roommate-preferences")
def list_roommate_preferences(
    cycle_id: int = Query(...),
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    rows = (
        db.query(RoommatePreference)
        .filter(RoommatePreference.cycle_id == cycle_id)
        .order_by(RoommatePreference.requester_id, RoommatePreference.rank)
        .all()
    )
    pair_set = {(r.requester_id, r.target_id) for r in rows}
    if user.role == "student":
        st = db.query(Student).filter(Student.user_id == user.id).first()
        if st:
            rows = [r for r in rows if r.requester_id == st.id or r.target_id == st.id]
    smap = {s.id: s for s in db.query(Student).all()}
    return [
        {
            "id": r.id,
            "cycle_id": r.cycle_id,
            "requester_id": r.requester_id,
            "requester_name": smap[r.requester_id].full_name if r.requester_id in smap else None,
            "target_id": r.target_id,
            "target_name": smap[r.target_id].full_name if r.target_id in smap else None,
            "rank": r.rank,
            "is_mutual": (r.target_id, r.requester_id) in pair_set,
        }
        for r in rows
    ]


@router.put("/roommate-preferences")
def save_roommate_preferences(
    payload: RoommatePrefsBulk,
    user: User = Depends(require_roles("student", "admin")),
    db: Session = Depends(get_db),
):
    if user.role == "student":
        st = db.query(Student).filter(Student.user_id == user.id).first()
        if not st:
            raise HTTPException(status_code=404, detail="Student not found")
        req_id = st.id
    else:
        if payload.requester_id is None:
            raise HTTPException(status_code=400, detail="requester_id required")
        req_id = payload.requester_id

    targets = [p.target_id for p in payload.preferences]
    ranks = [p.rank for p in payload.preferences]
    if req_id in targets:
        raise HTTPException(status_code=400, detail="Không thể chọn chính mình làm bạn cùng phòng.")
    if len(targets) != len(set(targets)):
        raise HTTPException(status_code=400, detail="Danh sách bạn cùng phòng bị trùng.")
    if len(ranks) != len(set(ranks)):
        raise HTTPException(status_code=400, detail="Thứ hạng bị trùng.")

    db.query(RoommatePreference).filter(
        RoommatePreference.cycle_id == payload.cycle_id,
        RoommatePreference.requester_id == req_id,
    ).delete()
    db.flush()
    for p in payload.preferences:
        db.add(
            RoommatePreference(
                cycle_id=payload.cycle_id,
                requester_id=req_id,
                target_id=p.target_id,
                rank=p.rank,
            )
        )
    db.commit()
    return {"saved": len(payload.preferences), "requester_id": req_id}


# --- Room Assignments ---
@router.get("/room-assignments")
def list_room_assignments(
    cycle_id: int | None = None,
    matching_run_id: int | None = None,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    q = db.query(RoomAssignment)
    if cycle_id is not None:
        q = q.filter(RoomAssignment.cycle_id == cycle_id)
    if matching_run_id is not None:
        q = q.filter(RoomAssignment.matching_run_id == matching_run_id)
    all_rows = q.order_by(RoomAssignment.matching_run_id.desc(), RoomAssignment.id).all()
    smap = {s.id: s for s in db.query(Student).all()}
    rmap = {r.id: r for r in db.query(Room).all()}

    occupants_by_run_room: dict[tuple[int, int], list[dict]] = {}
    for a in all_rows:
        st = smap.get(a.student_id)
        if st:
            occupants_by_run_room.setdefault((a.matching_run_id, a.room_id), []).append(
                {"student_id": st.id, "full_name": st.full_name, "student_code": st.student_code, "gender": st.gender}
            )

    rows = all_rows
    if user.role == "student":
        st = db.query(Student).filter(Student.user_id == user.id).first()
        rows = [a for a in all_rows if a.student_id == (st.id if st else -1)]

    return [
        {
            "id": a.id,
            "cycle_id": a.cycle_id,
            "matching_run_id": a.matching_run_id,
            "room_id": a.room_id,
            "room_number": rmap[a.room_id].room_number if a.room_id in rmap else None,
            "building_name": rmap[a.room_id].building.name if a.room_id in rmap and rmap[a.room_id].building else None,
            "capacity": rmap[a.room_id].capacity if a.room_id in rmap else None,
            "gender_policy": rmap[a.room_id].gender_policy if a.room_id in rmap else None,
            "student_id": a.student_id,
            "student_code": smap[a.student_id].student_code if a.student_id in smap else None,
            "student_name": smap[a.student_id].full_name if a.student_id in smap else None,
            "student_gender": smap[a.student_id].gender if a.student_id in smap else None,
            "has_gender_mismatch": (
                a.room_id in rmap
                and a.student_id in smap
                and rmap[a.room_id].gender_policy != "mixed"
                and smap[a.student_id].gender != rmap[a.room_id].gender_policy
            ),
            "roommates": [
                m for m in occupants_by_run_room.get((a.matching_run_id, a.room_id), [])
                if m["student_id"] != a.student_id
            ],
            "status": a.status,
        }
        for a in rows
    ]
