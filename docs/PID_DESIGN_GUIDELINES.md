# Quy tắc thiết kế P&ID cho Cement Factory Simulator V1

## 1. Phạm vi và căn cứ

Trong dự án, **P&ID** là sơ đồ công nghệ và giám sát mô phỏng dùng ngôn ngữ đồ họa P&ID. Bố cục theo Process Flow Diagram (PFD), giá trị và trạng thái theo phong cách Process Mimic. Phạm vi sử dụng là thiết kế, review và giám sát simulator. Hồ sơ thi công, đấu dây và nghiệm thu nhà máy cần tài liệu kỹ thuật riêng.

**Phải** là điều kiện nghiệm thu. **Nên** là mặc định thiết kế, có thể thay đổi khi topology hoặc khả năng đọc yêu cầu.

| Nguồn | Áp dụng trong dự án |
| --- | --- |
| [ISO 10628-1:2014](https://www.iso.org/standard/51840.html) | Tham chiếu phân loại, nội dung và trình bày sơ đồ dòng công nghệ. |
| [ISO 10628-2:2012](https://www.iso.org/standard/51841.html) | Nguồn chính để chọn ký hiệu thiết bị và đối chiếu hình học. |
| [ANSI/ISA-5.1-2024](https://www.isa.org/standard/isa-5-1) | Nguồn chính cho nhận diện và ký hiệu chức năng đo, chỉ thị và điều khiển. |
| [DIN 28004-1:1988-05](https://www.dinmedia.de/en/standard/din-28004-1/1384419) | Tham khảo lịch sử về các loại sơ đồ và nội dung. DIN Media ghi nhận phần này đã bị rút. |

Mỗi quy tắc và ký hiệu khi review phải có một mức căn cứ:

| Mức | Điều kiện sử dụng |
| --- | --- |
| **STANDARD** | Đã đối chiếu trực tiếp điều, bảng hoặc hình đúng phiên bản. Ghi số tham chiếu và phạm vi áp dụng. |
| **ADAPTED** | Dựa trên cấu trúc hoặc ngôn ngữ của chuẩn, có điều chỉnh cho simulator. Mô tả phần điều chỉnh. |
| **PROJECT-SPECIFIC** | Quy ước riêng, gồm màu, hiệu ứng live, mã loop dự án và symbol mở rộng. Ghi ý nghĩa trong tài liệu và legend khi xuất hiện trên sơ đồ. |

Phạm vi và phiên bản các chuẩn trên đã được kiểm tra qua thông tin công khai của nhà phát hành. Bảng mã bên dưới dùng thêm [tài liệu kỹ thuật do ISA xuất bản, chương 7, hình 7-9](https://www.isa.org/getmedia/e122051e-8c8c-48be-97ef-5d344c585771/Chapter7_Control#page=17) để kiểm tra nghĩa chữ cái. Đây là nguồn của phiên bản trước. Hình học từng symbol thiết bị, biến thể ký hiệu vị trí truy cập của instrument và mọi tổ hợp mã theo bảng đầy đủ năm 2024 còn cần đối chiếu trực tiếp trước khi gắn **STANDARD**. Giữ ISO làm cơ sở thiết bị và ISA làm cơ sở instrumentation. Mọi thay thế từ nguồn khác phải có lý do và được ghi rõ.

## 2. Chọn phạm vi và xác thực nội dung

Tuân theo cấu trúc **Factory → Zone → Line → Process → Equipment → Component**. Một equipment có thể tham gia nhiều process. Chỉ vẽ một lần trong dòng liên tục nếu cùng đối tượng và không có lý do cần tách.

| Cấp | Nội dung cần thể hiện |
| --- | --- |
| Factory | Zone, Line, các nút đệm dùng chung và dòng liên vùng chính. |
| Zone | Liên kết giữa các Line và điểm giao với Zone khác. |
| Line | Một sơ đồ chính liên tục gồm toàn bộ Process, Equipment, thông số và trạng thái vận hành quan trọng. |
| Process | Thể hiện đầy đủ trong sheet tổng hợp của Line, với ranh giới công đoạn và chú thích kỹ thuật khi cần. |

Mỗi Line có duy nhất một P&ID tổng hợp đầy đủ các Process. Dropdown P&ID chỉ liệt kê các Line có bản vẽ theo dạng `mã Line · tên Line`, ví dụ `L01 · Crushing & Storage`. Các Process nằm trong nội dung sheet và không có mục con trong dropdown.
| Equipment | Cơ cấu chính, component đã mô hình hóa, vị trí đo và chi tiết telemetry cần cho vận hành. |

Trước khi vẽ, lập danh sách equipment, kết nối, component và điểm đo từ các nguồn sau:

1. [Cấu hình plant](../configs/plants/) xác nhận Equipment ID, model, port, dung tích và nhánh khác nhau giữa các bản plant. Đọc dung tích từ plant đang chạy.
2. [Equipment model và component implementation](../src/factory_sim/) xác nhận chức năng vật lý, nguồn số đo, trạng thái, trip và quan hệ nhân quả thực sự.
3. [Equipment tag catalog](../configs/operating_profiles/equipment_tags.json) xác nhận tag, đơn vị, metadata và ngưỡng alarm. [Operating profiles](../configs/operating_profiles/) cung cấp ngữ cảnh vận hành.
4. Kiểm tra các cạnh `connections` trong plant và đối chiếu với [topology theo Zone](technical_report/diagrams/02_zone_topology.md), [Specification](../Specification.md) và [tài liệu Explorer](UI-Explorer-Design.md). Khi tài liệu mô tả khác implementation, dùng cấu hình và mã đang chạy cho sơ đồ mô phỏng.

Phải loại khỏi sơ đồ chính thức mọi thiết bị minh họa HOLD và mọi component, sensor, actuator hoặc liên kết vật lý chưa xác nhận. Không tạo tag, ngưỡng, vòng điều khiển hoặc PLC/DCS để lấp chỗ trống trên sơ đồ. Với trạng thái xác định từ fault nội bộ, vẽ đường phản hồi tới vị trí hiển thị khi cần. Mũi tên phản hồi không mang nghĩa tín hiệu vào logic trip.

## 3. Equipment symbols

Mọi sơ đồ mới phải dùng symbol đã được duyệt trong thư viện vector dùng chung. [Symbol Gallery](../UI/SymbolGallery.html) trình bày hình hiện tại, hình đề xuất, model, nguồn, mức căn cứ và điểm nối. Mỗi symbol mới phải có đủ các thông tin này trước khi duyệt. Hình cũ trong [Explorer.html](../UI/Explorer.html) chỉ được tái sử dụng sau khi xác minh, và proposal phải được duyệt trước khi đưa vào renderer `pidSheetSvg` hoặc dữ liệu `linePidSheets`.

Kiểm tra model trước khi chọn hình. Giữ đặc trưng nhận dạng khi giản lược. Các gợi ý dưới đây là quy ước **PROJECT-SPECIFIC** cho đến khi từng hình được đối chiếu. Plant quyết định thiết bị nào xuất hiện.

| Nhóm | Đặc trưng cần giữ khi chọn hoặc duyệt symbol |
| --- | --- |
| Crusher | Thân buồng đập và dấu nhận diện. CR-101 là rotor crusher, dùng hình minh họa có dấu X và hai hông vát. Chỉ ghi kiểu búa, hàm hoặc cuộn khi model xác nhận. |
| Băng tải, gầu tải, vít tải | Băng tải có puly và đai. Gầu tải thể hiện hướng nâng. Vít tải thể hiện trục vít trong máng. |
| Stockpile, bridge scraper reclaimer | Kho liệu thể hiện khối đống. Máy thu hồi phân biệt bằng cầu/giàn cào phù hợp cơ cấu được mô hình hóa. |
| Hopper, bin, silo | Thân chứa và cửa xả rõ ràng. Tỷ lệ và hình mái phân biệt loại chứa. |
| Weigh feeder | Thể hiện cơ cấu cấp liệu và vị trí cân nếu được mô hình hóa. |
| Ball mill, vertical roller mill | Phân biệt thân quay ngang với buồng nghiền đứng. Xác nhận kiểu máy trước khi vẽ. |
| Separator, cyclone, preheater, calciner | Giữ các port phân dòng. Chỉ thể hiện tầng cyclone hoặc buồng phản ứng có trong mô hình. |
| Rotary kiln, clinker cooler | Lò dạng thân quay, đầu vào/ra rõ ràng. Cooler thể hiện kết nối clinker và nhánh khí/nhiệt đã xác nhận. |
| Fan, bag filter, packing machine | Thể hiện đặc trưng quạt, buồng lọc hoặc đầu ra bao tương ứng với chức năng mô hình. |

Mỗi symbol phải có hình chuẩn, tỷ lệ, nét, port vào/ra, điểm gắn drive hoặc instrument khi có, vị trí Equipment ID và vùng hiển thị giá trị. Mặc định đặt ID sát dưới thân và số đo cạnh symbol tương ứng. Ký hiệu motor `M` nối bằng nét liền cơ khí tới drive port nếu có motor được mô hình hóa. Với symbol chuyên ngành chưa có hình phù hợp, ghi **PROJECT-SPECIFIC**, mô tả chức năng, nguồn kỹ thuật hoặc cơ sở cơ khí, port và đối tượng được phép dùng.

## 4. Instrumentation

Sensor phát hiện đại lượng vật lý. Transmitter xuất tín hiệu đo. Indicator hiển thị giá trị. Switch đổi trạng thái tại điều kiện xác định. Controller thực hiện luật điều khiển. Phân biệt thiết bị hiện trường và chức năng xử lý/hiển thị. Vòng tròn trơn dùng cho thiết bị hiện trường đã xác nhận. Hình hiển thị dùng chung trong Explorer là quy ước **ADAPTED**, dùng cho chức năng hiển thị của simulator. Chỉ ghi PLC/DCS hoặc dùng ký hiệu vị trí cụ thể khi mô hình có cơ sở xác nhận. Trạng thái RUN/TRIP có thể dùng nhãn phản hồi, kể cả khi không có khối logic trên bản vẽ.

Bảng mã áp dụng ở mức **ADAPTED**. Chữ đầu thể hiện đại lượng, chữ sau thể hiện chức năng. Chỉ chọn mã sau khi biết chức năng thật của điểm đo.

| Mã | Dùng cho |
| --- | --- |
| TT / TI | Truyền / chỉ thị nhiệt độ. |
| PT / PI / PDI | Truyền / chỉ thị áp suất / chỉ thị chênh áp. Chênh áp suy ra không tạo thêm hai pressure tap. |
| LT / LI | Truyền / chỉ thị mức. Tiếp điểm suy ra từ mức phải phân biệt với switch vật lý. |
| FT / FI | Truyền / chỉ thị lưu lượng. Ghi rõ loại lưu lượng và đơn vị. |
| ST / SI | Truyền / chỉ thị tốc độ, ghi rõ rpm hoặc m/s. |
| VT | Truyền số đo rung. |
| WT / WIT | Truyền / chỉ thị kết hợp truyền trọng lượng hoặc lực. Dùng khi mô hình thực sự có chức năng này. |
| ZT / ZS | Truyền vị trí / công tắc vị trí được mô hình hóa. |
| IT / II | Truyền / chỉ thị dòng điện, đơn vị A. |
| JI | Chỉ thị công suất, đơn vị kW khi là công suất tác dụng. Gắn EST hoặc DER theo nguồn. |

Với cân băng, tải dọc băng (kg/m), trọng lượng/lực, khối lượng cộng dồn (t) và lưu lượng khối lượng (t/h) là các đại lượng khác nhau. Dùng `FI` cho chỉ thị t/h trong thiết kế mới. Nếu giữ mã `WIT` cũ cho t/h, ghi đây là alias **PROJECT-SPECIFIC** và ghi rõ đại lượng trong tooltip. Nếu số đo lấy từ outlet solver, xác nhận nguồn và dùng chỉ thị DER khi đó là giá trị tính được. Giữ mã loop hiện có nếu chức năng không đổi. Instrument ID phải duy nhất trong phạm vi dự án, có equipment/component hoặc chức năng giám sát liên quan, và tooltip trỏ chính xác tới catalog tag nếu có. Một điều kiện số hoặc giá trị publish không tự chứng minh sự có mặt của một transmitter.

## 5. Đường nối và bố cục

- **Minimal Orthogonal Routing.** Ưu tiên một đoạn ngang hoặc đứng, sau đó là một hoặc hai góc gấp. Căn chỉ thị với điểm đo và bỏ các đoạn trung gian dư thừa. Khi cần thêm góc để tới đúng điểm neo, tránh giao cắt hoặc chừa chỗ cho nhãn và giá trị, ưu tiên tính chính xác kỹ thuật.
- **Distinct Functional Symbols.** Thiết bị cùng họ có thể dùng chung thân. Dùng nét bổ sung có căn cứ để nhận ra sự khác nhau về chức năng đã mô hình hóa. WF-201 dùng thân 3821 với dấu đoạn cân và khối load cell theo quy ước dự án, phân loại ADAPTED. BC-101 dùng hình băng tải 3821 đã duyệt.
- **Accurate Port and Arrow Alignment.** Đầu route trùng với port sau khi áp dụng scale, rotate và translate. Đoạn cuối tiếp cận từ phía ngoài theo hướng của port. Marker căn theo tiếp tuyến đoạn cuối và chừa khoảng hở theo độ dày viền equipment, trong khi đường công nghệ vẫn chạm port. Kiểm tra cả viền bình thường và khi có alarm hoặc trip.
- **Single Source of Symbol Geometry.** Explorer và Symbol Gallery dùng cùng SVG trong `PidSymbols.js`. Khai báo thuộc tính nét và fill đặc thù trong fragment khi thuộc tính kế thừa có thể làm thay đổi cách đọc hình. Gallery dùng vector tham chiếu riêng cho phần so sánh và dùng chính fragment đã duyệt cho hình sử dụng.
- **Consistent Auxiliary Symbol Size.** Motor, vòng đo và các symbol phụ trợ cùng loại dùng kích thước hiển thị thống nhất trên sheet, độc lập với tỷ lệ equipment chính. Khi đổi kích thước, tính lại điểm nối và khoảng cách nhãn, giữ hình học cơ sở.

Bảng sau là quy ước **PROJECT-SPECIFIC**. Explorer dùng các biến màu CSS và hiện có khí/nhiệt/hồi lưu nét đứt. Bảng chốt mặc định cho thiết kế mới. Khi chuyển một sheet cũ, phải cập nhật cả route, marker và legend tương ứng trong cùng thay đổi.

| Tuyến | Kiểu nét và màu trên nền tối |
| --- | --- |
| Vật liệu rời | Nét liền cam/vàng cam (`--material`), có mũi tên. Mặc định 2 đơn vị SVG như sheet tổng hiện có. |
| Khí công nghệ | Nét liền xanh xám, mũi tên và nhãn khí. |
| Khí nóng có vận chuyển khối lượng | Nét liền đỏ, mũi tên và nhãn khí nóng. |
| Nhiên liệu | Nét liền nâu, mũi tên và nhãn loại nhiên liệu nếu đã xác nhận. |
| Hồi lưu vật liệu | Nét liền cùng màu dòng vật liệu, có nhãn hồi lưu và mũi tên về điểm nhập dòng. |
| Truyền nhiệt | Nét đứt dài đỏ/cam đỏ, nhãn nhiệt, mũi tên theo hướng truyền. |
| Điểm đo gắn thiết bị/quá trình | Nét liền mảnh trung tính, theo điểm đo đã xác nhận. |
| Tín hiệu đo | Nét đứt xanh dương, khoảng 1,4 đơn vị SVG theo Explorer. Mũi tên khi cần chỉ chiều tín hiệu. |
| Dữ liệu suy ra / phản hồi hiển thị | Nét chấm xanh dương, khoảng 1,5 đơn vị SVG. Gắn nhãn hoặc dẫn giải trong legend. |
| Truyền động | Nét liền mảnh trung tính, nối đúng port cơ khí, không có mũi tên dòng liệu. |
| Ranh giới Process | Nét gạch chấm hoặc nét đứt mảnh xám. Chỉ dùng khi giúp đọc bố cục. |

Nên đi ngang/dọc, từ trái sang phải hoặc trên xuống dưới và dùng tuyến đứng, song song, hồi lưu theo topology. Phải nối đúng port, đặt mũi tên ở đoạn dễ thấy trước đích, tránh gấp khúc và tránh đè chữ hoặc symbol. Điểm giao có nối dùng chấm nút. Điểm giao không nối dùng khoảng hở hoặc cầu vượt, có giải thích khi dùng. Connector qua Line/Zone ghi đích rõ, có thể dùng dạng ngũ giác theo quy ước Explorer. Đường vật liệu rời mô tả vận chuyển trong mô hình, giữ biểu tượng máng/băng khi model xác nhận. Không thêm ký hiệu đường ống cho tuyến vận chuyển rời.

Ưu tiên nền tối, symbol trắng hoặc xám sáng, nét mảnh nhất quán và khoảng trống đủ đọc giá trị. Dùng các symbol nối trực tiếp làm trung tâm. Tránh card thiết bị rời, khối chữ nhật chung thay symbol, raster, 3D, gradient và bóng đổ. Legend phải giải thích các ký hiệu, kiểu nét và trạng thái thực sự xuất hiện. Mỗi loại tuyến phải có thêm kiểu nét, nhãn hoặc dấu hiệu ngoài màu.

## 6. Giá trị vận hành và trạng thái

Nên chọn 2–4 giá trị hữu ích mỗi equipment trên sheet Line khi catalog có dữ liệu phù hợp. Đặt sát symbol hoặc vòng chỉ thị. Ghi đại lượng và đơn vị, kể cả khi UI đổi fraction thành %. Thông số chi tiết đưa vào inspector.

| Nhóm thiết bị | Giá trị ưu tiên nếu có |
| --- | --- |
| Crusher / conveyor | Dòng motor, tốc độ rotor hoặc băng, rung, nhiệt độ, lưu lượng băng. |
| Stockpile / bin / silo | Mức, tồn kho, dung tích plant đang chạy. |
| Reclaimer | Lưu lượng thu hồi, dòng drive, tốc độ xích, vị trí. |
| Mill / separator | Công suất, lưu lượng, tốc độ, chênh áp hoặc thông số phân ly. |
| Kiln / cooler / fan | Nhiệt độ, tốc độ, lưu lượng liệu/khí và áp suất tùy chức năng. |

Phân loại nguồn theo **PROJECT-SPECIFIC**. `MEAS` là đầu đo mô phỏng. `EST` là ước tính dựa trên mô hình hoặc giả định. `DER` là kết quả tính hoặc suy logic từ đại lượng khác. `INTERNAL` là trạng thái nội bộ solver, chỉ hiển thị khi có kênh được phép sử dụng. Ghi loại nguồn trong nhãn hoặc tooltip. Các nguồn EST, DER và INTERNAL dùng ký hiệu hiển thị phù hợp. Với snapshot, ghi thời điểm và nguồn. Dữ liệu thiếu hoặc BAD dùng dấu riêng, ví dụ `—` hoặc giá trị gạch bỏ kèm nhãn chất lượng.

| Trạng thái | Cách hiển thị |
| --- | --- |
| RUN / STOP | Xanh lá / xám, có chữ hoặc dấu giải nghĩa. Dùng phản hồi chạy thật. |
| TRIP | Đỏ, kèm chữ TRIP hoặc ký hiệu phản hồi. Dùng kênh trip đã xác nhận. |
| WARNING / ALARM | Vàng/cam, ghi mức L, LL, H hoặc HH theo kênh alarm API và ngưỡng catalog. |
| UNKNOWN / BAD | Xám hoặc viền riêng, ghi rõ trạng thái dữ liệu. |

Tách chấm chạy khỏi màu viền alarm. Nếu dùng viền tổng hợp, lấy mức nặng nhất trong các nguồn đã xác nhận theo thứ tự TRIP > HH/LL > H/L > BAD > bình thường. Tooltip ghi tag gây cảnh báo. Tránh đếm lại tiếp điểm mức đã được đại diện bởi alarm analog. Thiết bị chứa thụ động chỉ hiển thị trạng thái có trong model. Giữ màu trung tính cho thân thiết bị ở trạng thái bình thường.

## 7. Triển khai HTML/SVG

- Dùng SVG vector với `viewBox` và cơ chế zoom của Explorer. Tái sử dụng renderer và hình học hiện có, dùng `symbol`/`use` khi phù hợp.
- Tách dữ liệu sheet, hình học, và CSS cho màu/nét/kiểu đường. Duy trì ID nghiệp vụ ổn định. Nếu tạo SVG DOM ID cho marker hoặc symbol, đặt phạm vi theo sheet để tránh đụng ID.
- Xác định port và gắn đúng leader/route. Dùng `data-tag` cho phần tử hiển thị telemetry trong phần triển khai mới, ví dụ `data-tag="CR-101.main_motor.current_a"`. Kế thừa cơ chế binding hiện có, kiểm tra giá trị và đơn vị qua nguồn live Explorer.
- Kiểm tra khi mở offline, khi có dữ liệu live và khi thiếu dữ liệu. Dùng selector/data hiện có trước khi thêm cấu trúc. Tài liệu này áp dụng cho thiết kế, không yêu cầu đổi engine, auto-layout hay API.

## 8. Reference Design chính thức · Z01–L01 P01–P04

Sheet **L01 · P01–P04** trong [Explorer](../UI/Explorer.html) là bản chính thức duy nhất của Z01–L01 và là Reference Design cho các Line tiếp theo. Dùng lại [thư viện symbol](../UI/PidSymbols.js), renderer hiện tại và các quy tắc trong tài liệu này. Áp dụng bố cục liên tục, routing trực giao và kích thước symbol phụ trợ thống nhất theo topology của từng Line. [Symbol Gallery](../UI/SymbolGallery.html) là tài liệu tra cứu hình học, nguồn và giấy phép nằm ngoài luồng vận hành.

```text
feeds.crusher → CR-101 → BC-101 → ST-101 → RC-101 → BN-101 → WF-201
                 P01      P02      P03          P04            L02
```

Một sheet gồm 4 Process và 5 Equipment. Đầu vào `feeds.crusher` và đầu ra `WF-201 · Z01–L02` là connector.

| Process | Thiết bị | Minh họa hiển thị |
| --- | --- | --- |
| P01 | CR-101 | Rotor crusher, motor M, II-1015 lấy `CR-101.main_motor.current_a`. Chỉ thị kW nếu cần dùng `CR-101.main_motor.power_kw` với nhãn EST. |
| P02 | BC-101 | Băng tải và motor. Chỉ thị t/h từ `BC-101.belt_scale.measured_flow_tph` theo đơn vị catalog. `WIT-1022` là alias hiện có. |
| P03 | ST-101 | Một kho, LI-1051 lấy `ST-101.level_sensor.measured_level_fraction`, hiển thị %. Dung tích từ cấu hình plant đang chạy. |
| P04 | RC-101 và BN-101 | Chỉ thị lưu lượng RC-101 dùng `RC-101.reclaim_belt_scale.flow_tph`, kênh giả định có conditioning từ `reclaimer.outlet_tph`. Ghi nguồn outlet solver (DER) và giữ `WIT-1062` như alias cũ nếu cần. LI-1081 lấy `BN-101.level_sensor.measured_level_fraction`. Đầu ra BN-101 sang WF-201. |

## 9. Checklist review

- [ ] Đúng mã Zone/Line/Process, đủ equipment thực tế, đúng thứ tự và kết nối trong plant. Đã kiểm tra plant mặc định và plant biến thể nếu được hỗ trợ.
- [ ] Không có thiết bị/component HOLD, tag hoặc vòng điều khiển tự thêm. Các trạng thái và hiệu lực trip có nguồn xác nhận.
- [ ] Symbol đúng hình đã duyệt, có mức căn cứ. Mã instrument đúng chức năng, ID ổn định, tag/đơn vị đúng catalog.
- [ ] Phân biệt MEAS/EST/DER/INTERNAL, live/snapshot, alarm/BAD và phản hồi/logic tác động.
- [ ] Đường đúng loại, chiều, port và điểm giao. Mũi tên rõ, không đè chữ, không đi xuyên symbol khác.
- [ ] Legend đúng nội dung, phong cách nhất quán. Đã render và kiểm tra trực quan ở kích thước desktop, viewport hẹp và khi zoom.
