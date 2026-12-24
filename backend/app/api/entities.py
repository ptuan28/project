"""CRUD routes for Users, Departments, Students, and Companies."""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, require_roles
from app.core.database import get_db
from app.core.security import hash_password
from app.models.models import Company, CompanyMember, Department, Student, User
from app.schemas.schemas import (
    CompanyCreate,
    CompanyOut,
    CompanyUpdate,
    DepartmentCreate,
    DepartmentOut,
    StudentCreate,
    StudentOut,
    StudentUpdate,
    UserCreate,
    UserOut,
    UserUpdate,
)

router = APIRouter(tags=["Entities"])


# --- Users (Admin only) ---
@router.get("/users", response_model=list[UserOut])
def list_users(
    role: str | None = None,
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    _admin: User = Depends(require_roles("admin")),
    db: Session = Depends(get_db),
):
    q = db.query(User)
    if role:
        q = q.filter(User.role == role)
    return q.order_by(User.id).offset(skip).limit(limit).all()


@router.post("/users", response_model=UserOut, status_code=status.HTTP_201_CREATED)
def create_user(
    payload: UserCreate,
    _admin: User = Depends(require_roles("admin")),
    db: Session = Depends(get_db),
):
    email = payload.email.strip().lower()
    if db.query(User).filter(User.email == email).first():
        raise HTTPException(status_code=400, detail="Email already exists")
    u = User(
        email=email,
        password_hash=hash_password(payload.password),
        role=payload.role,
        status=payload.status,
    )
    db.add(u)
    db.commit()
    db.refresh(u)
    return u


@router.put("/users/{user_id}", response_model=UserOut)
def update_user(
    user_id: int,
    payload: UserUpdate,
    _admin: User = Depends(require_roles("admin")),
    db: Session = Depends(get_db),
):
    u = db.query(User).filter(User.id == user_id).first()
    if not u:
        raise HTTPException(status_code=404, detail="User not found")
    if payload.role is not None:
        u.role = payload.role
    if payload.status is not None:
        u.status = payload.status
    if payload.password is not None:
        u.password_hash = hash_password(payload.password)
    db.commit()
    db.refresh(u)
    return u


# --- Departments ---
@router.get("/departments", response_model=list[DepartmentOut])
def list_departments(db: Session = Depends(get_db)):
    return db.query(Department).order_by(Department.id).all()


@router.post("/departments", response_model=DepartmentOut, status_code=status.HTTP_201_CREATED)
def create_department(
    payload: DepartmentCreate,
    _admin: User = Depends(require_roles("admin")),
    db: Session = Depends(get_db),
):
    if db.query(Department).filter(Department.code == payload.code.strip().upper()).first():
        raise HTTPException(status_code=400, detail="Department code already exists")
    d = Department(code=payload.code.strip().upper(), name=payload.name.strip())
    db.add(d)
    db.commit()
    db.refresh(d)
    return d


@router.delete("/departments/{dept_id}")
def delete_department(
    dept_id: int,
    _admin: User = Depends(require_roles("admin")),
    db: Session = Depends(get_db),
):
    d = db.query(Department).filter(Department.id == dept_id).first()
    if not d:
        raise HTTPException(status_code=404, detail="Department not found")
    db.delete(d)
    db.commit()
    return {"deleted": True}


# --- Students ---
def _serialize_student(s: Student) -> StudentOut:
    return StudentOut(
        id=s.id,
        user_id=s.user_id,
        student_code=s.student_code,
        full_name=s.full_name,
        gender=s.gender,
        department_id=s.department_id,
        gpa=s.gpa,
        skills=s.skills,
        phone=s.phone,
        bio=s.bio,
        email=s.user.email if s.user else None,
        department_name=s.department.name if s.department else None,
        department_code=s.department.code if s.department else None,
    )


