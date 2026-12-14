# Hướng dẫn Edge đọc S7comm của Cement Factory Simulator

Simulator cập nhật các DB trong RAM từ snapshot telemetry khoảng mỗi giây. Edge là S7comm Classic client, giữ kết nối TCP và chủ động gửi yêu cầu `Read Var`. Server trả các byte tại số DB, offset và độ dài Edge yêu cầu. Tên tag, kiểu dữ liệu và đơn vị do Edge lấy từ bảng mapping.

## Phạm vi đã triển khai

| Nhà máy | Khu vực | S7 trên host | S7 trong mạng Compose | DB | Thiết bị | Tag |
|---|---|---|---|---|---:|---:|
| Demo 01 | Zone 1, Line 1 và Line 2 | `127.0.0.1:1102` | `s7comm:1102` | 101–109 | 9 | 121 |
| Demo 02 | Zone 2, Line 1 | `127.0.0.1:1103` | `s7comm-demo-02:1102` | 201–209 | 8 | 129 |
| **Tổng** | | | | **18 DB** | **17** | **250** |

Zone 1 có 74 tag đo lường/trạng thái và 47 cảnh báo. Zone 2 có 58 tag đo lường/trạng thái, 70 cảnh báo và 1 kết quả lab. Telemetry xuất các tag được đánh dấu `visible: true` trong catalog Explorer. Các phạm vi S7comm được liệt kê đầy đủ trong bảng trên.

Chọn driver **Siemens S7 Classic / ISO-on-TCP**, dùng rack **0**, slot **1** như cấu hình đã kiểm thử cục bộ. Cổng HTTP Explorer và cổng S7 là hai endpoint riêng. Edge trên máy khác dùng IP LAN của máy chạy Docker và cấu hình `compose.lan.yaml`. Các lệnh khởi động và cách đổi cổng nằm trong hướng dẫn [Demo 01](S7comm-Zone1.md) và [Demo 02](S7comm-Demo02-Zone2.md).

### Danh mục DB

Đọc mỗi khối từ offset **0** với số byte trong bảng. PH-301 có 39 tag nên được tách thành hai DB, mỗi DB có mặt nạ hợp lệ riêng.

| Nhà máy | Khu vực | DB | Thiết bị / nhóm dữ liệu | Tag | Byte đọc |
|---|---|---:|---|---:|---:|
| Demo 01 | Z01/L01 | 101 | CR-101 | 23 | 104 |
| Demo 01 | Z01/L01 | 102 | BC-101 | 9 | 48 |
| Demo 01 | Z01/L01 | 103 | ST-101 | 7 | 40 |
| Demo 01 | Z01/L01 | 104 | RC-101 | 17 | 80 |
| Demo 01 | Z01/L01 | 105 | BN-101 | 9 | 48 |
| Demo 01 | Z01/L02 | 106 | WF-201 | 8 | 44 |
| Demo 01 | Z01/L02 | 107 | RM-201 | 26 | 116 |
| Demo 01 | Z01/L02 | 108 | SP-201 | 5 | 32 |
| Demo 01 | Z01/L02 | 109 | FN-201 | 17 | 80 |
| Demo 02 | Z02/L01 | 201 | SL-301 | 8 | 44 |
| Demo 02 | Z02/L01 | 202 | KF-301 | 10 | 52 |
| Demo 02 | Z02/L01 | 203 | PH-301, đo lường và trạng thái | 12 | 60 |
| Demo 02 | Z02/L01 | 204 | PH-301, cảnh báo | 27 | 120 |
| Demo 02 | Z02/L01 | 205 | CF-301 | 18 | 84 |
| Demo 02 | Z02/L01 | 206 | PC-301 | 20 | 92 |
| Demo 02 | Z02/L01 | 207 | KL-301 | 12 | 60 |
| Demo 02 | Z02/L01 | 208 | CL-301, gồm kết quả lab | 14 | 68 |
| Demo 02 | Z02/L01 | 209 | SL-302 | 8 | 44 |

Bảng địa chỉ từng tag có sẵn dưới dạng JSON. Mỗi DB có `db`, `size`, `device`, `process` và danh sách `tags`. Mỗi tag có `tag_id`, `offset` theo byte, `type`, `unit` và `valid_bit`. Kiểu ENUM còn có `codes` ánh xạ từ nhãn sang mã. [Mapping Demo 01](../configs/operating_profiles/s7comm_zone1.json) · [Mapping Demo 02](../configs/operating_profiles/s7comm_zone2.json)

## Cách mã hóa DB

Mỗi DB có **12 byte đầu** và **4 byte cho mỗi tag**. Mọi offset trong mapping là số thập phân tính từ đầu DB.

| Offset | Độ dài | Kiểu | Ý nghĩa |
|---:|---:|---|---|
| 0 | 1 | BYTE | `1` khi snapshot còn mới, `0` khi chưa có snapshot hoặc đã quá hạn |
| 1 | 3 | Dự phòng | Ba byte bằng 0 |
| 4 | 4 | DINT big-endian | `time_s`, thời gian mô phỏng tính bằng giây |
| 8 | 4 | DWORD big-endian | Mặt nạ hợp lệ 32 bit. Bit 0 là bit thấp nhất của số nguyên sau khi giải mã |
| 12 trở đi | 4 mỗi tag | Theo mapping | REAL dùng cả 4 byte. BOOL và ENUM dùng byte đầu, ba byte sau để trống |

