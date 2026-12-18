# Custom P&ID SVG Symbols — Cement Factory 02 (Edge 02)

Thư mục này lưu trữ **13 tệp SVG nguồn** của các `custom_symbols` được thiết kế bổ sung cho 8 sơ đồ P&ID Canvas v2 của nhà máy xi măng **Factory 02** trên **Edge 02** (`http://localhost:8083`).

Các thiết bị tiêu chuẩn phổ thông (băng tải, silo, quạt công nghiệp, lọc bụi, cảm biến ISA, động cơ, van...) sử dụng trực tiếp thư viện symbol có sẵn của Edge 02; **13 symbol dưới đây** là các thiết bị đặc thù công nghệ xi măng chưa có sẵn trong thư viện mặc định.

---

## 1. Quy ước đồ họa & Tích hợp Edge 02

- **Phong cách (`factorix_light`)**:
  - Nét chính (`stroke`): `#111B37`, `stroke-width="2.2"`, `stroke-linecap="round"`, `stroke-linejoin="round"`.
  - Nền thân thiết bị (`body fill`): `#F9FAFD`.
  - Vùng nhấn (`accent fill`): `rgba(42, 130, 231, 0.26)`.
  - Chi tiết động / mũi tên / dòng khí (`accent stroke`): `#2A82E7` (riêng tháp trao đổi nhiệt `PH-301` phân màu dòng khí nóng `#0284C7` ngược chiều với dòng bột liệu `#D97706`).
- **Nhúng vào Edge 02 Canvas v2**:
  - Vì schema `custom_symbols` của Edge 02 yêu cầu `image_data` dạng ảnh bitmap (`data:image/png;base64,...`, tối đa `512×512 px`), các tệp `.svg` trong thư mục này được rasterize ở tỷ lệ `2×` (tối đa `512 px`) để nhúng vào trường `document.custom_symbols` của các dashboard P&ID.

---

## 2. Danh mục tổng hợp 13 Custom Symbols

| # | Custom Symbol ID (Edge 02) | Tên thiết bị | Tệp SVG | `viewBox` | PNG 2× (Edge 02) | Tuyến P&ID sử dụng |
|---|---|---|---|---|---|---|
| 1 | `cs_crusher_rotor` | Rotor Crusher (`CR-101`) | [cs_crusher_rotor.svg](./cs_crusher_rotor.svg) | `0 0 110 100` | `220×200` | `Z01-L01` |
| 2 | `cs_stockpile_covered` | Covered Stockpile (`ST-101`) | [cs_stockpile_covered.svg](./cs_stockpile_covered.svg) | `0 0 140 80` | `280×160` | `Z01-L01` |
| 3 | `cs_reclaimer_bridge` | Bridge Scraper Reclaimer (`RC-101`) | [cs_reclaimer_bridge.svg](./cs_reclaimer_bridge.svg) | `0 0 180 100` | `360×200` | `Z01-L01` |
| 4 | `cs_belt_weigh_feeder` | Belt Weigh Feeder (`WF-201`, `KF-301`, `WF-401A/B`, `FD-501`, `FD-502`) | [cs_belt_weigh_feeder.svg](./cs_belt_weigh_feeder.svg) | `0 0 180 86` | `360×172` | `Z01-L02`, `Z02-L01`, `Z03-L01`, `Z03-L02`, `Z04-L01`, `Z04-L02` |
| 5 | `cs_mill_grinding` | Vertical / Finish Grinding Mill (`RM-201`, `CM-401A/B`) | [cs_mill_grinding.svg](./cs_mill_grinding.svg) | `0 0 120 110` | `240×220` | `Z01-L02`, `Z03-L01`, `Z03-L02` |
| 6 | `cs_cyclone_preheater` | 4-Stage Cyclone Preheater (`PH-301`) | [cs_cyclone_preheater.svg](./cs_cyclone_preheater.svg) | `0 0 160 240` | `320×480` | `Z02-L01` |
| 7 | `cs_precalciner` | Precalciner Chamber (`PC-301`) | [cs_precalciner.svg](./cs_precalciner.svg) | `0 0 120 110` | `240×220` | `Z02-L01` |
| 8 | `cs_kiln_rotary` | Rotary Kiln (`KL-301`) | [cs_kiln_rotary.svg](./cs_kiln_rotary.svg) | `0 0 220 80` | `440×160` | `Z02-L01` |
| 9 | `cs_cooler_grate` | Clinker Grate Cooler (`CL-301`) | [cs_cooler_grate.svg](./cs_cooler_grate.svg) | `0 0 140 100` | `280×200` | `Z02-L01` |
| 10 | `cs_bag_packer_rotary` | Rotary Bag Packer (`PK-501`) | [cs_bag_packer_rotary.svg](./cs_bag_packer_rotary.svg) | `0 0 100 120` | `200×240` | `Z04-L01` |
| 11 | `cs_bag_loader_station` | Bag Loading Station (`LD-501`) | [cs_bag_loader_station.svg](./cs_bag_loader_station.svg) | `0 0 120 80` | `240×160` | `Z04-L01` |
| 12 | `cs_bulk_loading_spout` | Bulk Loading Spout (`SP-502`) | [cs_bulk_loading_spout.svg](./cs_bulk_loading_spout.svg) | `0 0 90 100` | `180×200` | `Z04-L02` |
| 13 | `cs_truck_scale` | Truck Scale Weighbridge (`WS-502`) | [cs_truck_scale.svg](./cs_truck_scale.svg) | `0 0 140 90` | `280×180` | `Z04-L02` |

