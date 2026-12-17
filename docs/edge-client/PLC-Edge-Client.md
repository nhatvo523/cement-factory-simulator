# Bàn giao tích hợp PLC cho Edge Client

Gửi nguyên thư mục `edge-client`. Phía simulator cấp địa chỉ và endpoint PLC. Agent phía Edge chọn driver, triển khai vòng đọc khối và giải mã theo mục 3. Bốn JSON mapping PLC là nguồn cho tên tag, kiểu, đơn vị, địa chỉ tương đối và bit hợp lệ. Xem [phân công và thông tin cần xác nhận](README.md).

## 1. Endpoint và mapping

| Giao thức | Phạm vi | Cổng trên host | Endpoint trong Compose | Mapping | Khối / tag |
|---|---|---:|---|---|---:|
| S7comm Classic | Demo 01 · Zone 1, Line 1–2 | 1102 | `s7comm:1102` | [s7comm.json](s7comm.json) / `profiles["demo-01"]` | 9 / 121 |
| S7comm Classic | Demo 02 · Zone 2, Line 1 | 1103 | `s7comm-demo-02:1102` | [s7comm.json](s7comm.json) / `profiles["demo-02"]` | 9 / 129 |
| Modbus TCP | Demo 01 · Zone 1, Line 1–2 | 1502 | `modbus-tcp:1502` | [s7comm.json](s7comm.json) / `profiles["demo-01"]` | 9 / 121 |
| Modbus TCP | Demo 02 · Zone 3, Line 1 Cement Mill A | 1503 | `modbus-tcp-demo-02:1502` | [modbus_demo02_zone3_line1.json](modbus_demo02_zone3_line1.json) | 4 / 62 |
| MC | Demo 02 · Zone 2 Kiln Line | 1504 | `mc-zone2:5000` | [mc_zone2.json](mc_zone2.json) | 9 / 129 |
| SLMP | Demo 02 · Zone 4, gồm silo dùng chung SL-401 | 1505 | `slmp-zone4:5000` | [slmp_zone4.json](slmp_zone4.json) | 8 / 76 |

Dùng `127.0.0.1` khi Edge chạy trực tiếp trên máy Docker. Edge ở cùng mạng Compose dùng cột endpoint nội bộ. Edge chạy trên máy khác dùng IP và cổng được công bố trên máy Docker. Cấu hình mặc định bind loopback.

### Xác định nguồn của thiết bị

Chọn đúng dòng trong bảng endpoint trước khi đọc JSON. Cùng một thiết bị có thể xuất hiện trên nhiều giao thức, ví dụ SL-301 qua S7comm Demo 02 và MC Demo 02. Dùng lệnh đọc và thứ tự byte của giao thức ở dòng đã chọn.

- `block.source` là demo nguồn, theo dạng `demo-01` hoặc `demo-02`.
- `block.locations[]` ghi rõ `zone` và `line` bằng mã simulator. SL-401 thuộc cả Z03 và Z04, với `line: null` ở cả hai vì đây là silo dùng chung. Trường `zone` cấp file của SLMP là phạm vi endpoint phục vụ.
- `block.device` là mã thiết bị. `block.process`, khi có, là mã đường dẫn quy trình gốc. Một thiết bị có thể có nhiều khối, như PH-301. Luôn duyệt hết các khối của endpoint.
- Dùng `block.tags[].tag_id` làm tên tag xuất ra. Địa chỉ đọc lấy từ số DB hoặc thanh ghi theo mục 2. Giữ endpoint và mã thiết bị trong dữ liệu xuất để truy về nguồn.


## 2. Cấu hình lệnh đọc

