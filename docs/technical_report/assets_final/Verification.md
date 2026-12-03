# Kiểm tra tính toàn vẹn sáu sơ đồ

Đã đối chiếu bản PNG trong báo cáo trước khi thay thế, danh mục sơ đồ kỹ thuật trong thư mục `../diagrams/` và mô tả các tuyến tại Chương 2–3 của báo cáo. Danh sách dưới đây đếm nút theo đúng phạm vi từng hình, kể cả hai ô SL-401 và nút khởi tạo trong sơ đồ trạng thái.

| Hình | Nút cũ/mới | Đường có hướng cũ/mới | Nội dung đối chiếu |
| --- | ---: | ---: | --- |
| 2.1 | 13/13 | 13/13 | Bốn khu vực, kho đệm, hai nhánh A/B, khí hút và nhiệt sấy từ PH-301. |
| 2.2 | 11/11 | 11/11 | Dòng liệu CR-101 → SL-301, nhiệt từ PH-301, khí từ FN-201, hồi lưu SP-201 → RM-201. |
| 2.3 | 9/9 | 10/10 | Dòng SL-301 → SL-302, khí PH-301 → CF-301 và ba kết nối nhiệt. |
| 2.4 | 18/18 | 19/19 | Dòng clinker tách A/B, hồi lưu riêng từng tuyến, hai ô SL-401 và hai nhánh xuất hàng. |
| 2.5 | 6/6 | 11/11 | Nút khởi tạo, năm trạng thái và toàn bộ điều kiện. Chuyển trạng thái đối chiếu thêm với `KilnRawMillCoupling.route_gas`. |
| 3.1 | 8/8 | 7/7 | Từ đầu vào qua bộ giải, lớp công bố và API đến Explorer, cầu nối telemetry và hai nhánh phân phối. |

Tệp `verify_topology.py` đối chiếu SVG với danh sách nút và đường có hướng được chép độc lập từ hình cũ. Phép kiểm bao gồm nguồn, đích, kiểu nét theo nhóm quan hệ, nhãn cạnh và chú giải bảy điều kiện tại Hình 2.5. Hai giao điểm tại Hình 2.5 dùng khoảng ngắt nét để phân biệt đường giao với điểm nối. Nhãn và mã trong khối được đối chiếu trực quan trên ảnh trước/sau.

Màu xanh navy biểu thị dòng liệu chính, cam nét đứt biểu thị khí/nhiệt, xanh teal nét đứt biểu thị hồi lưu, xanh dương biểu thị dữ liệu và xám nét đứt biểu thị điều kiện chuyển trạng thái. Word và PDF dùng PNG rộng 2.000 px, tương đương ít nhất 317 ppi tại chiều rộng in 16 cm. Bản SVG giữ hình và chữ dưới dạng vector.

## Bản đồ họa trong báo cáo Final

Bộ biểu tượng Industrial Flat Vector dùng các mảng màu phẳng bên trong hình thiết bị. Hình 2.3 có tuyến liệu chính đậm hơn và đánh dấu riêng RM-201 thuộc Z01. Hình 3.1 dùng ba vùng chức năng, với biểu tượng riêng cho hai đầu của từng nhánh và ký hiệu phân phối bản tin publish/subscribe. Hình 2.5 dùng sơ đồ trạng thái với bảng điều kiện đánh số.

[Trình sinh SVG](../tools/generate_samples.py) đối chiếu sáu sơ đồ với [dữ liệu trích từ bản Final trước khi thay hình](../tools/final_topology_reference.json). Phép kiểm bổ sung so sánh nhãn nhìn thấy của từng nút, mô tả chức năng, nhãn đường nối và điều kiện chuyển trạng thái. Có thể xuống dòng hoặc thay ký tự phân cách giữa các mục trong cùng mô tả; nội dung kỹ thuật được giữ nguyên.

Chạy `python ../tools/generate_samples.py` từ thư mục này với tham số thư mục đầu ra để sinh và kiểm tra SVG, sau đó chạy `powershell -ExecutionPolicy Bypass -File ../tools/render_samples.ps1 -InputDir <thư-mục-svg>` để xuất PNG. Trong thư mục đầu ra, `Hinh_2.3` tương ứng `z02` và `Hinh_3.1` tương ứng `architecture`; bốn tên hình còn lại giữ nguyên. Có thể truyền `-BaselineDir` trỏ đến bản sao trước khi thay để sinh ảnh đối chiếu.

Bản PDF đã render 31 trang A4. Văn bản trích được khớp bản trước trên từng trang, gồm cả mục lục, danh mục hình, danh mục bảng và số trang. Đối chiếu gói Word xác nhận chỉ sáu ảnh và chiều rộng tương ứng thay đổi; bảy ảnh còn lại giữ nguyên.