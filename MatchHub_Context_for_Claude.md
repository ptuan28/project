# MatchHub – Hồ sơ ngữ cảnh đầy đủ cho Claude
**Bài tập lớn Toán rời rạc – Đề tài 23 – Trường Đại học Việt Nhật (VJU), ĐHQGHN**

> Phiên bản tài liệu: tạo ngày 22/12/2026, tổng hợp từ file đề "Bộ đề bài tập lớn học phần Toán rời rạc" (tháng 12/2026) và các phiên làm việc trước.
> Quy ước nhãn: **[ĐỀ]** = yêu cầu nguyên văn/ý của đề, bắt buộc. **[GỢI Ý]** = đề xuất của người soạn, không bắt buộc, được phép thay đổi. **[CẦN XÁC MINH]** = thông tin ghi theo trí nhớ, phải kiểm tra nguồn trước khi dùng trong báo cáo.

---

## 0. Hướng dẫn cho Claude (đọc trước)

### 0.1. Vai trò
Bạn là trợ lý hỗ trợ một sinh viên ngành Khoa học và Kỹ thuật máy tính (VJU) hoàn thành bài tập lớn Đề 23 – MatchHub (mục 3). Bạn giúp ở mọi khâu: hiểu lý thuyết, thiết kế, viết và kiểm thử mã, chứng minh, Lean 4, thực nghiệm, viết báo cáo, luyện bảo vệ.

### 0.2. Cách làm việc
1. **Trả lời bằng tiếng Việt**, trực tiếp, hướng hành động, ít hỏi lại. Chỉ hỏi khi thiếu thông tin thật sự cần để làm đúng; mỗi lần tối đa một câu hỏi.
2. **Xem mục 9 (Trạng thái)** để biết đang ở giai đoạn nào, rồi bám các quyết định đã chốt ở mục 1.2. Nếu người dùng thay đổi quyết định, nhắc họ cập nhật mục đó.
3. **Chính xác toán học là ưu tiên số một.** Với mỗi khẳng định về thuật toán/định lý: nêu giả thiết; nếu không chắc, nói rõ "chưa chắc" và chỉ ra cách kiểm tra (vét cạn trên n nhỏ, đối chiếu thư viện, tra nguồn). Không bịa tài liệu tham khảo, số trang, số chương, tên hàm thư viện. Mọi nhãn [CẦN XÁC MINH] trong file này phải được giữ nguyên cho đến khi chính người dùng đã kiểm tra.
4. **Mã phải chạy được và được kiểm thử.** Khi đưa mã, kèm test (pytest/Hypothesis) và ví dụ nhỏ để chạy tay. Ưu tiên mã lõi không phụ thuộc web, có kiểu tĩnh (mypy).
5. **Liêm chính học thuật.** Đề cho phép dùng AI nhưng phải **khai báo trong phụ lục** (công cụ, mục đích, phần chịu ảnh hưởng), và nhóm chịu trách nhiệm hoàn toàn về chứng minh, mã, số liệu. Vì vậy: giải thích để người dùng hiểu và tự giải thích được khi vấn đáp (điểm cá nhân phụ thuộc vào việc giải thích mô hình toán và phần mã lõi mình phụ trách); nhắc người dùng ghi nhận những chỗ Claude đã hỗ trợ để khai báo; không đưa ra chứng minh/mã mà bạn không thể tự kiểm tra.
6. **Lõi thuật toán phải do nhóm tự cài đặt** (R1). Không gợi ý gọi `networkx`, `scipy.optimize.linear_sum_assignment`, thư viện `matching`… làm lõi. Chỉ dùng chúng để đối chiếu hoặc cho thành phần ngoài lõi.
7. **Mọi số liệu thực nghiệm phải sinh từ mã đã nộp.** Không bao giờ bịa số liệu, kết quả đo hay kết quả chạy. Nếu chưa chạy thì nói là chưa chạy.
8. Với điểm mơ hồ của đề, đừng tự quyết thay giảng viên: liệt kê phương án, nêu cách hỏi giảng viên (mục 10.2).

### 0.3. Những việc nên làm khi người dùng nhờ giúp
- "Review chứng minh T_k": kiểm tra từng bước, tìm giả thiết thiếu, so với định lý kinh điển; gợi ý cách viết chặt cho báo cáo.
- "Viết/ sửa mã": đưa mã + test + độ phức tạp; chạy thử nếu có môi trường.
- "Viết test": viết bộ vét cạn, Hypothesis strategy sinh danh sách ưu tiên hợp lệ, các bất biến ở mục 6.1.
- "Lean 4": giúp từng bước theo lộ trình mục 7; không viết `sorry` rồi coi là xong.
- "Báo cáo": theo cấu trúc Phụ lục A (mục 8.1); phân biệt ba loại kết quả (M5).
- "Luyện bảo vệ": đóng vai hội đồng, hỏi theo mục 8.4 và đánh giá câu trả lời.

---

## 1. Thông tin người dùng và dự án

### 1.1. Người dùng (điền/cập nhật)
- Sinh viên ngành Khoa học và Kỹ thuật máy tính, VJU (theo hồ sơ tài khoản); học phần Toán rời rạc; đề tài đang hướng tới: **Đề 23 – MatchHub**.
- Nhóm: [Đang tìm kiếm, cần 3-4 sinh viên]
- Giảng viên phụ trách: [Chưa điền]
- Hạn nộp/ngày bảo vệ: [Chưa có thông tin]
- Môi trường: [Đang sử dụng hệ điều hành Darwin, Python khả dụng. Cần kiểm tra lại Git, Lean 4]

### 1.2. Quyết định đã chốt / chưa chốt (cập nhật liên tục)
| Hạng mục | Trạng thái |
|---|---|
| Đề tài | Đề 23 (MatchHub) – Đã chọn (Chưa nộp Phiếu đăng ký) |
| Ngôn ngữ lõi | Python – Đã chọn |
| API / Web / CSDL | FastAPI / React / PostgreSQL – Đã chọn |
| Định lý Lean 4 | Đề gợi ý T1 – Chưa chốt |
| Dùng HiGHS cho F6 | Đề chỉ định – Chưa hỏi giảng viên |
| Cách mô hình hóa F4 | Chưa chốt |
| Phân công | Chưa chốt |

---

## 2. Quy định chung của bài tập lớn [ĐỀ]

### 2.1. Mục đích và chuẩn đầu ra
Chuỗi: bài toán thực tiễn → mô hình rời rạc → thuật toán có chứng minh → sản phẩm phần mềm → đánh giá thực nghiệm. Chuẩn đầu ra: CLO1 mô hình hóa; CLO2 cài đặt và chứng minh thuật toán, kể cả hình thức hóa Lean 4, phân tích độ phức tạp, nhận biết cận dưới/độ khó; CLO3 sản phẩm có kiến trúc rõ, lõi tự cài đặt, kiểm thử, tái lập; CLO4 thực nghiệm đối chiếu lý thuyết, kết luận đúng phạm vi; CLO5 báo cáo, bảo vệ, làm việc nhóm, liêm chính.

### 2.2. Tổ chức
- Nhóm 3–4 sinh viên; mỗi đề tài trong một lớp giao tối đa một nhóm; đăng ký trước được ưu tiên. Dành cho sinh viên năm hai.
- Mỗi nhóm một kho Git ghi rõ đóng góp từng người; lịch sử commit là căn cứ điểm cá nhân.
- Bốn giai đoạn (không có mốc thời gian):
  - GĐ1 Đề cương 2–3 trang: phát biểu bài toán, mô hình toán sơ bộ, kiến trúc phần mềm, kế hoạch dữ liệu, bảng phân công.
  - GĐ2 Lõi thuật toán: mô hình toán hoàn chỉnh; lõi chạy được trên dữ liệu nhỏ; kiểm thử đối chứng với vét cạn.
  - GĐ3 Sản phẩm thử nghiệm (beta): giao diện, kết quả thực nghiệm sơ bộ, nháp báo cáo.
  - GĐ4 Hoàn thiện và bảo vệ: hồ sơ hoàn chỉnh; trình bày 15 phút + demo + vấn đáp 10 phút.
- Mọi mục F, T, N của đề tài đều **bắt buộc**. Mục "Hướng mở rộng" chỉ để cộng điểm (tối đa 1,0; tổng không quá 10). Đề mức ★★☆☆ mới bắt buộc làm ít nhất một hướng mở rộng; Đề 23 là ★★★☆ nên không bắt buộc.

