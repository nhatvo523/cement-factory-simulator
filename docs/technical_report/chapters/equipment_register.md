# Phụ lục B. Hồ sơ cấu hình thiết bị

Căn cứ là [plant](../../../configs/plants/bulk_material_line.json), [model](../../../configs/model_types), [catalog](../../../configs/operating_profiles/equipment_tags.json) và [ca mô phỏng](../../../configs/scenarios). Tham số là giá trị plant giả định; phạm vi và quy tắc nằm trong hợp đồng model. Ca trực tiếp được tìm theo asset đích của sự kiện, do đó danh sách chỉ bao gồm ca tác động lên chính asset. Kênh catalog có thể dùng biến nguồn của nhiều asset. Điều kiện vận hành và ý nghĩa công nghệ nằm trong chương 4 và 5 của báo cáo.

## Z01 L01

### CR-101

- **Định danh** `crusher`, [`rotor_crusher_v1`](../../../configs/model_types/rotor_crusher_v1.json), implementation `rotor_crusher`.
- **Kết nối plant** `crusher.outlet → transfer_conveyor.inlet` (material).
- **Tham số asset** `capacity_tph=100`, `motor_current_a=145`, `motor_temperature_c=72`, `motor_trip_c=110`, `rotor_speed_rpm=590`, `bearing_temperature_c=61`, `bearing_trip_c=90`, `oil_pressure_bar=3.2`.
- **Số kênh gắn asset** 23 (alarm 12, operating 11).
- **Tag vận hành tiêu biểu** `CR-101.main_motor.power_kw` (kW), `CR-101.main_motor.current_a` (A), `CR-101.main_motor.winding_temperature_c` (°C), `CR-101.drive_end_bearing.temperature_c` (°C), `CR-101.non_drive_end_bearing.temperature_c` (°C).
- **Ca tác động trực tiếp** [`crusher_bearing_friction`](../../../configs/scenarios/crusher_bearing_friction.json), [`crusher_motor_cooling_loss`](../../../configs/scenarios/crusher_motor_cooling_loss.json), [`crusher_oil_pressure_loss`](../../../configs/scenarios/crusher_oil_pressure_loss.json), [`crusher_rotor_jam`](../../../configs/scenarios/crusher_rotor_jam.json), [`crusher_stop`](../../../configs/scenarios/crusher_stop.json), [`crusher_tool_wear`](../../../configs/scenarios/crusher_tool_wear.json), [`crusher_vibration_signal_loss`](../../../configs/scenarios/crusher_vibration_signal_loss.json).

### BC-101

- **Định danh** `transfer_conveyor`, [`belt_conveyor_v1`](../../../configs/model_types/belt_conveyor_v1.json), implementation `storage`, component model `belt_conveyor`.
- **Kết nối plant** `crusher.outlet → transfer_conveyor.inlet` (material), `transfer_conveyor.outlet → stockpile.inlet` (material).
- **Tham số asset** `capacity_t=3.5`, `initial_t=1.6666666666666667`, `rated_flow_tph=100`, `belt_speed_m_s=1.8`, `trip_delay_s=15`, `initial_moisture_fraction=0.05`.
- **Số kênh gắn asset** 9 (alarm 2, operating 7).
- **Tag vận hành tiêu biểu** `BC-101.belt.speed_m_s` (m/s), `BC-101.belt_scale.measured_flow_tph` (t/h), `BC-101.belt_scale.signal_quality`, `BC-101.misalignment_switch.condition`, `BC-101.run_feedback`.
- **Ca tác động trực tiếp** [`conveyor_belt_misalignment`](../../../configs/scenarios/conveyor_belt_misalignment.json), [`conveyor_belt_slip`](../../../configs/scenarios/conveyor_belt_slip.json), [`conveyor_chute_blockage`](../../../configs/scenarios/conveyor_chute_blockage.json), [`conveyor_scale_signal_loss`](../../../configs/scenarios/conveyor_scale_signal_loss.json).

### ST-101

- **Định danh** `stockpile`, [`stockpile_v1`](../../../configs/model_types/stockpile_v1.json), implementation `storage`, component model `stockpile`.
- **Kết nối plant** `transfer_conveyor.outlet → stockpile.inlet` (material), `stockpile.outlet → reclaimer.inlet` (material).
- **Tham số asset** `capacity_t=240`, `initial_t=48`, `high_level_interlock=1`, `initial_moisture_fraction=0.05`.
- **Số kênh gắn asset** 7 (alarm 4, operating 3).
- **Tag vận hành tiêu biểu** `ST-101.level_sensor.measured_level_fraction` (%), `ST-101.level_high_switch`, `ST-101.level_low_switch`.
- **Ca tác động trực tiếp** [`stockpile_level_false_high`](../../../configs/scenarios/stockpile_level_false_high.json), [`stockpile_stacker_failure`](../../../configs/scenarios/stockpile_stacker_failure.json).

