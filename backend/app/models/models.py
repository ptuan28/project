"""SQLAlchemy ORM models for all 21 core tables of MatchHub.

Compatible with both PostgreSQL (primary target) and SQLite (local fallback).
"""

from __future__ import annotations

from datetime import date, datetime, timezone
from typing import Any

from sqlalchemy import (
    JSON,
    Boolean,
    CheckConstraint,
    Date,
    DateTime,
    Float,
    ForeignKey,
    Index,
    Integer,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


# ============================================================
# A. ACCOUNTS & PROFILES (1–5)
# ============================================================


class User(Base):
    __tablename__ = "users"
    __table_args__ = (
        CheckConstraint("role IN ('admin', 'student', 'company')", name="ck_users_role"),
        CheckConstraint("status IN ('active', 'inactive', 'suspended')", name="ck_users_status"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    email: Mapped[str] = mapped_column(String(255), unique=True, nullable=False, index=True)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    role: Mapped[str] = mapped_column(String(20), nullable=False, index=True)
    status: Mapped[str] = mapped_column(String(20), nullable=False, default="active")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow, nullable=False)

    student: Mapped[Student | None] = relationship("Student", back_populates="user", uselist=False)
    company_memberships: Mapped[list[CompanyMember]] = relationship(
        "CompanyMember", back_populates="user", cascade="all, delete-orphan"
    )


class Department(Base):
    __tablename__ = "departments"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    code: Mapped[str] = mapped_column(String(32), unique=True, nullable=False, index=True)
    name: Mapped[str] = mapped_column(String(255), nullable=False)

    students: Mapped[list[Student]] = relationship("Student", back_populates="department")


class Student(Base):
    __tablename__ = "students"
    __table_args__ = (
        CheckConstraint("gender IN ('male', 'female', 'other')", name="ck_students_gender"),
        CheckConstraint("gpa >= 0.0 AND gpa <= 4.0", name="ck_students_gpa"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False
    )
    student_code: Mapped[str] = mapped_column(String(50), unique=True, nullable=False, index=True)
    full_name: Mapped[str] = mapped_column(String(255), nullable=False)
    gender: Mapped[str] = mapped_column(String(16), nullable=False, default="male")
    department_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("departments.id", ondelete="SET NULL"), nullable=True, index=True
    )
    gpa: Mapped[float] = mapped_column(Float, nullable=False, default=3.0)
    skills: Mapped[str | None] = mapped_column(Text, nullable=True)
    phone: Mapped[str | None] = mapped_column(String(30), nullable=True)
    bio: Mapped[str | None] = mapped_column(Text, nullable=True)

    user: Mapped[User] = relationship("User", back_populates="student")
    department: Mapped[Department | None] = relationship("Department", back_populates="students")


class Company(Base):
    __tablename__ = "companies"
    __table_args__ = (
        CheckConstraint("status IN ('active', 'inactive', 'pending')", name="ck_companies_status"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String(255), unique=True, nullable=False, index=True)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    address: Mapped[str | None] = mapped_column(String(500), nullable=True)
    website: Mapped[str | None] = mapped_column(String(255), nullable=True)
    status: Mapped[str] = mapped_column(String(20), nullable=False, default="active")

    members: Mapped[list[CompanyMember]] = relationship(
        "CompanyMember", back_populates="company", cascade="all, delete-orphan"
    )
    positions: Mapped[list[InternshipPosition]] = relationship(
        "InternshipPosition", back_populates="company", cascade="all, delete-orphan"
    )


class CompanyMember(Base):
    __tablename__ = "company_members"
    __table_args__ = (
        UniqueConstraint("user_id", "company_id", name="uq_company_members_user_company"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    company_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("companies.id", ondelete="CASCADE"), nullable=False, index=True
    )
    position: Mapped[str] = mapped_column(String(120), nullable=False, default="Recruiter")

    user: Mapped[User] = relationship("User", back_populates="company_memberships")
    company: Mapped[Company] = relationship("Company", back_populates="members")


# ============================================================
# B. INTERNSHIPS (6–10)
# ============================================================


class InternshipCycle(Base):
    __tablename__ = "internship_cycles"
    __table_args__ = (
        CheckConstraint(
            "status IN ('draft', 'open', 'closed', 'matched', 'published', 'archived')",
            name="ck_internship_cycles_status",
        ),
        CheckConstraint("end_date >= start_date", name="ck_internship_cycles_dates"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String(255), unique=True, nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    start_date: Mapped[date] = mapped_column(Date, nullable=False)
    end_date: Mapped[date] = mapped_column(Date, nullable=False)
    deadline: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    status: Mapped[str] = mapped_column(String(20), nullable=False, default="open")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow, nullable=False)

    positions: Mapped[list[InternshipPosition]] = relationship(
        "InternshipPosition", back_populates="cycle", cascade="all, delete-orphan"
    )


class InternshipPosition(Base):
    __tablename__ = "internship_positions"
    __table_args__ = (
        CheckConstraint("quota > 0", name="ck_positions_quota_positive"),
        CheckConstraint("status IN ('open', 'closed', 'filled')", name="ck_positions_status"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    company_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("companies.id", ondelete="CASCADE"), nullable=False, index=True
    )
    cycle_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("internship_cycles.id", ondelete="CASCADE"), nullable=False, index=True
    )
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    requirements: Mapped[str | None] = mapped_column(Text, nullable=True)
    location: Mapped[str | None] = mapped_column(String(255), nullable=True)
    quota: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    status: Mapped[str] = mapped_column(String(20), nullable=False, default="open")

    company: Mapped[Company] = relationship("Company", back_populates="positions")
    cycle: Mapped[InternshipCycle] = relationship("InternshipCycle", back_populates="positions")


class StudentPreference(Base):
    __tablename__ = "student_preferences"
    __table_args__ = (
        UniqueConstraint("student_id", "cycle_id", "position_id", name="uq_student_pref_position"),
        UniqueConstraint("student_id", "cycle_id", "rank", name="uq_student_pref_rank"),
        CheckConstraint("rank >= 1", name="ck_student_pref_rank_pos"),
        Index("ix_student_pref_student_cycle", "student_id", "cycle_id"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    student_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("students.id", ondelete="CASCADE"), nullable=False
    )
    cycle_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("internship_cycles.id", ondelete="CASCADE"), nullable=False
    )
    position_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("internship_positions.id", ondelete="CASCADE"), nullable=False
    )
    rank: Mapped[int] = mapped_column(Integer, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow, nullable=False)


class PositionPreference(Base):
    __tablename__ = "position_preferences"
    __table_args__ = (
        UniqueConstraint("position_id", "student_id", name="uq_position_pref_student"),
        UniqueConstraint("position_id", "rank", name="uq_position_pref_rank"),
        CheckConstraint("rank >= 1", name="ck_position_pref_rank_pos"),
        Index("ix_position_pref_position", "position_id"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    position_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("internship_positions.id", ondelete="CASCADE"), nullable=False
    )
    student_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("students.id", ondelete="CASCADE"), nullable=False
    )
    rank: Mapped[int] = mapped_column(Integer, nullable=False)
    score: Mapped[float] = mapped_column(Float, nullable=False, default=1.0)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow, nullable=False)


class CompanyDepartmentQuota(Base):
    __tablename__ = "company_department_quotas"
    __table_args__ = (
        UniqueConstraint(
            "company_id", "cycle_id", "department_id", name="uq_company_dept_quota"
        ),
        CheckConstraint("min_count >= 0", name="ck_dept_quota_min_count"),
        CheckConstraint("min_ratio >= 0.0 AND min_ratio <= 1.0", name="ck_dept_quota_min_ratio"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    company_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("companies.id", ondelete="CASCADE"), nullable=False, index=True
    )
    cycle_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("internship_cycles.id", ondelete="CASCADE"), nullable=False, index=True
    )
    department_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("departments.id", ondelete="CASCADE"), nullable=False, index=True
    )
    min_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    min_ratio: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)


# ============================================================
# C. DORMITORY (11–16)
# ============================================================


class DormCycle(Base):
    __tablename__ = "dorm_cycles"
    __table_args__ = (
        CheckConstraint(
            "status IN ('draft', 'open', 'closed', 'matched', 'published', 'archived')",
            name="ck_dorm_cycles_status",
        ),
        CheckConstraint("end_date >= start_date", name="ck_dorm_cycles_dates"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String(255), unique=True, nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    start_date: Mapped[date] = mapped_column(Date, nullable=False)
    end_date: Mapped[date] = mapped_column(Date, nullable=False)
    deadline: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    group_policy: Mapped[str] = mapped_column(
        String(40), nullable=False, default="clique_mutual"
    )
    status: Mapped[str] = mapped_column(String(20), nullable=False, default="open")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow, nullable=False)


class DormBuilding(Base):
    __tablename__ = "dorm_buildings"
    __table_args__ = (
        CheckConstraint(
            "gender_policy IN ('male', 'female', 'mixed')", name="ck_building_gender_policy"
        ),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String(255), unique=True, nullable=False)
    address: Mapped[str | None] = mapped_column(String(500), nullable=True)
    gender_policy: Mapped[str] = mapped_column(String(20), nullable=False, default="mixed")

    rooms: Mapped[list[Room]] = relationship(
        "Room", back_populates="building", cascade="all, delete-orphan"
    )


class Room(Base):
    __tablename__ = "rooms"
    __table_args__ = (
        UniqueConstraint("building_id", "room_number", name="uq_building_room_number"),
        CheckConstraint("capacity IN (2, 4, 6)", name="ck_rooms_capacity"),
        CheckConstraint("gender_policy IN ('male', 'female', 'mixed')", name="ck_rooms_gender_policy"),
        CheckConstraint("status IN ('available', 'full', 'maintenance')", name="ck_rooms_status"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    building_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("dorm_buildings.id", ondelete="CASCADE"), nullable=False, index=True
    )
    room_number: Mapped[str] = mapped_column(String(50), nullable=False)
    floor: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    capacity: Mapped[int] = mapped_column(Integer, nullable=False)
    gender_policy: Mapped[str] = mapped_column(String(20), nullable=False, default="male")
    status: Mapped[str] = mapped_column(String(20), nullable=False, default="available")

    building: Mapped[DormBuilding] = relationship("DormBuilding", back_populates="rooms")


class DormApplication(Base):
    __tablename__ = "dorm_applications"
    __table_args__ = (
        UniqueConstraint("student_id", "cycle_id", name="uq_dorm_app_student_cycle"),
        CheckConstraint(
            "status IN ('submitted', 'approved', 'rejected', 'assigned', 'waitlisted')",
            name="ck_dorm_app_status",
        ),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    student_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("students.id", ondelete="CASCADE"), nullable=False, index=True
    )
    cycle_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("dorm_cycles.id", ondelete="CASCADE"), nullable=False, index=True
    )
    preferred_capacity: Mapped[int | None] = mapped_column(Integer, nullable=True)
    priority: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    note: Mapped[str | None] = mapped_column(Text, nullable=True)
    status: Mapped[str] = mapped_column(String(20), nullable=False, default="submitted")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow, nullable=False)


class RoommatePreference(Base):
    __tablename__ = "roommate_preferences"
    __table_args__ = (
        CheckConstraint("requester_id <> target_id", name="ck_roommate_not_self"),
        CheckConstraint("rank >= 1", name="ck_roommate_rank_pos"),
        UniqueConstraint("cycle_id", "requester_id", "target_id", name="uq_roommate_pair"),
        UniqueConstraint("cycle_id", "requester_id", "rank", name="uq_roommate_rank"),
        Index("ix_roommate_cycle_requester", "cycle_id", "requester_id"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    cycle_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("dorm_cycles.id", ondelete="CASCADE"), nullable=False
    )
    requester_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("students.id", ondelete="CASCADE"), nullable=False
    )
    target_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("students.id", ondelete="CASCADE"), nullable=False
    )
    rank: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow, nullable=False)


