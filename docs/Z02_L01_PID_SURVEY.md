# Khảo sát P&ID Z02–L01 · Kiln Line

**Trạng thái** · Khảo sát và hình học đề xuất, chờ review. Định danh sheet `Z02-L01` ghép từ Zone `Z02` và Line `L01`. Z02 · Clinker Production có một Line. `Z01-L01` và `Z01-L02` là hai Reference Design về renderer, telemetry, ký hiệu, routing và tương tác.

## 1. Phạm vi và mô hình

Kiln Line nhận bột liệu từ Z01–L02, lưu và định lượng cấp lò, tiền gia nhiệt, tiền nung, tạo clinker, làm nguội rồi trữ clinker cấp cho hai dây chuyền nghiền xi măng. Sáu Process và tám Equipment dưới đây theo Specification và ánh xạ vận hành Z02. Hai plant có cùng các kết nối trong phạm vi này. Dung tích cấu hình SL-301 là 55/66 t và SL-302 là 450/540 t cho demo 01/02. Khi vẽ sheet, đọc dung tích theo plant đang chạy.

| Process | Equipment, ID plant và model | Component và nguyên lý |
| --- | --- | --- |
| P01 · Lưu trữ và cấp bột liệu | **SL-301**, `product_silo`, `feed_bin_v1` | `outlet_chute`, `level_sensor`. Cân bằng tồn kho, giới hạn nhận liệu theo dung tích và giới hạn xả theo năng lực hoặc mức tắc máng. Mất tín hiệu mức làm quality BAD. |
| P01 · Lưu trữ và cấp bột liệu | **KF-301**, `downstream_feeder`, `belt_weigh_feeder_v1` | `feeder_drive`, `load_cell`. Cấp liệu theo năng lực băng. Kẹt drive, bias và mất tín hiệu cân tác động tới năng lực cấp; mất tín hiệu hoặc kẹt hoàn toàn có trip theo model. |
| P02 · Tiền gia nhiệt | **PH-301**, `preheater`, `cyclone_preheater_v1` | `cyclone`, `preheater_outlet`, `preheater_exhaust_heat`. Model tổng hợp sấy phần ẩm còn lại và tính giới hạn công suất theo draft và tắc cyclone. Nhiệt từ lò ảnh hưởng nhiệt độ ra và nhiệt có thể thu hồi. |
| P02 · Tiền gia nhiệt | **CF-301**, `kiln_id_fan`, `induced_draft_fan_v1` | `fan_drive`, `impeller`, `damper`, `fan_bearing`, `draft_sensor`. Quạt hút từ PH-301; damper và suy giảm cánh giới hạn lưu lượng; draft được tính theo tỷ lệ lưu lượng bình phương, có hiệu chỉnh ghép nhiệt. |
| P03 · Tiền nung | **PC-301**, `precalciner`, `precalciner_v1` | `calciner_burner`, `calciner_outlet`. Model trừ phần khối lượng khô do CO₂ thoát ra, tính suất nhiên liệu theo cấp liệu và giảm công suất khi thiếu nhiên liệu. |
| P04 · Nung tạo clinker | **KL-301**, `rotary_kiln`, `rotary_kiln_v1` | `kiln_drive`, `main_burner`, `burning_zone`. Model quay, trừ tiếp phần CO₂, tính nhiên liệu theo tải có bù nhiệt thu hồi. Ghép nhiệt tính nhiệt vùng nung, thời gian lưu và free lime; trip model khi mất drive hoặc mất nhiên liệu hoàn toàn. |
| P05 · Làm nguội và thu hồi nhiệt | **CL-301**, `clinker_cooler`, `grate_cooler_v1` | `cooler_fan`, `grate_drive`, `cooler_outlet`, `cooler_heat_recovery`. Khí làm mát và chuyển động ghi quyết định năng lực. Nhiệt thu hồi tính từ lưu lượng clinker, nhiệt dung, chênh nhiệt và hiệu suất. |
| P06 · Lưu trữ clinker | **SL-302**, `clinker_silo`, `feed_bin_v1` | `outlet_chute`, `level_sensor`. Trữ, chia clinker cho hai Line nghiền và ghép chất lượng kho theo khối lượng khô. |