### RC-101

- **Định danh** `reclaimer`, [`reclaimer_v1`](../../../configs/model_types/reclaimer_v1.json), implementation `throughput`, component model `reclaimer`.
- **Kết nối plant** `stockpile.outlet → reclaimer.inlet` (material), `reclaimer.outlet → feed_bin.inlet` (material).
- **Tham số asset** `capacity_tph=100`, `chain_speed_m_s=0.45`, `bridge_travel_m=45`, `bridge_speed_m_min=0.3`, `harrow_travel_m=10`, `harrow_speed_m_min=6`, `travel_trip_delay_s=10`, `motor_current_a=75`, `trip_delay_s=30`.
- **Số kênh gắn asset** 17 (alarm 2, operating 15).
- **Tag vận hành tiêu biểu** `RC-101.scraper_chain.power_kw` (kW), `RC-101.scraper_chain.current_a` (A), `RC-101.scraper_chain.speed_m_s` (m/s), `RC-101.bridge_travel.direction`, `RC-101.bridge_travel.end_limit`.
- **Ca tác động trực tiếp** [`reclaimer_bridge_stall`](../../../configs/scenarios/reclaimer_bridge_stall.json), [`reclaimer_harrow_encoder_loss`](../../../configs/scenarios/reclaimer_harrow_encoder_loss.json), [`reclaimer_mechanism_jam`](../../../configs/scenarios/reclaimer_mechanism_jam.json).

### BN-101

- **Định danh** `feed_bin`, [`feed_bin_v1`](../../../configs/model_types/feed_bin_v1.json), implementation `storage`, component model `feed_bin`.
- **Kết nối plant** `reclaimer.outlet → feed_bin.inlet` (material), `feed_bin.outlet → weigh_feeder.inlet` (material).
- **Tham số asset** `capacity_t=40`, `initial_t=9`, `outlet_capacity_tph=100`, `initial_moisture_fraction=0.05`.
- **Số kênh gắn asset** 9 (alarm 5, operating 4).
- **Tag vận hành tiêu biểu** `BN-101.level_sensor.measured_level_fraction` (%), `BN-101.level_sensor.signal_quality`, `BN-101.level_high_switch`, `BN-101.level_low_switch`.
- **Ca tác động trực tiếp** [`feed_bin_level_signal_loss`](../../../configs/scenarios/feed_bin_level_signal_loss.json), [`feed_bin_outlet_bridging`](../../../configs/scenarios/feed_bin_outlet_bridging.json).

## Z01 L02

### WF-201

- **Định danh** `weigh_feeder`, [`belt_weigh_feeder_v1`](../../../configs/model_types/belt_weigh_feeder_v1.json), implementation `throughput`, component model `weigh_feeder`.
- **Kết nối plant** `feed_bin.outlet → weigh_feeder.inlet` (material), `weigh_feeder.outlet → drying_mill.inlet` (material).
- **Tham số asset** `capacity_tph=100`, `belt_speed_m_s=0.45`.
- **Số kênh gắn asset** 8 (alarm 2, operating 6).
- **Tag vận hành tiêu biểu** `WF-201.outlet_tph` (t/h), `WF-201.feeder_drive.speed_m_s` (m/s), `WF-201.load_cell.signal_quality`, `WF-201.run_feedback`, `WF-201.trip_feedback`.
- **Ca tác động trực tiếp** [`feeder_drive_jam`](../../../configs/scenarios/feeder_drive_jam.json), [`feeder_scale_bias`](../../../configs/scenarios/feeder_scale_bias.json), [`feeder_scale_loss`](../../../configs/scenarios/feeder_scale_loss.json).

### RM-201

- **Định danh** `drying_mill`, [`vertical_raw_mill_v1`](../../../configs/model_types/vertical_raw_mill_v1.json), implementation `dryer_mill`, component model `grinding_mill`.
- **Kết nối plant** `weigh_feeder.outlet → drying_mill.inlet` (material), `drying_mill.outlet → separator.inlet` (material), `preheater.exhaust_heat_out → drying_mill.heat_in` (heat), `separator.coarse_out → drying_mill.recycle_in` (recycle), `process_fan.air_out → drying_mill.air_in` (gas).
- **Tham số asset** `capacity_tph=210`, `target_moisture_fraction=0.005`, `evaporation_capacity_tph=5`, `heat_availability_fraction=1`, `backup_heat_fraction=0.65`, `reference_airflow_m3_s=80`, `motor_current_a=320`, `grinding_pressure_bar=105`, `vibration_trip_delay_s=30`.
- **Số kênh gắn asset** 25 (alarm 14, operating 11).
- **Tag vận hành tiêu biểu** `RM-201.main_motor.power_kw` (kW), `RM-201.main_motor.current_a` (A), `RM-201.hydraulic_unit.pressure_bar` (bar), `RM-201.mill_vibration_sensor.vibration_mm_s` (mm/s), `RM-201.mill_vibration_sensor.signal_quality`.
- **Ca tác động trực tiếp** [`mill_hydraulic_loss`](../../../configs/scenarios/mill_hydraulic_loss.json), [`mill_roller_imbalance`](../../../configs/scenarios/mill_roller_imbalance.json), [`mill_roller_wear`](../../../configs/scenarios/mill_roller_wear.json), [`mill_vibration_signal_loss`](../../../configs/scenarios/mill_vibration_signal_loss.json).

