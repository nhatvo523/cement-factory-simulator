# Bàn giao nguồn dữ liệu simulator cho Edge

Simulator cung cấp endpoint đọc dữ liệu, mapping, catalog và quy ước chất lượng. Agent phía Edge tự triển khai bộ thu, Node-RED nếu dùng, TDengine và Grafana. Hai Edge thu từ hai nhà máy riêng. Mỗi Edge tự vận hành TDengine của mình.

Gửi nguyên thư mục này. Các link trỏ ra ngoài thư mục chỉ dùng để đối chiếu mã nguồn khi có repo simulator. Agent Edge dùng tài liệu và JSON trong thư mục này để cấu hình nguồn.

## Tài liệu và mapping

- [Địa chỉ hai Factory đã triển khai trên VPS FactoriX](VPS-Factory-Endpoints.md). Edge chạy trên VPS dùng bảng này và mạng `factorix-demo-lan`.
- [Kết nối PLC](PLC-Edge-Client.md) và bốn JSON mapping cho S7comm, Modbus TCP, MC và SLMP. Demo 01 Modbus dùng profile Demo 01 trong [s7comm.json](s7comm.json).
- [Kết nối MQTT và OPC UA](MQTT-OPCUA-Edge-Client.md), [mapping topic thiết bị](equipment-topics.json) và [catalog telemetry](equipment_tags.json). Hai JSON là bản sao nguồn simulator tại thời điểm bàn giao. Dùng cùng phiên bản mapping với simulator đang chạy.
- [Cấu trúc nhà máy và thiết kế TDengine đề xuất](Factory-TDengine-Design.md). Agent phía Edge quyết định phiên bản, thời hạn lưu, migration, thông tin kết nối nội bộ và tự tạo schema.
- [Thiết kế dashboard Grafana](Dashboard-Design.md). Agent phía Edge triển khai dashboard theo datasource từng nhà máy và phạm vi telemetry thực tế.

## Kết nối trên VPS

Factory 01 và Factory 02 chạy trên cùng VPS. Gắn collector của từng Edge vào mạng Docker external `factorix-demo-lan`, rồi dùng `factory-01` hoặc `factory-02` theo [bảng endpoint VPS](VPS-Factory-Endpoints.md). Mỗi Factory chạy MQTT và OPC UA riêng. Web UI dùng cổng loopback VPS 8085 và 8086, truy cập từ máy cá nhân bằng SSH tunnel.


## Thông tin cần xác nhận

**Phía simulator cấp cho agent Edge**

1. Xác nhận collector phân giải được hostname của Factory và đọc được dữ liệu qua cổng Docker tương ứng từ chính container Edge.
2. Nhà máy và phạm vi nguồn đã bật cho mỗi Edge. Xác nhận Edge 01 đọc Demo 01, Edge 02 đọc Demo 02 và có dữ liệu live trong phiên thử. Nếu ghim một phiên cụ thể, nêu endpoint nào được ghim.
3. Quyền truy cập và điều kiện mạng nếu khác cấu hình demo. Cấp thông tin xác thực qua kênh riêng nếu deployment yêu cầu.

Thông tin kết nối cấp theo từng endpoint gồm `edge_id | factory_id | protocol | IP/DNS | cổng kết nối | profile/prefix/namespace | quyền truy cập`. Cổng kết nối của collector là cổng nội bộ Docker. Dùng `CementFactory01` và `CementFactory02` làm factory_id; prefix MQTT lần lượt là `FactorixCement/HCM/CementFactory01` và `FactorixCement/HCM/CementFactory02`. Các mã demo-01/demo-02 vẫn nhận diện profile PLC. Cấu trúc mới chưa triển khai lên VPS.

**Agent phía Edge xác nhận và tự cấu hình**

1. Protocol và endpoint chính cho từng nhóm điểm trùng. Ví dụ Edge 01 chọn S7comm hoặc Modbus TCP cho nhóm Z01. Edge 02 chọn S7comm hoặc MC cho Z02. Với các điểm còn thiếu, chọn MQTT hoặc OPC UA. Mỗi điểm có một nguồn ghi chính.
2. Phạm vi tag cần thu, chu kỳ ghi realtime, các chuyển trạng thái cần lưu event và có cần giữ từng báo cáo lab hay không. Nếu cần mốc lấy mẫu và trả kết quả lab, dùng payload MQTT có đủ trường.
3. Phiên bản TDengine, retention realtime/event và khóa chống trùng. Agent Edge triển khai DDL và xác nhận cách lưu nhiều event cùng timestamp theo phiên bản đang dùng.

## Kiểm tra bàn giao

- Từ từng Edge, đọc thử ít nhất một điểm ở mỗi endpoint được chọn. Đối chiếu đúng nhà máy, mã tag, kiểu, đơn vị và chất lượng.
- Kiểm tra điểm chỉ có ở nguồn bổ sung MQTT/OPC UA và xác nhận điểm trùng chỉ có một luồng ghi chính.
- Kiểm tra một chuyển trạng thái thiết bị và một gián đoạn kết nối. Xác nhận realtime vẫn được ghi theo cấu hình và event chỉ ghi khi trạng thái thay đổi.
