# BÁO CÁO KỸ THUẬT

## XÂY DỰNG VÀ MÔ PHỎNG HỆ THỐNG VẬN HÀNH NHÀ MÁY XI MĂNG

**Cement Factory Simulator**

**Người thực hiện:** Võ Anh Nhật

**Vai trò:** IIoT Intern

Tháng 12 năm 2026

<!-- pagebreak -->
# Tóm tắt

Việc thử sự cố và kiểm thử tích hợp trên dây chuyền xi măng đang vận hành bị giới hạn bởi yêu cầu an toàn và tính liên tục của sản xuất. Cement Factory Simulator cung cấp môi trường có thể lặp lại để nghiên cứu hành vi công nghệ, đào tạo và kiểm tra luồng dữ liệu giám sát.

Hệ thống tính dòng vật liệu, tồn kho, trao đổi nhiệt và liên động tại từng bước thời gian. Từ trạng thái của bộ giải, lớp công bố tạo tín hiệu SCADA có đặc tính đo và cảnh báo theo chế độ. Phạm vi bao gồm 4 khu vực, 7 dây chuyền và 33 thiết bị, từ đập nguyên liệu đến xuất xi măng bao và xi măng rời. Danh mục có 450 tín hiệu, gồm 240 tín hiệu vận hành, 207 tín hiệu cảnh báo và 3 kênh kết quả phòng thí nghiệm.

Ba kịch bản mô phỏng có đối chứng cho thấy kho clinker trì hoãn tác động của sự cố quạt hút lò; phân ly suy giảm làm tăng tải tuần hoàn và giảm thành phẩm; kẹt máy đóng bao làm tăng lượng xi măng tồn trong ô A trong khi tuyến rời vẫn xuất ở mốc kiểm tra. Bộ kiểm thử đạt 76/76 trên Windows và trên Docker Linux; hai nhóm hồi quy vật liệu và nhiệt/chất lượng đều đạt 68/68 trên các lượt kiểm thử được ghi trong báo cáo.

Người dùng có thể quan sát trực tiếp qua Explorer, phân tích lịch sử trong Grafana và đọc dữ liệu mô phỏng qua OPC UA. Kết quả dùng để đánh giá logic vận hành và tích hợp. Các hệ số và ngưỡng giả định cần được hiệu chỉnh bằng dữ liệu nhà máy trước khi sử dụng cho quyết định vận hành thực tế.

<!-- pagebreak -->
# Mục lục

<!-- toc -->
<!-- md-index-start -->

- CHƯƠNG 1. MỤC TIÊU VÀ PHẠM VI MÔ PHỎNG
- 1.1 Tổng quan
- 1.2 Mục tiêu kỹ thuật
- 1.3 Phạm vi
- 1.4 Giả định và giới hạn mô hình
- CHƯƠNG 2. MÔ HÌNH CÔNG NGHỆ VÀ THIẾT LẬP MÔ PHỎNG
- 2.1 Luồng công nghệ toàn nhà máy
- 2.2 Thiết bị và chức năng theo khu vực
- 2.3 Thông số và điều kiện mô phỏng
- 2.4 Nguyên lý mô hình hóa vận hành
- CHƯƠNG 3. THIẾT KẾ HỆ THỐNG MÔ PHỎNG
- 3.1 Kiến trúc và luồng dữ liệu
- 3.2 Chu trình tính toán và quản lý phiên mô phỏng
- 3.3 Tín hiệu SCADA, cảnh báo và kết quả phòng thí nghiệm
- 3.4 Giao diện và tích hợp
- CHƯƠNG 4. KẾT QUẢ THỰC HIỆN VÀ MÔ PHỎNG VẬN HÀNH
- 4.1 Kết quả xây dựng hệ thống
- 4.2 Kết quả mô phỏng vận hành bình thường
- 4.3 Kịch bản dừng bảo vệ quạt hút CF-301
- 4.4 Kịch bản suy giảm hiệu suất phân ly SP-401A
- 4.5 Kịch bản kẹt máy đóng bao PK-501
- 4.6 Tổng hợp và phân tích kết quả mô phỏng
- CHƯƠNG 5. KIỂM CHỨNG VÀ ĐÁNH GIÁ KẾT QUẢ
- 5.1 Phương pháp kiểm chứng
- 5.2 Kết quả kiểm chứng kỹ thuật
- 5.3 Đánh giá mức độ đáp ứng mục tiêu
- 5.4 Hạn chế của hệ thống
- CHƯƠNG 6. KẾT LUẬN VÀ HƯỚNG PHÁT TRIỂN
- 6.1 Kết luận
- 6.2 Hướng phát triển
- Tài liệu tham khảo
- Phụ lục A · Chỉ mục thiết bị và tín hiệu
- Phụ lục B · Nguồn kiểm thử và bằng chứng
- Phụ lục C · Cấu hình, API và vận hành
- Phụ lục D · Thuật ngữ kỹ thuật
<!-- md-index-end -->



<!-- pagebreak -->
# Danh mục hình và bảng

<!-- figures -->
<!-- md-index-start -->

#### Hình

- Hình 2.1. Luồng công nghệ, các điểm đệm vật liệu và tuyến nhiệt chính.
- Hình 2.2. Dòng liệu và hồi lưu Z01 theo sơ đồ kỹ thuật của dự án.
- Hình 2.3. Tuyến vật liệu và khí Z02 theo sơ đồ kỹ thuật của dự án.
- Hình 2.4. Hai tuyến nghiền và điểm giao với Z04 theo sơ đồ kỹ thuật của dự án.
- Hình 2.5. Điều kiện chuyển tuyến khí sấy của RM-201.
- Hình 3.1. Kiến trúc phân lớp và hai nhánh phân phối dữ liệu giám sát.
- Hình 4.1. Giao diện Explorer chụp từ hệ thống demo đang chạy trên máy cục bộ.
- Hình 4.2. UaExpert đọc tín hiệu máy đập CR-101 qua OPC UA.
- Hình 4.3. Diễn biến tồn kho trong lượt vận hành bình thường 5.400 s.
- Hình 4.4. Grafana · Dòng CF-301, nhiệt khí tầng cyclone trên cùng và cấp mới RM-201. Tra Bảng 4.2 cho giá trị tại các mốc đánh giá.
- Hình 4.5. Grafana · Tồn clinker tại SL-302 và xuất rời khi CF-301 dừng. Các mốc cấp mới CM-401A/B và giới hạn xuất theo tồn xem Bảng 4.3.
- Hình 4.6. Grafana · Tải phân ly và máy nghiền tuyến A. Hồi lưu và thành phẩm nội bộ, cùng giá trị tại 1.140 s, xem Bảng 4.4.
- Hình 4.7. Grafana · Kết quả Blaine của mẫu phòng thí nghiệm tuyến A. Thời điểm lấy mẫu khác thời điểm trả kết quả; xem Bảng 4.5.
- Hình 4.8. Grafana · Bộ đếm bao, tồn xi măng tại ô A và xuất rời trong kịch bản PK-501. Xem các mốc đo tại Bảng 4.6.
<!-- md-index-end -->



<!-- tables -->
<!-- md-index-start -->

#### Bảng

- Bảng 1.1. Phạm vi mô hình theo khu vực.
- Bảng 2.1. Thiết bị Z01 và liên kết.
- Bảng 2.2. Thiết bị Z02 và liên kết.
- Bảng 2.3. Thiết bị Z03 và liên kết.
- Bảng 2.4. Thiết bị Z04 và liên kết.
- Bảng 2.5. Sức chứa và tồn khởi tạo theo cấu hình nhà máy.
- Bảng 2.6. Thông số năng suất theo cấu hình nhà máy.
- Bảng 3.1. Trình tự xử lý một bước mô phỏng.
- Bảng 3.2. Phân loại danh mục tín hiệu theo danh mục equipment_tags.json.
- Bảng 4.1. Kết quả chạy vận hành bình thường tại hai mốc quan sát.
- Bảng 4.2. Đáp ứng nhanh sau khi quạt hút CF-301 dừng.
- Bảng 4.3. Ảnh hưởng hạ nguồn sau khi quạt hút CF-301 dừng.
- Bảng 4.4. Thay đổi của tải và dòng vật liệu vòng kín.
- Bảng 4.5. Trạng thái, tuyến đối chứng và kết quả lab.
- Bảng 4.6. Mốc đối chiếu ca kẹt máy đóng bao.
- Bảng 4.7. Tổng hợp dấu hiệu, thời điểm và hướng lan truyền.
- Bảng 5.1. Phương pháp và nguồn kiểm chứng.
- Bảng 5.2. Kết quả kiểm thử theo môi trường và commit mã nguồn.
- Bảng 5.3. Đối chiếu mục tiêu, kết quả và bằng chứng.
- Bảng 6.1. Hướng phát triển theo giới hạn đã xác định.
- Bảng A.1. Chỉ mục tra cứu tín hiệu.
- Bảng A.2. Số tín hiệu theo khu vực và kênh công bố.
- Bảng B.1. Định danh năm kịch bản kiểm chứng liên khu vực.
- Bảng C.1. Điểm tra cứu theo lớp triển khai.
- Bảng D.1. Thuật ngữ kỹ thuật.
<!-- md-index-end -->



<!-- pagebreak -->
# CHƯƠNG 1. MỤC TIÊU VÀ PHẠM VI MÔ PHỎNG

## 1.1 Tổng quan