### SP-201

- **Định danh** `separator`, [`rotor_separator_v1`](../../../configs/model_types/rotor_separator_v1.json), implementation `separator`, component model `air_separator`.
- **Kết nối plant** `drying_mill.outlet → separator.inlet` (material), `separator.outlet → product_silo.inlet` (material), `separator.coarse_out → drying_mill.recycle_in` (recycle).
- **Tham số asset** `capacity_tph=205`, `fines_fraction=0.55`, `rotor_speed_rpm=140`.
- **Số kênh gắn asset** 5 (alarm 1, operating 4).
- **Tag vận hành tiêu biểu** `SP-201.separator_drive.speed_rpm` (rpm), `SP-201.run_feedback`, `SP-201.trip_feedback`, `SP-201.separator_drive.current_a` (A).
- **Ca tác động trực tiếp** [`separator_drive_trip`](../../../configs/scenarios/separator_drive_trip.json), [`separator_underspeed`](../../../configs/scenarios/separator_underspeed.json).

### FN-201

- **Định danh** `process_fan`, [`monitored_process_fan_v1`](../../../configs/model_types/monitored_process_fan_v1.json), implementation `fan`, component model `raw_mill_fan`.
- **Kết nối plant** `process_fan.air_out → drying_mill.air_in` (gas).
- **Tham số asset** `airflow_m3_s=80`, `fan_speed_rpm=990`, `bearing_temperature_c=58`, `bearing_trip_c=90`.
- **Số kênh gắn asset** 17 (alarm 5, operating 12).
- **Tag vận hành tiêu biểu** `FN-201.fan_drive.power_kw` (kW), `FN-201.airflow_m3_s` (m³/s), `FN-201.damper.opening_fraction` (%), `FN-201.fan_bearing.temperature_c` (°C), `FN-201.fan_drive.speed_rpm` (rpm).
- **Ca tác động trực tiếp** [`fan_bearing_overheat`](../../../configs/scenarios/fan_bearing_overheat.json), [`fan_damper_stuck`](../../../configs/scenarios/fan_damper_stuck.json), [`fan_derate`](../../../configs/scenarios/fan_derate.json), [`fan_impeller_degradation`](../../../configs/scenarios/fan_impeller_degradation.json).

## Z02 L01

### SL-301

- **Định danh** `product_silo`, [`feed_bin_v1`](../../../configs/model_types/feed_bin_v1.json), implementation `storage`, component model `feed_bin`.
- **Kết nối plant** `separator.outlet → product_silo.inlet` (material), `product_silo.outlet → downstream_feeder.inlet` (material).
- **Tham số asset** `capacity_t=55`, `initial_t=35`, `outlet_capacity_tph=110`, `initial_moisture_fraction=0.005`.
- **Số kênh gắn asset** 8 (alarm 4, operating 4).
- **Tag vận hành tiêu biểu** `SL-301.level_sensor.measured_level_fraction` (%), `SL-301.level_sensor.signal_quality`, `SL-301.level_high_switch`, `SL-301.level_low_switch`.
- **Ca tác động trực tiếp** [`raw_silo_level_signal_loss`](../../../configs/scenarios/raw_silo_level_signal_loss.json), [`raw_silo_outlet_blockage`](../../../configs/scenarios/raw_silo_outlet_blockage.json).

### KF-301

- **Định danh** `downstream_feeder`, [`belt_weigh_feeder_v1`](../../../configs/model_types/belt_weigh_feeder_v1.json), implementation `throughput`, component model `weigh_feeder`.
- **Kết nối plant** `product_silo.outlet → downstream_feeder.inlet` (material), `downstream_feeder.outlet → preheater.inlet` (material).
- **Tham số asset** `capacity_tph=95.47738693467336`, `belt_speed_m_s=0.38`.
- **Số kênh gắn asset** 10 (alarm 4, operating 6).
- **Tag vận hành tiêu biểu** `KF-301.outlet_tph` (t/h), `KF-301.feeder_drive.speed_m_s` (m/s), `KF-301.load_cell.signal_quality`, `KF-301.run_feedback`, `KF-301.trip_feedback`.
- **Ca tác động trực tiếp** [`downstream_feed_stop`](../../../configs/scenarios/downstream_feed_stop.json), [`kiln_feeder_jam`](../../../configs/scenarios/kiln_feeder_jam.json).

