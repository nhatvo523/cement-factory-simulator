# Cement Factory Simulator V1

[Tài liệu và báo cáo kỹ thuật](docs/README.md).

- `UI/Explorer.html` mở trực tiếp trong trình duyệt để tra cứu sơ đồ và đặc tả.
- `src/factory_sim/` chứa backend Python và các model dùng chung.
- `configs/model_types/` đăng ký model, cổng, đơn vị và phạm vi tham số.
- `configs/plants/` khai báo thiết bị cụ thể, kết nối và tồn kho ban đầu.
- `configs/scenarios/` khai báo thay đổi tham số theo thời gian.
- `tests/` kiểm tra cân bằng, tín hiệu SCADA, API và hồi quy kịch bản xuyên zone.

## Chạy dự án trên máy mới

1. Cài Python 3.10 trở lên. Backend chỉ dùng thư viện chuẩn nên không cần cài thêm gói bằng `pip`.
2. Clone repo bằng Git.

   ```bash
   git clone https://github.com/nhatvo523/cement-factory-simulator.git
   cd cement-factory-simulator
   ```

   Nếu tải ZIP, giải nén và mở terminal tại thư mục chứa `README.md`, `src/`, `configs/` và `UI/`. Trong VS Code, mở chính thư mục đó rồi chọn **Terminal → New Terminal**.
3. Chạy lệnh tương ứng với hệ điều hành và giữ terminal mở.

### Windows (PowerShell)

```powershell
py -3 --version
$env:PYTHONPATH = "src"
py -3 -m factory_sim.server
```

Nếu máy dùng lệnh `python` thay cho `py`, chạy `python --version` và `python -m factory_sim.server` sau khi đặt `PYTHONPATH`.

### macOS và Linux

```bash
python3 --version
export PYTHONPATH=src
python3 -m factory_sim.server
```

### Mở và dừng Explorer

