# Các chỗ cần hoàn tác sau khi có dữ liệu gốc

Ngày 02/01/2027. Mình đã rà các commit từ 29/11/2026 đến nay của hai báo cáo, cùng kịch bản, file hỏi đáp, README, giao diện và thư mục `extra/`. **Chưa có file nào trong số đó bị sửa.**

## 1. Vì sao hoàn tác

Một số câu được viết lúc nhóm tưởng đã mất dữ liệu gốc. Nay các lý do đó không còn:

| Lúc đó nghĩ | Đã kiểm tra lại |
|---|---|
| Dữ liệu gốc không còn | TV1 đã gửi. Mã SHA-256 của cả 3 file khớp `data/DATA_MANIFEST.json` |
| Kết quả che giờ chạy trên một bộ dữ liệu khác | Ghi chú giống hệt bản gốc. WBC và CRP chỉ lệch cỡ 1e-15 do làm tròn. Che giờ từ chính dữ liệu gốc rồi train lại RQ1 cũng ra cùng AUROC (lệch dưới 0.0002) |
| Mỗi lần tạo dữ liệu ra một bộ khác | Tạo lại từ dữ liệu thô TV1 gửi, bằng code trước ngày 23/12, ra đúng dữ liệu gốc (chỉ lệch do làm tròn) |
| Kết quả có thể không chạy lại được | Theo log của TV1, chạy lại seed 42 trên máy gốc thì AUROC lệch tối đa 0.003. Trên Colab, 8/9 mô hình lệch trung bình không quá 0.007. Riêng BERT-FT đạt 0.952 thay vì 0.975 do seed 42 |

**Không hoàn tác kết quả che giờ khám.** Lỗi lộ giờ khám nằm ngay trong dữ liệu gốc: 81% ca COPD có giờ 00:00. Xem phần 5.

## 2. Báo cáo nhóm 6 (`Báo_cáo_nhóm_6/overleaf_main.tex`)

### R1. Mục 6.7, nửa sau đoạn “Lý do và cách làm”

Bỏ chuyện dựng lại dữ liệu và phần dài về seed 42. Chỉ giữ một câu đối chứng trên Colab, vì các lần chạy che giờ dùng máy khác với kết quả gốc.

**Tìm:**
```latex
Vì đây là phân tích hậu kiểm ngoài kế hoạch đăng ký trước và thực hiện trên bản dữ liệu dựng lại từ cùng nguồn, nhóm báo cáo song song chứ không thay thế kết quả gốc. Khi chạy đối chứng trên bản dựng lại, hai mô hình chỉ dùng bảng cho AUROC lệch không quá 0.001 so với kết quả gốc. Với BERT-FT, nhóm huấn luyện lại cả trên ghi chú chưa che giờ để kiểm tra môi trường: bốn seed cho AUROC lệch không quá 0.02 so với kết quả gốc và đều giảm từ 0.05 đến 0.08 sau khi che giờ, riêng seed 42 chỉ đạt 0.876 thay vì 0.976 mà chưa rõ nguyên nhân. Kể cả khi loại seed 42, AUROC trung bình của BERT-FT và cross-attention sau khi che giờ vẫn thấp hơn Logistic Regression.
```
**Thay bằng:**
```latex
Vì đây là phân tích hậu kiểm ngoài kế hoạch đăng ký trước, nhóm báo cáo song song chứ không thay thế kết quả gốc. Các lần chạy này thực hiện trên Google Colab, khác máy với kết quả gốc, nên nhóm chạy thêm đối chứng với ghi chú chưa che trên Colab. Cross-attention vẫn đạt 0.956 như kết quả gốc, còn BERT-FT đạt 0.952 do một seed chỉ đạt 0.877. Cả hai vẫn cao hơn kết quả khi che giờ (0.924 và 0.915), nên mức giảm không chỉ do đổi máy.
```

### R2. Mục 7.2, giới hạn thứ bảy

**Tìm:**
```latex
bằng phân tích hậu kiểm trên bản dữ liệu dựng lại (
```
**Thay bằng:**
```latex
bằng phân tích hậu kiểm (
```

### R3. Mục 1.3, đóng góp chính, ý 4 (hoàn tác mục A26 cũ)

