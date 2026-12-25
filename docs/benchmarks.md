# Kết quả Benchmark, Profiling & Mutation Testing (MatchHub)

Kết quả dưới đây được chạy trực tiếp bằng lệnh:
```bash
python3 backend/scripts/benchmark.py
```
Dữ liệu gốc được lưu tại [`docs/benchmark_results.json`](./benchmark_results.json).

## 1. Hospital/Residents (T5 / N1) – Quy mô 10.000 sinh viên × 1.000 vị trí
- **Tổng chỉ tiêu:** 10.000 (quota = 10/vị trí)
- **Số lời đề nghị:** 148.195
- **Thời gian sinh dữ liệu Mallows:** **1.03488 s** *(đã tối ưu từ 86.905 s — nhanh hơn **84×**)*
- **Thời gian chạy thuật toán:** **0.0384 s** (mục tiêu < 1 s → **ĐẠT**)
- **Thời gian kiểm chứng blocking pairs:** 0.0362 s
- **Số blocking pairs:** **0** (ổn định tuyệt đối)

## 2. Hungarian Algorithm (T3 / N2)
- **Đối chiếu 200 ma trận ngẫu nhiên với `scipy.optimize.linear_sum_assignment`:**
  - Sai lệch cực đại (`max_diff`): **0.0** (**ĐẠT**)
  - Tổng thời gian 200 ma trận: 0.0077 s
- **Cài đặt thuần Python tự cài trên `2.000 × 2.000`:** **5.9123 s** (mục tiêu < 30 s → **ĐẠT**)
- **Đối chiếu SciPy C++ (`2.000 × 2.000`):** 0.0956 s, checksum trùng khớp tuyệt đối (`15741.0`, sai lệch **0.0**).

## 3. Irving Stable Roommates (T7), Egalitarian Rotation Poset (T6) & `matching` (N3)
- **Irving vs brute-force oracle (`n = 4, 6, 8`):** **90 / 90** trường hợp trùng khớp (**ĐẠT**)
- **Irving quy mô `n = 200`:** **0.026 s**
- **T6 rotation poset min-cut vs exact backtracking (`n = 4, 5, 6, 7`):** **85 / 85** trường hợp trùng khớp (**ĐẠT**)
- **Đối chiếu thư viện `matching` (Wilde, Knight & Gillard, 2020):**
  - **T1 vs `StableMarriage`:** **30 / 30** (**ĐẠT**)
  - **T7 vs `StableRoommates`:** **30 / 30** (**ĐẠT**)

## 4. So sánh các chế độ (N4 – bài toán `40 × 40`, 18 phép quay)

| Chế độ | Số cặp | Tổng lợi ích | Số cặp chặn | Hạng TB SV | Hạng TB VT | Chi phí công bằng |
|---|---:|---:|---:|---:|---:|---:|
| Student-Optimal (GS) | 40 | 2648.0 | 0 | 3.050 | 12.750 | 632 |
| Position-Optimal (GS) | 40 | 2629.0 | 0 | 13.775 | 2.500 | 651 |
| **Egalitarian (Min-Cut)** | 40 | 2796.0 | **0** | 5.500 | 6.600 | **484** |
| Hopcroft–Karp | 40 | 2194.0 | 56 | 3.675 | 23.475 | 1086 |
| Hungarian (Max Utility) | 40 | **2831.0** | 7 | 5.475 | 5.750 | 449 |

## 5. Profiling & Tối ưu hiệu năng (R8)
- **Công cụ:** `cProfile` + `pstats`.
- **Điểm nóng xác định:** `generate_mallows_preferences()` trong `backend/app/algorithms/metrics.py` dùng vòng lặp tuyến tính `O(n)` để lấy mẫu từ mảng xác suất ở mỗi bước chèn.
- **Giải pháp tối ưu:** Tiền tính bảng xác suất tích lũy (CDF) và thay tìm kiếm tuyến tính bằng `bisect.bisect_left` (`O(log n)`), kèm local binding biến hàm nóng.
- **Số liệu trước / sau:**
  - `2.000 × 200` (profile chi tiết): **`0.721 s` → `0.131 s`** (**5.5× nhanh hơn**)
  - `10.000 × 1.000` (benchmark N1): **`86.905 s` → `1.035 s`** (**84× nhanh hơn**)

## 6. Mutation Testing (R3)
- **Công cụ:** `mutmut 3.10.0` (cấu hình trong `backend/pyproject.toml`).
- **Mô-đun kiểm tra:** `backend/app/algorithms/gale_shapley.py` (kiểm thử bằng `tests/test_algorithms.py` + `tests/test_properties.py`).
- **Kết quả:** **72 đột biến** — **42 bị phát hiện (killed)**, **1 timeout**, **29 sống sót (survived)** (tỷ lệ phát hiện kể cả timeout: **43 / 72 = 59.7%**).
- **Nhận xét:** Các đột biến sống sót chủ yếu nằm ở chuỗi/metadata trong từ điển `stats` (ví dụ `"time_complexity"`, `"proposer_optimal": True`), không phải ở logic ghép cặp lõi.
