# Dashboard Grafana giám sát tổng quan nhà máy xi măng

Đề xuất một dashboard một trang để người vận hành nhìn nhanh dòng sản xuất, tồn kho đệm và sự cố đang ảnh hưởng tới nhà máy. Dùng cùng mẫu cho Demo 01 và Demo 02, mỗi bản gắn cố định datasource TDengine của nhà máy tương ứng. Tiêu đề hiển thị rõ tên nhà máy. Schema và quy tắc chất lượng nằm trong [thiết kế TDengine](Factory-TDengine-Design.md).

## Dashboard tham chiếu trên máy chạy Grafana local

[Cement Factory · Tổng quan vận hành nhà máy](http://127.0.0.1:3000/d/cement-factory-live/cement-factory-c2b7-tong-quan-van-hanh-nha-may?from=now-15m&to=now&timezone=browser&refresh=1s) có UID `cement-factory-live`, dùng cửa sổ 15 phút gần nhất, múi giờ trình duyệt và refresh 1 giây. Theo [JSON provision của simulator](../../docker/telemetry/dashboards/cement.json), dashboard có 16 Stat, 2 Time series và 1 Table.

- Hàng đầu dùng Stat cho số thiết bị đang chạy, trip và cảnh báo, xuất hàng ước tính và xuất rời hiện tại.
- Bốn Zone và các giá trị tức thời như cân băng, cấp lò, mức clinker, mức ô A/B, tuyến bao và khối lượng trên cân xe cũng dùng Stat.
- Hai Time series theo dõi lưu lượng qua các công đoạn và mức tồn tại các điểm đệm. Table liệt kê cảnh báo và trip đang hoạt động.

URL loopback trên dùng tại máy có Grafana local. Hai Factory trên VPS cung cấp nguồn dữ liệu. Agent phía Edge dùng URL Grafana và datasource TDengine của môi trường Edge khi triển khai mẫu này. Xem [endpoint nguồn trên VPS](VPS-Factory-Endpoints.md).

Các trend và bảng cảnh báo đã phù hợp với mục đích của chúng. Phần cần cải thiện là dãy Stat cho Zone, mức silo và trạng thái thiết bị. Những giá trị này dễ đọc hơn khi panel cho thấy quan hệ giữa công đoạn, ngưỡng đầy/cạn hoặc thời lượng chạy/dừng.

## Bố cục một trang

| Vị trí | Nội dung | Nguồn TDengine |
|---|---|---|
| Hàng trên | Bốn chỉ số chính: cấp nguyên liệu, clinker sau làm nguội, xi măng mịn từ Mill A/B và xuất hàng. Chỉ số xuất hàng hiển thị riêng bao/phút và tấn ròng của xe hiện tại. Hiển thị thêm thời điểm dữ liệu mới nhất. | Hai supertable realtime |
| Hàng giữa | Bốn cột theo dòng công nghệ **Z01 → Z02 → Z03 → Z04**. Mỗi cột có thiết bị chính, trạng thái RUN/TRIP nếu có và một vài giá trị đại diện. Z03 hiện hai nhánh Mill A/B; Z04 hiện đóng bao và xuất rời. | Hai supertable realtime |
| Hàng dưới | Trend theo thời gian của lưu lượng chính và mức tồn kho SL-301, SL-302, SL-401. Tách lưu lượng t/h khỏi biểu đồ mức %. | `cement_realtime.analog_samples` |
| Cuối trang | Bảng sự kiện gần đây gồm thời gian, Zone, thiết bị và trạng thái bật/xóa. Bên cạnh là tình trạng nguồn thu theo endpoint. | Hai supertable event và thời điểm mẫu realtime gần nhất |

Thanh trên cùng chỉ cần bộ lọc thời gian; mặc định có thể dùng 15 phút gần nhất và refresh 5 giây nếu Edge thu mỗi giây. Giữ bốn Zone cùng xuất hiện để người vận hành thấy ảnh hưởng giữa các công đoạn. Khi cả hai Mill có lưu lượng cùng đơn vị và dữ liệu hợp lệ, có thể hiện tổng A+B kèm giá trị từng nhánh. Nếu thiếu một nhánh, hiển thị phạm vi dữ liệu đang có.

## Chọn loại panel

| Nội dung | Panel đề xuất | Cách đọc |
|---|---|---|
| Tổng thiết bị đang chạy, số trip, các chỉ số sản lượng chính | **Stat** | Giữ vài chỉ số cần đọc ngay. Ghi đơn vị và kỳ tính. Tách bao/phút khỏi tấn ròng của xe hiện tại. |
| Dòng công nghệ Z01 → Z04 | **Canvas** | Dùng bốn cụm nối theo hướng dòng liệu, thể hiện Mill A/B và hai tuyến xuất. Gắn một vài giá trị tại điểm chuyển giao, dùng màu trạng thái cho thiết bị có feedback. |
| Mức SL-301, SL-302, SL-401 A/B | **Bar gauge** | Xếp các mức phần trăm trên cùng thang 0–100%. Chỉ đặt ngưỡng khi có cấu hình hoặc catalog xác nhận. Người vận hành thấy ngay điểm nào gần đầy hoặc cạn. |
| RUN, STOP, TRIP của thiết bị chính | **State timeline** | Một hàng mỗi thiết bị. Thấy được thời điểm đổi trạng thái và khoảng thời gian dừng. Mẫu thiếu hoặc quá hạn hiện UNKNOWN. |
| Lưu lượng các công đoạn và mức tồn theo thời gian | **Time series** | Hai biểu đồ riêng cho t/h và %. Giữ khoảng trống khi thiếu mẫu và dùng annotation cho trip hoặc gián đoạn nếu cần đối chiếu. |
| Cảnh báo đang hoạt động và sự kiện gần đây | **Table** | Bảng hoạt động dùng trạng thái hợp lệ gần nhất. Bảng lịch sử dùng event bật/xóa, với thời gian, thiết bị và loại sự kiện. |
| Tình trạng endpoint thu thập | **Table** | Mỗi endpoint một dòng, có giao thức, trạng thái và tuổi mẫu cuối để phân biệt máy dừng với Edge mất dữ liệu. |

Ưu tiên triển khai Stat, Bar gauge, Time series và Table trước. Thêm State timeline khi đã lưu BOOL/ENUM theo thời gian. Canvas sử dụng các điểm trọng yếu của nhà máy để giữ trang tổng quan dễ đọc.

## Chỉ số gợi ý theo công đoạn

| Zone | Panel ưu tiên |
|---|---|
| Z01 · Chuẩn bị nguyên liệu | Dòng motor máy đập, tốc độ băng tải, mức kho/phễu, cấp liệu và trạng thái hệ nghiền liệu |
| Z02 · Sản xuất clinker | Mức silo bột liệu, lưu lượng cấp lò, nhiệt độ và áp suất cyclone, tốc độ lò, mức silo clinker |
| Z03 · Nghiền xi măng | Lưu lượng cấp theo Mill, dòng motor nghiền, tốc độ phân ly, lưu lượng quạt và hồi lưu khi đã thu |
| Z04 · Đóng bao và xuất hàng | Mức từng ngăn SL-401, lưu lượng cấp, khối lượng bao, năng suất đóng bao và khối lượng xi măng ròng trên xe |

Chỉ dựng panel cho các điểm đã được cấu hình thu, đối chiếu tag và đơn vị với [catalog](equipment_tags.json). Mapping PLC hiện có của Demo 01 bao phủ Z01. Demo 02 có PLC cho Z02, Z03–L01 và Z04. Các khu vực hoặc điểm khác hiển thị khi Edge thu bổ sung qua MQTT/OPC UA. Hai Zone có thể cùng liên kết tới một chuỗi của SL-401 theo danh mục thiết bị dùng chung.

## Quy tắc hiển thị

- **Giá trị realtime.** Dùng time series cho số đo, state timeline cho BOOL/ENUM. Tách biểu đồ có đơn vị khác nhau hoặc gắn trục và đơn vị rõ ràng. Hiển thị giá trị thiếu hoặc quá hạn bằng trạng thái tương ứng, giữ số 0 và false khi mẫu hợp lệ.
- **Trạng thái thiết bị.** Với hai feedback hợp lệ, ưu tiên TRIP, sau đó RUN, rồi STOP. Khi thiếu tín hiệu cần thiết, hiển thị UNKNOWN. WS-502 chỉ có trip feedback trong mapping PLC; hiển thị trạng thái trip và chất lượng của điểm đó.
- **Sự kiện.** Dùng bảng hoặc annotation để đặt các lần đổi trạng thái lên biểu đồ trend. Với thẻ alarm đang hoạt động, lấy trạng thái hợp lệ gần nhất nếu Edge thu tag alarm realtime, hoặc dùng trạng thái đã lưu có baseline từ bộ thu. Chỉ đếm event bật/xóa trong khoảng thời gian đang chọn khi panel có nhãn số lần phát sinh.
- **Timestamp.** Trục thời gian và bộ lọc dùng `ts` phía Edge. Nếu có `sim_time_s`, hiển thị trường này trong chi tiết để đối chiếu phiên mô phỏng.

## Truy vấn tham chiếu

Agent gắn bộ lọc thời gian của plugin Grafana đang dùng vào các truy vấn. Tên subtable dưới đây theo ví dụ trong thiết kế TDengine.

```sql
SELECT ts, value, read_quality
FROM cement_realtime.cr101_main_motor_current_a
WHERE ts >= NOW - 15m
ORDER BY ts;

SELECT ts, equipment_id, point_id, event_type, active
FROM cement_events.equipment_events
WHERE ts >= NOW - 15m AND zone_id = 'Z01' AND line_id = 'L01'
ORDER BY ts DESC;
```

Kiểm tra datasource bằng một điểm đã đọc ở từng Edge. Sau đó xác nhận bộ lọc Zone/Line, giá trị 0/false, một chuyển trạng thái thiết bị và một lần mất kết nối hiển thị đúng trên các panel tương ứng.
