# Bàn giao telemetry MQTT và OPC UA cho Edge

Demo 01 cấp dữ liệu cho Edge 01. Demo 02 cấp dữ liệu cho Edge 02. Hai nhà máy dùng chung broker MQTT và server OPC UA, với prefix topic và namespace URI riêng. Agent phía Edge tự triển khai bộ thu và ghi vào TDengine của nhà máy mình. Xem [phân công và thông tin cần xác nhận](README.md).

MQTT và OPC UA công bố cả các điểm trùng với PLC. Khi bổ sung dữ liệu còn thiếu, lấy tập `tag_id` của các endpoint PLC thực sự được bật trên Edge hiện tại và bỏ qua các điểm đó trong luồng ghi chính MQTT/OPC UA. Với mỗi điểm còn lại, chọn một nguồn chính. MQTT phù hợp để nhận cả snapshot và báo cáo lab. OPC UA phù hợp để đọc hoặc subscribe biến theo NodeId.

## Địa chỉ kết nối

| Giao thức | Edge trên máy Docker | Edge trong mạng Compose | Edge qua LAN |
|---|---|---|---|
| MQTT | `mqtt://127.0.0.1:1883` | `mqtt://mosquitto:1883` | `mqtt://<IP_LAN_MAY_DOCKER>:1883` |
| OPC UA | `opc.tcp://127.0.0.1:4840/telemetry/` | `opc.tcp://opcua:4840/telemetry/` | `opc.tcp://<IP_LAN_MAY_DOCKER>:4840/telemetry/` |

Cổng host mặc định là `1883` và `4840`, đổi bằng `MQTT_PORT` và `OPCUA_PORT`. Cổng nội bộ Compose giữ nguyên. Broker hiện dùng MQTT TCP, cho phép anonymous. OPC UA dùng Anonymous, Security Policy None, Message Security Mode None, biến chỉ đọc.

Compose mặc định bind loopback. Khi Edge chạy trên máy khác, khởi động cùng file LAN và đặt `CEMENT_FACTORY_LAN_IP` thành IPv4 LAN của máy Docker. Cho phép Edge kết nối TCP tới hai cổng host đã chọn. Chạy từ thư mục gốc simulator.

```powershell
$env:CEMENT_FACTORY_LAN_IP = '<IPv4 LAN của máy Docker>'
docker compose -f compose.yaml -f compose.lan.yaml --profile demo-02 --profile telemetry up -d --build demo cement-factory-demo-02 telemetry opcua
```

Đọc cấu hình thực tế từ [compose.yaml](../../compose.yaml) và [compose.lan.yaml](../../compose.lan.yaml).

## MQTT

| Edge | Nhà máy | Topic filter | Ví dụ topic thiết bị |
|---|---|---|---|
| Edge 01 | Demo 01 | `factory/+/+/+/+` | `factory/Z01/L01/P01/CR-101` |
| Edge 02 | Demo 02 | `factory-02/+/+/+/+` | `factory-02/Z01/L01/P01/CR-101` |

Cấu trúc topic là `{prefix}/{zone}/{line}/{process}/{device_id}`. Mỗi thiết bị có một topic theo công đoạn chính. Lấy toàn bộ danh sách và vị trí chính xác từ [equipment-topics.json](equipment-topics.json). SL-401 có topic `{prefix}/Z04/L00/P01/SL-401`; `L00` là mã topic dành cho tài sản dùng chung, không phải dây chuyền sản xuất.

Subscribe QoS 1, dùng client ID riêng cho mỗi Edge và subscribe lại khi kết nối lại. Publisher phát JSON UTF-8 khoảng một lần mỗi giây, QoS 1 và không retain. Mỗi message chứa snapshot của một thiết bị. Các key bên trong từng nhóm là `tag_id` đầy đủ.

```json
{
  "session": "0123456789abcdef0123456789abcdef",
  "session_started_ms": 1797480000000,
  "time_s": 25,
  "captured_ms": 1797480024000,
  "measurements": {
    "CR-101.main_motor.current_a": 140.5,
    "CR-101.run_feedback": true,
    "CR-101.trip_feedback": false
  }
}
```