Trong nhà máy xi măng, một thiết bị có thể tiếp tục chạy sau khi nguồn cấp phía trước đã dừng nhờ lượng tồn trong silo. Ngược lại, mất áp suất hút lò có thể làm giảm khả năng sấy ở khu vực khác dù tuyến vật liệu giữa hai khu vực vẫn còn tồn. Để diễn tập vận hành và đánh giá sự cố, người dùng cần theo dõi sự thay đổi của nhiều thiết bị theo đúng thứ tự và thời gian.

Trong mô hình này, các tín hiệu cùng xuất phát từ trạng thái tính toán chung. Khi lưu lượng ra khỏi kho tăng, mức tồn thay đổi theo chênh lệch khối lượng vào và ra. Khi trạng thái vật lý hoặc điều kiện liên động thay đổi, nhiều tín hiệu phản ứng theo các hằng số thời gian riêng. Đây là cơ sở để kiểm thử cách SCADA, hệ thống lưu trữ lịch sử và OPC UA tiếp nhận cùng một diễn biến, thay vì chỉ kiểm tra riêng lẻ các chuỗi số giả lập.

## 1.2 Mục tiêu kỹ thuật

1. Mô hình hóa dòng vật liệu và các điểm đệm của toàn tuyến từ đập nguyên liệu đến xuất hàng.
2. Tái hiện tương tác vật liệu, nhiệt và liên động bằng các kịch bản mô phỏng có đối chứng.
3. Công bố tín hiệu, cảnh báo và kết quả lấy mẫu theo quy cách dữ liệu có thể kiểm tra.
4. Cung cấp giao diện quan sát và đường truyền dữ liệu để kiểm thử tích hợp công nghiệp.
5. Kiểm chứng tính tái lập và xác định phạm vi cần hiệu chỉnh bằng dữ liệu hiện trường.

## 1.3 Phạm vi

| Khu vực | Dây chuyền | Biên vào → biên ra |
| --- | --- | --- |
| Z01 · Chuẩn bị nguyên liệu | L01 đập và kho, L02 nghiền liệu | Đá và đất sét → bột liệu khô đã phân ly |
| Z02 · Nung | L01 hệ nung | Bột liệu → clinker nguội |
| Z03 · Nghiền xi măng | L01 tuyến A, L02 tuyến B | Clinker và thành phần phối → xi măng A/B |
| Z04 · Xuất hàng | L01 tuyến bao, L02 tuyến rời | Xi măng trong silo → bao và tải rời |

Bảng 1.1. Phạm vi mô hình theo khu vực.

## 1.4 Giả định và giới hạn mô hình

Mô phỏng bắt đầu tại khâu đập nguyên liệu đã khai thác. Biến đổi hóa lý trong lò được giản lược ở mức ảnh hưởng đến nhiệt, khối lượng và chất lượng clinker. Trạng thái và tín hiệu được dùng để phân tích kịch bản. Việc dùng mô hình dự báo vận hành thực tế đòi hỏi dữ liệu đo và hiệu chỉnh riêng.

<!-- pagebreak -->
# CHƯƠNG 2. MÔ HÌNH CÔNG NGHỆ VÀ THIẾT LẬP MÔ PHỎNG

## 2.1 Luồng công nghệ toàn nhà máy

![Luồng tổng thể bốn khu vực và các điểm giao vật liệu](assets_final/overview.svg)

Hình 2.1. Luồng công nghệ, các điểm đệm vật liệu và tuyến nhiệt chính.

Quy trình tổng thể đối chiếu theo tài liệu công nghệ xi măng Portland [1]. Bột liệu từ Z01 đi qua SL-301 để cấp cho hệ nung. Clinker nguội từ Z02 được chứa trong SL-302 và cấp cho hai tuyến nghiền xi măng ở Z03. Xi măng được chứa ở hai ô của SL-401, từ đó cấp cho tuyến bao và tuyến rời. Khí thải nóng từ hệ tiền gia nhiệt có thể quay về RM-201 để sấy; đó là dòng khí, tách biệt với dòng bột liệu đi vào lò.

## 2.2 Thiết bị và chức năng theo khu vực

Mỗi khu vực (Zone) nhóm các dây chuyền (Line). Mỗi dây chuyền chia thành các công đoạn (Process). Thiết bị (Equipment) thực hiện hoặc giám sát công đoạn. Thành phần (Component) là vị trí gắn tín hiệu hoặc nguồn lỗi cụ thể như động cơ, ổ trục hay hệ bôi trơn. Một thiết bị có thể phục vụ nhiều công đoạn trong cùng tuyến, ví dụ quạt FN-201 cấp khí cho nghiền–sấy và hỗ trợ tuyến khí.

<!-- pagebreak -->
### Z01 · Chuẩn bị nguyên liệu

CR-101 → BC-101 → ST-101 → RC-101 → BN-101 → WF-201 → RM-201 ⇄ SP-201 → SL-301.

**L01** Đập → vận chuyển → rải đống → thu hồi về phễu. **L02** Cân cấp → nghiền và sấy → phân ly; hạt thô hồi về máy nghiền, bột mịn vào SL-301. FN-201 duy trì dòng khí qua hệ nghiền.

| Mã | Chức năng | Thượng nguồn → hạ nguồn | Tín hiệu ví dụ |
| --- | --- | --- | --- |
| CR-101 | Giảm kích thước đá, sét | Cấp liệu đầu tuyến → BC-101 | Dòng điện động cơ, rung |
| BC-101 | Vận chuyển liệu đã đập | CR-101 → ST-101 | Lưu lượng cân băng |
| ST-101 | Rải và giữ tồn đệm | BC-101 → RC-101 | Mức đống |
| RC-101 | Thu hồi liệu từ kho | ST-101 → BN-101 | Lưu lượng thu hồi |
| BN-101 | Đệm cấp cho cân định lượng | RC-101 → WF-201 | Mức radar mô phỏng |
| WF-201 | Cân và cấp liệu mới | BN-101 → RM-201 | Lưu lượng cân, dòng điện động cơ |
| RM-201 | Nghiền và sấy bột liệu | WF-201, SP-201, khí nóng → SP-201 | Liệu mới, ΔP, nhiệt khí |
| SP-201 | Tách bột mịn và hạt thô | RM-201 → SL-301 và RM-201 | Tốc độ phân ly |
| FN-201 | Tạo dòng khí qua hệ nghiền | Tuyến khí → RM-201/SP-201 | Áp suất hút, dòng |

Bảng 2.1. Thiết bị Z01 và liên kết.

![Dòng nguyên liệu qua đập, kho và vòng nghiền liệu Z01](assets_final/z01.svg)

Hình 2.2. Dòng liệu và hồi lưu Z01 theo sơ đồ kỹ thuật của dự án.

L01 và L02 nối với nhau qua tồn kho và phễu. Ví dụ CR-101 dừng sẽ làm giảm cấp mới về kho. RC-101 và WF-201 còn có thể cấp liệu trong thời gian tồn khả dụng vẫn đáp ứng điều kiện vận hành. Thời gian này phụ thuộc tồn đầu, lưu lượng và ngưỡng liên động.

<!-- pagebreak -->
### Z02 · Nung và làm nguội clinker

SL-301 → KF-301 → PH-301 → PC-301 → KL-301 → CL-301 → SL-302.

**L01** Rút bột liệu → cân cấp lò → tiền gia nhiệt → tiền phân hủy → nung → làm nguội → lưu kho clinker. CF-301 hút khí thải từ tuyến tiền gia nhiệt. Nhiệt thu hồi qua thiết bị làm nguội và khí nóng cấp sang Z01 được xử lý riêng khỏi cân bằng dòng clinker.

| Mã | Chức năng | Thượng nguồn → hạ nguồn | Tín hiệu ví dụ |
| --- | --- | --- | --- |
| SL-301 | Chứa bột liệu và mô phỏng sự đồng nhất chất lượng vật liệu trong silo | SP-201 → KF-301 | Mức silo |
| KF-301 | Định lượng bột liệu vào hệ nung | SL-301 → PH-301 | Dòng cân, RUN |
| PH-301 | Gia nhiệt bột liệu bằng khí thải | KF-301 → PC-301; khí → CF-301/RM-201 | Nhiệt và áp từng tầng |
| PC-301 | Tiền phân hủy trước lò quay | PH-301 → KL-301 | Nhiệt ra, ΔP, lưu lượng gió ba |
| KL-301 | Nung và tạo clinker | PC-301 → CL-301 | Dòng truyền động, nhiệt khí vào |
| CL-301 | Làm nguội clinker và thu hồi nhiệt | KL-301 → SL-302; nhiệt → hệ nung | Áp dưới ghi, tốc độ ghi, nhiệt clinker ra |
| CF-301 | Hút khí qua tuyến tiền gia nhiệt | PH-301 → đường khí thải | Dòng, áp suất tương đối tại cửa hút, TRIP |
| SL-302 | Đệm clinker nguội cấp hai tuyến | CL-301 → WF-401A/B | Mức silo |

Bảng 2.2. Thiết bị Z02 và liên kết.

![Dòng bột liệu, clinker và khí qua hệ nung Z02](assets_final/z02.svg)

Hình 2.3. Tuyến vật liệu và khí Z02 theo sơ đồ kỹ thuật của dự án.

Phần nhiệt của mô hình ghép nhiệt vùng nung, nhiệt thu hồi và khí sấy. Phần chất lượng biểu diễn free lime (vôi tự do) của clinker trong trạng thái nội bộ, công bố qua kết quả lấy mẫu phòng thí nghiệm. Các phản ứng hóa học chi tiết và kiểm chứng chất lượng sản phẩm theo dữ liệu nhà máy nằm ngoài phạm vi.