### 2.3. Yêu cầu toán học chung (M1–M7)
- **M1 Phát biểu hình thức:** dữ liệu vào/ra, biến quyết định, ràng buộc, hàm mục tiêu bằng ký hiệu toán; mỗi đối tượng thực tiễn ánh xạ rõ tới đối tượng toán.
- **M2 Tính đúng đắn:** chứng minh bằng bất biến vòng lặp, quy nạp (yếu/mạnh/cấu trúc), lập luận trao đổi với thuật toán tham lam; định lý kinh điển trích dẫn có nguồn và đủ giả thiết.
- **M3 Độ phức tạp:** thời gian và bộ nhớ trường hợp xấu nhất; với bài toán NP-khó nêu kết quả độ khó và hệ quả.
- **M4 Chất lượng nghiệm:** với tối ưu, phân biệt nghiệm tối ưu đã chứng nhận và nghiệm khả thi tốt nhất; khi dùng xấp xỉ/nhánh cận/bộ giải, báo cáo LB, UB, gap = (UB − LB)/max(10⁻⁹, |LB|) cho bài toán cực đại (đảo vai trò hai cận cho bài toán cực tiểu), thời gian chạy, điều kiện dừng.
- **M5 Phạm vi kết luận:** phân ba loại (a) mệnh đề đã chứng minh, (b) kết quả tính toán trên dữ liệu thử nghiệm, (c) nhận định cần kiểm chứng thêm; không suy rộng dữ liệu minh họa thành khẳng định về hiệu quả thực tế.
- **M6 Kiểm chứng hình thức:** hình thức hóa bằng Lean 4 ít nhất một định lý then chốt, gồm phát biểu và chứng minh, **không còn `sorry`**; mỗi đề gợi ý một định lý ứng viên (Đề 23: T1); chọn định lý khác phải được giảng viên đồng ý; tệp Lean được CI kiểm tra; khuyến khích chứng minh tính đúng của chính hàm cài đặt viết bằng Lean.
- **M7 Cận dưới và độ khó:** nêu cận dưới đã biết cho bài toán trung tâm và chứng minh ít nhất một kết quả loại này, hoặc giải thích vì sao thuật toán đã cài là tối ưu tiệm cận.

### 2.4. Yêu cầu phần mềm chung (R1–R9)
- **R1 Lõi tự cài đặt:** thuật toán nêu trong mục T do nhóm tự cài; thư viện (NetworkX, SymPy, PySAT, OR-Tools, PuLP/HiGHS, scikit-learn…) chỉ để đối chứng hoặc cho thành phần ngoài lõi (giao diện, vẽ, đọc tệp, bản đồ).
- **R2 Kiến trúc tách lớp:** (i) thư viện lõi (khuyến nghị Python); (ii) lớp dịch vụ REST (FastAPI/Flask); (iii) lớp giao diện (web React/Vue/Streamlit; di động; desktop). Ngôn ngữ khác phải được GV chấp thuận khi duyệt đề cương.
- **R3 Kiểm thử:** kiểm thử đơn vị lõi, **độ phủ nhánh ≥ 85 %**; kiểm thử đối chứng với vét cạn/tham chiếu trên dữ liệu nhỏ; **property-based testing** (ví dụ Hypothesis) bắt buộc cho mọi bất biến đã chứng minh ở M2; **mutation testing** trên ít nhất một mô-đun lõi, báo cáo tỷ lệ đột biến bị phát hiện.
- **R4 Tái lập:** README cài đặt; tệp phụ thuộc có phiên bản; tập lệnh chạy lại mọi thực nghiệm; khuyến khích Docker; mọi bộ sinh ngẫu nhiên có seed cố định.
- **R5 Dữ liệu:** ghi nguồn, giấy phép, ngày truy cập; không thu thập/công bố dữ liệu cá nhân khi chưa có đồng ý; dữ liệu nhạy cảm phải ẩn danh hoặc thay bằng dữ liệu tổng hợp.
- **R6 Khả dụng:** giao diện cho người dùng cuối; dữ liệu sai định dạng không làm dừng đột ngột; kết quả kèm giải thích (bước tính, chứng nhận, trực quan hóa).
- **R7 Triển khai:** có thể truy cập để demo (máy chủ nhóm, đám mây miễn phí, tệp cài đặt) hoặc chạy bằng một lệnh từ mã nguồn.
- **R8 Hiệu năng:** đo có hệ thống (lặp đủ, trung vị và khoảng tứ phân vị, ghi cấu hình máy); dùng profiler tìm điểm nóng; trình bày ít nhất một vòng tối ưu có số liệu trước/sau (cấu trúc dữ liệu, C++/Rust/Cython/Numba, song song hóa); đạt các ngưỡng N của đề tài.
- **R9 Quy trình kỹ thuật:** CI (ví dụ GitHub Actions) tự chạy kiểm thử, đo độ phủ, kiểm tra kiểu tĩnh (mypy/TypeScript…) và kiểm tra tệp Lean; mọi thay đổi vào nhánh chính qua pull request có ít nhất một thành viên khác duyệt.

### 2.5. Hồ sơ nộp
1. Báo cáo PDF 25–40 trang theo cấu trúc Phụ lục A (LaTeX hoặc Word theo mẫu của khoa).
2. Mã nguồn: đường dẫn kho Git + bản nén tại thời điểm nộp; gắn thẻ phiên bản **v1.0**.
3. Sản phẩm chạy được: địa chỉ truy cập hoặc tệp cài đặt, kèm tài khoản demo nếu có.
4. Video demo **không quá 5 phút**: luồng sử dụng chính và một ca kiểm chứng tính đúng.
5. Slide bảo vệ và bảng phân công có chữ ký xác nhận của các thành viên.

### 2.6. Thang điểm
| Tiêu chí | Trọng số |
|---|---|
| Mô hình toán và chứng minh (CLO1, CLO2) | 25 % |
| Thuật toán và độ phức tạp (CLO2) | 20 % |
| Sản phẩm phần mềm (CLO3) | 25 % |
| Kiểm thử và thực nghiệm (CLO4) | 15 % |
| Báo cáo và bảo vệ (CLO5) | 15 % |

- Điểm cá nhân = điểm nhóm × hệ số đóng góp α ∈ [0,5; 1,1], xác định qua vấn đáp, bảng phân công, lịch sử commit. Mỗi thành viên phải giải thích được mô hình toán và phần mã lõi mình phụ trách.
- **Trần điểm:** thiếu Lean 4 (M6) → tiêu chí "Mô hình toán và chứng minh" tối đa 6,0; không đạt ngưỡng quy mô ở mục N → tiêu chí "Kiểm thử và thực nghiệm" tối đa 6,0.
- Sao chép không trích dẫn có thể bị hủy điểm. Số liệu không tái lập được coi là không hợp lệ.

### 2.7. Cấu trúc báo cáo (Phụ lục A)
Ch.1 Mở đầu (bài toán thực tiễn, người dùng, phạm vi, đóng góp). Ch.2 Cơ sở toán học (dẫn chiếu giáo trình và tài liệu gốc). Ch.3 Mô hình hóa (M1, bảng ánh xạ thực tiễn–toán học, ví dụ nhỏ tính tay). Ch.4 Thuật toán (mã giả, M2, M3, M7, so sánh phương án, mô tả Lean M6). Ch.5 Thiết kế và cài đặt phần mềm. Ch.6 Kiểm thử và thực nghiệm (chiến lược, thiết kế thực nghiệm, M4, đối sánh tham chiếu, R8). Ch.7 Thảo luận (ba loại kết quả M5, hạn chế, rủi ro áp dụng). Ch.8 Kết luận và hướng phát triển. Cuối: tài liệu tham khảo (APA hoặc IEEE thống nhất), phụ lục hướng dẫn sử dụng, bảng phân công, **khai báo sử dụng AI**.
Phiếu đăng ký đề tài (Phụ lục B): lớp, tên nhóm, đề tài số, danh sách thành viên (họ tên, mã SV, vai trò), công nghệ dự kiến, nguồn dữ liệu dự kiến, hướng mở rộng dự kiến, ngày, chữ ký trưởng nhóm.

---

## 3. Đặc tả Đề tài 23 – MatchHub [ĐỀ]

- **Tên:** MatchHub – ghép cặp thực tập và phân phòng ký túc xá. Nhóm D (Lý thuyết đồ thị). Mức ★★★☆ (khó). Nhóm 3–4 sinh viên.
- **Nội dung giáo trình:** 4.1.4 Đồ thị phân đôi; 4.8 Ghép cặp trên đồ thị hai phía.
- **Dạng sản phẩm:** ứng dụng web cho nhà trường, sinh viên và doanh nghiệp. **Công nghệ gợi ý:** Python; FastAPI; React; PostgreSQL.

### 3.1. Bối cảnh và mục tiêu
Mỗi năm nhà trường phân sinh viên vào vị trí thực tập theo nguyện vọng hai phía, phân phòng ký túc xá, phân giảng viên hướng dẫn. Phân thủ công dễ bất công và tạo cặp "cùng muốn đổi" (không ổn định). Đề tài xây nền tảng ghép cặp hỗ trợ nhiều tiêu chí: số cặp tối đa, tổng mức hài lòng tối đa, ghép cặp ổn định.