| Giao thức | Driver và tham số | Một request cho mỗi khối |
|---|---|---|
| S7comm | Siemens S7 Classic / ISO-on-TCP, rack 0, slot 1 | Read Var vùng DB, số DB = `block.db`, byte offset = 0, số byte = `block.size`. Ví dụ API Python `client.db_read(block["db"], 0, block["size"])`. |
| Modbus TCP | Unit ID 1, FC04 Read Input Registers | Offset 0-based = `(block.db - 101) * 100`, số thanh ghi = `block.size / 2`. Tag nằm tại offset tuyệt đối `(block.db - 101) * 100 + tag.offset / 2`. Trên phần mềm hiển thị tham chiếu 3xxxx, offset 0 tương ứng 30001. |
| MC và SLMP | MELSEC-Q qua TCP, 3E Binary, Batch Read `0x0401`, subcommand `0x0000`, vùng word D. Network 0, station `0xFF`, module I/O `0x03FF`, multidrop 0 | Đọc từ `D{block.start_register}` với `block.word_count` word. Địa chỉ D là số thập phân. `tag.address` là địa chỉ tuyệt đối và `tag.word_offset` là vị trí tương đối trong mảng word. |

`db` ở Modbus là ID dùng tính offset. Hai endpoint Modbus đều bắt đầu từ ID 101, nên dùng đúng mapping theo cổng. `db` ở MC và SLMP là ID nội bộ. Modbus, MC và SLMP dùng các khối rời. Đọc trong ranh giới một khối, vì đọc qua khoảng trống hoặc vượt cuối khối sẽ trả lỗi địa chỉ. Các adapter Modbus, MC và SLMP phục vụ đọc dữ liệu.

## 3. Giải mã và xuất dữ liệu

Đọc JSON UTF-8. Kiểm tra `layout_version == 1`. Trong `s7comm.json`, chọn mảng khối từ `profiles["demo-01"]` hoặc `profiles["demo-02"]` theo bảng endpoint. Ba JSON còn lại dùng mảng `blocks`. Với mỗi khối, duyệt `tags[]`. Mỗi tag có `tag_id`, `offset` tính bằng **byte** kể từ đầu khối, `type`, `unit` và `valid_bit`. ENUM có thêm `codes` theo dạng nhãn → mã số. Mỗi khối có header 12 byte hoặc 6 word, tiếp theo là 4 byte hoặc 2 word mỗi tag. Nếu thư viện trả mảng word, lấy index bằng `tag.offset / 2`.

| Trường | S7comm | Modbus TCP | MC / SLMP |
|---|---|---|---|
| Freshness | Byte 0 | Word 0 | Word 0 |
| Dự phòng | Byte 1–3 | Word 1 | Word 1 |
| `time_s`, signed Int32 | Byte 4–7, big-endian | Word 2–3, word cao trước | Word 2–3, word thấp trước |
| Mask hợp lệ, UInt32 | Byte 8–11, big-endian | Word 4–5, word cao trước | Word 4–5, word thấp trước |
| REAL, IEEE 754 Float32 | 4 byte big-endian tại `tag.offset` | 2 word tại `tag.offset / 2`, word cao trước, byte big-endian | 2 word tại `tag.word_offset`, word thấp trước, byte little-endian |
| BOOL / ENUM | Byte đầu của slot | Word đầu của slot | Word đầu của slot |

BOOL dùng 0/1. ENUM tra ngược mã thành nhãn theo `codes` của chính tag. Giữ nguyên đơn vị từ JSON, kể cả chuỗi rỗng. Các bộ đếm được khai báo REAL dùng Float32 và biểu diễn chính xác mọi số nguyên đến 16.777.216.

