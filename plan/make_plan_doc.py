import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn

def create_matchhub_plan():
    doc = docx.Document()
    
    # Page setup - Margins
    sections = doc.sections
    for section in sections:
        section.top_margin = Inches(1.0)
        section.bottom_margin = Inches(1.0)
        section.left_margin = Inches(1.0)
        section.right_margin = Inches(1.0)

    # Styling helper
    styles = doc.styles
    normal_style = styles['Normal']
    normal_font = normal_style.font
    normal_font.name = 'Times New Roman'
    normal_font.size = Pt(13)
    normal_font.color.rgb = RGBColor(0x33, 0x33, 0x33)
    normal_style.paragraph_format.line_spacing = 1.15
    normal_style.paragraph_format.space_after = Pt(6)

    # Title
    p_title = doc.add_paragraph()
    p_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_title.paragraph_format.space_before = Pt(0)
    p_title.paragraph_format.space_after = Pt(2)
    run_sub = p_title.add_run("BỘ ĐỀ BÀI TẬP LỚN HỌC PHẦN TOÁN RỜI RẠC — TRƯỜNG ĐẠI HỌC VIỆT NHẬT (VJU)")
    run_sub.font.size = Pt(11)
    run_sub.font.bold = True
    run_sub.font.color.rgb = RGBColor(0x55, 0x55, 0x55)

    p_main = doc.add_paragraph()
    p_main.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_main.paragraph_format.space_after = Pt(12)
    run_title = p_main.add_run("KẾ HOẠCH TRIỂN KHAI CHI TIẾT ĐỀ TÀI 23\nMATCHHUB – GHÉP CẶP THỰC TẬP VÀ PHÂN PHÒNG KÝ TÚC XÁ")
    run_title.font.size = Pt(16)
    run_title.font.bold = True
    run_title.font.color.rgb = RGBColor(0x1B, 0x36, 0x5D) # Navy blue

    # Metadata Box / Summary Info
    p_meta = doc.add_paragraph()
    p_meta.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_meta.paragraph_format.space_after = Pt(18)
    run_meta = p_meta.add_run("Mức độ: ★★★☆ (Khó)  |  Quy mô nhóm: 3–4 sinh viên  |  Công nghệ: Python, FastAPI, React, PostgreSQL")
    run_meta.font.size = Pt(11)
    run_meta.font.italic = True
    run_meta.font.color.rgb = RGBColor(0x44, 0x44, 0x44)

    def add_heading_1(text):
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(16)
        p.paragraph_format.space_after = Pt(6)
        run = p.add_run(text)
        run.font.size = Pt(14)
        run.font.bold = True
        run.font.color.rgb = RGBColor(0x1B, 0x36, 0x5D)
        return p

    def add_heading_2(text):
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(10)
        p.paragraph_format.space_after = Pt(4)
        run = p.add_run(text)
        run.font.size = Pt(12.5)
        run.font.bold = True
        run.font.color.rgb = RGBColor(0x2C, 0x52, 0x82)
        return p

    # 1. TỔNG QUAN VÀ MỤC TIÊU ĐỀ TÀI
    add_heading_1("1. Tổng quan và Mục tiêu Đề tài")
    p = doc.add_paragraph(
        "Mỗi năm nhà trường phân sinh viên vào vị trí thực tập theo nguyện vọng của cả hai phía, phân phòng ký túc xá, "
        "và phân giảng viên hướng dẫn. Cách phân thủ công dễ gây bất công và tạo ra các cặp “cùng muốn đổi” (không ổn định). "
        "Đề tài xây dựng nền tảng ghép cặp hỗ trợ nhiều tiêu chí: số cặp tối đa, tổng mức hài lòng tối đa, và ghép cặp ổn định."
    )
    
    p = doc.add_paragraph("Mô hình toán học cốt lõi bao gồm:")
    bullet_points = [
        "Đồ thị phân đôi G = (S ∪ P, E), trong đó S là sinh viên, P là vị trí.",
        "Ghép cặp cực đại về số cạnh (Maximum Matching).",
        "Bài toán phân công (Assignment Problem): với ma trận lợi ích u_sp, tìm ghép cặp hoàn hảo cực đại tổng lợi ích.",
        "Ghép cặp ổn định (Stable Matching): mỗi bên có danh sách ưu tiên; ghép cặp µ không ổn định nếu tồn tại cặp (s, p) ∉ µ mà s thích p hơn µ(s) và p thích s hơn µ(p). Mở rộng sang vị trí có chỉ tiêu (bài toán tuyển sinh, many-to-one).",
        "Bài toán bạn cùng phòng ổn định (Stable Roommates): ghép cặp trên đồ thị không phân đôi, mỗi người xếp hạng mọi người khác; nghiệm ổn định có thể không tồn tại."
    ]
    for bp in bullet_points:
        p_bp = doc.add_paragraph(style='List Bullet')
        p_bp.paragraph_format.space_after = Pt(3)
        run = p_bp.add_run(bp)

    # 2. CÁC YÊU CẦU CHI TIẾT (CHỨC NĂNG & THUẬT TOÁN)
    add_heading_1("2. Các yêu cầu chi tiết của Đề tài")
    
    add_heading_2("2.1. Yêu cầu chức năng (Functional Requirements - F)")
    funcs = [
        ("F1. Cổng nhập nguyện vọng:", "Cổng trực tuyến cho sinh viên và doanh nghiệp; quản lý hạn chót; kiểm tra tính hợp lệ và toàn vẹn dữ liệu."),
        ("F2. Chạy đa chế độ ghép cặp:", "So sánh kết quả theo số cặp, tổng lợi ích, số cặp chặn (blocking pairs), thứ hạng nguyện vọng trung bình."),
        ("F3. Giải thích kết quả:", "Cơ chế minh bạch giải thích cho từng sinh viên vì sao không nhận được nguyện vọng cao hơn (chỉ ra vị trí đó đã nhận sinh viên được ưu tiên hơn)."),
        ("F4. Phân phòng ký túc xá:", "Hệ thống phân phòng với ràng buộc giới tính, sức chứa, nguyện vọng ở cùng bạn bè."),
        ("F5. Ghép bạn cùng phòng:", "Xử lý danh sách ưu tiên lẫn nhau; khi không tồn tại nghiệm ổn định, chỉ ra cấu trúc gây bất ổn và đề xuất ghép cặp có ít cặp chặn nhất."),
        ("F6. Ràng buộc đa dạng:", "Tỷ lệ tối thiểu theo ngành học tại mỗi doanh nghiệp; cảnh báo khi ràng buộc mâu thuẫn với tính ổn định và tìm ghép cặp thỏa ràng buộc có ít cặp chặn nhất bằng quy hoạch nguyên (HiGHS).")
    ]
    for title, desc in funcs:
        p = doc.add_paragraph()
        p.paragraph_format.space_after = Pt(4)
        r_title = p.add_run(title + " ")
        r_title.bold = True
        r_desc = p.add_run(desc)

    add_heading_2("2.2. Yêu cầu về thuật toán và chứng minh toán học (Theoretical Requirements - T)")
    theos = [
        ("T1. Gale–Shapley (Sinh viên đề nghị):", "Cài đặt thuật toán Gale–Shapley; chứng minh dừng sau không quá n² lời đề nghị, kết quả ổn định và là ghép cặp ổn định tốt nhất cho phía đề nghị."),
        ("T2. Hopcroft–Karp (O(|E|√|V|)):", "Cài đặt thuật toán tìm ghép cặp cực đại; chứng minh định lý Berge về đường tăng và định lý Hall."),
        ("T3. Thuật toán Hungary (O(n³)):", "Cài đặt bài toán phân công tối ưu; chứng minh tính tối ưu qua đối ngẫu (thế vị u_s + v_p ≥ c_sp)."),
        ("T4. Tính chiến lược (Strategy-proofness):", "Chứng minh Gale–Shapley không bị thao túng bởi phía đề nghị (khai báo thật là chiến lược trội), minh họa phía còn lại có thể thao túng."),
        ("T5. Định lý Bệnh viện nông thôn (Roth, 1986):", "Chứng minh mọi ghép cặp ổn định có cùng tập sinh viên được ghép và cùng số sinh viên tại mỗi vị trí; vị trí chưa đủ chỉ tiêu nhận cùng một tập sinh viên trong mọi ghép cặp ổn định."),
        ("T6. Phép quay (Rotations) & Công bằng (Egalitarian):", "Cài đặt thuật toán tìm các phép quay và liệt kê mọi ghép cặp ổn định (Gusfield & Irving, 1989); tìm ghép cặp ổn định công bằng (cực tiểu tổng thứ hạng) bằng bao đóng trọng số cực đại trên poset phép quay, quy về lát cắt cực tiểu (Irving, Leather & Gusfield, 1987) và chứng minh tính đúng."),
        ("T7. Thuật toán Irving (1985) cho Stable Roommates:", "Cài đặt thuật toán trong O(n²); chứng minh thuật toán tìm được nghiệm ổn định khi và chỉ khi nghiệm tồn tại.")
    ]
    for title, desc in theos:
        p = doc.add_paragraph()
        p.paragraph_format.space_after = Pt(4)
        r_title = p.add_run(title + " ")
        r_title.bold = True
        r_desc = p.add_run(desc)

    add_heading_2("2.3. Tiêu chí nghiệm thu dữ liệu (Acceptance Criteria - N)")
    accs = [
        ("N1. Dữ liệu tổng hợp quy mô lớn:", "10.000 sinh viên, 1.000 vị trí có chỉ tiêu, danh sách ưu tiên sinh theo mô hình Mallows (có tương quan); Gale–Shapley chạy dưới 1 giây; kiểm chứng kết quả không có cặp chặn."),
        ("N2. So sánh Thuật toán Hungary:", "Trùng khớp với scipy.optimize.linear_sum_assignment trên 200 ma trận ngẫu nhiên; ma trận 2000×2000 giải trong dưới 30 giây."),
        ("N3. Stable Roommates & Liệt kê:", "Khớp vét cạn với n ≤ 10; trên bài toán lớn khớp thư viện matching (Wilde, Knight & Gillard, 2020)."),
        ("N4. Báo cáo đánh giá đa chiều:", "So sánh các chế độ theo số cặp, tổng lợi ích, số cặp chặn, thứ hạng trung bình; nghiệm công bằng so với nghiệm tối ưu từng phía.")
    ]
    for title, desc in accs:
        p = doc.add_paragraph()
        p.paragraph_format.space_after = Pt(4)
        r_title = p.add_run(title + " ")
        r_title.bold = True
        r_desc = p.add_run(desc)

    # 3. KẾ HOẠCH PHÂN CÔNG CÔNG VIỆC THEO NHÓM
    add_heading_1("3. Kế hoạch phân công công việc (Nhóm 3–4 thành viên)")
    p = doc.add_paragraph("Để hoàn thành xuất sắc dự án, nhóm phân chia vai trò và trách nhiệm như sau:")
    
    roles = [
        ("Thành viên 1 (Lead & Algorithmic Engineer):", "Chịu trách nhiệm phát triển toàn bộ lõi thuật toán toán học (Gale-Shapley, Hopcroft-Karp, Hungary, Irving, Phép quay/Egalitarian), chuẩn hóa module `core/`, viết các test case kiểm chứng toán học (T1–T7) và tiêu chí N1–N3."),
        ("Thành viên 2 (Backend Developer & Database):", "Thiết kế cơ sở dữ liệu PostgreSQL (ERD), xây dựng hệ thống API FastAPI, tích hợp thư viện quy hoạch nguyên HiGHS (F6), xử lý logic phân phòng ký túc xá (F4) và bảo mật/xác thực dữ liệu."),
        ("Thành viên 3 (Frontend Developer):", "Xây dựng giao diện React (Cổng nhập nguyện vọng cho sinh viên/doanh nghiệp, Dashboard quản trị, giao diện trực quan hóa kết quả ghép cặp, trang giải thích chi tiết cho sinh viên - F1, F2, F3)."),
        ("Thành viên 4 (Tester, Data & Documentation Lead - Dành cho nhóm 4 người):", "Xây dựng script sinh dữ liệu kiểm thử theo mô hình Mallows, thực hiện kiểm thử tự động, đo đạc hiệu năng (Performance Benchmarking), đối chiếu kết quả với thư viện chuẩn (Scipy, Matching) và soạn thảo báo cáo đồ án, giải trình chứng minh toán học.")
    ]
    for title, desc in roles:
        p = doc.add_paragraph(style='List Bullet')
        p.paragraph_format.space_after = Pt(4)
        r_title = p.add_run(title + " ")
        r_title.bold = True
        r_desc = p.add_run(desc)

    # 4. LỘ TRÌNH THỰC HIỆN CHI TIẾT (8 TUẦN)
    add_heading_1("4. Lộ trình thực hiện chi tiết (8 Tuần)")
    
    weeks = [
        ("Tuần 1: Khởi tạo & Thiết kế kiến trúc", 
         "• Thống nhất công nghệ (Python, FastAPI, React, PostgreSQL).\n"
         "• Thiết kế cơ sở dữ liệu (ERD) cho Sinh viên, Doanh nghiệp, Vị trí, Nguyện vọng, Kết quả.\n"
         "• Thiết lập bộ khung thư mục dự án (backend, frontend, core algorithms).\n"
         "• Phân công chi tiết các task theo Git repository."),
        
        ("Tuần 2: Phát triển lõi thuật toán cơ bản (Gale-Shapley & Hungary)", 
         "• Hoàn thiện thuật toán Gale–Shapley (Nhiều-một và Một-một).\n"
         "• Cài đặt thuật toán Hopcroft–Karp và thuật toán Hungary (O(n³)).\n"
         "• Viết unit test cho các thuật toán cơ bản bằng pytest.\n"
         "• Chuẩn bị tài liệu giải thích thuật toán T1, T2, T3."),
        
        ("Tuần 3: Phát triển lõi thuật toán nâng cao (Irving & Rotations)", 
         "• Cài đặt thuật toán Irving cho Stable Roommates (T7).\n"
         "• Cài đặt thuật toán tìm Phép quay (Rotations) và tính nghiệm công bằng (Egalitarian) qua lát cắt cực tiểu (T6).\n"
         "• Kiểm chứng tính đúng đắn với các bộ test nhỏ và đối chiếu thư viện ngoài."),
        
        ("Tuần 4: Xây dựng Backend API & Cơ sở dữ liệu", 
         "• Xây dựng các API Endpoint trong FastAPI: Đăng ký nguyện vọng, Quản lý chỉ tiêu.\n"
         "• Viết API kích hoạt các chế độ ghép cặp (Gale-Shapley, Hungary, Stable Roommates).\n"
         "• Tích hợp thư viện HiGHS để giải quyết bài toán quy hoạch nguyên có ràng buộc đa dạng (F6).\n"
         "• Lưu trữ và truy vấn kết quả từ PostgreSQL."),
        
        ("Tuần 5: Phát triển Giao diện Frontend (React)", 
         "• Xây dựng màn hình đăng nhập, cổng nộp nguyện vọng cho sinh viên và doanh nghiệp (F1).\n"
         "• Xây dựng Dashboard quản trị viên để kích hoạt và so sánh các chế độ ghép cặp (F2).\n"
         "• Thiết kế giao diện trực quan hóa kết quả phân phòng KTX (F4) và trang giải thích kết quả cho sinh viên (F3)."),
        
        ("Tuần 6: Tích hợp, Ràng buộc phức tạp & Tối ưu", 
         "• Hoàn thiện các ràng buộc chuyên sâu (tỷ lệ ngành học, giới tính KTX, nguyện vọng ở cùng bạn).\n"
         "• Kết nối hoàn chỉnh giữa Frontend, Backend và Engine thuật toán.\n"
         "• Tối ưu hiệu năng các API và thuật toán xử lý dữ liệu lớn."),
        
        ("Tuần 7: Kiểm thử toàn diện & Nghiệm thu dữ liệu (N1–N4)", 
         "• Sinh dữ liệu giả lập theo mô hình Mallows với 10.000 sinh viên, 1.000 vị trí (N1).\n"
         "• Kiểm tra thời gian chạy, kiểm chứng không có cặp chặn, so sánh kết quả với Scipy/Matching library (N2, N3).\n"
         "• Viết báo cáo đánh giá đa chiều (N4). Bug fixing và tinh chỉnh giao diện."),
        
        ("Tuần 8: Hoàn thiện báo cáo, Chứng minh toán học & Bàn giao", 
         "• Hoàn thiện báo cáo đồ án chi tiết bao gồm phần chứng minh toán học (T1–T7).\n"
         "• Kiểm tra lại toàn bộ mã nguồn, Docker hóa (nếu cần) để dễ dàng demo.\n"
         "• Thuyết trình thử nghiệm, chuẩn bị slide và tài liệu hướng dẫn sử dụng.")
    ]

    for w_title, w_desc in weeks:
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(4)
        p.paragraph_format.space_after = Pt(4)
        r_w = p.add_run(w_title)
        r_w.bold = True
        r_w.font.color.rgb = RGBColor(0x2C, 0x52, 0x82)
        
        p_desc = doc.add_paragraph()
        p_desc.paragraph_format.left_indent = Inches(0.25)
        p_desc.paragraph_format.space_after = Pt(4)
        p_desc.add_run(w_desc)

    # 5. TIÊU CHÍ ĐÁNH GIÁ VÀ CAM KẾT CHẤT LƯỢNG
    add_heading_1("5. Tiêu chí đánh giá & Cam kết chất lượng")
    p = doc.add_paragraph(
        "Để đảm bảo đạt điểm số tối đa cho đồ án Toán rời rạc, nhóm cam kết tuân thủ các tiêu chuẩn sau:"
    )
    commitments = [
        "Tính đúng đắn toán học tuyệt đối: Mọi thuật toán đều có chứng minh lý thuyết đi kèm và unit test kiểm tra các trường hợp biên.",
        "Hiệu năng thực tế: Đáp ứng yêu cầu xử lý dữ liệu lớn (10.000 sinh viên) trong thời gian cho phép (dưới 1 giây cho Gale-Shapley, dưới 30 giây cho Hungary ma trận lớn).",
        "Giao diện thân thiện, trực quan: Ứng dụng Web hoạt động mượt mà, hỗ trợ giải thích rõ ràng kết quả cho người dùng.",
        "Tài liệu minh bạch: Báo cáo đồ án trình bày đầy đủ các phần mô hình toán học, mã giả, chứng minh lý thuyết và kết quả thực nghiệm."
    ]
    for com in commitments:
        p_c = doc.add_paragraph(style='List Bullet')
        p_c.paragraph_format.space_after = Pt(3)
        p_c.add_run(com)

    # Save document
    filename = "Ke_hoach_Thuc_hien_De_tai_23_MatchHub.docx"
    doc.save(filename)
    print(f"Document successfully created: {filename}")

if __name__ == "__main__":
    create_matchhub_plan()
