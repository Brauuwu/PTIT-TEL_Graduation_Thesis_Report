# Quy chuẩn Đồ án Tốt nghiệp PTIT, Văn phong Khoa học & Kiểm định

Tài liệu này quy định chuẩn trình bày, biên tập, rà soát nhận xét và kiểm định học thuật cho chế độ **`do-an`** (*Đồ án tốt nghiệp Đại học*, Học viện Công nghệ Bưu chính Viễn thông), **áp dụng chung cho mọi lĩnh vực trong ngành Điện tử Viễn thông** (vô tuyến/RF/anten, thông tin quang, xử lý tín hiệu số DSP, vi điện tử/FPGA, hệ thống nhúng, mạng truyền thông, IoT và học máy tại biên).

> **Áp dụng cho `tieu-luan`:** Chế độ `tieu-luan` **đồng bộ cùng quy cách trình bày như `do-an`** (`Times New Roman 13 pt` kể cả bảng và `Heading 1–3`, giãn dòng `1.2x`, `before/after 3 pt`, thụt đầu dòng `1,0 cm`, lề Trái `3 cm` / Phải-Trên-Dưới `2 cm`, `Hình X.Y.` dưới hình / `Bảng X.Y.` trên bảng, đánh số `1.` / `[n]` tăng dần, cùng toàn bộ quy tắc ở **Mục 3** và **Mục 4**), chỉ gọn hơn ở phần bìa/hành chính (1 bìa có khung, không cần gáy sách hay hồ sơ đề cương).

---

## 1. Cấu trúc tổng thể, Đánh số trang & Phân vai các phần

| Phần | Nội dung bắt buộc | Đánh số trang | Header phải |
| :--- | :--- | :--- | :--- |
| **Bìa & Bìa phụ** | Gáy sách (bìa cứng), Học viện, Khoa, Đường kẻ ngang, Logo PTIT, `ĐỒ ÁN TỐT NGHIỆP ĐẠI HỌC`, Tên đề tài, Bảng SV & GVHD, `Hà Nội, Tháng MM/YYYY` | Không đánh số | Không có |
| **Hồ sơ hành chính** | `BẢN CAM ĐOAN` (Turnitin + chữ ký), `ĐỀ CƯƠNG ĐỒ ÁN TỐT NGHIỆP`, `PHỤ LỤC 1: BẢNG PHÂN CÔNG CÔNG VIỆC` | Không đánh số | Không có |
| **Mở đầu (Front Matter)** | `LỜI CẢM ƠN`, `MỤC LỤC`, `DANH MỤC HÌNH VẼ`, `DANH MỤC BẢNG BIỂU`, `THUẬT NGỮ VIẾT TẮT`, `QUY TẮC ĐẠO ĐỨC VÀ TRÁCH NHIỆM NGHỀ NGHIỆP` | La Mã thường (`i, ii, iii...`), bắt đầu từ `i` tại `LỜI CẢM ƠN` | Tên mục tương ứng |
| **Nội dung chính** | `LỜI MỞ ĐẦU` (bắt buộc đúng **1 trang**), `CHƯƠNG 1` .. `CHƯƠNG N`, `KẾT LUẬN`, `TÀI LIỆU THAM KHẢO` | Ả Rập (`1, 2, 3...`), **bắt đầu lại từ `1` tại `LỜI MỞ ĐẦU`** | `Lời mở đầu` / `Chương X: ...` / `Kết luận` / `Tài liệu tham khảo` |