<!-- pagebreak -->
### Z03 · Hai dây chuyền nghiền xi măng

SL-302 → WF-401 A/B → CM-401 A/B ⇄ SP-401 A/B → SL-401 A/B.

**L01 A và L02 B** Cân phối → nghiền → phân ly → xi măng vào ô tương ứng trong SL-401. Hạt thô hồi về đúng máy nghiền. Mỗi tuyến có một quạt và một bộ phân ly riêng.

| Mã | Chức năng | Thượng nguồn → hạ nguồn | Tín hiệu ví dụ |
| --- | --- | --- | --- |
| WF-401A | Cân cấp phối nghiền A | SL-302 và phối liệu → CM-401A | Tốc độ băng, dòng |
| CM-401A | Nghiền xi măng A | WF-401A và hạt hồi → SP-401A | Dòng, kW, ΔP, nhiệt ra |
| SP-401A | Tách hạt theo độ mịn | CM-401A → SL-401 A và CM-401A | Dòng, tốc độ, ΔP |
| FN-401A | Cấp dòng khí tuyến A | Nguồn khí → CM-401A | Áp hút, dòng, kW |
| WF-401B | Cân cấp phối nghiền B | SL-302 và phối liệu → CM-401B | Tốc độ băng, dòng |
| CM-401B | Nghiền xi măng B | WF-401B và hạt hồi → SP-401B | Dòng, kW, ΔP, nhiệt ra |
| SP-401B | Tách hạt theo độ mịn | CM-401B → SL-401 B và CM-401B | Dòng, tốc độ, ΔP |
| FN-401B | Cấp dòng khí tuyến B | Nguồn khí → CM-401B | Áp hút, dòng, kW |

Bảng 2.3. Thiết bị Z03 và liên kết.

Hồi lưu làm thay đổi tổng tải qua máy nghiền dù lượng cấp mới có thể khác với mức biến động của tải vòng kín. Do đó cần đọc đồng thời tín hiệu tải điện, chênh áp, thành phẩm và đại lượng hồi lưu trong bằng chứng kỹ thuật. Blaine biểu thị độ mịn qua diện tích riêng của mẫu.

![Hai tuyến nghiền A và B và các điểm xuất bao và xuất rời](assets_final/z34.svg)

Hình 2.4. Hai tuyến nghiền và điểm giao với Z04 theo sơ đồ kỹ thuật của dự án.

<!-- pagebreak -->
### Z04 · Đóng bao và xuất rời

SL-401 A → FD-501 → PK-501 → BC-501 → LD-501.  Ô B → FD-502 → SP-502 → WS-502.

**L01** Ô A → cấp liệu → đóng bao → vận chuyển bao → xuất bao. **L02** Ô B → cấp liệu → xuất rời → cân xe. SL-401 là điểm đệm chung của vùng theo cây mô hình, hai ô được theo dõi bằng hai tag mức.

| Mã | Chức năng | Thượng nguồn → hạ nguồn | Tín hiệu ví dụ |
| --- | --- | --- | --- |
| SL-401 | Chứa xi măng theo ô A/B | SP-401A/B → FD-501/502 | Mức ô A và B |
| FD-501 | Cấp xi măng vào máy đóng bao | SL-401 A → PK-501 | Lưu lượng cấp |
| PK-501 | Định lượng, đóng bao | FD-501 → BC-501 | Đếm bao, bao/phút, bit lỗi |
| BC-501 | Vận chuyển bao | PK-501 → LD-501 | Bộ đếm bao, tốc độ pulley |
| LD-501 | Chuyển bao tới điểm xuất | BC-501 → thành phẩm bao | Đếm bao, RUN |
| FD-502 | Cấp xi măng cho tuyến rời | SL-401 B → SP-502 | Lưu lượng cấp |
| SP-502 | Điều tiết xuất xi măng rời | FD-502 → điểm nạp/cân xe | Lưu lượng xuất |
| WS-502 | Cân ở điểm xuất rời | Tuyến xuất rời → giao hàng | Khối lượng trên cân |

Bảng 2.4. Thiết bị Z04 và liên kết.

Hình 2.4 cho thấy hai tuyến xuất tách nhau tại SL-401. Khi máy đóng bao dừng, tuyến xuất bao chịu tác động trực tiếp. Mô hình có thể giữ tuyến rời hoạt động theo ô B nếu lượng tồn và điều kiện cấp liệu vẫn đủ. Điều này khác với sự cố ở silo clinker chung, vốn có thể ảnh hưởng cả hai máy nghiền trước khi làm giảm nguồn cấp cho Z04.

<!-- pagebreak -->
## 2.3 Thông số và điều kiện mô phỏng

| Điểm | Sức chứa | Tồn đầu sử dụng | Ý nghĩa |
| --- | --- | --- | --- |
| ST-101 | 240 t | 48 t | Đệm giữa crusher và cấp liệu |
| BN-101 | 40 t | 9 t | Đệm trước cân cấp liệu |
| SL-301 | 55 t | 35 t | Tồn bột liệu cho hệ nung |
| SL-302 | 450 t | 75 t | Đệm clinker cho hai tuyến nghiền |
| SL-401 A/B | 90 t mỗi ô | 25 t mỗi ô | Đệm riêng hai tuyến xuất |

Bảng 2.5. Sức chứa và tồn khởi tạo theo cấu hình nhà máy.

| Thiết bị | Đại lượng thiết kế mô hình | Giá trị | Đơn vị | Ý nghĩa |
| --- | --- | --- | --- | --- |
| Máy đập CR-101 và băng BC-101 | Giới hạn lưu lượng mỗi thiết bị | 100 | t/h | Giới hạn tuyến chuẩn bị liệu |
| Máy nghiền liệu RM-201 | Giới hạn tải tổng | 210 | t/h | Gồm tải mới và tải hồi lưu |
| Máy làm nguội CL-301 | Giới hạn lưu lượng | 75 | t/h | Giới hạn clinker qua thiết bị làm nguội |
| Máy nghiền CM-401A/B | Giới hạn tải mỗi máy | 68 | t/h | Tải vòng nghiền xi măng |
| Máy đóng bao PK-501 | Giới hạn lưu lượng và khối lượng bao | 38 / 50 | t/h / kg | Năng lực tuyến và khối lượng danh định mỗi bao |

Bảng 2.6. Thông số năng suất theo cấu hình nhà máy.

**Điều kiện ban đầu và thời gian.** Bảng 2.5 ghi lượng tồn ban đầu theo cấu hình nhà máy, với ST-101 khởi tạo ở 48 t. Bước mặc định của cấu hình nhà máy là 60 s. Kịch bản vận hành bình thường kéo dài 5.400 s, sử dụng bước 1 s và giá trị khởi tạo bộ sinh số ngẫu nhiên (seed) bằng 413. Các hình sự cố dùng bước 1 s và mốc tác động t = 600 s. Các bài kiểm tra dài có thể dùng bước 60 s.

## 2.4 Nguyên lý mô hình hóa vận hành

**Cân bằng vật liệu và tồn kho**

$$
\Delta m = \frac{q\,\Delta t}{3600} \qquad (2.1)
$$

Trong (2.1), q là lưu lượng (t/h), Δt là bước mô phỏng (s) và Δm là khối lượng chuyển trong bước (t).

$$
M_{k+1} = M_k - m_{\mathrm{xuất}} + m_{\mathrm{nhập}} \qquad (2.2)
$$

Trong (2.2), Mₖ và Mₖ₊₁ là tồn đầu và cuối bước, hai số hạng m là khối lượng xuất và nhập trong bước (đều tính bằng tấn). Khối lượng xuất bị giới hạn bởi tồn đầu bước và năng lực tuyến. Bộ giải theo dõi chất khô và nước riêng; nước tách khi sấy được hạch toán khỏi dòng liệu ẩm.

**Nghiền kín và hồi lưu**

$$
q_{\mathrm{tổng}} = \frac{q_{\mathrm{mịn}}}{f}, \qquad q_{\mathrm{hồi}} = q_{\mathrm{tổng}} - q_{\mathrm{mịn}} \qquad (2.3)
$$

Trong (2.3), q<sub>tổng</sub> là tổng lưu lượng vật liệu qua vòng nghiền (t/h). q<sub>mịn</sub> là lưu lượng thành phẩm sau phân ly (t/h). q<sub>hồi</sub> là lưu lượng vật liệu thô hồi về máy nghiền (t/h). f là tỷ lệ vật liệu mịn sau phân ly, không thứ nguyên. Với cùng lưu lượng thành phẩm và 0 < f ≤ 1, f giảm làm tăng tải tuần hoàn. Sản lượng còn chịu giới hạn của máy nghiền, lưu lượng khí và thiết bị phân ly.

**Trao đổi nhiệt và sấy liệu**

$$
E = E_{\max}\min\left(h,\frac{Q}{Q_{\mathrm{ref}}},1\right) \qquad (2.4)
$$

E và Eₘₐₓ lần lượt là giới hạn bay hơi hiện tại và danh định (t/h). h là hệ số nhiệt khả dụng, không thứ nguyên. Hai lưu lượng Q tương ứng với giá trị hiện tại và tham chiếu (m³/s).

$$
e_{\mathrm{nước}} = \max\left(0,\frac{w-w_{\mathrm{đích}}}{1-w_{\mathrm{đích}}}\right) \qquad (2.5)
$$

