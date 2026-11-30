# Khảo sát Cement Factory Simulator V1

Mốc khảo sát mã nguồn: commit `a1b6185`. Plant mặc định là `configs/plants/bulk_material_line.json`. Workspace có một bản hướng dẫn Word ngoài Git đã được giữ nguyên. Thư mục báo cáo được tạo mới.

## Tổ chức workspace

| Vị trí | Thành phần đã khảo sát | Vai trò |
|---|---|---|
| `src/factory_sim/core/` | config, engine, results, variation, telemetry, signal_conditioning | Kiểm tra cấu hình, tính mô phỏng, xử lý và xuất dữ liệu |
| `src/factory_sim/` | equipment, crusher, bulk_components, milling_components, kiln_components, finishing_components, thermal_coupling, cement_dispatch | Luật thiết bị, sự cố component, ghép nhiệt và điều phối nghiền–xuất |
| `src/factory_sim/` | server, `__main__` | HTTP và CLI |
| `configs/` | model_types, plants, scenarios, operating_profiles | Kiểu thiết bị, asset, topology, lịch sự cố, dao động và tag |
| `UI/Explorer.html` | HTML, CSS, JavaScript và sơ đồ SVG | Duyệt phân cấp, sơ đồ, thu nhận và hiển thị live |
| `tests/` | unittest, solver_fingerprint, solver_reference.zip, công cụ tạo reference | Kiểm thử hành vi/kênh đo và so sánh chuỗi tham chiếu |
| Gốc và `docker/` | README, đặc tả, kiểm toán tag, báo cáo ghép nhiệt, CSV mức, Dockerfile, Compose, entrypoint | Bằng chứng thiết kế, dữ liệu mô phỏng lịch sử và đóng gói |

## Mức độ hoàn thiện theo bằng chứng

| STT | Chức năng | Vị trí | Mức độ | Bằng chứng kỹ thuật | Ghi chú |
|---:|---|---|---|---|---|
| 1 | Cấu hình model, thiết bị, cổng và sự kiện | core/config.py | Đã triển khai, có bằng chứng hoạt động | Suite nạp plant, chạy các ca và thử đổi ID model kho | Topology bị giới hạn bởi engine |
| 2 | Luồng, đệm, hồi lưu và cân bằng | core/engine.py, equipment.py | Đã triển khai, có bằng chứng hoạt động | Test cân bằng kho, thiếu liệu và 68 ca hồi quy | Luật thiết bị giản lược |
| 3 | Ghép nhiệt, bypass, lab free lime | thermal_coupling.py | Đã triển khai, có bằng chứng hoạt động | test_thermal_coupling, test_kiln_scada, nghiệm thu chéo | Tham số giả định |
| 4 | Nghiền xi măng và xuất hai nhánh | cement_dispatch.py, finishing_components.py | Đã triển khai, có bằng chứng hoạt động | Hai ca suy giảm SP và ca trượt BC riêng, kiểm tra kẹt packer | Kế hoạch giao hàng và xử lý từng bao ở mức hạn chế |
| 5 | Cảnh báo, lab Blaine, điều kiện tín hiệu | core/telemetry.py, core/signal_conditioning.py | Đã triển khai, có bằng chứng hoạt động | Test catalog, BAD, seed, trễ, tín hiệu theo trạng thái | Đầu đo và ngưỡng đều giả định |
| 6 | Live, lịch chèn lỗi, batch và export | server.py, `__main__.py`, core/results.py | Đã triển khai, có bằng chứng hoạt động | Test live vượt 90 phút và đối chiếu hợp đồng API/export | Phiên RAM, CLI xuất file |
| 7 | Tương tác trực quan và bố cục trình duyệt | UI/Explorer.html | Đã triển khai, kiểm chứng một phần khi chạy | Test hợp đồng HTML và smoke HTTP | Bố cục/drag/animation chưa rà toàn diện lượt này |
| 8 | Compose demo, volume và test profile | compose.yaml, Dockerfile | Đã triển khai, có bằng chứng vận hành từ lượt đóng gói | Lượt nghiệm thu Compose trước ghi nhận healthy, HTTP 200 và 76 test | Kiểm tra mới ở [04](04_validation_report.md) phân biệt với kết quả cũ |
| 9 | Theo dõi truck và packer | cement_dispatch.py, catalog | Triển khai một phần | Có lượng nạp, trao đổi xe theo mục tiêu, cân mô phỏng, đếm bao | Gross/tare, loại bao và buffer từng bao hoãn |
| 10 | Điều khiển mức ST-101 và bảo vệ ổ trục CM | Specification.md §4 | Thiết kế hoặc đề xuất | Giới hạn đã biết và vòng solver sau | Không có ca bảo vệ ổ trục CM trong V1 |
| 11 | PLC/DCS, OPC UA, MQTT, historian, tối ưu PID | Cửa vào hiện hữu là HTTP/CLI | Chưa triển khai trong workspace khảo sát | Không có driver/gateway hoặc lưu historian trong lối chạy khảo sát | Có thể dùng JSON làm đầu vào cho dự án tích hợp riêng |
| 12 | Khớp dữ liệu nhà máy thực | Sensor-Audit.md và catalog | Chưa đủ thông tin để xác định | Tất cả 448 tag có assumed, thiếu bộ đối chứng plant thật | Kết quả mô phỏng chỉ xác minh theo hợp đồng đã định |

## Tổ chức nguồn

Sơ đồ và thuyết minh Explorer nhúng trong HTML, trong khi topology tính toán nằm ở plant JSON. Hai bên liên hệ bằng mã hiển thị và ánh xạ ID, vì vậy sửa plant cần rà lại UI. CSV mức là lần chạy lịch sử, dữ liệu ZIP là chuẩn hồi quy. Cả hai là dữ liệu mô phỏng. Docker có staging test và demo riêng, README mô tả cách chạy và lưu kết quả.