### 3.2. Mô hình toán (đề gợi ý, được phép điều chỉnh nếu lập luận được)
Đồ thị hai phía G = (S ∪ P, E); S sinh viên, P vị trí.
1. **(i)** Ghép cặp cực đại về số cạnh.
2. **(ii)** Bài toán phân công: ma trận lợi ích u_sp, tìm ghép cặp hoàn hảo cực đại tổng lợi ích.
3. **(iii)** Ghép cặp ổn định: mỗi bên có danh sách ưu tiên; μ không ổn định nếu tồn tại (s, p) ∉ μ mà s thích p hơn μ(s) và p thích s hơn μ(p). Mở rộng sang vị trí có chỉ tiêu (many-to-one).
4. **(iv)** Bạn cùng phòng ổn định (stable roommates): ghép cặp trên đồ thị không hai phía, mỗi người xếp hạng mọi người khác; nghiệm ổn định có thể không tồn tại.

### 3.3. Yêu cầu chức năng (bắt buộc)
- **F1.** Cổng nhập nguyện vọng cho sinh viên và doanh nghiệp; hạn chót; kiểm tra dữ liệu.
- **F2.** Chạy ba chế độ ghép cặp; so sánh theo số cặp, tổng lợi ích, số cặp chặn, thứ hạng nguyện vọng trung bình.
- **F3.** Giải thích cho từng sinh viên vì sao không nhận được nguyện vọng cao hơn (chỉ ra vị trí đó đã nhận sinh viên được ưu tiên hơn).
- **F4.** Phân phòng ký túc xá với ràng buộc giới tính, sức chứa, nguyện vọng ở cùng bạn.
- **F5.** Ghép bạn cùng phòng theo danh sách ưu tiên lẫn nhau; khi không có nghiệm ổn định, chỉ ra cấu trúc gây bất ổn và đề xuất ghép cặp có ít cặp chặn.
- **F6.** Ràng buộc đa dạng: tỷ lệ tối thiểu theo ngành học tại mỗi doanh nghiệp; cảnh báo khi ràng buộc mâu thuẫn với tính ổn định; tìm ghép cặp thỏa ràng buộc có ít cặp chặn nhất bằng quy hoạch nguyên (HiGHS).

### 3.4. Yêu cầu thuật toán và chứng minh (bắt buộc)
- **T1.** Cài đặt Gale–Shapley (phía sinh viên đề nghị); chứng minh dừng sau không quá n² lời đề nghị, kết quả ổn định (**ứng viên M6**), và là ghép cặp ổn định tốt nhất cho phía đề nghị.
- **T2.** Cài đặt Hopcroft–Karp O(|E|√|V|); chứng minh định lý Berge về đường tăng và định lý Hall.
- **T3.** Cài đặt thuật toán Hungary O(n³); chứng minh tối ưu qua đối ngẫu (thế vị u_s + v_p ≥ c_sp).
- **T4.** Chứng minh Gale–Shapley không bị thao túng bởi phía đề nghị (khai báo thật là chiến lược trội); minh họa phía còn lại có thể thao túng.
- **T5.** Chứng minh định lý "bệnh viện nông thôn" (Roth, 1986) cho bài toán có chỉ tiêu: mọi ghép cặp ổn định có cùng tập sinh viên được ghép và cùng số sinh viên tại mỗi vị trí; vị trí chưa đủ chỉ tiêu nhận cùng một tập sinh viên trong mọi ghép cặp ổn định.
- **T6.** (Bài toán một–một) Cài đặt thuật toán tìm các phép quay (rotation) và liệt kê mọi ghép cặp ổn định (Gusfield và Irving, 1989); tìm ghép cặp ổn định công bằng (egalitarian, cực tiểu tổng thứ hạng) bằng bao đóng trọng số cực đại trên poset phép quay, quy về lát cắt cực tiểu (Irving, Leather và Gusfield, 1987); chứng minh tính đúng của quy dẫn.
- **T7.** Cài đặt thuật toán Irving (1985) cho stable roommates trong O(n²); chứng minh tìm được nghiệm ổn định khi và chỉ khi nghiệm tồn tại.

### 3.5. Dữ liệu và tiêu chí nghiệm thu (bắt buộc)
- **N1.** Dữ liệu tổng hợp 10 000 sinh viên, 1 000 vị trí có chỉ tiêu; danh sách ưu tiên sinh theo mô hình Mallows (có tương quan); Gale–Shapley chạy **dưới 1 giây**; mọi kết quả ổn định được kiểm chứng không có cặp chặn.
- **N2.** Hungary trùng `scipy.optimize.linear_sum_assignment` trên 200 ma trận ngẫu nhiên; ma trận 2 000 × 2 000 giải **dưới 30 giây**.
- **N3.** Stable roommates: liệt kê ghép cặp ổn định và nghiệm công bằng khớp vét cạn với n ≤ 10; trên bài lớn khớp thư viện `matching` (Wilde, Knight và Gillard, 2020).
- **N4.** So sánh các chế độ theo số cặp, tổng lợi ích, số cặp chặn, thứ hạng trung bình; nghiệm công bằng so với nghiệm tối ưu cho từng phía.

### 3.6. Hướng mở rộng (không bắt buộc, cộng tối đa 1,0)
- Danh sách ưu tiên có hạng ngang nhau: cực đại số cặp trong ghép cặp ổn định yếu là NP-khó (Manlove và cộng sự, 2002); cài đặt và đánh giá các thuật toán xấp xỉ tỷ số 3/2 đã công bố (McDermid, 2009; Király, 2013).
- Ghép cặp phổ biến (popular matching) với ưu tiên một phía (Abraham và cộng sự, 2007); so sánh với ghép cặp ổn định.

### 3.7. Lưu ý về đề
- Đề dùng cả u_sp (lợi ích, bài toán (ii)) và c_sp (hệ số trong chứng minh T3). **[GỢI Ý]** chọn một ký hiệu duy nhất cho toàn báo cáo (M1).
- T6 chỉ yêu cầu bài toán một–một; T5 và N1 liên quan bài toán có chỉ tiêu.
- Đề không nói rõ cách xử lý ràng buộc ở F4 (ở cùng bạn) và định nghĩa "cặp chặn" cho F6/F5 khi không có nghiệm ổn định: nhóm phải tự định nghĩa và nêu trong báo cáo.

---

## 4. Nền tảng toán và thuật toán

> Phần này do người soạn tổng hợp để hỗ trợ làm việc. Các định lý kinh điển đều phải được trích dẫn nguồn trong báo cáo; chứng minh ở đây chỉ là phác thảo. Chỗ nào [CẦN XÁC MINH] thì đối chiếu Gusfield–Irving (1989), Roth–Sotomayor (1990), Manlove (2013) trước khi cài đặt.

### 4.1. Ký hiệu và định nghĩa
- S sinh viên (n = |S|), P vị trí (m = |P|), chỉ tiêu q_p ≥ 1.
- prefS[s]: danh sách **chặt** các vị trí s chấp nhận, từ thích nhất đến kém nhất; prefP[p]: tương tự cho vị trí. Cạnh (s, p) ∈ E khi hai bên **chấp nhận lẫn nhau**. Hạng: rank_s(p) ∈ {1, 2, …}, hạng 1 là tốt nhất.
- **Ghép cặp** μ ⊆ E: mỗi s tối đa một vị trí; mỗi p tối đa q_p sinh viên. s chưa ghép được coi là kém hơn mọi vị trí chấp nhận được; p còn chỗ trống được coi là sẵn sàng nhận bất kỳ sinh viên chấp nhận được nào.
- **Cặp chặn** (s, p) ∈ E, μ(s) ≠ p: s thích p hơn μ(s) (hoặc s chưa ghép) **và** (p còn chỗ trống hoặc p thích s hơn sinh viên kém nhất đang giữ). Ghép cặp **ổn định** nếu không có cặp chặn.
- **Bạn cùng phòng ổn định:** tập 2n người, mỗi người xếp hạng toàn bộ người khác; ghép cặp hoàn hảo ổn định nếu không có hai người không được ghép với nhau mà cả hai thích nhau hơn đối tác hiện tại. Có thể không tồn tại nghiệm.