@router.get("/students", response_model=list[StudentOut])
def list_students(
    search: str | None = None,
    department_id: int | None = None,
    gender: str | None = None,
    skip: int = Query(0, ge=0),
    limit: int = Query(200, ge=1, le=500),
    _user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    q = db.query(Student)
    if department_id is not None:
        q = q.filter(Student.department_id == department_id)
    if gender:
        q = q.filter(Student.gender == gender)
    if search:
        like = f"%{search}%"
        q = q.filter((Student.full_name.ilike(like)) | (Student.student_code.ilike(like)))
    rows = q.order_by(Student.id).offset(skip).limit(limit).all()
    return [_serialize_student(s) for s in rows]


@router.get("/students/{student_id}", response_model=StudentOut)
def get_student(
    student_id: int,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    s = db.query(Student).filter(Student.id == student_id).first()
    if not s:
        raise HTTPException(status_code=404, detail="Student not found")
    if user.role == "student" and s.user_id != user.id:
        raise HTTPException(status_code=403, detail="Cannot view another student's private profile")
    return _serialize_student(s)


@router.post("/students", response_model=StudentOut, status_code=status.HTTP_201_CREATED)
def create_student(
    payload: StudentCreate,
    _admin: User = Depends(require_roles("admin")),
    db: Session = Depends(get_db),
):
    email = payload.email.strip().lower()
    if db.query(User).filter(User.email == email).first():
        raise HTTPException(status_code=400, detail="Email already exists")
    if db.query(Student).filter(Student.student_code == payload.student_code.strip()).first():
        raise HTTPException(status_code=400, detail="Student code already exists")
    u = User(email=email, password_hash=hash_password(payload.password), role="student", status="active")
    db.add(u)
    db.flush()
    s = Student(
        user_id=u.id,
        student_code=payload.student_code.strip(),
        full_name=payload.full_name.strip(),
        gender=payload.gender,
        department_id=payload.department_id,
        gpa=payload.gpa,
        skills=payload.skills,
        phone=payload.phone,
        bio=payload.bio,
    )
    db.add(s)
    db.commit()
    db.refresh(s)
    return _serialize_student(s)


@router.put("/students/{student_id}", response_model=StudentOut)
def update_student(
    student_id: int,
    payload: StudentUpdate,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    s = db.query(Student).filter(Student.id == student_id).first()
    if not s:
        raise HTTPException(status_code=404, detail="Student not found")
    if user.role == "student" and s.user_id != user.id:
        raise HTTPException(status_code=403, detail="Cannot update another student")
    if user.role == "company":
        raise HTTPException(status_code=403, detail="Companies cannot update student profiles")
    for field, val in payload.model_dump(exclude_unset=True).items():
        setattr(s, field, val)
    db.commit()
    db.refresh(s)
    return _serialize_student(s)


@router.delete("/students/{student_id}")
def delete_student(
    student_id: int,
    _admin: User = Depends(require_roles("admin")),
    db: Session = Depends(get_db),
):
    s = db.query(Student).filter(Student.id == student_id).first()
    if not s:
        raise HTTPException(status_code=404, detail="Student not found")
    u = db.query(User).filter(User.id == s.user_id).first()
    db.delete(s)
    if u:
        db.delete(u)
    db.commit()
    return {"deleted": True}


# --- Companies ---
@router.get("/companies", response_model=list[CompanyOut])
def list_companies(
    search: str | None = None,
    db: Session = Depends(get_db),
):
    q = db.query(Company)
    if search:
        q = q.filter(Company.name.ilike(f"%{search}%"))
    return q.order_by(Company.id).all()


@router.post("/companies", response_model=CompanyOut, status_code=status.HTTP_201_CREATED)
def create_company(
    payload: CompanyCreate,
    _admin: User = Depends(require_roles("admin")),
    db: Session = Depends(get_db),
):
    if db.query(Company).filter(Company.name == payload.name.strip()).first():
        raise HTTPException(status_code=400, detail="Company name already exists")
    c = Company(**payload.model_dump())
    db.add(c)
    db.commit()
    db.refresh(c)
    return c


@router.put("/companies/{company_id}", response_model=CompanyOut)
def update_company(
    company_id: int,
    payload: CompanyUpdate,
    user: User = Depends(require_roles("admin", "company")),
    db: Session = Depends(get_db),
):
    c = db.query(Company).filter(Company.id == company_id).first()
    if not c:
        raise HTTPException(status_code=404, detail="Company not found")
    if user.role == "company":
        cm = db.query(CompanyMember).filter(CompanyMember.user_id == user.id, CompanyMember.company_id == company_id).first()
        if not cm:
            raise HTTPException(status_code=403, detail="Cannot edit another company")
    for field, val in payload.model_dump(exclude_unset=True).items():
        setattr(c, field, val)
    db.commit()
    db.refresh(c)
    return c


@router.delete("/companies/{company_id}")
def delete_company(
    company_id: int,
    _admin: User = Depends(require_roles("admin")),
    db: Session = Depends(get_db),
):
    c = db.query(Company).filter(Company.id == company_id).first()
    if not c:
        raise HTTPException(status_code=404, detail="Company not found")
    db.delete(c)
    db.commit()
    return {"deleted": True}
