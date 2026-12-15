# Hướng dẫn Edge đọc MC và SLMP

Cả hai service đọc live telemetry từ **Demo 02** khoảng mỗi giây. Edge dùng **TCP, 3E Binary, profile MELSEC-Q**, lệnh Batch Read `0x0401`, subcommand `0x0000` và vùng word `D`. Tham số đích là network `0`, station `0xFF`, module I/O `0x03FF` và multidrop `0`. Giao diện phục vụ đọc thanh ghi. Yêu cầu ghi hoặc lệnh điều khiển CPU trả lỗi.

| Service | Khu vực | Host mặc định | Trong Compose | Mapping JSON |
|---|---|---|---|---|
| `mc-zone2` | Z02 · Kiln Line | `127.0.0.1:1504` | `mc-zone2:5000` | [mc_zone2.json](../configs/operating_profiles/mc_zone2.json) |
| `slmp-zone4` | Z04 · Đóng bao và xuất hàng, gồm silo SL-401 dùng chung | `127.0.0.1:1505` | `slmp-zone4:5000` | [slmp_zone4.json](../configs/operating_profiles/slmp_zone4.json) |

```powershell
docker compose --profile demo-02 --profile mc-zone2 --profile slmp-zone4 up -d --build mc-zone2 slmp-zone4
```

Đổi cổng host qua `MC_ZONE2_PORT` và `SLMP_ZONE4_PORT`. Nếu Edge chạy trên máy khác, đặt `CEMENT_FACTORY_LAN_IP` bằng IPv4 của máy Docker, thêm `-f compose.yaml -f compose.lan.yaml` sau `docker compose` và cho phép TCP inbound trên các cổng đã cấu hình.

## Khối thanh ghi

Địa chỉ `D` dưới đây dùng số thập phân. Đọc mỗi khối từ `start_register` với đúng `word_count`. Có thể đọc một phần khối, chẳng hạn chỉ hai word của một tag REAL. Khoảng trống và yêu cầu vượt ranh giới khối trả lỗi địa chỉ.

| MC Zone 2 | Bắt đầu | Word | Tag |
|---|---:|---:|---:|
| SL-301 | D2000 | 22 | 8 |
| KF-301 | D2100 | 26 | 10 |
| PH-301 · Đo lường và trạng thái | D2200 | 30 | 12 |
| PH-301 · Cảnh báo | D2300 | 60 | 27 |
| CF-301 | D2400 | 42 | 18 |
| PC-301 | D2500 | 46 | 20 |
| KL-301 | D2600 | 30 | 12 |
| CL-301 · Gồm kết quả lab | D2700 | 34 | 14 |
| SL-302 | D2800 | 22 | 8 |
| **Tổng** | | | **129** |

| SLMP Zone 4 | Bắt đầu | Word | Tag |
|---|---:|---:|---:|
| SL-401 · Silo dùng chung | D4000 | 38 | 16 |
| FD-501 | D4100 | 22 | 8 |
| PK-501 | D4200 | 28 | 11 |
| BC-501 | D4300 | 34 | 14 |
| LD-501 | D4400 | 28 | 11 |
| FD-502 | D4500 | 22 | 8 |
| SP-502 | D4600 | 10 | 2 |
| WS-502 | D4700 | 18 | 6 |
| **Tổng** | | | **76** |

## Giải mã và đặt tên tag

| Word offset | Kiểu | Ý nghĩa |
|---:|---|---|
| 0 | UINT16 | `1` khi snapshot còn mới, `0` khi chưa có mẫu hoặc quá hạn khoảng 5 giây |
| 1 | UINT16 | Dự phòng, bằng 0 |
| 2–3 | INT32 | `time_s`, thời gian mô phỏng tính bằng giây |
| 4–5 | UINT32 | Mặt nạ hợp lệ. Bit 0 là bit thấp nhất |
| 6 trở đi | 2 word mỗi tag | REAL dùng cả hai word. BOOL và ENUM dùng word đầu, word thứ hai bằng 0 |

Mỗi word truyền little-endian. Giá trị 32 bit dùng **word thấp trước**. JSON cung cấp `tag_id`, `address` tuyệt đối, `word_offset` trong khối, `type`, `unit`, `valid_bit` và `codes` cho ENUM. Trường `offset` là byte offset, bằng hai lần `word_offset`. `db` là ID khối nội bộ phục vụ lấy snapshot. Giá trị chỉ hợp lệ khi word 0 bằng 1 và bit `valid_bit` được bật. Bộ đếm công bố dưới dạng REAL có độ chính xác nguyên tới 16.777.216. Kết quả lab dùng báo cáo mới nhất và chờ lượt báo cáo đầu tiên trước khi bật bit hợp lệ.

Ví dụ, mức SL-301 là `Float32` tại `D2006`, đơn vị `%`, valid bit 0. Với Kepware, đặt Address = `D2006` và Data Type = `Float`; đọc header từ `D2000` khi cần đánh giá độ mới và tính hợp lệ.

## Đọc thử bằng Python

```powershell
python -m pip install pymcprotocol==0.3.0 plc-comm-slmp==5.2.0
```

Ví dụ chạy từ thư mục gốc, đọc khối đầu của từng service rồi in các tag.

```python
import json
import struct
from pathlib import Path

from pymcprotocol import Type3E
from slmp import SlmpClient, SlmpTarget
from slmp.utils import read_words_single_request_sync


def show_first_block(filename, read_words):
    mapping = json.loads(Path("configs/operating_profiles", filename).read_bytes())
    block = mapping["blocks"][0]
    words = read_words(f"D{block['start_register']}", block["word_count"])
    if len(words) != block["word_count"]:
        raise ValueError("Unexpected response length")
    raw = struct.pack(f"<{len(words)}H", *(word & 0xFFFF for word in words))
    fresh, time_s, mask = struct.unpack_from("<H2xiI", raw)
    print(block["device"], time_s)
    for tag in block["tags"]:
        value = None
        if fresh == 1 and mask & (1 << tag["valid_bit"]):
            if tag["type"] == "REAL":
                value = struct.unpack_from("<f", raw, tag["offset"])[0]
            else:
                word = words[tag["word_offset"]] & 0xFFFF
                value = bool(word) if tag["type"] == "BOOL" else next(
                    (name for name, code in tag["codes"].items() if code == word), None
                )
        print(tag["tag_id"], value, tag["unit"])


mc = Type3E(plctype="Q")
mc.connect("127.0.0.1", 1504)
try:
    show_first_block("mc_zone2.json", mc.batchread_wordunits)
finally:
    mc.close()

target = SlmpTarget(network=0, station=0xFF, module_io=0x03FF, multidrop=0)
with SlmpClient("127.0.0.1", 1505, transport="tcp",
                plc_profile="melsec:qnu", default_target=target) as slmp:
    show_first_block(
        "slmp_zone4.json", lambda address, count: read_words_single_request_sync(slmp, address, count)
    )
```
