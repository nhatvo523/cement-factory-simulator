# Sơ đồ bổ sung

**Hình 3.2. Trình tự xử lý một yêu cầu trong phiên mô phỏng trực tiếp.** Máy chủ tính tới thời điểm yêu cầu rồi đưa sự cố mới vào lịch. Sự kiện có độ lệch thời gian bằng 0 tác động từ bước kế tiếp.

```mermaid
sequenceDiagram
    participant U as Explorer
    participant H as ExplorerHandler
    participant L as LiveOperation
    participant S as simulate và public_frames
    U->>H: POST session, faults, reset
    H->>L: Tạo hoặc truy xuất phiên trong bộ nhớ
    L->>S: Tính đến thời điểm yêu cầu
    S-->>L: Khung số đo hiện tại
    L->>L: Lập lịch sự cố và độ lệch thời gian
    L-->>H: Khung số đo và danh mục
    H-->>U: Phiên, khung số đo và danh mục
```

**Hình 4.1. Chuyển tuyến khí sấy của máy nghiền liệu RM-201.** Theo `KilnRawMillCoupling.route_gas`. Mất khí lò có thể đưa mọi trạng thái có khí về NO_KILN_GAS.

```mermaid
stateDiagram-v2
    [*] --> DRYING
    DRYING --> TO_BYPASS: Máy nghiền chưa sẵn sàng hoặc xác nhận dừng
    TO_BYPASS --> BYPASS: Cửa điều tiết hết hành trình
    BYPASS --> TO_DRYING: Máy nghiền chạy ổn định và khí đủ nóng
    TO_DRYING --> DRYING: Hết hành trình về tuyến sấy
    TO_DRYING --> TO_BYPASS: Mất điều kiện hoặc khí quá lạnh
    DRYING --> NO_KILN_GAS: Lò dừng
    TO_BYPASS --> NO_KILN_GAS: Lò dừng
    BYPASS --> NO_KILN_GAS: Lò dừng
    TO_DRYING --> NO_KILN_GAS: Lò dừng
    NO_KILN_GAS --> DRYING: Lò hoạt động lại
```

**Hình 4.2. Trình tự tính toán trong một bước mô phỏng.** Lượng tồn đầu bước giới hạn lượng vật liệu có thể rút trong bước đang xét.

```mermaid
flowchart TD
    A["Lượng tồn và trạng thái đầu bước"] --> B["Thực hiện sự kiện và cập nhật tham số"]
    B --> C["Xác định khả năng cấp và tiếp nhận"]
    C --> D["Tính dòng vật liệu, biến đổi và hồi lưu"]
    D --> E["Cập nhật lượng vật liệu vào, ra và tồn kho"]
    E --> F["Kiểm tra cân bằng chất khô và nước"]
    F --> G["Lập bản ghi trạng thái cuối bước"]
    G --> A
```
