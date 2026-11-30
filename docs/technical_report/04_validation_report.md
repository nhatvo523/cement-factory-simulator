# Kiểm chứng báo cáo

## Thực thi trên workspace

| Mã | Điều kiện, thao tác và kết quả mong đợi | Chứng cứ thu được | Đánh giá |
|---|---|---|---|
| V-01 | Windows, Python 3.13.17, `PYTHONPATH=src`. Chạy `python -m unittest discover -s tests -v` | 76 test trong 68,011 s, exit 0, OK | Đạt |
| V-02 | Đọc lại assertion tham chiếu của 65 ca và ba ca mở rộng trong suite | 68/68 vật liệu, 68/68 nhiệt/chất lượng theo chuẩn hồi quy; so sánh dữ liệu chuẩn bằng dung sai | Đạt |
| V-03 | Chạy `python -m factory_sim configs/scenarios/baseline.json --output <tệp tạm>` | 90 frame, cuối 5.400 s, JSON đọc được; frame cuối có time_s, measurements, alarms | Đạt |
| V-04 | Chạy `ExplorerHandler` trên loopback cổng tạm, GET root và GET baseline | HTTP 200 cho cả hai, batch trả 90 frame | Đạt |
| V-05 | POST live với session mới, faults rỗng, reset false | HTTP 200, có ID phiên và frame, chẩn đoán mặc định ẩn | Đạt |
| V-06 | Nạp plant, catalog, toàn bộ scenario JSON và so thiết bị trong phụ lục | Khớp 33 ID thiết bị, 68 kịch bản, 448 tag, mọi tag assumed | Đạt |

Smoke HTTP chỉ nhận yêu cầu loopback. Phiên và server tạm đã đóng. Tệp JSON smoke ở thư mục tạm đã dọn. Chạy suite không yêu cầu dữ liệu ngoài repo.

## Rà soát nội dung

| Hạng mục | Cách kiểm tra | Kết luận |
|---|---|---|
| Sơ đồ cấp Zone | So khớp cổng liệu, khí, nhiệt và hồi lưu với plant | Luồng chính và các đường ghép được ghi riêng |
| Hồ sơ thiết bị | Đối chiếu 33 thiết bị và trường catalog theo ID | Tham số, model, cổng và ca trực tiếp truy ngược được |
| Công thức | Đọc `Material`, `DryerMill`, `Separator`, ghép nhiệt và `electrical_power` | Báo cáo dùng luật hiện thực, có đơn vị và vai trò |
| Bằng chứng | Kiểm tra test chạy mới và số liệu trích từ đặc tả | Các mốc nghiệm thu được ghi là đặc trưng mô phỏng |
| Biên và phạm vi | So tài liệu với đường chạy solver, HTTP, CLI và Explorer | Phân tách trạng thái thực thi, đề xuất và chức năng hoãn |
| Toàn vẹn bộ tài liệu | Đọc UTF-8, kiểm liên kết tệp tương đối và cặp hàng rào mã trong 8 tệp | Tất cả liên kết tệp nội bộ tồn tại; phụ lục có 33 tiêu đề thiết bị duy nhất |

## Chưa xác minh

- Bố cục hình và thao tác kéo cửa sổ Explorer trên nhiều trình duyệt, hiện chỉ xác minh HTTP và hợp đồng HTML.
- Bố cục sơ đồ Mermaid khi hiển thị trên từng trình đọc Markdown; đã đối chiếu nội dung sơ đồ với cấu hình và mã.
- Benchmark tải đồng thời, độ ổn định phục vụ dài hạn và các tích hợp giao thức bên ngoài.
- Kiểm định số đo, ngưỡng, mức tải và động học với historian hoặc hệ thống điều khiển nhà máy.
- Container đã có bằng chứng nghiệm thu từ lượt đóng gói, gồm HTTP 200 và 76 test. Lượt báo cáo dùng Python Windows và server loopback tạm, chưa chạy lại Docker.

## Bổ sung cho bản V1.1

| Phép kiểm | Kết quả tại commit `a1b6185` |
|---|---|
| Chạy lại `python -m unittest discover -s tests` trên Windows/Python 3.13.17 | 76/76 trong 69,567 s. Hai nhóm dữ liệu hồi quy 68/68. |
| Lần chạy dùng cho 5 đồ thị | Ca cơ sở, `kiln_id_fan_trip`, `cement_separator_a_efficiency_loss` và `bag_packer_jam`. Tồn đầu ST-101 48 t. Ca sự cố và cơ sở dùng cùng cấu hình và seed theo bước 1 s hoặc 60 s. |
| Nguồn kênh trên đồ thị | Tồn và dòng vật liệu từ biến bộ giải, dòng điện, nhiệt cyclone và số bao từ số đo sau xử lý mặc định. Kiểm thử nghiệm thu chéo dùng phép chiếu kênh trước lớp xử lý mặc định. |
| Ảnh Explorer | Ba ảnh chụp trong Edge headless ở phiên chạy cục bộ, gồm cấp nhà máy, Z02 và bảng thiết bị CF-301. |
| Sơ đồ và bố cục | 9 sơ đồ, gồm 3 sơ đồ theo thiết bị trích từ cấu hình kết nối. Bản DOCX cuối được render thành PDF tạm bằng LibreOffice với Times New Roman, đủ 40 trang và 17 hình gồm sơ đồ, ảnh giao diện và đồ thị. Đã kiểm tra biên hình, trang trắng và số trang danh mục. Microsoft Word và WPS chưa được dùng để đối chiếu phân trang. |
| Công thức | Ba biểu thức lượng nước cần tách, động học nhiệt bậc nhất và giá trị Blaine trước xử lý được đối chiếu mã nguồn và lưu dưới dạng Word Equation chỉnh sửa được. |

## Bổ sung cho bản V1.2

Bản Word V1.2 được kiểm tra qua PDF do LibreOffice Writer và Math kết xuất. Bản dựng có 42 trang, 17 hình và hiển thị đủ ba công thức tại các trang in 12, 13 và 15. Ba công thức dùng đoạn Word Equation riêng, gồm phân số và chỉ số dưới theo từng biểu thức. Mục lục, danh mục hình và danh mục bảng chứa 87 mục đã đối chiếu số trang. Kết quả kiểm thử và dữ liệu mô phỏng kế thừa V1.1. Phân trang và hiển thị công thức chưa được đối chiếu trực tiếp trong Microsoft Word hoặc WPS Writer.
