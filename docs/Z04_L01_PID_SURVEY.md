# Khảo sát P&ID Z04–L01 · Bag Packing

Trạng thái — khảo sát Z04 và đề xuất ký hiệu Z04–L01 để review. Khóa sheet dự kiến `Z04-L01`.

## Tổng thể Z04 · Packing & Dispatch

| Phạm vi | Process và Equipment | Component trong model |
| --- | --- | --- |
| L01 · Bag Packing | P01 Rút xi măng từ silo — **FD-501**. P02 Định lượng và đóng bao — **PK-501**. P03 Chuyển và xếp bao — **BC-501**, **LD-501**. | FD: `feeder_drive`, `load_cell`. PK: `filling_head`. BC: `belt`. LD: `drive`, `bearing`. |
| L02 · Bulk Loading | P01 Cấp xi măng rời — **FD-502**. P02 Kết nối và xuất rời — **SP-502**. P03 Cân và kết thúc đơn — **WS-502**. | FD: `feeder_drive`, `load_cell`. SP: `loading_spout`. WS: `load_cell`, trạng thái nạp và đổi xe theo solver. |
| Tài sản dùng chung Z03/Z04 | **SL-401**, một Equipment chứa hai ngăn, nằm tại ranh giới giữa nghiền và xuất hàng. | `silo_bank` với `level_sensor` và `outlet_gate`; sổ tồn A/B được solver quản lý riêng. |

```text
Z03–L01 SP-401A → SL-401.inlet_a [ngăn A] outlet_a → FD-501 → PK-501 → BC-501 → LD-501 → Xi măng bao
Z03–L02 SP-401B → SL-401.inlet_b [ngăn B] outlet_b → FD-502 → SP-502 → WS-502 → Xi măng rời
```

Các mũi tên giữa thiết bị tuyến xuất tương ứng cặp `outlet → inlet` trong cả hai plant. Sau LD-501 và WS-502 là ranh giới giao hàng do solver ghi vào `boundary_out`; không có thiết bị nhận tiếp trong plant. Z04 chỉ có tuyến vật liệu được cấu hình. Khí nén, hút bụi, cấp vỏ bao, pallet, phương tiện vận chuyển bao và đường hồi bao lỗi không có tuyến riêng trong mô hình hiện tại.

**Tiếp nhận và phân phối.** SL-401 nhận xi măng A/B vào đúng ngăn, mỗi ngăn gốc có dung tích 90 t và ban đầu 25 t; clone lần lượt 108 t và 30 t. Mỗi ngăn cấp cố định cho một Line, không có nối chéo hoặc trộn mác. Dispatch lấy từ tồn đầu bước nên xi măng mới nhập không được xuất ngay trong cùng bước. Ngăn đầy giới hạn lượng nhận từ mill tương ứng. Sự cố `outlet_gate.unavailable` của SL-401 giảm công suất xuất theo cùng một hệ số cho hai nhánh; sự cố mức liệu ảnh hưởng chất lượng công bố của cả hai ngăn. L02 giới hạn khối lượng xe theo mục tiêu 28 t ở plant gốc, 33,6 t ở clone và 120 s đổi xe ở cả hai.

## Chi tiết Z04–L01

