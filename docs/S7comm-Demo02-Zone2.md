# S7comm Zone 2 của Demo 02

Explorer Demo 02 mở trên cổng host `8001`. Adapter lấy snapshot từ `http://cement-factory-demo-02:8000` trong mạng Compose và phục vụ S7comm Classic trên cổng host `1103`.

```powershell
docker compose --profile demo-02 --profile s7comm-demo-02 up -d --build s7comm-demo-02
```

Edge trên host dùng `127.0.0.1:1103`. Edge trong mạng Compose dùng `s7comm-demo-02:1102`. Với Edge trên máy khác, dùng cả `compose.yaml` và `compose.lan.yaml` cùng `CEMENT_FACTORY_LAN_IP`. Có thể đổi cổng host bằng `S7COMM_DEMO02_PORT` hoặc ghim phiên Explorer bằng `S7COMM_DEMO02_SESSION`.

| DB | Thiết bị | Dữ liệu | Tag | Byte |
|---|---|---|---:|---:|
| DB201 | SL-301 | Đo lường và cảnh báo | 8 | 44 |
| DB202 | KF-301 | Đo lường và cảnh báo | 10 | 52 |
| DB203 | PH-301 | Đo lường và trạng thái | 12 | 60 |
| DB204 | PH-301 | Cảnh báo | 27 | 120 |
| DB205 | CF-301 | Đo lường và cảnh báo | 18 | 84 |
| DB206 | PC-301 | Đo lường và cảnh báo | 20 | 92 |
| DB207 | KL-301 | Đo lường và cảnh báo | 12 | 60 |
| DB208 | CL-301 | Đo lường, cảnh báo và kết quả lab | 14 | 68 |
| DB209 | SL-302 | Đo lường và cảnh báo | 8 | 44 |

Bảng [mapping Zone 2](../configs/operating_profiles/s7comm_zone2.json) chứa 129 tag, gồm 58 đo lường/trạng thái, 70 cảnh báo và 1 kết quả lab. Header và cách giải mã theo [quy ước S7comm Zone 1](S7comm-Zone1.md#cách-giải-mã). PH-301 có 39 tag nên dùng hai DB để mỗi DB giữ được mặt nạ hợp lệ 32 bit.

Tag lab `CL-301.lab.free_lime_pct` trả về kết quả đã báo cáo gần nhất. Bit hợp lệ của tag ở trạng thái 0 cho tới khi simulator có báo cáo đầu tiên. Thời gian ở byte 4 của DB208 là thời điểm snapshot mô phỏng.
