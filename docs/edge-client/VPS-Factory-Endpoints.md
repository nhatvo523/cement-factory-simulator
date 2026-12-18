# Hai nguồn Factory trên VPS FactoriX

> VPS hiện vẫn chạy cấu trúc cũ. Sau khi triển khai source mới, MQTT filter sẽ là `FactorixCement/HCM/CementFactory01/#` và `FactorixCement/HCM/CementFactory02/#`; xem tài liệu MQTT/OPC UA trong edge-client. IP, port và namespace URI giữ nguyên.

Hai Factory đã triển khai trên cùng VPS `ai-coder.factorix.vn`. Edge 01 đọc Factory 01 (plant gốc). Edge 02 đọc Factory 02 (plant x120). Mỗi Factory có broker MQTT, server OPC UA và phiên mô phỏng riêng. TDengine và bộ thu do phía Edge quản lý.

| Factory | Compose project | Thư mục triển khai | DNS Docker | Web trên VPS |
| --- | --- | --- | --- | --- |
| 01 | `factorix-demo-factory-01` | `/srv/dangtai/deploy/factorix-demo/factory-01` | `factory-01` | `http://127.0.0.1:8085/` |
| 02 | `factorix-demo-factory-02` | `/srv/dangtai/deploy/factorix-demo/factory-02` | `factory-02` | `http://127.0.0.1:8086/` |

## Kết nối của Edge

Phía Edge gắn đúng container thu thập vào Docker bridge external `factorix-demo-lan` trên cùng VPS. Subnet là `172.31.240.0/24`, gateway là `172.31.240.1`. Cấu hình hostname Docker bên dưới để kết nối ngay cả khi container Factory được cấp lại IP. Các cổng giao thức chỉ nghe trong mạng Docker. Hai cổng Web được publish trên loopback của VPS.

Trong Compose của Edge, khai báo `factorix-demo-lan` với `external: true` và gắn service collector vào mạng này. Nếu collector cần ghi vào TDengine qua mạng riêng của Edge, giữ cả kết nối mạng riêng trên collector. Service TDengine tiếp tục dùng mạng riêng của Edge. DNS `factory-01` và `factory-02` chỉ dùng được từ container đã tham gia mạng demo trên VPS.

| Giao thức | Edge 01 | Edge 02 |
| --- | --- | --- |
| MQTT qua TCP | `factory-01:1883`, filter `factory/+/+/+/+` | `factory-02:1883`, filter `factory-02/+/+/+/+` |
| OPC UA | `opc.tcp://factory-01:4840/telemetry/`, namespace URI `urn:cement-factory-sim:telemetry` | `opc.tcp://factory-02:4840/telemetry/`, namespace URI `urn:cement-factory-sim:telemetry:factory-02` |
| S7comm | `factory-01:1102`, Z01–L01/L02, profile `demo-01` | `factory-02:1102`, Z02–L01, profile `demo-02` |
| Modbus TCP | `factory-01:1502`, Z01–L01/L02, profile `demo-01` | `factory-02:1502`, Z03–L01, mapping `modbus_demo02_zone3_line1.json` |
| MC TCP | — | `factory-02:5000`, Z02–L01, mapping `mc_zone2.json` |
| SLMP TCP | — | `factory-02:5001`, Z04 và SL-401, mapping `slmp_zone4.json` |

MQTT dùng anonymous. OPC UA dùng Anonymous, Security Policy None, Message Security Mode None và biến chỉ đọc. Với S7 dùng rack 0, slot 1. Với Modbus dùng Unit ID 1, FC04 và offset 0-based theo mapping. Xem [quy ước PLC](PLC-Edge-Client.md) và [payload MQTT, NodeId OPC UA](MQTT-OPCUA-Edge-Client.md).

Một số trường cổng mặc định trong JSON mapping giữ giá trị từ cấu hình simulator gốc. Agent giữ nguyên mapping thanh ghi, DB và tag, đồng thời lấy hostname và cổng thực tế từ bảng VPS này. Web UI phục vụ quan sát. Agent Edge kết nối trực tiếp vào các cổng giao thức Docker.

## Kiểm thử và truy cập Web

Ngày 17/12/2026, cả hai Web UI trả HTTP 200. Đã nhận mẫu MQTT với thời gian mô phỏng tăng, đọc tag OPC UA đúng namespace, và đọc thành công S7 và Modbus trên cả hai Factory. Factory 02 đọc được MC từ D2000 và SLMP từ D4000. Hai nguồn trả về session mô phỏng khác nhau. Đây là kiểm thử phía Factory trên VPS. Phía Edge cần xác nhận DNS và đọc thử từng endpoint được chọn từ container thu thập thực tế.

Nếu collector có `mosquitto_sub`, chạy lệnh tương ứng từ trong container để kiểm tra cụ thể dữ liệu CR-101:

```sh
# Edge 01
mosquitto_sub -h factory-01 -p 1883 -t 'factory/Z01/L01/P01/CR-101' -C 2 -W 15 -v
# Edge 02
mosquitto_sub -h factory-02 -p 1883 -t 'factory-02/Z01/L01/P01/CR-101' -C 2 -W 15 -v
```

Đối chiếu `session`, `time_s` và `measurements["CR-101.main_motor.current_a"]`. Hai mẫu liên tiếp của cùng phiên phải có `time_s` tăng. Nếu kết nối được nhưng chưa có dữ liệu, kiểm tra broker và tiền tố topic của đúng Factory.

Từ máy cá nhân có quyền SSH, mở tunnel Web bằng lệnh sau rồi giữ terminal mở. Thay `<user>` bằng tài khoản SSH đã được cấp quyền.

```sh
ssh -N -o ExitOnForwardFailure=yes -L 8085:127.0.0.1:8085 -L 8086:127.0.0.1:8086 <user>@ai-coder.factorix.vn
```

Mở `http://127.0.0.1:8085/` cho Factory 01 hoặc `http://127.0.0.1:8086/` cho Factory 02. Xem thêm [hướng dẫn vận hành Compose](../Factorix-VPS-Deployment.md) nếu có repo simulator.
