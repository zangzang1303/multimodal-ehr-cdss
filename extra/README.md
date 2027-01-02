# Thí nghiệm che giờ khám

Bộ khử định danh che ngày khám nhưng để lại giờ. Đa số ca COPD có giờ 00:00, nên mô hình đọc ghi chú có thể đoán ra COPD từ giờ khám. Thư mục này chứa kết quả khi thay giờ khám bằng một ký hiệu chung rồi train lại.

**Đây là phân tích bổ sung, làm sau khi đã xem kết quả chính.** Các số ở đây không nằm trong `results/registry.json` và không thay thế kết quả gốc.

| File | Nội dung |
|---|---|
| `buoc1_rq1_che_gio.ipynb` | Notebook Colab chạy lại RQ1 |
| `buoc2_cv_rq2_che_gio.ipynb` | Notebook Colab chạy lại kiểm định chéo, RQ2 và chia theo thời gian |
| `rq1_che_gio/`, `buoc2_che_gio/` | File dự đoán |
| `tong_hop_che_gio.py` | Tính lại toàn bộ số từ các file dự đoán, không train |
| `ket_qua_che_gio.json`, `bang_che_gio.tex` | Kết quả của script trên |

Chạy lại từ thư mục gốc của dự án (cần `numpy`):

    .venv/bin/python extra/tong_hop_che_gio.py

Hai notebook cần file `data_che_gio.zip`. File này không có trên git vì nhóm không đưa dữ liệu lên git, hãy hỏi TV3. File được tạo từ bản dựng lại, và ngày 02/01/2027 đã đối chiếu với dữ liệu gốc: ghi chú giống hệt, WBC và CRP chỉ lệch do làm tròn (cỡ 1e-15).

`doi_chung_colab/` là kết quả chạy lại RQ1 trên Colab với dữ liệu gốc chưa che giờ. Cross-attention đạt 0,956, BERT-FT đạt 0,952 (seed 42 đạt 0,877). Khi che giờ từ chính dữ liệu gốc rồi train lại RQ1, AUROC từng seed lệch dưới 0,0002 so với `rq1_che_gio/`.