1. Edge chủ động đọc mỗi khoảng 1 giây, tái sử dụng kết nối và đặt timeout, tránh chồng lượt đọc của cùng endpoint. Adapter cập nhật snapshot từ live telemetry khoảng 1 giây.
2. Kiểm tra lỗi giao thức và kích thước phản hồi trước khi giải mã. Với lỗi đọc, xuất `read_error` cho khối liên quan và thử kết nối lại khi cần.
3. Dùng tag khi freshness bằng 1 và `(mask & (1 << valid_bit)) != 0`. Bit 0 là bit thấp nhất của mask sau khi giải mã. Freshness bằng 0 khi chưa có mẫu hoặc khi nguồn ngừng tiến khoảng 5 giây. Payload cũ có thể vẫn còn. Nếu bit tắt thì xuất giá trị `null`, kể cả khi byte dữ liệu có giá trị. Giá trị 0 và false vẫn hợp lệ khi bit bật. Kết quả lab dùng báo cáo gần nhất, bit hợp lệ chỉ bật sau báo cáo đầu tiên.
4. Xuất bản ghi gồm nhà máy, endpoint, khối, `tag_id`, `value`, `unit`, `time_s` và chất lượng. Dùng `factory_id + tag_id` để nhận diện điểm lưu trữ; giữ endpoint để truy vết và chỉ chọn một nguồn ghi chính cho mỗi điểm. So sánh `time_s` trước khi ghép các khối. Đây là thời gian mô phỏng tính bằng giây, có thể bắt đầu lại khi đổi phiên.

### Decoder Python tham chiếu

Dùng driver PLC để đọc khối theo mục 2. Truyền byte payload của DB cho S7comm và mảng thanh ghi từ driver cho các giao thức còn lại. `protocol` nhận một trong các giá trị `s7`, `modbus`, `mc`, `slmp`.

```python
import math
import struct


def decode_block(protocol, block, data):
    if protocol == "s7":
        raw = bytes(data)
        order = ">"
        header = ">B3xiI"
        scalar = ">B"
    elif protocol in ("modbus", "mc", "slmp"):
        order = ">" if protocol == "modbus" else "<"
        raw = struct.pack(f"{order}{len(data)}H", *(word & 0xFFFF for word in data))
        header = f"{order}H2xiI"
        scalar = f"{order}H"
    else:
        raise ValueError(f"Unsupported protocol: {protocol}")

    if len(raw) != block["size"]:
        raise ValueError(f"Expected {block['size']} bytes, got {len(raw)}")
    fresh, time_s, mask = struct.unpack_from(header, raw)
    rows = []
    for tag in block["tags"]:
        value = None
        if fresh != 1:
            quality = "not_fresh"
        elif not mask & (1 << tag["valid_bit"]):
            quality = "invalid_tag"
        else:
            offset = tag["offset"]
            if tag["type"] == "REAL":
                number = struct.unpack_from(f"{order}f", raw, offset)[0]
                value = number if math.isfinite(number) else None
            else:
                code = struct.unpack_from(scalar, raw, offset)[0]
                if tag["type"] == "BOOL":
                    value = bool(code) if code in (0, 1) else None
                elif tag["type"] == "ENUM":
                    value = next((label for label, n in tag["codes"].items() if n == code), None)
                else:
                    raise ValueError(f"Unsupported type: {tag['type']}")
            quality = "good" if value is not None else "decode_error"
        rows.append({"tag_id": tag["tag_id"], "unit": tag["unit"], "value": value,
                     "quality": quality, "time_s": time_s})
    return rows
```

## 4. Ví dụ đối chiếu

| Endpoint | Lệnh đọc khối | Tag cần kiểm tra |
|---|---|---|
| S7 Demo 01 | DB101, byte 0, 104 byte | `CR-101.main_motor.current_a`, byte 16, REAL, bit 1, A. Payload mẫu `43 0C 80 00` tại offset 16 bằng 140,5 A. |
| S7 Demo 02 | DB201, byte 0, 44 byte | `SL-301.level_sensor.measured_level_fraction`, byte 12, REAL, bit 0, %. |
| Modbus Demo 01 | FC04, offset 0, 52 thanh ghi | `CR-101.main_motor.power_kw`, thanh ghi 6–7, REAL, bit 0, kW. |
| Modbus Demo 02 | FC04, offset 100, 52 thanh ghi | `CM-401A.drive.current_a`, thanh ghi 106–107, REAL, bit 0, A. |
| MC Demo 02 | D2000, 22 word | `SL-301.level_sensor.measured_level_fraction`, D2006–D2007, REAL, bit 0, %. |
| SLMP Demo 02 | D4000, 38 word | `SL-401.cell_A.measured_level_fraction`, D4010–D4011, REAL, bit 2, %. |

