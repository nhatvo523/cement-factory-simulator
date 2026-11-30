# Truy xuất nguồn gốc

Mốc dòng là commit `a1b6185`. Các liên kết tới mã sử dụng đường dẫn tương đối. Symbol và file cấu hình giúp định vị khi số dòng thay đổi.

| Mục | Nhận định cần kiểm chứng | Mã/tài liệu | Symbol hoặc bằng chứng |
|---|---|---|---|
| 1–2 | Biên, thiết bị, topology và các điểm giao | [Plant](../../configs/plants/bulk_material_line.json), [đặc tả](../../Specification.md#31-quy-trình-sản-xuất-process-first) | `feeds`, `equipment`, `connections`, `thermal_coupling`, `cement_dispatch` |
| 2 | 4 Zone và 7 Line, thiết bị/hồ sơ UI | [Explorer](../../UI/Explorer.html#L69), [hồ sơ chi tiết](chapters/equipment_register.md) | `record`, dữ liệu nhúng, `renderTree` |
| 3 | Kiểm tra hợp đồng và mô hình thực thi | [config.py](../../src/factory_sim/core/config.py#L29), [model_types](../../configs/model_types) | `load_plant`, `load_scenario`, `COMPONENT_MODELS` |
| 3 | Tương thích topology nối tiếp và vòng hồi lưu | [engine.py](../../src/factory_sim/core/engine.py#L18), [cement_dispatch.py](../../src/factory_sim/cement_dispatch.py#L7) | `segments`, `CementDispatch.__init__` |
| 3, 5 | Phiên live và lịch offset | [server.py](../../src/factory_sim/server.py#L54), [engine.py](../../src/factory_sim/core/engine.py#L70) | `LiveOperation.read`, `ExplorerHandler.do_POST`; test live vượt 90 phút và ramp delay |
| 3, A | Batch, contract và CLI | [results.py](../../src/factory_sim/core/results.py#L8), [server.py](../../src/factory_sim/server.py#L125), [CLI](../../src/factory_sim/__main__.py#L10) | `solve_result`, `build_result`, `fault_schedule`, `main` |
| 4.1 | Hai pha, giữ tồn và cân bằng | [engine.py](../../src/factory_sim/core/engine.py#L203), [equipment.py](../../src/factory_sim/equipment.py#L7) | `simulate` dùng tồn mở, cộng lượng vào và trừ lượng ra; kiểm tồn và sai số ở khoảng dòng 326–332 |
| 4.2 | Sấy và phân ly | [equipment.py](../../src/factory_sim/equipment.py#L51), [cement_dispatch.py](../../src/factory_sim/cement_dispatch.py#L70) | `DryerMill`, `Separator.circulating_flow`, `CementDispatch.step` |
| 4.3 | Ghép nhiệt, chế độ khí, độ ẩm | [thermal_coupling.py](../../src/factory_sim/thermal_coupling.py#L9), [báo cáo ghép nhiệt](../../Thermal-Coupling-Report.md) | `approach`, `route_gas`, `prepare_drying`, `dryer_feed`, `finish` |
| 4.3 | Lab free lime và Blaine | [thermal_coupling.py](../../src/factory_sim/thermal_coupling.py#L171), [telemetry.py](../../src/factory_sim/core/telemetry.py#L118) | `lab_results`, `finish_lab_sample`; test lịch mẫu và underfiring |
| 4.4 Z01 | Lỗi rotor, trượt băng, cào, phễu, nghiền | [crusher](../../src/factory_sim/crusher.py), [bulk](../../src/factory_sim/bulk_components.py), [milling](../../src/factory_sim/milling_components.py) | `RotorCrusher.capacity`, `BeltConveyor`, `Reclaimer.capacity`, `WeighFeeder.apply`, `GrindingMill.apply` |
| 4.4 Z02 | Năng lực từng khâu và khí/nhiệt | [kiln_components.py](../../src/factory_sim/kiln_components.py) | `CyclonePreheater`, `Precalciner`, `RotaryKiln`, `ClinkerCooler`, `KilnDraftFan` |
| 4.4 Z03–Z04 | Loại asset, cửa silo, hai nhánh xuất | [cement_dispatch.py](../../src/factory_sim/cement_dispatch.py), [finishing_components.py](../../src/factory_sim/finishing_components.py) | `CementDispatch.step`, `FinishDrive`, `BagConveyor`, `BagPacker`, `TruckScale`, `SiloBank` |
| 5 | Chọn kênh, công suất, alarm, ground truth | [telemetry.py](../../src/factory_sim/core/telemetry.py#L13), [conditioning](../../src/factory_sim/core/signal_conditioning.py), [catalog](../../configs/operating_profiles/equipment_tags.json) | `load_tag_config`, `electrical_power`, `public_frames`, `conditioned_value`, `alarm_value` |
| 5 | Cơ chế hiển thị và vận hành | [Explorer](../../UI/Explorer.html#L984) | `renderOperationWindow`, POST tại khoảng dòng 1086, `renderTree` |
| 5 | Volume, Docker và môi trường | [Compose](../../compose.yaml), [Dockerfile](../../Dockerfile), [entrypoint](../../docker/explorer.py) | Service demo/test, target test, volume ngoài |
| 6 | Hồi quy có dung sai và dữ liệu chuẩn | [solver_fingerprint.py](../../tests/solver_fingerprint.py#L43), [reference ZIP](../../tests/solver_reference.zip) | `solver_series`, `assert_reference`, `assert_series_close` |
| 6 | Ca nghiệm thu chéo và số liệu hiện trạng | [test_cross_zone_acceptance.py](../../tests/test_cross_zone_acceptance.py#L95), [đặc tả](../../Specification.md#5-nghiệm-thu-chéo-toàn-nhà-máy) | Năm ca, mốc thời gian và giới hạn vật liệu |
| 7 | Tái sử dụng loại model, giới hạn hiệu chỉnh | [test_simulation](../../tests/test_simulation.py#L239), [đặc tả](../../Specification.md#giới-hạn-đã-biết), [Sensor-Audit](../../Sensor-Audit.md) | Test kho dùng ID khác; mức giả định, độ trễ và backlog |
| V1.1 · 6.3–6.4 | Năm đồ thị từ bốn ca chạy mới | [CA cơ sở](../../configs/scenarios/baseline.json), [CF-301](../../configs/scenarios/kiln_id_fan_trip.json), [SP-401A](../../configs/scenarios/cement_separator_a_efficiency_loss.json), [PK-501](../../configs/scenarios/bag_packer_jam.json) | `simulate` cho biến vật lý, `public_frames` cho số đo xử lý mặc định, cùng cấu hình và seed theo từng cặp |
| V1.1 · 5.5 | Ba ảnh chụp Explorer đang chạy | [Explorer](../../UI/Explorer.html), [server](../../src/factory_sim/server.py) | Phiên HTTP loopback, trình duyệt Edge headless, cấp nhà máy, Z02 và CF-301 |
