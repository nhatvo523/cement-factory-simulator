# Bàn giao nguồn dữ liệu simulator cho Edge

Simulator cung cấp endpoint đọc dữ liệu, mapping, catalog và quy ước chất lượng. Agent phía Edge tự triển khai bộ thu, Node-RED nếu dùng, TDengine và Grafana. Hai Edge thu từ hai nhà máy riêng. Mỗi Edge tự vận hành TDengine của mình.

Gửi nguyên thư mục này. Các link trỏ ra ngoài thư mục chỉ dùng để đối chiếu mã nguồn khi có repo simulator. Agent Edge dùng tài liệu và JSON trong thư mục này để cấu hình nguồn.

## Tài liệu và mapping

- [Kết nối PLC](PLC-Edge-Client.md) và bốn JSON mapping cho S7comm, Modbus TCP, MC và SLMP. Demo 01 Modbus dùng profile Demo 01 trong [s7comm.json](s7comm.json).
- [Kết nối MQTT và OPC UA](MQTT-OPCUA-Edge-Client.md), [mapping topic thiết bị](equipment-topics.json) và [catalog telemetry](equipment_tags.json). Hai JSON là bản sao nguồn simulator tại thời điểm bàn giao. Dùng cùng phiên bản mapping với simulator đang chạy.
- [Cấu trúc nhà máy và thiết kế TDengine đề xuất](Factory-TDengine-Design.md). Agent phía Edge quyết định phiên bản, thời hạn lưu, migration, thông tin kết nối nội bộ và tự tạo schema.
- [Thiết kế dashboard Grafana](Dashboard-Design.md). Agent phía Edge triển khai dashboard theo datasource từng nhà máy và phạm vi telemetry thực tế.

## Máy nguồn simulator và địa chỉ LAN

Hai nhà máy mô phỏng chạy trên cùng máy Windows của bên gửi. Thay `<SIMULATOR_LAN_IP>` bằng IPv4 LAN do bên gửi cung cấp riêng. Kiểm tra lại IP trước khi triển khai nếu địa chỉ mạng thay đổi.

| Nguồn | Demo 01 → Edge 01 | Demo 02 → Edge 02 |
|---|---|---|
| Explorer | `http://<SIMULATOR_LAN_IP>:8000/` | `http://<SIMULATOR_LAN_IP>:8001/` |
| S7comm | `<SIMULATOR_LAN_IP>:1102` · Z01 | `<SIMULATOR_LAN_IP>:1103` · Z02 |
| Modbus TCP | `<SIMULATOR_LAN_IP>:1502` · Z01 | `<SIMULATOR_LAN_IP>:1503` · Z03–L01 |
| MC / SLMP | | MC `<SIMULATOR_LAN_IP>:1504` · Z02; SLMP `<SIMULATOR_LAN_IP>:1505` · Z04 |
| MQTT | `mqtt://<SIMULATOR_LAN_IP>:1883`, filter `factory/+/+/+/+` | Cùng broker, filter `factory-02/+/+/+/+` |
| OPC UA | `opc.tcp://<SIMULATOR_LAN_IP>:4840/telemetry/`, URI `urn:cement-factory-sim:telemetry` | Cùng endpoint, URI `urn:cement-factory-sim:telemetry:factory-02` |

### Trạng thái công bố cổng ngày 17/12/2026

| Trạng thái | Endpoint |
|---|---|
| Docker đã công bố trên `<SIMULATOR_LAN_IP>` và máy nguồn kết nối TCP thành công qua IP này | S7comm Demo 01 `1102`, S7comm Demo 02 `1103`, MQTT `1883`, OPC UA `4840` |
| Docker hiện chỉ công bố trên `127.0.0.1`; máy nguồn kết nối loopback thành công và thử qua IP LAN bị timeout | Explorer `8000`/`8001`, Modbus TCP `1502`/`1503`, MC `1504`, SLMP `1505` |

Edge qua LAN có thể bắt đầu kiểm tra S7comm, MQTT và OPC UA. Các địa chỉ LAN của nhóm chỉ mở loopback trong bảng trên là địa chỉ dự kiến nếu được công bố thêm. Kết quả trên là kiểm tra TCP từ máy nguồn. Từ từng Edge, xác nhận đường mạng và đọc ít nhất một tag, ví dụ chạy `Test-NetConnection <SIMULATOR_LAN_IP> -Port 1883` rồi subscribe MQTT theo đúng prefix.

## Thông tin cần xác nhận

**Phía simulator cấp cho agent Edge**

1. Xác nhận Edge truy cập được IP LAN ở bảng trên, cùng cổng host thực tế của các endpoint đã bật. Nếu đổi IP hoặc cổng mặc định, cập nhật bảng bàn giao.
2. Nhà máy và phạm vi nguồn đã bật cho mỗi Edge. Xác nhận Edge 01 đọc Demo 01, Edge 02 đọc Demo 02 và có dữ liệu live trong phiên thử. Nếu ghim một phiên cụ thể, nêu endpoint nào được ghim.
3. Quyền truy cập và điều kiện mạng nếu khác cấu hình demo. Cấp thông tin xác thực qua kênh riêng nếu deployment yêu cầu.

Thông tin kết nối cấp theo từng endpoint: `edge_id | factory_id | protocol | IP/DNS | cổng host | profile/prefix/namespace | quyền truy cập`. Ví dụ dùng `demo-01` và `demo-02` làm `factory_id`; prefix MQTT của hai nhà máy lần lượt là `factory` và `factory-02`.

**Agent phía Edge xác nhận và tự cấu hình**

1. Protocol và endpoint chính cho từng nhóm điểm trùng. Ví dụ Edge 01 chọn S7comm hoặc Modbus TCP cho nhóm Z01. Edge 02 chọn S7comm hoặc MC cho Z02. Với các điểm còn thiếu, chọn MQTT hoặc OPC UA. Mỗi điểm có một nguồn ghi chính.
2. Phạm vi tag cần thu, chu kỳ ghi realtime, các chuyển trạng thái cần lưu event và có cần giữ từng báo cáo lab hay không. Nếu cần mốc lấy mẫu và trả kết quả lab, dùng payload MQTT có đủ trường.
3. Phiên bản TDengine, retention realtime/event và khóa chống trùng. Agent Edge triển khai DDL và xác nhận cách lưu nhiều event cùng timestamp theo phiên bản đang dùng.

## Kiểm tra bàn giao

- Từ từng Edge, đọc thử ít nhất một điểm ở mỗi endpoint được chọn. Đối chiếu đúng nhà máy, mã tag, kiểu, đơn vị và chất lượng.
- Kiểm tra điểm chỉ có ở nguồn bổ sung MQTT/OPC UA và xác nhận điểm trùng chỉ có một luồng ghi chính.
- Kiểm tra một chuyển trạng thái thiết bị và một gián đoạn kết nối. Xác nhận realtime vẫn được ghi theo cấu hình và event chỉ ghi khi trạng thái thay đổi.
