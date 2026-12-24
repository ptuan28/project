# Kết quả Benchmark thực tế (MatchHub)

Kết quả dưới đây được chạy trực tiếp bằng lệnh:
```bash
python3 backend/scripts/benchmark.py
```
Dữ liệu gốc được lưu tại [`docs/benchmark_results.json`](./benchmark_results.json).

## 1. Hospital/Residents (T5 / N1) – Quy mô 10.000 sinh viên × 1.000 vị trí
- **Tổng chỉ tiêu:** 10.000 (quota = 10/vị trí)
- **Số lời đề nghị:** 148.195
- **Thời gian chạy thuật toán:** **0.0412 s** (mục tiêu < 1 s → **ĐẠT**)
- **Thời gian kiểm chứng blocking pairs:** 0.0404 s
- **Số blocking pairs:** **0** (ổn định tuyệt đối)
- *(Ghi chú: bước sinh dữ liệu Mallows 10.000×1.000 mất ~86,9 s do lặp Python; riêng thuật toán chỉ mất 0.0412 s.)*

## 2. Hungarian Algorithm (T3 / N2)
- **Đối chiếu 200 ma trận ngẫu nhiên với `scipy.optimize.linear_sum_assignment`:**
  - Sai lệch cực đại (`max_diff`): **0.0** (**ĐẠT**)
  - Tổng thời gian 200 ma trận: 0.0088 s
- **Cài đặt thuần Python tự cài trên `2.000 × 2.000`:** **5.8609 s** (mục tiêu < 30 s → **ĐẠT**)
- **Đối chiếu SciPy C++ (`2.000 × 2.000`):** 0.0937 s, checksum trùng khớp tuyệt đối (`15741.0`, sai lệch **0.0**).

## 3. Irving Stable Roommates (T7) & Egalitarian Rotation Poset (T6 / N3)
- **Irving vs brute-force oracle (`n = 4, 6, 8`):** **90 / 90** trường hợp trùng khớp (**ĐẠT**)
- **Irving quy mô `n = 200`:** **0.0264 s**
- **T6 rotation poset min-cut vs exact backtracking (`n = 4, 5, 6, 7`):** **85 / 85** trường hợp trùng khớp (**ĐẠT**)

## 4. So sánh các chế độ (N4 – bài toán `40 × 40`, 18 phép quay)

| Chế độ | Số cặp | Tổng lợi ích | Số cặp chặn | Hạng TB SV | Hạng TB VT | Chi phí công bằng |
|---|---:|---:|---:|---:|---:|---:|
| Student-Optimal (GS) | 40 | 2648.0 | 0 | 3.050 | 12.750 | 632 |
| Position-Optimal (GS) | 40 | 2629.0 | 0 | 13.775 | 2.500 | 651 |
| **Egalitarian (Min-Cut)** | 40 | 2796.0 | **0** | 5.500 | 6.600 | **484** |
| Hopcroft–Karp | 40 | 2194.0 | 56 | 3.675 | 23.475 | 1086 |
| Hungarian (Max Utility) | 40 | **2831.0** | 7 | 5.475 | 5.750 | 449 |
