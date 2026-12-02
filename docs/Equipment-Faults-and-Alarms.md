# Lỗi chèn, dừng bảo vệ và cảnh báo theo thiết bị

Cement Factory Simulator V1 · Kiểm kê ngày 02/12/2026.

Mô hình có **33 thiết bị**, **67 kịch bản chèn lỗi** và **1 kịch bản cơ sở**. Catalog có **207 cảnh báo** theo ngưỡng hoặc chất lượng tín hiệu, cùng **28 thiết bị có tín hiệu Phản hồi trip**. Trong lượt kiểm tra ở bước 1 giây, **35/35 ca phát sinh trip** đều công bố phản hồi trip chậm nhất ở bước kế tiếp. Cửa sổ kiểm tra kéo dài đến 10 phút sau sự kiện chèn lỗi cuối cùng, trong giới hạn thời lượng từng kịch bản.

**L/LL** là thấp/rất thấp, **H/HH** là cao/rất cao, **BAD** là tín hiệu đo không hợp lệ. Cột **Ca gây trip** ghi kết quả theo mức lỗi của kịch bản hiện có. Dấu **—** nghĩa là lượt kiểm tra chưa ghi nhận trip ở thiết bị đó. Cột **Cảnh báo khác** ghi cấu hình; điều kiện kích hoạt còn phụ thuộc ngưỡng, thời gian duy trì, chế độ chạy và chất lượng tín hiệu.

## Z01 — Chuẩn bị nguyên liệu và nghiền liệu

| Thiết bị | Lỗi hoặc thao tác chèn | Ca gây trip | Cảnh báo khác |
|---|---|---|---|
| **CR-101** Máy đập | Dừng máy, kẹt rotor, mòn bộ phận đập, ma sát ổ trục, mất làm mát motor, mất áp dầu, mất tín hiệu rung | Ca `crusher_stop`, kẹt rotor, quá nhiệt cuộn dây hoặc ổ trục, mất áp dầu kéo dài | Nhiệt cuộn dây và hai ổ trục H/HH, dòng H, rung H/HH, áp dầu L/LL, tín hiệu rung BAD |
| **BC-101** Băng tải nguyên liệu | Lệch băng, trượt băng, tắc máng xả, mất tín hiệu cân băng | Lệch băng kéo dài | Dòng H, cân băng BAD |
| **ST-101** Kho nguyên liệu | Báo mức cao giả, hỏng truyền động máy rải | — | Mức L/LL/H/HH |
| **RC-101** Máy cào thu hồi | Kẹt xích cào, kẹt cơ cấu di chuyển cầu, mất tín hiệu encoder | Kẹt xích hoặc kẹt cầu kéo dài | Dòng xích cào H, encoder BAD |
| **BN-101** Phễu liệu | Mất tín hiệu mức, tắc cửa xả | — | Mức L/LL/H/HH, tín hiệu mức BAD |
| **WF-201** Cân cấp liệu | Kẹt truyền động, cân báo cao lệch, mất tín hiệu cân | Kẹt hoàn toàn hoặc mất tín hiệu cân | Dòng H, cân BAD |
| **RM-201** Máy nghiền liệu | Mất áp thủy lực, mất cân bằng con lăn, mòn con lăn, mất tín hiệu rung | Mất thủy lực hoàn toàn hoặc mất cân bằng kéo dài | Nhiệt khí vào/ra L/H, nhiệt ổ trục H/HH, dòng H, rung H/HH, áp thủy lực và chênh áp nghiền L/H, tín hiệu rung BAD |
| **SP-201** Máy phân ly | Giảm tốc, trip truyền động | Trip truyền động | Dòng H |
| **FN-201** Quạt nghiền liệu | Quá nhiệt ổ trục, kẹt damper ở vị trí mở thấp, suy giảm cánh quạt, giảm lưu lượng khí | Nhiệt ổ trục đạt ngưỡng bảo vệ | Nhiệt ổ trục H/HH, dòng H, rung H/HH |

## Z02 — Nung và làm nguội clinker

| Thiết bị | Lỗi hoặc thao tác chèn | Ca gây trip | Cảnh báo khác |
|---|---|---|---|
| **SL-301** Silo bột liệu | Mất tín hiệu mức, tắc cửa xả | — | Mức L/LL/H/HH |
| **KF-301** Cân cấp lò | Đặt năng lực cấp về 0, kẹt truyền động | Kẹt truyền động | Lưu lượng cấp L/H, dòng H/HH |
| **PH-301** Tháp tiền gia nhiệt | Tắc cyclone | — | Nhiệt đầu ra L/H/HH, nhiệt khí và áp suất từng tầng cyclone L/H/HH |
| **PC-301** Buồng tiền nung | Mất nhiên liệu đầu đốt | Mất nhiên liệu hoàn toàn | Áp suất cửa ra và chênh áp buồng H/HH, lưu lượng gió ba L/LL, nhiệt đầu ra và nhiệt gió ba L/H/HH |
| **KL-301** Lò quay | Trip truyền động, mất nhiên liệu đầu đốt chính | Trip truyền động hoặc mất nhiên liệu hoàn toàn | Nhiệt khí vào L/H/HH, dòng truyền động H/HH |
| **CL-301** Máy làm nguội | Mất gió làm mát, kẹt ghi | Kẹt ghi | Nhiệt clinker ra H/HH, tốc độ ghi L/H, áp suất dưới ghi L/H/HH |
| **SL-302** Silo clinker | Mất tín hiệu mức, tắc cửa xả | — | Mức L/LL/H/HH |
| **CF-301** Quạt hút hệ nung | Suy giảm cánh quạt, trip truyền động | Trip truyền động | Nhiệt ổ trục H/HH, áp suất cửa hút L/H/HH, dòng H/HH |