class RoomAssignment(Base):
    __tablename__ = "room_assignments"
    __table_args__ = (
        UniqueConstraint("cycle_id", "student_id", "matching_run_id", name="uq_room_assign_run_student"),
        CheckConstraint("status IN ('assigned', 'published', 'cancelled')", name="ck_room_assign_status"),
        Index("ix_room_assign_cycle_room", "cycle_id", "room_id"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    cycle_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("dorm_cycles.id", ondelete="CASCADE"), nullable=False
    )
    room_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("rooms.id", ondelete="CASCADE"), nullable=False
    )
    student_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("students.id", ondelete="CASCADE"), nullable=False
    )
    matching_run_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("matching_runs.id", ondelete="CASCADE"), nullable=False
    )
    status: Mapped[str] = mapped_column(String(20), nullable=False, default="assigned")


# ============================================================
# D. ALGORITHM RESULTS (17–20) & E. CONSTRAINTS (21)
# ============================================================


class MatchingRun(Base):
    __tablename__ = "matching_runs"
    __table_args__ = (
        CheckConstraint(
            "(internship_cycle_id IS NOT NULL AND dorm_cycle_id IS NULL) OR "
            "(internship_cycle_id IS NULL AND dorm_cycle_id IS NOT NULL)",
            name="ck_matching_runs_exactly_one_cycle",
        ),
        CheckConstraint("run_type IN ('internship', 'dorm')", name="ck_matching_runs_type"),
        CheckConstraint(
            "status IN ('running', 'completed', 'published', 'failed', 'infeasible')",
            name="ck_matching_runs_status",
        ),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    internship_cycle_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("internship_cycles.id", ondelete="CASCADE"), nullable=True, index=True
    )
    dorm_cycle_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("dorm_cycles.id", ondelete="CASCADE"), nullable=True, index=True
    )
    run_type: Mapped[str] = mapped_column(String(20), nullable=False, index=True)
    algorithm: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    status: Mapped[str] = mapped_column(String(20), nullable=False, default="completed")
    is_published: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    created_by: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow, nullable=False)
    runtime_ms: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    metrics: Mapped[dict[str, Any] | None] = mapped_column(JSON, nullable=True)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)


