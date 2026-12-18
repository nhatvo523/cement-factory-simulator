# Cấu trúc hai nhà máy và thiết kế TDengine cho Edge

## 1. Nhà máy và cách phân cấp

Demo 01 và Demo 02 là hai nhà máy mô phỏng độc lập. Cả hai có cùng cấu trúc công nghệ và mã thiết bị. Demo 02 tăng một số thông số thiết kế, như công suất và sức chứa, theo cấu hình riêng. Mỗi nhà máy có 4 Zone, 7 Line và 33 cụm thiết bị logic, gồm silo xi măng SL-401 trực thuộc Z04, kết nối với Z03 trong chính nhà máy đó.

```text
Enterprise → Site → Factory → Zone → Line → Machine → Tag
FactorixCement/HCM/CementFactory01/Z01/L01/CR-101/main_motor.current_a
```

| Zone | Line | Thiết bị hoặc cụm thiết bị | Chức năng |
|---|---|---|---|
| Z01 | L01 · Crushing & Storage | CR-101, BC-101, ST-101, RC-101, BN-101 | Đập, vận chuyển, lưu kho và thu hồi nguyên liệu |
| Z01 | L02 · Raw Milling | WF-201, RM-201, SP-201, FN-201 | Cấp liệu, nghiền, sấy và phân ly bột liệu |
| Z02 | L01 · Kiln Line | SL-301, KF-301, PH-301, CF-301, PC-301, KL-301, CL-301, SL-302 | Cấp bột liệu, tiền gia nhiệt, tiền nung, nung và làm nguội clinker |
| Z03 | L01 · Cement Mill A | WF-401A, CM-401A, SP-401A, FN-401A | Cấp liệu, nghiền và phân ly xi măng tuyến A |
| Z03 | L02 · Cement Mill B | WF-401B, CM-401B, SP-401B, FN-401B | Cấp liệu, nghiền và phân ly xi măng tuyến B |
| Z04 | L01 · Bag Packing | FD-501, PK-501, BC-501, LD-501 | Cấp xi măng, đóng bao, chuyển và xếp bao |
| Z04 | L02 · Bulk Loading | FD-502, SP-502, WS-502 | Cấp xi măng rời, nạp xe và cân xe |
| Z04 | NULL (trực thuộc Zone) | SL-401 | Ngăn A nhận xi măng từ Mill A và cấp đóng bao. Ngăn B nhận từ Mill B và cấp xuất rời. |

Luồng chính đi từ Z01 qua silo bột liệu SL-301 vào dây chuyền nung Z02. Clinker qua SL-302 cấp cho hai Mill ở Z03, rồi xi măng bột qua SL-401 sang hai tuyến xuất hàng Z04. Một thiết bị có thể tham gia nhiều Process. Process và Component là metadata của tag.

Nguồn đối chiếu gồm [đặc tả nhà máy](../../Specification.md), [cấu hình Demo 01](../../configs/plants/bulk_material_line.json) và [cấu hình Demo 02](../../configs/plants/bulk_material_line_x120.json).

## 2. Nguồn dữ liệu cho từng Edge

```text
Demo 01 → Edge 01 → TDengine 01 → cement_realtime và cement_events
Demo 02 → Edge 02 → TDengine 02 → cement_realtime và cement_events
```

| Edge | Các endpoint PLC trên VPS | Nguồn bổ sung |
|---|---|---|
| Edge 01 | S7comm `factory-01:1102` và Modbus TCP `factory-01:1502` phục vụ Z01–L01/L02 | MQTT prefix `FactorixCement/HCM/CementFactory01`; OPC UA URI `urn:cement-factory-sim:telemetry` |
| Edge 02 | S7comm `factory-02:1102` và MC `factory-02:5000` phục vụ Z02–L01; Modbus TCP `factory-02:1502` phục vụ Z03–L01; SLMP `factory-02:5001` phục vụ Z04–L01/L02 và SL-401 | MQTT prefix `FactorixCement/HCM/CementFactory02`; OPC UA URI `urn:cement-factory-sim:telemetry:factory-02` |