| Equipment → model | Công nghệ và phạm vi triển khai | Công suất cấu hình gốc / clone |
| --- | --- | --- |
| **FD-501** → `belt_weigh_feeder_v1` / `weigh_feeder` | Cân băng rút xi măng bột từ ngăn A. Kẹt drive, lệch hoặc mất tín hiệu load cell ảnh hưởng khả năng cấp. Tốc độ băng có tag thực. | 34 / 40,8 t/h |
| **PK-501** → `rotary_bag_packer_v1` / `bag_packer` | Nhận bột và biểu diễn chuyển sang bao 50 kg danh định ở hai plant. Solver xét khả năng của `filling_head`; telemetry tạo xung bao hoàn tất và mẫu khối lượng từ lưu lượng. Không có trạng thái độc lập cho rotor, từng vòi, cân kiểm tra hoặc cơ cấu cấp bao. | 38 / 45,6 t/h |
| **BC-501** → `bag_conveyor_v1` / `bag_conveyor` | Chuyển bao đến trạm xếp. `belt` có tốc độ thực mô phỏng và fault `slip` làm giảm tốc/công suất; tốc độ pulley là proxy dùng để so sánh trượt. Bộ đếm cuối băng dùng độ trễ 20 s trên xung bao của packer. | 40 / 48 t/h |
| **LD-501** → `truck_bag_loader_v1` / `finish_drive` | Trạm bàn giao bao, có `drive` và `bearing`. Bộ đếm xuất suy từ lưu lượng giao. Khả năng xếp là giới hạn lưu lượng; model chưa xác nhận kiểu băng xếp, palletizer hoặc cơ cấu hiện diện xe của tuyến bao. | 38 / 45,6 t/h |

Công suất hữu dụng của nhánh bao lấy mức thấp nhất của các thiết bị, hiệu chỉnh theo khóa xả silo và lượng tồn. Solver truyền cùng lưu lượng khối lượng qua chuỗi xuất bao, không duy trì tồn bao vật lý giữa các máy. Bộ đếm cuối băng và bộ đếm giao hàng có nguồn khác nhau nên có thể lệch trong thời gian trễ. Mẫu khối lượng bao gần nhất là phép đo mô phỏng theo từng bao; alarm L/H 49,5/50,5 kg xét trung bình 10 bao khi chạy ổn định, không có tuyến loại riêng.

## Chỉ thị đề xuất

| Vị trí | Tag catalog | Đơn vị · loại | Dùng trên sheet |
| --- | --- | --- | --- |
| Đầu vào SL-401 ngăn A | `SL-401.cell_A.measured_level_fraction` | % · MEAS | LI tại connector, chỉ thị mức mô phỏng. API đã đổi sang %. Quality từ `SL-401.level_sensor.signal_quality`. |
| FD-501 | `FD-501.outlet_tph` | t/h · MEAS | FI tại neo load cell. Quality từ `FD-501.load_cell.signal_quality`. |
| PK-501 | `PK-501.checkweigher.bag_weight_kg` | kg · MEAS | WI trong Explorer, giá trị bao gần nhất. Tên tag không xác nhận có một cân riêng trong topology. |
| PK-501 | `PK-501.bags_per_min` | bao/phút · DER | Chỉ thị nhịp hoàn tất từ cửa sổ đếm tối đa 60 s. |
| BC-501 | `BC-501.belt.speed_m_s` | m/s · MEAS | SI tốc độ băng. |
| LD-501 | `LD-501.discharge.loaded_bags_count` | bao · DER | Bộ đếm giao tích lũy tại đầu ra, từ lưu lượng và khối lượng bao danh định. |

Bốn thiết bị có kênh `.run_feedback` và `.trip_feedback`. Đưa các phần chi tiết vào inspector, gồm `FD-501.feeder_drive.speed_m_s` (m/s, MEAS), `FD-501.feeder_drive.current_a` (A, EST), `PK-501.rotor.speed_rpm` (rpm, EST theo trạng thái), `BC-501.drive_pulley.speed_m_s` (m/s, EST), `BC-501.discharge.bags_count` (bao, DER) và `LD-501.drive.current_a` (A, MEAS mô phỏng). Dùng alarm công bố cho trượt băng và cân bao; không chuyển alarm thành trip tùy ý. **INTERNAL** — tồn chính xác từng mác, lưu lượng nền trong solver, lượng đã giao từng bước và phần dư quy đổi sang xung bao. Chỉ dùng các kênh công bố trong sheet.

## Ký hiệu và bố cục sơ bộ