Hai tỷ phần w là phần khối lượng nước trong liệu vào và ở độ ẩm đích (tỷ phần, không thứ nguyên). Đại lượng e là lượng nước cần loại trên một tấn liệu ẩm (t/t). Bộ giải dùng giới hạn bay hơi và nhu cầu loại nước để giới hạn cấp liệu. Khi thiếu nhiệt sâu, mô hình còn xét tải tối thiểu và độ ẩm thực tế sau sấy.

**Liên động và chuyển tuyến khí.** Cấp lò chỉ được phép khi thỏa các điều kiện về thiết bị, dòng khí và áp suất hút. Tuyến sấy có bốn trạng thái `DRYING`, `TO_BYPASS`, `BYPASS` và `TO_DRYING`. `NO_KILN_GAS` biểu thị thiếu khí lò. Ngưỡng cho phép hồi tuyến sấy là 195 °C; ngưỡng không còn đáp ứng điều kiện nhiệt là 170 °C. Thời gian hành trình cửa điều tiết khí là 120 s theo cấu hình. Sơ đồ tuyến khí của nhà máy Union Bridge được dùng để đối chiếu khái niệm chuyển tuyến [2].

![Bốn trạng thái tuyến khí sấy và trạng thái thiếu khí lò](assets_final/gas.svg)

Hình 2.5. Điều kiện chuyển tuyến khí sấy của RM-201.

**Động học và độ trễ.** Một thay đổi có thể đến muộn vì dòng nhiệt suy giảm theo thời gian, vì kho đệm còn tồn hoặc vì lớp công bố hoãn cập nhật phép đo. Độ trễ 4 s của nhiệt khí ra RM-201 và 20 s của bộ đếm BC-501 thuộc lớp tín hiệu. Các độ trễ này không trì hoãn cập nhật khối lượng trong bộ giải. Đối chiếu phương trình với bộ giải theo Phụ lục B và đặc tả dự án [3].

# CHƯƠNG 3. THIẾT KẾ HỆ THỐNG MÔ PHỎNG

## 3.1 Kiến trúc và luồng dữ liệu

![Sơ đồ khối từ cấu hình qua bộ giải và API tới Explorer, TDengine, Grafana, MQTT và OPC UA](assets_final/architecture.svg)

Hình 3.1. Kiến trúc phân lớp và hai nhánh phân phối dữ liệu giám sát.

Cấu hình mô hình nhà máy xác định thiết bị, tham số và kết nối. Một mô hình thiết bị trong bộ giải có thể dùng cho nhiều thiết bị cùng loại. Danh mục tín hiệu xác định dữ liệu công bố. Các biến như độ ẩm tồn, tỷ lệ phân ly và nhiệt vùng nung vẫn phục vụ tính toán và có thể được truy xuất trong kênh kỹ thuật theo cấu hình.

Cầu nối dữ liệu giám sát đọc tín hiệu công bố qua API. Dữ liệu chuỗi thời gian được ghi vào TDengine cho Grafana. MQTT chuyển cùng giá trị sang nhánh OPC UA. Trạng thái mới của mẫu và cách ứng dụng khách báo thay đổi là hai vấn đề riêng; một giá trị giữ nguyên có thể không tạo thông báo thay đổi ở ứng dụng khách theo thiết lập đăng ký.

<!-- pagebreak -->
## 3.2 Chu trình tính toán và quản lý phiên mô phỏng

| Bước | Xử lý | Kết quả quan sát |
| --- | --- | --- |
| 1 | Nạp cấu hình nhà máy, cấu hình vận hành, seed và trạng thái ban đầu | Trạng thái ban đầu theo cấu hình |
| 2 | Thực thi sự kiện đến hạn tại thời điểm mô phỏng | Lỗi có thể tức thời hoặc tăng dần |
| 3 | Cập nhật vận hành, liên động, dòng nhiệt và vật liệu | Trạng thái vật lý dùng cho bước tiếp theo |
| 4 | Chuyển trạng thái thành tín hiệu SCADA và xử lý đặc tính đo | Mẫu SCADA theo thời gian |
| 5 | Công bố API, chuyển tiếp hoặc xuất JSON | Explorer và các hệ thống downstream đọc kết quả |

Bảng 3.1. Trình tự xử lý một bước mô phỏng.

Chế độ kịch bản chạy theo danh sách sự kiện và thời lượng định trước. Chế độ vận hành trực tiếp giữ phiên trong bộ nhớ, hỗ trợ cập nhật và chèn lỗi tương đối với thời điểm hiện tại của phiên. Các bài nghiệm thu dùng bộ điều khiển chạy kịch bản để lấy đúng thời điểm đo và đối chứng cùng giá trị khởi tạo bộ sinh số ngẫu nhiên. Khi phát lại trong Grafana, dấu thời gian được quy chiếu từ giây mô phỏng của bộ giải.

### Trạng thái vật lý, phép đo, cảnh báo và kết quả phòng thí nghiệm

Trạng thái vật lý nội bộ là kết quả bộ giải dùng để cập nhật bước tiếp theo, chẳng hạn khối lượng clinker trong SL-302. Phép đo SCADA là giá trị từ vị trí đo được công bố, có thể đã qua giới hạn dải, lượng tử hóa và lọc nhiễu. Cảnh báo là kết quả đánh giá phép đo theo ngưỡng và điều kiện vận hành. Kết quả phòng thí nghiệm là phép phân tích mẫu rời rạc, được công bố khi đến thời điểm trả kết quả. Nhờ tách bốn loại dữ liệu, thay đổi nhiễu đo không làm thay đổi tồn kho hoặc liên động.

<!-- pagebreak -->
## 3.3 Tín hiệu SCADA, cảnh báo và kết quả phòng thí nghiệm

| Nhóm | Số tag hiện tại | Vai trò |
| --- | --- | --- |
| Vận hành | 240 | Analog và rời rạc, gồm dòng điện, mức, RUN/TRIP |
| Cảnh báo | 207 | Cờ điều kiện đo lường và chất lượng |
| Phòng thí nghiệm | 3 | Free lime và Blaine hai tuyến |
| **Tổng** | **450** | Mốc danh mục đã công bố trước đây là 448 |

Bảng 3.2. Phân loại danh mục tín hiệu theo danh mục equipment_tags.json.

Mốc release-v1 có 238 tag vận hành. Hai tag bổ sung là RM-201.fresh_inlet_tph và WS-502.trip_feedback.

Giá trị đo có thể có dải đo, lượng tử hóa, quán tính, nhiễu riêng, chu kỳ cập nhật và thời gian xác nhận chuyển trạng thái. Thời gian đáp ứng theo cấu hình khác nhau giữa dòng điện, áp suất và nhiệt độ. Các tín hiệu công suất ước tính dùng dòng điện và hệ số công suất theo tải. `RM-201.fresh_inlet_tph` là ngoại lệ về thông tin cấu hình `assumed` trong danh mục tín hiệu tại commit `3c05109`. Các giá trị của tín hiệu vẫn là dữ liệu mô phỏng.

Cảnh báo phụ thuộc chuyển động, ví dụ dòng động cơ cao hoặc rung cao, chỉ được đánh giá khi thiết bị ở chế độ áp dụng. Khi máy dừng hoặc khởi động, cấu hình có thể vô hiệu hóa ngưỡng này để tránh báo sai. Cảnh báo nhiệt cao vẫn được đánh giá khi máy dừng vì thiết bị còn tích nhiệt. Nếu chất lượng phép đo là BAD, ngưỡng quá trình của phép đo đó bị vô hiệu hóa. Tín hiệu TRIP vẫn có ý nghĩa riêng là phản hồi dừng do bảo vệ. Chu kỳ lấy mẫu và thời gian trả kết quả tương ứng là 600/300 s ở chế độ tự động và 3.600/1.800 s ở chế độ thủ công.

## 3.4 Giao diện và tích hợp

Explorer duyệt theo khu vực, dây chuyền, công đoạn và thiết bị, hiển thị phép đo, cảnh báo và sự kiện mô phỏng. Grafana đọc chuỗi tín hiệu trong cơ sở dữ liệu. OPC UA đã có máy chủ chỉ đọc để duyệt và đọc dữ liệu giám sát. NodeId của biến dùng mã tín hiệu. Các giá trị được ánh xạ sang Double, Boolean hoặc String; chất lượng truyền tải và dấu thời gian được đóng gói trong DataValue. Quy cách DataValue của OPC UA quy định giá trị, mã trạng thái và dấu thời gian [4]. Ánh xạ chất lượng BAD của tín hiệu SCADA sang StatusCode còn trong phạm vi phát triển. Các điểm truy cập và tài liệu cấu hình nằm ở Phụ lục C.


<!-- pagebreak -->
# CHƯƠNG 4. KẾT QUẢ THỰC HIỆN VÀ MÔ PHỎNG VẬN HÀNH

## 4.1 Kết quả xây dựng hệ thống

![Explorer của hệ thống đang chạy trên máy cục bộ, sơ đồ dây chuyền và bảng mô tả](assets_final/evidence/explorer.png)

Hình 4.1. Giao diện Explorer chụp từ hệ thống demo đang chạy trên máy cục bộ.

Người dùng chọn khu vực, dây chuyền, công đoạn hoặc thiết bị trên Explorer; có thể đọc thông số, mở bảng cảnh báo, chèn sự cố và xuất dữ liệu phiên. Bộ giải tiếp nhận sự kiện và tính lại trạng thái, sau đó giao diện đọc kết quả qua API. Hoạt ảnh trên sơ đồ trình bày hướng dòng; mức độ ảnh hưởng của sự cố được kiểm tra qua các phép đo và chuỗi thời gian ở các mục sau.

