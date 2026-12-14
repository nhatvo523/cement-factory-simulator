# Thiết kế UI Explorer cho mô phỏng công nghiệp

Tài liệu mô tả cách [Cement Factory Explorer](../UI/Explorer.html) được tổ chức và cách áp dụng lại cho một dây chuyền khác. Explorer dùng một tệp HTML với CSS, JavaScript thuần và SVG. Có thể mở tệp trực tiếp để duyệt sơ đồ và đặc tả. Chế độ giám sát mô phỏng cần máy chủ Python vì giao diện lấy dữ liệu qua HTTP.

## Bố cục và thao tác

| Vùng | Nội dung và mục đích |
| --- | --- |
| Đầu trang | Tìm theo tên hoặc mã đối tượng và điều hướng đến sơ đồ cần xem. |
| Cột trái | Cây Nhà máy → Khu vực → Dây chuyền → Công đoạn → Thiết bị → Bộ phận. Nhấn nút cha để mở hoặc đóng nhánh. |
| Vùng giữa | Sơ đồ SVG theo đối tượng đang chọn. Có kéo, phóng to, đặt lại góc nhìn và bật/tắt các lớp luồng. |
| Cột phải | Hồ sơ kỹ thuật theo đối tượng đang chọn, gồm chức năng, quan hệ, thông số hoặc sự cố tùy cấp. |
| Cửa sổ vận hành | Khi chọn thiết bị, hiển thị giá trị đo, cảnh báo đang hoạt động và thao tác chọn lỗi mô phỏng. Trên desktop có thể kéo cửa sổ. Ở màn hình hẹp, bảng nằm trong luồng trang. |

CSS dùng biến màu trong `:root` để đồng bộ nền, chữ, đường viền và màu luồng. Giữ màu và kiểu nét riêng cho vật liệu, khí, nhiệt, hồi lưu và điều khiển. Thể hiện cảnh báo bằng chữ hoặc biểu tượng cùng màu sắc để người dùng phân biệt được trạng thái. Media query thay đổi bố cục theo chiều rộng và tùy chọn giảm chuyển động của trình duyệt được tôn trọng.

## Tổ chức mã giao diện

| Phần trong Explorer | Cách hiện thực |
| --- | --- |
| Danh mục đối tượng | `buildRegistry()` tập hợp đối tượng theo ID từ đặc tả Markdown nhúng và dữ liệu khai báo trong HTML. Các quan hệ tham chiếu dùng ID ổn định. |
| Điều hướng | `renderTree()`, `renderToolbar()` và `render()` phối hợp giữa nhánh đang mở, đối tượng được chọn và nội dung hiển thị. |
| Sơ đồ theo cấp | `graphFor()` chọn hàm dựng sơ đồ phù hợp. Mỗi sơ đồ trả về danh sách nút, cạnh và kích thước vùng vẽ. |
| Vẽ và đặt nhãn | `svgDiagram()` vẽ biểu tượng và mũi tên. `diagramRoutes()` dùng tuyến vuông góc khi phù hợp, còn `diagramLabels()` và `boundedText()` phục vụ đặt nhãn và giới hạn dòng chữ. |
| Hồ sơ kỹ thuật | `renderInspector()` tạo nội dung theo loại đối tượng. Bộ hiển thị Markdown xử lý các phần đặc tả nhúng và giới hạn kiểu liên kết được phép. |
| Dữ liệu và cảnh báo | `loadOperation()` lấy dữ liệu, `refreshSimulation()` cập nhật trạng thái nút và cửa sổ, `updateReadingRows()` giữ hàng theo mã tag. |

Cây điều hướng thể hiện **cấu trúc phân cấp**. Cạnh SVG thể hiện **quan hệ công nghệ**. Hai cấu trúc này dùng chung mã đối tượng, ví dụ một silo có một hồ sơ thiết bị và có thể xuất hiện trong sơ đồ của nhiều tuyến.

## Hợp đồng với backend Python

[Máy chủ](../src/factory_sim/server.py) phục vụ Explorer tại `/`. Trình duyệt gọi `POST /api/live-operation` khoảng mỗi giây khi chạy qua HTTP. Yêu cầu gửi `session`, `faults` và `reset`. Phản hồi gồm ID phiên, khung dữ liệu hiện tại và danh mục tag.

- Lọc tag theo `device_id` để hiện thông số của đúng thiết bị. Lấy nhãn, đơn vị và độ phân giải từ danh mục. Giữ mã tag làm khóa cập nhật hàng.
- Dùng dữ liệu công bố cho số đo và cảnh báo. Phản hồi chạy và phản hồi dừng do bảo vệ quyết định trạng thái hiển thị của thiết bị.
- Gửi mã lỗi đã chọn khi người dùng áp dụng lỗi. Khi đặt lại, yêu cầu máy chủ khởi tạo phiên mới và cập nhật giao diện theo phiên trả về.
- Phân biệt lỗi kết nối, yêu cầu bị từ chối và lỗi xử lý. Với tệp mở trực tiếp, hiện hướng dẫn mở qua máy chủ để xem số đo live.

## Cách tái sử dụng

1. **Lập danh mục và quan hệ.** Khai báo mỗi đối tượng bằng ID, tên, cấp và ID cha. Khai báo riêng các cạnh với mã nguồn, đích, loại luồng và nhãn. Ví dụ đường bột liệu từ `SP-201` đến `SL-301` là cạnh vật liệu, còn đường từ `SP-201` về `RM-201` là cạnh hồi lưu.
2. **Dựng một lát cắt hoàn chỉnh trước.** Chọn một khu vực và một dây chuyền có vài thiết bị. Thay sơ đồ, biểu tượng, hồ sơ kỹ thuật và bộ lọc theo tag. Thử duyệt từ tổng quan đến một thiết bị trước khi mở rộng.
3. **Nối nguồn dữ liệu mới.** Giữ cấu trúc trạng thái giao diện. Thay hàm gọi API hoặc chuẩn hóa phản hồi của API mới về danh mục tag và khung dữ liệu mà cửa sổ vận hành cần.
4. **Kiểm tra khi mở rộng.** Kiểm tra thiết bị dùng chung, mũi tên và nhãn trên sơ đồ, đường cuộn và cửa sổ trên màn hình hẹp. Với dữ liệu live, thử giá trị bằng 0, cảnh báo bật/tắt, mất kết nối, chèn lỗi và đặt lại phiên. Kiểm tra mã tag và đơn vị luôn đúng khi chuyển thiết bị.

Với dự án nhỏ, có thể giữ cách đóng gói một tệp như Explorer hiện tại. Khi sơ đồ hoặc API lớn dần, có thể tách CSS, dữ liệu topology, bộ vẽ SVG và phần gọi API thành các module riêng. Đây là hướng tái sử dụng, mã Explorer hiện tại vẫn tổ chức trong một tệp HTML.