| Kiểu mapping | Cách giải mã tại `offset` |
|---|---|
| `REAL` | Float32 IEEE 754 big-endian. Trong Python dùng `struct.unpack_from(">f", raw, offset)` |
| `BOOL` | Đọc một BYTE. `0` là false, `1` là true |
| `ENUM` | Đọc một BYTE rồi tra ngược `codes`. Ví dụ ở chất lượng tín hiệu rung CR-101, `1` là `GOOD`, `2` là `BAD` |

Chỉ dùng giá trị khi byte 0 bằng `1` **và** `(mask & (1 << valid_bit)) != 0`. Giá trị số 0 và BOOL false vẫn là giá trị hợp lệ khi bit tương ứng bật. Khi nguồn ngừng cập nhật khoảng 5 giây, adapter xóa cờ byte 0 và giữ payload cuối. Tag ẩn hoặc thiếu dữ liệu có bit hợp lệ bằng 0 trong mẫu kế tiếp. Riêng `CL-301.lab.free_lime_pct` dùng báo cáo lab gần nhất và chờ báo cáo đầu tiên trước khi bật bit hợp lệ.

## Cách Edge đọc và giải mã

1. Kết nối tới endpoint của nhà máy. Đọc DB từ offset `0` với đúng `size` trong mapping. Với chu kỳ 1 giây, dùng lại kết nối đang mở.
2. Giải mã 12 byte đầu. Nếu yêu cầu đọc thành công nhưng cờ snapshot bằng `0`, đánh dấu dữ liệu quá hạn hoặc chưa có mẫu. Nếu đọc thất bại, đánh dấu lỗi kết nối hoặc lỗi giao thức.
3. Với từng tag, kiểm tra bit hợp lệ rồi giải mã tại `offset`. Gắn `tag_id` và `unit` từ mapping. Có thể xuất `null` cho tag chưa hợp lệ.
4. Nếu ghép nhiều DB thành một bản ghi chung, so `time_s` của các DB. Các khối được đọc và cập nhật riêng nên có thể rơi vào hai giây mô phỏng khác nhau. Sau khi kết nối lại hoặc đổi phiên mô phỏng, `time_s` có thể bắt đầu lại.

### Ví dụ DB101

Phần đầu của một snapshot đã đọc từ CR-101:

```text
0000  01 00 00 00 00 00 07 19 00 7F FF FF 43 11 80 00
0010  43 0C 80 00 ...
```

`0000` và `0010` ở đầu dòng là offset hex. Byte `00 00 07 19` tại offset 4 giải mã ra `1817` giây. Mặt nạ `00 7F FF FF` xác nhận 23 tag hợp lệ. Dòng `0010` bắt đầu ở offset thập phân 16. Bốn byte `43 0C 80 00` giải mã thành `140,5` và mapping gắn tên `CR-101.main_motor.current_a`, đơn vị `A`.

### Ví dụ Python đọc nguyên DB và xuất JSON

Chạy từ thư mục gốc dự án với môi trường Python đã cài `python-snap7`. Đổi mapping, cổng và DB thành `s7comm_zone2.json`, `1103` và `201` để thử Demo 02.

```python
import json
import struct
from pathlib import Path

from s7 import Client


def decode_db(raw, block):
    if len(raw) != block["size"]:
        raise ValueError(f"Expected {block['size']} bytes, received {len(raw)}")
    fresh, time_s, mask = struct.unpack_from(">B3xiI", raw)
    tags = []
    for tag in block["tags"]:
        offset = tag["offset"]
        valid = fresh == 1 and bool(mask & (1 << tag["valid_bit"]))
        value = None
        if valid:
            if tag["type"] == "REAL":
                value = struct.unpack_from(">f", raw, offset)[0]
            elif tag["type"] == "BOOL":
                value = bool(raw[offset])
            elif tag["type"] == "ENUM":
                labels = {code: label for label, code in tag["codes"].items()}
                value = labels.get(raw[offset])
                valid = value is not None
            else:
                raise ValueError(f"Unsupported type: {tag['type']}")
        tags.append({"tag_id": tag["tag_id"], "value": value,
                     "unit": tag["unit"], "valid": valid})
    return {"db": block["db"], "device": block["device"],
            "fresh": fresh == 1, "time_s": time_s, "tags": tags}


mapping_path = Path("configs/operating_profiles/s7comm_zone1.json")
mapping = json.loads(mapping_path.read_text(encoding="utf-8"))
block = next(block for block in mapping["blocks"] if block["db"] == 101)
client = Client()
try:
    client.connect("127.0.0.1", 0, 1, 1102)
    raw = client.db_read(block["db"], 0, block["size"])
    print(json.dumps(decode_db(raw, block), ensure_ascii=False, indent=2))
finally:
    client.disconnect()
```

### Kiểm tra nhanh bằng PowerShell

```powershell
# Demo 01, đọc toàn bộ Crusher CR-101 dưới dạng hex
.\.venv\Scripts\s7.exe read 127.0.0.1 --port 1102 --db 101 --offset 0 --size 104

# Demo 02, đọc mức liệu SL-301 đã giải mã thành REAL
.\.venv\Scripts\s7.exe read 127.0.0.1 --port 1103 --db 201 --offset 12 --type real
```
