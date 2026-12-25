# MatchHub – Nền tảng Ghép cặp Thực tập & Phân phòng Ký túc xá Tối ưu

Dự án bài tập lớn học phần **Toán rời rạc – Đề tài 23 (Trường Đại học Việt Nhật – ĐHQGHN)**.

MatchHub là ứng dụng web full-stack hỗ trợ:
1. **Ghép cặp sinh viên – vị trí thực tập** (nhiều-một có chỉ tiêu quota, ràng buộc đa dạng ngành học bằng HiGHS MILP, so sánh tối đa số lượng / tối đa trọng số / ổn định, giải thích kết quả minh bạch F3).
2. **Phân phòng ký túc xá và ghép bạn cùng phòng** (phòng sức chứa 2, 4, 6; chính sách giới tính; nguyện vọng tương hỗ hai chiều A↔B; quy tắc clique cấu hình được; Irving Stable Roommates T7).

---

## 1. Cấu trúc thư mục

```text
.
├── docker-compose.yml          # Cấu hình chạy PostgreSQL + Backend + Frontend bằng Docker
├── .env.example                # Biến môi trường mẫu
├── README.md
├── docs/
│   ├── algorithms.md           # Mô tả toán học T1–T7, HiGHS MILP, Dorm Grouping
│   ├── api.md                  # Danh sách REST API
│   ├── benchmarks.md           # Kết quả đo hiệu năng thực tế
│   └── benchmark_results.json  # Dữ liệu JSON sinh trực tiếp từ scripts/benchmark.py
├── .github/workflows/ci.yml    # CI: mypy, pytest-cov (>=85%), hypothesis, Lean 4, build frontend
├── lean/                       # Chứng minh hình thức Lean 4 (M6, 0 sorry)
│   ├── lean-toolchain
│   ├── lakefile.toml
│   ├── MatchHub.lean
│   └── MatchHub/StableMatching.lean
├── backend/
│   ├── requirements.txt
│   ├── requirements-dev.txt    # hypothesis, mypy, pytest-cov, mutmut, matching
│   ├── pyproject.toml          # Cấu hình mutmut
│   ├── Dockerfile
│   ├── alembic.ini
│   ├── alembic/                # Migration Alembic
│   ├── sql/schema.sql          # DDL PostgreSQL đầy đủ 21 bảng cốt lõi
│   ├── scripts/benchmark.py    # Script benchmark N1–N4 (kèm đối chiếu thư viện matching)
│   ├── tests/
│   │   ├── test_algorithms.py  # Kiểm thử đúng đắn T1–T7, F6 (min blocking pairs), Dorm Grouping
│   │   ├── test_properties.py  # Property-based testing (Hypothesis) cho M2
│   │   └── test_api.py         # Integration test Auth, RBAC, luồng thực tập & KTX
│   └── app/
│       ├── main.py             # FastAPI entrypoint
│       ├── core/               # config, database, security (scrypt + HS256 JWT)
│       ├── models/models.py    # 21 bảng SQLAlchemy ORM
│       ├── schemas/schemas.py  # Pydantic v2 schemas
│       ├── algorithms/         # Module thuật toán độc lập (T1–T7, HiGHS, Dorm Grouping)
│       ├── services/           # matching_service.py, seed.py
│       └── api/                # REST API routers
└── frontend/
    ├── Dockerfile
    ├── package.json
    ├── vite.config.ts
    └── src/
        ├── App.tsx
        ├── context/AuthContext.tsx
        ├── services/api.ts
        ├── components/         # Layout, ProtectedRoute, UI
        └── pages/
            ├── LandingPage.tsx, LoginPage.tsx, RegisterPage.tsx
            ├── admin/          # 8 trang quản trị + biểu đồ Recharts + lab T1–T7
            ├── student/        # 6 trang sinh viên
            └── company/        # 5 trang doanh nghiệp
```

---

## 2. Tài khoản DEMO (tự động khởi tạo khi `AUTO_SEED=true`)

| Vai trò | Email | Mật khẩu |
|---|---|---|
| **Quản trị viên (Admin)** | `admin@matchhub.edu.vn` | `Admin@123` |
| **Sinh viên (Student)** | `student1@matchhub.edu.vn` | `Student@123` |
| **Doanh nghiệp (Company – VNG)** | `hr@vng.demo` | `Company@123` |

*(Ngoài ra có `student2@matchhub.edu.vn`, `student3@matchhub.edu.vn`, `hr@fpt.demo`, `hr@viettel.demo`, `hr@shopee.demo`.)*

