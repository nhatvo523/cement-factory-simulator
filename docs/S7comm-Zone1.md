# S7comm cho Zone 1

Zone 1 gồm hai line và 121 tag công khai của cấu hình mặc định. Server lấy snapshot từ Explorer, cập nhật các DB trong RAM mỗi giây và phục vụ đọc S7comm Classic. Bảng địa chỉ từng tag, đơn vị và mã enum nằm trong [s7comm_zone1.json](../configs/operating_profiles/s7comm_zone1.json).

Snapshot telemetry chỉ xuất các tag có `visible: true` trong catalog, theo quy tắc của bảng thông số vận hành và cảnh báo trong Explorer. Cả 121 tag Zone 1 hiện đáp ứng điều kiện này. Nếu một tag trong mapping bị ẩn, ô DB vẫn giữ địa chỉ cũ và bit hợp lệ của tag được xóa trong mẫu tiếp theo.

| Line | Thiết bị | DB | Measurements | Alarms | Byte |
| --- | --- | --- | ---: | ---: | ---: |
| L01 | CR-101 | DB101 | 11 | 12 | 104 |
| L01 | BC-101 | DB102 | 7 | 2 | 48 |
| L01 | ST-101 | DB103 | 3 | 4 | 40 |
| L01 | RC-101 | DB104 | 15 | 2 | 80 |
| L01 | BN-101 | DB105 | 4 | 5 | 48 |
| L02 | WF-201 | DB106 | 6 | 2 | 44 |
| L02 | RM-201 | DB107 | 12 | 14 | 116 |
| L02 | SP-201 | DB108 | 4 | 1 | 32 |
| L02 | FN-201 | DB109 | 12 | 5 | 80 |
| **Tổng** | | | **74** | **47** | |

## Cách giải mã

| Byte | Định dạng | Ý nghĩa |
| --- | --- | --- |
| 0 | BYTE | `1` khi snapshot còn mới, `0` khi chưa có mẫu hoặc ngừng cập nhật quá 5 giây |
| 1–3 | Dự phòng | Luôn bằng 0 |
| 4–7 | DINT big-endian | Thời gian mô phỏng tính bằng giây |
| 8–11 | DWORD big-endian | Bit `valid_bit` của mỗi tag, với bit 0 là bit thấp nhất |
| Từ 12 | Slot 4 byte mỗi tag | REAL big-endian, hoặc BOOL/ENUM trong byte đầu slot |

Đọc BOOL dưới dạng BYTE ở `offset` rồi đổi `0/1` thành false/true. ENUM dùng bảng `codes` của từng tag. Mã 0 dành cho giá trị thiếu. Chỉ dùng tag khi byte 0 bằng 1 và bit tương ứng trong DWORD được bật. Ví dụ, `DB101.DBD12` là công suất motor chính **kW**. Khi mất cập nhật, server giữ giá trị cuối trong RAM và xóa cờ snapshot.

## Chạy

```powershell
docker compose --profile s7comm up -d --build s7comm
```

Edge trên máy host đọc qua `127.0.0.1:1102`. Edge trong cùng mạng Compose dùng `s7comm:1102`. Với Edge trên máy khác, dùng địa chỉ LAN theo cấu hình `compose.lan.yaml`. Nếu driver chỉ hỗ trợ TCP 102, đặt `S7COMM_PORT=102` trên host. Có thể thử rack 0, slot 1 như phép kiểm tra local và đối chiếu với driver đích.

Adapter ghim vào phiên live đầu tiên nhận được. Nếu phiên biến mất, chế độ tự động chọn lại phiên từ Explorer. Đặt `S7COMM_SESSION` thành ID phiên Explorer để chỉ đọc đúng phiên đó. Phiên được cấu hình mà không tồn tại sẽ làm dữ liệu quá hạn, cho đến khi khởi động lại adapter với phiên hợp lệ.