**Bằng chứng đọc bằng UaExpert.** Ảnh chụp phiên giám sát cho thấy thiết bị CR-101 tại `factory/Z01/L01/P01/CR-101`. Bảng Data Access View hiển thị dòng động cơ 139,2 A, công suất 144,5 kW và độ rung 2,75 mm/s dưới kiểu Double, phản hồi chạy `true` và phản hồi dừng do bảo vệ `false` dưới kiểu Boolean, cùng chất lượng rung `GOOD` dưới kiểu String. Cột Source Timestamp hiển thị dấu thời gian theo từng tín hiệu. Hình 4.2 xác nhận ứng dụng khách đọc được các giá trị tại thời điểm chụp.

![UaExpert hiển thị cây thiết bị và các giá trị OPC UA của máy đập CR-101](assets_final/opcua.png)

Hình 4.2. UaExpert đọc tín hiệu máy đập CR-101 qua OPC UA.


## 4.2 Kết quả mô phỏng vận hành bình thường

Kịch bản không chèn lỗi chạy 5.400 s với bước 1 s, seed 413 và tồn ST-101 mặc định 48 t. Bảng 4.1 chọn mốc 600 s và 5.400 s. Lưu lượng, tồn kho và sản lượng dưới đây lấy trực tiếp từ bộ giải; nhiệt cyclone và dòng điện là tín hiệu đã công bố.

| Khu vực | Đại lượng | Đơn vị | 600 s | 5.400 s |
| --- | --- | --- | --- | --- |
| Z01 | Lưu lượng vào / thu hồi ST-101 | t/h | 100,00 / 100,52 | 100,00 / 98,19 |
| Z01 | Tồn ST-101 | t | 48,10 | 48,01 |
| Z01 | Liệu mới cấp RM-201 | t/h | 99,87 | 99,98 |
| Z02 | Dòng CF-301 / nhiệt khí tầng cyclone trên cùng PH-301 | A / °C | 310 / 800,00 | 310 / 800,00 |
| Z02 | Clinker ra CL-301 / tồn SL-302 | t/h / t | 62,73 / 74,47 | 62,73 / 70,23 |
| Z03 | Thành phẩm SP-401A / SP-401B | t/h | 36,20 / 34,86 | 35,72 / 34,95 |
| Z03 | Dòng máy nghiền CM-401A | A | 155,65 | 154,04 |
| Z04 | Lượng xi măng tồn trong ô A / B của SL-401 | t | 25,33 / 25,33 | 28,00 / 29,10 |
| Z04 | Xuất bao LD-501 / xuất rời SP-502 | t/h | 34,23 / 33,00 | 33,92 / 32,83 |

Bảng 4.1. Kết quả chạy vận hành bình thường tại hai mốc quan sát.

Lưu lượng và nhiệt tại hai mốc gần nhau, trong khi tồn kho thay đổi. Tổng xi măng thành phẩm có thêm thạch cao và phụ gia phối vào clinker. Hình 4.3 trình bày chuỗi tồn vật lý theo từng giây, gồm mốc khởi tạo và 5.400 bước. Mỗi đồ thị dùng thang khối lượng riêng. [Dữ liệu từng giây](assets_final/evidence/baseline_inventory.csv) được tính tại commit `3c05109`.

![Xu hướng khối lượng tồn theo từng giây của ST-101, SL-302 và hai ô A/B của SL-401 trong 90 phút](assets_final/evidence/baseline_inventory.png)

Hình 4.3. Diễn biến tồn kho trong lượt vận hành bình thường 5.400 s.

ST-101 dao động trong khoảng 47,90–48,12 t và kết thúc ở 48,01 t. SL-302 giảm liên tục từ 75,00 xuống 70,23 t vì lượng clinker rút cho hai tuyến nghiền cao hơn lượng từ thiết bị làm nguội. Trong cùng thời gian, ô A tăng từ 25,00 lên 28,00 t, ô B tăng từ 25,00 lên 29,10 t. Hai ô tích lũy do chênh lệch giữa cấp xi măng thành phẩm và xuất hàng. Lượng xi măng tồn trong ô B tăng nhanh hơn trong khoảng 3.056–3.175 s, khi WS-502 tạm ngừng xuất rời 120 s để đổi xe sau khi đạt 28 t. Kết quả 90 phút chưa xác nhận cân bằng dài hạn. Mục 5.4 dẫn riêng lượt bước 60 s dùng để đánh giá ngưỡng mức ST-101.

<!-- pagebreak -->
## 4.3 Kịch bản dừng bảo vệ quạt hút CF-301

**Cách đọc các hình sự cố.** Dấu thời gian trên ảnh bằng mốc 04:41:04 UTC ngày 03/12/2026 cộng giây mô phỏng. Đường sự kiện 04:51:04 UTC ứng với t = 600 s. Trong các mục sau, Δt là thời gian kể từ khi chèn lỗi, bằng t − 600 s.

**Mục đích và thiết lập.** Kịch bản dừng quạt hút CF-301 tại t = 600 s để theo dõi mất áp suất hút, cấp lò và nhiệt sấy. Lượt sự cố và lượt đối chứng dùng cùng cấu hình và giá trị khởi tạo bộ sinh số ngẫu nhiên. Bảng 4.2 trình bày đáp ứng nhanh; Bảng 4.3 theo dõi các kho đệm đến t = 7.200 s.

![Grafana CF-301 dòng quạt, nhiệt tầng trên PH-301 và liệu mới RM-201, lượt đối chứng và lượt sự cố](assets_final/evidence/Hinh_6.1-1_CF301_phan_ung_nhanh.png)

Hình 4.4. Grafana · Dòng CF-301, nhiệt khí tầng cyclone trên cùng và cấp mới RM-201. Tra Bảng 4.2 cho giá trị tại các mốc đánh giá.

| Quan sát | Baseline | Sự cố | Mốc và tiêu chí |
| --- | --- | --- | --- |
| Dòng CF-301 | 310 A | 0 A | 601 s, Δt = 1 s |
| Cấp bột liệu KF-301 | 95,48 t/h trước sự cố | 0 t/h | 601 s, Δt = 1 s |
| Clinker ra CL-301 | 62,73 t/h trước sự cố | 0 t/h | 601 s, Δt = 1 s |
| Áp suất hút | Quạt đang hút | 0 Pa | 601 s; độ lớn ≤ 100 Pa |
| Nhiệt PH-301 tầng trên | 800,00 °C | 772,95 °C | 660 s, Δt = 60 s; giảm 27,05 °C |
| Cấp mới RM-201 | 100,00 t/h | 71,18 t/h | 1.081 s, Δt = 481 s; còn 71,18% |

Bảng 4.2. Đáp ứng nhanh sau khi quạt hút CF-301 dừng.

**Cơ chế và giới hạn.** Khi CF-301 dừng, lưu lượng khí hút giảm làm PH-301 xuống dưới ngưỡng vận hành. Bộ giải đặt năng lực qua PH-301 bằng 0. Giới hạn này áp lên dòng của cả tuyến nung trong bước tính, do đó lưu lượng cấp từ KF-301 và lưu lượng clinker qua CL-301 cùng về 0 tại t = 601 s. Đây là đáp ứng lưu lượng của mô hình với bước 1 s.

Bộ giải biến đổi vật liệu qua PH-301, PC-301, KL-301 và CL-301 trong cùng bước. Thời gian lưu clinker được ước tính từ tải lò để tính vôi tự do. Mô hình hiện chưa dùng thời gian lưu đó để trì hoãn vật liệu hoặc xả nốt lượng clinker còn trong lò và thiết bị làm nguội sau khi ngừng cấp. Vì vậy mốc 601 s không dự báo thời gian dừng clinker ngoài hiện trường. Mô hình nhiệt có quán tính riêng: nhiệt khí PH-301 giảm sau khi lưu lượng đã dừng và lượng cấp RM-201 giảm rõ ở mốc muộn hơn.

### CF-301 · tác động qua tồn clinker và xuất hàng

![Grafana ca CF-301 mức tồn clinker và xuất rời trong cửa sổ dài](assets_final/evidence/Hinh_6.1-2_CF301_ton_clinker_xuat_roi.png)

Hình 4.5. Grafana · Tồn clinker tại SL-302 và xuất rời khi CF-301 dừng. Các mốc cấp mới CM-401A/B và giới hạn xuất theo tồn xem Bảng 4.3.

| Hạ nguồn | Mốc | Kết quả và diễn giải |
| --- | --- | --- |
| SL-302 | 4.680 s (Δt = 4.080 s) | Cạn sau khi nguồn bổ sung clinker mất; silo đã trì hoãn tác động. |
| CM-401A/B | 4.800, 6.000, 7.200 s | Cấp mới hai tuyến ≤ 0,1 t/h sau khi silo cạn. |
| SP-502 | 6.000 và 7.200 s | 33,09 và 33,15 t/h, bằng đối chứng tại hai mốc. |
| Z04 | Toàn ca | Kiểm xuất không vượt tồn đầu bước và tồn không âm. |

Bảng 4.3. Ảnh hưởng hạ nguồn sau khi quạt hút CF-301 dừng.

SL-302 giữ clinker để cấp hai tuyến nghiền sau khi lò mất nguồn bổ sung. Sau khi kho clinker cạn, cả CM-401A và CM-401B đều giảm cấp mới. Tồn xi măng đã có trong ô B của SL-401 tiếp tục đệm cho xuất rời tại hai mốc cuối. Kết quả cho thấy hai tầng tồn kho trì hoãn tác động theo thứ tự khác nhau, có giới hạn bởi khối lượng ban đầu và lưu lượng rút.

