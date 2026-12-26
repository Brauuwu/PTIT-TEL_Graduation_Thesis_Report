# Bộ Skill Định dạng & Kiểm định Báo cáo / Đồ án PTIT

Bộ kỹ năng hỗ trợ soạn mới từ Markdown (`.md` -> `.docx`) và rà soát, chuẩn hóa file Word (`.docx`) theo chuẩn **Học viện Công nghệ Bưu chính Viễn thông (PTIT)** với 2 chế độ:

1. **`do-an` (Đồ án Tốt nghiệp Đại học — chuẩn hóa thực chiến từ V23 tới V44):**
   - Dựng trên template gốc [ptit-doan-template.docx](ChatGPT/assets/ptit-doan-template.docx): Bìa cứng có gáy sách, Bìa phụ, `BẢN CAM ĐOAN`, `ĐỀ CƯƠNG ĐỒ ÁN TỐT NGHIỆP`, `PHỤ LỤC 1: BẢNG PHÂN CÔNG CÔNG VIỆC`, phần mở đầu đánh số La Mã (`i..`) từ `LỜI CẢM ƠN` tới `QUY TẮC ĐẠO ĐỨC VÀ TRÁCH NHIỆM NGHỀ NGHIỆP`.
   - `LỜI MỞ ĐẦU` (đánh số Ả Rập bắt đầu lại từ `1`, gói gọn đúng **1 trang**), `CHƯƠNG X` có Header/Footer đường đôi, `Times New Roman 13 pt` (bảng & `Heading 1–3` đồng bộ `13 pt`), giãn dòng `1.2x`, giãn cách đoạn `before 3 pt / after 3 pt`, bảng không tô màu/viền đen, `Hình X.Y.` / `Bảng X.Y.` in nghiêng có dấu chấm cuối, công thức OMML đánh số `#(X.Y)`, trích dẫn `[n]` tăng dần.
   - **Cổng hỏi bắt buộc trước khi tạo/sửa:** yêu cầu người dùng xác nhận dưới dạng đề xuất `(Recommended)` về quy định trình bày, danh sách chương/đề mục *(tạm bỏ qua nếu chưa có)*, và thông tin điền báo cáo hoặc nhận xét cần điều chỉnh trong `.docx`.
   - Bộ quy chuẩn đầy đủ tại [references/ptit-doan-rules.md](Claude/references/ptit-doan-rules.md) gồm: chống spoil chéo giữa các phần/chương, chuẩn hóa thuật ngữ chuyên ngành dễ nhầm, tiết chế khẳng định tuyệt đối, đồng bộ sơ đồ–văn bản–code, minh bạch phương pháp/số liệu và quy trình xử lý comment `.docx`.
   - Công cụ **`audit_thesis.py`** kiểm tra tự động: comment nhúng (`word/comments.xml`), `—`/`--`, chú thích `(...)`, từ `"đồ án"` trong Chương 1..N, thuật ngữ lạ/sai/câu tuyệt đối, tính liên tục số công thức `#(X.Y)`, trích dẫn không tăng dần / quá tải nguồn, caption thiếu dấu `.` / chưa được dẫn chiếu / dẫn chiếu mồ côi, nhất quán hàng nghìn, định dạng bảng (màu nền/viền/`< 13 pt`/`cantSplit`/`tblHeader`/`keepNext`), kích thước ảnh và dàn trang PDF.
2. **`tieu-luan` (Tiểu luận / Bài tập lớn / Báo cáo ngắn — mặc định):**
   - Times New Roman `14 pt`, giãn dòng `1.5x`, thụt dòng `1,27 cm`, 1 bìa đóng khung, `Hình n:` / `Bảng n:` liên tục, trích dẫn APA 7.

---

## Cấu trúc thư mục

| Thành phần | Mục đích |
| :--- | :--- |
| **`ChatGPT/`** | Skill chuẩn AgentSkills (`SKILL.md`, `scripts/build_report.py`, `scripts/build_doan.py`, `scripts/audit_thesis.py`, `references/ptit-doan-rules.md`, `assets/` và gói `ptit-report-format-skill-chatgpt.zip`) |
| **`Claude/`** | Skill chuẩn Claude Projects / Claude Code đồng bộ cùng template, scripts, references và gói `ptit-report-format-skill-claude.zip` |
| **`Gemini/`** | Hướng dẫn `gem-instructions.md` cho Gemini Gems |

---

## Cài đặt & Sử dụng nhanh

```bash
pip install python-docx pyyaml pillow lxml pymupdf
```

```bash
# Tạo Đồ án tốt nghiệp PTIT từ Markdown
python ChatGPT/scripts/build_report.py ChatGPT/assets/vi-du-do-an.md output-doan.docx --mode do-an

# Kiểm định & chuẩn hóa bố cục đồ án có sẵn (xuất PDF + fixed docx, giữ nguyên cỡ chữ bảng)
python ChatGPT/scripts/audit_thesis.py bao-cao.docx --fix-layout --export-pdf

# Tạo Tiểu luận / Báo cáo thông thường
python ChatGPT/scripts/build_report.py ChatGPT/assets/vi-du.md output-tieuluan.docx --logo ChatGPT/assets/ptit-logo.png
```
