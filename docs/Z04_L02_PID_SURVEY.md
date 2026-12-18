# Khảo sát P&ID Z04–L02 · Bulk Loading

**Trạng thái** — Đã duyệt symbol và triển khai P&ID `Z04-L02` vào Explorer (vận hành song song trên hai bản plant gốc port 8000 và clone x1,2 port 8001).

## Phạm vi và Process

Dây chuyền xuất xi măng rời từ ngăn B của silo dùng chung `SL-401` qua cân băng cấp liệu `FD-502` và vòi xuất `SP-502` vào xe bồn đặt trên cầu cân `WS-502`. Đối chiếu `Specification.md` mục Z04–L02, `cement_dispatch.py` và cấu hình hai plant xác nhận Line có **3 Process, 3 Equipment** (`FD-502`, `SP-502`, `WS-502`) và **1 tài sản dùng chung đầu vào** (`SL-401`, ngăn B).

| Process | Equipment · model | Component trong model | Công suất gốc / clone x1,2 |
| --- | --- | --- | --- |
| P01 · Cấp xi măng rời | **FD-502** · `belt_weigh_feeder_v1` → `weigh_feeder` | `feeder_drive` (`jam` → trip `feeder_drive_jam`), `load_cell` (`signal_loss` → trip `feeder_scale_unavailable`, `positive_bias`). | 33 / 39,6 t/h · băng 0,4 m/s |
| P02 · Kết nối và xuất rời | **SP-502** · `bulk_loading_spout_v1` → `bulk_spout` | `loading_spout` (`unavailable` → trip `loading_spout_unavailable`, `condition`: `READY`/`RUNNING`/`UNAVAILABLE`). | 37 / 44,4 t/h |
| P03 · Cân và kết thúc đơn | **WS-502** · `truck_scale_v1` → `truck_scale` | `load_cell` (`unavailable` → trip `load_cell_unavailable`, `positive_bias`). Quản lý khối lượng xe đặt và chu kỳ đổi xe. | 37 / 44,4 t/h · đích 28 / 33,6 t · đổi xe 120 s |
| Tài sản dùng chung Z03/Z04 | **SL-401** (ngăn B) · `compartment_silo_v1` → `silo_bank` | `level_sensor` (`signal_loss`), `outlet_gate` (`unavailable` giảm lưu lượng xuất cả hai nhánh). | Ngăn B: 90 t (đầu 25 t) / 108 t (đầu 30 t) |

## Topology, nguyên lý cấp xuất và vai trò của WS-502

```text
Z03–L02 SP-401B → SL-401.inlet_b [ngăn B] outlet_b → FD-502 → SP-502 → WS-502 → Xi măng rời (ranh giới xuất)
```

1. **Tuyến cấu hình và ranh giới.** Cả hai plant nối `SL-401.outlet_b → FD-502.inlet`, `FD-502.outlet → SP-502.inlet` và `SP-502.outlet → WS-502.inlet` bằng các cạnh `kind: "material"`. Sau `WS-502` không có thiết bị nhận tiếp trong plant; solver ghi phần đã nạp vào `boundary_out` (ranh giới xuất xi măng rời). Các tuyến phụ trợ trong công nghệ thực tế như hút bụi vòi xuất, khí nén sục liệu/đóng van, cảm biến vị trí vòi, barie/cảm biến xe vào vị trí và đường hồi bụi không có trong mô hình hiện tại.
2. **Nguyên lý cấp và xuất rời.** `SL-401` ngăn B nhận xi măng loại B từ `SP-401B` (`Z03-L02`), không trộn với ngăn A. Dispatch lấy từ tồn đầu bước của ngăn B nên xi măng mới nhập từ mill chưa xuất ngay trong cùng bước. Lưu lượng khả dụng của tuyến là `min(FD-502, SP-502, WS-502)` nhân hệ số mở cửa xả `SL-401`, bị chặn bởi tồn đầu bước ngăn B và bởi phần tải còn thiếu của xe hiện tại.
3. **Phân biệt vai trò WS-502 giữa công nghệ thực tế và mô phỏng.**
   - *Công nghệ thực tế:* `WS-502` là **hệ thống cầu cân xe bồn (truck scale / weighbridge)** đặt cố định tại làn nạp bên dưới họng xuất `SP-502`, **không phải thiết bị vận chuyển xi măng**. Xe bồn đậu trên bàn cân nhận xi măng trực tiếp từ vòi `SP-502`; `WS-502` cân khối lượng hàng trên xe để cắt nạp khi đạt tải đặt và xác nhận hoàn tất đơn trước khi xe rời bàn cân.
   - *Phạm vi mô phỏng (`cement_dispatch.py`):* Do chuỗi vật liệu của solver là đồ thị tuần tự, `WS-502` được cấu hình làm nút **kết thúc bắt buộc** của tuyến nạp (`"A truck scale must terminate its loading route"`). Trong mỗi bước tính, `WS-502` không truyền liệu sang máy sau mà thực hiện ba chức năng: (a) giới hạn lưu lượng theo `capacity_tph` và dung sai còn lại của xe `max(0, truck_target_t - weight)`, (b) tích lũy `truck_net_t` đến `truck_target_t` (28 t ở plant gốc / 33,6 t ở clone), và (c) kích hoạt chu kỳ đổi xe `exchange_s = 120 s` (`waiting_reason = "truck_exchange"`, cắt `shipped = 0` trong 120 s rồi reset `truck_net_t = 0` cho xe kế tiếp).