### PH-301

- **Định danh** `preheater`, [`cyclone_preheater_v1`](../../../configs/model_types/cyclone_preheater_v1.json), implementation `throughput`, component model `cyclone_preheater`.
- **Kết nối plant** `downstream_feeder.outlet → preheater.inlet` (material), `preheater.outlet → precalciner.inlet` (material), `preheater.gas_out → kiln_id_fan.air_in` (gas), `rotary_kiln.exhaust_heat_out → preheater.kiln_heat_in` (heat), `preheater.exhaust_heat_out → drying_mill.heat_in` (heat).
- **Tham số asset** `capacity_tph=110`, `reference_exhaust_m3_s=110`, `minimum_draft_fraction=0.35`, `cyclone_dp_pa=2500`, `outlet_temperature_c=760`.
- **Số kênh gắn asset** 39 (alarm 27, operating 12).
- **Tag vận hành tiêu biểu** `PH-301.cyclone.differential_pressure_pa` (Pa), `PH-301.preheater_outlet.temperature_c` (°C), `PH-301.run_feedback`, `PH-301.trip_feedback`, `PH-301.cyclone_1.gas_temperature_c` (°C).
- **Ca tác động trực tiếp** [`preheater_cyclone_blockage`](../../../configs/scenarios/preheater_cyclone_blockage.json).

### PC-301

- **Định danh** `precalciner`, [`precalciner_v1`](../../../configs/model_types/precalciner_v1.json), implementation `throughput`, component model `precalciner`.
- **Kết nối plant** `preheater.outlet → precalciner.inlet` (material), `precalciner.outlet → rotary_kiln.inlet` (material).
- **Tham số asset** `capacity_tph=110`, `co2_release_fraction=0.29`, `fuel_per_feed=0.05`, `outlet_temperature_c=875`.
- **Số kênh gắn asset** 20 (alarm 12, operating 8).
- **Tag vận hành tiêu biểu** `PC-301.calciner_outlet.gauge_pressure_pa` (Pa), `PC-301.chamber.differential_pressure_pa` (Pa), `PC-301.tertiary_air.flow_m3_s` (m³/s), `PC-301.calciner_burner.fuel_flow_tph` (t/h), `PC-301.calciner_outlet.temperature_c` (°C).
- **Ca tác động trực tiếp** [`calciner_fuel_loss`](../../../configs/scenarios/calciner_fuel_loss.json).

### KL-301

- **Định danh** `rotary_kiln`, [`rotary_kiln_v1`](../../../configs/model_types/rotary_kiln_v1.json), implementation `throughput`, component model `rotary_kiln`.
- **Kết nối plant** `precalciner.outlet → rotary_kiln.inlet` (material), `rotary_kiln.outlet → clinker_cooler.inlet` (material), `clinker_cooler.heat_out → rotary_kiln.heat_in` (heat), `rotary_kiln.exhaust_heat_out → preheater.kiln_heat_in` (heat).
- **Tham số asset** `capacity_tph=85`, `co2_release_fraction=0.07`, `fuel_per_feed=0.035`, `fuel_energy_kwh_t=6500`, `heat_reference_tph=65`, `outlet_temperature_c=1450`, `rotation_rpm=3`.
- **Số kênh gắn asset** 12 (alarm 5, operating 7).
- **Tag vận hành tiêu biểu** `KL-301.kiln_drive.power_kw` (kW), `KL-301.kiln_drive.speed_rpm` (rpm), `KL-301.main_burner.fuel_flow_tph` (t/h), `KL-301.run_feedback`, `KL-301.trip_feedback`.
- **Ca tác động trực tiếp** [`kiln_burner_fuel_loss`](../../../configs/scenarios/kiln_burner_fuel_loss.json), [`kiln_drive_trip`](../../../configs/scenarios/kiln_drive_trip.json).

### CL-301

