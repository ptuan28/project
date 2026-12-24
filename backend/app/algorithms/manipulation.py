"""T4: Strategy-proofness and Manipulation Analysis for Gale–Shapley.

Demonstrates:
1. Proposer-side (students) is strategy-proof under strict preferences in 1-to-1 Gale–Shapley.
2. Receiver-side (positions/companies) CAN profitably misreport their preference list.
"""

from __future__ import annotations

from typing import Any

from app.algorithms.gale_shapley import gale_shapley_one_to_one


def analyze_manipulation() -> dict[str, Any]:
    """Run concrete demonstration instances for T4."""
    # Classic 3x3 instance where receiver P1 can manipulate to get a better partner
    # True preferences:
    student_prefs = {
        1: [1, 2, 3],
        2: [2, 1, 3],
        3: [1, 2, 3],
    }
    true_pos_prefs = {
        1: [2, 3, 1],
        2: [1, 2, 3],
        3: [1, 2, 3],
    }
    honest_matching, _ = gale_shapley_one_to_one(student_prefs, true_pos_prefs)
    honest_inv = {p: s for s, p in honest_matching.items()}

    # Position 1 lies by truncating/demoting student 3 below student 2? Actually let's check
    # classic receiver manipulation:
    # S1: [P1, P2], S2: [P2, P1]
    # P1: [S2, S1], P2: [S1, S2]
    # Under honest student-proposing GS: S1->P1, S2->P2 (each gets 2nd choice for positions!)
    # If P1 truncates S1 (reports [S2] only): S1 proposes P1 (rejected!) -> P2 (accepted!).
    # S2 proposes P2 (rejected, since P2 prefers S1!) -> P1 (accepted!).
    # Result: P1 gets S2 (its #1 choice!), P2 gets S1 (its #1 choice!).
    s_prefs = {1: [1, 2], 2: [2, 1]}
    p_true = {1: [2, 1], 2: [1, 2]}
    p_manip = {1: [2], 2: [1, 2]}

    honest_m, _ = gale_shapley_one_to_one(s_prefs, p_true)
    manip_m, _ = gale_shapley_one_to_one(s_prefs, p_manip)

    honest_p_inv = {p: s for s, p in honest_m.items()}
    manip_p_inv = {p: s for s, p in manip_m.items()}

    # Verify student 1 cannot gain by lying in the same 2x2 instance
    s_lie_1 = {1: [2, 1], 2: [2, 1]}
    s_lie_m, _ = gale_shapley_one_to_one(s_lie_1, p_true)

    return {
        "theorem": (
            "Định lý Dubins–Freedman (1981) & Roth (1982): Trong Gale–Shapley với danh sách ưu tiên nghiêm ngặt "
            "và một phía đề nghị, khai báo trung thực là chiến lược trội yếu đối với phía đề nghị (strategy-proof). "
            "Ngược lại, KHÔNG tồn tại cơ chế ghép cặp ổn định nào strategy-proof cho cả hai phía."
        ),
        "assumptions": [
            "Ưu tiên nghiêm ngặt (không đồng hạng).",
            "Bài toán một-một (hoặc many-to-one cho phía sinh viên đề nghị).",
            "Không có ràng buộc phụ phá vỡ cấu trúc lưới ghép cặp ổn định.",
        ],
        "receiver_manipulation_example": {
            "description": "P1 thao túng bằng cách rút gọn danh sách từ [S2, S1] thành [S2] để ép S1 sang P2 và nhận được S2 (hạng 1).",
            "student_prefs": s_prefs,
            "true_position_prefs": p_true,
            "manipulated_position_prefs": p_manip,
            "honest_matching_s_to_p": honest_m,
            "honest_position_partner": honest_p_inv,
            "honest_p1_rank_got": p_true[1].index(honest_p_inv[1]) + 1,
            "manipulated_matching_s_to_p": manip_m,
            "manipulated_position_partner": manip_p_inv,
            "manipulated_p1_rank_got": p_true[1].index(manip_p_inv[1]) + 1,
            "p1_improved": p_true[1].index(manip_p_inv[1]) < p_true[1].index(honest_p_inv[1]),
        },
        "proposer_lie_check": {
            "description": "S1 thử khai gian [P2, P1] thay vì [P1, P2]. Kết quả S1 bị đẩy xuống P2 (hạng 2 thay vì hạng 1).",
            "honest_s1_pos": honest_m[1],
            "lied_s1_pos": s_lie_m[1],
            "s1_improved": False,
        },
    }
