# Hai Factory ảo trên VPS FactoriX

> VPS hiện vẫn chạy cấu trúc cũ. Sau khi triển khai source mới, MQTT filter sẽ là `FactorixCement/HCM/CementFactory01/#` và `FactorixCement/HCM/CementFactory02/#`; xem tài liệu MQTT/OPC UA trong edge-client. IP, port và namespace URI giữ nguyên.

Triển khai từ cùng một revision đã được duyệt, với một bản mã nguồn riêng trong mỗi thư mục bên dưới. Chạy lệnh từ thư mục tương ứng. Hai project cung cấp dữ liệu mô phỏng cho Edge. Edge, Center, TDengine và Grafana nằm ngoài gói này.

| Factory | Compose project | Thư mục đề xuất dưới `/srv/dangtai/deploy/factorix-demo/` | Compose file | Web trên VPS | Trần CPU / RAM |
| --- | --- | --- | --- | --- | --- |
| 01 | `factorix-demo-factory-01` | `factory-01/` | `compose.factorix-01.yaml` | `http://127.0.0.1:8085` | 0,80 vCPU / 768 MiB |
| 02 | `factorix-demo-factory-02` | `factory-02/` | `compose.factorix-02.yaml` | `http://127.0.0.1:8086` | 0,96 vCPU / 928 MiB |

Factory 01 dùng plant gốc. Factory 02 dùng cấu hình `bulk_material_line_x120.json`. Mỗi project chạy Explorer, Mosquitto, bộ phát telemetry, OPC UA, S7 và Modbus. Factory 02 chạy thêm MC và SLMP. Các service dùng chung network namespace của Explorer **trong cùng project** để Edge dùng một hostname cho mọi giao thức. Mỗi Explorer có một vùng `/app/runs` tạm thời 32 MiB riêng, mất dữ liệu khi container dừng. Log xoay vòng 10 MiB × 3 mỗi container. Khi thay thế container Explorer trong một lần nâng cấp, tạo lại toàn bộ service của đúng project để các sidecar trở lại cùng namespace.

## Endpoint dành cho Edge

Edge kết nối qua mạng Docker external `factorix-demo-lan`. Hai bí danh DNS là `factory-01` và `factory-02`. Chỉ cổng Web được publish lên loopback VPS. MQTT và OPC UA giữ chế độ anonymous của demo và cần được giới hạn trong mạng demo.

| Giao thức | Edge 01 | Edge 02 |
| --- | --- | --- |
| MQTT | `factory-01:1883`, subscribe `factory/+/+/+/+` | `factory-02:1883`, subscribe `factory-02/+/+/+/+` |
| OPC UA | `opc.tcp://factory-01:4840/telemetry/`, namespace `urn:cement-factory-sim:telemetry` | `opc.tcp://factory-02:4840/telemetry/`, namespace `urn:cement-factory-sim:telemetry:factory-02` |
| S7 | `factory-01:1102`, mapping Z01 | `factory-02:1102`, mapping Z02 |
| Modbus TCP | `factory-01:1502`, mapping Z01 | `factory-02:1502`, mapping Z03–L01 |
| MC | — | `factory-02:5000`, mapping Z02 |
| SLMP | — | `factory-02:5001`, mapping Z04 |

Tham khảo catalog và mapping trong `docs/edge-client`. Với cài đặt VPS, dùng endpoint trong bảng này. Để truy cập Web từ máy cá nhân, chạy `ssh -N -L 8085:127.0.0.1:8085 -L 8086:127.0.0.1:8086 <user>@<vps>`.

## Triển khai và kiểm tra

1. Xác nhận quyền ghi và chủ sở hữu hai thư mục. Kiểm tra `docker compose ls`, `docker ps --no-trunc`, `ss -lntu`, `free -h`, `nproc` và `df -h`. Ghi nhận container đang chạy, trạng thái, thời điểm bắt đầu và port mappings để so sánh sau. Báo chủ dự án nếu tên project hoặc cổng đã được dùng ngoài deployment này.
2. Xác nhận chủ dự án đã tạo network với `docker network inspect factorix-demo-lan`. Kiểm tra bridge, subnet `172.31.240.0/24`, gateway `172.31.240.1` và alias chưa bị dùng. Giữ nguyên mạng chung và các deployment hiện có.
3. Trong thư mục Factory 01, chọn đúng cặp project/file bên dưới. Chạy `dc config`, kiểm tra network, cổng và giới hạn rồi chạy `dc up -d --build --wait`. Kiểm tra Web từ VPS và phiên đọc thực tế cho từng giao thức từ mạng demo. Với OPC UA, kiểm tra địa chỉ discovery, namespace và giá trị thời gian thực. Với MQTT, nhận dữ liệu từ đúng prefix và xác nhận timestamp tiến. Với PLC, đọc các thanh ghi/DB trong mapping tương ứng.
4. Kiểm tra tài nguyên, trạng thái container hiện có và xung đột cổng trước khi lặp lại với Factory 02. Dừng mở rộng nếu RAM available dưới 4 GiB, đĩa còn dưới 20 GiB hoặc hệ thống chung có dấu hiệu bị ảnh hưởng. Chạy build tuần tự và phối hợp nếu installer đang build.
5. Khi cả hai chạy, so sánh telemetry cùng một tag ở hai nguồn, xác nhận session và plant độc lập. Ghi nhận `dc ps -a`, `docker stats --no-stream $(dc ps -q)`, Web, endpoint đọc thành công và đối chiếu trạng thái các container ban đầu. Các giá trị trong bảng là giới hạn cấu hình. Số liệu thực tế thu tại VPS.

## Lệnh vận hành từng Factory

Trong thư mục Factory 01:

```sh
dc() { docker compose -p factorix-demo-factory-01 -f compose.factorix-01.yaml "$@"; }
```

Trong thư mục Factory 02:

```sh
dc() { docker compose -p factorix-demo-factory-02 -f compose.factorix-02.yaml "$@"; }
```

Dùng `dc start`, `dc stop`, `dc restart`, `dc logs --tail=100 -f` hoặc `dc ps -a` sau khi chọn đúng hàm. Để tái triển khai khi cấu hình hoặc image thay đổi, dùng `dc up -d --build --force-recreate --wait` cho đúng một Factory và kiểm tra lại trước khi xử lý Factory còn lại.