- **Định danh** `clinker_cooler`, [`grate_cooler_v1`](../../../configs/model_types/grate_cooler_v1.json), implementation `throughput`, component model `clinker_cooler`.
- **Kết nối plant** `rotary_kiln.outlet → clinker_cooler.inlet` (material), `clinker_cooler.outlet → clinker_silo.inlet` (material), `clinker_cooler.heat_out → rotary_kiln.heat_in` (heat).
- **Tham số asset** `capacity_tph=75`, `airflow_m3_s=90`, `clinker_temperature_c=105`, `grate_speed_m_s=0.015`, `clinker_specific_heat_kj_kg_k=0.9`, `heat_recovery_fraction=0.28`.
- **Số kênh gắn asset** 14 (alarm 7, lab 1, operating 6).
- **Tag vận hành tiêu biểu** `CL-301.cooler_fan.airflow_m3_s` (m³/s), `CL-301.cooler_outlet.temperature_c` (°C), `CL-301.grate_drive.speed_m_s` (m/s), `CL-301.run_feedback`, `CL-301.trip_feedback`.
- **Ca tác động trực tiếp** [`cooler_airflow_loss`](../../../configs/scenarios/cooler_airflow_loss.json), [`cooler_grate_jam`](../../../configs/scenarios/cooler_grate_jam.json).

### CF-301

- **Định danh** `kiln_id_fan`, [`induced_draft_fan_v1`](../../../configs/model_types/induced_draft_fan_v1.json), implementation `fan`, component model `kiln_draft_fan`.
- **Kết nối plant** `preheater.gas_out → kiln_id_fan.air_in` (gas).
- **Tham số asset** `airflow_m3_s=110`, `fan_speed_rpm=980`, `bearing_temperature_c=59`, `bearing_trip_c=90`, `reference_airflow_m3_s=110`, `reference_suction_pa=5200`.
- **Số kênh gắn asset** 18 (alarm 7, operating 11).
- **Tag vận hành tiêu biểu** `CF-301.fan_drive.power_kw` (kW), `CF-301.airflow_m3_s` (m³/s), `CF-301.damper.opening_fraction` (%), `CF-301.fan_bearing.temperature_c` (°C), `CF-301.fan_drive.speed_rpm` (rpm).
- **Ca tác động trực tiếp** [`kiln_id_fan_derate`](../../../configs/scenarios/kiln_id_fan_derate.json), [`kiln_id_fan_trip`](../../../configs/scenarios/kiln_id_fan_trip.json).

### SL-302

- **Định danh** `clinker_silo`, [`feed_bin_v1`](../../../configs/model_types/feed_bin_v1.json), implementation `storage`, component model `feed_bin`.
- **Kết nối plant** `clinker_cooler.outlet → clinker_silo.inlet` (material), `clinker_silo.outlet → WF-401A.inlet` (material), `clinker_silo.outlet → WF-401B.inlet` (material).
- **Tham số asset** `capacity_t=450`, `initial_t=75`, `initial_moisture_fraction=0`, `outlet_capacity_tph=90`.
- **Số kênh gắn asset** 8 (alarm 4, operating 4).
- **Tag vận hành tiêu biểu** `SL-302.level_sensor.measured_level_fraction` (%), `SL-302.level_sensor.signal_quality`, `SL-302.level_high_switch`, `SL-302.level_low_switch`.
- **Ca tác động trực tiếp** [`clinker_silo_level_signal_loss`](../../../configs/scenarios/clinker_silo_level_signal_loss.json), [`clinker_silo_outlet_blockage`](../../../configs/scenarios/clinker_silo_outlet_blockage.json).

## Z03 L01

### WF-401A

- **Định danh** `WF-401A`, [`belt_weigh_feeder_v1`](../../../configs/model_types/belt_weigh_feeder_v1.json), implementation `throughput`, component model `weigh_feeder`.
- **Kết nối plant** `clinker_silo.outlet → WF-401A.inlet` (material), `WF-401A.outlet → CM-401A.inlet` (material).
- **Tham số asset** `capacity_tph=36`, `belt_speed_m_s=0.65`.
- **Số kênh gắn asset** 7 (alarm 2, operating 5).
- **Tag vận hành tiêu biểu** `WF-401A.feeder_drive.speed_m_s` (m/s), `WF-401A.load_cell.signal_quality`, `WF-401A.run_feedback`, `WF-401A.trip_feedback`, `WF-401A.feeder_drive.current_a` (A).
- **Ca tác động trực tiếp** [`cement_feeder_a_jam`](../../../configs/scenarios/cement_feeder_a_jam.json).

### CM-401A

- **Định danh** `CM-401A`, [`closed_circuit_finish_mill_v1`](../../../configs/model_types/closed_circuit_finish_mill_v1.json), implementation `throughput`, component model `finish_drive`.
- **Kết nối plant** `WF-401A.outlet → CM-401A.inlet` (material), `CM-401A.outlet → SP-401A.inlet` (material), `SP-401A.coarse_out → CM-401A.recycle_in` (recycle), `FN-401A.air_out → CM-401A.air_in` (gas).
- **Tham số asset** `capacity_tph=68`, `motor_current_a=165`, `reference_airflow_m3_s=55`.
- **Số kênh gắn asset** 23 (alarm 14, operating 9).
- **Tag vận hành tiêu biểu** `CM-401A.drive.current_a` (A), `CM-401A.bearing.vibration_mm_s` (mm/s), `CM-401A.run_feedback`, `CM-401A.trip_feedback`, `CM-401A.drive.power_kw` (kW).
- **Ca tác động trực tiếp** [`cement_mill_a_trip`](../../../configs/scenarios/cement_mill_a_trip.json), [`cement_mill_a_wear`](../../../configs/scenarios/cement_mill_a_wear.json).