## Z03 — Nghiền xi măng

Cấu hình dưới đây áp dụng cho từng thiết bị của cả hai tuyến A và B. Mỗi tuyến có kịch bản chèn lỗi riêng.

| Thiết bị | Lỗi chèn | Ca gây trip | Cảnh báo khác trên mỗi thiết bị |
|---|---|---|---|
| **WF-401A/B** Cân phối liệu | Kẹt truyền động cân | Kẹt hoàn toàn | Dòng H, cân BAD |
| **CM-401A/B** Máy nghiền xi măng | Mất khả dụng truyền động, mòn cơ khí | Mất khả dụng truyền động | Dòng và công suất H, nhiệt khí ra L/H/HH, nhiệt ổ trục và rung H/HH, áp dầu L/LL, chênh áp L/H/HH |
| **SP-401A/B** Máy phân ly | Trip truyền động, suy giảm hiệu suất theo từng nấc | Trip truyền động. Ca suy giảm vẫn chạy. | Tốc độ L/H, dòng H, chênh áp L/H/HH |
| **FN-401A/B** Quạt nghiền xi măng | Trip truyền động | Trip truyền động | Dòng và công suất H, áp suất cửa hút L/H, rung và nhiệt ổ trục H/HH |

## Z04 — Đóng bao và xuất hàng

SL-401 dùng chung giữa Z03 và Z04, được tính một lần ở đây.

| Thiết bị | Lỗi chèn | Ca gây trip hoặc khóa tuyến | Cảnh báo khác |
|---|---|---|---|
| **SL-401** Silo xi măng | Mất tín hiệu mức, khóa cửa xả | — | Mức L/LL/H/HH riêng cho ô A/B, tín hiệu mức BAD |
| **FD-501** Cấp máy đóng bao | Kẹt truyền động | Kẹt hoàn toàn | Dòng H, cân BAD |
| **PK-501** Máy đóng bao | Kẹt đầu đóng bao | Kẹt đầu đóng bao | Dòng rotor H, khối lượng bao L/H |
| **BC-501** Băng tải bao | Trip băng, trượt băng tăng theo từng nấc | Trip băng. Ca trượt băng làm giảm năng lực. | Dòng H, tốc độ băng L, nhiệt ổ trục và rung H/HH |
| **LD-501** Máy xếp bao | Mất khả dụng truyền động | Mất khả dụng truyền động | Dòng H, nhiệt ổ trục và rung H/HH |
| **FD-502** Cấp xi măng rời | Kẹt truyền động | Kẹt hoàn toàn gây trip riêng. Mất tín hiệu WS-502 khóa nạp. | Dòng H, cân BAD |
| **SP-502** Vòi nạp xe bồn | Vòi nạp mất khả dụng | Vòi mất khả dụng gây trip riêng. Mất tín hiệu WS-502 khóa nạp. | Chưa có cảnh báo theo ngưỡng riêng |
| **WS-502** Cân xe | Mất tín hiệu load cell | Bộ giải ghi nhận trip, Explorer hiện **Mất tín hiệu cân xe**. FD-502 và SP-502 hiện **Khóa nạp xi măng rời do mất tín hiệu cân**. | Cân BAD, khối lượng hàng trên xe H/HH |

## Cách đọc trên Explorer

Cảnh báo theo ngưỡng và trip có thể xuất hiện ở hai thời điểm khác nhau. CR-101 có thể báo nhiệt cao trước khi bảo vệ tác động. Cảnh báo chỉ áp dụng khi chạy có thể tắt sau khi máy dừng. Explorer tiếp tục hiển thị **Dừng do bảo vệ (trip)** khi phản hồi trip còn bật. Thông báo riêng của WS-502 xác định nguồn lỗi đo, đồng thời hai thiết bị trên tuyến nạp hiển thị lý do khóa tuyến.

Nguồn đối chiếu gồm [danh mục tín hiệu và cảnh báo](../configs/operating_profiles/equipment_tags.json), [kịch bản chèn lỗi](../configs/scenarios), [đặc tả mô phỏng](../Specification.md) và [Explorer](../UI/Explorer.html).