[Specification](../Specification.md#z02--l01-kiln-line) · [Equipment register](technical_report/chapters/equipment_register.md#z02-l01) · [Model types](../configs/model_types/) · [Component model silo](../src/factory_sim/bulk_components.py) · [Component model cân](../src/factory_sim/milling_components.py) · [Component model lò](../src/factory_sim/kiln_components.py)

## 2. Topology và giới hạn đường vẽ

| Loại | Kết nối cấu hình | Ý nghĩa trên sheet |
| --- | --- | --- |
| Vật liệu vào | `separator.outlet → product_silo.inlet` | Connector **Từ SP-201 · Z01–L02** vào SL-301. |
| Bột liệu | `product_silo.outlet → downstream_feeder.inlet`; `downstream_feeder.outlet → preheater.inlet` | SL-301 → KF-301 → PH-301. |
| Liệu gia nhiệt / tiền nung | `preheater.outlet → precalciner.inlet`; `precalciner.outlet → rotary_kiln.inlet` | PH-301 → PC-301 → KL-301. |
| Clinker | `rotary_kiln.outlet → clinker_cooler.inlet`; `clinker_cooler.outlet → clinker_silo.inlet` | KL-301 → CL-301 → SL-302. |
| Vật liệu ra | `clinker_silo.outlet → WF-401A.inlet`; `clinker_silo.outlet → WF-401B.inlet` | Một điểm chia có nối, hai connector **WF-401A · Z03–L01** và **WF-401B · Z03–L02**. |
| Khí công nghệ | `preheater.gas_out → kiln_id_fan.air_in` | PH-301 → CF-301. Model CF-301 có `air_out`, cấu hình chưa có đích kết nối. |
| Truyền nhiệt trong Line | `clinker_cooler.heat_out → rotary_kiln.heat_in`; `rotary_kiln.exhaust_heat_out → preheater.kiln_heat_in` | Hai tuyến nét đứt dài, CL-301 → KL-301 và KL-301 → PH-301. Cả hai truyền năng lượng theo model. |
| Truyền nhiệt liên Zone | `preheater.exhaust_heat_out → drying_mill.heat_in` | Connector **Nhiệt sấy → RM-201 · Z01–L02**. Đối chiếu với đầu nhận từ PH-301 trên sheet L02 đã audit. |

**Nhiên liệu.** PC-301 và KL-301 có burner, lưu lượng tính toán và kịch bản mất nhiên liệu. Plant chưa khai báo port nhiên liệu, loại nhiên liệu, nguồn cấp hoặc mạng ống. Thể hiện chức năng bằng chỉ thị tại burner; không dựng tuyến nhiên liệu giả.

**Khí, nhiệt và hồi lưu.** CL-301 có lưu lượng quạt làm mát nội bộ. Các tag khí ba PC-301 là ước tính thụ động. Phân bổ ảnh hưởng nhiệt thứ cấp/tam cấp và bypass sấy thuộc thermal coupling; cấu hình không có đường ống khí ba CL-301 → PC-301, ống bypass, ống khói tại CF-301 hay vòng hồi liệu rắn trong Z02–L01. CO₂ và nước thoát là các hạng tử cân bằng của model, chưa có nhánh công nghệ để vẽ. Phân biệt nét công nghệ, nét nhiệt và dữ liệu suy ra theo Guidelines.

[Plant demo 01](../configs/plants/bulk_material_line.json) · [Plant demo 02](../configs/plants/bulk_material_line_x120.json) · [Topology theo Zone](technical_report/diagrams/02_zone_topology.md) · [Solver](../src/factory_sim/core/engine.py) · [Ghép nhiệt](../src/factory_sim/thermal_coupling.py)

## 3. Telemetry đề xuất

**MEAS** · Kênh đo mô phỏng có căn cứ, kể cả khi giá trị thật mô phỏng được solver tạo. **EST** · Ước tính dựa vào mô hình thụ động, hệ số hoặc nguồn ghép. **DER** · Tính từ trạng thái, cân bằng hoặc dữ liệu khác. **INTERNAL** · Trạng thái solver, chỉ hiển thị khi đã có nguồn UI được xác nhận. Tên kênh trong bảng có tiền tố Equipment ID của hàng tương ứng. Catalog là nguồn đơn vị và alarm; các vòng dưới đây mới là gợi ý chức năng, chưa cấp số loop.

| Equipment | Ưu tiên trên sheet | Chi tiết để trong inspector |
| --- | --- | --- |
| SL-301 | `level_sensor.measured_level_fraction` (%, MEAS, LI); dung tích cấu hình (t). | `level_sensor.signal_quality`; `level_high_switch` / `level_low_switch` (DER, tiếp điểm suy từ mức). Tồn kho và độ ẩm là dữ liệu solver, không suy giá trị live từ mức. |
| KF-301 | `outlet_tph` (t/h, MEAS của cân mô phỏng, FI); `feeder_drive.speed_m_s` (m/s, MEAS, SI). | `feeder_drive.current_a` (A, EST); `load_cell.signal_quality` gắn vào FI. |
| PH-301 | `cyclone.differential_pressure_pa` (Pa, MEAS kênh ΔP tổng hợp mô phỏng, PDI); `preheater_outlet.temperature_c` (°C, EST, TI). | Bảng inspector bốn hàng `cyclone_1` đến `cyclone_4`, mỗi hàng gồm `gas_temperature_c` và `gauge_pressure_pa` (°C/Pa, EST từ kênh ghép và hàm thụ động). Giữ cả tám kênh trong inspector để sheet dễ đọc. |
| CF-301 | `draft_gauge_pa` (Pa gauge, MEAS của `draft_sensor`, PI; catalog đổi dấu từ suction); `airflow_m3_s` (m³/s, DER từ model quạt, FI). | `damper.opening_fraction` (%, DER, đã đổi %); `fan_bearing.temperature_c` (°C, MEAS); `fan_drive.speed_rpm` (rpm, MEAS); dòng/công suất (A/kW, EST); hai tiếp điểm độ mở (DER). |
| PC-301 | `calciner_outlet.temperature_c` (°C, EST, TI); `calciner_burner.fuel_flow_tph` (t/h, DER theo suất nhiên liệu và lượng cấp, FI Explorer). | Áp suất gauge, chênh áp (Pa) và `tertiary_air.flow_m3_s` / `tertiary_air.temperature_c` (m³/s, °C), đều EST. |
| KL-301 | `kiln_drive.speed_rpm` (rpm, MEAS, SI); `kiln_drive.current_a` (A, EST, II); `main_burner.fuel_flow_tph` (t/h, DER, FI Explorer). | `kiln_drive.power_kw` (kW, EST); `kiln_inlet.gas_temperature_c` (°C, EST). Nhiệt vùng nung và thời gian lưu là INTERNAL; nhiệt đầu vào không đại diện cho nhiệt vùng nung. |
| CL-301 | `cooler_outlet.temperature_c` (°C, EST, TI); `cooler_fan.airflow_m3_s` (m³/s, DER theo model, FI). | `grate_drive.speed_m_s` (m/s, MEAS); `grate.undergrate_pressure_pa` (Pa, EST); `lab.free_lime_pct` (%, kết quả lab mô phỏng từ trạng thái DER, mẫu có chu kỳ và trễ), kèm thời điểm mẫu. Công suất nhiệt thu hồi là INTERNAL nếu chưa có binding live phù hợp. |
| SL-302 | `level_sensor.measured_level_fraction` (%, MEAS, LI); dung tích cấu hình (t). | Quality mức và hai tiếp điểm DER. Chất lượng tồn kho và chất lượng tại cửa xả là hai trường INTERNAL khác nhau. |

Các kênh `run_feedback` / `trip_feedback` cho equipment chủ động là DER từ trạng thái solver. Silo thụ động hiển thị mức và trạng thái riêng theo model. Dùng alarm và BAD do API công bố. Hiện trường chỉ dùng vòng đo khi model xác nhận điểm đo, ví dụ mức silo hoặc draft sensor. Các kênh nhiên liệu tính toán, nhiệt độ thụ động và khí model dùng chỉ thị Explorer. Không dựng PLC/DCS, bộ điều khiển, van hoặc liên động từ suy đoán.

[Catalog](../configs/operating_profiles/equipment_tags.json) · [Model ghép nhiệt và lab](../src/factory_sim/thermal_coupling.py) · [ANSI/ISA-5.1-2024](https://www.isa.org/standard/isa-5-1) · [Ví dụ hình 7-9 và 7-11 từ tài liệu ISA](https://www.isa.org/getmedia/e122051e-8c8c-48be-97ef-5d344c585771/Chapter7_ControlLoop-1.pdf#page=17)

### PH-301 · Bốn tầng hiển thị, một cụm trong solver

Specification Pha A mô tả bốn tầng nhiệt/áp suất với số tầng và hệ số giả định. Catalog đánh số từ dưới lên: nhiệt độ danh định của nhóm 1 đến 4 lần lượt là 800/670/510/340 °C và áp suất gauge −1050/−2100/−3150/−4200 Pa. Khi bật ghép nhiệt, nhóm 4 lấy trực tiếp `top_exhaust_internal_c` với scale 1 và offset 0; nhóm 1–3 lấy cùng trạng thái qua hệ số riêng. Các kênh áp suất theo tầng suy từ lưu lượng CF-301 bình phương và `gas_pressure_factor`.

Thiết bị `cyclone_preheater_v1` có một `CyclonePreheater` với fault tắc cyclone, một ΔP tổng hợp, giới hạn draft và khử ẩm tổng. Thermal coupling có một trạng thái nhiệt khí tầng trên. Cấu hình và solver chưa cho biết số cyclone vật lý, số cyclone song song trong mỗi tầng hay cân bằng khí–rắn riêng qua từng tầng.

Composite dùng bốn symbol X2618 đồng cỡ, xếp so le từ **C4 ở đỉnh xuống C1 ở đáy**, theo catalog simulator. Hình UNIDO đánh số theo chiều khác và có ví dụ tầng dùng cyclone song song. Số hình trên sheet biểu diễn tầng, không khẳng định số cyclone vật lý. Các nhánh minh họa theo sơ đồ suspension preheater: chutes màu cam đưa liệu đã tách xuống riser của tầng thấp hơn, khí màu xanh xám đi lên từ cyclone phía dưới, và đoạn sáng ngang đưa hỗn hợp vào cyclone kế tiếp. Các dấu nút bên trong chỉ mô tả điểm nhập dòng của hình công nghệ, không phải kết nối solver. Đầu dưới của riser C1 nằm trong khung, không tạo thêm port khí vào. Hai dấu nhiệt trên cạnh phải tách khỏi các đường khí và liệu nội bộ.

| Tầng, từ đỉnh xuống | Nhóm EST | Neo chỉ thị local (x, y) |
| --- | --- | --- |
| C4 | `PH-301.cyclone_4` | (118, −111) |
| C3 | `PH-301.cyclone_3` | (118, −33) |
| C2 | `PH-301.cyclone_2` | (118, 45) |
| C1 | `PH-301.cyclone_1` | (118, 123) |

Mỗi nhóm có `.gas_temperature_c` (°C) và `.gauge_pressure_pa` (Pa). Neo nằm bên phải và dành cho chỉ thị hoặc bảng EST theo tầng khi tích hợp, không phải pressure tap. Ưu tiên bảng bốn hàng trong inspector, để hai giá trị tổng hợp trên bản vẽ chính.

[Specification, § Z02 Pha A/B](../Specification.md#z02--pha-a-tín-hiệu-thụ-động) · [Model PH-301](../configs/model_types/cyclone_preheater_v1.json) · [Component model](../src/factory_sim/kiln_components.py) · [UNIDO, hình 2.2.5](https://downloads.unido.org/ot/48/40/4840769/15001-20000_18339.pdf#page=55)

## 4. Symbols trình review

| Mapping | Mức căn cứ | Lý do |
| --- | --- | --- |
| SL-301 và SL-302 → `bulkSilo` | ADAPTED · X2062 | Thân silo kín đáy côn giúp phân biệt silo trong Z02 với phễu BN-101. Hai silo cùng chức năng chứa nên dùng chung hình. |
| KF-301 → `beltWeighFeeder` | ADAPTED · 3821, tái sử dụng | Cùng model với WF-201, giữ dấu load cell và đoạn cân. |
| PH-301 → `cyclonePreheater` | ADAPTED · X2618 / UNIDO hình 2.2.5 · chờ review | Bốn cyclone so le và ba kiểu đường minh họa trong một khung nét đứt. Chỉ năm port ở biên khung tham gia topology plant. |
| PC-301 → `precalciner` | ADAPTED · X8106 | Thân buồng đốt và dấu đốt cho chức năng tiền nung. |
| KL-301 → `rotaryKiln` | PROJECT-SPECIFIC · UNIDO hình 3 / dấu đốt X8106 · đã duyệt | Thân dài theo sơ đồ clinker, tỷ lệ minh họa 204 × 38 đơn vị. Một dải drive và dấu đốt đầu clinker. Model không khóa kiểu bộ truyền, gối đỡ hoặc tỷ lệ thân thực tế. |
| CL-301 → `grateCooler` | PROJECT-SPECIFIC · đối chiếu X8060 | Không có mẫu cooler ghi tương đương trong tập tham chiếu. Dùng đường ghi và mũi tên khí bên trong để tách khỏi hình thiết bị sấy và băng tải. |
| CF-301 → `kilnDraftFan` | ADAPTED · X8164 | Giữ chính fragment quạt FN-201 và bổ sung khai báo tọa độ `air_in` theo model quạt hút. `air_out` chưa nối trong plant. |

Nguồn hình đối chiếu là bản vẽ lại BK-2020-04-PID-1 của Steven Baltakatei Sandoval, CC BY-SA 4.0. Đã kiểm tra hình học trực tiếp và trích nét cho các mã trong bảng. Hình UNIDO dùng để đối chiếu vai trò thiết bị clinker, không dùng để chép các đường kết nối ngoài mô hình. Tọa độ port của từng đề xuất có trong Gallery và lấy từ cùng dữ liệu `PidSymbols.js`. Các neo level, burner readout, drive và damper là neo chức năng. Tái sử dụng motor, mechanical drive, field instrument, Explorer indicator, damper indicator và off-page connector từ Z01.

[Symbol Gallery Z02–L01](../UI/SymbolGallery.html#kiln-line) · [PidSymbols.js](../UI/PidSymbols.js) · [Bản vẽ lại ISO 10628-2:2012](https://upload.wikimedia.org/wikipedia/commons/f/f4/ISO_10628-2_2012_Symbols.pdf) · [UNIDO, hình 3](https://downloads.unido.org/ot/48/40/4840134/10001-15000_14861.pdf#page=21) · [UNIDO, hình 2.2.5](https://downloads.unido.org/ot/48/40/4840769/15001-20000_18339.pdf#page=55) · [FLSmidth, các kiểu truyền động lò](https://www.flsmidth-cement.com/files/241b1ee252d0a044acc00382a6872ed6144dfe7c.pdf/Rotary-Kilns-for-Cement-Plants-Brochure.pdf#page=3)

## 5. Bố cục một sheet

```text
                                       CF-301
                                         ▲ khí
Từ SP-201 ─▶ SL-301 ─▶ KF-301 ───────▶ PH-301 ┄┄┄▶ Nhiệt sấy đến RM-201
               P01                      P02
                                         │ liệu
                                         ▼
                                       PC-301       Nhiệt lò về PH-301
                                        P03                     ▲
                                         └──────▶ KL-301 ──────┼──▶ CL-301 ──▶ SL-302 ─┬─▶ WF-401A
                                                    P04               P05        P06    └─▶ WF-401B
                                                     ▲                ┊
                                                     └┄┄ Nhiệt hồi ┄┄┘
```

1. Xếp SL-301 và KF-301 ở dải trên. Cụm PH-301 nằm dưới dải cấp liệu, dùng bốn symbol X2618 riêng với hai nét biên để nhận diện cụm. Port liệu vào ở đầu phải nóc, port khí ra ở đầu trái nóc. Đặt CF-301 bên trái và bảng số đo C4–C1 bên phải. Căn cửa ra đáy PH-301 với đầu vào PC-301.
2. Dùng trục dưới cho KL-301, CL-301 và SL-302. Dành tối thiểu 204 đơn vị ngang cho thân KL-301 ở scale 1, cộng khoảng trống đầu nối. Motor dưới dải drive; chỉ thị burner lệch phải và dưới đầu clinker. Dự trữ khoảng trống bên phải silo cho hai connector. Xác định điểm chia bằng chấm nút.
3. Dùng hai làn truyền nhiệt tách nhau. Làn cao bên phải PH-301 nhận connector nhiệt sấy sang RM-201. Làn thấp hơn nhận nhiệt từ neo gần đầu liệu KL-301 lên cạnh phải dưới của PH-301. Đặt CL-301 → KL-301 ngay trên vùng đầu clinker; hai neo đều ở phía trên thân để tránh vòng qua motor. Sơ đồ chữ chỉ mô tả vùng, không cố định tọa độ tuyến.
4. Ưu tiên hai chỉ thị mỗi cụm và đưa nhóm dữ liệu cyclone theo tầng vào inspector. Đặt chỉ thị áp suất/draft cạnh đúng equipment; giữ motor và vòng đo đồng kích thước với Reference Design. Port sau transform phải nằm trên viền symbol, đoạn cuối đi vào từ phía ngoài và kiểm tra marker ở cả trạng thái alarm.
5. KL-301 đã duyệt. Hoàn tất review composite PH-301 trước khi dựng sheet. Khi tích hợp, dùng khóa `Z02-L01` trong registry và giữ hai dropdown Zone/Line độc lập. Một mục Line duy nhất cho Z02.

[PID_DESIGN_GUIDELINES.md](PID_DESIGN_GUIDELINES.md) · [Renderer và hai Reference Design trong Explorer](../UI/Explorer.html)
