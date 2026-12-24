"""Seed realistic demo data for MatchHub (idempotent)."""

from __future__ import annotations

from datetime import date, datetime, timedelta, timezone

from sqlalchemy.orm import Session

from app.core.security import hash_password
from app.models.models import (
    Company,
    CompanyDepartmentQuota,
    CompanyMember,
    Department,
    DormApplication,
    DormBuilding,
    DormCycle,
    InternshipCycle,
    InternshipPosition,
    PositionPreference,
    Room,
    RoommatePreference,
    Student,
    StudentPreference,
    User,
)
from app.services.matching_service import run_dorm_matching, run_internship_matching


def seed_database(db: Session) -> None:
    if db.query(User).first() is not None:
        return

    # 1. Departments
    depts = [
        Department(code="CSE", name="Khoa học & Kỹ thuật Máy tính"),
        Department(code="DS", name="Khoa học Dữ liệu"),
        Department(code="EE", name="Kỹ thuật Điện – Điện tử"),
        Department(code="BM", name="Quản trị Kinh doanh"),
    ]
    db.add_all(depts)
    db.flush()
    dept_map = {d.code: d for d in depts}

    # 2. Admin user
    admin = User(
        email="admin@matchhub.edu.vn",
        password_hash=hash_password("Admin@123"),
        role="admin",
        status="active",
    )
    db.add(admin)
    db.flush()

    # 3. Companies & Company accounts
    company_specs = [
        ("VNG Corporation", "Công ty công nghệ hàng đầu Việt Nam", "TP. Hồ Chí Minh", "https://vng.com.vn", "hr@vng.demo"),
        ("FPT Software", "Dịch vụ phần mềm và chuyển đổi số toàn cầu", "Hà Nội", "https://fptsoftware.com", "hr@fpt.demo"),
        ("Viettel Solutions", "Giải pháp công nghệ thông tin và viễn thông", "Hà Nội", "https://solutions.viettel.vn", "hr@viettel.demo"),
        ("Shopee Vietnam", "Nền tảng thương mại điện tử khu vực Đông Nam Á", "TP. Hồ Chí Minh", "https://shopee.vn", "hr@shopee.demo"),
    ]
    companies: list[Company] = []
    for name, desc, addr, web, email in company_specs:
        c = Company(name=name, description=desc, address=addr, website=web, status="active")
        db.add(c)
        db.flush()
        u = User(email=email, password_hash=hash_password("Company@123"), role="company", status="active")
        db.add(u)
        db.flush()
        db.add(CompanyMember(user_id=u.id, company_id=c.id, position="Talent Acquisition Lead"))
        companies.append(c)

    # 4. Students (16 realistic demo students: 8 male, 8 female)
    student_specs = [
        ("SV2026001", "Nguyễn Minh Anh", "female", "CSE", 3.85, "Python, React, FastAPI"),
        ("SV2026002", "Trần Quốc Bảo", "male", "CSE", 3.72, "Go, Docker, PostgreSQL"),
        ("SV2026003", "Lê Thu Hà", "female", "DS", 3.91, "Python, SQL, ML, PyTorch"),
        ("SV2026004", "Phạm Gia Huy", "male", "DS", 3.58, "R, Statistics, Tableau"),
        ("SV2026005", "Hoàng Ngọc Linh", "female", "EE", 3.64, "C++, Embedded, IoT"),
        ("SV2026006", "Đặng Đức Mạnh", "male", "CSE", 3.45, "Java, Spring Boot, Redis"),
        ("SV2026007", "Vũ Phương Thảo", "female", "BM", 3.78, "Product Management, Analytics"),
        ("SV2026008", "Bùi Tuấn Kiệt", "male", "EE", 3.52, "MATLAB, Signal Processing"),
        ("SV2026009", "Đỗ Hải Yến", "female", "CSE", 3.80, "TypeScript, Next.js, GraphQL"),
        ("SV2026010", "Ngô Hoàng Nam", "male", "DS", 3.68, "Python, Spark, Airflow"),
        ("SV2026011", "Dương Khánh Vy", "female", "DS", 3.74, "NLP, Scikit-learn, SQL"),
        ("SV2026012", "Lý Thành Đạt", "male", "CSE", 3.40, "Flutter, Firebase, Dart"),
        ("SV2026013", "Phan Bảo Trâm", "female", "EE", 3.60, "PCB Design, Verilog"),
        ("SV2026014", "Võ Anh Khoa", "male", "BM", 3.55, "Business Analysis, SQL"),
        ("SV2026015", "Trịnh Mai Phương", "female", "BM", 3.82, "Growth Marketing, Excel"),
        ("SV2026016", "Hồ Quang Vinh", "male", "CSE", 3.69, "Rust, Kubernetes, Linux"),
    ]
    students: list[Student] = []
    for i, (code, name, gender, dcode, gpa, skills) in enumerate(student_specs, start=1):
        email = f"student{i}@matchhub.edu.vn" if i <= 3 else f"{code.lower()}@matchhub.edu.vn"
        u = User(email=email, password_hash=hash_password("Student@123"), role="student", status="active")
        db.add(u)
        db.flush()
        s = Student(
            user_id=u.id,
            student_code=code,
            full_name=name,
            gender=gender,
            department_id=dept_map[dcode].id,
            gpa=gpa,
            skills=skills,
            phone=f"0901000{i:03d}",
        )
        db.add(s)
        students.append(s)
    db.flush()

    # 5. Internship Cycle
    today = date.today()
    int_cycle = InternshipCycle(
        name="Kỳ thực tập Xuân 2027 (DEMO)",
        description="Dữ liệu mẫu phục vụ trình diễn và kiểm thử các thuật toán T1–T6 & HiGHS MILP.",
        start_date=today - timedelta(days=5),
        end_date=today + timedelta(days=120),
        deadline=datetime.now(timezone.utc) + timedelta(days=30),
        status="open",
    )
    db.add(int_cycle)
    db.flush()

    # 6. Internship Positions (total quota = 16)
    pos_specs = [
        (companies[0], "Backend Software Intern", "Phát triển microservices với Python/Go", "TP. Hồ Chí Minh", 3),
        (companies[0], "AI & Data Science Intern", "Xây dựng mô hình gợi ý & NLP", "TP. Hồ Chí Minh", 2),
        (companies[1], "Fullstack React/FastAPI Intern", "Tham gia dự án web nội bộ", "Hà Nội", 3),
        (companies[1], "Cloud & DevOps Intern", "Triển khai Docker, CI/CD, Kubernetes", "Hà Nội", 2),
        (companies[2], "Embedded & IoT Intern", "Thiết kế hệ thống cảm biến thông minh", "Hà Nội", 2),
        (companies[3], "Product Analytics Intern", "Phân tích dữ liệu sản phẩm TMĐT", "TP. Hồ Chí Minh", 2),
        (companies[3], "Data Engineering Intern", "Xây dựng pipeline dữ liệu lớn", "TP. Hồ Chí Minh", 2),
    ]
    positions: list[InternshipPosition] = []
    for comp, title, desc, loc, quota in pos_specs:
        p = InternshipPosition(
            company_id=comp.id,
            cycle_id=int_cycle.id,
            title=title,
            description=desc,
            location=loc,
            quota=quota,
            status="open",
        )
        db.add(p)
        positions.append(p)
    db.flush()

    # 7. Student Preferences (structured so algorithms show clear differences)
    pref_matrix = [
        [0, 2, 1, 3, 6],
        [0, 3, 2, 6, 5],
        [1, 6, 5, 0, 2],
        [6, 1, 5, 2, 0],
        [4, 2, 3, 0, 5],
        [2, 0, 3, 6, 4],
        [5, 6, 1, 2, 0],
        [4, 3, 2, 0, 5],
        [2, 0, 3, 1, 5],
        [6, 1, 3, 0, 2],
        [1, 6, 5, 2, 0],
        [2, 0, 3, 4, 5],
        [4, 2, 3, 0, 1],
        [5, 2, 6, 0, 3],
        [5, 6, 2, 1, 0],
        [3, 0, 2, 6, 4],
    ]
    for si, pref_indices in enumerate(pref_matrix):
        for r_idx, pi in enumerate(pref_indices, start=1):
            db.add(
                StudentPreference(
                    student_id=students[si].id,
                    cycle_id=int_cycle.id,
                    position_id=positions[pi].id,
                    rank=r_idx,
                )
            )

    # 8. Position Preferences (company rankings)
    for pi, pos in enumerate(positions):
        # Rank applicants favoring GPA with slight deterministic permutation per position
        candidates = [
            si for si, plist in enumerate(pref_matrix) if pi in plist
        ]
        candidates.sort(key=lambda si: (-students[si].gpa, (si * 3 + pi) % 7))
        for r_idx, si in enumerate(candidates, start=1):
            db.add(
                PositionPreference(
                    position_id=pos.id,
                    student_id=students[si].id,
                    rank=r_idx,
                    score=round(10.0 - r_idx * 0.5, 2),
                )
            )

    # 9. Diversity Quotas (F6)
    db.add(
        CompanyDepartmentQuota(
            company_id=companies[0].id,
            cycle_id=int_cycle.id,
            department_id=dept_map["CSE"].id,
            min_count=2,
            min_ratio=0.4,
        )
    )
    db.add(
        CompanyDepartmentQuota(
            company_id=companies[1].id,
            cycle_id=int_cycle.id,
            department_id=dept_map["CSE"].id,
            min_count=2,
            min_ratio=0.4,
        )
    )
    db.add(
        CompanyDepartmentQuota(
            company_id=companies[3].id,
            cycle_id=int_cycle.id,
            department_id=dept_map["BM"].id,
            min_count=1,
            min_ratio=0.25,
        )
    )

    # 10. Dormitory Buildings, Rooms, Cycle, Applications, Mutual Roommate Preferences
    b_male = DormBuilding(name="Tòa A – KTX Nam", address="Khu nội trú ĐHQG", gender_policy="male")
    b_female = DormBuilding(name="Tòa B – KTX Nữ", address="Khu nội trú ĐHQG", gender_policy="female")
    db.add_all([b_male, b_female])
    db.flush()

    rooms = [
        Room(building_id=b_male.id, room_number="A101", floor=1, capacity=2, gender_policy="male"),
        Room(building_id=b_male.id, room_number="A102", floor=1, capacity=2, gender_policy="male"),
        Room(building_id=b_male.id, room_number="A201", floor=2, capacity=4, gender_policy="male"),
        Room(building_id=b_male.id, room_number="A301", floor=3, capacity=6, gender_policy="male"),
        Room(building_id=b_female.id, room_number="B101", floor=1, capacity=2, gender_policy="female"),
        Room(building_id=b_female.id, room_number="B102", floor=1, capacity=2, gender_policy="female"),
        Room(building_id=b_female.id, room_number="B201", floor=2, capacity=4, gender_policy="female"),
        Room(building_id=b_female.id, room_number="B301", floor=3, capacity=6, gender_policy="female"),
    ]
    db.add_all(rooms)
    db.flush()

    dorm_cycle = DormCycle(
        name="Kỳ KTX Học kỳ II 2026–2027 (DEMO)",
        description="Dữ liệu mẫu phân phòng 2/4/6 người theo giới tính và nguyện vọng bạn cùng phòng tương hỗ.",
        start_date=today - timedelta(days=3),
        end_date=today + timedelta(days=150),
        deadline=datetime.now(timezone.utc) + timedelta(days=20),
        group_policy="clique_mutual",
        status="open",
    )
    db.add(dorm_cycle)
    db.flush()

    for s in students:
        db.add(
            DormApplication(
                student_id=s.id,
                cycle_id=dorm_cycle.id,
                preferred_capacity=2 if s.id % 2 == 0 else 4,
                priority=1,
                status="submitted",
            )
        )

    # Mutual pairs & a 4-clique among female students (0, 2, 8, 10) and male students (1, 3, 5, 9)
    mutual_groups = [
        [0, 2, 8, 10],   # female 4-clique (SV1, SV3, SV9, SV11)
        [4, 6],          # female pair
        [1, 3],          # male pair
        [5, 9],          # male pair
        [7, 11],         # male pair
    ]
    added_ranks: dict[int, int] = {}
    for grp in mutual_groups:
        for a in grp:
            for b in grp:
                if a == b:
                    continue
                r = added_ranks.get(a, 0) + 1
                added_ranks[a] = r
                db.add(
                    RoommatePreference(
                        cycle_id=dorm_cycle.id,
                        requester_id=students[a].id,
                        target_id=students[b].id,
                        rank=r,
                    )
                )

    db.commit()

    # Run initial comparison runs so dashboard immediately shows real computed results!
    try:
        run_internship_matching(
            db, int_cycle.id, "hospital_residents", user_id=admin.id,
            notes="Lần chạy mẫu ban đầu: Hospital/Residents (T5) - ghép ổn định nhiều-một",
        )
        run_internship_matching(
            db, int_cycle.id, "hopcroft_karp", user_id=admin.id,
            notes="Lần chạy mẫu ban đầu: Hopcroft–Karp (T2) - tối đa hóa số lượng cặp ghép",
        )
        run_internship_matching(
            db, int_cycle.id, "hungarian", user_id=admin.id,
            notes="Lần chạy mẫu ban đầu: Hungarian (T3) - tối đa hóa tổng lợi ích",
        )
        run_dorm_matching(
            db, dorm_cycle.id, algorithm="dorm_grouping", group_policy="clique_mutual",
            user_id=admin.id, notes="Lần chạy mẫu ban đầu: Phân phòng theo clique tương hỗ",
        )
    except Exception:
        db.rollback()
