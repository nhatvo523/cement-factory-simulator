# Cement Factory Simulator V1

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

## Phạm vi mô hình

- Mô phỏng dây chuyền xi măng Portland **phương pháp khô**, từ tiếp nhận nguyên liệu, nghiền sấy và nung clinker đến nghiền xi măng, đóng bao và xuất rời.
- Mô hình tính lưu lượng, tồn kho, hồi lưu và tương tác nhiệt ở mức giản lược. Các tham số vận hành là giả định kỹ thuật và cần hiệu chỉnh bằng dữ liệu nhà máy.

[Đặc tả kỹ thuật và giới hạn mô hình](Specification.md#4-trạng-thái-triển-khai)