4. **Liên động sự cố và khóa tuyến.** Khi xảy ra `WS-502.load_cell.unavailable`, `WS-502` giảm `capacity_tph` về `0`, đặt `trip_feedback = true` và `load_cell.signal_quality = BAD`, khiến toàn bộ `FD-502`, `SP-502`, `WS-502` ngừng nạp (`shipped = 0`). Explorer hiển thị `"Mất tín hiệu cân xe"` trên `WS-502` và `"Khóa nạp xi măng rời do mất tín hiệu cân"` trên cả ba thiết bị. Khác với `Specification.md` mục 3.1 (mô tả vòi hạ/hút bụi/gross-tare ở mức khái niệm), model đang chạy không tách `gross`/`tare` và không có `run_feedback` riêng cho `WS-502`.

## Phân loại Telemetry và đề xuất Instrumentation

Đối chiếu `configs/operating_profiles/equipment_tags.json` và `tests/test_scada_contract.py` xác nhận catalog công bố đúng tập tag sau cho `SL-401` (ngăn B), `FD-502`, `SP-502` và `WS-502`:

| Vị trí / Thiết bị | Tag catalog | Đơn vị · loại | Vai trò đề xuất |
| --- | --- | --- | --- |
| Đầu vào SL-401 ngăn B | `SL-401.cell_B.measured_level_fraction` | % · **MEAS** | **Chỉ thị `LI-5061`** tại connector `SL-401 \| Ngăn B`. API đã đổi sang `%`. Quality từ `SL-401.level_sensor.signal_quality`; alarm L 15% / LL 8% / H 85% / HH 95%. |
| FD-502 · load cell | `FD-502.outlet_tph` | t/h · **MEAS** | **Chỉ thị `FI-5071`** tại neo `loadCell` của `FD-502`. Quality từ `FD-502.load_cell.signal_quality`. |
| FD-502 · băng cân | `FD-502.feeder_drive.speed_m_s` | m/s · **MEAS** | **Chỉ thị `SI-5072`** phía trên băng cân `FD-502`. |
| FD-502 · motor | `FD-502.feeder_drive.current_a` | A · **EST** | **Inspector** (`passive_model` từ `outlet_tph`, alarm H 16,5 A). |
| FD-502 · trạng thái | `FD-502.run_feedback`, `.trip_feedback` | bool · **MEAS** | **Chấm trạng thái + viền** trên `FD-502`. |
| SP-502 · trạng thái | `SP-502.run_feedback`, `.trip_feedback` | bool · **MEAS** | **Chấm trạng thái + viền** trên `SP-502`. Catalog không có tag lưu lượng hay vị trí vòi, nên **không đặt bong bóng đo giả** trên `SP-502`. |
| WS-502 · cân xe | `WS-502.truck_net_t` | t · **MEAS** | **Chỉ thị `WI-5091`** tại neo `loadCell` của `WS-502`. Quality từ `WS-502.load_cell.signal_quality`; alarm H 28,2 t / HH 28,5 t. Thể hiện trực tiếp tải xe và chu kỳ 0 → 28 t → giữ 120 s đổi xe → 0. |
| WS-502 · bảo vệ | `WS-502.trip_feedback` | bool · **MEAS** | **Viền & tooltip** trên `WS-502` (`WS-502` không có `run_feedback` trong catalog). |
| SL-401 · công tắc | `SL-401.cell_B.level_high_switch`, `.level_low_switch` | bool · **DER** | **Inspector** (tiếp điểm logic suy từ `grades.B` tại 90% / 10%, không tạo thêm vòng đo đếm trùng alarm analog). |