### 4.2. Gale–Shapley (sinh viên đề nghị) – T1
```python
def gale_shapley(prefS, rankP, quota):
    """prefS[s]: list vị trí theo thứ tự ưu tiên của s (đã lọc chấp nhận lẫn nhau).
       rankP[p][s]: hạng của s trong danh sách p (nhỏ = tốt), chỉ có nếu p chấp nhận s.
       quota[p]: chỉ tiêu. Trả về held[p] = tập sinh viên cuối cùng của p."""
    nxt = [0] * len(prefS)
    held = {p: [] for p in quota}               # có thể dùng heap theo hạng (xấu nhất ở đỉnh)
    free = list(range(len(prefS)))
    while free:
        s = free.pop()
        if nxt[s] == len(prefS[s]):             # hết danh sách -> không ghép
            continue
        p = prefS[s][nxt[s]]; nxt[s] += 1
        if s not in rankP[p]:                   # p không chấp nhận s
            free.append(s); continue
        held[p].append(s)
        if len(held[p]) > quota[p]:
            worst = max(held[p], key=lambda x: rankP[p][x])
            held[p].remove(worst)
            free.append(worst)                  # có thể chính là s
    return held
```
- **Dừng:** mỗi vòng lặp chính tăng đúng một con trỏ nxt[s] (trừ vòng thoát sớm); số lần tăng ≤ Σ|prefS[s]| ≤ n·m, tức ≤ n² khi n = m. Hàm đo: Σ_s (|prefS[s]| − nxt[s]).
- **Bất biến:** (I1) mọi vị trí s đã đề nghị rồi mà s không còn giữ thì vị trí đó đang đầy toàn sinh viên được ưu tiên hơn s (hoặc không chấp nhận s); (I2) tập sinh viên p giữ chỉ tốt lên theo thời gian.
- **Ổn định:** giả sử (s, p) là cặp chặn ở kết quả cuối. Nếu s đã đề nghị p, theo I1 p đầy sinh viên tốt hơn s hoặc không chấp nhận s, và theo I2 điều đó đúng đến cuối → không phải cặp chặn. Nếu s chưa bao giờ đề nghị p thì s ghép được vị trí xếp trước p trong danh sách của mình (vì s đề nghị theo thứ tự) → s không thích p hơn μ(s) → không phải cặp chặn. Mâu thuẫn.
- **Tối ưu cho phía đề nghị (phác thảo, phản chứng):** gọi vị trí p là "khả thi" cho s nếu tồn tại ghép cặp ổn định gán s cho p. Chứng minh không sinh viên nào bị từ chối bởi vị trí khả thi: giả sử lần từ chối đầu tiên như vậy là p từ chối s vì p giữ đủ q_p sinh viên tốt hơn s, mỗi người trong số đó chưa bị vị trí khả thi nào từ chối nên với họ p là lựa chọn tốt nhất trong các vị trí khả thi; xét ghép cặp ổn định μ' gán s cho p, có một sinh viên s' trong số đó không ở p trong μ' và s' thích p hơn μ'(s'), p thích s' hơn s → (s', p) chặn μ', mâu thuẫn. (Trình bày đầy đủ cho báo cáo; kiểm tra lại với nguồn.)
- **Kết quả không phụ thuộc thứ tự xử lý** (hệ quả của tối ưu cho phía đề nghị, vì kết quả luôn là ghép cặp ổn định tối ưu cho sinh viên). Đây là tính chất cần kiểm thử thuộc tính.
- **Kiểm tra cặp chặn (verify), O(Σ|prefS|):** với mỗi s và mỗi p đứng trước μ(s) trong prefS[s] (mọi p chấp nhận được nếu s chưa ghép): nếu p còn chỗ hoặc rank_p(s) < hạng của sinh viên xấu nhất p đang giữ thì (s, p) là cặp chặn.
- **Chống thao túng (T4):** khai thật là chiến lược trội cho phía đề nghị (Dubins–Freedman 1981; Roth 1982 [CẦN XÁC MINH]); phía nhận có thể có lợi khi khai sai; không có cơ chế ổn định nào chống thao túng đối với mọi bên (Roth 1982). Cần dựng một ví dụ cụ thể nhỏ cho phía nhận và chạy được bằng mã.
- **Ổn định ≠ tối ưu khác:** ghép cặp ổn định là cực đại **theo bao hàm** (nếu một cạnh có hai đầu cùng chưa ghép thì nó là cặp chặn) nên có kích thước ≥ một nửa ghép cặp cực đại; nhưng có thể nhỏ hơn cực đại, và tổng lợi ích có thể thấp hơn nghiệm Hungary.

### 4.3. Định lý bệnh viện nông thôn – T5
- Quy dẫn nhiều–một về một–một: nhân bản vị trí p thành q_p bản, mỗi bản chỉ nhận một sinh viên và có cùng danh sách ưu tiên; mỗi sinh viên xếp các bản của cùng một vị trí liền nhau theo thứ tự cố định. Cần **ưu tiên đáp ứng (responsive)** để ổn định của hai mô hình tương đương. Phải chứng minh sự tương đương này trong báo cáo.
- Phát biểu: xem T5 (mục 3.4). Phác thảo chứng minh một–một: so sánh hai ghép cặp ổn định μ, μ'; xét tập sinh viên được ghép khác nhau và dùng tính tối ưu của hai phía để suy ra số lượng bằng nhau (Roth 1986; Gusfield–Irving). [CẦN XÁC MINH khi viết chứng minh đầy đủ]
- Ý nghĩa: vị trí thiếu người sẽ thiếu ở mọi nghiệm ổn định; không thể "sửa" bằng cách chuyển sang nghiệm ổn định khác.

### 4.4. Ghép cặp cực đại: Berge, Hall, Hopcroft–Karp – T2
- **Berge:** ghép cặp M cực đại (theo số cạnh) ⇔ không có đường tăng M. (⇒) tăng đường làm M lớn hơn. (⇐) nếu M' lớn hơn M thì M Δ M' gồm các đường và chu trình chẵn xen kẽ; một thành phần đường có nhiều cạnh M' hơn M chính là đường tăng đối với M.
- **Hall:** tồn tại ghép cặp phủ hết S ⇔ ∀A ⊆ S: |N(A)| ≥ |A|. (⇒) hiển nhiên. (⇐) giả sử M cực đại không phủ S, u ∈ S chưa ghép; xét tập Z các đỉnh đạt tới từ u bằng đường xen kẽ; theo Berge không có đường tăng nên mọi đỉnh của Z ∩ P đã ghép với đỉnh của Z ∩ S \ {u}, suy ra |N(Z ∩ S)| = |Z ∩ S| − 1, vi phạm điều kiện Hall.
- **Hopcroft–Karp:**
```text
repeat:
    BFS từ các đỉnh S chưa ghép, tạo đồ thị phân tầng theo cạnh xen kẽ;
    nếu không chạm được đỉnh P chưa ghép: dừng (M cực đại, theo Berge)
    DFS dọc đồ thị phân tầng, tìm tập cực đại các đường tăng ngắn nhất rời nhau; tăng đồng thời
```
Có O(√|V|) pha (độ dài đường tăng ngắn nhất tăng sau mỗi pha, và sau √|V| pha còn không quá √|V| đường tăng), mỗi pha O(|E|) → O(|E|√|V|).
- Hall dùng trong sản phẩm để giải thích khi nào không thể xếp hết sinh viên (có tập A "tắc nghẽn").

### 4.5. Bài toán phân công, Hungary và đối ngẫu – T3
- LP: cực đại Σ c_sp x_sp, với Σ_p x_sp = 1 (∀s), Σ_s x_sp = 1 (∀p), x ≥ 0. Đối ngẫu: cực tiểu Σ u_s + Σ v_p, với u_s + v_p ≥ c_sp (u, v tự do).
- **Đối ngẫu yếu:** mọi ghép cặp hoàn hảo μ: Σ_{(s,p)∈μ} c_sp ≤ Σ u_s + Σ v_p. **Tối ưu** khi tồn tại thế vị khả thi mà mọi cạnh của μ **chặt** (u_s + v_p = c_sp) – độ lệch bù. Thuật toán duy trì thế vị khả thi, tìm ghép cặp hoàn hảo trong đồ thị cạnh chặt, nếu không có thì điều chỉnh thế vị một lượng δ nhỏ nhất.
- Ma trận không vuông: đệm hàng/cột giả với hệ số 0 (hoặc đủ lớn/nhỏ tùy yêu cầu); chuyển cực đại ↔ cực tiểu bằng a_sp = M − c_sp hoặc đổi dấu.
- Mã tham khảo dạng **cực tiểu chi phí**, ma trận vuông, chỉ số từ 1 (nhớ đối chiếu với scipy; ở dạng cực tiểu thế vị thỏa u_i + v_j ≤ a_ij, ngược chiều với dạng cực đại ở trên):
```python
INF = float("inf")
def hungarian_min(a, n):                 # a[1..n][1..n]
    u = [0]*(n+1); v = [0]*(n+1); p = [0]*(n+1); way = [0]*(n+1)
    for i in range(1, n+1):
        p[0] = i; j0 = 0
        minv = [INF]*(n+1); used = [False]*(n+1)
        while True:
            used[j0] = True; i0 = p[j0]; delta = INF; j1 = 0
            for j in range(1, n+1):
                if not used[j]:
                    cur = a[i0][j] - u[i0] - v[j]
                    if cur < minv[j]: minv[j] = cur; way[j] = j0
                    if minv[j] < delta: delta = minv[j]; j1 = j
            for j in range(n+1):
                if used[j]: u[p[j]] += delta; v[j] -= delta
                else: minv[j] -= delta
            j0 = j1
            if p[j0] == 0: break
        while True:
            j1 = way[j0]; p[j0] = p[j1]; j0 = j1
            if j0 == 0: break
    # p[j] = hàng được gán cho cột j; chi phí = -v[0]
    return p, -v[0]
```
O(n³): mỗi hàng thêm vào tốn tối đa n lần điều chỉnh, mỗi lần O(n). Hiệu năng N2 (2 000 × 2 000 < 30 s) sẽ cần tối ưu (NumPy vector hóa vòng for j, Numba, hoặc C++).

