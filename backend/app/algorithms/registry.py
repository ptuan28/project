"""Catalog metadata for algorithms T1–T7 and HiGHS optimization."""

from __future__ import annotations

ALGORITHMS_CATALOG = [
    {
        "code": "T1",
        "key": "gale_shapley",
        "name": "Gale–Shapley Stable Matching (1–1)",
        "objective": "Ghép cặp ổn định, tối ưu cho phía đề nghị (sinh viên)",
        "time_complexity": "O(n²)",
        "space_complexity": "O(n²)",
        "guarantees": [
            "Dừng sau tối đa n² lời đề nghị",
            "Không tồn tại blocking pair (ổn định)",
            "Proposer-optimal (tốt nhất cho sinh viên trong mọi nghiệm ổn định)",
        ],
        "limitations": [
            "Không đảm bảo tối đa hóa tổng trọng số hay số lượng cặp ghép",
            "Mô hình gốc áp dụng cho ghép 1–1; cần mở rộng HR cho quota > 1",
        ],
    },
    {
        "code": "T2",
        "key": "hopcroft_karp",
        "name": "Hopcroft–Karp Maximum Cardinality Matching",
        "objective": "Tối đa hóa số lượng cặp ghép trên đồ thị hai phía",
        "time_complexity": "O(E √V)",
        "space_complexity": "O(V + E)",
        "guarantees": [
            "Đạt số lượng sinh viên được ghép lớn nhất có thể (Berge & Hall)",
            "Mở rộng nhiều-một bằng cách nhân bản slot theo chỉ tiêu",
        ],
        "limitations": [
            "Không xét thứ hạng ưu tiên nên có thể phát sinh nhiều blocking pairs",
        ],
    },
    {
        "code": "T3",
        "key": "hungarian",
        "name": "Hungarian Algorithm (Kuhn–Munkres)",
        "objective": "Tối đa hóa tổng lợi ích/trọng số phân công",
        "time_complexity": "O(n³)",
        "space_complexity": "O(n²)",
        "guarantees": [
            "Tối ưu toàn cục tổng trọng số (chứng minh qua đối ngẫu u_i + v_j <= c_ij)",
            "Xử lý ma trận không cân bằng bằng padding nút giả",
        ],
        "limitations": [
            "Không đảm bảo tính ổn định (có thể tồn tại blocking pair)",
        ],
    },
    {
        "code": "T4",
        "key": "manipulation",
        "name": "Strategy-proofness & Manipulation Analysis",
        "objective": "Phân tích khả năng thao túng danh sách ưu tiên",
        "time_complexity": "O(n²)",
        "space_complexity": "O(n²)",
        "guarantees": [
            "Khai báo thật là chiến lược trội cho phía đề nghị (Dubins–Freedman / Roth)",
        ],
        "limitations": [
            "Phía nhận (doanh nghiệp) vẫn có thể thao túng để cải thiện kết quả",
        ],
    },
    {
        "code": "T5",
        "key": "hospital_residents",
        "name": "Hospital/Residents Problem (Many-to-One)",
        "objective": "Ghép ổn định nhiều-một với chỉ tiêu (quota)",
        "time_complexity": "O(E log q_max)",
        "space_complexity": "O(V + E)",
        "guarantees": [
            "Không vượt quá chỉ tiêu vị trí",
            "Không có blocking pair",
            "Thỏa định lý Bệnh viện nông thôn (Rural Hospitals Theorem)",
        ],
        "limitations": [
            "Không tự hỗ trợ ràng buộc đa dạng ngành học tối thiểu",
        ],
    },
    {
        "code": "T6",
        "key": "rotations",
        "name": "Rotations & Egalitarian Stable Matching",
        "objective": "Phân tích lưới nghiệm ổn định và chọn nghiệm công bằng nhất",
        "time_complexity": "Exact backtracking (n <= 10)",
        "space_complexity": "O(n!)",
        "guarantees": [
            "Liệt kê đầy đủ và tìm nghiệm tối thiểu tổng thứ hạng cho n <= 10",
            "Trích xuất chu trình luân chuyển giữa student-optimal và position-optimal",
        ],
        "limitations": [
            "Bản hiện tại dùng quay lui có cắt tỉa cho n <= 10; bản đầy đủ Gusfield–Irving poset min-cut sẽ cần mở rộng thêm cho n lớn",
        ],
    },
    {
        "code": "T7",
        "key": "irving_roommates",
        "name": "Irving Stable Roommates (Non-bipartite)",
        "objective": "Ghép cặp bạn cùng phòng ổn định trên đồ thị không hai phía",
        "time_complexity": "O(n²)",
        "space_complexity": "O(n²)",
        "guarantees": [
            "Tìm được nghiệm ổn định khi và chỉ khi tồn tại",
            "Phát hiện chính xác trường hợp vô nghiệm ở Pha 1/Pha 2",
            "Hỗ trợ fallback tìm phương án giảm blocking pairs",
        ],
        "limitations": [
            "Chỉ áp dụng trực tiếp cho ghép cặp 2 người; phòng 4/6 cần lớp phân nhóm riêng",
        ],
    },
    {
        "code": "F6",
        "key": "diversity_milp",
        "name": "HiGHS MILP (Diversity-Constrained Matching)",
        "objective": "Tối đa hóa tổng lợi ích có ràng buộc tỷ lệ/số lượng tối thiểu theo ngành",
        "time_complexity": "NP-hard (giải bằng HiGHS branch-and-bound)",
        "space_complexity": "O(|E| + |C|)",
        "guarantees": [
            "Đảm bảo thỏa mãn đồng thời quota và ràng buộc đa dạng ngành",
            "Phát hiện và báo cáo xung đột khi vô nghiệm",
        ],
        "limitations": [
            "Có thể đánh đổi tính ổn định khi ràng buộc đa dạng xung đột với ưu tiên",
        ],
    },
]
