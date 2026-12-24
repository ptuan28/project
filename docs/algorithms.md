# Tài liệu thuật toán MatchHub (T1–T7 & HiGHS MILP)

Tất cả thuật toán được cài đặt độc lập trong `backend/app/algorithms/`, tách biệt hoàn toàn khỏi lớp API.

## T1. Gale–Shapley Stable Matching (1–1)
- **File:** `backend/app/algorithms/gale_shapley.py`
- **Đầu vào:** `student_prefs: dict[int, list[int]]`, `position_prefs: dict[int, list[int]]`.
- **Đầu ra:** `matching: dict[int, int]` (1–1), thống kê số lời đề nghị (`proposals`).
- **Độ phức tạp:** Thời gian `O(n²)`, bộ nhớ `O(n²)`.
- **Tính chất:** Dừng sau tối đa `n²` lời đề nghị; không có blocking pair; là nghiệm ổn định **tốt nhất cho phía đề nghị** (proposer-optimal).
- **Giới hạn:** Áp dụng trực tiếp cho ghép 1–1; không tối đa hóa tổng trọng số hay số lượng cặp ghép.

## T2. Hopcroft–Karp Maximum Cardinality Bipartite Matching
- **File:** `backend/app/algorithms/hopcroft_karp.py`
- **Đầu vào:** Đồ thị hai phía `G = (L ∪ R, E)` (mở rộng nhiều-một bằng cách nhân bản `q_p` slot cho mỗi vị trí).
- **Đầu ra:** `matching` có kích thước cực đại.
- **Độ phức tạp:** Thời gian `O(E √V)`, bộ nhớ `O(V + E)`.
- **Cơ sở:** Định lý Berge về đường tăng và Định lý Hall.
- **Giới hạn:** Không xét thứ tự ưu tiên nên có thể tồn tại nhiều blocking pairs.

## T3. Hungarian Algorithm (Kuhn–Munkres)
- **File:** `backend/app/algorithms/hungarian.py`
- **Mô tả:** Cài đặt biến thể thế vị đối ngẫu `u_i + v_j <= c_ij` tìm đường tăng ngắn nhất từ đầu (không gọi `scipy` làm solver chính; chỉ dùng `scipy.optimize.linear_sum_assignment` để đối chiếu trong test và benchmark).
- **Độ phức tạp:** Thời gian `O(n³)`, bộ nhớ `O(n²)`.
- **Xử lý không cân bằng:** Chuyển vị ma trận khi `m > k` và đảm bảo ghép đủ `min(m, k)` cặp.
- **Giới hạn:** Tối đa tổng lợi ích nhưng không đảm bảo tính ổn định.

## T4. Strategy-proofness & Manipulation
- **File:** `backend/app/algorithms/manipulation.py`
- **Định lý:** Dubins–Freedman (1981) & Roth (1982) – phía đề nghị khai báo thật là chiến lược trội yếu trong Gale–Shapley với ưu tiên nghiêm ngặt.
- **Minh họa:** Cung cấp phản ví dụ 2×2 cụ thể nơi phía nhận (`P1`) rút gọn danh sách từ `[S2, S1]` thành `[S2]` và cải thiện kết quả từ hạng 2 lên hạng 1, đồng thời kiểm chứng `S1` khai gian không thu lợi.

## T5. Hospital/Residents Problem (Many-to-One)
- **File:** `backend/app/algorithms/hospital_residents.py`
- **Mô tả:** Mở rộng Gale–Shapley phía sinh viên đề nghị với `max-heap` cho mỗi vị trí để loại ứng viên xếp thấp nhất trong `O(log q_p)`.
- **Độ phức tạp:** Thời gian `O(E log q_max)`.
- **Kiểm chứng Định lý Bệnh viện Nông thôn (Rural Hospitals Theorem):** Hàm `verify_rural_hospitals_theorem()` đối chiếu nghiệm student-optimal và position-optimal trên tập sinh viên được ghép, số suất mỗi vị trí và tập sinh viên của vị trí chưa đủ chỉ tiêu.
- **Giải thích F3:** Hàm `explain_internship_matching()` truy vết lý do thực tế cho từng nguyện vọng cao hơn mà sinh viên không nhận được.

## T6. Rotations & Egalitarian Stable Matching
- **File:** `backend/app/algorithms/rotations.py`
- **Mô tả:** Với bài toán 1–1 cỡ nhỏ (`n <= 10`), liệt kê đầy đủ toàn bộ các ghép cặp ổn định bằng quay lui có cắt tỉa và chọn nghiệm có tổng thứ hạng hai phía nhỏ nhất (egalitarian). Đồng thời trích xuất cặp luân chuyển giữa student-optimal và position-optimal.
- **Giới hạn:** Đã ghi rõ trong code và API rằng bản đầy đủ quy về min-cut trên rotation poset (Gusfield & Irving, 1989) cần mở rộng thêm cho `n > 10`.

## T7. Irving Stable Roommates (Non-bipartite)
- **File:** `backend/app/algorithms/stable_roommates.py`
- **Mô tả:** Cài đặt đầy đủ Pha 1 (đề nghị & rút gọn bảng) và Pha 2 (khử chu trình rotation all-or-nothing).
- **Độ phức tạp:** Thời gian `O(n²)`, bộ nhớ `O(n²)`.
- **Đối chiếu & Fallback:** Có `brute_force_stable_roommates()` làm oracle cho `n <= 10` chẵn, và `min_blocking_pairs_roommates()` (local search 2-opt) để giảm số cặp chặn khi vô nghiệm.

## Lớp phân nhóm phòng 2/4/6 (Dorm Grouping)
- **File:** `backend/app/algorithms/dorm_grouping.py`
- Tách biệt rõ khỏi T7 (vì T7 chỉ ghép cặp 2 người).
- Hỗ trợ 3 chính sách cấu hình: `clique_mutual` (mặc định), `connected_mutual`, `majority_mutual`.

## F6. Đa dạng ngành học bằng HiGHS MILP
- **File:** `backend/app/algorithms/diversity_milp.py`
- Sử dụng `scipy.optimize.milp` (tích hợp solver **HiGHS**).
- Ràng buộc `min_count` và `min_ratio` theo cặp `(company_id, department_id)`.
- Khi vô nghiệm, chẩn đoán và trả về danh sách xung đột cụ thể.
