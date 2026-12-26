---
mode: do-an
title: "Nghiên cứu và triển khai hệ thống giám sát môi trường dựa trên mạng cảm biến không dây"
faculty: "Khoa Viễn thông I"
department: "Bộ môn Tín hiệu Hệ thống"
nhom: "Nhóm 01"
students:
  - name: "Nguyễn Văn A"
    msv: "B22DCVT001"
    class: "D22VTHI01"
  - name: "Trần Thị B"
    msv: "B22DCVT002"
    class: "D22VTVT01"
supervisor: "TS. Nguyễn Văn C"
chair: "PGS.TS. Lê Văn D"
cohort: "2022 – 2026"
major: "Kỹ thuật Điện tử Viễn thông"
system: "Chính quy"
assign_date: "25/09/2026"
submit_date: "15/12/2026"
month_year: "12/2026"
year: "2026"
internship: "Trung tâm Nghiên cứu Công nghệ Truyền thông"
research_reason:
  - "Trong những năm gần đây, các hệ thống Internet vạn vật ngày càng được ứng dụng rộng rãi trong giám sát môi trường và nông nghiệp thông minh nhờ khả năng thu thập dữ liệu liên tục và tự động hóa cảnh báo."
  - "Tuy nhiên, việc vận hành mạng cảm biến không dây trên dải tần dùng chung đặt ra thách thức lớn về độ tin cậy truyền dẫn, tiêu thụ năng lượng và xử lý dữ liệu thời gian thực tại nút biên."
work_breakdown:
  - "Khảo sát tài liệu và tổng quan công nghệ"
  - "Phân tích yêu cầu kỹ thuật hệ thống"
  - "Thiết kế sơ đồ khối phần cứng và truyền thông"
  - "Thiết kế thuật toán xử lý dữ liệu tại biên"
  - "Xây dựng cơ sở dữ liệu thực nghiệm"
  - "Lập trình nhúng và tích hợp cảm biến"
  - "Đo kiểm hiệu năng trong phòng thí nghiệm"
  - "Đánh giá thực địa và viết báo cáo tổng hợp"
outline_refs:
  - "[1] LoRa Alliance, LoRaWAN Specification v1.0.4, Technical Specification, 2020."
  - "[2] I. Goodfellow, Y. Bengio, and A. Courville, Deep Learning, MIT Press, 2016."
abbreviations:
  - ["AI", "Artificial Intelligence", "Trí tuệ nhân tạo"]
  - ["API", "Application Programming Interface", "Giao diện lập trình ứng dụng"]
  - ["IoT", "Internet of Things", "Internet vạn vật"]
  - ["PDR", "Packet Delivery Ratio", "Tỷ lệ giao gói thành công"]
  - ["RSSI", "Received Signal Strength Indicator", "Chỉ số cường độ tín hiệu thu"]
---

# Lời mở đầu

Sự phát triển mạnh mẽ của mạng cảm biến không dây và điện toán biên đã thúc đẩy nhiều ứng dụng giám sát thông minh trong thực tiễn. Tuy nhiên, quá trình truyền dữ liệu trên kênh vô tuyến công suất thấp thường chịu ảnh hưởng của suy hao đa đường và can nhiễu đồng kênh, làm suy giảm độ tin cậy toàn hệ thống.

Đề tài hướng tới mục tiêu nghiên cứu cơ chế truyền dẫn không dây, thiết kế kiến trúc thu thập dữ liệu đa kênh và xây dựng giải pháp tối ưu hóa chất lượng liên kết dựa trên thiết bị nhúng. Đối tượng nghiên cứu tập trung vào nút cảm biến công suất thấp, trạm thu phát trung tâm và mô hình phân tích dữ liệu đo kiểm.

Phương pháp thực hiện kết hợp giữa phân tích lý thuyết, thiết kế hệ thống phần cứng kết hợp phần mềm và thực nghiệm đối chứng ngoài thực địa theo từng phiên đo độc lập để tránh rò rỉ dữ liệu đánh giá. Đóng góp chính gồm bộ dữ liệu thực nghiệm đa điều kiện, kiến trúc phần mềm gọn nhẹ và kết quả đối sánh định lượng giữa phương án đề xuất với cơ chế chuẩn.