### Quy tắc phân vai & chống spoil chéo giữa các phần
- **`QUY TẮC ĐẠO ĐỨC VÀ TRÁCH NHIỆM NGHỀ NGHIỆP`:** viết ở mức nguyên tắc chung (nhấn mạnh *nghiên cứu, tác động, cộng đồng, xã hội*). **Không nêu tên sinh viên**, **không spoil số liệu**, và **không nhắc tên công nghệ/phần cứng/giao thức cụ thể** của phần triển khai. Nếu đã có bản chuẩn được Khoa/Bộ môn duyệt thì không tự ý sửa khi biên tập kỹ thuật.
- **`LỜI MỞ ĐẦU`:** gói gọn **đúng 1 trang A4** (khoảng 350–450 từ, gồm bối cảnh/vấn đề, mục tiêu, phạm vi, phương pháp, đóng góp và bố cục các chương). Không đưa trước số liệu kết quả thực nghiệm chi tiết.
- **Đoạn dẫn nhập đầu mỗi chương:** sau tiêu đề `CHƯƠNG X: ...` luôn có 1 đoạn ngắn 3–4 dòng giới thiệu mục tiêu và cấu trúc chương trước khi vào mục `X.1`.
- **Chống spoil & tránh lặp giữa các chương:**
  - Mục trước / Chương trước **không spoil trước** số liệu kết quả, hình vẽ hay kết luận của mục sau / chương sau.
  - Chương cơ sở/thiết kế (thường Chương 2) giữ nguyên lý, công thức đặc trưng, thiết kế phần cứng/phần mềm và nguyên tắc kịch bản; Chương thực nghiệm (thường Chương 3) tập trung cấu hình thực dùng, số tham số, sơ đồ bố trí đo thực tế và kết quả — **tránh lặp lại nguyên văn** sơ đồ thực địa và bảng thông số đo giữa hai chương.
  - Rút gọn mô tả chi tiết lập trình nội bộ (tên biến cục bộ, mutex, regex, thao tác giao diện web) — giữ thông số ảnh hưởng trực tiếp tới khả năng tái lập, phần còn lại đưa xuống Phụ lục nếu cần.
- **`Kết luận chương X` vs `KẾT LUẬN` cuối:** mỗi chương kết thúc bằng **đúng 1 đoạn văn duy nhất**. Phân vai rõ: `Kết luận chương` tóm tắt việc triển khai và phát hiện chính của chương rồi dẫn chuyển; `KẾT LUẬN` cuối tổng hợp kết quả, hạn chế và hướng phát triển (tránh chép nguyên xi toàn bộ câu chữ giống nhau).
- **Ngân sách trang nội dung (tính từ trang `LỜI MỞ ĐẦU` trở đi):**
  - Nhóm **2 thành viên:** **`70–90` trang**.
  - Nhóm **3 thành viên:** **`80–100` trang**.
  - Luôn giữ các tiểu mục cân đối, không quá sơ sài và không lan man.
- **Bảo toàn cấu trúc bản đã duyệt:** khi chỉnh sửa `.docx` có sẵn, **giữ nguyên tên chương đã duyệt**, **Header/Footer**, và **Section Breaks** trừ khi người dùng yêu cầu đổi rõ ràng.

---

## 2. Định dạng trang, Font chữ & Style Word

- **Khổ giấy & lề:** A4 (`21,0 × 29,7 cm`); Trái `3,0 cm`, Phải `2,0 cm`, Trên `2,0 cm`, Dưới `2,0 cm`.
- **Khung bìa:** Viền đôi, bảng **gáy sách** đứng dọc lề trái ở bìa cứng ngoài (`NHÓM X: HỌ TÊN SV — TÊN ĐỀ TÀI`); bìa phụ bỏ gáy sách.
- **Font mặc định:** `Times New Roman` toàn bộ văn bản.
- **Văn bản nội dung (`Normal`):**
  - Cỡ chữ: **13 pt** (`w:sz="26"`).
  - Giãn dòng: **1.2x** (`w:line="288"`, `w:lineRule="auto"`), giãn cách đoạn **`before=3 pt`** (`w:before="60"`) và **`after=3 pt`** (`w:after="60"`).
  - Căn đều hai bên (`justify` / `both`), mọi đoạn văn thường in đứng bắt buộc **thụt đầu dòng `1,0 cm`** (`w:firstLine="567"`).
  - **Hạn chế lạm dụng bullet (gạch đầu dòng):** ưu tiên trình bày thành đoạn văn hoàn chỉnh, mạch lạc; chỉ dùng bullet khi thật sự cần liệt kê các mục ngắn song song. Danh sách gạch đầu dòng (nếu dùng) đồng bộ cỡ chữ **13 pt**.
  - Các dòng tiêu đề ý nhỏ **in đậm** trong văn bản (không phải Heading) **không thụt đầu dòng** (`firstLine = 0`).