<!-- pagebreak -->
## 4.4 Kịch bản suy giảm hiệu suất phân ly SP-401A

**Mục đích và thiết lập.** Ca `efficiency_loss` trên SP-401A bắt đầu tại t = 600 s, tăng mức suy giảm qua chín mốc cách nhau 60 s đến t = 1.080 s. Đối chứng dùng cùng cấu hình và giá trị khởi tạo bộ sinh số ngẫu nhiên; tuyến B được theo dõi để đánh giá khả năng giới hạn ảnh hưởng trong một tuyến.

![Grafana dòng SP-401A, chênh áp, công suất CM-401A, hồi lưu và thành phẩm A trong ca suy giảm](assets_final/evidence/Hinh_6.2-1_SP401A_tai_phan_ly_va_mill.png)

Hình 4.6. Grafana · Tải phân ly và máy nghiền tuyến A. Hồi lưu và thành phẩm nội bộ, cùng giá trị tại 1.140 s, xem Bảng 4.4.

| Tín hiệu hoặc biến | Baseline | Sự cố | Chênh lệch tại 1.140 s |
| --- | --- | --- | --- |
| Dòng SP-401A | 29,98 A | 35,67 A | +5,69 A (+19,0%) |
| ΔP SP-401A | 1.192,89 Pa | 1.363,67 Pa | +170,78 Pa (+14,3%) |
| Dòng CM-401A | 154,69 A | 169,10 A | +14,41 A (+9,3%) |
| Công suất CM-401A | 763,74 kW | 850,56 kW | +86,82 kW (+11,4%) |
| Hồi lưu A, nội bộ | 26,01 t/h | 33,87 t/h | +7,86 t/h (+30,2%) |
| Thành phẩm A, nội bộ | 35,92 t/h | 33,87 t/h | −2,05 t/h (−5,7%) |

Bảng 4.4. Thay đổi của tải và dòng vật liệu vòng kín.

Mức thay đổi tương đối bằng 100 × (giá trị sự cố − đối chứng)/đối chứng, tính từ Bảng 4.4. Tỷ số hồi lưu/thành phẩm tăng từ 26,01/35,92 ≈ 0,724 lên 33,87/33,87 = 1,000 t/t. Mức 1,000 tương ứng phần hạt mịn 0,5. Cả tử và mẫu của tỷ số lấy từ trạng thái vật lý tại t = 1.140 s.

### SP-401A · chất lượng và phạm vi lan truyền

![Grafana kết quả Blaine tuyến A với thời điểm nhận kết quả và hai pha đối chứng](assets_final/evidence/Hinh_6.2-2_SP401A_blaine.png)

Hình 4.7. Grafana · Kết quả Blaine của mẫu phòng thí nghiệm tuyến A. Thời điểm lấy mẫu khác thời điểm trả kết quả; xem Bảng 4.5.

| Kiểm tra | Kết quả |
| --- | --- |
| Xu hướng tải trước kết thúc giai đoạn tăng mức suy giảm | Ở 720 s, dòng SP-401A cao hơn đối chứng 0,89 A. |
| Trạng thái khi suy giảm | RUN duy trì, TRIP = false. |
| Tuyến B | Sai lệch tại điểm kiểm tra nằm trong 1% theo tiêu chí nghiệm thu. |
| Kết quả Blaine | Mẫu t = 1.200 s trả tại 1.500 s, 352,9 m²/kg trong cả hai pha. |

Bảng 4.5. Trạng thái, tuyến đối chứng và kết quả lab.

**Cơ chế và nhận xét.** Khi phần hạt mịn giảm, phân ly đưa nhiều vật liệu thô quay về máy nghiền. Tải tuần hoàn làm tăng dòng điện, chênh áp và công suất ước tính. Lưu lượng thành phẩm giảm dù thiết bị vẫn vận hành. Mẫu Blaine trả tại 1.500 s giống nhau vì ca `efficiency_loss` thay đổi phần thu hồi thành phẩm trong khi giữ cơ chế ước tính độ mịn ở điểm này. Ca `underspeed` thay đổi tốc độ phân ly và tác động lên ước tính độ mịn. Kết quả của một mẫu phòng thí nghiệm chỉ đại diện cho thời điểm và cách tính đã nêu.

<!-- pagebreak -->
## 4.5 Kịch bản kẹt máy đóng bao PK-501

**Mục đích và thiết lập.** Kịch bản kẹt PK-501 tại t = 600 s đánh giá ảnh hưởng lên máy đóng bao, băng tải và tích lũy ô A. Tuyến xuất rời lấy liệu từ ô B và được so với lượt không chèn lỗi có cùng giá trị khởi tạo bộ sinh số ngẫu nhiên.

![Grafana bộ đếm PK-501 và BC-501, tốc độ đóng bao, lượng xi măng tồn trong ô A và lưu lượng tuyến rời](assets_final/evidence/Hinh_6.3-1_PK501_dem_bao_va_xuat_roi.png)

Hình 4.8. Grafana · Bộ đếm bao, tồn xi măng tại ô A và xuất rời trong kịch bản PK-501. Xem các mốc đo tại Bảng 4.6.

| Mốc | Kết quả sự cố và đối chứng | Diễn giải |
| --- | --- | --- |
| 601 s | Phản hồi lỗi máy đóng bao chuyển sang true; dòng 18,09 → 0 A | Tuyến bao dừng. BC-501 chuyển sang STOPPED, mất phản hồi chạy và lưu lượng về 0 |
| 625 s | BC-501 ghi cùng bộ đếm 113; PK-501 giữ 113 | Đến mốc này hai số đếm hiển thị cùng giá trị |
| 665 s | 0 bao/phút | Hết dòng bao theo giá trị công bố |
| 1.081 s | Lượng xi măng tồn trong ô A 25,60 → 30,14 t | Lượng tiếp nhận làm tồn tăng khi xuất bao dừng |
| 1.081 s | FD-502 32,9591 t/h ở cả hai pha; công bố 33,0689 t/h | Tuyến rời giữ lưu lượng tại mốc nghiệm thu |

Bảng 4.6. Mốc đối chiếu ca kẹt máy đóng bao.

**Cơ chế và nhận xét.** Bộ đếm PK-501 tích lũy số bao hoàn thành từ lưu lượng và khối lượng danh định của bao. Bộ đếm cuối băng BC-501 lấy từ cùng nguồn và có độ trễ cấu hình 20 s tại lớp công bố. Bộ giải dùng cùng lượng xuất theo bước cho tuyến bao; phép đếm trễ không mô phỏng số bao còn trên băng. Khi sự cố máy đóng bao làm dừng tuyến, xi măng vẫn đi vào ô A, làm lượng xi măng tồn trong ô A tại 1.081 s tăng khoảng 17,7% so với đối chứng, theo (30,1415 − 25,6004)/25,6004 × 100. Tuyến rời giữ lưu lượng tại mốc kiểm tra do còn tồn ô B. Giá trị FD-502 vật lý 32,96 t/h và giá trị công bố 33,07 t/h phải được so với giá trị cùng lớp.

<!-- pagebreak -->
## 4.6 Tổng hợp và phân tích kết quả mô phỏng

| Nguồn lỗi | Chỉ tiêu | Baseline → sự cố | Mốc | Kết quả quan sát |
| --- | --- | --- | --- | --- |
| CF-301, dừng do bảo vệ | Dòng quạt | 310 → 0 A (−310 A) | 601 s | Đáp ứng nhanh |
| CF-301, mất nhiệt sấy | Liệu mới RM-201 | 100,00 → 71,18 t/h (−28,82%) | 1.081 s | Lan Z02 → Z01 |
| CF-301, cạn đệm | Cấp mới CM-401A/B | Sự cố ≤ 0,1 t/h mỗi tuyến | Từ 4.800 s ở mốc kiểm | Lan Z02 → Z03; xuất Z04 còn đệm |
| SP-401A, suy giảm | Hồi lưu A | 26,01 → 33,87 t/h (+7,86) | 1.140 s | Tải phân ly và máy nghiền tăng |
| SP-401A, suy giảm | Thành phẩm A | 35,92 → 33,87 t/h (−2,05) | 1.140 s | Tuyến A giảm sản lượng, vẫn RUN |
| PK-501, kẹt | Lượng xi măng tồn trong ô A | 25,60 → 30,14 t (+4,54) | 1.081 s | Lan ngược qua lượng xi măng tồn trong ô A |
| PK-501, kẹt | FD-502 vật lý | 32,9591 → 32,9591 t/h (0) | 1.081 s | Tuyến rời còn hoạt động |

Bảng 4.7. Tổng hợp dấu hiệu, thời điểm và hướng lan truyền.

**Phân tích chung.** Với quạt hút, mất áp suất làm dừng cấp nhanh, nhưng nhiệt khí giảm theo quán tính và vật liệu dự trữ tiếp tục cấp cho hạ nguồn. Với phân ly, vòng kín khuếch đại ảnh hưởng của suy giảm công đoạn tách hạt thành tải điện và sản lượng của cả tuyến nghiền. Với máy đóng bao, tác động tập trung ở nhánh bao và xuất hiện dưới dạng tăng tồn về phía thượng nguồn. Hai ô SL-401 giúp tuyến rời tiếp tục xuất trong cửa sổ đã quan sát. Khi xây dựng báo động hoặc hướng dẫn xử lý, cần phân biệt tác động tức thời với tác động chỉ xuất hiện sau khi hết dự trữ.

