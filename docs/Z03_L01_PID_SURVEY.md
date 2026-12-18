# Khảo sát P&ID Z03–L01 · Cement Mill A

**Trạng thái** — Khảo sát và đề xuất hình học để review. Khóa sheet dự kiến là `Z03-L01`.

## Phạm vi và thiết bị

Dây chuyền phối liệu clinker với thạch cao và phụ gia, nghiền theo mạch kín, đưa xi măng bột về ngăn A của silo SL-401. Theo `Specification.md` mục Z03–L01 và topology của cả hai plant, Line có **3 Process và 4 Equipment**. Thông gió thuộc P02.

| Process | Equipment và model | Component, chức năng trong simulator |
| --- | --- | --- |
| P01 · Phối liệu xi măng | **WF-401A** · `belt_weigh_feeder_v1` → `weigh_feeder` | `feeder_drive` truyền động băng; `load_cell` có trạng thái chất lượng. Kẹt băng, lệch hoặc mất tín hiệu cân ảnh hưởng giới hạn cấp liệu. Solver cộng lượng thạch cao/phụ gia theo công thức A. |
| P02 · Nghiền và điều tiết nhiệt | **CM-401A** · `closed_circuit_finish_mill_v1` → `finish_drive` | `drive` và `bearing`. Mill nhận liệu tươi, hạt thô hồi lưu và nhánh khí; tải tính theo tổng liệu qua mill. Mòn ổ trục giảm công suất xử lý; drive unavailable hoàn toàn đưa về trip. Hình thức cơ khí của mill chưa được xác định. |
| P02 · Nghiền và điều tiết nhiệt | **FN-401A** · `monitored_process_fan_v1` → `raw_mill_fan` | `fan_drive`, `impeller`, `damper`, `fan_bearing`. Tình trạng cánh và độ mở damper giới hạn lưu lượng khí. Lỗi drive hoặc quá nhiệt ổ trục có thể trip quạt. Giảm khí giới hạn sản lượng qua tỷ số lưu lượng thực/tham chiếu. |
| P03 · Phân ly và hồi lưu | **SP-401A** · `rotor_separator_v1` → `air_separator` | `separator_drive`. Tách phần mịn vào silo và trả phần thô về mill. Tốc độ rotor và hiệu suất phân ly ảnh hưởng tỷ phần mịn và lượng tuần hoàn; trip rotor làm mất công suất phân ly. |

Áp suất dầu, nhiệt khí ra, chênh áp và một số đại lượng điện của CM-401A là proxy telemetry. Biểu diễn bằng chỉ thị nếu cần; không suy từ tên tag ra skid dầu, đường khí ra hoặc cảm biến vật lý. Phun nước, lọc bụi, gầu nâng, ống khí sang separator và các bin thạch cao/phụ gia độc lập không có topology được xác nhận cho Line này.

## Topology và cân bằng liệu

| Tuyến | Kết nối trong cấu hình |
| --- | --- |
| Liệu chính | `clinker_silo.outlet → WF-401A.inlet → WF-401A.outlet → CM-401A.inlet → CM-401A.outlet → SP-401A.inlet → SP-401A.outlet → SL-401.inlet_a` |
| Hạt thô hồi lưu | `SP-401A.coarse_out → CM-401A.recycle_in` |
| Khí hỗ trợ nghiền | `FN-401A.air_out → CM-401A.air_in` |
| Ranh giới | `clinker_silo` hiển thị **SL-302 · Z02–L01**. Đầu ra tới **SL-401 · ngăn A**; `SL-401.outlet_a → FD-501.inlet` cấp Z04–L01. SL-401 là tài sản dùng chung ngoài phạm vi 4 Equipment của Line. |