- **Hệ thống đề mục (`Heading1`, `Heading2`, `Heading3`):**
  - Cùng cỡ chữ **13 pt**, **in đậm đứng** (không nghiêng), không lạm dụng `Heading 4` làm rối Mục lục.
  - **Quy tắc đặt tên đề mục:** ngắn gọn, súc tích; **không được xuất hiện chữ `"và"`**, **không dùng các dấu ngoặc** (`()`, `[]`), và **không chứa từ ngữ thể hiện đặc trưng/số liệu cụ thể** (con số định lượng, đơn vị đo, kết quả so sánh).
  - `Heading1`: `CHƯƠNG X: TÊN CHƯƠNG` (in hoa, căn giữa, ngắt section để Header phải cập nhật tên chương).
  - `Heading2`: `X.Y. Tên mục`; `Heading3`: `X.Y.Z. Tên tiểu mục`.
- **Header & Footer (từ `LỜI CẢM ƠN` trở đi):** bảng 2 cột không viền bao ngoài, chỉ kẻ **đường đôi** cạnh dưới Header và cạnh trên Footer; chữ 12 pt đậm nghiêng.

---

## 3. Bảng biểu, Hình vẽ, Công thức & Trích dẫn chéo

### 3.1. Bảng biểu
- **Giữ cỡ chữ nội dung bảng `13 pt`** — không tự ý hạ xuống `12 pt` để ép vừa trang (nếu người dùng đã chỉnh 13 pt phải bảo toàn).
- **Không tô màu nền** cho ô/tiêu đề bảng dữ liệu; **khung viền mặc định màu đen `#000000`** nét chuẩn.
- Dùng chế độ **AutoFit hợp lý** (không chỉ cứng *AutoFit to Window* nếu làm cột hẹp lệch). Tránh gộp cột (`colspan`) sai khiến tiêu đề con lệch sang trái.
- Bật `cantSplit` cho mọi hàng, `tblHeader` cho hàng tiêu đề, và `keepNext` cho các hàng `0 .. N-2` (bảng `<= 18` hàng) để gói gọn bảng trên **1 trang**.
- **Không tạo bảng tóm tắt trùng lặp** số liệu đã có trong bảng chi tiết.
- Tiêu đề cột ngắn gọn, không chứa ký tự đặc biệt thừa; chỉ dùng ngoặc đơn ghi **đơn vị ở hàng tiêu đề cột** như `PDR (%)`, `RSSI (dBm)`, `Tần số (GHz)`, `Độ trễ (ms)`, `Công suất (mW)`, `BER`, `Kích thước (Byte)` — không nhét giải thích dài dòng trong ô nội dung.

### 3.2. Caption Hình và Bảng
- Dùng riêng style `Hình` và `Bảng` (**`13 pt`**, **in nghiêng**, căn giữa) để Word tự cập nhật Danh mục (`TOC \h \z \t "Hình,1"` và `Bảng,1`).
- **Thống nhất kiểu chữ caption:** mặc định chỉ **in nghiêng, không in đậm** (chỉ bold tiền tố `Hình X.Y.` nếu template Khoa bắt buộc).
- `Hình X.Y. Tên hình.` đặt **dưới hình**; `Bảng X.Y. Tên bảng.` đặt **trên bảng** (`keepNext`).
- **Cuối caption luôn có dấu chấm `.`**, viết ngắn gọn tránh xuống dòng, **không chèn chú thích `(...)`**, dùng chữ *"các"* thay vì ghi số lượng cụ thể dễ sai lệch (ví dụ *"Các tham số cấu hình..."*).
- **Hình ảnh và Bảng biểu tự thực hiện** (tự vẽ, tự chụp, tự đo/tổng hợp): **không gắn trích dẫn `[n]`** ở caption. Nếu hình ảnh hoặc bảng **lấy lại hoặc sử dụng số liệu từ một tài liệu có sẵn**, **bắt buộc phải gắn trích dẫn `[n]`** đúng của tài liệu nguồn đó trong caption.