**Nguồn hình và thời lượng.** Năm hình Grafana lấy từ lượt mô phỏng và phát lại dữ liệu ngày 03 tháng 12 năm 2026. Cửa sổ CF-301 là 7.200 s, SP-401A là 1.500 s và PK-501 là 1.081 s cho các mốc báo cáo. Các đồ thị dùng cơ sở dữ liệu riêng `cement_v14_evidence`. Chú thích mô tả phần đồ thị thấy được; giá trị tức thời và trạng thái bảo vệ lấy từ bản ghi và kiểm thử.


<!-- pagebreak -->
# CHƯƠNG 5. KIỂM CHỨNG VÀ ĐÁNH GIÁ KẾT QUẢ

## 5.1 Phương pháp kiểm chứng

| Lớp kiểm chứng | Phương pháp | Bằng chứng |
| --- | --- | --- |
| Quy cách dữ liệu | Kiểm tra các trường công bố và phân biệt trạng thái vật lý nội bộ | `test_scada_contract.py` |
| Tín hiệu | So đáp ứng, nhiễu, ngưỡng, chất lượng và điều kiện áp dụng cảnh báo | `test_signal_conditioning.py` |
| Cân bằng và tồn | Theo dõi vật chất khô, nước, mức và xuất khả dụng | `test_silo_level_balance.py`, `test_cross_zone_acceptance.py` |
| Hồi quy vật liệu | So trường số có dung sai và thuộc tính rời rạc theo tham chiếu | `solver_fingerprint.py` |
| Hồi quy nhiệt/chất lượng | So riêng biến nhiệt, khí và chất lượng theo tham chiếu | `solver_fingerprint.py` |
| Bằng chứng trực quan | So lượt đối chứng và lượt sự cố cùng giá trị khởi tạo bộ sinh số ngẫu nhiên và nguồn dữ liệu | `tools/grafana_evidence.py` và Chương 4 |

Bảng 5.1. Phương pháp và nguồn kiểm chứng.

Kiểm thử hồi quy gồm 68 ca mỗi nhóm: 65 ca gốc, hai ca suy giảm phân ly, một ca trượt băng xuất bao. Phép so sánh trường số dùng dung sai tuyệt đối 10⁻¹² và tương đối 10⁻⁹, đồng thời giữ đối chiếu riêng các thuộc tính rời rạc. Các kịch bản kiểm chứng liên khu vực sử dụng tồn đầu ST-101 mặc định là 48 t.

Bảng 5.2 tổng hợp các lượt kiểm thử theo môi trường và commit mã nguồn. Phụ lục B cung cấp đường dẫn tới kiểm thử và dữ liệu mô phỏng để truy xuất kết quả.

## 5.2 Kết quả kiểm chứng kỹ thuật

| Môi trường | Cấu hình và commit | Bộ kiểm thử | Vật liệu | Nhiệt/chất lượng |
| --- | --- | --- | --- | --- |
| Windows | Python 3.13, `3c05109` | 76/76 · 140,694 s | 68/68 | 68/68 |
| Docker Linux | Ảnh kiểm thử Docker, `4daaedc` | 76/76 · 89,175 s | 68/68 | 68/68 |
| Docker Linux | Python 3.13.17, `3c05109` | 76/76 · 86,706 s | 68/68 | 68/68 |

Bảng 5.2. Kết quả kiểm thử theo môi trường và commit mã nguồn.

Năm ca kiểm chứng bao phủ dừng quạt hút lò, thiếu nhiệt sấy, suy giảm phân ly, kẹt đóng bao và sự cố liên tiếp. Bộ kiểm thử theo dõi cân bằng vật liệu với dung sai 10⁻⁸ t, kiểm tồn âm và xuất vượt lượng khả dụng. Với các ca dài, bài kiểm thử có thể dùng bước 60 s; dữ liệu dùng cho các hình Grafana được tính với bước 1 s. Các tiêu chí định lượng phản ánh cách mô hình phản ứng ở cấu hình đã xác định.

## 5.3 Đánh giá mức độ đáp ứng mục tiêu

| Mục tiêu | Kết quả thực hiện | Bằng chứng | Mức đáp ứng |
| --- | --- | --- | --- |
| M1. Bao phủ tuyến công nghệ | 4 khu vực, 7 dây chuyền, 33 thiết bị | Bảng 2.1–2.4 | Đạt trong phạm vi mô hình |
| M2. Tái hiện tương tác | Có ghép nhiệt, vòng nghiền kín và tồn đệm | Mục 4.3–4.6 và Phụ lục B | Đạt ở các ca đã kiểm |
| M3. Công bố tín hiệu | 450 tín hiệu, phân loại và kiểm quy cách dữ liệu | Bảng 3.2 và 5.1 | Đạt trong phạm vi danh mục tín hiệu |
| M4. Giám sát và tích hợp | Explorer, Grafana và OPC UA chỉ đọc đã triển khai | Hình 3.1, Hình 4.1–4.2 và Hình 4.4–4.8; mục 3.4 | Một phần, còn ánh xạ chất lượng OPC UA |
| M5. Kiểm chứng và hiệu chỉnh | Hồi quy tái lập trên hai nền tảng | Bảng 5.2 | Đạt hồi quy; chưa hiệu chỉnh tại nhà máy |

Bảng 5.3. Đối chiếu mục tiêu, kết quả và bằng chứng.

## 5.4 Hạn chế của hệ thống

**Mô hình vật lý.** Các hệ số mô tả tác động tổng hợp của trao đổi nhiệt và chất lượng liệu. Nhiệt độ vùng nung, free lime và Blaine được dùng như đại lượng mô phỏng để so sánh kịch bản; cần đối chiếu với phép đo thực tế.

**Động học và điều khiển.** Áp suất hút CF-301 chưa có quán tính đã hiệu chỉnh; mô hình chưa có điều khiển cấp liệu theo mức ST-101. Đặc tả ghi nhận lượt chạy dài với bước 60 s, từ tồn 20%, chạm L sau khoảng 10 giờ 16 phút và LL sau 25 giờ 01 phút. Hành vi đó cần được tính đến khi dùng lượt vận hành bình thường cho diễn tập dài.

**Dữ liệu hiệu chỉnh.** RC-101 vận hành gần dòng định mức trong chế độ vận hành bình thường và dòng tham chiếu CR-101 vào khoảng 97% định mức. Cần dữ liệu lịch sử vận hành để hiệu chỉnh mức tải, hệ số nhiệt, thông số đầu đo và ngưỡng vận hành.

**Tín hiệu và tích hợp.** Mô hình chưa phủ độ trễ ở các điểm giao xuyên khu vực và còn thiếu một số vị trí đo. OPC UA đã phục vụ đọc dữ liệu giám sát; ánh xạ chất lượng BAD của kênh SCADA sang StatusCode còn trong phạm vi phát triển.

<!-- pagebreak -->
# CHƯƠNG 6. KẾT LUẬN VÀ HƯỚNG PHÁT TRIỂN

## 6.1 Kết luận

Cement Factory Simulator đã mô hình hóa 4 khu vực sản xuất, 7 dây chuyền và 33 thiết bị của tuyến công nghệ khô. Các kho đệm, hồi lưu và tuyến khí được tính cùng với trạng thái thiết bị và liên động. Kết quả mô phỏng phân biệt được mất nguồn nhiệt và clinker do quạt hút, suy giảm năng suất do tải tuần hoàn và gián đoạn cục bộ ở nhánh đóng bao.

Danh mục 450 tín hiệu, giao diện Explorer, Grafana và máy chủ OPC UA chỉ đọc tạo thành môi trường để kiểm thử giám sát và phân tích sự cố. Kết quả 76/76 bài kiểm thử và 68/68 ca của từng nhóm hồi quy trên Windows và Linux xác nhận khả năng tái lập trong phạm vi đã kiểm chứng. Độ chính xác đối với một nhà máy cụ thể cần được đánh giá bằng số liệu hiện trường.

## 6.2 Hướng phát triển

| Ưu tiên | Công việc | Cách xác nhận |
| --- | --- | --- |
| 1 · Hiệu chỉnh | Đối chiếu dải đo, quán tính, áp suất lò, tải động cơ và mức tồn với dữ liệu lịch sử. | Ghi rõ nguồn đo, phạm vi hiệu lực và sai số cho từng nhóm. |
| 2 · Điều khiển | Bổ sung điều khiển cấp theo mức ST-101, xem lại tải RC-101 và mô hình đệm bao. | Chạy đối chứng và kiểm cân bằng trước và sau thay đổi. |
| 3 · Mở rộng kênh đo | Xác định vị trí đo cho cửa điều tiết PC-301, SP-502, khối lượng toàn bộ và khối lượng bì cân xe, công suất tại Z04 và các kênh cần bổ sung độ trễ. | Chỉ công bố khi xác nhận vị trí, biến gốc và đơn vị đo. |
| 4 · Bảo vệ và tích hợp | Bổ sung kiểm chứng bảo vệ ổ trục CM, đánh giá tác động lệch phối WFA/WFB và ánh xạ chất lượng OPC UA. | Có kịch bản sự cố, trạng thái đầu ra và kết quả xác nhận từ ứng dụng khách. |

Bảng 6.1. Hướng phát triển theo giới hạn đã xác định.

<!-- pagebreak -->
# Tài liệu tham khảo