---

## 3. Mô tả chi tiết từng Custom Symbol

### Z01-L01 · Crushing & Storage

1. **`cs_crusher_rotor` — Rotor Crusher (`CR-101`)** · [cs_crusher_rotor.svg](./cs_crusher_rotor.svg)
   - **Hình học**: Buồng đập hình thang ngược (cửa nạp rộng phía trên, cửa xả thu hẹp phía dưới), 2 vách ngăn buồng đập và rotor búa tròn tâm xanh ở giữa.
   - **Ứng dụng**: Máy đập búa đá vôi sơ cấp `CR-101`.

2. **`cs_stockpile_covered` — Covered Stockpile (`ST-101`)** · [cs_stockpile_covered.svg](./cs_stockpile_covered.svg)
   - **Hình học**: Đống đá vôi hình tam giác trên nền phẳng, phủ phía trên bằng đường nét đứt biểu thị mái che kho đồng nhất.
   - **Ứng dụng**: Kho chứa & đồng nhất đá vôi có mái che `ST-101`.

3. **`cs_reclaimer_bridge` — Bridge Scraper Reclaimer (`RC-101`)** · [cs_reclaimer_bridge.svg](./cs_reclaimer_bridge.svg)
   - **Hình học**: Dầm cầu giàn thép chạy trên 2 ray bánh xe hai bên, bừa cào tam giác ở giữa và xích gạt ngang phía dưới.
   - **Ứng dụng**: Máy đánh đống / cào liệu kiểu cầu `RC-101`.

---

### Z01-L02, Z02-L01, Z03 & Z04 · Cấp liệu định lượng & Nghiền

4. **`cs_belt_weigh_feeder` — Belt Weigh Feeder** · [cs_belt_weigh_feeder.svg](./cs_belt_weigh_feeder.svg)
   - **Hình học**: Băng tải cấp liệu bo tròn hai đầu (2 tang trống dẫn động/bị động), đường trục băng nét đứt và cụm loadcell cân tích hợp ngay bên dưới băng.
   - **Ứng dụng**: Dùng chung cho 6 thiết bị cấp liệu định lượng toàn nhà máy (`WF-201`, `KF-301`, `WF-401A`, `WF-401B`, `FD-501`, `FD-502`).

5. **`cs_mill_grinding` — Vertical / Finish Grinding Mill (ISO X8086)** · [cs_mill_grinding.svg](./cs_mill_grinding.svg)
   - **Hình học**: Thân máy nghiền hình thang cân theo quy ước ISO 10628-2 (X8086), hai con lăn nghiền nghiêng đối xứng tì lên bàn nghiền ngang phía dưới.
   - **Ứng dụng**: Máy nghiền liệu đứng `RM-201` (`Z01-L02`) và hai máy nghiền xi măng `CM-401A` (`Z03-L01`), `CM-401B` (`Z03-L02`).

---

### Z02-L01 · Kiln Line

