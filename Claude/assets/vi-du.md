---
khoa: Công nghệ thông tin
loai_tai_lieu: Tiểu luận
mon: Điện toán đám mây
de_tai: Mở rộng theo chiều ngang trên Amazon Web Services
lop: D23CQCN01-B
nhom: "04"
giang_vien: ThS Nguyễn Văn A
dia_diem: Hà Nội
thoi_gian: Tháng 11/2026
thanh_vien:
  - [Nguyễn Thị A, AAAA, Nhóm trưởng]
  - [Đỗ Văn B, BBBB, ""]
  - [Phạm Thị C, CCCC, ""]
viet_tat:
  - [EC2, Elastic Compute Cloud]
  - [AWS, Amazon Web Services]
  - [VPC, Virtual Private Cloud]
---

# Lời mở đầu {-}

Đây là đoạn văn mẫu dùng để kiểm tra định dạng: căn đều hai bên, thụt đầu dòng 1,27 cm, giãn dòng 1,5 và khoảng cách đoạn 6 pt. Theo **Amazon Web Services** (2023), điện toán đám mây giúp doanh nghiệp *chuyển chi phí cố định thành chi phí biến đổi*.

# Tổng quan về hệ thống website

## Vai trò của website đối với doanh nghiệp

Website là kênh giao tiếp chính giữa doanh nghiệp và khách hàng. Các lợi ích chính gồm:

- Tiếp cận khách hàng 24/7
- Giảm chi phí vận hành
  - Tự động hoá bán hàng
  - Giảm nhân sự trực
- Xây dựng thương hiệu

### Khả năng chịu tải

#### Định nghĩa khả năng chịu tải

Khả năng chịu tải là số lượng yêu cầu đồng thời mà hệ thống xử lý được trong ngưỡng thời gian phản hồi cho phép.

Các bước đánh giá:

1. Xác định chỉ số đo
2. Thiết kế kịch bản kiểm thử
   1. Kịch bản tải tăng dần
   2. Kịch bản tải đột biến
3. Phân tích kết quả

![Mô hình website trên máy chủ VPS](ptit-logo.png)

# Mở rộng theo chiều ngang

## So sánh hai phương pháp mở rộng

Bảng: So sánh mở rộng theo chiều ngang và chiều dọc
| Tiêu chí | Chiều ngang | Chiều dọc |
|---|---|---|
| Cách thức | Thêm máy chủ | Nâng cấp máy chủ |
| Giới hạn | Gần như không giới hạn | Giới hạn phần cứng |

Kết quả cho thấy mở rộng theo chiều ngang phù hợp hơn với hệ thống có tải biến động.

# Tài liệu tham khảo

- Wittig, A., & Wittig, M. (2023). *Amazon Web Services in action* (3rd ed.). Manning.
- Amazon Web Services. (2023). *Overview of Amazon Web Services*. https://docs.aws.amazon.com/whitepapers/latest/aws-overview/
- Bondi, A. B. (2000). Characteristics of scalability and their impact on performance. *Proceedings of the 2nd International Workshop on Software and Performance*, 195–203.
