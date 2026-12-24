"""Authentication routes: login, register (student), me."""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.database import get_db
from app.core.security import create_access_token, hash_password, verify_password
from app.models.models import CompanyMember, Student, User
from app.schemas.schemas import LoginRequest, RegisterStudentRequest, TokenResponse, UserOut

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/login", response_model=TokenResponse)
def login(payload: LoginRequest, db: Session = Depends(get_db)):
    email = payload.email.strip().lower()
    user = db.query(User).filter(User.email == email).first()
    if not user or not verify_password(payload.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Email hoặc mật khẩu không chính xác",
        )
    if user.status != "active":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Tài khoản đang bị khóa hoặc ngừng hoạt động",
        )
    token = create_access_token(str(user.id), user.role)
    return TokenResponse(access_token=token, user=UserOut.model_validate(user))


@router.post("/register", response_model=TokenResponse, status_code=status.HTTP_201_CREATED)
def register_student(payload: RegisterStudentRequest, db: Session = Depends(get_db)):
    email = payload.email.strip().lower()
    if db.query(User).filter(User.email == email).first():
        raise HTTPException(status_code=400, detail="Email đã được sử dụng")
    if db.query(Student).filter(Student.student_code == payload.student_code.strip()).first():
        raise HTTPException(status_code=400, detail="Mã sinh viên đã tồn tại")

    user = User(
        email=email,
        password_hash=hash_password(payload.password),
        role="student",
        status="active",
    )
    db.add(user)
    db.flush()

    student = Student(
        user_id=user.id,
        student_code=payload.student_code.strip(),
        full_name=payload.full_name.strip(),
        gender=payload.gender,
        department_id=payload.department_id,
        gpa=payload.gpa,
    )
    db.add(student)
    db.commit()
    db.refresh(user)

    token = create_access_token(str(user.id), user.role)
    return TokenResponse(access_token=token, user=UserOut.model_validate(user))


@router.get("/me")
def get_me(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    result: dict = {
        "id": user.id,
        "email": user.email,
        "role": user.role,
        "status": user.status,
        "created_at": user.created_at,
        "student": None,
        "company_id": None,
    }
    if user.role == "student":
        st = db.query(Student).filter(Student.user_id == user.id).first()
        if st:
            result["student"] = {
                "id": st.id,
                "student_code": st.student_code,
                "full_name": st.full_name,
                "gender": st.gender,
                "department_id": st.department_id,
                "gpa": st.gpa,
                "skills": st.skills,
                "phone": st.phone,
                "bio": st.bio,
            }
    elif user.role == "company":
        cm = db.query(CompanyMember).filter(CompanyMember.user_id == user.id).first()
        if cm:
            result["company_id"] = cm.company_id
    return result