[1] U.S. Environmental Protection Agency, “Portland Cement Manufacturing,” trong `AP-42: Compilation of Air Emissions Factors`, mục 11.6, tháng 2 năm 2025. [Trực tuyến]. [Tài liệu của EPA](https://www.epa.gov/system/files/documents/2025-02/c11s06_final_2-2025_0.pdf). Truy cập ngày 03 tháng 12 năm 2026.

[2] Mostardi Platt, “Section 114 Information Collection Request Emissions Test Report,” Heidelberg Materials US Cement, Union Bridge, MD, Hoa Kỳ, báo cáo M234208A, mục 3-2, ngày 04 tháng 3 năm 2024. [Trực tuyến]. [Báo cáo và sơ đồ công nghệ](https://gaftp.epa.gov/Air/Portland%20Cement/Heidelberg%20Materials%20Union%20Bridge%20Plant%20-%20NESHAP%20RTR%20Stack%20Test%20Report.pdf). Truy cập ngày 03 tháng 12 năm 2026.

[3] Cement Factory Simulator, “Specification.md” và “Sensor Audit,” tài liệu dự án, commit `3c05109`, ngày 03 tháng 12 năm 2026. [Đặc tả](../../Specification.md), [kiểm kê tín hiệu](../../Sensor-Audit.md).

[4] OPC Foundation, “OPC Unified Architecture, Part 4: Services,” phiên bản 1.05.07, mục 7.11.1, bảng “DataValue.” [Trực tuyến]. [Đặc tả OPC UA](https://reference.opcfoundation.org/specs/OPC-10000-4/7.11.1). Truy cập ngày 03 tháng 12 năm 2026.

[5] Cement Factory Simulator, “Hướng dẫn vận hành và tích hợp dữ liệu,” tài liệu dự án, commit `3c05109`, ngày 03 tháng 12 năm 2026. [README](../../README.md), [cấu hình Docker Compose](../../compose.yaml).

<!-- pagebreak -->
# Phụ lục A · Chỉ mục thiết bị và tín hiệu

Bảng 2.1–2.4 là chỉ mục của toàn bộ 33 thiết bị. Dùng tiền tố thiết bị và mã tín hiệu trong danh mục để tìm đơn vị, biến nguồn trong bộ giải, độ phân giải, cấu hình đo và điều kiện cảnh báo.

| Khu vực | Cụm thiết bị | Kênh trọng tâm khi xác minh |
| --- | --- | --- |
| Z01 | CR/BC/ST/RC/BN-101; WF/RM/SP/FN-201 | Tồn đệm, cân băng, liệu mới, dòng, ΔP, nhiệt khí |
| Z02 | SL-301/302; KF/PH/PC/KL/CL/CF-301 | Mức silo, nhiệt độ và áp suất cyclone, cấp lò, áp suất hút và kết quả phòng thí nghiệm |
| Z03 | WF/CM/SP/FN-401A/B | Dòng, ΔP, kW, nhiệt ra, Blaine |
| Z04 | SL-401; FD-501/502; PK/BC/LD-501; SP/WS-502 | Mức từng ô, trạng thái đóng bao, đếm bao, lưu lượng rời, cân |

Bảng A.1. Chỉ mục tra cứu tín hiệu.

| Khu vực | Vận hành | Cảnh báo | Phòng thí nghiệm | Tổng |
| --- | --- | --- | --- | --- |
| Z01 | 74 | 47 | 0 | 121 |
| Z02 | 58 | 70 | 1 | 129 |
| Z03 | 62 | 60 | 2 | 124 |
| Z04 | 46 | 30 | 0 | 76 |
| Tổng | 240 | 207 | 3 | 450 |

Bảng A.2. Số tín hiệu theo khu vực và kênh công bố.

Nguồn đầy đủ là [equipment_tags.json](../../configs/operating_profiles/equipment_tags.json). Phụ lục này tổ chức đường tra cứu theo vùng. Mã tín hiệu được duy trì thống nhất để dùng cho API, MQTT, Grafana và OPC UA.

Ví dụ `CF-301.trip_feedback` phản ánh phản hồi dừng do bảo vệ, `RM-201.fresh_inlet_tph` biểu diễn lưu lượng liệu mới vào nghiền, `CR-101.main_motor.current_a` là dòng điện động cơ chính. Biến nội bộ có thể được trích xuất để kiểm kỹ thuật nhưng không thuộc tập tín hiệu SCADA công bố.

<!-- pagebreak -->
# Phụ lục B · Nguồn kiểm thử và bằng chứng

| Ca | Định danh trong `tests/test_cross_zone_acceptance.py` |
| --- | --- |
| Mất quạt lò | `test_cf301_trip_propagates_through_kiln_raw_mill_and_clinker_buffer` |
| Thiếu nhiệt sấy | `test_rm201_heat_shortage_changes_feed_and_internal_meal_moisture` |
| Suy giảm phân ly | `test_sp401a_efficiency_ramp_changes_recycle_and_load_without_trip` |
| Kẹt đóng bao | `test_pk501_jam_stops_bags_and_preserves_bulk_dispatch` |
| Lỗi liên tiếp | `test_successive_faults_preserve_state_and_keep_bulk_route_supplied` |

Bảng B.1. Định danh năm kịch bản kiểm chứng liên khu vực.

Các lượt kiểm thử trên Windows và Docker Linux được thực hiện ngày 03 tháng 12 năm 2026. Tại commit `4daaedc`, Windows đạt 76/76 trong 92,787 s và Docker Linux đạt 76/76 trong 89,175 s. Tại hai lượt này, mỗi nhóm hồi quy đều khớp 68/68 trường hợp. Bảng 5.2 nêu riêng kết quả tại commit `3c05109` và lượt Docker Linux tại `4daaedc`.

Dữ liệu tồn kho thuộc kịch bản `configs/scenarios/baseline.json` với bước 1 s. Chuỗi gốc đi kèm Hình 4.3. Năm hình Grafana (Hình 4.4–4.8) dùng cơ sở dữ liệu `cement_v14_evidence`, với mốc quy chiếu 03 tháng 12 năm 2026, 04:41:04 UTC. [Mã phát lại và nạp dữ liệu](../../tools/grafana_evidence.py) cho biết kịch bản, mã tín hiệu và quy cách đối chiếu. Dữ liệu phát lại gồm 30.340 dòng. Hình 4.1 là ảnh giao diện Explorer của hệ thống đang chạy.

Phương trình (2.1)–(2.5) truy xuất theo [mô hình thiết bị](../../src/factory_sim/equipment.py), [tuyến nghiền và xuất xi măng](../../src/factory_sim/cement_dispatch.py) và [chu trình tính của bộ giải](../../src/factory_sim/core/engine.py). Độ trễ của bộ đếm BC-501 được định nghĩa trong danh mục tín hiệu và áp dụng ở [lớp công bố dữ liệu](../../src/factory_sim/core/telemetry.py).

<!-- pagebreak -->
# Phụ lục C · Cấu hình, API và vận hành

| Thành phần | Điểm tra cứu | Vai trò |
| --- | --- | --- |
| Mô hình nhà máy | `configs/plants/bulk_material_line.json` | Thiết bị, kết nối và tham số hệ thống |
| Loại thiết bị và cấu hình vận hành | `configs/model_types/`, `configs/operating_profiles/` | Mô hình dùng lại, thông số và danh mục tín hiệu |
| Bộ giải và HTTP | `src/factory_sim/core/`, `src/factory_sim/server.py` | Chạy kịch bản, phiên live, công bố dữ liệu |
| Explorer | `UI/Explorer.html` | Giao diện thiết bị và kịch bản |
| Cầu nối và kho dữ liệu lịch sử | `docker/telemetry/bridge.py` | Đọc API, gửi MQTT, ghi TDengine |
| OPC UA | `src/factory_sim/telemetry/opcua.py` | Cây thiết bị và dữ liệu giám sát chỉ đọc |

Bảng C.1. Điểm tra cứu theo lớp triển khai.

Explorer mở tại `http://localhost:8000`, Grafana tại `http://localhost:3000`, TDengine UI tại `http://localhost:6060` khi chạy nhóm dịch vụ `telemetry`. OPC UA dùng `opc.tcp://localhost:4840/telemetry/`. Hướng dẫn chạy và lưu kết quả trong vùng lưu trữ Docker xem [5], [README.md](../../README.md) và [compose.yaml](../../compose.yaml).

API kịch bản dùng `GET /api/simulation`. API live dùng `POST /api/live-operation` và `GET /api/live-telemetry`. MQTT sử dụng `factory/<zone>/<line>/<process>/<equipment>`, với SL-401 dùng mã L00 cho thiết bị dùng chung. Phiên live lưu trong RAM; JSON đã xuất được giữ theo cơ chế volume khi cấu hình Compose dùng volume.

# Phụ lục D · Thuật ngữ kỹ thuật

| Thuật ngữ | Ý nghĩa dùng trong báo cáo |
| --- | --- |
| SCADA | Hệ thống giám sát, điều khiển và thu thập dữ liệu |
| Draft / ΔP | Áp suất hút có dấu / chênh áp giữa hai điểm đo |
| Recycle / buffer | Hồi lưu / kho đệm vật liệu |
| Trip / degrade | Dừng do bảo vệ / suy giảm khi vẫn có thể chạy |
| Ground truth | Trạng thái vật lý nội bộ của bộ giải |
| Blaine / free lime | Độ mịn qua diện tích riêng / hàm lượng vôi tự do |

Bảng D.1. Thuật ngữ kỹ thuật.
