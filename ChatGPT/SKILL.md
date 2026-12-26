---
name: ptit-report-format
description: Use when creating, editing, reviewing, or auditing PTIT graduation thesis (.docx/.md) or academic reports, including formatting compliance, comments review, equations, citations, figures/tables, and scientific Vietnamese prose.
---

# Định dạng & Kiểm định Văn bản Học thuật PTIT

Hỗ trợ 2 chế độ trình bày chuẩn Học viện Công nghệ Bưu chính Viễn thông (PTIT):

| Chế độ | Đối tượng | Font / Giãn dòng | Đánh số trang & Bìa | Tham khảo & Caption |
| :--- | :--- | :--- | :--- | :--- |
| **`do-an`** | Đồ án tốt nghiệp Đại học | Times New Roman **13 pt** (bảng & Heading 1–3 cùng **13 pt**), giãn dòng `1.2x`, `before/after 3 pt`, thụt dòng `1,0 cm` | Bìa cứng có gáy + Bìa phụ + Hồ sơ hành chính; La Mã (`i..`) ở Mở đầu giấy tờ; **Ả Rập bắt đầu từ `1` tại `LỜI MỞ ĐẦU`** | Đánh số `1.` / `[n]` tăng dần; `Hình X.Y.` (dưới hình), `Bảng X.Y.` (trên bảng), Header/Footer đường đôi |
| **`tieu-luan`** *(mặc định)* | Tiểu luận, bài tập lớn, báo cáo thực hành | Times New Roman **13 pt** (bảng & Heading 1–3 cùng **13 pt**), giãn dòng `1.2x`, `before/after 3 pt`, thụt dòng `1,0 cm` | 1 bìa có khung; nội dung đánh số từ `2` | Đánh số `1.` / `[n]` tăng dần; `Hình X.Y.` (dưới hình), `Bảng X.Y.` (trên bảng) |

> **Bắt buộc đọc trước khi soạn hoặc chỉnh sửa chế độ `do-an`:** [references/ptit-doan-rules.md](references/ptit-doan-rules.md).

---

## 0. Cổng hỏi bắt buộc trước khi tạo hoặc chỉnh sửa báo cáo

**KHÔNG được tạo mới, viết nội dung hay chỉnh sửa file `.docx` trước khi người dùng trả lời (hoặc xác nhận theo gợi ý mặc định).** Hỏi ngắn gọn dưới dạng **đề xuất `(Recommended)`** cho 3 nhóm sau:

1. **Quy định trình bày:** chế độ (`do-an` / `tieu-luan`), cỡ chữ nội dung và bảng (mặc định **`13 pt`**), giãn dòng (`1.2x`), giãn đoạn (`before/after 3 pt`), kiểu đánh số hàng nghìn (`có chấm` hay `không chấm`), giữ nguyên tên chương đã duyệt / `Header/Footer` / `Section Breaks` / ảnh gốc, xuất tệp mới hay ghi đè.
2. **Cấu trúc chương, đề cương và mục lục nội dung *(bắt buộc khi viết mới)*:** đóng vai **giảng viên hướng dẫn nghiêm khắc** — **yêu cầu người dùng cung cấp đề cương rõ ràng và mục lục chi tiết** (các chương, mục `X.Y`, tiểu mục `X.Y.Z`) trước khi viết bất kỳ nội dung nào. Sau khi nhận được, **rà soát và đề xuất chỉnh sửa tên các heading** cho đúng chuẩn (cỡ `13 pt` in đậm đứng, ngắn gọn súc tích, **không có chữ `"và"`, không dấu ngoặc, không chứa từ ngữ/số liệu đặc trưng**, không lạm dụng `Heading 4`, không lặp/chồng chéo ý giữa các chương, không spoil nội dung mục sau, đúng thuật ngữ chuyên ngành Điện tử Viễn thông) và chờ người dùng chốt. *(Chỉ tạm bỏ qua bước này nếu người dùng đang gửi `.docx` có sẵn để sửa lỗi kỹ thuật/văn phong.)*
3. **Thông tin đầu vào / nhận xét cần sửa:**
   - **Khi tạo mới:** thông tin hành chính (tên đề tài, Khoa/Bộ môn, nhóm, danh sách SV + MSV + lớp, GVHD, ngày giao/nộp, bảng từ viết tắt).
   - **Khi chỉnh sửa `.docx` có sẵn:** xác nhận đọc toàn bộ nhận xét nhúng (`word/comments.xml`), tệp nhận xét đi kèm hoặc các vị trí cụ thể cần điều chỉnh.

---

## 1. Dựng `.docx` mới từ Markdown (`scripts/build_report.py`)