### SP-401A

- **Định danh** `SP-401A`, [`rotor_separator_v1`](../../../configs/model_types/rotor_separator_v1.json), implementation `separator`, component model `air_separator`.
- **Kết nối plant** `CM-401A.outlet → SP-401A.inlet` (material), `SP-401A.outlet → SL-401.inlet_a` (material), `SP-401A.coarse_out → CM-401A.recycle_in` (recycle).
- **Tham số asset** `capacity_tph=68`, `fines_fraction=0.58`, `rotor_speed_rpm=880`.
- **Số kênh gắn asset** 12 (alarm 6, lab 1, operating 5).
- **Tag vận hành tiêu biểu** `SP-401A.separator_drive.speed_rpm` (rpm), `SP-401A.run_feedback`, `SP-401A.trip_feedback`, `SP-401A.separator_drive.current_a` (A), `SP-401A.separator.differential_pressure_pa` (Pa).
- **Ca tác động trực tiếp** [`cement_separator_a_efficiency_loss`](../../../configs/scenarios/cement_separator_a_efficiency_loss.json), [`cement_separator_a_trip`](../../../configs/scenarios/cement_separator_a_trip.json).

### FN-401A

- **Định danh** `FN-401A`, [`monitored_process_fan_v1`](../../../configs/model_types/monitored_process_fan_v1.json), implementation `fan`, component model `raw_mill_fan`.
- **Kết nối plant** `FN-401A.air_out → CM-401A.air_in` (gas).
- **Tham số asset** `airflow_m3_s=55`, `fan_speed_rpm=980`, `bearing_temperature_c=52`, `bearing_trip_c=85`.
- **Số kênh gắn asset** 20 (alarm 8, operating 12).
- **Tag vận hành tiêu biểu** `FN-401A.airflow_m3_s` (m³/s), `FN-401A.damper.opening_fraction` (%), `FN-401A.fan_bearing.temperature_c` (°C), `FN-401A.fan_drive.speed_rpm` (rpm), `FN-401A.run_feedback`.
- **Ca tác động trực tiếp** [`cement_fan_a_trip`](../../../configs/scenarios/cement_fan_a_trip.json).

## Z03 L02

### WF-401B

- **Định danh** `WF-401B`, [`belt_weigh_feeder_v1`](../../../configs/model_types/belt_weigh_feeder_v1.json), implementation `throughput`, component model `weigh_feeder`.
- **Kết nối plant** `clinker_silo.outlet → WF-401B.inlet` (material), `WF-401B.outlet → CM-401B.inlet` (material).
- **Tham số asset** `capacity_tph=35`, `belt_speed_m_s=0.65`.
- **Số kênh gắn asset** 7 (alarm 2, operating 5).
- **Tag vận hành tiêu biểu** `WF-401B.feeder_drive.speed_m_s` (m/s), `WF-401B.load_cell.signal_quality`, `WF-401B.run_feedback`, `WF-401B.trip_feedback`, `WF-401B.feeder_drive.current_a` (A).
- **Ca tác động trực tiếp** [`cement_feeder_b_jam`](../../../configs/scenarios/cement_feeder_b_jam.json).

### CM-401B

- **Định danh** `CM-401B`, [`closed_circuit_finish_mill_v1`](../../../configs/model_types/closed_circuit_finish_mill_v1.json), implementation `throughput`, component model `finish_drive`.
- **Kết nối plant** `WF-401B.outlet → CM-401B.inlet` (material), `CM-401B.outlet → SP-401B.inlet` (material), `SP-401B.coarse_out → CM-401B.recycle_in` (recycle), `FN-401B.air_out → CM-401B.air_in` (gas).
- **Tham số asset** `capacity_tph=68`, `motor_current_a=165`, `reference_airflow_m3_s=53`.
- **Số kênh gắn asset** 23 (alarm 14, operating 9).
- **Tag vận hành tiêu biểu** `CM-401B.drive.current_a` (A), `CM-401B.bearing.vibration_mm_s` (mm/s), `CM-401B.run_feedback`, `CM-401B.trip_feedback`, `CM-401B.drive.power_kw` (kW).
- **Ca tác động trực tiếp** [`cement_mill_b_trip`](../../../configs/scenarios/cement_mill_b_trip.json), [`cement_mill_b_wear`](../../../configs/scenarios/cement_mill_b_wear.json).