Chữ “tái lập được” từng bị bỏ vì tưởng không tạo lại được dữ liệu.

**Tìm:**
```latex
\textbf{Nguyên mẫu phần mềm mã nguồn mở:}
```
**Thay bằng:**
```latex
\textbf{Nguyên mẫu phần mềm mã nguồn mở tái lập được:}
```

### R4. Mục 8.1, ý 4, phần in đậm (hoàn tác mục A6 cũ)

Bỏ chữ “phần mềm” cho gọn, vì nếu trả lại nguyên câu cũ thì lời cảm ơn bị đẩy sang một trang mới. Các câu sau vẫn nói rõ đây là nguyên mẫu phần mềm.

**Tìm:**
```latex
\textbf{Kiểm toán rò rỉ và nguyên mẫu phần mềm:}
```
**Thay bằng:**
```latex
\textbf{Kiểm toán rò rỉ và nguyên mẫu tái lập được:}
```

## 3. Báo cáo dung hợp (`Báo_cáo_dung_hợp/main.tex`)

### R5. Mục “Phân tích bổ sung - che giờ khám”, cuối đoạn đầu

Giống R1.

**Tìm:**
```latex
Đây là phân tích hậu kiểm trên bản dữ liệu dựng lại từ cùng nguồn (hai mô hình chỉ dùng bảng chạy lại có AUROC lệch không quá 0.001), nên được báo cáo song song chứ không thay thế kết quả gốc.
```
**Thay bằng:**
```latex
Đây là phân tích hậu kiểm nên được báo cáo song song chứ không thay thế kết quả gốc. Các lần chạy này thực hiện trên Google Colab, và khi chạy đối chứng với ghi chú chưa che trên Colab, mô hình dung hợp vẫn đạt 0.956 như kết quả gốc.
```

### R6. Phần giới thiệu, ý (iv) của câu đóng góp (hoàn tác một nửa mục B12 cũ)

Chỉ trả lại chữ “tái lập được”. Giữ “các số liệu chính”, vì kết quả che giờ nằm ở `extra/` chứ không ở kho kết quả chung.

**Tìm:**
```latex
(iv) nguyên mẫu phần mềm mã nguồn mở, các số liệu chính
```
**Thay bằng:**
```latex
(iv) nguyên mẫu phần mềm mã nguồn mở tái lập được, các số liệu chính
```

## 4. File ngoài báo cáo

### R7. `extra/README.md`, đoạn cuối

Đây là nơi phù hợp để ghi lại nguồn gốc dữ liệu, thay cho báo cáo.

**Tìm:**
```text
Nó được tạo từ **bản dữ liệu dựng lại**, có mã kiểm tra khác bản gốc của nhóm. Dự đoán của LR và CatBoost trên bản dựng lại lệch AUROC không quá 0,0007 so với kết quả gốc.
```
**Thay bằng:**
```text
File được tạo từ bản dựng lại, và ngày 02/01/2027 đã đối chiếu với dữ liệu gốc: ghi chú giống hệt, WBC và CRP chỉ lệch do làm tròn (cỡ 1e-15).

`doi_chung_colab/` là kết quả chạy lại RQ1 trên Colab với dữ liệu gốc chưa che giờ. Cross-attention đạt 0,956, BERT-FT đạt 0,952 (seed 42 đạt 0,877). Khi che giờ từ chính dữ liệu gốc rồi train lại RQ1, AUROC từng seed lệch dưới 0,0002 so với `rq1_che_gio/`.
```

### R8. Thêm kết quả đối chứng vào `extra/`

R1 và R5 dùng số 0.956, 0.952 và 0.877, nên repo cần có file dự đoán để kiểm chứng:

```bash
cp -r ~/Downloads/mcdss_colab_data_goc/ket_qua/A/goc_colab extra/doi_chung_colab
```

### R9. Bỏ hai thư mục thử nghiệm cũ khỏi git

`data/bert_ft_colab/` và `data/bert_seed101/` được thêm ở commit `77f09f8`. File `bert_ft_seed42.npz` trong đó chỉ là bản sao kết quả của nhóm, dễ gây hiểu nhầm là kết quả Colab. R8 đã thay thế hai thư mục này. Lệnh dưới chỉ bỏ khỏi git, file vẫn còn trên máy:

```bash
git rm -r --cached data/bert_ft_colab data/bert_seed101
```

Sau đó chuyển hai thư mục ra ngoài repo để không bị thêm lại khi commit:

```bash
mkdir -p ~/Downloads/mcdss_cu && mv data/bert_ft_colab data/bert_seed101 ~/Downloads/mcdss_cu/
```

### R10. Đặt dữ liệu gốc vào repo trên máy bạn

Các file này đã được git bỏ qua nên không bị đẩy lên GitHub.

```bash
G=~/Downloads/mcdss_data_goc_tv1/goc/MCDSS_du_lieu_goc
cp $G/processed_rebuilt_strict/*.parquet data/processed_rebuilt_strict/
mkdir -p data/raw_rebuilt && cp $G/raw_rebuilt/* data/raw_rebuilt/
.venv/bin/python -m src.data_pipeline.manifest data/processed_rebuilt_strict
```

Dòng cuối phải báo `passed`.

### R11. Hai file hướng dẫn cũ trong `tóm tắt/`

`can_sua_bao_cao.md` và `ket_qua_kiem_tra_va_viec_con_lai.md` vẫn chứa các câu cũ. **Không áp lại A6, A12, A17, A26, B8, B12 và H1 từ hai file đó.** Riêng các mục E1-E8 và F1-F5 (kịch bản, hỏi đáp) không liên quan đến việc này, vẫn làm như cũ.

## 5. Những chỗ giữ nguyên

| Chỗ | Vì sao giữ |
|---|---|
| Mục 6.7, bảng che giờ và mọi câu về giờ khám ở tóm tắt, đóng góp, kết quả, thảo luận, kết luận | Lỗi có trong dữ liệu gốc. Bỏ đi là giấu một lỗi nhóm đã biết |
| Mức nguy cơ PROBAST+AI của miền “Biến dự báo” (Cao), câu 2.4 (Không) | Giờ khám vẫn làm lộ nhãn COPD |
| Câu “Bộ dữ liệu đã xử lý chưa được công bố kèm” ở phụ lục A mục 21 và kết luận báo cáo dung hợp | Vẫn đúng: nhóm có dữ liệu nhưng không đưa lên GitHub |
| “Hai ca mẫu dựng lại theo PT-0044 và PT-0254” ở chương 5 | Nói về ca mẫu trên giao diện. Mình đã so với bản gốc: giờ khám của PT-0044 và bệnh sử của PT-0254 khác, nên đây đúng là ca dựng lại |
| Các câu về LLM, cờ đỏ, độ trễ chỉ đo BM25, neo bằng chứng 198/200 | Đến từ thay đổi của hệ thống, không liên quan đến dữ liệu |
| Kịch bản và file hỏi đáp | Không có câu nào nói mất dữ liệu hay seed 42. Câu “bản dữ liệu dựng lại giữa chừng” là về bản rò rỉ ngày 18/11, vẫn đúng |

## 6. Việc cần báo TV2

Commit `f066611` (23/12) sửa bộ khử định danh, nên mỗi ghi chú tạo mới có thêm dấu cách so với bản gốc. Hậu quả: chạy `scripts/rebuild_canonical_dataset.py` bằng code hiện tại ra dữ liệu không khớp manifest, và script còn **ghi đè** `data/DATA_MANIFEST.json`. Dấu cách không làm đổi nội dung ghi chú, nhưng:

- Đừng commit `DATA_MANIFEST.json` sau khi chạy script này.
- Muốn có dữ liệu gốc thì dùng bản TV1 gửi, không tạo lại.

## 7. Thứ tự làm

1. Sửa R1 đến R7.
2. Chạy lệnh ở R8, R9, R10.
3. Biên dịch lại: nhóm 6 là 61 trang, dung hợp là 6 trang, không có “??”.
4. Tìm chữ “dựng lại” trong hai báo cáo. Chỉ được còn một chỗ, ở câu về hai ca mẫu của báo cáo nhóm 6.
5. Commit và push.