class InternshipMatch(Base):
    __tablename__ = "internship_matches"
    __table_args__ = (
        UniqueConstraint("matching_run_id", "student_id", name="uq_internship_match_run_student"),
        Index("ix_internship_match_run_pos", "matching_run_id", "position_id"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    matching_run_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("matching_runs.id", ondelete="CASCADE"), nullable=False
    )
    student_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("students.id", ondelete="CASCADE"), nullable=False
    )
    position_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("internship_positions.id", ondelete="CASCADE"), nullable=False
    )
    student_rank: Mapped[int | None] = mapped_column(Integer, nullable=True)
    position_rank: Mapped[int | None] = mapped_column(Integer, nullable=True)
    total_score: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)


class BlockingPair(Base):
    __tablename__ = "blocking_pairs"
    __table_args__ = (
        UniqueConstraint(
            "matching_run_id", "student_id", "position_id", name="uq_blocking_pair_internship"
        ),
        Index("ix_blocking_pair_run", "matching_run_id"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    matching_run_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("matching_runs.id", ondelete="CASCADE"), nullable=False
    )
    student_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("students.id", ondelete="CASCADE"), nullable=False
    )
    position_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("internship_positions.id", ondelete="CASCADE"), nullable=True
    )
    other_student_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("students.id", ondelete="CASCADE"), nullable=True
    )
    reason: Mapped[str] = mapped_column(Text, nullable=False)


class DormMatchingResult(Base):
    __tablename__ = "dorm_matching_results"
    __table_args__ = (
        UniqueConstraint("matching_run_id", "student_id", name="uq_dorm_result_run_student"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    matching_run_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("matching_runs.id", ondelete="CASCADE"), nullable=False
    )
    student_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("students.id", ondelete="CASCADE"), nullable=False
    )
    room_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("rooms.id", ondelete="SET NULL"), nullable=True
    )
    status: Mapped[str] = mapped_column(String(20), nullable=False, default="assigned")
    reason: Mapped[str | None] = mapped_column(Text, nullable=True)


class MatchingConstraint(Base):
    __tablename__ = "matching_constraints"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    matching_run_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("matching_runs.id", ondelete="CASCADE"), nullable=False, index=True
    )
    constraint_type: Mapped[str] = mapped_column(String(64), nullable=False)
    constraint_value: Mapped[dict[str, Any] | None] = mapped_column(JSON, nullable=True)
    is_hard_constraint: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