Collector dùng [hostname và cổng trong bảng VPS](VPS-Factory-Endpoints.md) qua mạng `factorix-demo-lan`. Dùng `factory_id` cố định theo nhà máy để phân biệt các tag cùng tên khi đưa lên Center.

Chọn một nguồn ghi chính cho mỗi `tag_id` trong từng Edge. Nếu điểm đã được thu qua PLC, chỉ bổ sung các điểm còn thiếu từ MQTT hoặc OPC UA. Một điểm có thể xuất hiện ở nhiều giao thức nhưng vẫn là một chuỗi dữ liệu của nhà máy.

Danh mục mapping của Edge cần giữ nguyên `tag_id`, vị trí Zone/Line/Process, mã thiết bị, bộ phận hoặc điểm đo, kiểu dữ liệu, đơn vị, nguồn giao thức và địa chỉ đọc. Với PLC, đọc vị trí từ `block.locations[]` và mã thiết bị từ `block.device`. Với MQTT/OPC UA, dùng topic/cây node và đối chiếu catalog. Giữ phân loại MEAS, EST hoặc DER khi có căn cứ. Khi xuất dữ liệu từ hai Edge về chung một nơi, kèm `factory_id` để phân biệt các tag trùng tên.

Chi tiết kết nối nằm trong [bàn giao PLC](PLC-Edge-Client.md), [bàn giao MQTT/OPC UA](MQTT-OPCUA-Edge-Client.md) và [catalog telemetry](equipment_tags.json).

## 3. Database realtime

`cement_realtime` lưu mẫu định kỳ theo chu kỳ thu thập của Edge.

| Supertable | Một subtable cho | Cột dữ liệu | Ví dụ |
|---|---|---|---|
| `analog_samples` | Một điểm đo số | `ts TIMESTAMP`, `value DOUBLE`, `read_quality VARCHAR(24)`, `sim_time_s INT`, `endpoint_id VARCHAR(64)` | `cr101_main_motor_current_a` |
| `state_samples` | Một điểm BOOL/ENUM cần xem lịch sử | `ts TIMESTAMP`, `value_code SMALLINT`, `read_quality VARCHAR(24)`, `sim_time_s INT`, `endpoint_id VARCHAR(64)` | `cr101_run_feedback`, `cr101_trip_feedback` |

`TAGS` dùng chung gồm `enterprise_id`, `site_id`, `factory_id`, `zone_id`, `line_id`, `machine_id` và `point_id`. Analog thêm `unit`, state thêm `point_type` để phân biệt BOOL và ENUM. Ví dụ, subtable `cr101_main_motor_current_a` mang metadata `FactorixCement`, `HCM`, `CementFactory01`, `Z01`, `L01`, `CR-101`, `CR-101.main_motor.current_a` và `A`. Giữ mã điểm đầy đủ trong `point_id`. Nếu hai mã điểm cho ra cùng tên bảng sau khi chuẩn hóa, dùng hậu tố ổn định để phân biệt.

BOOL lưu theo mã 0/1. ENUM dùng mã của mapping hoặc bảng mã chuẩn hóa của Edge khi nguồn trả chuỗi. Mẫu thiếu hoặc không hợp lệ dùng giá trị NULL cùng chất lượng tương ứng nếu Edge chọn lưu mẫu đó. `read_quality` là chất lượng lần đọc; tag thiết bị như `signal_quality` vẫn là một giá trị telemetry riêng.

Dùng `ts` làm thời điểm Edge quan sát hoặc tiếp nhận mẫu và giữ `sim_time_s` riêng. Thời gian mô phỏng có thể bắt đầu lại khi đổi phiên và có thể vắng với OPC UA. Với kết quả lab chỉ đọc được dưới dạng giá trị gần nhất, có thể lưu như điểm analog. Nếu cần lịch sử từng báo cáo, lấy mốc lấy mẫu và mốc trả kết quả từ payload MQTT hoặc API.