---

## 3. Lưu ý về môi trường chạy (PostgreSQL & Docker)

- **Thiết kế chính thức:** PostgreSQL 16 + Alembic + Docker Compose (`docker-compose.yml` và `backend/sql/schema.sql`).
- **Chạy bằng Docker (khuyến nghị):** Đảm bảo ứng dụng **Docker Desktop** đang mở, sau đó dùng `docker compose up --build` để khởi chạy đầy đủ PostgreSQL 16, Backend và Frontend.
- **Chạy cục bộ không dùng Docker:** Backend mặc định fallback sang **SQLite** (`sqlite:///./matchhub.db`) với đầy đủ ràng buộc `PRAGMA foreign_keys=ON` để có thể chạy ngay lập tức mà không cần dịch vụ PostgreSQL ngoài. Nếu muốn kết nối PostgreSQL cục bộ, đặt biến môi trường `DATABASE_URL=postgresql+psycopg2://matchhub:matchhub_pass@localhost:5432/matchhub`.

---

## 4. Hướng dẫn cài đặt và chạy

### Cách 1: Chạy bằng Docker Compose (khuyến nghị)
1. Mở ứng dụng **Docker Desktop** và chờ trạng thái *Engine running*.
2. Tạo tệp `.env` từ mẫu (nếu chưa có) và khởi chạy:
```bash
cp .env.example .env
docker compose up --build
```
- Giao diện web: `http://localhost:5173`
- Swagger/OpenAPI docs: `http://localhost:8000/docs`
- Health check: `http://localhost:8000/api/health`
- Dừng dịch vụ: `docker compose down` *(hoặc `docker compose down -v` nếu muốn xóa dữ liệu PostgreSQL để seed lại từ đầu)*.

### Cách 2: Chạy cục bộ (không dùng Docker)

#### Backend (FastAPI)
```bash
# Kích hoạt venv (đã cài sẵn trong .venv)
source .venv/bin/activate
cd backend
uvicorn app.main:app --reload --port 8000
```
- Swagger/OpenAPI docs: `http://127.0.0.1:8000/docs`
- Health check: `http://127.0.0.1:8000/api/health`

#### Frontend (React + TypeScript + Vite)
```bash
cd frontend
npm install
npm run dev
```
- Truy cập giao diện tại: `http://localhost:5173`
- Build production: `npm run build`

---

## 5. Chạy kiểm thử, kiểm chứng hình thức và benchmark

```bash
# Cài công cụ phát triển & kiểm thử
pip install -r backend/requirements-dev.txt

# Chạy toàn bộ unit test, property-based test (Hypothesis), integration test & branch coverage >= 85%
cd backend && python3 -m pytest tests --cov=app/algorithms --cov-branch -v

# Kiểm tra kiểu tĩnh (mypy)
cd backend && python3 -m mypy app/algorithms

# Mutation testing trên gale_shapley.py
cd backend && python3 -m mutmut run && python3 -m mutmut results

# Kiểm chứng hình thức Lean 4 (M6, yêu cầu elan/lake)
cd lean && lake build

# Chạy benchmark hiệu năng thực tế (N1–N4, kèm đối chiếu thư viện matching)
python3 backend/scripts/benchmark.py
```

---

## 6. Quyết định nghiệp vụ & Giả định mặc định

1. **Phòng ký túc xá sức chứa 2, 4, 6.**
2. **Nguyện vọng bạn cùng phòng tương hỗ** được suy ra từ hai bản ghi đối ứng (`A → B` và `B → A`), không dùng cờ boolean độc lập.
3. **Quy tắc tương thích nhóm 4/6 người** có thể cấu hình (`clique_mutual` / `connected_mutual` / `majority_mutual`). Mặc định là `clique_mutual` (mọi cặp trong cùng phòng đều phải tương hỗ). Giới hạn: trong dữ liệu thực tế số clique kích thước 4 hoặc 6 thường ít, nên các sinh viên còn lại được ghép theo cặp tương hỗ rồi xếp theo giới tính và ưu tiên.
4. **Danh sách ưu tiên nghiêm ngặt (không đồng hạng).**
5. **Cột khóa ngoại trên `matching_runs`** được tách rõ thành `internship_cycle_id` và `dorm_cycle_id` (có `CHECK CONSTRAINT` bảo đảm chỉ đúng một cột khác `NULL`).
6. **Bảo toàn lịch sử:** mỗi lần chạy thuật toán tạo một bản ghi `matching_runs` mới; không ghi đè kết quả đã công bố.