Mở [Explorer tại localhost](http://127.0.0.1:8000/) và chọn một thiết bị để mở cửa sổ **Thông số vận hành**. Cột phải hiển thị hồ sơ kỹ thuật. Chế độ live chạy liên tục theo thời gian thực, một bước mô hình mỗi giây. Ngay dưới thông số, chọn một hoặc nhiều lỗi rồi bấm **Áp dụng lỗi đã chọn**. Máy chủ bắt đầu lịch lỗi từ bước kế tiếp. Các ca ramp có sự kiện tiếp theo theo `offset_s`. **Đặt lại mô phỏng** khởi tạo phiên mới. Phiên live nằm trong bộ nhớ máy chủ. Muốn lưu kết quả chạy, dùng lệnh export JSON ở dưới. Tệp HTML mở trực tiếp vẫn dùng được để tra cứu sơ đồ và đặc tả.

Nhấn **Ctrl+C** trong terminal để dừng. Nếu cổng 8000 đang được sử dụng, thêm `--port 8001` vào lệnh khởi động và mở [Explorer ở cổng 8001](http://127.0.0.1:8001/). Nếu gặp `No module named 'factory_sim'`, kiểm tra terminal đang ở thư mục gốc và chạy lại lệnh đặt `PYTHONPATH` trong terminal đó.

### Xuất dữ liệu mẫu và chạy kiểm thử

Chạy trong terminal đã đặt `PYTHONPATH`. Các lệnh dưới đây dùng Windows PowerShell. Thay `py -3` bằng `python3` trên macOS hoặc Linux.

```powershell
py -3 -m factory_sim configs/scenarios/baseline.json --output runs/baseline.json
py -3 -m unittest discover -s tests -v
```

Đổi tên kịch bản thành `crusher_stop`, `fan_derate` hoặc `downstream_feed_stop` để sinh dữ liệu tương ứng. Các tệp JSON trong `runs/` có ID plant, ID kịch bản, đơn vị, danh mục tag và chuỗi số đo. Mốc thời gian của frame là cuối bước tính. Sự kiện được áp dụng từ đầu bước.

## Chạy bằng Docker

Chạy các lệnh từ thư mục gốc repo với Docker Engine ở chế độ Linux containers. Lần build đầu có thể cần tải image Python. Explorer và các ca mô phỏng dùng dữ liệu trong image, không cần kết nối Internet khi chạy.

```bash
docker build -t cement-factory-demo .
docker run -d --name cement-factory-demo -p 127.0.0.1:8000:8000 --mount source=cement-factory-runs,target=/app/runs cement-factory-demo
```

Mở [Explorer](http://127.0.0.1:8000/) và dùng `docker ps` để xem trạng thái healthcheck. Container có một cổng HTTP. Nếu cổng 8000 trên máy đã được sử dụng, đổi phần ánh xạ thành `-p 127.0.0.1:8001:8000` và mở [cổng 8001](http://127.0.0.1:8001/).

Để xuất kịch bản baseline vào volume và chép kết quả về thư mục hiện tại trên máy:

```bash
docker exec cement-factory-demo python -m factory_sim configs/scenarios/baseline.json --output /app/runs/baseline.json
docker cp cement-factory-demo:/app/runs/baseline.json ./baseline.json
```

Dừng và gỡ container bằng `docker stop cement-factory-demo` và `docker rm cement-factory-demo`. Volume `cement-factory-runs` giữ kết quả để dùng lại lần sau.

Để chạy 76 test, build đích `test`. Đích này có tests và fixture hồi quy. Image demo chỉ chứa các tệp cần cho vận hành.

```bash
docker build --target test -t cement-factory-test .
docker run --rm --network none cement-factory-test
```

Kiểm thử hồi quy so sánh từng trường với chuỗi tham chiếu V1. Giá trị dấu phẩy động dùng sai số tương đối `1e-9` và tuyệt đối `1e-12`. Sự kiện, cờ, trạng thái, số nguyên và cấu trúc phải khớp chính xác. Khi lệch, test báo tên ca, đường dẫn trường và sai số lớn nhất vượt dung sai.

## Chạy bằng Docker Compose

Từ thư mục gốc repo, tạo hoặc dùng lại volume `cement-factory-runs`, rồi khởi động demo:

```bash
docker volume create cement-factory-runs
docker compose up -d --build
docker compose ps
docker compose logs -f demo
```

Khi trạng thái là `healthy`, mở [Explorer](http://localhost:8000/). Nếu còn container `cement-factory-demo` đã tạo bằng `docker run`, cần gỡ container đó trước khi chuyển sang Compose. Volume dùng chung giữ các JSON đã xuất.

Để đổi cổng, đặt `DEMO_PORT` trước lệnh `up`. Ví dụ trên PowerShell:

```powershell
$env:DEMO_PORT = "8080"
docker compose up -d
```

Với Bash, dùng `DEMO_PORT=8080 docker compose up -d`. Sau đó mở [Explorer ở cổng 8080](http://localhost:8080/).

```bash
docker compose exec demo python -m factory_sim configs/scenarios/baseline.json --output /app/runs/baseline.json
docker compose cp demo:/app/runs/baseline.json ./baseline.json
docker compose --profile test build test
docker compose --profile test run --rm test
docker compose down
```

Phiên live nằm trong RAM và mất khi dừng container. `docker compose down` gỡ container, còn các JSON xuất tại `/app/runs` nằm trong volume `cement-factory-runs`. Dùng `docker compose up -d` để mở lại demo.

## Hiện trạng mô phỏng

- **4 zone, 7 dây chuyền, 33 cụm thiết bị, 68 kịch bản và 448 tag.**
- **76 test tự động**, gồm 5 ca nghiệm thu chéo. Vân tay vật liệu và nhiệt/chất lượng đều khớp 68/68 ca.
- **448/448 tag có `assumed: true`** (238 vận hành, 207 cảnh báo, 3 lab). Số đo và ngưỡng chưa được hiệu chỉnh theo dữ liệu nhà máy.
- Explorer hiển thị số đo và cảnh báo mô phỏng theo thời gian thực, hỗ trợ chèn lỗi và quan sát sự cố lan giữa các thiết bị.
- Có thể xuất kết quả kịch bản dưới dạng JSON để phân tích hoặc thử tích hợp.

Tham khảo quy trình sản xuất xi măng Portland trong [EPA AP-42, mục 11.6 (PDF)](https://www.epa.gov/system/files/documents/2025-02/c11s06_final_2-2025_0.pdf).

## Revision bản vẽ P&ID

Trong Explorer, chọn **P&ID** để mở Line 1 · Rev B. Chọn một thiết bị để xem sheet chi tiết Rev A tương ứng. Danh sách bản vẽ có **Legend** và **Mục lục P01–P04**.

| Bản vẽ | Revision | Ngày | Commit nội dung |
| --- | --- | --- | --- |
| Z01–L01, Legend và P01–P04 | Rev A | 2026-12-11 | `8d2b2c3` |
| Z01–L01, sheet tổng | Rev B | 2026-12-11 | `1900e71` |

## Phạm vi mô hình

- Mô phỏng dây chuyền xi măng Portland **phương pháp khô**, từ tiếp nhận nguyên liệu, nghiền sấy và nung clinker đến nghiền xi măng, đóng bao và xuất rời.
- Mô hình tính lưu lượng, tồn kho, hồi lưu và tương tác nhiệt ở mức giản lược. Các tham số vận hành là giả định kỹ thuật và cần hiệu chỉnh bằng dữ liệu nhà máy.

[Đặc tả kỹ thuật và giới hạn mô hình](Specification.md#4-trạng-thái-triển-khai)
## Giám sát mô phỏng bằng Grafana

Chạy từ thư mục gốc. Nếu chưa có volume xuất JSON, chạy `docker volume create cement-factory-runs` trước.

```powershell
docker compose --profile telemetry up -d --build
docker compose --profile telemetry ps
```

1. Mở Explorer tại http://localhost:8000 để xem và điều khiển mô phỏng. Telemetry tiếp tục khi đóng tab.
2. Mở Grafana tại http://localhost:3000/d/cement-factory-live. Đăng nhập lần đầu bằng `admin` / `admin` hoặc mật khẩu đã đặt qua `GRAFANA_ADMIN_PASSWORD`.
3. Chèn lỗi **CF-301 trip** trong Explorer. Theo dõi dòng điện, trạng thái trip, nhiệt khí PH-301 và lưu lượng liệu mới vào RM-201 trên dashboard.

Bridge lấy mẫu phiên Explorer hoạt động gần nhất, khoảng một giây một lần. Mỗi thiết bị có một bản tin JSON riêng, gửi với QoS 1 theo cấu trúc `factory/<zone>/<line>/<process>/<equipment>`. Ví dụ CF-301 dùng `factory/Z02/L01/P02/CF-301`. Các trường `measurements` và `alarms` trong payload chứa trực tiếp mã tag và giá trị của thiết bị đó. Đăng ký `factory/+/+/+/+` để nhận toàn nhà máy hoặc `factory/Z02/#` để nhận riêng Z02.

Ánh xạ nằm trong [equipment-topics.json](docker/telemetry/equipment-topics.json). Thiết bị tham gia nhiều công đoạn có một topic theo công đoạn chính. Silo dùng chung SL-401 dùng `factory/Z04/L00/P01/SL-401`, với `L00` là mã dành riêng cho tài sản dùng chung trong MQTT.

TDengine dùng một database `cement` cho cả nhà máy. Mỗi cặp zone và line có một supertable, ví dụ `cement.z02_l01`, và mỗi thiết bị có một bảng con, ví dụ `cement.cf_301`. Mỗi dòng là một tag tại thời điểm lấy mẫu, với khóa `ts + tag_id`. Dữ liệu mới giữ 30 ngày. Nếu đã dùng cấu trúc cũ, `cement.signals` và các database `cement_z01` đến `cement_z04` vẫn có thể được dùng để tra lịch sử.

Dashboard Grafana đọc các bảng mới và mặc định hiển thị 15 phút gần nhất. Bridge yêu cầu backend tiến phiên live khoảng mỗi giây và phát nguyên giá trị công bố qua MQTT, kể cả khi bằng mẫu trước. Khi chưa có phiên, backend khởi tạo baseline. Ghi TDengine chạy riêng với nhịp phát MQTT. Cảnh báo trong bảng lịch sử và kết quả lab vẫn ghi theo sự kiện hoặc mẫu thực tế.

Dashboard từng khu vực có bộ lọc **Line → Equipment → Tín hiệu**. Bảng giá trị gần nhất hiển thị mẫu cuối cùng đến thời điểm kết thúc khoảng xem, kèm thời điểm đo. Biểu đồ, lịch sử tín hiệu và lịch sử cảnh báo dùng đúng khoảng xem đã chọn. Mở Explorer để có mẫu mới, hoặc mở rộng khoảng xem để xem dữ liệu đã lưu.

| Khu vực | Dashboard |
| --- | --- |
| Z01 Chuẩn bị nguyên liệu | [Mở Z01](http://localhost:3000/d/cement-z01) |
| Z02 Sản xuất clinker | [Mở Z02](http://localhost:3000/d/cement-z02) |
| Z03 Nghiền xi măng | [Mở Z03](http://localhost:3000/d/cement-z03) |
| Z04 Đóng bao và xuất hàng | [Mở Z04](http://localhost:3000/d/cement-z04) |

Bảng thiết bị lưu giá trị số trong `reading`, trạng thái chữ trong `reading_text` và giữ giá trị chưa có mẫu dưới dạng `NULL`. Kết quả lab được gửi trong `lab` khi solver trả kết quả, lưu cùng bảng thiết bị với `channel = 'lab'` và hai mốc `sampled_at_s`, `reported_at_s`.

Supertable `cement.alarms` lưu lịch sử chuyển trạng thái cảnh báo và phản hồi trip. Các bảng con có tên theo zone, line và thiết bị, ví dụ `alarm_z02_l01_cf_301`. Cột `active` là `true` lúc phát sinh và `false` lúc trở về bình thường. Các mẫu liên tiếp cùng trạng thái không tạo thêm sự kiện. Truy vấn lịch sử có thể lọc theo `zone_id`, `line_id`, `process_id`, `device_id` và `session_id`.

Giao diện TDengine (taosExplorer) mở tại http://localhost:6060 với tài khoản mặc định `root` / `taosdata`. Đổi cổng bằng biến `TDENGINE_UI_PORT`. Các cổng cơ sở dữ liệu TDengine dùng trong mạng Compose. Mosquitto mở trên localhost, đổi cổng bằng biến MQTT_PORT. Grafana mở trên localhost, đổi cổng bằng biến `GRAFANA_PORT`. Lần chạy đầu cần mạng để tải plugin nguồn dữ liệu TDengine. Lịch sử TDengine và cấu hình Grafana nằm trong các volume riêng.

```powershell
docker compose --profile telemetry stop
docker compose --profile telemetry start
```

## Telemetry của cement-factory-demo-02

```powershell
docker compose --profile telemetry --profile demo-02 up -d --build cement-factory-demo-02 opcua
```

| Giao thức | Kết nối mặc định | Địa chỉ dữ liệu bản sao |
| --- | --- | --- |
| MQTT | `mqtt://127.0.0.1:1883` | Topic `factory-02/#`, ví dụ `factory-02/Z01/L01/P01/CR-101` |
| OPC UA | `opc.tcp://127.0.0.1:4840/telemetry/` | `Objects → factory-02`, namespace URI `urn:cement-factory-sim:telemetry:factory-02` |

Hai nhà máy dùng chung Mosquitto và OPC UA server, với topic và namespace riêng. Tra namespace index qua URI để đọc node theo mã tag, ví dụ `CR-101.main_motor.current_a`. Các cổng host chỉ mở trên loopback và có thể đổi qua `MQTT_PORT` và `OPCUA_PORT`. Bridge lưu lịch sử nhà máy gốc vào TDengine theo topic `factory/#`.

## Truy cập từ máy khác trong LAN

Trên máy chạy Docker, đặt `CEMENT_FACTORY_LAN_IP` thành IPv4 của card mạng LAN. Ví dụ trên Windows PowerShell:

```powershell
$env:CEMENT_FACTORY_LAN_IP = Read-Host 'IPv4 LAN của máy chạy Docker'
docker compose -f compose.yaml -f compose.lan.yaml --profile telemetry --profile demo-02 up -d cement-factory-demo-02 opcua
```

Cho phép TCP inbound trên card mạng LAN từ subnet nội bộ qua các cổng 8000, 8001, 1883 và 4840. Từ máy đọc dữ liệu, thay `127.0.0.1` bằng IP LAN trong địa chỉ Explorer, MQTT và OPC UA. Dùng lại các topic MQTT và namespace OPC UA của từng nhà máy.

## Đọc telemetry qua OPC UA

```powershell
docker compose --profile telemetry up -d --build opcua
```

Trong UAExpert hoặc OPC UA client, kết nối tới `opc.tcp://localhost:4840/telemetry/` bằng **Anonymous**, **Security Policy None** và **Message Security Mode None**. Endpoint demo chỉ mở trên loopback. Client trong cùng mạng Compose dùng `opc.tcp://opcua:4840/telemetry/`. Đổi cổng trên máy bằng biến `OPCUA_PORT`.

- Duyệt từ `Objects → factory → Zone → Line → Process → Equipment`. Ví dụ CR-101 ở `factory/Z01/L01/P01/CR-101`.
- Namespace URI là `urn:cement-factory-sim:telemetry`. Định danh chuỗi của node là mã tag, ví dụ `CR-101.main_motor.current_a` hoặc `CR-101.trip_feedback`. Client dò namespace index qua URI khi kết nối.
- Có thể đọc hoặc đăng ký thay đổi giá trị của tag vận hành, bit cảnh báo/trip và kết quả lab mới nhất. Các biến chỉ đọc. Lịch sử tiếp tục được tra trong TDengine và Grafana.
- Gateway nhận MQTT khoảng mỗi giây từ bridge. Khi khởi động, gateway đọc ảnh chụp gần nhất nếu đã có phiên live. Sau 10 giây thiếu mẫu MQTT mới, gateway giữ giá trị và dấu thời gian cuối với trạng thái `UncertainLastUsableValue`. Mẫu MQTT mới đưa trạng thái về `Good`. Các tag thực sự chưa có giá trị, ví dụ kết quả lab chưa trả, báo `BadWaitingForInitialData`.