## 4. Database sự kiện

`cement_events` chỉ ghi khi Edge quan sát được chuyển trạng thái, hoặc khi trạng thái kết nối thay đổi.

| Supertable | Một subtable cho | Cột dữ liệu | Ví dụ |
|---|---|---|---|
| `equipment_events` | Một thiết bị | `ts TIMESTAMP`, `event_id VARCHAR(96)`, `point_id VARCHAR(160)`, `event_type VARCHAR(32)`, `active BOOL`, `sim_time_s INT`, `endpoint_id VARCHAR(64)` | `ev_cr101` |
| `communication_events` | Một endpoint thu thập | `ts TIMESTAMP`, `event_id VARCHAR(96)`, `event_type VARCHAR(32)`, `detail VARCHAR(256)` | `ev_modbus_1502` |

`equipment_events` dùng `TAGS` gồm `enterprise_id`, `site_id`, `factory_id`, `zone_id`, `line_id`, `machine_id`. `communication_events` dùng `enterprise_id`, `site_id`, `factory_id`, `endpoint_id` và `protocol`. Nếu phiên bản TDengine hỗ trợ, khai báo `event_id` là `COMPOSITE KEY` sau `ts` để nhiều sự kiện cùng timestamp trong một subtable được giữ đầy đủ. Dùng lại cùng khóa và timestamp khi retry ghi sự kiện.

Ví dụ, khi `CR-101.trip_feedback` có chuỗi mẫu `false → true → true → false`, realtime lưu bốn mẫu. Event chỉ lưu một `TRIP_RAISED` và một `TRIP_CLEARED`. Dùng mẫu hợp lệ đầu tiên làm trạng thái ban đầu. Sau lỗi kết nối, giữ trạng thái hợp lệ gần nhất để so sánh khi dữ liệu trở lại. Khi mất kết nối hoặc snapshot quá hạn, ghi sự kiện truyền thông và chỉ ghi `TRIP_CLEARED` sau khi đọc được `false` hợp lệ. Timestamp event là lúc Edge phát hiện chuyển trạng thái. Edge có thể bỏ lỡ chuyển trạng thái xảy ra hoàn toàn giữa hai lượt đọc.

## 5. Thiết bị dùng chung và truy vấn Grafana

SL-401 trực thuộc Z04, `line_id = NULL`. Đường dẫn Machine là `FactorixCement/HCM/CementFactory01/Z04/SL-401` (tương ứng Factory02). Giữ một subtable cho mỗi điểm SL-401. Quan hệ với Z03 lưu trong topology để dashboard truy vấn theo kết nối công nghệ.

Tạo hai datasource Grafana, một datasource cho mỗi TDengine. Dùng tên đầy đủ `database.table` để chọn database. Ví dụ dưới đây chạy trên datasource **Edge 01**.

```sql
SELECT ts, value
FROM cement_realtime.cr101_main_motor_current_a
WHERE ts >= NOW - 1h
ORDER BY ts;

SELECT ts, point_id, event_type, active
FROM cement_events.ev_cr101
WHERE ts >= NOW - 1h
ORDER BY ts DESC;
```

Truy vấn subtable khi xem một điểm hoặc một thiết bị. Truy vấn supertable với điều kiện thời gian và `TAGS` khi lọc cả Zone hoặc Line. Hai TDengine có thể dùng cùng tên database và cùng quy tắc đặt tên subtable. Datasource xác định nhà máy đang được truy vấn. Thiết kế này là phương án bàn giao. Agent phía Edge tự chọn phiên bản TDengine, retention và triển khai DDL trên hệ thống của mình. Xem [phân công và thông tin cần xác nhận](README.md).
