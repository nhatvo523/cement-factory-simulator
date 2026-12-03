# Tái tạo báo cáo kỹ thuật

Nguồn nội dung là [Markdown Final](../Cement_Factory_Simulator_V1_Technical_Report_Final.md). [Tài nguyên](../assets_final/) gồm SVG, PNG in và bằng chứng gốc. Dùng thư mục đầu ra riêng khi thử dựng để tránh ghi đè bộ chính thức.

## Word và PDF

Cần Python với `python-docx==1.2.0` và `pypdf==7.2.0`, LibreOffice Writer và Math, Times New Roman cùng `pdftotext` của Poppler. Các lệnh ví dụ chạy từ thư mục gốc của repository. Thêm LibreOffice và Poppler vào PATH hoặc gọi bằng đường dẫn đầy đủ.

```powershell
python -m pip install python-docx==1.2.0 pypdf==7.2.0
$out = Join-Path $env:TEMP 'cement-report-build'
$name = 'Cement_Factory_Simulator_V1_Technical_Report_Final'
python docs/technical_report/tools/build_report.py $out
soffice --headless --convert-to pdf --outdir $out "$out/$name.docx"
pdftotext -layout "$out/$name.pdf" "$out/report.txt"
python docs/technical_report/tools/update_index.py $out
python docs/technical_report/tools/build_report.py $out
soffice --headless --convert-to pdf --outdir $out "$out/$name.docx"
pdftotext -bbox "$out/$name.pdf" "$out/reference-bbox.html"
python docs/technical_report/tools/link_pdf.py $out
```

Khi xuất PDF trong LibreOffice, chọn nén ảnh không mất dữ liệu và tắt giảm độ phân giải. Với bộ lọc `writer_pdf_Export`, các tùy chọn tương ứng là `UseLosslessCompression=true` và `ReduceImageResolution=false`.

Lượt render đầu xác định số trang của từng tiêu đề, hình và bảng. Lượt sau điền kết quả vào các trường Word và xuất PDF chính thức. Khi tự thay đổi bố cục trong Word, cập nhật lại các trường mục lục và danh mục trước khi xuất.

## Sơ đồ

Chạy với Python và Microsoft Edge trên Windows.

```powershell
$out = Join-Path $env:TEMP 'cement-report-diagrams'
python docs/technical_report/tools/generate_samples.py $out
powershell -ExecutionPolicy Bypass -File docs/technical_report/tools/render_samples.ps1 -InputDir $out
python docs/technical_report/tools/verify_topology.py
```

Đầu ra `Hinh_2.3.*` tương ứng `z02.*` và `Hinh_3.1.*` tương ứng `architecture.*` trong tài nguyên chính thức. Tùy chọn `-BaselineDir` cho phép tạo ảnh trước/sau nếu có thư mục nguồn đối chiếu. Các script tạo ảnh và kiểm tra topology có thể chạy mà không khởi động simulator.