- `measurements` có giá trị số, BOOL hoặc chuỗi enum. Nhóm `alarms` chứa trạng thái cảnh báo hiện tại theo tag. Các nhóm có thể vắng mặt trong message.
- `lab` ánh xạ `tag_id` tới danh sách báo cáo. Mỗi báo cáo có `value`, `sampled_at_s`, `reported_at_s`. Dùng thông tin phiên và mốc mẫu/báo cáo để chống ghi lại cùng báo cáo qua nhiều snapshot.
- `captured_ms` là Unix epoch mili giây tại bridge; `time_s` là thời gian mô phỏng trong phiên. `session` và `session_started_ms` nhận diện phiên. Hai mốc thời gian phục vụ các mục đích khác nhau.
- Khi nhận lại cùng snapshot qua QoS 1, tránh ghi trùng theo nhà máy, topic, phiên và `captured_ms`. Giữ nguyên số 0 và false hợp lệ; không tạo giá trị thay thế khi tag thiếu.

## OPC UA

| Edge | Nhánh dưới Objects | Namespace URI |
|---|---|---|
| Edge 01 | `factory` | `urn:cement-factory-sim:telemetry` |
| Edge 02 | `factory-02` | `urn:cement-factory-sim:telemetry:factory-02` |

1. Kết nối endpoint, đọc `NamespaceArray` và tìm index của URI đúng nhà máy. Resolve lại sau khi reconnect.
2. Browse theo `Objects → {prefix} → {zone} → {line} → {process} → {device_id}` hoặc dựng NodeId trực tiếp từ catalog. Object thiết bị có string identifier bằng topic MQTT đầy đủ. Biến có string identifier bằng `tag_id` đầy đủ, ví dụ `ns=<index>;s=CR-101.main_motor.current_a`.
3. Dùng subscription hoặc batch read. Đọc `DataValue` để lấy cả giá trị, `StatusCode` và `SourceTimestamp`. Kiểu biến là Boolean, String hoặc Double theo catalog.
4. Chỉ cập nhật trạng thái vận hành từ mẫu `Good`. `BadWaitingForInitialData` biểu thị điểm chưa có dữ liệu hợp lệ. `UncertainLastUsableValue` có thể xuất hiện khi nạp snapshot ban đầu hoặc sau khoảng 10 giây thiếu mẫu MQTT mới; gateway vẫn giữ giá trị và dấu thời gian cũ.
5. Biến lab chỉ chứa giá trị báo cáo mới nhất. NodeId hiện tại không cung cấp `session`, `time_s` hay mốc từng báo cáo lab. Dùng MQTT nếu cần các trường đó.

OPC UA nhận cùng nguồn qua MQTT bridge. Browse thấy node chỉ xác nhận biến đã được khai báo. Kiểm tra thêm chất lượng và timestamp để xác nhận dữ liệu live. Danh sách biến được tạo từ các tag `visible` trong [equipment_tags.json](equipment_tags.json). Catalog cũng là nguồn tra kiểu, đơn vị và metadata của tag MQTT.

## Ghi dữ liệu phía Edge và kiểm tra

- Dùng prefix/namespace để xác định nhà máy. Lấy Zone/Line/Process từ topic hoặc cây OPC UA; tra catalog để gán thiết bị, đơn vị và metadata. Giữ riêng quan hệ Zone của silo dùng chung nếu dashboard cần hiển thị tại nhiều Zone.
- Ghi giá trị định kỳ vào `cement_realtime`. Ghi vào `cement_events` khi quan sát thấy alarm/RUN/TRIP đổi trạng thái từ mẫu hợp lệ. Giữ mẫu đầu tiên làm trạng thái ban đầu; mất kết nối hoặc mẫu hết hạn là sự kiện truyền thông.
- Với mỗi Edge, thử đọc `CR-101.main_motor.current_a` để xác nhận endpoint và định danh nhà máy trước khi áp dụng lọc trùng PLC. Đối chiếu giá trị MQTT và OPC UA ở cùng timestamp nếu cần so sánh.
- Thử một điểm ngoài mapping PLC của Edge, xác nhận giá trị, kiểu và đơn vị. Kiểm tra khi reconnect, khi thiếu mẫu và khi phiên mô phỏng thay đổi. Xác nhận một điểm chỉ được ghi qua nguồn chính đã cấu hình.

Nguồn triển khai là [MQTT bridge](../../docker/telemetry/bridge.py), [cấu hình Mosquitto](../../docker/telemetry/mosquitto.conf), [OPC UA gateway](../../src/factory_sim/telemetry/opcua.py) và [bàn giao PLC](PLC-Edge-Client.md).