Nội dung đồ án được tổ chức thành ba chương: Chương 1 trình bày tổng quan công nghệ và bài toán đặt ra; Chương 2 xây dựng kiến trúc hệ thống và phương pháp đề xuất; Chương 3 trình bày triển khai thực nghiệm, kết quả đo kiểm và đánh giá hiệu năng.

# Chương 1: Tổng quan về mạng cảm biến không dây

## 1.1. Bối cảnh và kiến trúc cơ bản

Mạng IoT (Internet of Things) kết nối hàng loạt thiết bị cảm biến phân tán về máy chủ quản lý thông qua các giao thức truyền dẫn tầm xa công suất thấp [1]. Trong các lần đề cập tiếp theo, thuật ngữ IoT được sử dụng trực tiếp mà không lặp lại phần mở rộng tiếng Anh.

Bảng 1.1. So sánh đặc tính một số chuẩn kết nối phổ biến.
| Công nghệ | Băng tần (MHz) | Tầm phủ (km) | Tốc độ (kbps) |
| :--- | :--- | :--- | :--- |
| Chuẩn A | 433 / 868 | 2–10 | 0,3–50 |
| Chuẩn B | 2400 | 0,05–0,2 | 250–2000 |

## 1.2. Kết luận chương 1

Chương 1 đã hệ thống hóa đặc điểm kỹ thuật của mạng cảm biến không dây, chỉ ra hạn chế suy giảm tỷ lệ giao gói PDR (Packet Delivery Ratio) khi mật độ nút tăng trên kênh dùng chung và xác định rõ bài toán tối ưu chất lượng liên kết cần giải quyết trong Chương 2.

# Chương 2: Thiết kế kiến trúc và phương pháp đề xuất

## 2.1. Kiến trúc hệ thống tổng thể

Kiến trúc đề xuất gồm các nút cảm biến đầu cuối thu thập thông số môi trường và truyền gói tin định kỳ về trạm thu trung tâm. Mô hình đánh giá độ ổn định kênh sử dụng chỉ số cường độ tín hiệu thu RSSI (Received Signal Strength Indicator) kết hợp thống kê lịch sử liên kết theo từng phiên đo độc lập [2].

## 2.2. Kết luận chương 2

Chương 2 đã hoàn thiện thiết kế phần cứng nút đo, phần mềm thu thập dữ liệu theo cấu trúc khung truyền thống nhất và quy trình xử lý chuỗi thời gian tách riêng theo phiên nhằm bảo đảm tính khách quan cho bước thực nghiệm ở Chương 3.

# Chương 3: Triển khai thực nghiệm và đánh giá

## 3.1. Kết quả đo kiểm đối chứng

Dữ liệu thực nghiệm được phân tách nghiêm ngặt theo từng kịch bản và khối thời gian liên tục nhằm loại bỏ rò rỉ dữ liệu giữa tập huấn luyện và tập kiểm thử. Kết quả đánh giá cho thấy phương án đề xuất nâng cao độ ổn định truyền dẫn so với chiến lược mặc định trên cùng điều kiện tải.

## 3.2. Kết luận chương 3

Chương 3 đã hiện thực hóa hoàn chỉnh hệ thống trên phần cứng mục tiêu, xác nhận tính khả thi qua thực nghiệm đối chứng không rò rỉ dữ liệu và làm rõ giới hạn hoạt động của giải pháp khi triển khai thực tế.

# Kết luận

Đồ án đã hoàn thành toàn bộ các mục tiêu đề ra ban đầu, bao gồm xây dựng hệ thống phần cứng hoàn chỉnh, đề xuất mô hình phân tích chất lượng liên kết và kiểm chứng thực nghiệm định lượng. Kết quả thu được cho thấy hướng tiếp cận dựa trên dữ liệu đo kiểm theo phiên mang lại độ tin cậy ổn định và có khả năng mở rộng cho các ứng dụng giám sát phân tán trong thực tế.

# Tài liệu tham khảo

1. LoRa Alliance, *LoRaWAN Specification v1.0.4*, Technical Specification, Beaverton, OR, USA, 2020.
2. I. Goodfellow, Y. Bengio, and A. Courville, *Deep Learning*, MIT Press, Cambridge, MA, USA, 2016.