### 3.3. Hình vẽ, Sơ đồ & Biểu đồ
- **Tránh thừa quá nhiều dòng trống ở cuối trang:** căn chỉnh kích thước ảnh và bảng hợp lý (scale ảnh, bố trí lại vị trí đoạn dẫn hoặc `keepNext`) để mỗi trang được lấp đầy cân đối, **ngoại trừ trường hợp ngắt trang sang section mới** (không can thiệp phá vỡ `Section Breaks`).
- Phóng đủ lớn (`10–15 cm` ngang với biểu đồ nhiều nhãn), giữ đúng tỷ lệ gốc, khống chế chiều cao (`<= 12–13 cm` với sơ đồ dọc) để không bị đẩy sang trang sau làm trống nửa trang trước.
- Sơ đồ kiến trúc (`drawio` / vector): cỡ chữ tương đương **24–30 px**, ô thoáng cách nhau rõ ràng, mũi tên **không xuyên hộp / không đè chữ**, không chú thích rườm rà.
- Biểu đồ kết quả (`matplotlib` / notebook): bỏ tiêu đề tổng thừa hoặc đánh giá trước kết quả trong plot; **đồng bộ ngôn ngữ tiếng Việt** và **dấu thập phân `,`** giữa biểu đồ và văn bản báo cáo.
- **Không chèn ảnh chụp màn hình code dài** làm loãng Danh mục hình vẽ (ưu tiên tóm lược dạng khối mã nguồn gọn hoặc đưa xuống Phụ lục).
- **Khớp tuyệt đối sơ đồ ↔ văn bản ↔ bảng ↔ mã nguồn/mạch thiết kế:** mọi khối chức năng (mạch phần cứng, anten, bộ lọc, khối DSP, FPGA, giao thức truyền thông hay lớp mạng nơ-ron), thông số cấu hình và số tham số trên hình phải khớp 100% với mô tả văn bản và kết quả thực tế.
- **Mọi Hình và Bảng đều phải có dẫn chiếu rõ ràng trong văn bản** (ví dụ *"như minh họa trên Hình 2.4"*). Không để hình/bảng mồ côi.

### 3.4. Công thức toán (`OMML Equation`)
- **Mọi công thức, phép toán, biến số và hàm** (kể cả ký hiệu nội tuyến quan trọng) phải định dạng bằng **Word Equation (`<m:oMath>`)**, không để chữ phẳng kiểu `x_i^t`.
- Đánh số bên phải theo chương bằng cú pháp **`#(X.Y)`** trong Equation.
- **Chỉ đánh số công thức lý thuyết/tổng quát**; các dòng **thay số tính toán cụ thể không đánh số**.
- Không gộp hai biểu thức độc lập lên 1 dòng; không đặt chỉ số dưới (*subscript*) quá dài; **kiểm tra liên tục dãy `(X.1)..(X.n)`** không khuyết số (tránh lỗi kiểu `(1.8)` nhảy `(1.10)` khuyết `(1.9)`).
- **Phân tách Công thức, phép tính, Bảng và Hình** bằng 1–2 đoạn văn dẫn giải hoặc nhận xét — không đặt dính liền nhau.
- Giữ thống nhất tên biến và ký hiệu giữa các chương; kiểm tra kỹ chỉ số tổng và điều kiện ràng buộc (ví dụ $\sum_{g}\sum_{f} x_{i,g,f}^{\tau} \le 1$, không nhầm sang $\sum_f = 1$ với mọi $g$).

### 3.5. Trích dẫn chéo (`Cross-citation`) & Tài liệu tham khảo
- Định dạng đánh số `1.` / `[n]` (hanging indent `0,75 cm` / `426 dxa`).
- Khi nhiều trích dẫn liền nhau trong cùng cặp ngoặc, **luôn xếp tăng dần** (dùng `[2, 5]`, cấm `[5, 2]`).
- Kiểm tra chặt **mỗi `[n]` khớp đúng tài liệu nguồn** trong Danh mục TLTK; **không lạm dụng 1 nguồn duy nhất** cho nhiều công nghệ/ý khác nhau (ưu tiên `<= 2` lần trích/nguồn khi có nguồn chuyên biệt thay thế).
- Tuyệt đối không bịa tài liệu tham khảo; không ghi chữ *"bài báo gốc"* nếu đã diễn đạt thành nội dung lý thuyết tự nhiên kèm trích dẫn chuẩn (hoặc phân định rõ nguồn tham khảo).

---

## 4. Văn phong Khoa học, Thuật ngữ, Con số & Trung thực Dữ liệu

