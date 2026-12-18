# Modbus TCP cho Edge

## Kết nối từ máy khác trong LAN

Trên máy chạy Docker, đặt `CEMENT_FACTORY_LAN_IP` thành IPv4 của card mạng LAN và chạy từ thư mục gốc simulator.

```powershell
$env:CEMENT_FACTORY_LAN_IP = '<IPv4 LAN của máy Docker>'
docker compose -f compose.yaml -f compose.lan.yaml --profile demo-02 --profile modbus --profile modbus-demo-02 up -d --build modbus-tcp modbus-tcp-demo-02
```

Edge dùng IP đó với cổng TCP `1502` cho Demo 01 và `1503` cho Demo 02. Nếu đổi cổng host bằng `MODBUS_TCP_PORT` hoặc `MODBUS_TCP_DEMO02_PORT`, Edge dùng cổng tương ứng. Cho phép TCP inbound trên các cổng đó ở firewall máy Docker. Từ máy Edge Windows, kiểm tra từng cổng bằng `Test-NetConnection <IP_LAN> -Port 1502` hoặc `-Port 1503`.

## Demo 02 Zone 3 Line 1

Chạy `docker compose --profile demo-02 --profile modbus-demo-02 up -d --build modbus-tcp-demo-02`. Đọc tại `127.0.0.1:1503`, Unit ID `1`, FC04. Container lấy live telemetry từ simulator Demo 02.

| Thiết bị | Offset bắt đầu (0-based) | Số thanh ghi | Số tag |
| --- | ---: | ---: | ---: |
| WF-401A — Cân cấp liệu | 0 | 20 | 7 |
| CM-401A — Máy nghiền | 100 | 52 | 23 |
| SP-401A — Máy phân ly | 200 | 30 | 12 |
| FN-401A — Quạt | 300 | 46 | 20 |
| **Tổng** | | | **62** |

Ví dụ đọc dòng động cơ máy nghiền, dùng FC04, địa chỉ `100`, số lượng `52`. Tag `CM-401A.drive.current_a` ở thanh ghi tuyệt đối `106–107`, valid bit 0, đơn vị A. Dùng cùng cách giải mã Buffer ở cuối tài liệu, thay tên tag đầu ra bằng `CM-401A.drive.current_a`.

Tag Blaine `SP-401A.lab.blaine_m2_kg` ở thanh ghi `228–229`, valid bit 11. Bit này bằng 0 cho tới lúc có báo cáo đầu tiên. Server xuất giá trị của báo cáo mới nhất. Xem [bảng ánh xạ Demo 02 Zone 3 Line 1](../configs/operating_profiles/modbus_demo02_zone3_line1.json) để lấy danh sách đầy đủ.

## Demo 01 Zone 1

Chạy `docker compose --profile modbus up -d --build modbus-tcp`. Container lấy snapshot từ API live telemetry của Demo 01 khoảng mỗi giây.

Trong Node-RED, dùng node Modbus Read với TCP host `127.0.0.1` nếu Node-RED chạy trực tiếp trên máy Docker, port `1502`, Unit ID `1`, FC04 (Read Input Registers), địa chỉ `0`, số thanh ghi `52` và chu kỳ `1 s` để đọc Crusher. Port trên host chỉ bind loopback theo mặc định.

## Địa chỉ thanh ghi

Địa chỉ trong bảng là offset 0-based truyền trong request. Ví dụ offset `0` tương ứng với `30001` trên phần mềm dùng cách ghi tham chiếu 3xxxx.

| Thiết bị | Offset bắt đầu | Số thanh ghi | Số tag |
| --- | ---: | ---: | ---: |
| CR-101 | 0 | 52 | 23 |
| BC-101 | 100 | 24 | 9 |
| ST-101 | 200 | 20 | 7 |
| RC-101 | 300 | 40 | 17 |
| BN-101 | 400 | 24 | 9 |
| WF-201 | 500 | 22 | 8 |
| RM-201 | 600 | 58 | 26 |
| SP-201 | 700 | 16 | 5 |
| FN-201 | 800 | 40 | 17 |

Đọc từng khối bằng một request để lấy giá trị và cờ hợp lệ từ cùng snapshot. Các khoảng trống giữa hai khối trả lỗi địa chỉ `0x02`. Lệnh ghi trả lỗi function `0x01`.

## Giải mã

| Offset tương đối | Nội dung |
| --- | --- |
| 0 | Freshness. `1` khi snapshot còn mới, `0` lúc khởi động hoặc khi thời gian mô phỏng đã đứng ít nhất 5 giây kể từ lần cập nhật gần nhất. |
| 1 | Dự phòng, bằng 0. |
| 2–3 | Thời gian mô phỏng theo giây, signed Int32. |
| 4–5 | Mặt nạ hợp lệ UInt32. Bit 0 nằm ở bit thấp nhất của thanh ghi 5. |
| 6 trở đi | Hai thanh ghi mỗi tag. |

Lấy tên tag, đơn vị, kiểu, mã enum, `valid_bit` và `offset` từ [bảng ánh xạ Zone 1](../configs/operating_profiles/s7comm_zone1.json). Địa chỉ Modbus của tag là offset bắt đầu thiết bị cộng `offset / 2`, vì trong JSON trường `offset` tính theo byte. Edge chỉ dùng giá trị khi freshness bằng 1 và bit hợp lệ của tag bật.

- `REAL` là IEEE 754 Float32 theo thứ tự byte và word big-endian (ABCD).
- `BOOL` là `0` hoặc `1` ở thanh ghi đầu. `ENUM` chứa mã số trong thanh ghi đầu. Thanh ghi thứ hai bằng 0.
- Công suất motor Crusher `CR-101.main_motor.power_kw` dùng thanh ghi 6–7, valid bit 0, đơn vị kW. Nếu Node-RED trả mảng 52 thanh ghi, giải mã bằng một Buffer 4 byte trong Function node.

```javascript
const registers = msg.payload;
const valid = registers[4] * 65536 + registers[5];
if (registers[0] !== 1 || (valid & 1) === 0) return null;

const bytes = Buffer.alloc(4);
bytes.writeUInt16BE(registers[6], 0);
bytes.writeUInt16BE(registers[7], 2);
msg.payload = { "CR-101.main_motor.power_kw": bytes.readFloatBE(0) };
return msg;
```