| Ký hiệu | Mức căn cứ và mapping |
| --- | --- |
| `beltWeighFeeder` · FD-501 | **REUSE**, hình 3821 đã duyệt có dấu load cell. |
| `rotaryBagPacker` · PK-501 | **ADAPTED**, hình X8146 nhóm 18. Cổng bột `(0,-24.803)`, cổng bao `(0,24.802)`. Hai dấu bao trong hình là quy ước, không xác định số vòi. |
| `beltConveyor` · BC-501 | **REUSE**, hình 3821 đã duyệt. |
| `bagLoadingStation` · LD-501 | **PROJECT-SPECIFIC**, khối trạm có bao và mũi tên bàn giao. Cổng vào `(-34,0)`, ra `(34,0)`, neo drive `(0,22)`. Ký hiệu 3871 trong Gallery dùng để đối chiếu xe công nghiệp; bản đề xuất biểu diễn trạm. |
| `electricMotor`, `mechanicalDrive`, `explorerIndicator`, `offPage` | **REUSE**, motor cho FD/LD, đường trục và chỉ thị theo quy ước đã duyệt, connector cho SL-401 và đầu ra nhà máy. |

Dùng một sheet ngang gần 16:9. Đặt connector SL-401 bên trái, FD-501 và PK-501 ở nửa trên, đầu ra dưới PK-501 hạ một nhịp tới BC-501; BC-501 và LD-501 cùng cao độ đến connector **Xi măng bao**. Ba nhãn Process đặt trên các cụm tương ứng. Giữ cùng tỷ lệ hiển thị tham chiếu của Z03, đặt FI gần load cell, WI và nhịp bao cạnh PK, SI trên băng và bộ đếm giao gần LD. Phân biệt đoạn bột và đoạn bao bằng chú thích tuyến. Dùng nét tín hiệu hoặc dữ liệu suy ra theo nguồn, giữ đường liệu trực giao và kiểm tra mũi tên chạm đúng neo sau khi scale. Đề nghị duyệt X8146 cho PK-501 và khối trạm dự án cho LD-501 trước khi chốt tọa độ sheet.

## Nguồn đối chiếu

- [Quy tắc P&ID](PID_DESIGN_GUIDELINES.md), [Symbol Library](../UI/PidSymbols.js), [Symbol Gallery](../UI/SymbolGallery.html#bag-packing), [Explorer và các sheet tham chiếu](../UI/Explorer.html), [Specification](../Specification.md) mục Z04, 10.6–10.7 và telemetry Z04.
- [Plant gốc](../configs/plants/bulk_material_line.json), [clone](../configs/plants/bulk_material_line_x120.json), [catalog](../configs/operating_profiles/equipment_tags.json), [dispatch](../src/factory_sim/cement_dispatch.py), [component feeder](../src/factory_sim/milling_components.py), [component xuất hàng](../src/factory_sim/finishing_components.py) và [telemetry](../src/factory_sim/core/telemetry.py).
- Model [SL-401](../configs/model_types/compartment_silo_v1.json), [FD](../configs/model_types/belt_weigh_feeder_v1.json), [PK](../configs/model_types/rotary_bag_packer_v1.json), [BC](../configs/model_types/bag_conveyor_v1.json), [LD](../configs/model_types/truck_bag_loader_v1.json), [SP-502](../configs/model_types/bulk_loading_spout_v1.json), [WS-502](../configs/model_types/truck_scale_v1.json).
- [BK-2020-04-PID-1, bản vẽ lại tham chiếu ISO 10628-2, trang 5](https://upload.wikimedia.org/wikipedia/commons/f/f4/ISO_10628-2_2012_Symbols.pdf#page=5), CC BY-SA 4.0. Quy ước chỉ thị kế thừa [ANSI/ISA-5.1](https://www.isa.org/standard/isa-5-1). [BEUMER, công nghệ đóng bao quay](https://www.beumergroup.com/reference/cement/ohorongo-cement/) và [xếp bao từ băng lên xe](https://www.beumergroup.com/press/fully-automatic-loading-of-bags-on-trucks/) làm căn cứ phân biệt hai chức năng công nghệ.