- **Hiển thị đã triển khai trên sheet:** **4 live values** (`LI-5061`, `FI-5071`, `SI-5072`, `WI-5091`) cùng `FD-502-M1`, phản hồi `RUN/TRIP` của `FD-502`, `SP-502` và `TRIP` của `WS-502` (không tạo `run_feedback` giả cho `WS-502`). Khi xe đầy 28 t (33,6 t ở clone) và vào pha đổi xe 120 s, `FI-5071` về `0,0 t/h`, `SI-5072` về `0,000 m/s`, `FD-502` và `SP-502` chuyển trạng thái Dừng, trong khi `WI-5091` giữ mức ~`28 t` suốt 120 s trước khi reset về `0 t`. Lưu ý kiểm chứng catalog: `WS-502.truck_net_t.alarm_H` (28,2 t) và `alarm_HH` (28,5 t) là ngưỡng cố định trong `equipment_tags.json` cho cả hai plant, nên trên clone x1,2 (đích 33,6 t) các mức cảnh báo này sẽ bật khi tải xe vượt 28,2 t.
- **INTERNAL (không công bố trong catalog, không gán vào sheet):** `SL-401.grades.B` (tấn thực), `SL-401.outlet_gate.condition`, `FD-502.inlet_tph`, `SP-502.inlet_tph` / `outlet_tph` / `loading_spout.condition`, `WS-502.dispatch_flow_tph`, `WS-502.load_cell.condition`, `WS-502.waiting_reason` (`"truck_exchange"` / `"cement_compartment_empty"`), biến nội bộ `ready_at` và tổng khối lượng xuất rời tích lũy theo ca (không có tag totalizer trong catalog nên không tự tạo tag giả).

## Ký hiệu trong Symbol Library và trạng thái review

| Thiết bị / Thành phần | Key trong `PidSymbols.js` | Model mapping | Mức căn cứ & trạng thái | Nguồn tham chiếu & ghi chú hình học |
| --- | --- | --- | --- | --- |
| **FD-502** · Cân cấp xi măng | `beltWeighFeeder` | `belt_weigh_feeder_v1` / `weigh_feeder` | **REUSE** · Đã duyệt | Kế thừa hình 3821 đã duyệt ở Z01–L02 và Z04–L01. Ports: `inlet (-28.348, -7.09)`, `outlet (35.43, 0)`, `drive (28.344, 7.086)`, `loadCell (0, 21.262)`. |
| **SP-502** · Vòi xuất xi măng rời | `bulkLoadingSpout` | `bulk_loading_spout_v1` / `bulk_spout` | **PROJECT-SPECIFIC** · **Đã duyệt** | `BK-2020-04-PID-1` (ISO 10628-2:2012) không có ký hiệu chuyên biệt cho vòi xuất bột rời dạng ống lồng (`X8143` là tay nạp chất lỏng/khí). Đối chiếu pictogram `spout` của Explorer và cấu tạo cổ nối trên – thân xếp ống lồng (3 nếp gấp) – phễu chụp đáy. `viewBox [-36, -34, 72, 68]`, ports: `inlet (0, -24)`, `outlet (0, 24)`. Không gắn neo `drive` hay công tắc vì model chưa có motor/cảm biến vị trí. |
| **WS-502** · Hệ thống cân xe | `truckScale` | `truck_scale_v1` / `truck_scale` | **PROJECT-SPECIFIC** · **Đã duyệt** | Hình cầu cân xây dựng riêng dựa trên nhiều tham chiếu: đối chiếu xe công nghiệp `3871` (`BK-2020-04-PID-1`, trang 5, nhóm 18), thân xe bồn giản lược nhận liệu từ đỉnh, dầm cầu cân và khối `load_cell` theo quy ước `beltWeighFeeder` của dự án. `viewBox [-46, -30, 92, 66]`, ports: `inlet (-11, -20)` (cửa nạp đỉnh bồn), `outlet (36, 0)` (ranh giới xe rời trạm cân), `loadCell (0, 25)`. |
| **FD-502-M1**, trục, chỉ thị, connector | `electricMotor`, `mechanicalDrive`, `explorerIndicator`, `offPage` | `feeder_drive` / tags / ranh giới SL-401 & xuất rời | **REUSE** · Đã duyệt | Dùng lại C0082, nét cơ khí, khung chỉ thị ISA-5.1 và ngũ giác connector của Z01–L01 và Z04–L01, giữ nguyên kích thước phụ trợ. |

## Bố cục P&ID đã triển khai (`Z04-L02`)