### 4.1. Quy tắc câu chữ & ngoặc đơn
1. **Không dùng dấu gạch ngang dài (`—`, `--`)** trong văn xuôi hay ô bảng; thay bằng dấu phẩy, chấm phẩy hoặc tách câu rõ ràng.
2. **Hạn chế tối đa chú thích ngoặc đơn `(...)`**: chỉ cho phép cho:
   - Giải thích **lần đầu xuất hiện** (tính từ Chương 1) của từ viết tắt thật sự, ví dụ `IoT (Internet of Things)`. Từ lần sau chỉ viết `IoT`. Không mở rộng lại ở các dòng in đậm đã giải thích, và bỏ qua các từ bán viết tắt.
   - Số hiệu công thức `(X.Y)`, trích dẫn `[n]`, hoặc đơn vị ở tiêu đề cột bảng `(%)`, `(dBm)`.
3. **Bảng `THUẬT NGỮ VIẾT TẮT`:** 3 cột chuẩn `Từ viết tắt | Tiếng Anh | Tiếng Việt`, xếp ABC. **Chỉ đưa các từ viết tắt thật sự** (`AI`, `API`, `CNN`, `CRC`, `MCU`...); không đưa thuật ngữ nguyên dạng (`Z-score`, `FlatBuffer`, `Softmax`, `ReLU`).
4. **Từ `"đồ án"`:** chỉ dùng từ `LỜI MỞ ĐẦU` trở về trước; trong Chương 1–N dùng *"nghiên cứu này"*, *"hệ thống"*, *"mục này"*.
5. **Hạn chế song ngữ tràn lan & câu quá dài:** nếu thuật ngữ tiếng Việt đã phổ biến thì dùng thẳng tiếng Việt; thuật ngữ chưa phổ biến thì giữ tiếng Anh. Tách nhỏ câu gộp 3–4 tiêu chí đánh giá thành các câu ngắn rành mạch.
6. **Quy ước con số & đơn vị:**
   - **Thống nhất 1 kiểu phân cách hàng nghìn** trong toàn bộ báo cáo (không trộn lẫn kiểu `10.000` và `10000`); số thập phân tiếng Việt dùng **dấu phẩy `,`** (`88,5%`, `0,31`).
   - Quy đổi đơn vị tránh số quá lớn khi phù hợp (`byte` hàng nghìn → `KB`, `μs` hàng nghìn → `ms`).

### 4.2. Thuật ngữ kỹ thuật dễ nhầm & tiết chế khẳng định tuyệt đối

