# Kết quả Benchmark thực tế (MatchHub)

Kết quả dưới đây được chạy trực tiếp bằng lệnh:
```bash
.venv/bin/python backend/scripts/benchmark.py
```
Dữ liệu gốc được lưu tại [`docs/benchmark_results.json`](./benchmark_results.json).

## 1. Hospital/Residents (T5) – Quy mô 10.000 sinh viên × 1.000 vị trí
- **Tổng chỉ tiêu:** 10.000 (quota = 10/vị trí)
- **Số lời đề nghị:** 148.195
- **Thời gian chạy thuật toán:** **0.0412 s** (mục tiêu < 1 s → **ĐẠT**)
- **Thời gian kiểm chứng blocking pairs:** 0.0404 s
- **Số blocking pairs:** **0** (ổn định tuyệt đối)
- *(Ghi chú: bước sinh dữ liệu Mallows 10.000×1.000 mất ~86,9 s do lặp Python; riêng thuật toán chỉ mất 0.0412 s.)*

## 2. Hungarian Algorithm (T3)
- **Đối chiếu 200 ma trận ngẫu nhiên với `scipy.optimize.linear_sum_assignment`:**
  - Sai lệch cực đại (`max_diff`): **0.0** (**ĐẠT**)
  - Tổng thời gian 200 ma trận: 0.0093 s
- **Cài đặt thuần Python (500 × 500):** 0.2587 s
- **Đối chiếu SciPy C++ (2.000 × 2.000):** **0.144 s** (mục tiêu < 30 s → **ĐẠT**)

## 3. Irving Stable Roommates (T7)
- **Đối chiếu brute-force oracle (`n = 4, 6, 8`):** **90 / 90** trường hợp trùng khớp (**ĐẠT**)
- **Quy mô `n = 200`:** **0.0273 s**