### SP-401B

- **Định danh** `SP-401B`, [`rotor_separator_v1`](../../../configs/model_types/rotor_separator_v1.json), implementation `separator`, component model `air_separator`.
- **Kết nối plant** `CM-401B.outlet → SP-401B.inlet` (material), `SP-401B.outlet → SL-401.inlet_b` (material), `SP-401B.coarse_out → CM-401B.recycle_in` (recycle).
- **Tham số asset** `capacity_tph=68`, `fines_fraction=0.56`, `rotor_speed_rpm=880`.
- **Số kênh gắn asset** 12 (alarm 6, lab 1, operating 5).
- **Tag vận hành tiêu biểu** `SP-401B.separator_drive.speed_rpm` (rpm), `SP-401B.run_feedback`, `SP-401B.trip_feedback`, `SP-401B.separator_drive.current_a` (A), `SP-401B.separator.differential_pressure_pa` (Pa).
- **Ca tác động trực tiếp** [`cement_separator_b_efficiency_loss`](../../../configs/scenarios/cement_separator_b_efficiency_loss.json), [`cement_separator_b_trip`](../../../configs/scenarios/cement_separator_b_trip.json).

### FN-401B

- **Định danh** `FN-401B`, [`monitored_process_fan_v1`](../../../configs/model_types/monitored_process_fan_v1.json), implementation `fan`, component model `raw_mill_fan`.
- **Kết nối plant** `FN-401B.air_out → CM-401B.air_in` (gas).
- **Tham số asset** `airflow_m3_s=53`, `fan_speed_rpm=980`, `bearing_temperature_c=52`, `bearing_trip_c=85`.
- **Số kênh gắn asset** 20 (alarm 8, operating 12).
- **Tag vận hành tiêu biểu** `FN-401B.airflow_m3_s` (m³/s), `FN-401B.damper.opening_fraction` (%), `FN-401B.fan_bearing.temperature_c` (°C), `FN-401B.fan_drive.speed_rpm` (rpm), `FN-401B.run_feedback`.
- **Ca tác động trực tiếp** [`cement_fan_b_trip`](../../../configs/scenarios/cement_fan_b_trip.json).

## Z04 Tài sản chung

### SL-401

- **Định danh** `SL-401`, [`compartment_silo_v1`](../../../configs/model_types/compartment_silo_v1.json), implementation `throughput`, component model `silo_bank`.
- **Kết nối plant** `SP-401A.outlet → SL-401.inlet_a` (material), `SP-401B.outlet → SL-401.inlet_b` (material), `SL-401.outlet_a → FD-501.inlet` (material), `SL-401.outlet_b → FD-502.inlet` (material).
- **Tham số asset** xem cấu hình plant.
- **Số kênh gắn asset** 16 (alarm 9, operating 7).
- **Tag vận hành tiêu biểu** `SL-401.level_sensor.signal_quality`, `SL-401.cell_A.measured_level_fraction` (%), `SL-401.cell_B.measured_level_fraction` (%), `SL-401.cell_A.level_high_switch`, `SL-401.cell_A.level_low_switch`.
- **Ca tác động trực tiếp** [`cement_silo_gate_blockage`](../../../configs/scenarios/cement_silo_gate_blockage.json), [`cement_silo_level_loss`](../../../configs/scenarios/cement_silo_level_loss.json).

## Z04 L01

### FD-501

- **Định danh** `FD-501`, [`belt_weigh_feeder_v1`](../../../configs/model_types/belt_weigh_feeder_v1.json), implementation `throughput`, component model `weigh_feeder`.
- **Kết nối plant** `SL-401.outlet_a → FD-501.inlet` (material), `FD-501.outlet → PK-501.inlet` (material).
- **Tham số asset** `capacity_tph=34`, `belt_speed_m_s=0.4`.
- **Số kênh gắn asset** 8 (alarm 2, operating 6).
- **Tag vận hành tiêu biểu** `FD-501.feeder_drive.current_a` (A), `FD-501.outlet_tph` (t/h), `FD-501.feeder_drive.speed_m_s` (m/s), `FD-501.load_cell.signal_quality`, `FD-501.run_feedback`.
- **Ca tác động trực tiếp** [`bag_feeder_jam`](../../../configs/scenarios/bag_feeder_jam.json).

### PK-501