### 4.6. Phép quay và cấu trúc các ghép cặp ổn định – T6 (một–một) [CẦN XÁC MINH định nghĩa chính xác]
- Tập các ghép cặp ổn định tạo thành **dàn phân phối** (Conway/Knuth) giữa nghiệm tối ưu cho sinh viên (M₀, từ Gale–Shapley) và nghiệm tối ưu cho vị trí (M_z).
- Với M ổn định và mỗi sinh viên s: s_M(s) là vị trí đầu tiên p sau M(s) trong danh sách s mà p thích s hơn M(p); next_M(s) = M(s_M(s)). Một **phép quay** là dãy tuần hoàn s₀, …, s_{r−1} với s_{i+1} = next_M(s_i); **loại bỏ** phép quay chuyển mỗi s_i sang s_M(s_i), cho ghép cặp ổn định kế tiếp (sinh viên kém đi, vị trí tốt lên).
- Cấu trúc (Irving–Leather 1986; Gusfield–Irving 1989): mọi phép quay xuất hiện đúng một lần trên đường từ M₀ tới M_z; có O(n²) phép quay; chúng tạo poset (quan hệ "phải loại phép quay này trước phép quay kia"); ghép cặp ổn định ↔ **tập đóng** của poset (bijection). Liệt kê mọi ghép cặp ổn định = liệt kê mọi tập đóng.
- **Ghép cặp công bằng:** chi phí egalitarian(M) = Σ_s rank_s(M(s)) + Σ_p rank_p(M(p)). Mỗi phép quay ρ có trọng số w(ρ) = thay đổi chi phí khi loại bỏ nó (cộng thay đổi hạng của sinh viên và vị trí). Khi đó egalitarian(M_C) = egalitarian(M₀) + Σ_{ρ∈C} w(ρ) cho tập đóng C. Tìm C có tổng trọng số **nhỏ nhất** = bài toán bao đóng trọng số (nhỏ nhất ≡ lớn nhất với trọng số đổi dấu).
- **Quy về lát cắt cực tiểu (bao đóng lợi ích lớn nhất, lợi ích π(ρ) = −w(ρ)):** nguồn σ → ρ dung lượng π(ρ) nếu π > 0; ρ → đích τ dung lượng −π(ρ) nếu π < 0; với mỗi ràng buộc "chọn ρ thì phải chọn ρ'" thêm cung ρ → ρ' dung lượng ∞. Lợi ích lớn nhất = Σ_{π>0} π − (dung lượng lát cắt cực tiểu); tập đóng tối ưu = các phép quay thuộc phía nguồn của lát cắt cực tiểu (trừ σ). Cần chứng minh tính đúng quy dẫn (yêu cầu T6).
- Kiểm chứng bắt buộc (N3): với n ≤ 10, số ghép cặp ổn định và nghiệm công bằng khớp vét cạn.

### 4.7. Bạn cùng phòng ổn định – Irving – T7 [CẦN XÁC MINH chi tiết khi cài đặt]
- **Ví dụ không có nghiệm (4 người):** a: b ≻ c ≻ d; b: c ≻ a ≻ d; c: a ≻ b ≻ d; d: a ≻ b ≻ c. Ba cách ghép hoàn hảo đều có cặp chặn: {a–b, c–d} bị (b, c) chặn; {a–c, b–d} bị (a, b) chặn; {a–d, b–c} bị (a, c) chặn. (Đã kiểm tra tay.)
- **Pha 1:** mỗi người lần lượt đề nghị theo danh sách; người nhận giữ đề nghị tốt nhất và từ chối phần còn lại (kiểu Gale–Shapley nhưng cùng một tập người). Nếu có người bị mọi người từ chối thì **không có nghiệm**. Sau đó **cắt danh sách**: nếu p giữ đề nghị của q thì xóa khỏi danh sách p mọi người xếp sau q, và xóa p khỏi danh sách của họ. Bảng rút gọn thu được thỏa: q đứng đầu danh sách p ⇔ p đứng cuối danh sách q.
- **Pha 2:** nếu mọi danh sách còn đúng một phần tử → đó là ghép cặp ổn định. Nếu có danh sách rỗng → vô nghiệm. Ngược lại tìm một **phép quay** có thể loại: chọn p₀ có danh sách ≥ 2 phần tử; q_i = phần tử thứ hai trong danh sách p_i; p_{i+1} = phần tử cuối trong danh sách q_i; lặp đến khi dãy lặp, lấy chu trình (p_i, q_i). Loại bỏ: mỗi q_i "từ chối" p_{i+1} (xóa cặp (q_i, p_{i+1}) khỏi bảng). Lặp. Tổng thời gian O(n²) với cấu trúc dữ liệu thích hợp (danh sách liên kết, mảng hạng).
- Ghi chú định nghĩa phép quay ở đây theo trí nhớ và nhất quán nội bộ; **phải đối chiếu Irving 1985 / Gusfield–Irving** trước khi cài đặt, rồi kiểm tra bằng vét cạn n ≤ 10.
- F5 khi vô nghiệm: "cấu trúc gây bất ổn" và "ghép cặp có ít cặp chặn" **do nhóm tự định nghĩa** (ví dụ: ghép cặp hoàn hảo cực tiểu số cặp chặn; n nhỏ vét cạn, n lớn dùng quy hoạch nguyên hoặc heuristic có báo cáo cận). Nêu rõ trong báo cáo.

### 4.8. Quy hoạch nguyên cho F6 – M4 [GỢI Ý; nhóm phải chứng minh đúng và kiểm chứng bằng vét cạn]
- Biến x_sp ∈ {0,1}. Ràng buộc: Σ_p x_sp ≤ 1; Σ_s x_sp ≤ q_p; chỉ có cạnh (s, p) ∈ E.
- **Đa dạng:** tỷ lệ tối thiểu α_{pk} của ngành k tại p: Σ_{s∈K_k} x_sp ≥ α_{pk} · Σ_s x_sp (tuyến tính vì α hằng) hoặc ≥ ⌈α_{pk} q_p⌉ (tính theo chỉ tiêu). Nhóm chọn một cách hiểu và nêu rõ.
- **Số cặp chặn (một–một, danh sách chặt):** biến y_sp ≥ 0:
  `y_sp ≥ 1 − Σ_{p' ⪰_s p} x_{sp'} − Σ_{s' ⪰_p s} x_{s'p}` ("⪰": được ưu tiên hơn hoặc bằng). Nếu cả hai phía đều không có đối tác ít nhất tốt bằng nhau thì y_sp bị ép bằng 1. Mục tiêu: cực tiểu Σ y_sp.
- **Có chỉ tiêu:** thêm biến nhị phân w_sp ("vị trí p đã đầy toàn sinh viên tốt hơn s") với `q_p · w_sp ≤ Σ_{s' ≻_p s} x_{s'p}` và `y_sp ≥ 1 − Σ_{p' ⪰_s p} x_{sp'} − w_sp`. (Không dùng `Σ/q_p` trực tiếp vì cho y phân số.)
- **Báo cáo chất lượng (M4):** HiGHS trả cận trên (nghiệm khả thi tốt nhất) và cận dưới (cận kép); báo cáo LB, UB, gap, thời gian, điều kiện dừng (giới hạn thời gian, ngưỡng gap). Vì là bài toán cực tiểu, đảo vai trò hai cận so với công thức gap ở M4.
- Công cụ: `highspy` hoặc `scipy.optimize.milp` (dùng HiGHS). R1: đề chỉ định HiGHS cho F6 – cần xác nhận với giảng viên.
- **Cảnh báo mâu thuẫn:** nếu tối ưu của mô hình có Σ y > 0 trong khi ghép cặp ổn định tồn tại, thì ràng buộc đa dạng buộc phải đánh đổi tính ổn định → hiển thị cảnh báo kèm số cặp chặn tối thiểu.

### 4.9. Giải thích kết quả (F3) [GỢI Ý]
Với ghép cặp ổn định μ và sinh viên s: với mỗi p xếp trước μ(s) trong prefS[s] (mọi p chấp nhận được nếu s chưa ghép), vì μ ổn định nên một trong hai điều đúng: (a) p không chấp nhận s; (b) p đầy chỉ tiêu và mọi sinh viên p đang giữ đều được p ưu tiên hơn s. Hiển thị (b) kèm danh sách sinh viên đang giữ p và hạng của họ làm chứng nhận. Chứng nhận này tự kiểm tra được từ μ, không cần lưu vết thuật toán.

### 4.10. Ký túc xá (F4) – các lựa chọn mô hình hóa [GỢI Ý, chưa chốt]
- Phòng/khu như "vị trí" có chỉ tiêu bằng sức chứa; tách theo giới tính (hai bài toán độc lập); ràng buộc cứng: sức chứa, giới tính.
- Nguyện vọng ở cùng bạn: (a) gộp các cặp/nhóm bạn **hai chiều** thành một "đơn vị ghép" có kích thước k rồi gán theo chỉ tiêu; (b) dùng stable roommates (F5) để ghép bạn cùng phòng rồi gán theo phòng đôi; (c) đưa vào quy hoạch nguyên (F6). Ghi rõ trong báo cáo: ở cùng bạn có thể phá giả thiết ưu tiên đáp ứng của lý thuyết.

