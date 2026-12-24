"""Pydantic v2 request/response schemas for MatchHub API."""

from __future__ import annotations

from datetime import date, datetime
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, EmailStr, Field


# --- Auth ---
class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserOut


class LoginRequest(BaseModel):
    email: str
    password: str


class RegisterStudentRequest(BaseModel):
    email: str
    password: str = Field(min_length=6, max_length=128)
    student_code: str = Field(min_length=2, max_length=50)
    full_name: str = Field(min_length=2, max_length=255)
    gender: Literal["male", "female", "other"] = "male"
    department_id: int | None = None
    gpa: float = Field(default=3.0, ge=0.0, le=4.0)


# --- Users & Profiles ---
class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    email: str
    role: str
    status: str
    created_at: datetime


class UserCreate(BaseModel):
    email: str
    password: str = Field(min_length=6)
    role: Literal["admin", "student", "company"]
    status: Literal["active", "inactive", "suspended"] = "active"


class UserUpdate(BaseModel):
    role: Literal["admin", "student", "company"] | None = None
    status: Literal["active", "inactive", "suspended"] | None = None
    password: str | None = Field(default=None, min_length=6)


class DepartmentCreate(BaseModel):
    code: str = Field(min_length=1, max_length=32)
    name: str = Field(min_length=2, max_length=255)


class DepartmentOut(DepartmentCreate):
    model_config = ConfigDict(from_attributes=True)
    id: int


class StudentCreate(BaseModel):
    email: str
    password: str = Field(default="Student@123", min_length=6)
    student_code: str = Field(min_length=2, max_length=50)
    full_name: str = Field(min_length=2, max_length=255)
    gender: Literal["male", "female", "other"] = "male"
    department_id: int | None = None
    gpa: float = Field(default=3.0, ge=0.0, le=4.0)
    skills: str | None = None
    phone: str | None = None
    bio: str | None = None


class StudentUpdate(BaseModel):
    full_name: str | None = None
    gender: Literal["male", "female", "other"] | None = None
    department_id: int | None = None
    gpa: float | None = Field(default=None, ge=0.0, le=4.0)
    skills: str | None = None
    phone: str | None = None
    bio: str | None = None


class StudentOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    user_id: int
    student_code: str
    full_name: str
    gender: str
    department_id: int | None
    gpa: float
    skills: str | None = None
    phone: str | None = None
    bio: str | None = None
    email: str | None = None
    department_name: str | None = None
    department_code: str | None = None


class CompanyCreate(BaseModel):
    name: str = Field(min_length=2, max_length=255)
    description: str | None = None
    address: str | None = None
    website: str | None = None
    status: Literal["active", "inactive", "pending"] = "active"


class CompanyUpdate(BaseModel):
    name: str | None = None
    description: str | None = None
    address: str | None = None
    website: str | None = None
    status: Literal["active", "inactive", "pending"] | None = None


class CompanyOut(CompanyCreate):
    model_config = ConfigDict(from_attributes=True)
    id: int


# --- Internship ---
class InternshipCycleCreate(BaseModel):
    name: str = Field(min_length=2, max_length=255)
    description: str | None = None
    start_date: date
    end_date: date
    deadline: datetime | None = None
    status: Literal["draft", "open", "closed", "matched", "published", "archived"] = "open"


class InternshipCycleUpdate(BaseModel):
    name: str | None = None
    description: str | None = None
    start_date: date | None = None
    end_date: date | None = None
    deadline: datetime | None = None
    status: Literal["draft", "open", "closed", "matched", "published", "archived"] | None = None


class InternshipCycleOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
    description: str | None
    start_date: date
    end_date: date
    deadline: datetime | None
    status: str
    created_at: datetime


class InternshipPositionCreate(BaseModel):
    company_id: int
    cycle_id: int
    title: str = Field(min_length=2, max_length=255)
    description: str | None = None
    requirements: str | None = None
    location: str | None = None
    quota: int = Field(ge=1)
    status: Literal["open", "closed", "filled"] = "open"


class InternshipPositionUpdate(BaseModel):
    title: str | None = None
    description: str | None = None
    requirements: str | None = None
    location: str | None = None
    quota: int | None = Field(default=None, ge=1)
    status: Literal["open", "closed", "filled"] | None = None


class InternshipPositionOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    company_id: int
    cycle_id: int
    title: str
    description: str | None
    requirements: str | None
    location: str | None
    quota: int
    status: str
    company_name: str | None = None