```text
  P01 · Cấp xi măng rời        |  P02 · Kết nối và xuất rời
                               |
                (SI-5072)      |
                   │           |
[SL-401 | Ngăn B] ─┼► [FD-502] ───► [SP-502]
   │               │    │  │           │ (thẳng đứng)
   ▼               │    ▼  (M)         ▼
(LI-5061)      (FI-5071)       | - - - - - - - - - - - - - - -
                               |  P03 · Cân và kết thúc đơn
                               |    [WS-502] - -► [Xi măng rời]
                               |       │       (ranh giới bàn giao)
                               |       ▼
                               |   (WI-5091)
```

- **Khung sheet và tỷ lệ:** Sheet ngang `size: [1135, 550]` (`wide: true`), giữ nguyên `scale = 1.65` cho `FD-502`, `SP-502`, `WS-502` và `scale = 1` cho `FD-502-M1`, `explorerIndicator`, `offPage` — đồng nhất kích thước với Z03 và Z04–L01.
- **Sắp xếp theo cao độ công nghệ:**
  - `P01` (bên trái, `x < 500`): Connector `SL-401 | Ngăn B` `(105, 165)` cấp sang `FD-502` `(325, 205)`, motor `FD-502-M1` `(371.7676, 268)`; `LI-5061` `(105, 255)` dưới connector SL-401, `FI-5071` `(295, 345)` dưới `loadCell` của `FD-502`, và `SI-5072` `(365, 112)` thẳng phía trên băng cân `FD-502`.
  - `P02` (phía trên bên phải): Tuyến liệu từ `FD-502.outlet` đi ngang qua ranh giới `P01/P02` rồi vươn lên vào cổng trên `SP-502.inlet` (`SP-502` đặt tại `(731.85, 182)`).
  - `P03` (phía dưới bên phải, dưới đường chia ngang `y = 272`): `SP-502.outlet` `(731.85, 221.6)` xả **thẳng đứng** xuống cửa nạp đỉnh bồn `WS-502.inlet` `(731.85, 317)` (`WS-502` tại `(750, 350)`). Neo `loadCell` đáy cầu cân nối thẳng xuống `WI-5091` `(750, 448)`; đầu ra bên phải `WS-502.outlet` `(809.4, 350)` nối sang connector `Xi măng rời` `(1035, 350)` bằng nét đứt ranh giới `boundary` màu trung tính để phân biệt với tuyến ống vật liệu màu cam.
- **Chú thích bắt buộc trên sheet:**
  1. `SL-401` là silo dùng chung; connector đại diện cửa xả ngăn B (mác B), không vẽ silo độc lập.
  2. `WS-502` là cầu cân xe tại điểm kết thúc tuyến xuất rời (không phải thiết bị vận chuyển), giới hạn nạp theo tải đặt (28 t ở plant gốc / 33,6 t ở clone) với chu kỳ đổi xe 120 s; mất tín hiệu cân khóa toàn tuyến xuất rời.

## Nguồn đối chiếu

- [Quy tắc P&ID](PID_DESIGN_GUIDELINES.md), [Khảo sát Z04–L01](Z04_L01_PID_SURVEY.md), [Symbol Library](../UI/PidSymbols.js), [Symbol Gallery](../UI/SymbolGallery.html#bulk-loading), [Explorer](../UI/Explorer.html).
- [Specification](../Specification.md) mục 3.1 (`Z04 – L02: Bulk Loading`), 10.7–10.8, [Equipment Faults and Alarms](Equipment-Faults-and-Alarms.md), [Sensor Audit](Sensor-Audit.md).
- [Plant gốc](../configs/plants/bulk_material_line.json), [clone x1,2](../configs/plants/bulk_material_line_x120.json), [catalog](../configs/operating_profiles/equipment_tags.json), [dispatch solver](../src/factory_sim/cement_dispatch.py), [feeder](../src/factory_sim/milling_components.py), [bulk spout & truck scale](../src/factory_sim/finishing_components.py).
- Model [compartment_silo_v1](../configs/model_types/compartment_silo_v1.json), [belt_weigh_feeder_v1](../configs/model_types/belt_weigh_feeder_v1.json), [bulk_loading_spout_v1](../configs/model_types/bulk_loading_spout_v1.json), [truck_scale_v1](../configs/model_types/truck_scale_v1.json).
- [BK-2020-04-PID-1, bản vẽ lại ISO 10628-2:2012, trang 5, nhóm 18 (3871)](https://upload.wikimedia.org/wikipedia/commons/f/f4/ISO_10628-2_2012_Symbols.pdf#page=5) (CC BY-SA 4.0) và [ANSI/ISA-5.1](https://www.isa.org/standard/isa-5-1).