### 4.11. Chỉ số so sánh (F2, N4) [GỢI Ý – cần định nghĩa nhất quán]
- Số cặp = |μ|. Tổng lợi ích = Σ u_sp trên μ. Số cặp chặn = số (s, p) thỏa định nghĩa ở 4.1. Thứ hạng nguyện vọng trung bình = trung bình rank_s(μ(s)) trên sinh viên được ghép (nêu rõ cách xử lý sinh viên chưa ghép, ví dụ báo cáo riêng tỷ lệ chưa ghép).
- Chi phí egalitarian = tổng hạng cả hai phía (4.6).

### 4.12. Độ phức tạp và độ khó (M3, M7)
| Thuật toán | Thời gian | Ghi chú |
|---|---|---|
| Gale–Shapley | O(Σ\|prefS\|·log q) với heap; O(n²) khi n×n | Tối ưu tiệm cận theo kích thước đầu vào: đọc n danh sách độ dài n đã Ω(n²) |
| Hopcroft–Karp | O(\|E\|√\|V\|) | |
| Hungary | O(n³) | n = 2 000 là ngưỡng N2 |
| Irving | O(n²) | |
| Số phép quay | O(n²) | Liệt kê mọi ghép cặp ổn định có thể là cấp mũ (đếm ghép cặp ổn định là #P-đầy đủ [CẦN XÁC MINH]) |
- **[GỢI Ý cho M7]:** (1) lập luận Ω(n²) từ kích thước đầu vào nên Gale–Shapley tối ưu tiệm cận; (2) chứng minh stable roommates có thể vô nghiệm (ví dụ 4 người); (3) nếu làm mở rộng thì dẫn kết quả NP-khó với danh sách có hạng ngang nhau. Cần xác nhận với giảng viên kết quả nào được chấp nhận cho M7.
- Có tài liệu cho biết tồn tại dữ liệu khiến Gale–Shapley cần cỡ n² lời đề nghị (Knuth) [CẦN XÁC MINH]; nên tự dựng ví dụ và kiểm chứng.

### 4.13. Dữ liệu tổng hợp – mô hình Mallows (N1)
P(π) ∝ φ^{d(π, σ)}, d = khoảng cách Kendall tau, φ ∈ (0, 1] (φ = 1: đều; φ nhỏ: tập trung quanh σ). Lấy mẫu chính xác bằng **chèn lặp** (repeated insertion): chèn lần lượt phần tử thứ i vào vị trí j ∈ {1..i} với xác suất ∝ φ^{i−j}. Mỗi sinh viên/vị trí có σ tham chiếu riêng hoặc dùng chung σ với nhiễu (để có tương quan: nhiều sinh viên cùng thích vài doanh nghiệp hàng đầu). Seed cố định bằng `numpy.random.Generator`. Ghi nguồn tham số và nêu rõ đây là dữ liệu tổng hợp (R5).

---

## 5. Thiết kế phần mềm [GỢI Ý]

### 5.1. Cấu trúc kho mã
```text
matchhub/
├─ core/            # lớp 1: thư viện lõi thuần Python, không phụ thuộc web
│  ├─ prefs.py        # cấu trúc danh sách ưu tiên, chỉ tiêu, kiểm tra hợp lệ
│  ├─ stable.py       # Gale–Shapley, verify cặp chặn
│  ├─ bipartite.py    # Hopcroft–Karp
│  ├─ assignment.py   # Hungary
│  ├─ rotations.py    # phép quay, liệt kê, nghiệm công bằng (+ luồng/lát cắt)
│  ├─ roommates.py    # Irving
│  ├─ diversity.py    # mô hình quy hoạch nguyên cho F6
│  └─ generators.py   # Mallows có seed
├─ api/             # lớp 2: FastAPI
├─ web/             # lớp 3: React
├─ lean/            # dự án Lean 4
├─ tests/           # unit/ property/ bruteforce/
├─ experiments/     # tập lệnh N1–N4, results/, figures/
├─ docs/            # báo cáo, slide, kịch bản demo, bảng phân công
├─ docker/ docker-compose.yml
└─ .github/workflows/ci.yml
```
Quy tắc: lõi là hàm thuần (không CSDL, không web); `scipy`/`matching`/`networkx` chỉ nằm trong `tests/` và `experiments/`; HiGHS chỉ trong `diversity.py` theo chỉ định của đề.

### 5.2. API (tên endpoint là gợi ý)
| Endpoint | Chức năng | Mục |
|---|---|---|
| POST /api/instances | tạo bộ dữ liệu: nhập tay, CSV, hoặc sinh Mallows | F1, N1 |
| PUT /api/instances/{id}/students/{sid}/preferences | lưu ưu tiên sinh viên (kiểm tra hạn chót) | F1 |
| PUT /api/instances/{id}/positions/{pid}/preferences | lưu ưu tiên và chỉ tiêu vị trí | F1 |
| POST /api/instances/{id}/runs | chạy chế độ `max_cardinality` / `max_utility` / `stable` | F2 |
| GET /api/runs/{rid}/metrics | bốn chỉ số so sánh | F2, N4 |
| GET /api/runs/{rid}/verify | liệt kê cặp chặn (demo tính đúng) | R6 |
| GET /api/runs/{rid}/explain/{sid} | giải thích cho sinh viên | F3 |
| POST /api/dorm/assign | phân phòng | F4 |
| POST /api/roommates/solve | bạn cùng phòng; báo cấu trúc bất ổn | F5 |
| POST /api/diversity/solve | ràng buộc đa dạng, trả LB/UB/gap | F6 |

### 5.3. Cơ sở dữ liệu
`instances` (id, tên, hạn chót, seed), `students`, `positions` (chỉ tiêu, ngành, giới tính nếu là phòng), `preferences` (instance, bên, đối tượng, hạng), `runs` (instance, chế độ, tham số, thời gian chạy, phiên bản mã), `assignments` (run, sinh viên, vị trí). Lưu phiên bản mã và seed trong mỗi run để tái lập (R4).

### 5.4. Màn hình
Nhập nguyện vọng sinh viên; nhập ưu tiên doanh nghiệp; bảng điều khiển nhà trường (chạy ba chế độ + bảng/biểu đồ so sánh); kết quả một sinh viên (giải thích F3); ký túc xá; bạn cùng phòng; ràng buộc đa dạng (LB/UB/gap).

---

## 6. Kiểm thử, CI, hiệu năng, thực nghiệm

### 6.1. Bất biến cần kiểm thử thuộc tính (Hypothesis) – R3
1. Kết quả Gale–Shapley không có cặp chặn; tôn trọng chỉ tiêu và tính chấp nhận lẫn nhau.
2. Với n ≤ 8: kết quả Gale–Shapley = nghiệm tối ưu cho sinh viên trong tập mọi ghép cặp ổn định (vét cạn).
3. Kết quả không đổi khi đổi thứ tự xử lý sinh viên tự do.
4. Mọi ghép cặp ổn định (vét cạn) ghép cùng tập sinh viên và cùng số sinh viên mỗi vị trí (T5).
5. Hopcroft–Karp: kích thước bằng bộ tham chiếu; sau khi dừng không còn đường tăng; mọi phép tăng giữ ghép cặp hợp lệ.
6. Hungary: giá trị bằng `linear_sum_assignment`; thế vị khả thi; mọi cạnh được chọn đều chặt.
7. Irving trả nghiệm ⇔ vét cạn có nghiệm; nghiệm trả về không có cặp chặn; trường hợp vô nghiệm có chứng nhận.
8. Số ghép cặp ổn định do phép quay liệt kê = vét cạn; chi phí công bằng tối thiểu = vét cạn.
9. Mallows: mỗi danh sách là hoán vị; cùng seed cho cùng dữ liệu.
10. Mô hình quy hoạch nguyên F6 (khi không có ràng buộc đa dạng): giá trị tối ưu = số cặp chặn tối thiểu từ vét cạn trên n nhỏ.

### 6.2. Công cụ và lệnh (ví dụ)
- Độ phủ nhánh: `pytest --cov=core --cov-branch --cov-fail-under=85`
- Kiểu tĩnh: `mypy core api`
- Mutation testing: một công cụ Python (ví dụ mutmut) trên một mô-đun lõi; báo cáo tỷ lệ đột biến bị phát hiện và phân tích đột biến sống sót.
- Lean: `lake build`; kiểm tra không có `sorry` (ví dụ `grep -rn "sorry" lean/` phải rỗng); `#print axioms <định lý>`.
- CI (GitHub Actions): chạy tất cả bước trên mỗi pull request; nhánh chính chỉ nhận PR có ≥ 1 người khác duyệt.
- Hiệu năng: `cProfile`, `py-spy` hoặc `line_profiler` tìm điểm nóng; tối ưu bằng cấu trúc dữ liệu (mảng chỉ số), NumPy/Numba, Cython/C++ (pybind11), Rust (PyO3), song song hóa; đo lặp đủ, ghi trung vị + khoảng tứ phân vị + cấu hình máy; ít nhất **một vòng tối ưu có số liệu trước/sau**.

### 6.3. Thực nghiệm N1–N4: tổ chức
| Mã | Thực nghiệm | Đầu ra |
|---|---|---|
| N1 | 10 000 SV, 1 000 vị trí có chỉ tiêu, Mallows; đo Gale–Shapley; kiểm tra 0 cặp chặn | bảng thời gian (median, IQR), nhật ký verify |
| N2 | Hungary vs `linear_sum_assignment` trên 200 ma trận; 2 000 × 2 000 | bảng khớp kết quả; bảng thời gian |
| N3 | Irving/rotation/công bằng vs vét cạn (n ≤ 10) và `matching` (bài lớn) | số instance khớp; ca vô nghiệm |
| N4 | So sánh các chế độ theo 4 chỉ số; công bằng vs tối ưu từng phía | bảng + biểu đồ, diễn giải theo M5 |
Mỗi thực nghiệm có một tập lệnh chạy lại từ đầu; mọi số trong báo cáo sinh từ các tập lệnh đó.

### 6.4. Rủi ro hiệu năng đã biết
- N1 dưới 1 giây với 10 000 sinh viên trong Python: cần cấu trúc dữ liệu mảng (không dùng từ điển/lambda trong vòng nóng), có thể cần Numba/C++.
- N2 Hungary O(n³) tại n = 2 000: cần vector hóa vòng quét cột hoặc Numba/C++; kiểm tra ngưỡng sớm từ GĐ2.

---

## 7. Kế hoạch Lean 4 (M6) [GỢI Ý]

- Chốt định lý: đề gợi ý T1 (Gale–Shapley cho kết quả ổn định). Phải được GV đồng ý nếu chọn khác.
- Cài đặt: elan + lake; tạo dự án có Mathlib; đưa `lake build` vào CI; kiểm tra không còn `sorry` và `#print axioms`.
- Ba mức tham vọng:
  1. Định nghĩa danh sách ưu tiên (thứ tự toàn phần trên kiểu hữu hạn), ghép cặp, cặp chặn, ổn định; chứng minh **tồn tại** ghép cặp ổn định.
  2. Viết hàm Gale–Shapley bằng Lean (đệ quy với `termination_by`, hàm đo = số cặp chưa đề nghị) và chứng minh kết quả **không có cặp chặn** (khuyến khích bởi M6).
  3. Thêm chứng minh dừng, tối ưu cho phía đề nghị.
- Mathlib có định lý Hall cho họ tập hữu hạn (kiểm tra phiên bản và tên cụ thể khi dùng) [CẦN XÁC MINH].
- Cạm bẫy: "không còn sorry" chưa đủ nếu **phát biểu sai ý**; kiểm tra định nghĩa bằng ví dụ nhỏ (`#eval`/`decide`) và bằng việc bỏ giả thiết thì định lý phải không còn đúng. Lean chứng minh định lý/hàm Lean, **không** tự chứng minh mã Python đúng.
- Kỹ năng cần: kiểu phụ thuộc cơ bản, `structure`/`def`/`theorem`, `Fin n`, `Finset`, `Fintype`, `List`, `Option`; tactic `intro`, `apply`, `exact`, `rw`, `simp`, `cases`, `rcases`, `obtain`, `induction`, `by_contra`, `omega`, `decide`.

---

## 8. Báo cáo, hồ sơ và bảo vệ

### 8.1. Nội dung từng chương báo cáo cho MatchHub
| Chương | Nội dung cần có |
|---|---|
| 1 | Phân thực tập và ký túc xá; người dùng mục tiêu; phạm vi; đóng góp |
| 2 | Đồ thị hai phía, ghép cặp, Berge, Hall, ổn định, Roth…; dẫn chiếu mục 4.1.4, 4.8 giáo trình |
| 3 | Phát biểu hình thức cho (i)–(iv); bảng ánh xạ; ví dụ tính tay (có thể dùng 3×3 ở mục 11) |
| 4 | Mã giả + chứng minh T1–T7; độ phức tạp; M7; mô tả Lean |
| 5 | Kiến trúc ba lớp; API; CSDL; giao diện |
| 6 | Chiến lược kiểm thử; N1–N4; LB/UB/gap cho F6; vòng tối ưu R8 |
| 7 | Ba loại kết quả M5; hạn chế (dữ liệu tổng hợp, ưu tiên chặt, ở cùng bạn, đa dạng vs ổn định) |
| 8 | Kết luận, hướng phát triển; tài liệu tham khảo; phụ lục; bảng phân công; khai báo AI |

### 8.2. Bài trình bày 15 phút [GỢI Ý]
Bài toán và người dùng 1,5′; Mô hình toán 2′; Thuật toán và chứng minh 3,5′; Lean 4 1,5′; Sản phẩm + demo trực tiếp 3′; Thực nghiệm và tối ưu 2,5′; Kết luận và hạn chế 1′. Tổng 15′.

### 8.3. Video demo ≤ 5 phút và demo trực tiếp [GỢI Ý]
- Video: 0:00 giới thiệu → 0:20 nhập nguyện vọng (có một lần nhập sai bị chặn) → 0:55 chạy ba chế độ và so sánh → 1:50 giải thích cho một sinh viên → 2:25 ký túc xá và bạn cùng phòng (ca vô nghiệm 4 người) → 3:05 **ca kiểm chứng tính đúng** (verify 0 cặp chặn, so vét cạn, huy hiệu CI Lean) → 3:55 hiệu năng N1/N2 → 4:25 tổng kết (kết thúc trước 5:00).
- Demo trực tiếp: dữ liệu mẫu n ≈ 8 nạp sẵn; chạy ổn định → verify 0 cặp chặn → chạy tổng lợi ích và chỉ ra khác biệt → giải thích cho một sinh viên → ca 4 người → mở kết quả vét cạn → mở bảng N1/N2. Luôn có bản chạy cục bộ và video dự phòng.

### 8.4. Câu hỏi vấn đáp thường gặp và ý chính
1. *Cặp chặn là gì, vì sao cần ổn định?* – cặp không ghép với nhau mà cả hai thích nhau hơn → có động cơ rời hệ thống.
2. *Vì sao Gale–Shapley dừng / ổn định / tối ưu cho phía đề nghị?* – xem 4.2.
3. *Ổn định có cực đại số cặp hoặc tổng lợi ích không?* – không; ổn định ⇒ cực đại theo bao hàm ⇒ ≥ một nửa cực đại; tổng lợi ích có thể thấp hơn Hungary → sản phẩm có ba chế độ.
4. *Hungary đúng vì sao, O(n³) vì sao?* – xem 4.5.
5. *Định lý bệnh viện nông thôn nói gì?* – xem T5, 4.3.
6. *Nghiệm công bằng tìm thế nào?* – phép quay + bao đóng trọng số + lát cắt cực tiểu (4.6).
7. *Bạn cùng phòng vô nghiệm thì sao?* – ví dụ 4 người; Irving phát hiện qua danh sách rỗng; F5 chỉ ra cấu trúc bất ổn.
8. *Cận dưới/độ khó (M7)?* – Ω(n²) kích thước đầu vào; ví dụ vô nghiệm.
9. *Bạn hình thức hóa gì bằng Lean? Làm sao biết phát biểu đúng ý? Lean có chứng minh mã Python không?* – xem mục 7 (trả lời thẳng: không).
10. *Độ phủ 85 % khác tỷ lệ đột biến bị phát hiện thế nào?* – độ phủ = dòng/nhánh được chạy; đột biến = test có thật sự bắt lỗi.
11. *Vì sao median/IQR? Kết quả trên dữ liệu tổng hợp nói được gì?* – ít nhạy ngoại lệ; chỉ là kết quả loại (b), không suy rộng (M5).
12. *Phần mã bạn phụ trách / đóng góp / dùng AI ở đâu / hạn chế?* – mỗi người tự chuẩn bị; AI trả lời theo phần khai báo trong phụ lục.

---

## 9. Kế hoạch và trạng thái (cập nhật ở đây)

### 9.1. Việc cần làm ngay
- [ ] Chốt nhóm 3–4 người; nộp Phiếu đăng ký Đề 23 (đăng ký trước được ưu tiên)
- [ ] Tạo kho Git, quy tắc PR, khung CI (test, độ phủ, mypy, lake build)
- [ ] Hỏi giảng viên các câu ở mục 10.2
- [ ] Cài Lean 4 + Mathlib; làm quen
- [ ] Viết đề cương 2–3 trang

### 9.2. Theo giai đoạn
**GĐ1 Đề cương:** phát biểu 4 bài toán; kiến trúc 3 lớp; kế hoạch dữ liệu (Mallows có seed); chọn định lý Lean; phân công.
**GĐ2 Lõi:** T1, T2, T3 + verify + vét cạn n ≤ 10 + Hypothesis; khởi động Lean cho T1; **bắt đầu sớm T6, T7** vì bắt buộc.
**GĐ3 Beta:** F1–F4 (UI + API); T5–T7 chạy được; nháp chứng minh; Lean gần xong; CI đầy đủ; triển khai demo; số liệu sơ bộ.
**GĐ4 Hoàn thiện:** F5, F6; N1–N4 đạt ngưỡng; vòng tối ưu trước/sau; mutation testing; báo cáo 25–40 trang; video; slide; bảng phân công có chữ ký; tag v1.0.

### 9.3. Phân công gợi ý (nhóm 4 người; nhóm 3 gộp C và D)
- **A – Ghép cặp ổn định:** Gale–Shapley, rotation, Irving; chứng minh T1, T4–T7; logic F3, F5.
- **B – Phân công và tối ưu:** Hopcroft–Karp, Hungary; mô hình HiGHS F6; N2; profiling R8.
- **C – Web và dữ liệu:** FastAPI, React, PostgreSQL; F1, F2, F4; bộ sinh Mallows (N1); triển khai R7, Docker.
- **D – Hình thức hóa và chất lượng:** Lean 4 (M6); kiểm thử (R3); CI (R9); tổng hợp báo cáo.
Mỗi người phải giải thích được mô hình toán chung và phần mã lõi của mình.

### 9.4. Bảng theo dõi tiến độ (đánh dấu khi xong)
- [ ] M1 phát biểu hình thức  - [ ] M6 Lean không sorry  - [ ] M7 cận dưới/độ khó
- [ ] T1  - [ ] T2  - [ ] T3  - [ ] T4  - [ ] T5  - [ ] T6  - [ ] T7
- [ ] F1  - [ ] F2  - [ ] F3  - [ ] F4  - [ ] F5  - [ ] F6
- [ ] N1  - [ ] N2  - [ ] N3  - [ ] N4
- [ ] R3 độ phủ ≥ 85 %, Hypothesis, mutation  - [ ] R7 demo  - [ ] R8 tối ưu trước/sau  - [ ] R9 CI + PR
- [ ] Báo cáo  - [ ] Video  - [ ] Slide  - [ ] Bảng phân công ký  - [ ] Khai báo AI  - [ ] Tag v1.0

**Ghi chú trạng thái hiện tại:** Đang ở giai đoạn 0 (Khởi động), chuẩn bị cho GĐ1 (Đề cương). Nhóm chưa thành lập, chưa nộp phiếu đăng ký.

---

## 10. Rủi ro và câu hỏi mở

### 10.1. Rủi ro chính
| Rủi ro | Cách giảm |
|---|---|
| T1–T7 đều bắt buộc, T6 và T7 rất nặng | Bắt đầu từ GĐ2; kiểm chứng sớm với vét cạn n ≤ 10 |
| Lean 4 tốn thời gian hơn dự kiến | Chốt định lý ngay GĐ1; một người chuyên trách; học song song |
| Không đạt N1 (< 1 s) / N2 (< 30 s) | Đo sớm bằng profiler; chuẩn bị Numba/C++ cho vòng nóng |
| HiGHS ở F6 vs R1 | Hỏi giảng viên; ghi rõ trong đề cương và báo cáo |
| Dữ liệu cá nhân của sinh viên (R5) | Dùng dữ liệu tổng hợp; nếu dùng thật thì cần đồng ý và ẩn danh |
| Số liệu không tái lập | Seed cố định; tập lệnh chạy lại toàn bộ; số trong báo cáo sinh từ mã nộp |
| Đóng góp không đều ảnh hưởng α | Commit thường xuyên; PR có người duyệt; cập nhật bảng phân công |
| Dùng AI nhưng không khai báo | Ghi nhật ký những chỗ AI hỗ trợ ngay từ đầu |

### 10.2. Câu hỏi nên hỏi giảng viên khi duyệt đề cương
1. Định lý Lean 4 nhóm chọn (T1, mức 1 hay mức 2) có đủ cho M6 không?
2. F6 dùng HiGHS: có hợp lệ với R1 không (lõi vẫn tự cài)?
3. M7 chấp nhận kết quả nào (lập luận Ω(n²) về kích thước đầu vào, hay phải chứng minh một cận dưới/độ khó riêng)?
4. Định nghĩa "ghép cặp có ít cặp chặn nhất" cho F5/F6 và cách xử lý ở cùng bạn (F4): giảng viên mong muốn mô hình nào?
5. Ngưỡng N1 áp dụng cho Python thuần hay được dùng Numba/C++ cho vòng nóng (R8 cho phép tối ưu, nhưng nên xác nhận)?

---

## 11. Ví dụ chuẩn dùng làm test và minh họa (đã kiểm tra tay)

### 11.1. Hai ghép cặp ổn định khác nhau (2×2)
Sinh viên a, b; vị trí X, Y. a: X ≻ Y; b: Y ≻ X; X: b ≻ a; Y: a ≻ b. Cả {a–X, b–Y} (tối ưu cho sinh viên) và {a–Y, b–X} (tối ưu cho vị trí) đều ổn định.

### 11.2. Vết Gale–Shapley 3×3 (sinh viên đề nghị)
prefS: s1: A, B, C; s2: A, C, B; s3: B, A, C. prefP: A: s2 ≻ s1 ≻ s3; B: s1 ≻ s3 ≻ s2; C: s3 ≻ s1 ≻ s2. Chỉ tiêu 1.
Vết: s1→A (giữ); s2→A (A thích s2 hơn, s1 bị từ chối); s3→B (giữ); s1→B (B thích s1 hơn, s3 bị từ chối); s3→A (A giữ s2, từ chối s3); s3→C (giữ). **Kết quả:** s1–B, s2–A, s3–C; 6 lời đề nghị; không có cặp chặn.

### 11.3. Bốn người không có ghép cặp ổn định
Xem 4.7.

---

## 12. Tài liệu tham khảo [CẦN XÁC MINH – ghi theo trí nhớ, kiểm tra trước khi trích dẫn]

**Do đề nêu:** Giáo trình Toán rời rạc (Phạm Văn Khánh), mục 4.1.4, 4.8, Phụ lục B (Lean 4); Rosen (2019) *Discrete Mathematics and Its Applications* 8e; Cormen, Leiserson, Rivest, Stein (2022) *Introduction to Algorithms* 4e; Kleinberg & Tardos (2006) *Algorithm Design*; de Moura & Ullrich (2021) The Lean 4 theorem prover and programming language, CADE-28; Wilde, Knight, Gillard (2020) thư viện `matching`.

**Bài báo/sách chuyên khảo:** Gale & Shapley (1962) College admissions and the stability of marriage, *Am. Math. Monthly* 69(1); Dubins & Freedman (1981) Machiavelli and the Gale–Shapley algorithm, *Am. Math. Monthly* 88(7); Roth (1982) The economics of matching: stability and incentives, *Math. of Operations Research* 7(4); Roth (1986) On the allocation of residents to rural hospitals, *Econometrica* 54(2); Irving (1985) An efficient algorithm for the "stable roommates" problem, *J. Algorithms* 6(4); Irving, Leather & Gusfield (1987) An efficient algorithm for the "optimal" stable marriage, *JACM* 34(3); Gusfield & Irving (1989) *The Stable Marriage Problem: Structure and Algorithms*, MIT Press; Roth & Sotomayor (1990) *Two-Sided Matching*; Manlove (2013) *Algorithmics of Matching Under Preferences*; Hopcroft & Karp (1973) SIAM J. Comput. 2(4); Kuhn (1955) The Hungarian method for the assignment problem, *Naval Research Logistics Quarterly* 2; Mallows (1957) Non-null ranking models, *Biometrika* 44. Hướng mở rộng: Manlove và cộng sự (2002); McDermid (2009); Király (2013); Abraham và cộng sự (2007) (thông tin chi tiết theo đề).

**Lean 4:** *Theorem Proving in Lean 4*; *Mathematics in Lean*; kho Mathlib.

---

## 13. Câu lệnh mẫu để người dùng nhờ Claude
- "Dựa vào hồ sơ này, hôm nay tôi đang ở GĐ2. Lập danh sách việc cho 3 ngày tới và viết khung mã `core/stable.py` kèm test vét cạn."
- "Review chứng minh T1 của tôi (dán chứng minh), tìm lỗ hổng và gợi ý cách viết chặt hơn."
- "Viết Hypothesis strategy sinh instance hợp lệ (có chỉ tiêu, danh sách không đầy đủ) và test bất biến 1–4 ở mục 6.1."
- "Giúp tôi định nghĩa 'ổn định' và 'cặp chặn' trong Lean 4 và phác lộ trình chứng minh mức 1 ở mục 7."
- "Đóng vai hội đồng, hỏi tôi 10 câu vấn đáp về T6 và chấm câu trả lời."
- "Tôi dùng Claude hỗ trợ các việc sau: … Soạn giúp phần khai báo sử dụng AI cho phụ lục báo cáo."