Ví dụ byte header DB101 `01 00 00 00 00 00 07 19 00 7F FF FF` có freshness 1, `time_s = 1817`, mask bật đủ 23 bit. Với CLI đi kèm python-snap7, đọc thử nguyên DB bằng `s7 read 127.0.0.1 --port 1102 --db 101 --offset 0 --size 104`.

Khi nghiệm thu, đối chiếu số khối và số tag theo bảng endpoint, kiểm tra `time_s` qua vài lượt đọc, thử mẫu có 0 hoặc false hợp lệ và thử ngắt nguồn live cho tới khi freshness về 0. Phân biệt trạng thái có phản hồi nhưng mẫu quá hạn với lỗi kết nối.

## 5. Chạy simulator và kiểm tra với Node-RED

Chạy các lệnh cần dùng từ thư mục gốc simulator.

```powershell
docker compose --profile s7comm up -d --build s7comm
docker compose --profile demo-02 --profile s7comm-demo-02 up -d --build s7comm-demo-02
docker compose --profile modbus up -d --build modbus-tcp
docker compose --profile demo-02 --profile modbus-demo-02 up -d --build modbus-tcp-demo-02
docker compose --profile demo-02 --profile mc-zone2 --profile slmp-zone4 up -d --build mc-zone2 slmp-zone4
```

Các biến đổi cổng host theo thứ tự bảng là `S7COMM_PORT`, `S7COMM_DEMO02_PORT`, `MODBUS_TCP_PORT`, `MODBUS_TCP_DEMO02_PORT`, `MC_ZONE2_PORT`, `SLMP_ZONE4_PORT`. Để công bố các endpoint PLC cho Edge qua LAN, thêm `-f compose.yaml -f compose.lan.yaml` sau `docker compose`, đặt `CEMENT_FACTORY_LAN_IP` thành IPv4 của máy Docker và cho phép kết nối TCP tới các cổng cần dùng.

Ví dụ chạy cả hai endpoint Modbus TCP qua LAN từ thư mục gốc simulator.

```powershell
$env:CEMENT_FACTORY_LAN_IP = '<IPv4 LAN của máy Docker>'
docker compose -f compose.yaml -f compose.lan.yaml --profile demo-02 --profile modbus --profile modbus-demo-02 up -d --build modbus-tcp modbus-tcp-demo-02
```

Edge dùng IP LAN đó với cổng TCP 1502 cho Demo 01 và 1503 cho Demo 02, hoặc cổng host đã cấu hình. Từ máy Edge Windows, kiểm tra kết nối bằng `Test-NetConnection <IP_LAN> -Port 1502` và `Test-NetConnection <IP_LAN> -Port 1503`.

Simulator cần một phiên live đang chạy để có dữ liệu mới. Có thể ghim phiên S7 bằng `S7COMM_SESSION` cho Demo 01 và `S7COMM_DEMO02_SESSION` cho Demo 02.

Nếu Edge có sẵn dự án Node-RED theo giao diện tham chiếu dưới đây, dùng quy trình cấu hình của dự án đó. Các đường dẫn là ví dụ trên host `http://127.0.0.1:1880`. Agent Edge tự triển khai flow và API nếu cần.

| Giao thức | Bảng giá trị | API JSON |
|---|---|---|
| S7comm | `/values` | `/api/values` |
| Modbus TCP | `/modbus/values` | `/api/modbus/values` |
| MC | `/mc/values` | `/api/mc/values` |
| SLMP | `/slmp/values` | `/api/slmp/values` |

Khi simulator thay đổi mapping trong `configs/operating_profiles`, cập nhật bản bàn giao tương ứng và kiểm tra lại công thức địa chỉ, độ dài, phiên bản layout và các ví dụ.