| Tránh dùng | Nên dùng / Lưu ý |
| :--- | :--- |
| `ngoại tuyến` (trong *"đánh giá ngoại tuyến"*) | `trên tập dữ liệu đã thu thập` / `trên nhật ký thực nghiệm` |
| `độ chính xác số học tuyệt đối` (nói về float32) | `độ chính xác số học của định dạng dấu phẩy động 32 bit` |
| `khẳng định`, `triệt tiêu hoàn toàn`, `khắc phục xung đột` | Diễn đạt dè dặt, gắn điều kiện và phạm vi đo thực tế |
| `nghiệm thu kết quả thực nghiệm` | `đánh giá kết quả thực nghiệm` |
| `cảm biến sóng mang` (CSMA/CA) | `cảm nhận sóng mang` |
| `độ rộng băng thông` | `băng thông kênh` hoặc `độ rộng băng tần` |
| `công suất thu âm hàng trăm dBm` / `cường độ RSSI` | `cường độ tín hiệu thu (RSSI)` hoặc `chỉ số RSSI` (không gọi là công suất phát) |
| `các kênh tần số con` (khi không chia kênh con) | `các kênh tần số` |
| `mạng hồi tiếp có cổng` (GRU) | `đơn vị hồi tiếp có cổng` |
| `lượng tử hóa` (khi chỉ xuất float32 sang mảng C) | `chuyển mô hình sang mảng hằng số C` (chỉ gọi lượng tử hóa khi giảm bit như `float32 → int8`) |
| `kiến trúc` (khi đã huấn luyện xong) | `mô hình` (chỉ dùng *"kiến trúc"* khi nói cấu trúc chưa huấn luyện) |
| `NP-đầy đủ` (cho bài toán tối ưu) | `NP-khó` (dùng `NP-đầy đủ` cho dạng bài toán quyết định có quy dẫn) |
| `thu nhận đồng thời không bỏ lỡ gói` (khi chưa chứng minh) | `hỗ trợ thu đa kênh` kèm thảo luận giới hạn bus/phần cứng |
| `đối chứng công bằng` (khi so với mốc biết trước dữ liệu) | `để lập mốc so sánh` |
| `nạp lại thanh ghi thu phát` | `cấu hình lại bộ thu phát khi chuyển kênh` |
| `tỷ số tín hiệu trên tạp âm` lẫn `... trên nhiễu` | Thống nhất **1 cách gọi duy nhất** toàn bài |
| `chọn kênh tối ưu` (cho quy tắc kinh nghiệm hậu kiểm) | `chọn kênh theo quy tắc kinh nghiệm` / `điểm số tổ hợp` |

  - **Nhất quán giữa các lớp/giao thức/phần cứng:** phân biệt rõ vai trò từng tầng trong hệ thống (ví dụ tầng vật lý/chuyển tiếp gói với tầng MAC/máy chủ mạng, hoặc khối tương tự/RF với khối số/FPGA), không gộp nhầm chức năng khi mô tả.
  - **Lưu ý thuật ngữ cho các lĩnh vực khác trong ngành Điện tử – Viễn thông:**
    - *Vô tuyến / RF / Anten:* dùng đúng *"hệ số phản xạ"* (`S11`), *"độ lợi anten"* (`Gain`), *"tổn hao đường truyền"* (`Path Loss`), *"băng thông trở kháng"*; không nhầm *"công suất phát"* với *"cường độ tín hiệu thu"*.
    - *Thông tin quang:* dùng *"suy hao sợi quang"* (`dB/km`), *"tán sắc sắc thể"*, *"tỷ lệ lỗi bit"* (`BER`), *"công suất quang thu"*; tránh gọi *"tốc độ truyền"* là *"băng thông"*.
    - *Xử lý tín hiệu số (DSP):* phân biệt *"tần số lấy mẫu"* với *"tốc độ ký hiệu"*, *"biến đổi Fourier nhanh"* (`FFT`), *"lọc thông thấp / thông dải"*; không dùng *"nhiễu"* lẫn lộn với *"tạp âm"* trong cùng báo cáo.
    - *Vi điện tử / FPGA / Nhúng:* dùng *"vi điều khiển"* (`MCU`) hoặc *"vi mạch lập trình được"* (`FPGA`), không gọi chung là *"vi xử lý"*; dùng *"tài nguyên phần tử logic"* (`LUT/FF`), *"bộ nhớ tĩnh"* (`SRAM`), *"chu kỳ xung nhịp"*, *"độ trễ thực thi"*.
    - *Mạng truyền thông:* phân biệt rõ *"thông lượng"* (`throughput`) với *"tốc độ dữ liệu"* (`data rate`), *"độ trễ đầu cuối"* với *"thời gian truyền gói"*, *"chuyển mạch gói"* với *"chuyển mạch kênh"*.

### 4.3. Trung thực thực nghiệm & Minh bạch nguồn gốc số liệu
- **Chống rò rỉ dữ liệu (Data Leakage):** dữ liệu chuỗi thời gian / đo kiểm phải chia `Train/Val/Test` **theo phiên đo, kịch bản độc lập hoặc khối thời gian nối tiếp**, tuyệt đối không trộn ngẫu nhiên các cửa sổ trượt chồng lấp.
- **Minh bạch nguồn gốc mọi con số và giả định:**
  - Phân biệt rõ **mô phỏng / phát lại dữ liệu đã thu thập** với **thực nghiệm vòng kín trên phần cứng**.
  - Phân biệt **chỉ số kinh nghiệm / hàm mục tiêu tổ hợp** (khi kết hợp hai đại lượng khác đơn vị như `dBm` và `dB`, nêu rõ công thức, trọng số và đại lượng nào chi phối) — không gọi là một đại lượng vật lý đồng nhất.
  - Phân biệt **giá trị đánh dấu/phạt ở bước xử lý** (nếu có) với **ngưỡng nền đầu vào mô hình/hệ thống**.
  - Phân biệt **`Overall Accuracy`** (toàn mô hình đa lớp) với **`One-vs-Rest Accuracy`** (nhị phân từng lớp), không đánh đồng hai con số.
  - Phân biệt **độ trễ tham chiếu trên máy chủ Python** với **độ trễ thực đo trên vi điều khiển** (không suy diễn trực tiếp thứ tự nhanh/chậm giữa các mô hình phức tạp từ Python sang C++ nhúng).
  - Nêu rõ nguồn **ghép nhãn từ phiên đo tách biệt**, **khác khung giờ đo** (không quy toàn bộ chênh lệch cho riêng thuật toán), và giải thích công thức tính mọi số lượng mẫu dẫn xuất (ví dụ số chuỗi nhân số cửa sổ).
  - Mọi tuyên bố so sánh năng lượng/độ trễ cần nguồn đo hoặc viết dè dặt; nêu rõ các hướng cần **ablation study** khi thêm đặc trưng mới.
