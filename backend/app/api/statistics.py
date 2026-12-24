"""Dashboard & analytics statistics endpoint."""

from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.database import get_db
from app.models.models import (
    Company,
    Department,
    DormApplication,
    DormBuilding,
    DormCycle,
    InternshipCycle,
    InternshipPosition,
    MatchingRun,
    Room,
    Student,
    User,
)

router = APIRouter(prefix="/statistics", tags=["Statistics"])


@router.get("/overview")
def get_overview(
    _user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    total_quota = sum(p.quota for p in db.query(InternshipPosition).all())
    total_room_capacity = sum(r.capacity for r in db.query(Room).all())

    int_runs = (
        db.query(MatchingRun)
        .filter(MatchingRun.run_type == "internship")
        .order_by(MatchingRun.id.desc())
        .all()
    )
    dorm_runs = (
        db.query(MatchingRun)
        .filter(MatchingRun.run_type == "dorm")
        .order_by(MatchingRun.id.desc())
        .all()
    )

    comparison = []
    seen_algos: set[str] = set()
    for r in int_runs:
        if r.algorithm in seen_algos:
            continue
        seen_algos.add(r.algorithm)
        m = r.metrics or {}
        comparison.append(
            {
                "run_id": r.id,
                "algorithm": r.algorithm,
                "matched_count": m.get("matched_count", 0),
                "unmatched_count": m.get("unmatched_count", 0),
                "total_utility": m.get("total_utility", 0),
                "blocking_pairs_count": m.get("blocking_pairs_count", 0),
                "avg_student_rank": m.get("avg_student_rank", 0),
                "first_choice_rate_pct": m.get("first_choice_rate_pct", 0),
                "runtime_ms": r.runtime_ms,
                "is_published": r.is_published,
            }
        )

    dept_dist = []
    for d in db.query(Department).all():
        cnt = db.query(Student).filter(Student.department_id == d.id).count()
        dept_dist.append({"code": d.code, "name": d.name, "student_count": cnt})

    return {
        "counts": {
            "users": db.query(User).count(),
            "students": db.query(Student).count(),
            "companies": db.query(Company).count(),
            "departments": db.query(Department).count(),
            "internship_cycles": db.query(InternshipCycle).count(),
            "positions": db.query(InternshipPosition).count(),
            "total_quota": total_quota,
            "dorm_cycles": db.query(DormCycle).count(),
            "dorm_buildings": db.query(DormBuilding).count(),
            "rooms": db.query(Room).count(),
            "total_room_capacity": total_room_capacity,
            "dorm_applications": db.query(DormApplication).count(),
            "matching_runs": len(int_runs) + len(dorm_runs),
        },
        "algorithm_comparison": comparison,
        "department_distribution": dept_dist,
        "latest_dorm_run": (
            {
                "id": dorm_runs[0].id,
                "algorithm": dorm_runs[0].algorithm,
                "metrics": dorm_runs[0].metrics,
                "is_published": dorm_runs[0].is_published,
            }
            if dorm_runs
            else None
        ),
    }