class StudentPreferenceItem(BaseModel):
    position_id: int
    rank: int = Field(ge=1)


class StudentPreferencesBulk(BaseModel):
    cycle_id: int
    student_id: int | None = None  # optional for student self; required for admin
    preferences: list[StudentPreferenceItem]


class PositionPreferenceItem(BaseModel):
    student_id: int
    rank: int = Field(ge=1)
    score: float = Field(default=1.0, ge=0.0)


class PositionPreferencesBulk(BaseModel):
    position_id: int
    preferences: list[PositionPreferenceItem]


class CompanyDeptQuotaCreate(BaseModel):
    company_id: int
    cycle_id: int
    department_id: int
    min_count: int = Field(default=0, ge=0)
    min_ratio: float = Field(default=0.0, ge=0.0, le=1.0)


class CompanyDeptQuotaOut(CompanyDeptQuotaCreate):
    model_config = ConfigDict(from_attributes=True)
    id: int
    company_name: str | None = None
    department_name: str | None = None


# --- Matching ---
class RunInternshipMatchingRequest(BaseModel):
    cycle_id: int
    algorithm: Literal[
        "gale_shapley",
        "hospital_residents",
        "hopcroft_karp",
        "hungarian",
        "diversity_milp",
    ]
    use_diversity_constraints: bool = False
    notes: str | None = None


class RunDormMatchingRequest(BaseModel):
    cycle_id: int
    algorithm: Literal["irving_roommates", "dorm_grouping"] = "dorm_grouping"
    group_policy: Literal["clique_mutual", "connected_mutual", "majority_mutual"] | None = None
    notes: str | None = None


class MatchingRunOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    internship_cycle_id: int | None
    dorm_cycle_id: int | None
    run_type: str
    algorithm: str
    status: str
    is_published: bool
    created_by: int | None
    created_at: datetime
    runtime_ms: float
    metrics: dict[str, Any] | None
    notes: str | None


# --- Dormitory ---
class DormCycleCreate(BaseModel):
    name: str = Field(min_length=2, max_length=255)
    description: str | None = None
    start_date: date
    end_date: date
    deadline: datetime | None = None
    group_policy: Literal["clique_mutual", "connected_mutual", "majority_mutual"] = "clique_mutual"
    status: Literal["draft", "open", "closed", "matched", "published", "archived"] = "open"


class DormCycleUpdate(BaseModel):
    name: str | None = None
    description: str | None = None
    start_date: date | None = None
    end_date: date | None = None
    deadline: datetime | None = None
    group_policy: Literal["clique_mutual", "connected_mutual", "majority_mutual"] | None = None
    status: Literal["draft", "open", "closed", "matched", "published", "archived"] | None = None


class DormCycleOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
    description: str | None
    start_date: date
    end_date: date
    deadline: datetime | None
    group_policy: str
    status: str
    created_at: datetime


class DormBuildingCreate(BaseModel):
    name: str = Field(min_length=2, max_length=255)
    address: str | None = None
    gender_policy: Literal["male", "female", "mixed"] = "mixed"


class DormBuildingOut(DormBuildingCreate):
    model_config = ConfigDict(from_attributes=True)
    id: int


class RoomCreate(BaseModel):
    building_id: int
    room_number: str = Field(min_length=1, max_length=50)
    floor: int = Field(default=1, ge=1)
    capacity: Literal[2, 4, 6]
    gender_policy: Literal["male", "female", "mixed"] = "male"
    status: Literal["available", "full", "maintenance"] = "available"


class RoomUpdate(BaseModel):
    capacity: Literal[2, 4, 6] | None = None
    gender_policy: Literal["male", "female", "mixed"] | None = None
    status: Literal["available", "full", "maintenance"] | None = None


class RoomOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    building_id: int
    room_number: str
    floor: int
    capacity: int
    gender_policy: str
    status: str
    building_name: str | None = None


class DormApplicationCreate(BaseModel):
    cycle_id: int
    student_id: int | None = None
    preferred_capacity: Literal[2, 4, 6] | None = None
    priority: int = Field(default=1, ge=1, le=5)
    note: str | None = None


class RoommatePrefItem(BaseModel):
    target_id: int
    rank: int = Field(default=1, ge=1)


class RoommatePrefsBulk(BaseModel):
    cycle_id: int
    requester_id: int | None = None
    preferences: list[RoommatePrefItem]