6. **`cs_cyclone_preheater` — 4-Stage Cyclone Preheater (`PH-301`)** · [cs_cyclone_preheater.svg](./cs_cyclone_preheater.svg)
   - **Hình học**: Khung tháp trao đổi nhiệt gồm **4 bình cyclone bố trí sole 4 tầng** (`C4` trên-trái, `C3` giữa-trên-phải, `C2` giữa-dưới-trái, `C1` dưới-phải) theo hình học ISO X2618 có vòng xoáy tách bụi bên trong.
   - **Dòng công nghệ ngược chiều**:
     - Đường khí nóng đi lên (màu xanh dương `#0284C7`): đáy tháp → `C1` → `C2` → `C3` → `C4` → đỉnh trái.
     - Đường bột liệu đi xuống qua ống đổ liệu dipleg (màu cam `#D97706`): đỉnh phải → `C4` → `C3` → `C2` → `C1` → đáy phải.
   - **Ứng dụng**: Tháp trao đổi nhiệt 4 tầng `PH-301`.

7. **`cs_precalciner` — Precalciner Chamber (`PC-301`)** · [cs_precalciner.svg](./cs_precalciner.svg)
   - **Hình học**: Buồng phản ứng đứng bo góc, mặt bích đáy và biểu tượng ngọn lửa đốt phân hủy đá vôi ở tâm buồng.
   - **Ứng dụng**: Buồng phân hủy `PC-301`.

8. **`cs_kiln_rotary` — Rotary Kiln (`KL-301`)** · [cs_kiln_rotary.svg](./cs_kiln_rotary.svg)
   - **Hình học**: Thân lò ống trụ nằm ngang, 2 vành băng đa đỡ lò + vành răng truyền động, vùng nung (burning zone) với ngọn lửa vòi đốt chính phía đầu ra bên phải.
   - **Ứng dụng**: Lò nung quay `KL-301`.

9. **`cs_cooler_grate` — Clinker Grate Cooler (`CL-301`)** · [cs_cooler_grate.svg](./cs_cooler_grate.svg)
   - **Hình học**: Buồng làm nguội hình chữ nhật có sàn ghi đục khe ngang phía dưới và 3 mũi tên luồng gió thổi xuyên lớp clinker hướng lên trên.
   - **Ứng dụng**: Máy làm nguội clinker kiểu ghi `CL-301`.

---

### Z04-L01 & Z04-L02 · Bag Packing & Bulk Loading

10. **`cs_bag_packer_rotary` — Rotary Bag Packer (`PK-501`)** · [cs_bag_packer_rotary.svg](./cs_bag_packer_rotary.svg)
    - **Hình học**: Khung máy đóng bao quay thẳng đứng gồm 2 cụm phễu + vòi đóng bao đại diện và mũi tên chỉ chiều xả bao phía dưới.
    - **Ứng dụng**: Máy đóng bao quay `PK-501`.

11. **`cs_bag_loader_station` — Bag Loading Station (`LD-501`)** · [cs_bag_loader_station.svg](./cs_bag_loader_station.svg)
    - **Hình học**: Trạm xuất bao có hình bao xi măng đã đóng và mũi tên chỉ hướng chuyển bao ra xe tải.
    - **Ứng dụng**: Trạm xuất bao lên xe `LD-501`.

12. **`cs_bulk_loading_spout` — Bulk Loading Spout (`SP-502`)** · [cs_bulk_loading_spout.svg](./cs_bulk_loading_spout.svg)
    - **Hình học**: Mặt bích nối trên, ống lồng mềm xếp tầng (telescopic bellow), ch chụp hút bụi hình nón đáy và mũi tên xả xi măng rời thẳng đứng xuống cửa nạp xe bồn.
    - **Ứng dụng**: Vòi xuất xi măng rời `SP-502`.

13. **`cs_truck_scale` — Truck Scale Weighbridge (`WS-502`)** · [cs_truck_scale.svg](./cs_truck_scale.svg)
    - **Hình học**: Xe bồn xi măng có nắp nạp phía trên đỗ trên bàn cân cầu phẳng, 2 gối đỡ chân cầu cân hai đầu và cảm biến loadcell tích hợp ở giữa gầm bàn cân.
    - **Ứng dụng**: Hệ thống cầu cân xe bồn xuất rời `WS-502`.
