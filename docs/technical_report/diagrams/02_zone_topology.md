# Sơ đồ thiết bị theo khu vực

Trích từ connections trong plant mặc định. Cạnh liền là vật liệu. Cạnh đứt mang nhãn khí, nhiệt hoặc hồi lưu.

**Hình 2.2. Thiết bị và điểm giao của Z01.**

```mermaid
flowchart TB
  CR_101["CR-101 · Máy đập"]
  BC_101["BC-101 · Băng tải"]
  ST_101["ST-101 · Kho"]
  RC_101["RC-101 · Thu hồi"]
  BN_101["BN-101 · Phễu"]
  WF_201["WF-201 · Cân"]
  RM_201["RM-201 · Nghiền–sấy"]
  SP_201["SP-201 · Phân ly"]
  FN_201["FN-201 · Quạt nghiền liệu"]
  SL_301["SL-301 · Bột liệu"]
  PH_301["PH-301 · Tháp cyclone"]
  CR_101 --> BC_101
  BC_101 --> ST_101
  ST_101 --> RC_101
  RC_101 --> BN_101
  BN_101 --> WF_201
  WF_201 --> RM_201
  RM_201 --> SP_201
  SP_201 --> SL_301
  PH_301 -. "nhiệt" .-> RM_201
  SP_201 -. "hồi lưu" .-> RM_201
  FN_201 -. "khí" .-> RM_201
```

**Hình 2.3. Dòng vật liệu, khí và nhiệt của Z02.**

```mermaid
flowchart TB
  SL_301["SL-301 · Bột liệu"]
  KF_301["KF-301 · Cân cấp lò"]
  PH_301["PH-301 · Tháp cyclone"]
  PC_301["PC-301 · Tiền nung"]
  KL_301["KL-301 · Lò quay"]
  CL_301["CL-301 · Làm nguội clinker"]
  CF_301["CF-301 · Quạt hút"]
  SL_302["SL-302 · Silo clinker"]
  RM_201["RM-201 · Nghiền–sấy"]
  SL_301 --> KF_301
  KF_301 --> PH_301
  PH_301 --> PC_301
  PC_301 --> KL_301
  KL_301 --> CL_301
  CL_301 --> SL_302
  PH_301 -. "khí" .-> CF_301
  CL_301 -. "nhiệt" .-> KL_301
  KL_301 -. "nhiệt" .-> PH_301
  PH_301 -. "nhiệt" .-> RM_201
```

**Hình 2.4. Hai vòng nghiền và tuyến xuất theo từng ô silo.**

```mermaid
flowchart TB
  SL_302["SL-302 · Silo clinker"]
  WF_401A["WF-401A"]
  CM_401A["CM-401A"]
  SP_401A["SP-401A"]
  FN_401A["FN-401A"]
  WF_401B["WF-401B"]
  CM_401B["CM-401B"]
  SP_401B["SP-401B"]
  FN_401B["FN-401B"]
  FD_501["FD-501 · Cấp bao"]
  PK_501["PK-501 · Đóng bao"]
  BC_501["BC-501 · Chuyển bao"]
  LD_501["LD-501 · Xếp bao"]
  FD_502["FD-502 · Cấp rời"]
  SP_502["SP-502 · Nạp rời"]
  WS_502["WS-502 · Cân xe"]
  CELL_A["SL-401 · Ô A"]
  CELL_B["SL-401 · Ô B"]
  SL_302 --> WF_401A
  WF_401A --> CM_401A
  CM_401A --> SP_401A
  SP_401A --> CELL_A
  SP_401A -. "hồi lưu" .-> CM_401A
  FN_401A -. "khí" .-> CM_401A
  SL_302 --> WF_401B
  WF_401B --> CM_401B
  CM_401B --> SP_401B
  SP_401B --> CELL_B
  SP_401B -. "hồi lưu" .-> CM_401B
  FN_401B -. "khí" .-> CM_401B
  CELL_A --> FD_501
  FD_501 --> PK_501
  PK_501 --> BC_501
  BC_501 --> LD_501
  CELL_B --> FD_502
  FD_502 --> SP_502
  SP_502 --> WS_502
```
