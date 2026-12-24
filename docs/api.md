# MatchHub REST API Overview

Swagger/OpenAPI tương tác đầy đủ tại: `http://127.0.0.1:8000/docs`

| Nhóm endpoint | Mô tả | Phân quyền |
|---|---|---|
| `POST /api/auth/login` | Đăng nhập, trả JWT token | Công khai |
| `POST /api/auth/register` | Đăng ký tài khoản sinh viên | Công khai |
| `GET /api/auth/me` | Thông tin tài khoản hiện tại | Authenticated |
| `/api/users` | Quản lý tài khoản | Admin |
| `/api/departments` | Quản lý ngành học | GET: Công khai / Ghi: Admin |
| `/api/students` | Quản lý sinh viên | Authenticated (RBAC theo role) |
| `/api/companies` | Quản lý doanh nghiệp | GET: Công khai / Sửa: Admin, Company |
| `/api/internship-cycles` | Quản lý kỳ thực tập | GET: Công khai / Ghi: Admin |
| `/api/internship-positions` | Quản lý vị trí thực tập & quota | GET: Công khai / Ghi: Admin, Company |
| `/api/internship-positions/{id}/applicants` | Danh sách ứng viên nộp vào vị trí | Admin, Company |
| `/api/student-preferences` | Xem/lưu thứ tự nguyện vọng SV | Student (tự sửa), Admin |
| `/api/company-preferences` | Xem/lưu xếp hạng ứng viên DN | Company (vị trí của mình), Admin |
| `/api/diversity-quotas` | Cấu hình ràng buộc đa dạng ngành (F6) | Admin |
| `/api/algorithms` | Danh mục & metadata thuật toán T1–T7 | Công khai |
| `POST /api/matching/internship/run` | Chạy thuật toán ghép thực tập | Admin |
| `POST /api/matching/dorm/run` | Chạy thuật toán phân phòng KTX | Admin |
| `/api/matching-runs` | Lịch sử các lần chạy | Authenticated |
| `POST /api/matching-runs/{id}/publish` | Công bố kết quả | Admin |
| `GET /api/matching-runs/{id}/results` | Xem chi tiết kết quả (lọc theo quyền) | Authenticated |
| `GET /api/matching-runs/{id}/explain` | Giải thích minh bạch F3 cho SV | Student, Admin |
| `/api/blocking-pairs` | Xem cặp chặn của một lần chạy | Authenticated |
| `/api/algorithms/lab/t4-manipulation` | Demo phân tích thao túng T4 | Công khai |
| `/api/algorithms/lab/t5-rural-hospitals` | Kiểm chứng Rural Hospitals Theorem | Công khai |
| `/api/algorithms/lab/t6-rotations` | Demo rotations & egalitarian T6 | Công khai |
| `/api/algorithms/lab/t7-roommates-demo` | Demo Irving vs brute-force T7 | Công khai |
| `/api/dorm-cycles`, `/api/dorm-buildings`, `/api/rooms` | Quản lý kỳ, tòa nhà, phòng 2/4/6 | GET: Công khai / Ghi: Admin |
| `/api/dorm-applications` | Gửi/xem đơn đăng ký KTX | Student, Admin |
| `/api/roommate-preferences` | Nguyện vọng bạn cùng phòng (suy ra tương hỗ) | Student, Admin |
| `/api/room-assignments` | Kết quả phân phòng | Authenticated |
| `GET /api/statistics/overview` | Dữ liệu thống kê & biểu đồ dashboard | Authenticated |