Hai plant dùng cùng công thức A: mỗi tấn clinker được bổ sung **0,045 t thạch cao** và **0,020 t phụ gia**, tính theo khối lượng clinker. Solver ghi các phần bổ sung vào cân bằng vật liệu tại WF-401A. Đề xuất chú thích cạnh feeder, không tạo nhánh giả. Tỷ phần mịn danh định 0,58; tổng liệu qua mill bằng sản phẩm mịn chia cho tỷ phần mịn hiệu dụng, hồi lưu bằng tổng liệu trừ sản phẩm. Không có tuyến thermal coupling cho Line này. Nhiệt khí ra là chỉ thị ước tính; port khí bên ngoài duy nhất của mill là `air_in`.

| Tham số plant | Gốc | Clone x1,2 |
| --- | ---: | ---: |
| Công suất cấu hình WF-401A, t/h | 36 | 43,2 |
| Công suất cấu hình CM-401A và SP-401A, t/h mỗi máy | 68 | 81,6 |
| Khí danh định FN-401A / khí tham chiếu CM-401A, m³/s | 55 / 55 | 66 / 66 |
| Tốc độ băng / rotor phân ly / quạt | 0,65 m/s / 880 rpm / 980 rpm | Như plant gốc |

Công suất cấu hình là giới hạn của model. Lưu lượng thực còn phụ thuộc clinker, khí, phân ly, trạng thái thiết bị và chỗ trống trong ngăn silo.

## Chỉ thị đề xuất

| Thiết bị | Tag catalog | Đơn vị · nguồn | Dùng trên sheet |
| --- | --- | --- | --- |
| WF-401A | `WF-401A.feeder_drive.speed_m_s` | m/s · MEAS, tốc độ băng mô phỏng | Ưu tiên SI; `WF-401A.load_cell.signal_quality` làm chỉ báo chất lượng riêng của load cell, không gán BAD này cho SI. |
| CM-401A | `CM-401A.drive.current_a` | A · EST, proxy tải/thành phần fault | II cạnh drive. |
| CM-401A | `CM-401A.bearing.vibration_mm_s` | mm/s · MEAS, số đo rung mô phỏng | VI gần cụm nghiền; vị trí gối đỡ cụ thể chưa xác nhận. |
| CM-401A | `CM-401A.outlet.gas_temperature_c` | °C · EST, mô hình nhiệt | TI, đường dữ liệu; không vẽ tuyến khí ra. |
| SP-401A | `SP-401A.separator_drive.speed_rpm` | rpm · MEAS, tốc độ rotor mô phỏng | SI cạnh drive. |
| SP-401A | `SP-401A.separator.differential_pressure_pa` | Pa · EST, proxy khí/tải/hồi lưu | PDI nếu đủ chỗ. Không gán hai đầu lấy áp vật lý. |
| FN-401A | `FN-401A.airflow_m3_s` | m³/s · DER, từ công suất khí khả dụng và trạng thái quạt | FI trên nhánh khí, theo quy ước FN-201. |
| FN-401A | `FN-401A.damper.opening_fraction` | % · DER, catalog chuyển tỷ phần sang % | ZI tại chỉ thị damper; tránh nhân 100 thêm. |
| SP-401A | `SP-401A.lab.blaine_m2_kg` | m²/kg · EST, proxy chất lượng qua kênh lab | Giữ trong inspector. Nếu sau này đưa lên sheet, ghi rõ kết quả lab và thời điểm mẫu/trả. Profile tự động lấy mẫu mỗi 600 s, trả sau 300 s. |

- Dùng `.run_feedback` / `.trip_feedback` của cả bốn thiết bị cho trạng thái; dùng kênh quality/alarm công bố. Các tag phụ ở inspector gồm công suất điện `CM-401A.drive.power_kw` (kW, DER), nhiệt độ ổ trục quạt `FN-401A.fan_bearing.temperature_c` (°C, MEAS) và dòng rotor `SP-401A.separator_drive.current_a` (A, EST).
- **INTERNAL:** solver có `WF-401A.outlet_tph`, `clinker_tph`, `gypsum_tph`, `additive_tph`, `CM-401A.fresh_inlet_tph`, `SP-401A.outlet_tph` và `SP-401A.recycle_tph` trong bản ghi equipment, tính bằng t/h. Catalog hiện không công bố các ID lưu lượng liệu tương ứng cho Line A. Bản sheet dự kiến vẽ hướng dòng và nhánh hồi liệu, để số live t/h chưa có binding. Nếu cần nhãn số lưu lượng, cần duyệt riêng nguồn dữ liệu trước khi làm sheet.