```bash
pip install python-docx pyyaml pillow lxml pymupdf
python scripts/build_report.py input.md output.docx --mode do-an
python scripts/build_report.py input.md output.docx --logo assets/ptit-logo.png
```

Mẫu YAML/Markdown: [assets/vi-du-do-an.md](assets/vi-du-do-an.md) (`do-an`, nền [assets/ptit-doan-template.docx](assets/ptit-doan-template.docx)) và [assets/vi-du.md](assets/vi-du.md) (`tieu-luan`).

---

## 2. Chỉnh sửa & Kiểm định đồ án `.docx` có sẵn (`scripts/audit_thesis.py`)

```bash
python scripts/audit_thesis.py bao-cao.docx --export-pdf --fix-layout
```

Quy trình bắt buộc:
1. **Đọc comment nhúng (`word/comments.xml`) và tệp nhận xét đính kèm** — chọn lọc góp ý đúng kỹ thuật, loại bỏ góp ý sai.
2. **Xác nhận ràng buộc trước khi sửa lớn:** bảo toàn tên chương đã duyệt, ảnh gốc người dùng đã chèn, `Header/Footer`, `Section Breaks` và cỡ chữ bảng **`13 pt`**.
3. **Chạy `audit_thesis.py`** để quét tự động:
   - Số lượng comment nhúng, thành phần bắt buộc, số đoạn `Kết luận chương X` (đúng **1 đoạn**) và độ dài `LỜI MỞ ĐẦU` (đúng **1 trang** trên PDF).
   - Văn phong khoa học: `—`/`--`, `(...)` ngoài quy chuẩn, chữ `"đồ án"` trong Chương 1..N, từ ngữ lạ/khẳng định tuyệt đối/sai thuật ngữ (`ngoại tuyến`, `cảm biến sóng mang`, `độ rộng băng thông`...).
   - Tính liên tục số thứ tự công thức `#(X.Y)`, trích dẫn `[n]` tăng dần & quá tải nguồn, caption `Hình/Bảng` thiếu dấu chấm hoặc chưa được dẫn chiếu trong bài.
   - Định dạng bảng (không tô màu nền, viền đen, không hạ `< 13 pt`, `cantSplit`/`tblHeader`/`keepNext`), nhất quán dấu phân cách hàng nghìn, và kích thước ảnh/khoảng trống cuối trang PDF.
4. **Chỉnh sửa an toàn trên XML & đồng bộ mã nguồn:** bảo toàn `<m:oMath>` và `<w:sdt>`. Nếu số liệu/hình/bảng đổi thì cập nhật đồng bộ script Python và cell notebook liên quan.
5. **Kiểm tra trực quan PDF** trước khi bàn giao (xuất qua Word COM hoặc LibreOffice).

---

## 3. Nguyên tắc cốt lõi (chi tiết tại `references/ptit-doan-rules.md`)

- **Bảng, Ảnh & Caption:** bảng không tô màu, viền đen `#000000`, AutoFit hợp lý, giữ **13 pt**; căn chỉnh ảnh và bảng để **tránh thừa quá nhiều dòng trống ở cuối trang** *(ngoại trừ ngắt trang sang section mới)*; caption **13 pt** nghiêng, cuối có dấu `.`; hình/bảng tự vẽ hoặc tự đo **không gắn `[n]`**, còn hình/bảng lấy số liệu từ tài liệu có sẵn **bắt buộc gắn `[n]`**.
- **Công thức:** định dạng OMML Equation; chỉ đánh số `#(X.Y)` cho công thức tổng quát (không đánh số thay số); phân tách Công thức/Bảng/Hình bằng 1–2 đoạn văn.
- **Ngân sách trang nội dung (từ `LỜI MỞ ĐẦU` trở đi):** nhóm **2 thành viên `70–90` trang**; nhóm **3 thành viên `80–100` trang**.
- **Chống spoil & thuật ngữ:** `QUY TẮC ĐẠO ĐỨC` viết tổng quát (không nêu tên SV, số liệu hay công nghệ cụ thể); mỗi chương có đoạn dẫn nhập ngắn; sơ đồ kiến trúc khớp 100% mô tả/bảng tham số/code.
- **Trung thực thực nghiệm:** chia `Train/Val/Test` theo phiên đo hoặc khối thời gian (chống Data Leakage); tách rõ *trên tập dữ liệu đã thu thập* vs *thực nghiệm phần cứng*, *Overall Accuracy* vs *One-vs-Rest Accuracy*, *độ trễ Python tham chiếu* vs *độ trễ trên chip*, *ngưỡng gán nhãn* vs *ngưỡng nền đầu vào*; tuyệt đối không bịa số liệu.