- **Định danh** `PK-501`, [`rotary_bag_packer_v1`](../../../configs/model_types/rotary_bag_packer_v1.json), implementation `throughput`, component model `bag_packer`.
- **Kết nối plant** `FD-501.outlet → PK-501.inlet` (material), `PK-501.outlet → BC-501.inlet` (material).
- **Tham số asset** `capacity_tph=38`, `bag_mass_kg=50`.
- **Số kênh gắn asset** 11 (alarm 3, operating 8).
- **Tag vận hành tiêu biểu** `PK-501.rotor_drive.current_a` (A), `PK-501.rotor.speed_rpm` (rpm), `PK-501.checkweigher.bag_weight_kg` (kg), `PK-501.fault_feedback`, `PK-501.run_feedback`.
- **Ca tác động trực tiếp** [`bag_packer_jam`](../../../configs/scenarios/bag_packer_jam.json).

### BC-501

- **Định danh** `BC-501`, [`bag_conveyor_v1`](../../../configs/model_types/bag_conveyor_v1.json), implementation `throughput`, component model `bag_conveyor`.
- **Kết nối plant** `PK-501.outlet → BC-501.inlet` (material), `BC-501.outlet → LD-501.inlet` (material).
- **Tham số asset** `capacity_tph=40`, `belt_speed_m_s=0.75`.
- **Số kênh gắn asset** 14 (alarm 6, operating 8).
- **Tag vận hành tiêu biểu** `BC-501.drive.current_a` (A), `BC-501.drive_pulley.speed_m_s` (m/s), `BC-501.discharge.bags_count` (bao), `BC-501.bearing.temperature_c` (°C), `BC-501.bearing.vibration_mm_s` (mm/s).
- **Ca tác động trực tiếp** [`bag_conveyor_trip`](../../../configs/scenarios/bag_conveyor_trip.json), [`bc501_belt_slip_ramp`](../../../configs/scenarios/bc501_belt_slip_ramp.json).

### LD-501

- **Định danh** `LD-501`, [`truck_bag_loader_v1`](../../../configs/model_types/truck_bag_loader_v1.json), implementation `throughput`, component model `finish_drive`.
- **Kết nối plant** `BC-501.outlet → LD-501.inlet` (material).
- **Tham số asset** `capacity_tph=38`, `motor_current_a=24`.
- **Số kênh gắn asset** 11 (alarm 5, operating 6).
- **Tag vận hành tiêu biểu** `LD-501.discharge.loaded_bags_count` (bao), `LD-501.bearing.temperature_c` (°C), `LD-501.drive.current_a` (A), `LD-501.bearing.vibration_mm_s` (mm/s), `LD-501.run_feedback`.
- **Ca tác động trực tiếp** [`bag_loader_stop`](../../../configs/scenarios/bag_loader_stop.json).

## Z04 L02

### FD-502

- **Định danh** `FD-502`, [`belt_weigh_feeder_v1`](../../../configs/model_types/belt_weigh_feeder_v1.json), implementation `throughput`, component model `weigh_feeder`.
- **Kết nối plant** `SL-401.outlet_b → FD-502.inlet` (material), `FD-502.outlet → SP-502.inlet` (material).
- **Tham số asset** `capacity_tph=33`, `belt_speed_m_s=0.4`.
- **Số kênh gắn asset** 8 (alarm 2, operating 6).
- **Tag vận hành tiêu biểu** `FD-502.feeder_drive.current_a` (A), `FD-502.outlet_tph` (t/h), `FD-502.feeder_drive.speed_m_s` (m/s), `FD-502.load_cell.signal_quality`, `FD-502.run_feedback`.
- **Ca tác động trực tiếp** [`bulk_feeder_jam`](../../../configs/scenarios/bulk_feeder_jam.json).

### SP-502

- **Định danh** `SP-502`, [`bulk_loading_spout_v1`](../../../configs/model_types/bulk_loading_spout_v1.json), implementation `throughput`, component model `bulk_spout`.
- **Kết nối plant** `FD-502.outlet → SP-502.inlet` (material), `SP-502.outlet → WS-502.inlet` (material).
- **Tham số asset** `capacity_tph=37`.
- **Số kênh gắn asset** 2 (operating 2).
- **Tag vận hành tiêu biểu** `SP-502.run_feedback`, `SP-502.trip_feedback`.
- **Ca tác động trực tiếp** [`bulk_loading_stop`](../../../configs/scenarios/bulk_loading_stop.json).

### WS-502

- **Định danh** `WS-502`, [`truck_scale_v1`](../../../configs/model_types/truck_scale_v1.json), implementation `throughput`, component model `truck_scale`.
- **Kết nối plant** `SP-502.outlet → WS-502.inlet` (material).
- **Tham số asset** `capacity_tph=37`, `truck_target_t=28`, `exchange_s=120`.
- **Số kênh gắn asset** 5 (alarm 3, operating 2).
- **Tag vận hành tiêu biểu** `WS-502.truck_net_t` (t), `WS-502.load_cell.signal_quality`.
- **Ca tác động trực tiếp** [`truck_scale_signal_loss`](../../../configs/scenarios/truck_scale_signal_loss.json).