## Symbol và bố cục đề xuất

- **8 REUSE:** `beltWeighFeeder` (3821 với dấu load cell), `rotorSeparator` (X8081), `processFan` (X8164), `damperIndicator` (X8075 dạng 2), `electricMotor` (C0082), `mechanicalDrive`, `explorerIndicator`, `offPage`.
- **1 ADAPTED, chờ review:** `finishMill`. Giữ thân X8086, hình nghiền tổng quát đã dùng cho RM-201. Nhóm 11 có ký hiệu chuyên biệt cho nghiền con lăn, va đập và rung; cấu hình CM-401A không xác nhận một kiểu cụ thể. Phân biệt CM với RM bằng tên chức năng và sơ đồ ports. Neo local `inlet (-28.348, 0)`, `outlet (28.343, 0)`, `air_in (0, -21.26)`, `recycle_in (10, 21.26)`; `drive (-12, 21.26)` là neo đồ họa, không phải cổng công nghệ. Không cần hình PROJECT-SPECIFIC mới.
- Tham chiếu thiết bị: [BK-2020-04-PID-1, bản vẽ lại CC BY-SA 4.0, trang 4](https://upload.wikimedia.org/wikipedia/commons/f/f4/ISO_10628-2_2012_Symbols.pdf#page=4). Quy ước vòng chỉ thị kế thừa [ANSI/ISA-5.1](https://www.isa.org/standard/isa-5-1) theo hướng dẫn dự án. Gallery ghi tọa độ cho các hình tái sử dụng và phân biệt bản vẽ lại với tài liệu ISO.

```text
                              FN-401A [damper]
                               │ khí
                               ▼
SL-302 ──► WF-401A ───────► CM-401A ───────► SP-401A ──► SL-401 · ngăn A
           Phối liệu           ▲               │        đến Z04–L01
                               └── hạt thô ◄───┘
             P01                  P02                  P03
```

Một hàng vật liệu chính, FN ngay phía trên CM và hồi lưu ngang phía dưới. Cấp liệu WF có một góc ngắn từ connector xuống puly. Căn hai cổng bên của SP với trục liệu qua CM; cổng đáy SP đi về neo hồi liệu phía đáy CM. Dự trữ trái/dưới mill cho motor và chỉ thị, chừa hành lang riêng cho hồi lưu. Ưu tiên viewBox gần 16:9, Fit to View cạnh inspector thu gọn, motor đồng kích thước và đánh dấu hướng tại port. Chốt tọa độ sheet sau khi duyệt ký hiệu và cách trình bày chỉ số t/h.

## File đối chiếu

- [Quy tắc P&ID](PID_DESIGN_GUIDELINES.md), [thư viện SVG](../UI/PidSymbols.js), [Symbol Gallery](../UI/SymbolGallery.html#cement-mill-a), [Explorer và các sheet tham chiếu](../UI/Explorer.html).
- [Plant gốc](../configs/plants/bulk_material_line.json), [plant x1,2](../configs/plants/bulk_material_line_x120.json), [đặc tả kỹ thuật](../Specification.md) mục Z03–L01, 10.4 và phần kiểm định mô hình.
- Equipment model [WF](../configs/model_types/belt_weigh_feeder_v1.json), [CM](../configs/model_types/closed_circuit_finish_mill_v1.json), [SP](../configs/model_types/rotor_separator_v1.json), [FN](../configs/model_types/monitored_process_fan_v1.json).
- [Giải circuit và cân bằng](../src/factory_sim/cement_dispatch.py), [equipment](../src/factory_sim/equipment.py), [feeder, separator, fan](../src/factory_sim/milling_components.py), [finish drive](../src/factory_sim/finishing_components.py), [đọc telemetry](../src/factory_sim/core/telemetry.py) và [catalog](../configs/operating_profiles/equipment_tags.json).