- **Tuyệt đối không bịa số liệu**, không làm đẹp/mịn hóa đường cong thực nghiệm, báo cáo trung thực kể cả khi hiệu năng giảm hoặc kém hơn kỳ vọng.

---

## 5. Quy trình bắt buộc trước khi tạo hoặc chỉnh sửa `.docx`

1. **Hỏi xác nhận dưới dạng đề xuất `(Recommended)` trước khi thực thi** *(không tự ý gen hoặc sửa file khi chưa có phản hồi)*:
   - **Quy định trình bày:** chế độ (`do-an` / `tieu-luan`), cỡ chữ nội dung và bảng (`13 pt`), giãn dòng (`1.2x`), giãn đoạn (`before/after 3 pt`), quy ước hàng nghìn, giữ nguyên ảnh gốc / `Header/Footer` / `Section Breaks` / tên chương đã duyệt, xuất bản mới hay ghi đè.
   - **Cấu trúc chương, đề cương và mục lục nội dung *(vai trò giảng viên hướng dẫn nghiêm khắc)*:** **bắt buộc yêu cầu người dùng nộp đề cương rõ ràng và mục lục chi tiết** (các chương, mục `X.Y`, tiểu mục `X.Y.Z`) trước khi tiến hành viết. Rà soát và **đề xuất chỉnh sửa tên các heading** cho đúng chuẩn (in đậm đứng `13 pt`, súc tích, **không có chữ `"và"`, không dấu ngoặc, không chứa từ ngữ/số liệu đặc trưng**, không lạm dụng `Heading 4`, không chồng chéo giữa các chương, không spoil kết quả mục sau, chuẩn thuật ngữ) rồi chờ người dùng duyệt. *(Chỉ tạm bỏ qua nếu chỉ chỉnh sửa văn phong/lỗi kỹ thuật trên file `.docx` đã duyệt cấu trúc.)*
   - **Thông tin điền báo cáo hoặc nhận xét cần sửa:** thu thập thông tin hành chính cần điền (nếu tạo mới) hoặc yêu cầu cung cấp/xác nhận nhận xét trong `.docx` (`word/comments.xml`) và các vị trí cần điều chỉnh (nếu chỉnh sửa).
2. **Khảo sát & đọc nhận xét:** kiểm tra toàn bộ comment nhúng (`word/comments.xml`) và tệp nhận xét đi kèm; **chọn lọc góp ý đúng về kỹ thuật, loại bỏ góp ý sai hoặc không phù hợp**.
3. **Đồng bộ nguồn dữ liệu:** đối chiếu mã nguồn, script vẽ hình và notebook trước khi sửa số liệu/bảng/sơ đồ. Nếu hình hoặc bảng thay đổi số liệu thì **cập nhật đồng bộ script Python và cell notebook** liên quan.
4. **Chỉnh sửa an toàn trên XML:** bảo toàn `<m:oMath>`, `<w:sdt>`, `Header/Footer`, `Section Breaks` và cỡ chữ bảng `13 pt`.
5. **Kiểm định tự động & trực quan PDF:** chạy `audit_thesis.py --export-pdf` (kèm `--fix-layout` nếu cần chuẩn hóa `cantSplit/tblHeader/keepNext`), mở PDF hoặc render ảnh để kiểm tra:
   - `LỜI MỞ ĐẦU` đúng **1 trang**;
   - Không có bảng bị tách đôi / tô màu sai / mất cỡ chữ `13 pt`;
   - Không có hình mờ, vỡ chữ, sai kiến trúc hoặc thừa quá nhiều dòng trống cuối trang;
   - Số thứ tự công thức, hình, bảng và trích dẫn `[n]` liên tục, khớp đúng vị trí.
