# Báo cáo kỹ thuật Cement Factory Simulator V1

**Phiên bản V1.2** — Đối chiếu mã nguồn tại commit `a1b6185`. Báo cáo phân biệt trạng thái do bộ giải tính, số đo giả lập và hình ảnh minh họa trên giao diện.

## Tóm tắt

Cement Factory Simulator V1 mô phỏng dây chuyền sản xuất xi măng theo phương pháp khô, từ tiếp nhận nguyên liệu đến xuất xi măng bao và xi măng rời. Hệ thống giúp người dùng theo dõi vận hành, phân tích sự cố và tái lập các tình huống thử nghiệm. Bộ giải tính cân bằng vật liệu, cập nhật tồn kho và mô phỏng hồi lưu, trao đổi nhiệt giữa các công đoạn. Kết quả được cung cấp qua Explorer, API và tệp JSON. Mô hình gồm bốn khu vực, bảy dây chuyền, 33 thiết bị, 68 kịch bản và 448 mã tín hiệu. Các phép thử xác nhận hành vi phần mềm theo thiết kế. Đặc tính và ngưỡng đo vẫn là giả định của dự án.

## Mục lục

1. [Tổng quan](#chương-1-tổng-quan)
2. [Công nghệ nhà máy và phạm vi mô phỏng](#chương-2-công-nghệ-nhà-máy-và-biên-mô-phỏng)
3. [Kiến trúc hệ thống mô phỏng](#chương-3-kiến-trúc-thực-thi)
4. [Mô hình thiết bị và thuật toán mô phỏng](#chương-4-mô-hình-và-hành-vi-thiết-bị)
5. [Vận hành, liên động và giám sát](#chương-5-vận-hành-liên-động-và-giám-sát)
6. [Kiểm thử và đánh giá](#chương-6-kiểm-thử-và-đánh-giá)
7. [Kết luận và phát triển](#chương-7-kết-luận-và-phát-triển)
8. [Tài liệu tham khảo](#tài-liệu-tham-khảo), [danh mục thiết bị](#phụ-lục-a-danh-mục-33-thiết-bị), [tham số và nguồn](#phụ-lục-b-tham-số-và-nguồn-kiểm-chứng) và [dữ liệu cần bổ sung](#phụ-lục-c-dữ-liệu-cần-bổ-sung)

## Chương 1. Tổng quan

### 1.1. Bối cảnh và bài toán kỹ thuật

Trong dây chuyền xi măng, khả năng vận hành của mỗi công đoạn phụ thuộc vào nguồn nguyên liệu, khả năng tiếp nhận của công đoạn sau và điều kiện công nghệ như thông gió hoặc cấp nhiệt. Các kho chứa và quán tính nhiệt khiến ảnh hưởng của sự cố xuất hiện ở những thời điểm khác nhau. Hệ thống mô phỏng tái hiện các quan hệ này để người dùng có thể đối chiếu tín hiệu tại thiết bị với diễn biến của toàn dây chuyền.

### 1.2. Mục tiêu và phạm vi

Hệ thống phục vụ trình diễn, đào tạo đọc tín hiệu và thử nghiệm phương pháp phân tích sự cố. Đối tượng là một nhà máy xi măng giả định theo phương pháp khô, từ tiếp nhận nguyên liệu đến xuất sản phẩm. Mô hình bao quát dòng vật liệu, dòng khí, trao đổi nhiệt và hồi lưu. Các quy tắc tính của thiết bị được tách khỏi cấu hình nhà máy và đặc tính đo để có thể tái sử dụng ở cấu hình tương thích.

### 1.3. Phương pháp và căn cứ đánh giá

Báo cáo đối chiếu cấu hình nhà máy với quy trình tính toán, cách hiển thị trên Explorer và tiêu chí nghiệm thu của dự án [1]–[6]. Chẳng hạn, một tín hiệu chỉ được mô tả là có thể khai thác khi danh mục đã khai báo nguồn và hệ thống thực sự cung cấp tín hiệu qua giao diện hoặc dữ liệu xuất. Bảng đánh giá mức độ hoàn thiện nằm trong [hồ sơ khảo sát](00_project_analysis.md).

### 1.4. Cách sử dụng kết quả

Kịch bản cơ sở cho biết thiết bị nào đang chạy, kho nào đang tăng hoặc giảm tồn và dây chuyền nào đang xuất sản phẩm. Khi phân tích sự cố, cần so sánh với kịch bản cơ sở tại cùng thời điểm. Căn cứ gồm diễn biến của dòng vật liệu, trạng thái thiết bị do bộ giải xác định và tín hiệu được cung cấp cho người vận hành.

Việc đánh giá có hai cấp. Kiểm thử phần mềm xác minh bộ giải và dữ liệu đo thực hiện đúng hợp đồng mô hình. Xác thực công nghệ cần dữ liệu từ nhà máy để đánh giá độ lớn, thời gian đáp ứng và độ phù hợp của tham số. Các kết quả trong báo cáo thuộc cấp thứ nhất.

### 1.5. Câu hỏi kỹ thuật của các ca đại diện

Ba tình huống sự cố trong báo cáo trả lời ba dạng câu hỏi khác nhau. Sự cố quạt hút cho thấy tác động có thể truyền qua tuyến nhiệt và qua lượng clinker tồn. Suy giảm phân ly cho thấy thiết bị vẫn phản hồi đang chạy trong khi sản lượng giảm và tải hồi lưu tăng. Kẹt máy đóng bao cho thấy sự cố có thể làm tích tồn một ô mà tuyến xuất còn lại vẫn lấy được xi măng. Các nhóm tín hiệu cần quan sát vì vậy phụ thuộc cơ chế gây lỗi và vị trí kho đệm.

Một ca chạy có giá trị khi điều kiện đầu, thời điểm sự kiện và bước mô phỏng được ghi rõ. Báo cáo sử dụng ca cơ sở cùng cấu hình để phân biệt dao động bình thường với ảnh hưởng do sự cố. Kết quả được trình bày bằng dòng vật liệu và tín hiệu đo có đơn vị, đồng thời giữ riêng các chỉ báo chất lượng nội bộ hoặc lấy mẫu.

## Chương 2. Công nghệ nhà máy và phạm vi mô phỏng

### 2.1. Tổng quan dây chuyền công nghệ

AP-42 phân chia sản xuất Portland thành xử lý nguyên liệu, chuẩn bị phối liệu, nung clinker và nghiền hoàn thiện [7]. Trong V1, Z01 bao quát phần tiếp nhận và phối liệu của hai công đoạn đầu. Z02 thực hiện nung, Z03 nghiền hoàn thiện và Z04 mở rộng đến giao hàng. Biên đầu vào là liệu cấp vào crusher và phụ gia theo công thức phối liệu ở nghiền xi măng. Khai thác mỏ, tuyến ướt, lò phản ứng chi tiết và kiểm kê phát thải cấp nhà máy nằm ngoài phạm vi. CO₂ do calcination xuất hiện trong cân bằng khối lượng, với vai trò một dòng mất khối lượng chất khô.

**Hình 2.1. Sơ đồ dòng công nghệ tổng thể của nhà máy.** Nét liền là dòng vật liệu chính, nét đứt là tuyến khí hoặc nhiệt.

```mermaid
flowchart LR
    Raw["Nguồn nguyên liệu"] --> CR["Z01 L01 · Đập, vận chuyển và lưu kho"]
    CR --> RM["Z01 L02 · Định lượng, nghiền sấy, phân ly"]
    RM --> Meal["SL-301 · Bột liệu"]
    Meal --> Kiln["Z02 L01 · Cấp liệu, nung và làm nguội"]
    Kiln --> Clinker["SL-302 · Clinker"]
    Clinker --> A["Z03 L01 · Nghiền A"]
    Clinker --> B["Z03 L02 · Nghiền B"]
    A --> SA["SL-401 · Ô A"]
    B --> SB["SL-401 · Ô B"]
    SA --> Bag["Z04 L01 · Đóng bao và xếp"]
    SB --> Bulk["Z04 L02 · Nạp rời và cân"]
    Kiln -. "PH-301: nhiệt sấy" .-> RM
    Kiln -. "PH-301: khí hút" .-> ID["CF-301"]
```

**Bảng 2.1. Phân chia nhà máy theo khu vực, dây chuyền và công đoạn.**

| Khu vực · Dây chuyền | Trình tự công đoạn | Đầu vào, đầu ra và chức năng |
|---|---|---|
| Z01 · L01 Đập và lưu trữ | P01 tiếp nhận và đập, P02 vận chuyển, P03 lưu kho, P04 thu hồi | Liệu thô → liệu đã đập tại BN-101. Kho và phễu đệm theo cân bằng cấp–rút. |
| Z01 · L02 Nghiền liệu | P01 định lượng, P02 nghiền và sấy, P03 phân ly/hồi lưu, P04 chuyển bột liệu | BN-101 → SL-301. FN-201 hỗ trợ khí, hạt thô SP-201 hồi về RM-201. |
| Z02 · L01 Dây chuyền nung | P01 cấp bột, P02 tiền gia nhiệt, P03 tiền nung, P04 nung, P05 làm nguội, P06 trữ clinker | SL-301 → SL-302. Cooler trả nhiệt về hệ nung. PH nối hút khí CF và nguồn nhiệt RM. |
| Z03 · L01 Nghiền xi măng A | P01 phối liệu, P02 nghiền–điều tiết nhiệt, P03 phân ly/hồi lưu | Clinker + phụ gia → ô A SL-401. Quạt và hồi lưu thuộc tuyến A. |
| Z03 · L02 Nghiền xi măng B | P01 phối liệu, P02 nghiền–điều tiết nhiệt, P03 phân ly/hồi lưu | Clinker + phụ gia → ô B SL-401. Quạt và hồi lưu thuộc tuyến B. |
| Z04 · L01 Đóng bao | P01 cấp xi măng, P02 định lượng và đóng bao, P03 chuyển và xếp | Ô A → bao qua trạm xếp. |
| Z04 · L02 Xuất rời | P01 cấp xi măng rời, P02 nạp xe, P03 cân và kết thúc | Ô B → xi măng rời qua trạm cân. |

Nhà máy được phân chia thành khu vực, dây chuyền và công đoạn. Một thiết bị có thể phục vụ nhiều công đoạn, còn rôto, ổ trục và bộ truyền động là các bộ phận của thiết bị. Mô hình khai báo riêng các kết nối dùng để tính dòng vật liệu. Cụm silo SL-401 phục vụ cả nghiền và xuất hàng, được thống kê một lần tại Z04.

### 2.2. Z01 — Chuẩn bị nguyên liệu

Trong dây chuyền L01, máy đập CR-101 giảm kích thước nguyên liệu. Băng tải BC-101 chuyển liệu đến kho ST-101. Máy thu hồi RC-101 đưa liệu từ kho vào phễu trung gian BN-101. Kho và phễu dự trữ nguyên liệu để công đoạn nghiền không phụ thuộc trực tiếp vào năng suất tức thời của máy đập. Tại L02, cân WF-201 định lượng liệu cho máy nghiền sấy RM-201. Thiết bị phân ly SP-201 chuyển bột đạt yêu cầu tới silo SL-301 và trả hạt thô về máy nghiền. Quạt FN-201 hỗ trợ thông gió. Nhiệt sấy đến từ phần khí hữu ích của tháp PH-301 và nguồn dự phòng theo cấu hình.

**Hình 2.2. Thiết bị và điểm giao của Z01.** Nét đứt chỉ rõ đường hồi lưu, khí hoặc nhiệt.

![Thiết bị và điểm giao Z01](assets_v11/zone-01.png)

### 2.3. Z02 — Sản xuất clinker

Cân cấp lò KF-301 lấy bột liệu từ silo SL-301 và đưa vào tháp cyclone PH-301 để gia nhiệt. Bột liệu tiếp tục qua buồng tiền nung PC-301, sau đó vào lò quay KL-301 để tạo clinker. Thiết bị CL-301 làm nguội clinker và thu hồi nhiệt trước khi chuyển clinker đến silo SL-302. Quạt hút CF-301 duy trì độ hút phía tháp. Mô hình tính phần khối lượng mất do phân hủy cacbonat, nhiệt thu hồi và hàm lượng vôi tự do được báo theo kết quả phân tích mẫu.

**Hình 2.3. Dòng vật liệu, khí và nhiệt của Z02.** Hướng mũi tên theo chiều trao đổi trong cấu hình nhà máy.

![Thiết bị và điểm giao Z02](assets_v11/zone-02.png)

### 2.4. Z03 — Nghiền xi măng

Hai dây chuyền nghiền xi măng A và B lấy clinker từ silo SL-302. Mỗi dây chuyền định lượng clinker và phụ gia theo công thức phối liệu, sau đó nghiền và phân loại bằng thiết bị phân ly. Hạt thô quay lại máy nghiền, còn sản phẩm đạt yêu cầu đi vào ô tương ứng của cụm silo SL-401. Lưu lượng qua máy nghiền gồm liệu mới và liệu hồi lưu. Hai dây chuyền có giới hạn năng suất riêng nhưng cùng phụ thuộc nguồn clinker.

### 2.5. Z04 — Đóng bao và xuất hàng

Xi măng từ ô A được thiết bị FD-501 cấp cho máy đóng bao PK-501. Băng tải BC-501 chuyển bao đến trạm xếp LD-501. Xi măng từ ô B được thiết bị FD-502 cấp tới ống nạp rời SP-502. Trạm cân WS-502 theo dõi lượng đã nạp và khoảng chờ đổi xe theo mô hình. Khi máy đóng bao kẹt, xi măng có thể tích trong ô A trong khi ô B vẫn cấp cho tuyến xuất rời.

**Hình 2.4. Hai vòng nghiền và tuyến xuất theo từng ô silo.** Hai tuyến dùng chung nguồn clinker tại SL-302.

![Hai vòng nghiền và hai tuyến xuất](assets_v11/zone-34.png)

### 2.6. Liên hệ giữa các khu vực

Silo bột liệu SL-301, silo clinker SL-302 và cụm silo xi măng SL-401 nối các khu vực sản xuất. Lượng vật liệu tồn thay đổi theo cân bằng giữa lượng nhập và lượng rút. Tuyến nhiệt từ tháp PH-301 về máy nghiền liệu RM-201 đi ngược chiều dòng vật liệu chính. Vòng hồi lưu hạt thô chỉ nối máy nghiền với thiết bị phân ly trong cùng dây chuyền.

## Chương 3. Kiến trúc hệ thống mô phỏng

### 3.1. Kiến trúc tổng thể

**Hình 3.1. Luồng dữ liệu từ cấu hình đến điểm sử dụng.**

```mermaid
flowchart LR
    C["Cấu hình thiết bị, nhà máy và kịch bản"] --> V["Kiểm tra cấu hình"]
    V --> E["Bộ giải mô phỏng"]
    E <--> D["Mô hình thiết bị, nhiệt và điều phối"]
    E --> T["Xử lý và cung cấp số đo"]
    G["Danh mục tín hiệu"] --> T
    T --> B["Mô phỏng theo kịch bản"]
    T --> L["Mô phỏng trực tiếp"]
    B --> X["API / Xuất tệp qua CLI"]
    L --> U["HTTP / Explorer"]
```

### 3.2. Cấu trúc dữ liệu và cấu hình nhà máy

**Bảng 3.1. Phân lớp triển khai.**

| Lớp | Thành phần | Dữ liệu và trách nhiệm |
|---|---|---|
| Model | model_types JSON và bộ đăng ký mô hình trong Python | ID loại, implementation, cổng theo hướng/loại, quy tắc tham số và component model |
| Thiết bị cụ thể | bulk_material_line.json | Mã thiết bị, cấu hình đầu, nguồn cấp, kết nối, vai trò nhiệt, hai tuyến nghiền và xuất |
| Kịch bản | scenarios và operating_profiles | `duration_s`, lịch `at_s`, `target`, `value`, tùy chọn `offset_s` và dao động theo giá trị khởi tạo bộ sinh số ngẫu nhiên |
| Solver | engine, equipment, các module component, thermal_coupling, cement_dispatch | Trạng thái nội bộ và bản ghi trạng thái cuối bước |
| Dữ liệu công bố | telemetry, signal_conditioning, results | Ánh xạ dữ liệu theo danh mục tín hiệu, số đo, cảnh báo, kết quả phân tích mẫu, dữ liệu chẩn đoán tùy chọn |
| Điểm sử dụng | server, CLI, Explorer | HTTP JSON, export UTF-8, hiển thị đồ họa |

Trước khi mô phỏng, chương trình kiểm tra kiểu thiết bị, miền giá trị tham số, sức chứa, hướng và loại cổng kết nối. Chương trình cũng kiểm tra thời điểm, mức độ sự cố và các tham số được phép thay đổi trong quá trình chạy. Hai nhóm kiểm tra được triển khai tại `load_plant()` và `load_scenario()`.

### 3.3. Bộ giải và cơ chế thực thi

Bộ giải chia tuyến vật liệu nối tiếp thành các đoạn tại vị trí kho chứa. Kết nối hồi lưu phân ly được khai báo riêng. Khối điều phối nghiền và xuất hàng kiểm tra nguồn clinker chung, máy nghiền, quạt, thiết bị phân ly và các cổng của silo. Trong chế độ theo kịch bản, chương trình nạp cấu hình, thực hiện sự kiện theo lịch và tính đến hết thời lượng. Bước tính mặc định là 60 s.

### 3.4. Quản lý thời gian, sự kiện và phiên

Chế độ mô phỏng trực tiếp dùng bước tính 1 s. Khi nhận yêu cầu, máy chủ tính đến thời điểm tương ứng rồi đưa sự cố mới vào lịch của phiên. Máy chủ giữ tối đa 32 phiên, đồng bộ việc xử lý yêu cầu trong từng phiên và loại phiên ít được dùng khi vượt giới hạn. Đặt lại sẽ tạo phiên mới. Trạng thái lưu trong RAM mất khi tiến trình máy chủ dừng.

### 3.5. Luồng dữ liệu và giao tiếp

Trạng thái bộ giải đi qua danh mục kênh và lớp xử lý đo trước khi đến Explorer, API hoặc tệp JSON. Explorer dùng HTTP, còn CLI hỗ trợ chỉ định mô hình nhà máy và thư mục kiểu thiết bị. Sơ đồ hiển thị nằm trong HTML, trong khi cấu hình kết nối tính toán đến từ JSON. Khi đổi thiết bị hoặc cấu trúc kết nối, hai phía cần được đối chiếu.

### 3.6. Ranh giới và vòng đời dữ liệu

Một lần chạy nhận cấu hình ban đầu và lịch sự kiện. Kiểu thiết bị quy định các cổng và miền giá trị của tham số. Cấu hình nhà máy gán giá trị cho từng thiết bị, chẳng hạn sức chứa và lượng vật liệu ban đầu của kho. Khi đến thời điểm sự kiện, máy chủ chỉ thay đổi tham số được phép điều chỉnh hoặc kích hoạt sự cố đã khai báo cho bộ phận liên quan.

Sau mỗi bước, bộ giải lập bản ghi lượng vật liệu tồn, dòng vào–ra, sự kiện và sai số cân bằng. Lớp cung cấp dữ liệu dùng danh mục tín hiệu để xác định nguồn, đổi đơn vị hoặc tạo số đo giả lập. Mã tín hiệu giúp truy ngược tới thiết bị và các biến nguồn. Cảnh báo được đánh giá từ số đo và được lưu riêng khỏi các đại lượng dùng để tính quá trình.

**Bảng 3.2. Dữ liệu theo thời điểm sử dụng.**

| Thời điểm | Dữ liệu chủ yếu | Giới hạn cần giữ |
|---|---|---|
| Khởi tạo | Kiểu thiết bị, cổng, cấu hình ban đầu, giá trị khởi tạo ngẫu nhiên, danh mục đo | ID và cổng phải hợp lệ trước khi chạy. |
| Đầu bước | Tồn khả dụng, sự kiện đến hạn, tham số hiệu dụng | Rút từ tồn đầu, sự kiện thực hiện tại đầu bước. |
| Cuối bước | Lượng vào–ra, lượng tồn cuối bước, trạng thái thiết bị và cân bằng | Dấu thời gian chỉ thời điểm cuối bước tính. |
| Tại điểm sử dụng | Số đo, cảnh báo, kết quả phân tích mẫu và chẩn đoán khi được bật | JSON mặc định công bố theo danh mục, phiên trực tiếp giữ trạng thái trong RAM. |

Việc tách các lớp giúp phân tích sai khác có phương pháp. Nếu tồn và dòng vật lý đổi, cần kiểm tra sự kiện hoặc ràng buộc thiết bị. Nếu chỉ số đo đổi, cần xét nguồn của kênh, tốc độ lấy mẫu, nhiễu và trễ. Sai khác hiển thị được kiểm tra sau cùng bằng mã thiết bị và dữ liệu HTTP cùng phiên.

## Chương 4. Mô hình thiết bị và thuật toán mô phỏng

### 4.1. Biểu diễn vật liệu và cập nhật tồn kho theo hai giai đoạn

Mô hình biểu diễn mỗi lượng vật liệu bằng khối lượng chất khô và khối lượng nước, đều tính theo tấn. Độ ẩm là tỷ số giữa khối lượng nước và tổng khối lượng khi có vật liệu. Bộ giải cập nhật kho theo hai giai đoạn. Trước hết, bộ giải dùng lượng tồn tại đầu bước để tính lượng cấp và lượng tiếp nhận tối đa. Sau đó, bộ giải cập nhật đồng thời các lượng vào, ra và lượng tồn cuối bước. Vật liệu mới nhập kho chỉ có thể dùng để cấp từ bước kế tiếp.

Trong bước có độ dài Δt giờ, tải định mức Q t/h cho khối lượng tối đa Q × Δt. Kiểm tra toàn hệ thống dùng tồn đầu cộng nguyên liệu và phụ gia, trừ xuất ra, CO₂ quá trình và nước bốc hơi. Sai số được tính cho chất khô và nước riêng. Thuộc tính chất lượng được quản lý bên cạnh lượng tồn.

Phép đối chiếu phần dư dùng khối lượng, thay vì cộng trực tiếp các lưu lượng theo t/h. Mỗi lượng cấp hoặc rút được quy đổi theo chính độ dài bước. Dòng tuần hoàn nằm trong biên hệ thống nên ảnh hưởng tải thiết bị nhưng triệt tiêu trong cân bằng tổng. Khối lượng thoát biên bao gồm lượng xuất sản phẩm và phần tách ra trong quá trình. Bộ giải dừng nếu phần dư chất khô hoặc nước vượt dung sai 10⁻⁸ t.

**Bảng 4.1. Đại lượng dùng trong mô hình.**

| Đại lượng | Đơn vị | Vai trò |
|---|---|---|
| Chất khô, nước và tồn khả dụng | t | Cân bằng và giới hạn rút tại đầu bước |
| Năng suất cấp hoặc tiếp nhận | t/h | Giới hạn lượng có thể chuyển trong một bước |
| Lưu lượng khí | m³/s | Thông gió, độ hút và khả năng sấy |
| Nhiệt thu hồi | kW | Ghép cooler–hệ nung, tháp–máy nghiền liệu |
| Tỷ phần mịn và độ ẩm | Không thứ nguyên | Hồi lưu phân ly và nhu cầu bay hơi |
| Hằng số thời gian | s | Động học nhiệt hoặc đáp ứng điểm đo theo từng lớp |

### 4.2. Vận chuyển, định lượng và lưu trữ

Trong cấu hình mặc định, băng tải BC-101 có thể chứa tối đa 3,5 t liệu đang vận chuyển. Trượt băng hoặc tắc máng làm giảm khả năng xả. Kho ST-101 nhận thêm liệu trong giới hạn sức chứa 240 t và bắt đầu với 48 t. Thiết bị thu hồi RC-101 cấp theo năng suất cơ cấu và lượng liệu sẵn có. Phễu BN-101 dự trữ lượng liệu trung gian để cân định lượng có thể tiếp tục cấp khi dòng thu hồi tạm thời giảm.

Cân định lượng WF-201 điều chỉnh lưu lượng cấp theo năng suất khả dụng. Mất tín hiệu có thể khiến số đo không sử dụng được. Sai lệch của cân có thể ảnh hưởng đến lượng liệu được mô hình cấp thông qua cơ chế phản hồi đã triển khai. Bộ kiểm thử kiểm tra riêng hai trường hợp này.

CR-101 minh họa cách ghép sự cố ở bộ phận thiết bị với trạng thái của một thiết bị. Khi rotor kẹt, năng lực giảm theo mức độ kẹt. Kẹt hoàn toàn có thể đưa bộ giải vào trạng thái trip ngay, còn kẹt một phần có tiêu chí theo thời gian. Nếu chưa trip, luật công suất nhân mức danh định với giới hạn chặt hơn giữa kẹt và mòn dụng cụ. Trạng thái trip được giữ trong instance của thiết bị. Một đầu đo rung hỏng chỉ thay đổi kênh đo trong ca mất tín hiệu, vì luật giới hạn vật liệu của máy đập dùng trạng thái cơ khí và bảo vệ đã mô hình hóa.

### 4.3. Nghiền, phân ly và sấy

Nếu lưu lượng sản phẩm mịn là F (t/h) và tỷ lệ hạt mịn trong dòng qua thiết bị phân ly là f, tổng lưu lượng qua vòng nghiền là F/f (t/h). Lưu lượng hạt thô hồi lưu bằng F/f − F (t/h). Máy nghiền phải xử lý cả liệu mới và lượng hồi lưu. Vì vậy, khi f giảm, cùng một lượng sản phẩm có thể đòi hỏi lưu lượng tuần hoàn lớn hơn.

Để xác định khả năng sấy của máy nghiền liệu, bộ giải tính lượng nước cần tách trên mỗi tấn nguyên liệu ướt theo biểu thức `max(0, (w_i − w_target)/(1 − w_target))`. Khả năng bay hơi bằng năng lực danh định nhân với hệ số giới hạn nhỏ nhất trong ba giá trị: khả năng cấp nhiệt tương đối, lưu lượng khí tương đối và 1. Khi có ghép nhiệt, bộ giải có thể duy trì lượng cấp tối thiểu nếu có đủ liệu và còn thông gió. Nếu khả năng bay hơi tại mức cấp này không đáp ứng nhu cầu, độ ẩm đầu ra vượt mục tiêu.

Trong công thức, `w_i` và `w_target` là tỷ phần nước theo khối lượng, lần lượt tại đầu vào và mục tiêu đầu ra. Mẫu số hiệu chỉnh vì khối lượng tổng sau sấy giảm khi nước bốc hơi. Nhu cầu tách bằng 0 nếu liệu đầu vào đã đạt mục tiêu.

### 4.4. Hệ nung và làm nguội clinker

Tháp cyclone PH-301 giới hạn lượng liệu đi qua khi lưu lượng khí hút thấp hơn ngưỡng. Bộ giải lấy chênh áp tham chiếu nhân với bình phương tỷ số lưu lượng hút (giới hạn tỷ số ở 1), rồi nhân tiếp với `(1 + 3 × blockage)`, trong đó `blockage` biểu thị mức tắc. Tại buồng tiền nung và lò, khối lượng chất khô được nhân với `(1 − co2_release_fraction)` theo tham số riêng của mỗi thiết bị. Công suất thu hồi nhiệt ở thiết bị làm nguội bằng lưu lượng clinker (kg/s) nhân nhiệt dung riêng, độ giảm nhiệt, tỷ phần nhiệt thu hồi và tỷ phần gió khả dụng.

### 4.5. Ghép nhiệt và chuyển tuyến khí

Bộ giải mô tả quán tính nhiệt của vùng nung bằng phương trình bậc nhất `x ← x + (x_target − x) × (1 − exp(−Δt/τ))`. Trong đó x là nhiệt độ đầu bước, x_target là nhiệt độ mục tiêu (°C), Δt là bước tính và τ là hằng số thời gian (s). Biểu thức cập nhật nhiệt độ vào cuối bước. Nhiệt độ mục tiêu phụ thuộc vào suất nhiên liệu, lượng liệu cấp và nhiệt thu hồi. Nhiệt khí thải có hằng số thời gian riêng. Công suất thu hồi để sấy phụ thuộc lưu lượng khí, chênh lệch nhiệt độ so với môi trường và tỷ phần khí còn đi qua tuyến sấy. Cấu hình có thể bổ sung nguồn nhiệt dự phòng.

Khi lò còn chạy nhưng máy nghiền mất điều kiện sấy, mô hình chuyển đường khí qua `TO_BYPASS` đến `BYPASS`. Vị trí cửa điều tiết thay đổi theo tỷ số giữa bước tính và thời gian hành trình. Khi máy nghiền đã chạy ổn định và khí đủ nóng, mô hình chuyển qua `TO_DRYING`. Ngưỡng nhiệt chuyển vào và rời chế độ sấy khác nhau để hạn chế chuyển lặp. Lượng cấp tăng dần theo cấu hình. Khi lò dừng, trạng thái là `NO_KILN_GAS`. Tham số `thermal_coupling.enabled` cho phép đối chiếu với chế độ chưa ghép nhiệt.

### 4.6. Phân bổ clinker, nghiền xi măng và xuất hàng

Năng suất của từng dây chuyền nghiền được giới hạn theo năng suất cân cấp, năng suất máy nghiền đã hiệu chỉnh theo tỷ lệ hạt mịn và hệ số thông gió, năng suất phân ly tương ứng với tỷ lệ hạt mịn, và phần sức chứa còn trống tại đầu bước. Bộ giải lấy giới hạn thấp nhất tại `CementDispatch.step()`. Nhu cầu clinker bằng lượng phối liệu chia cho tổng của 1, tỷ lệ thạch cao và tỷ lệ phụ gia tính trên clinker. Khi nguồn clinker không đủ, hai nhánh được giảm cấp theo cùng tỷ lệ. Lượng xuất bị giới hạn bởi tồn của từng ô, năng suất thấp nhất trên tuyến và phần khối lượng xe còn có thể nhận. Khi xe đạt khối lượng mục tiêu, tuyến chờ đổi xe theo thời gian cấu hình.

Khối lượng cuối bước của từng ô bằng tồn đầu cộng xi măng đạt và trừ khối lượng thực giao. Tồn hai ô tính riêng. Đường bao có thể dừng và tích xi măng trong ô A trong khi đường rời tiếp tục lấy từ ô B.

### 4.7. Trạng thái và chỉ báo chất lượng

Hàm lượng vôi tự do trong clinker được ước tính từ độ lệch nhiệt độ vùng nung và thời gian lưu, sau đó giới hạn trong dải cấu hình. Mô hình hòa trộn clinker trong silo theo khối lượng chất khô. Mẫu phân tích được đưa vào hàng đợi và trả kết quả sau thời gian cấu hình. Chỉ số Blaine mô tả độ mịn ước tính của từng dây chuyền và được cung cấp ở những thời điểm trả kết quả mẫu. Các chỉ báo này chưa được đối chiếu với dữ liệu phòng thí nghiệm của nhà máy.

Bộ giải giới hạn kết quả Blaine trong dải cấu hình và làm tròn đến 0,1. Công thức dùng tốc độ thực của thiết bị phân ly. Do đó, sự cố giảm tốc và sự cố chỉ làm thay đổi tỷ lệ hạt mịn có thể cho kết quả Blaine khác nhau. Trạng thái thiết bị và chất lượng tín hiệu đo được ghi riêng để phân biệt trường hợp máy dừng với trường hợp mất số đo.

Giá trị Blaine trước khi giới hạn và làm tròn được tính theo biểu thức `B_raw = B_normal + g_speed × (rpm/rpm_ref − 1) + ε`. B_normal là chỉ số tham chiếu, g_speed là hệ số độ nhạy, rpm và rpm_ref lần lượt là tốc độ thực và tốc độ tham chiếu (vòng/phút), còn ε là nhiễu Gauss của phép lấy mẫu. Các số hạng Blaine có đơn vị m²/kg.

### 4.8. Tích hợp và cập nhật toàn hệ thống

Ở mỗi bước tính, bộ giải thực hiện các sự kiện đến hạn rồi xác định tham số hiệu dụng của thiết bị. Bộ giải dùng tồn đầu bước để tính lượng chuyển, cập nhật đồng thời dòng vào, dòng ra và lượng tồn, sau đó kiểm tra sai số cân bằng. Bản ghi trạng thái được chuyển sang lớp xử lý số đo. Xem trình tự tính và chuyển tuyến khí trong [tập sơ đồ bổ sung](diagrams/01_execution_and_states.md) và thông tin cấu hình 33 thiết bị trong [phụ lục thiết bị](chapters/equipment_register.md).

Các mốc sự kiện được hiểu tại đầu bước, còn khung dữ liệu mang thời điểm cuối bước. Chẳng hạn, sự kiện đặt tại 600 s xuất hiện trong khung 601 s nếu bước là 1 s. Với bước 60 s, khung đầu phản ánh bước có sự kiện là 660 s. Khi so sánh đáp ứng tức thời và dài hạn, cần kiểm tra cả dấu thời gian và độ dài bước để tránh đọc sai thời điểm lan truyền.

### 4.9. Kiểm tra tính toán qua hai cơ chế đặc trưng

**Tải phân ly khi phần mịn giảm.** Tại 1.140 s trong ca SP-401A, mô hình tính 33,87 t/h xi măng đạt và 33,87 t/h hồi lưu khi phần mịn bằng 0,5. Từ quan hệ dòng tổng bằng sản phẩm chia phần mịn, lượng qua vòng nghiền xấp xỉ 67,74 t/h. Kịch bản cơ sở có 35,92 t/h sản phẩm và 26,01 t/h hồi lưu, tức tổng khoảng 61,93 t/h. Do đó, máy nghiền xử lý nhiều vật liệu hơn dù lượng xi măng đạt giảm. Đây là lý do dòng truyền động tăng trong Hình 6.4. Hai con số tổng được suy trực tiếp từ các dòng nội bộ và làm tròn để trình bày.

**Tồn kho tách theo ô khi năng lực xuất thay đổi.** Khi PK-501 kẹt, giới hạn của nhánh bao giảm. Lượng xi măng chuyển vào ô A trong mỗi bước vẫn được tính từ nhánh nghiền A và chỗ còn trống đầu bước. Ô A vì thế tăng tồn nếu lượng nhập lớn hơn lượng rút. Ô B có tồn, đường rút và công suất xuất riêng nên cần đối chiếu dòng FD-502 trước khi kết luận lỗi lan sang tuyến rời. Trạng thái của ô A chỉ ảnh hưởng ngược lên nhánh nghiền A sau khi khoảng trống khả dụng bị giới hạn.

Ở cả hai cơ chế, để diễn giải chuỗi đo cần nhìn vào biến vật lý tương ứng. Dòng điện phản ánh tải hoặc trạng thái chạy, trong khi hồi lưu, lượng sản phẩm và tồn cho biết vì sao tải đổi. Xét riêng một đường đo có thể bỏ qua nguyên nhân nằm ở công đoạn khác.

### 4.10. Điều kiện biên và độ nhạy của mô hình

**Sấy liệu ở giới hạn năng lực.** Một mức giảm nhiệt có thể được bù bằng giảm lượng cấp. Khi lượng cấp tiến đến vùng tối thiểu ổn định, quan hệ đổi vì bộ giải vẫn cho phép cấp ở mức tối thiểu nếu có thông gió và liệu. Trong kiểm thử, đặt hệ số nhiệt ở 0,75 làm lượng cấp giảm nhưng độ ẩm đầu ra vẫn gần mục tiêu 0,50%. Ở mức 0,15, bộ giải cho lượng cấp khoảng 48 t/h, ghi cờ liệu ẩm và độ ẩm ra vượt 3%. Đây là hai điểm kiểm trong không gian tham số giả định, dùng để xác minh điều kiện chuyển hành vi. Các mức này không phải điểm đặt đề xuất cho vận hành.

**Điều kiện quay lại chế độ sấy.** Hai mốc nhiệt và thời gian xác nhận chạy ổn định ngăn chuyển tuyến lặp lại khi mill vừa khởi động hoặc khí còn nguội. Trong khi damper chuyển, hệ số lưu lượng và áp suất nội suy theo vị trí chuyển tiếp. Lượng cấp được giới hạn bởi tốc độ phục hồi đã cấu hình. Khi lò mất hoạt động, mô hình chuyển thẳng sang `NO_KILN_GAS`, do đó cờ bypass và mất nguồn khí cần được giải thích như các trạng thái riêng.

**Ảnh hưởng của bước thời gian.** Hai bước 1 s và 60 s cùng dùng luật giới hạn theo tồn đầu, nhưng lượng chuyển được tính theo khoảng thời gian tương ứng. Các mốc dòng, nhiệt và cạn kho trong cùng chương phải được đọc với bước đã công bố. Dùng bước ngắn khi cần phân biệt phản hồi gần sự kiện, và bước dài khi mục tiêu là theo dõi lượng tồn qua hàng chục phút. Các đồ thị trong Chương 6 áp dụng cách chọn này.

## Chương 5. Vận hành, liên động và giám sát

### 5.1. Nguyên tắc vận hành

Ở chế độ theo kịch bản, bộ giải khởi tạo theo cấu hình nhà máy và thực hiện các sự kiện theo lịch. Ở chế độ trực tiếp, người dùng bắt đầu từ kịch bản cơ sở và có thể bổ sung nhiều sự cố vào phiên. Bỏ chọn lỗi trên giao diện không đồng nghĩa với khôi phục thiết bị. Việc khôi phục chỉ xảy ra nếu mô hình có sự kiện tương ứng, chẳng hạn khôi phục lỗi thủy lực của máy nghiền liệu. Đặt lại phiên sẽ khởi tạo một phiên mới. Bảng 5.1 chỉ liệt kê các điều kiện đã có căn cứ thực thi hoặc kiểm thử.

### 5.2. Liên động và xử lý trạng thái

**Bảng 5.1. Ví dụ điều kiện và hệ quả.**

| Điều kiện | Hành động trong mô hình | Điều kiện lan truyền |
|---|---|---|
| Rôto máy đập CR-101 kẹt hoặc máy dừng bảo vệ | Giới hạn khả năng đập, có thể duy trì trạng thái dừng bảo vệ | Kho ST-101 và phễu BN-101 vẫn cấp từ lượng dự trữ đến khi rút hết lượng khả dụng |
| RC thiếu liệu hoặc phía xả bị cản | Hạn chế lấy liệu, trạng thái di chuyển phản ánh điều kiện cơ cấu | Lượng phễu giảm theo mức WF tiếp tục rút |
| SP hoặc điều kiện thông gió không sẵn sàng | Giới hạn vận hành vòng nghiền | Hồi lưu và thành phẩm thay đổi theo lỗi tương ứng |
| Quạt CF-301 dừng bảo vệ | Tuyến nung mất độ hút, giới hạn cấp lò dù SL-301 còn liệu | Nhiệt sấy giảm có trễ, SL-302 tiếp tục cấp clinker theo tồn |
| Ô SL-401 đầy | Giới hạn nhận sản phẩm của tuyến tương ứng | Hai ô tiếp tục tính riêng theo sản xuất và xuất |
| PK kẹt | Dòng bao mới dừng hoặc giảm | Kênh đếm đầu nhận còn có thể ghi xung đã vào đường trễ |

### 5.3. Sự cố và lan truyền

Các sự cố được phân thành ba nhóm theo cơ chế tác động. Dừng bảo vệ có thể làm năng suất khả dụng giảm về 0. Suy giảm làm thay đổi tham số vận hành theo mức độ hoặc theo các mốc đã định. Hỏng đầu đo làm giảm độ tin cậy của tín hiệu và chỉ ảnh hưởng quá trình khi mô hình có phản hồi hoặc liên động tương ứng. Chẳng hạn, khi mất tín hiệu rung của máy đập, dòng vật liệu vẫn được duy trì. Sai lệch của cân định lượng có thể làm thay đổi lượng liệu thực cấp.

### 5.4. Tín hiệu, cảnh báo và chất lượng dữ liệu

**Hình 5.1. Quy trình xử lý và cung cấp dữ liệu đo.**

```mermaid
flowchart LR
    R["Trạng thái do bộ giải tính"] --> P["Chọn nguồn theo mã tín hiệu"]
    P --> M["Đổi đơn vị hoặc tính số đo suy ra"]
    M --> C["Quán tính, trễ, lấy mẫu, nhiễu và lượng tử hóa"]
    C --> V["Số đo và chất lượng tín hiệu"]
    V --> A["Ngưỡng, chế độ, vùng trễ, thời gian xác nhận"]
    A --> S["Cảnh báo"]
    R --> L["Lấy mẫu và trả kết quả phân tích mẫu"]
```

Mỗi mã tín hiệu xác định thiết bị, biến nguồn, đơn vị, dải đo và đặc tính xử lý. Quán tính và nhiễu của kênh đo không làm thay đổi trạng thái vật lý do bộ giải tính. Tham số `signal_conditioning.enabled` cho phép so sánh số đo trước và sau xử lý. Giá trị khởi tạo bộ sinh ngẫu nhiên của kênh đo được quản lý riêng. Một số giá trị công suất điện được ước tính bằng √3 × V(kV) × I(A) × cosφ(tải) từ dòng điện trước khi cộng nhiễu. Độ trễ của kênh nhiệt khí ra RM-201 là 4 s, còn kênh đếm bao BC-501 là 20 s. Hai giá trị này mô tả độ trễ tín hiệu; lượng liệu đang vận chuyển trên băng BC-101 thuộc mô hình vật liệu.

Khi đại lượng nguồn thay đổi, mô hình có thể trì hoãn việc đưa giá trị mới vào bộ lọc đo. Kênh tương tự tiến tới giá trị đó theo quán tính của đầu đo. Đến kỳ lấy mẫu, chương trình có thể cộng nhiễu, giới hạn trong dải đo và làm tròn theo độ phân giải. Với tín hiệu rời rạc, trạng thái mới chỉ được công bố sau thời gian xác nhận. Vì vậy, thời điểm giao diện báo 0 hoặc BAD có thể muộn hơn thời điểm quá trình thực sự thay đổi.

Cảnh báo được đánh giá theo chế độ vận hành và chất lượng số đo. Cảnh báo nhiệt độ cao của cuộn dây hoặc ổ trục vẫn có thể được đánh giá khi thiết bị dừng. Cảnh báo dòng điện, rung và áp suất dầu phụ thuộc điều kiện chạy ổn định. Khi kênh có chất lượng BAD, hệ thống ngừng đánh giá cảnh báo quá trình dựa trên kênh đó và có thể phát cảnh báo hỏng đầu đo nếu danh mục đã khai báo. Chênh áp thấp của máy nghiền xi măng chỉ được đánh giá khi nghiền ổn định, còn cảnh báo chênh áp cao phụ thuộc trạng thái quạt. Các cảnh báo dùng để giám sát. Điều kiện dừng bảo vệ được tính riêng.

### 5.5. Giám sát và khai thác kết quả

Explorer đọc số đo theo ID và mở bảng vận hành khi chọn thiết bị. Người dùng chọn lỗi sẵn có và gửi vào phiên trực tiếp. Sơ đồ hoạt họa minh họa hướng tuyến. API và CLI cung cấp số đo, cảnh báo và kết quả phân tích mẫu, có thể bật `ground_truth` để chẩn đoán. Docker Compose dùng volume ngoài cho `/app/runs` để giữ kết quả xuất sau khi dừng container.

Trong một lượt quan sát CF-301, sơ đồ cấp nhà máy xác định đường ảnh hưởng qua hệ nung và nghiền liệu. Chuyển sang Z02 để xem thiết bị hút khí trong ngữ cảnh tháp cyclone. Bảng thiết bị cho phép xem dòng, lưu lượng khí, áp suất tương đối và phản hồi chạy hoặc dừng bảo vệ tại cùng thời điểm. Sau chèn sự cố, nhiệt độ tháp, cấp liệu RM-201 và tồn SL-302 cần được xem theo các cửa sổ khác nhau vì quạt, nhiệt và tồn không dùng chung động học.

**Bảng 5.2. Đọc dữ liệu theo mục đích quan sát.**

| Câu hỏi vận hành | Kênh hoặc biến cần đối chiếu | Căn cứ diễn giải |
|---|---|---|
| Quạt hút đã dừng chưa? | Dòng, độ hút và phản hồi trip của CF-301 | Tín hiệu nhanh và phản hồi trạng thái xác nhận tại máy. |
| Nghiền liệu đã bị giới hạn chưa? | Nhiệt cyclone, nhiệt khí và lượng cấp mới RM-201 | Trễ và quán tính làm đáp ứng nhiệt khác đáp ứng điện. |
| Hai dây chuyền nghiền còn nguồn clinker không? | Tồn SL-302 và lượng cấp mới từng nhánh | Kho đệm duy trì cấp khi lò đã ngừng tạo clinker. |
| Xuất rời có bị ảnh hưởng khi kẹt đóng bao không? | Năng lực PK-501, mức hai ô và cấp FD-502 | Hai ô được cân bằng riêng, cần kiểm tra đúng luồng xuất. |

**Hình 5.2. Explorer ở cấp nhà máy.** Cây điều hướng mở từng khu vực và dây chuyền.

![Explorer cấp nhà máy](assets_v11/ui-overview.png)

**Hình 5.3. Explorer ở Z02.** Sơ đồ thể hiện hệ nung, các điểm giao vật liệu và tuyến khí.

![Explorer khu vực Z02](assets_v11/ui-z02.png)

**Hình 5.4. Bảng vận hành CF-301 trong phiên trực tiếp.** Số đo và vùng chọn lỗi xuất hiện theo thiết bị. Các ảnh được chụp từ Explorer tại máy chủ cục bộ.

![Bảng vận hành và chèn lỗi CF-301](assets_v11/ui-cf301.png)

## Chương 6. Kiểm thử và đánh giá

### 6.1. Môi trường và phương pháp

Kiểm thử tự động chạy tại commit `a1b6185`, Windows và Python 3.13.17. So sánh số dùng dung sai tương đối 10⁻⁹ và tuyệt đối 10⁻¹². Cờ, cấu trúc và sự kiện được đối chiếu chính xác. Bộ tham chiếu ghim tồn ST-101 ở 35 t. Các ca nghiệm thu chéo và lần chạy tạo đồ thị sử dụng 48 t mặc định.

### 6.2. Kết quả kiểm thử phần mềm

Lần chạy kiểm thử đạt 76/76 trong 69,567 s. Hai nhóm hồi quy vật liệu và nhiệt/chất lượng đều đạt 68/68. Bộ 68 ca gồm 65 ca gốc, hai ca suy giảm phân ly và một ca trượt băng theo từng nấc. Ngoài hồi quy, bộ thử kiểm tra cân bằng vật liệu, chất lượng BAD, ngưỡng, số đo công suất, trễ, hợp đồng API và xuất dữ liệu.

Ba mức xác minh được dùng song song. Các phép thử mô hình đơn lẻ xác nhận tham số và xu hướng cục bộ. Các ca xuyên khu vực đối chiếu thứ tự sự cố, tồn trung gian, năng lực xuất và phần dư vật liệu. So sánh chuỗi tham chiếu phát hiện thay đổi ở các trường và mốc nhiều hơn mức quan sát trên một hình. Tập trung cả ba mức giúp tách lỗi thuật toán khỏi thay đổi của riêng điểm đo hoặc của giao diện.

Một ví dụ là ca quạt hút. Phép thử nhanh kiểm dòng và độ hút ngay sau sự kiện, rồi kiểm nhiệt và cấp liệu tại các mốc sau đó. Phép thử dài kiểm vẫn còn clinker để cấp ở đầu giai đoạn, sau đó cả hai tuyến mất cấp mới khi tồn cạn. Tuyến xuất rời được kiểm riêng theo lượng có sẵn trong ô của nó. Hai phép thử dùng chung xuất phát điểm nhưng có bước thời gian khác nhau.

**Bảng 6.1. Nghiệm thu liên khu vực với kịch bản cơ sở làm đối chứng.** Đây là tiêu chí của mô phỏng, chưa hiệu chỉnh theo nhà máy. Cột kết quả ghi kết quả của assertion đã chạy.

| Mã | Mục tiêu và điều kiện đầu | Thao tác | Kỳ vọng kiểm thử tiêu biểu | Kết quả thực tế | Đánh giá |
|---|---|---|---|---|---|
| XZ-01 | Lan từ Z02 sang Z01/Z03/Z04, kịch bản cơ sở, tồn đầu ST-101 là 48 t | Quạt CF-301 dừng bảo vệ 600 s | Dòng ≤1 A sau 1 s, PH giảm ≥20 °C đến 660 s, cấp RM giảm ≥20% đến 1.081 s. Clinker cạn trong 4.620–4.740 s | Đạt điều kiện kiểm thử | Đạt |
| XZ-02 | Phân biệt thiếu nhiệt vừa và sâu | Đặt sự cố thiếu nhiệt cho RM-201 tại 600 s, hai mức | Trường hợp vừa giảm cấp 10–25% và giữ ẩm mục tiêu, trường hợp sâu cấp khoảng 48 t/h, ẩm ra ≥3% và tăng ẩm tồn | Đạt điều kiện kiểm thử | Đạt |
| XZ-03 | Phân biệt suy giảm và dừng bảo vệ | Giảm tỷ lệ hạt mịn của SP-401A theo từng nấc | Tại 1.140 s hồi lưu tăng ≥5 t/h, dòng SP ≥4 A và ΔP ≥120 Pa so với kịch bản cơ sở. RUN còn, TRIP tắt | Đạt điều kiện kiểm thử | Đạt |
| XZ-04 | Xác nhận tồn theo ô và dừng đóng bao | PK-501 kẹt tại 600 s | Dòng ≤1 A đến 601 s. Xung trễ có thể tới sau trip. Tồn ô A tăng ≥4 t, FD-502 lệch ≤1% tại mốc kiểm | Đạt điều kiện kiểm thử | Đạt |
| XZ-05 | Kiểm tra tích lũy sự cố | CF, SP-A và PK lỗi tại 600/1.500/2.400 s | Từng phản hồi lỗi đúng cửa sổ, lỗi trước còn hiệu lực. Trong các mốc kiểm, CM-B phụ thuộc tồn khả dụng và xuất rời đạt tỷ lệ yêu cầu so với kịch bản cơ sở | Đạt điều kiện kiểm thử | Đạt |

### 6.3. Vận hành cơ sở

Các đồ thị dùng cùng cấu hình và cùng giá trị khởi tạo bộ sinh ngẫu nhiên cho từng cặp kịch bản cơ sở và sự cố. Bước 1 s làm rõ phản ứng ngay sau sự kiện, còn bước 60 s dùng để theo dõi biến động tồn kho dài hơn. Khối lượng tồn và lưu lượng cấp lấy trực tiếp từ bộ giải. Dòng điện, nhiệt độ khí ở cyclone và tốc độ đóng bao là số đo đã qua xử lý mặc định. Phép nghiệm thu ở Bảng 6.1 dùng giá trị trước lớp xử lý này nên số đo tại cùng thời điểm có thể khác.

**Hình 6.1. Tồn kho ST-101 và SL-302 trong hai giờ đầu.**

![Tồn kho kịch bản cơ sở](assets_v11/plot-baseline.png)

ST-101 giảm từ 48 t xuống 45,78 t sau 120 phút. Với cấu hình này, tốc độ rút trung bình vượt tốc độ cấp. Silo clinker có đường tồn riêng do chênh giữa clinker từ cooler và lượng rút của hai tuyến nghiền. Kết quả là diễn biến của mô hình và cấu hình đang dùng.

### 6.4. Các kịch bản sự cố tiêu biểu

#### 6.4.1. Dừng bảo vệ CF-301

**Hình 6.2. Phản ứng nhanh của dòng quạt, nhiệt cyclone trên và lưu lượng liệu mới vào RM-201.**

![Dòng quạt, nhiệt và cấp liệu khi CF-301 dừng](assets_v11/plot-cf-fast.png)

Khi quạt hút CF-301 dừng bảo vệ tại 600 s, dòng điện giảm từ 309,9 A ở khung 600 s xuống 0,5 A ở khung 601 s. Nhiệt độ khí ở tầng cyclone trên cùng giảm chậm hơn. Tại 660 s, số đo đã qua xử lý là 786,6 °C so với 799,9 °C ở kịch bản cơ sở. Khi nhiệt sấy suy giảm, bộ giải hạn chế lượng nguyên liệu mới cấp cho máy nghiền RM-201. Tại 1.081 s, lưu lượng cấp mới là 71,18 t/h so với 100,00 t/h ở kịch bản cơ sở.

**Hình 6.3. Tồn clinker và cấp mới dây chuyền nghiền B sau khi CF-301 dừng.**

![Tồn clinker và cấp máy nghiền B](assets_v11/plot-cf-stock.png)

Sau khi nguồn clinker từ hệ nung dừng, silo SL-302 tiếp tục cấp cho các máy nghiền xi măng từ lượng còn tồn. Trong lần chạy với bước 60 s, silo chạm ngưỡng cạn ở phút 78. Khi không còn clinker khả dụng, lượng nguyên liệu mới cấp cho hai dây chuyền về không. Kết quả cho thấy vì sao sự cố quạt hút có thể làm công đoạn nghiền liệu giảm tải sớm hơn thời điểm công đoạn nghiền xi măng mất nguồn clinker.

#### 6.4.2. Suy giảm hiệu suất phân ly SP-401A

**Hình 6.4. Hồi lưu, sản phẩm đạt và dòng truyền động khi phần mịn giảm theo từng nấc.**

![Phân ly suy giảm và tải máy nghiền](assets_v11/plot-sp.png)

Từ 600 đến 1.080 s, kịch bản giảm tỷ lệ hạt mịn của thiết bị phân ly SP-401A theo từng nấc. Tại 1.140 s, lưu lượng hồi lưu tăng từ 26,01 lên 33,87 t/h, còn lưu lượng xi măng đạt yêu cầu giảm từ 35,92 xuống 33,87 t/h. Khi tỷ lệ hạt mịn là 0,5, lưu lượng thành phẩm bằng lưu lượng hồi lưu. Dòng truyền động của máy nghiền tăng do lưu lượng tổng qua máy tăng. Cần xem đồng thời dòng truyền động, lượng hồi lưu và phản hồi RUN/TRIP để nhận ra trạng thái suy giảm khi thiết bị vẫn chạy.

#### 6.4.3. Kẹt máy đóng bao PK-501

**Hình 6.5. Tốc độ bao, tồn ô A và cấp tuyến rời sau sự cố đóng bao.**

![Kẹt máy đóng bao và cân bằng tồn](assets_v11/plot-pk.png)

Máy đóng bao PK-501 bị kẹt tại 600 s, làm giảm khả năng xuất bao. Xi măng từ dây chuyền nghiền A vẫn vào silo trong thời gian ô A còn chỗ trống. Tại 1.081 s, ô A chứa 30,14 t so với 25,60 t của kịch bản cơ sở. Tuyến xuất rời lấy từ ô B nên lưu lượng cấp vẫn là 32,96 t/h ở cả hai kịch bản tại cùng thời điểm. Cần đối chiếu tốc độ đóng bao với phản hồi sự cố vì kênh đo có đáp ứng riêng.

### 6.5. Diễn giải và giới hạn

Các lần chạy cho thấy quan hệ nhân quả và mức đáp ứng đã lập trình. Chúng xác nhận tính nhất quán trong mô hình và tái lập trên dữ liệu tham chiếu. Độ lớn và thời gian đáp ứng cần được đối chiếu với dữ liệu nhà máy trước khi sử dụng làm căn cứ vận hành. Thời lượng suite là số đo của lần chạy kiểm thử. [Nhật ký xác minh](04_validation_report.md) ghi chi tiết các phép kiểm tra và phần chưa xác minh.

## Chương 7. Kết luận và phát triển

### 7.1. Kết quả đạt được

Hệ thống đã mô phỏng được các công đoạn chính của dây chuyền xi măng khô trong phạm vi dự án. Kết quả cho phép đối chiếu chuyển động của vật liệu và biến đổi nhiệt với số đo người vận hành quan sát được. Bộ kịch bản và bộ dữ liệu tham chiếu hỗ trợ kiểm tra lại hành vi sau các lần thay đổi phần mềm.

### 7.2. Ưu điểm và hạn chế

Kho đệm và các điều kiện cấp–nhận tạo được diễn biến khác nhau giữa lỗi cục bộ và hậu quả hạ nguồn. ST-101 mặc định cạn dần nếu lượng rút cao hơn lượng vào. RC-101 hoạt động gần định mức giả định, còn độ hút CF-301 thiếu quán tính riêng cho quá trình giảm tốc trong bộ giải. Tham số đo và đặc tính công nghệ cần được hiệu chỉnh.

### 7.3. Ứng dụng

V1 có thể phục vụ demo vận hành, so sánh kịch bản, đào tạo đọc chuỗi tín hiệu và phát triển công cụ phân tích dữ liệu mẫu. Giá trị chính là giữ được quan hệ nhân quả giữa thiết bị, điều kiện vận hành, vật liệu, tồn và nhiệt, đồng thời cho người dùng thấy tác động ở lớp quan sát.

Có thể tái sử dụng các quy tắc cân bằng vật liệu, mô hình kho, băng tải, thiết bị cấp liệu và quạt, cùng cách khai báo kịch bản và cung cấp số đo. Với cấu hình nhà máy mới, cần đối chiếu cổng, nguồn cấp, tham số và tiêu chí kiểm thử. Các cấu trúc phân nhánh tổng quát hoặc nhiều vòng tuần hoàn cần mở rộng bộ giải hoặc xây dựng cơ chế điều phối riêng. Tách cấu hình trình bày khỏi HTML sẽ giảm công việc cập nhật sơ đồ khi nhân bản mô hình.

### 7.4. Hướng phát triển

Ưu tiên hiệu chỉnh theo dữ liệu thật, điều chỉnh tồn và tải Z01, định lượng theo thành phần ở Z03, đo độ trễ tại các biên có điểm nhận, hoàn thiện bảo vệ ổ trục CM và mở rộng hành vi xuất hàng. Danh mục cần cung cấp để hiệu chỉnh được liệt kê ở [05](05_missing_information.md).

## Tài liệu tham khảo

[1] Cement Factory Simulator V1, “Specification.md,” repository dự án, rev. a1b6185. [Tài liệu](../../Specification.md)

[2] Cement Factory Simulator V1, “Sensor-Audit.md,” repository dự án, rev. a1b6185. [Tài liệu](../../Sensor-Audit.md)

[3] Cement Factory Simulator V1, “Thermal-Coupling-Report.md,” repository dự án, rev. a1b6185. [Tài liệu](../../Thermal-Coupling-Report.md)

[4] Cement Factory Simulator V1, “README.md,” repository dự án, rev. a1b6185. [Tài liệu](../../README.md)

[5] Cement Factory Simulator V1, “Default plant and model source,” repository dự án, rev. a1b6185. [Plant](../../configs/plants/bulk_material_line.json)

[6] Cement Factory Simulator V1, “Cross-zone acceptance and regression references,” repository dự án, rev. a1b6185. [Kiểm thử](../../tests/test_cross_zone_acceptance.py)

[7] U.S. Environmental Protection Agency, “Portland Cement Manufacturing,” *AP-42*, ch. 11, sec. 11.6, Feb. 2025. [PDF EPA](https://www.epa.gov/system/files/documents/2025-02/c11s06_final_2-2025_0.pdf)

## Tài liệu mở rộng. Giao diện API

**Bảng API.1. Điểm vào hiện hữu.**

| Giao diện | Dữ liệu vào | Kết quả và vòng đời |
|---|---|---|
| HTTP GET `/` | Trình duyệt | HTML Explorer |
| HTTP GET `/api/simulation` | `scenario`, `ground_truth` tùy chọn | Batch JSON, mặc định baseline |
| HTTP GET `/api/operation` | Query `fault=tên_ca@giây`, có thể lặp cho các ca khác nhau, và cờ chẩn đoán tùy chọn | Batch chạy trên nền baseline, mốc chèn theo bước plant |
| HTTP POST `/api/live-operation` | JSON gồm `session`, `faults`, `reset`, `ground_truth` tùy chọn | ID phiên, frame và catalog; trạng thái trong RAM |
| CLI `python -m factory_sim` | Kịch bản, `--output`, có thể chọn `--plant` và `--models` | Tệp JSON schema version 2 |

Batch công bố metadata thời gian, nguồn, danh mục và danh sách frame. Frame có `measurements`, `alarms`, `lab` khi có mẫu trả và `ground_truth` nếu bật. Tên trường trong từng nhóm được xác định bởi catalog. Các điểm truy xuất mã nằm ở [03](03_source_traceability.md).

## Phụ lục A. Danh mục 33 thiết bị

**Bảng A.1. Z01 — Chuẩn bị nguyên liệu.**

| Thiết bị | Chức năng, đầu vào và đầu ra | Trạng thái, điều kiện, tín hiệu và lỗi |
|---|---|---|
| CR-101 | Đập liệu đầu vào, cấp BC-101 | Rotor và truyền động giới hạn năng lực. Kẹt hoặc bôi trơn hỏng có thể dẫn đến trip. Dòng, rung, nhiệt và RUN/TRIP giúp nhận biết phản ứng. |
| BC-101 | Chuyển liệu đập đến ST-101, giữ lượng liệu trên băng | Trượt hoặc tắc giới hạn xả. Mất cân băng biểu hiện qua chất lượng số đo. |
| ST-101 | Đệm liệu từ băng cho RC-101 | Lượng tồn phụ thuộc chênh lệch cấp–rút. Báo cao giả có thể tác động điều kiện nạp. Baseline mặc định cạn dần. |
| RC-101 | Thu hồi liệu từ kho sang BN-101 | Cầu, cơ cấu cào và xích ảnh hưởng năng lực. Có thể dừng khi thiếu liệu/hạ nguồn cản. Encoder hỏng và kẹt cơ khí có hành vi khác nhau. |
| BN-101 | Đệm trước WF-201 | Tồn, mức và lượng xả. Vón cửa ra làm thiếu liệu hạ nguồn dù phễu còn tồn. |
| WF-201 | Định lượng cho RM-201 | Tách mất tín hiệu, lệch cân và kẹt. Lệch cân có thể tác động lượng cấp vật lý qua mô hình feeder. |
| RM-201 | Nghiền và sấy, đưa dòng sang SP-201 | Giới hạn tải theo gió, nhiệt, liệu, hồi lưu và thủy lực. Theo dõi dòng, ΔP, rung, nhiệt vào/ra. |
| SP-201 | Bột đạt sang SL-301, hạt thô hồi lưu | Tốc độ và năng lực truyền động ảnh hưởng hồi lưu và năng lực cả vòng. |
| FN-201 | Dòng khí hỗ trợ nghiền/sấy | Vị trí cửa điều tiết, cánh quạt và bộ truyền động tác động lưu lượng/áp. Lỗi quạt có thể làm giảm cấp RM trước khi silo phản ứng. |

**Bảng A.2. Z02 — Sản xuất clinker.**

| Thiết bị | Chức năng, đầu vào và đầu ra | Trạng thái, điều kiện, tín hiệu và lỗi |
|---|---|---|
| SL-301 | Đệm bột liệu phân ly cho KF-301 | Tồn và ẩm hỗn hợp phụ thuộc dòng vào/ra. Tắc xả và lỗi đo mức được mô phỏng riêng. |
| KF-301 | Cấp bột vào tháp PH | Phụ thuộc tồn và trạng thái nhận của tuyến nung. Dòng cân và RUN theo dõi trạng thái cấp. |
| PH-301 | Tiền gia nhiệt, chuyển bột đến PC. Đầu khí nối CF và nguồn nhiệt sấy | Tắc cyclone giảm năng lực. Các kênh nhiệt và áp theo tầng phản ánh trạng thái khí giản lược. |
| PC-301 | Tiền nung trước KL, dùng nhiên liệu và gió ba | Thay đổi nhiên liệu tác động quá trình. Đo giả lập nhiệt, áp ra, ΔP và gió ba. Damper chưa công bố. |
| KL-301 | Tạo clinker nóng cho CL | Trạng thái bộ truyền động, cấp liệu, nhiên liệu và điều kiện hệ nung. Bộ giải giữ nhiệt độ vùng nung và chỉ báo chất lượng, đồng thời cung cấp số đo dòng điện truyền động. |
| CL-301 | Làm nguội clinker và thu hồi nhiệt | Lỗi gió hoặc ghi làm giảm năng lực. Theo dõi áp dưới ghi, tốc độ ghi và nhiệt clinker ra. |
| CF-301 | Hút khí từ tháp PH-301 và duy trì độ hút | Áp suất tương đối âm khi quạt hút. Khi quạt dừng bảo vệ, lưu lượng trong mô hình về 0 tại bước tính, còn nhiệt độ thay đổi theo quán tính. |
| SL-302 | Trữ clinker, cấp hai tuyến xi măng | Trộn thuộc tính và giới hạn rút theo tồn. Hết tồn làm cả hai tuyến thiếu clinker. |

**Bảng A.3. Z03 — Nghiền xi măng.**

| Thiết bị | Chức năng, đầu vào và đầu ra | Trạng thái, điều kiện, tín hiệu và lỗi |
|---|---|---|
| WF-401A | Cấp hỗn hợp clinker/phụ gia cho CM-401A | Năng lực cấp và trạng thái bộ truyền động. Thành phần theo công thức phối liệu, các điểm đo riêng hoãn. |
| CM-401A | Nghiền liệu mới và hồi lưu, cấp SP-401A | Tải theo dòng tổng. ΔP có phần gió và liệu. Đo nhiệt, dòng, công suất, rung, áp dầu. Có kịch bản riêng cho dừng bảo vệ và mòn. |
| SP-401A | Phân ly và trả hạt thô về CM-A, cấp ô A | Dừng bảo vệ làm gián đoạn phân ly. Khi tỷ lệ hạt mịn giảm dần, hồi lưu, chênh áp và tải thay đổi trong khi máy vẫn chạy. |
| FN-401A | Thông gió cho CM-A | Áp hút, dòng, nhiệt và rung. Quạt dừng bảo vệ làm thay đổi điều kiện thông gió của dây chuyền A. |
| WF-401B | Cấp hỗn hợp clinker/phụ gia cho CM-401B | Dùng cùng mô hình với dây chuyền A, cấu hình và trạng thái riêng. Cả hai phụ thuộc SL-302. |
| CM-401B | Nghiền và cấp SP-401B | Áp dụng quy tắc như dây chuyền A với kênh đo riêng. Chưa triển khai dừng bảo vệ theo ngưỡng nhiệt độ ổ trục HH. |
| SP-401B | Phân ly, hồi lưu về CM-B và cấp ô B | Có kịch bản riêng cho dừng bảo vệ và suy giảm từng nấc. Blaine được cung cấp theo kết quả phân tích mẫu của dây chuyền. |
| FN-401B | Thông gió cho CM-B | Theo dõi áp, dòng, nhiệt và rung cho thiết bị B. |

**Bảng A.4. Z04 — Đóng bao và xuất hàng.**

| Thiết bị | Chức năng, đầu vào và đầu ra | Trạng thái, điều kiện, tín hiệu và lỗi |
|---|---|---|
| SL-401 | Nhận từ A/B, cấp ô tương ứng cho hai tuyến xuất | Tồn tách theo ô, giới hạn theo sức chứa và tồn khả dụng. Ô đầy cản tuyến tương ứng. |
| FD-501 | Rút ô A và cấp packer | Năng lực cấp bị giới hạn bởi tồn và điều kiện nhận. Có ca kẹt feeder. |
| PK-501 | Định lượng xi măng vào bao | Kẹt máy đóng bao làm giảm/dừng đóng bao. Có số đo cân bao, đếm, tốc độ bao và tín hiệu báo sự cố. |
| BC-501 | Chuyển bao đến LD-501 | Kịch bản tăng dần mức trượt làm tốc độ băng sai khác với tang băng tải. Kênh đếm đầu nhận có trễ cấu hình. |
| LD-501 | Xếp bao ra phía phương tiện | Dừng trạm hạn chế khả năng xuất. Có kênh đếm tại điểm xếp. |
| FD-502 | Rút ô B, cấp xi măng rời | Tồn ô B và năng lực nạp giới hạn khối lượng xuất. Có ca kẹt cấp. |
| SP-502 | Chuyển xi măng rời từ feeder vào xe | Có logic dừng nạp. Kênh vị trí ống và hút bụi được hoãn. |
| WS-502 | Theo dõi lượng nạp qua cân xe | Tích lũy lượng nạp và điều phối theo mục tiêu xe. Có ca mất cân, chưa có kênh khối lượng xe cả tải và khối lượng xe rỗng. |

## Phụ lục B. Tham số và nguồn kiểm chứng

**Bảng B.1. Tham số và bằng chứng trọng tâm.**

| Nhóm | Giá trị hoặc quy tắc | Nguồn đối chiếu |
|---|---|---|
| Thời gian | Batch 60 s mặc định, trực tiếp 1 s | plant JSON, server.py |
| ST-101 | 48 t mặc định, 240 t sức chứa. Kiểm thử hồi quy dùng 35 t | bulk_material_line.json, solver_fingerprint.py |
| Ghép nhiệt | Bật mặc định. Trở lực đổi khi chuyển tuyến khí | thermal_coupling.py, Thermal-Coupling-Report.md |
| Vật liệu và hồi lưu | Chất khô, nước, tồn đầu bước và giới hạn công suất tổng | equipment.py, core/engine.py, cement_dispatch.py |
| Bộ kiểm thử | 76/76. Vật liệu 68/68, nhiệt/chất lượng 68/68 | tests/, 04_validation_report.md |
| Dữ liệu công bố | Catalog, xử lý đo và cảnh báo theo chế độ | equipment_tags.json, core/telemetry.py, core/signal_conditioning.py |

Danh mục API, [tham số chi tiết 33 thiết bị](chapters/equipment_register.md), [ma trận truy xuất nguồn](03_source_traceability.md) và [nhật ký xác minh](04_validation_report.md) cung cấp căn cứ để kiểm tra sâu từng trường hợp.

## Phụ lục C. Dữ liệu cần bổ sung

**Bảng C.1. Dữ liệu phục vụ hiệu chỉnh và xác thực.**

| Nguồn | Dữ liệu và công dụng |
|---|---|
| Công nghệ và tự động hóa | PFD/P&ID, điểm đo và ma trận liên động để xác nhận cấu trúc kết nối và điều kiện vận hành. |
| Vận hành và bảo trì | Historian có dấu thời gian, ca trip và đường cong tải để kiểm tra độ nhạy, động học và ngưỡng. |
| Đo lường và phòng thí nghiệm | Mức–thể tích, tốc độ băng, thời gian truyền, Blaine và hàm lượng vôi tự do để hiệu chỉnh và đối chứng. |
| Kho và xuất hàng | Quy tắc đổi mác, cân xe, cân bao và lệnh xuất để mở rộng phạm vi. |

Chi tiết đầu mối và ưu tiên thu thập được ghi trong [danh sách thông tin còn thiếu](05_missing_information.md).
