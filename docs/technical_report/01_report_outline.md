# Đề cương báo cáo

| Chương | Nội dung và trọng tâm |
|---|---|
| 1. Tổng quan | Bài toán, biên công nghệ, mục tiêu, phương pháp khảo sát và kết quả V1 |
| 2. Nhà máy và sơ đồ | Đối chiếu công đoạn Portland công nghệ khô, các dòng liên zone và bảng 7 Line |
| 3. Kiến trúc triển khai | Hợp đồng Model → Asset → Tag, module, HTTP/CLI, dữ liệu và vòng đời |
| 4. Các mô hình và hồ sơ thiết bị | Cân bằng vật liệu, nhiệt và vòng nghiền, nhóm mô hình, giới hạn và sơ đồ tính toán |
| 5. Điều kiện vận hành và giám sát | Ma trận điều kiện, lịch lỗi, conditioning, cảnh báo, Explorer và export |
| 6. Kiểm thử và đánh giá | Nghiệm thu chéo, chuỗi tham chiếu, kết quả chạy lại và khoảng trống xác thực |
| 7. Kết luận và kế thừa | Phần tái sử dụng được, topology chuyên biệt, quy trình thêm plant và lộ trình hiệu chỉnh |
| Phụ lục | API, tài liệu IEEE, truy xuất nguồn và dữ liệu còn thiếu |

Phần PLC/DCS, PID, khởi động liên động cấp nhà máy và truyền thông công nghiệp được gộp vào ranh giới thực thi. Workspace có điều kiện cấp–nhận, trip và lịch sự kiện theo phần mềm nhưng thiếu bộ điều khiển hoặc chuỗi khởi động cấp nhà máy làm căn cứ cho các chương độc lập. Hiệu năng được báo theo thời gian chạy test, chưa có benchmark tải. Các nội dung được bổ sung từ mã gồm update hai pha, vòng đời phiên RAM, ràng buộc topology, provenance tag và phép so sánh hồi quy có dung sai.

V1.1 bổ sung tiểu mục công nghệ theo bốn khu vực, ba ảnh Explorer và các ca so sánh với kịch bản cơ sở. Danh mục thiết bị chuyển ra phụ lục để chương 4 tập trung vào nguyên lý mô hình hóa.
