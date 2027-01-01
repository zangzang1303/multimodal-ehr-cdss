# Kết quả kiểm tra và việc còn lại

Ngày 01/01/2027, sau khi gộp phần LLM của TV1. File này **bổ sung** cho `can_sua_bao_cao.md`, không thay thế. Báo cáo, kịch bản, code và dữ liệu thật đều chưa bị sửa, và chưa có gì được commit.

- **Phần 0:** thứ tự ưu tiên. **Đọc phần này trước.**
- **Phần 1:** kết quả các việc đã kiểm tra.
- **Phần 2 đến 5:** 28 chỗ sửa mới (chưa tính H1 ở phần 0), gồm 12 chỗ ở báo cáo nhóm 6, 3 ở báo cáo dung hợp, 8 ở kịch bản và 5 ở file hỏi đáp của TV3.
- **Phần 6:** việc bạn cần làm, theo thứ tự.
- **Phần 7:** 10 chỗ chỉnh câu chữ sau khi kiểm tra mức 2.

## 0. Thứ tự ưu tiên khi TV1 chưa trả lời

Tình hình ngày 01/01/2027: TV2 không còn dữ liệu gốc. TV1 chưa trả lời về seed 42, kết quả che giờ và dữ liệu gốc.

| Mức | Làm khi nào | Báo cáo nhóm 6 | Báo cáo dung hợp |
|---|---|---|---|
| **1** | Ngay, không phụ thuộc ai | C1, C2, C3, C4, C5, C6, C7, C8, C9, C10, C11, A4, A6, A26 | D1, D2, D3, B1, B11, B12 |
| **2** | Ngay sau mức 1 | A17, H1, A1, A2, A3, A5, A9, A10, A11, A12, A13, A14, A15, A23, A24 | B8, B3, B4, B5, B6, B10 |
| **3** | Chờ TV1 đến tối 02/01 | A29, A28, A27, A8, A7, A16, A19, A20, A21, A22, A25, A18, C12 | B13, B2, B7, B9 |

- **Mức 1 (20 mục):** sửa các câu đang sai hoặc đã cũ, như LLM, cờ đỏ, số neo bằng chứng, khả năng tái lập và độ trễ.
- **Mức 2 (21 mục):** nêu lỗi giờ khám và thêm mục kết quả che giờ, ghi rõ là phân tích bổ sung. Số liệu do bạn chạy và đã được kiểm tra lại từ file dự đoán. **Làm A17, H1 và B8 trước**, vì các mục khác dẫn tới đó. A12 và A13 phải sửa cùng nhau. Nhớ báo TV2, vì có mục đổi mức nguy cơ PROBAST+AI ở chương 7 và phụ lục B.
- **Mức 3 (17 mục):** đổi câu chữ ở tóm tắt, đóng góp, kết quả và kết luận, phần lớn do TV1 viết. C12 chỉ thêm khi TV1 đồng ý.

Dừng ở mức nào báo cáo cũng biên dịch được, không có “??”. Số trang nhóm 6 là 59 sau mức 1 và 61 sau mức 2 hoặc 3. Báo cáo dung hợp luôn là 6 trang.

**Nếu đến tối 02/01 TV1 vẫn chưa trả lời:** nhắn TV1 rằng bạn sẽ sửa, rồi làm mức 3 trừ C12. Nếu chỉ dừng ở mức 2, phần tóm tắt và kết luận sẽ không khớp với mục 6.7. Ít nhất phải sửa A29, A8, B13 và B2.

### Seed 42: không cần chờ

- Cả 5 seed của BERT-FT sau khi che giờ đều thấp hơn Logistic Regression.
- Khi bỏ seed 42, AUROC trung bình sau khi che giờ là 0.910 với BERT-FT và 0.923 với cross-attention, vẫn thấp hơn Logistic Regression.
- Bốn seed còn lại được train trên Colab cả trước và sau khi che giờ, và đều giảm từ 0.05 đến 0.08. Vậy mức giảm không phải do đổi máy.
- Seed 42 trên ghi chú chưa che chỉ đạt 0.876 trên Colab, còn bản của nhóm là 0.976. Nên ghi thẳng điều này (mục H1).
- File `data/bert_ft_colab/bert_ft_seed42.npz` là bản sao kết quả của nhóm, không phải kết quả train trên Colab. Đừng dùng nó làm bằng chứng seed 42 tái lập được.

### Dữ liệu gốc: TV1 có thể vẫn còn

Ngày 01/01, TV1 chạy thử LLM trên 24 ghi chú thật. Script đó đọc file `data/processed_rebuilt_strict/test.parquet`, nên máy TV1 phải có file này. Gửi TV1 tin sau:

> Máy bạn còn thư mục `data/processed_rebuilt_strict/` không? Bạn chạy giúp `python -m src.data_pipeline.manifest data/processed_rebuilt_strict`. Nếu hiện PASS thì đó là bản gốc, bạn nén lại gửi mình qua Drive nhé.

Các mục `TÁI LẬP` ghi “chưa được công bố kèm”, đúng trong cả hai trường hợp nên vẫn sửa ngay được.

### H1. Mục 6.7 mới, đoạn “Lý do và cách làm” `SEED 42` `ƯU TIÊN 2`

- [x] Đã sửa

Chỉ làm **sau A17**, vì câu cần tìm nằm trong đoạn mà A17 thêm vào.

**Tìm:**
```latex
Hai mô hình chỉ dùng bảng được chạy lại cho AUROC lệch không quá 0.001 so với kết quả gốc.
```
**Thay bằng:**
```latex
Hai mô hình chỉ dùng bảng được chạy lại cho AUROC lệch không quá 0.001 so với kết quả gốc. Với BERT-FT, nhóm train lại cả trên ghi chú chưa che để kiểm tra môi trường. Bốn seed cho AUROC lệch không quá 0.02 so với kết quả gốc và đều giảm từ 0.05 đến 0.08 khi che giờ. Riêng seed 42 chỉ đạt 0.876 thay vì 0.976, chưa rõ nguyên nhân. Khi bỏ seed này, BERT-FT và cross-attention sau khi che giờ vẫn thấp hơn Logistic Regression.
```

## 1. Kết quả kiểm tra

| Việc | Kết quả |
|---|---|
| Số liệu che giờ | Chạy lại script ở bản sao, ra đúng từng ký tự so với file trong `extra/` |
| Neo bằng chứng, code cũ | 199/200, trùng với báo cáo. Cả 20 đoạn đã chấm tay cũng trùng |
| Neo bằng chứng, code hiện tại | 198/200. Chuỗi bịa vẫn bị loại 50/50 |
| Hai test lỗi trên máy bạn | Cả hai đều đạt khi có đủ thư viện và dữ liệu (mục 1.4). Code không có lỗi |
| Trọng số baseline | Đã đóng gói, giải nén và nạp thử thành công |
| Notebook che giờ | Đã chép vào `extra/` kèm file README. Không có email, mật khẩu hay token bên trong |

### 1.1. Vì sao 199/200 thành 198/200

Hai nhận định bị loại nằm ở ca 24 và ca 37. Cả hai là **câu lặp lại nguyên văn** trong ghi chú, và bộ neo chỉ giữ một lần. Không có câu nào là câu bịa. Số giảm từ lúc sửa lỗi tách câu tại `Mrs.`, không phải do phần LLM của TV1.

Nên giữ 199/200 trong các bảng vì đó là số trong kho kết quả chung, và ghi thêm 198/200 ở phần giải thích (mục C6, D3).

### 1.2. Phần chấm tay 17/20

Sau khi sửa lỗi tách câu, 18/20 đoạn giữ nguyên. Hai đoạn số 11 và 12 đổi thành:

- Đoạn 11: “, The patient is a 55-year-old gentleman, a patient of Mrs. A, who was referred to me because the patient developed iron deficiency anemia and he had blood in his stool”
- Đoạn 12: “The patient also has chronic diarrhea”

Cả hai vẫn nói về bệnh tiêu hóa, không liên quan tới hen. Nếu chấm lại theo tiêu chí cũ thì nhiều khả năng vẫn là 17/20. Đây là nhận xét của mình, điểm chính thức phải do bạn chấm.

### 1.3. Lỗi mới tìm thấy trong tài liệu

- **Báo cáo nhóm 6, mục 6.6** lấy “kết quả phế dung ký” làm ví dụ câu bịa. Năm câu bịa trong code không có câu nào như vậy (mục C5).
- **Slide 12** ghi Recall@5 = 1,00 và MRR = 0,93. Đây là số cũ đo bằng vector băm. Báo cáo ghi RRF đạt 0,967 và 0,791 (mục E8).
- **File hỏi đáp của TV3** vẫn ghi 200/200 trên tập cũ 287 ca, và ghi RQ1, RQ2, RQ4 là số giả (mục F1, F3 đến F5).
- **Kịch bản giai đoạn 2 và kịch bản video** còn nhiều số cũ cùng loại. Đừng lấy số từ hai file này, hãy dùng kịch bản giai đoạn 1 và 2.

### 1.4. Hai test lỗi

- `test_predict_baseline_endpoint`: lần trước báo lỗi 503 vì `.venv` thiếu `catboost`. Cài đủ vào thư mục tạm thì đạt.
- `test_cli_execution`: lỗi vì thư mục dự án không có file dữ liệu test. Khi đặt bản dữ liệu dựng lại vào bản sao thì đạt, chạy mất hơn 4 phút. Trên CI của GitHub không chạy test này.

### 1.5. Việc không làm, và lý do

- **Sửa lỗi giờ khám trong code:** dữ liệu, model demo và bảng số đều tạo từ bản cũ. Sửa code lúc này sẽ làm chúng lệch nhau.
- **Seed 42:** cần môi trường và log của TV1. Ảnh hưởng nhỏ.
- **Chạy LLM:** dùng kết quả của TV1. Mình chưa tự kiểm chứng các số đó.

## 2. Báo cáo nhóm 6 (`overleaf_main.tex`)

Cách dùng giống file cũ: tìm câu ở phần **Tìm**, thay bằng câu ở phần **Thay bằng**, làm lần lượt từ trên xuống (từ cuối file lên đầu file). Số dòng tính theo file hiện tại, chỉ để tham khảo. Nếu đã sửa các mục A hoặc B thì số dòng sẽ lệch, hãy tìm theo nội dung.

Các mục C và D không phụ thuộc vào phần giờ khám nên **sửa được ngay**, riêng C12 cần hỏi TV1. Chúng cũng không đụng với 42 mục cũ, làm phần nào trước cũng được.

### C1. Mục 8.2, ý nâng cấp lớp giải trình (dòng 1564) `LLM` `ƯU TIÊN 1`

- [x] Đã sửa

Chế độ LLM đã có, việc còn thiếu là đánh giá với bác sĩ.

**Tìm:**
```latex
với mẫu chọn ngẫu nhiên và thử nghiệm LLM có ràng buộc kiểm chứng vị trí ký tự.
```
**Thay bằng:**
```latex
với mẫu chọn ngẫu nhiên và đánh giá chế độ LLM tùy chọn trên các ca do bác sĩ gán nhãn.
```

### C2. Mục 7.2, giới hạn về lớp giải trình (dòng 1466) `LLM` `ƯU TIÊN 1`

- [x] Đã sửa

Câu cũ nói chưa tích hợp LLM.

**Tìm:**
```latex
Lớp giải trình mới dùng khuôn mẫu tất định, chưa tích hợp LLM.
```
**Thay bằng:**
```latex
Kết quả của lớp giải trình chỉ đo ở chế độ khuôn mẫu tất định. Chế độ LLM tùy chọn mới được kiểm tra sơ bộ trên 34 ca ngắn do AI gán nhãn và chưa có bác sĩ duyệt.
```

### C3. Mục 6.6, đoạn “Chấm ngữ nghĩa thủ công”, câu cuối (dòng 1436) `LLM` `ƯU TIÊN 1`

- [x] Đã sửa

Câu cũ nói hệ thống chưa dùng LLM.

**Tìm:**
```latex
Hệ thống hiện vận hành theo chế độ mẫu tất định chứ chưa dùng LLM sinh lập luận tự do, nên đây chỉ là
```
**Thay bằng:**
```latex
Các đoạn được chấm đều sinh ở chế độ mẫu tất định và chỉ do một thành viên chấm, nên đây chỉ là
```

### C4. Mục 6.6, đoạn “Chấm ngữ nghĩa thủ công”, câu về lỗi tách câu (dòng 1436) `NEO` `ƯU TIÊN 1`

- [x] Đã sửa

Mình đã chạy lại và so từng đoạn.

**Tìm:**
```latex
Lỗi tách câu này đã được sửa sau lần chấm, nhưng nhóm chưa chấm lại.
```
**Thay bằng:**
```latex
Lỗi tách câu này đã được sửa sau lần chấm, nhưng nhóm chưa chấm lại. Khi chạy lại, 18/20 đoạn giữ nguyên. Hai đoạn từng bị tách sai được thay bằng hai câu không còn bị cắt tại \texttt{Mrs.}, nhưng vẫn nói về bệnh lý tiêu hóa.
```

### C5. Mục 6.6, đoạn “Neo bằng chứng tự động”, ví dụ câu bịa (dòng 1434) `SAI SÓT` `ƯU TIÊN 1`

- [x] Đã sửa

Năm câu bịa trong code không có câu nào về phế dung ký.

**Tìm:**
```latex
(ví dụ kết quả phế dung ký)
```
**Thay bằng:**
```latex
(ví dụ tiền sử lọc máu chu kỳ)
```

### C6. Mục 6.6, đoạn “Neo bằng chứng tự động”, phần trong ngoặc (dòng 1434) `NEO` `ƯU TIÊN 1`

- [x] Đã sửa

Đã tìm được nguyên nhân thật của nhận định bị loại.

**Tìm:**
```latex
(1 nhận định bị loại do không khớp chuỗi hoặc trùng lặp khoảng tọa độ, chi tiết nguyên nhân không lưu riêng trong báo cáo đánh giá).
```
**Thay bằng:**
```latex
(1 nhận định bị loại vì ghi chú lặp lại nguyên một câu và bộ neo chỉ giữ một lần). Số này đo trước khi sửa lỗi tách câu tại các từ viết tắt như \texttt{Mrs.} Chạy lại sau khi sửa cho 198/200, cả hai nhận định bị loại đều là câu lặp lại.
```

### C7. Chương 5, bước “Tổng hợp lập luận theo mẫu tất định” (dòng 1109) `LLM` `ƯU TIÊN 1`

- [x] Đã sửa

Đây là chỗ chính để mô tả chế độ LLM.

**Tìm:**
```latex
Chế độ suy luận bằng LLM (tùy chọn trong kế hoạch) không được triển khai, nên toàn bộ kết quả giải trình trong báo cáo thuộc chế độ mẫu tất định.
```
**Thay bằng:**
```latex
Hệ thống còn có chế độ suy luận bằng LLM, mặc định tắt. LLM trả về kết quả có cấu trúc. Trích dẫn không khớp nguyên văn, số liệu không có nguồn và mã phác đồ không tồn tại đều bị loại và báo lại để LLM sửa, tối đa 3 lượt gọi. Nếu vẫn không có trích dẫn hợp lệ, hệ thống quay về mẫu tất định. Chế độ này mới được kiểm tra sơ bộ trên 34 ca ngắn do AI gán nhãn và chưa có bác sĩ duyệt, nên toàn bộ kết quả giải trình trong báo cáo thuộc chế độ mẫu tất định.
```

### C8. Chương 5, ba giới hạn của đánh giá truy xuất (dòng 1090) `LLM` `ƯU TIÊN 1`

- [x] Đã sửa

Câu cũ nói LLM chưa được triển khai.

**Tìm:**
```latex
(3) chế độ sinh lập luận bằng LLM chưa được triển khai (thảo luận tại
```
**Thay bằng:**
```latex
(3) chế độ sinh lập luận bằng LLM mới được kiểm tra sơ bộ và chưa dùng cho kết quả nào trong báo cáo (thảo luận tại
```

### C9. Chương 5, bước 1, danh sách cờ đỏ (dòng 1068) `CỜ ĐỎ` `ƯU TIÊN 1`

- [x] Đã sửa

TV1 thêm luật mới và chuyển việc rà quét xuống cuối luồng.

**Tìm:**
```latex
, đồng thời rà quét các dấu hiệu cờ đỏ (tím tái, tụt huyết áp, SpO$_2$ dưới 88\%, huyết áp tâm thu dưới 90 mmHg).
```
**Thay bằng:**
```latex
. Ở cuối luồng, hệ thống rà quét các dấu hiệu cờ đỏ bằng luật cố định (tím tái, tụt huyết áp, SpO$_2$ dưới 88\%, huyết áp tâm thu dưới 90 mmHg, nhịp thở trên 30 hoặc dưới 10 lần/phút, gắng sức hô hấp nặng, nghi phù phổi cấp, nghi hội chứng vành cấp và rối loạn ý thức).
```

### C10. Chương 5, câu mở đầu trước 4 bước (dòng 1066) `LLM` `ƯU TIÊN 1`

- [x] Đã sửa

Mẫu tất định giờ là chế độ mặc định, không phải chế độ duy nhất.

**Tìm:**
```latex
giải pháp giải trình của M-CDSS hoạt động theo cơ chế khuôn mẫu tất định,
```
**Thay bằng:**
```latex
giải pháp giải trình của M-CDSS mặc định hoạt động theo cơ chế khuôn mẫu tất định,
```

### C11. Chương 5, chú thích hình luồng giải trình (dòng 1060) `LLM` `ƯU TIÊN 1`

- [x] Đã sửa

Vòng sinh lại nay có trong chế độ LLM.

**Tìm:**
```latex
Các trích dẫn không khớp chuỗi bị loại, không có vòng sinh lại.
```
**Thay bằng:**
```latex
Các trích dẫn không khớp chuỗi bị loại. Hình vẽ chế độ mặc định nên không có vòng sinh lại, vòng tự sửa chỉ có ở chế độ LLM tùy chọn.
```

### C12. Bảng phân công, dòng Lê Tuấn Cảnh (dòng 494) `LLM` `ƯU TIÊN 3`

- [x] Đã sửa

Phần này do TV1 làm. **Hỏi TV1 trước khi thêm.**

**Tìm:**
```latex
tổng hợp kho kết quả thống nhất và tự động xuất bảng biểu, hình vẽ thực nghiệm. &
```
**Thay bằng:**
```latex
tổng hợp kho kết quả thống nhất và tự động xuất bảng biểu, hình vẽ thực nghiệm.\newline
$\bullet$ Cài đặt chế độ LLM tùy chọn cho lớp giải trình và kiểm tra sơ bộ trên 34 ca. &
```

## 3. Báo cáo dung hợp (`main.tex`)

### D1. Phần giới hạn, ý 5 (dòng 193) `LLM` `ƯU TIÊN 1`

- [x] Đã sửa

Câu cũ nói chưa dùng LLM.

**Tìm:**
```latex
(5) Lớp giải trình chưa dùng LLM; độ đúng ngữ nghĩa mới được
```
**Thay bằng:**
```latex
(5) Kết quả giải trình chỉ đo ở chế độ mẫu tất định, chế độ LLM tùy chọn mới được kiểm tra sơ bộ. Độ đúng ngữ nghĩa mới được
```

### D2. Phần hệ thống, câu về chế độ suy luận (dòng 132) `LLM` `ƯU TIÊN 1`

- [x] Đã sửa

Câu cũ nói chưa dùng LLM.

**Tìm:**
```latex
Khớp chuỗi không đồng nghĩa với diễn giải lâm sàng đúng; chế độ suy luận hiện là mẫu tất định, chưa dùng LLM.
```
**Thay bằng:**
```latex
Khớp chuỗi không đồng nghĩa với diễn giải lâm sàng đúng. Các kết quả này đo ở chế độ mẫu tất định. Chế độ LLM tùy chọn mặc định tắt và mới được kiểm tra sơ bộ.
```

### D3. Phần hệ thống, số neo bằng chứng (dòng 132) `NEO` `ƯU TIÊN 1`

- [x] Đã sửa

Thêm kết quả chạy lại.

**Tìm:**
```latex
\ragGrounded/\ragClaims{} claim được neo và
```
**Thay bằng:**
```latex
\ragGrounded/\ragClaims{} claim được neo (198/200 khi chạy lại sau khi sửa lỗi tách câu) và
```

## 4. Kịch bản (`KICH_BAN_THUYET_TRINH_GIAI_DOAN_1_VA_2.md`)

Nếu slide PowerPoint có các ý này thì sửa cả trên slide. Mục E3 và E4 nằm ở phần TV1 nói, nên báo TV1.

### E1. Phụ lục A, câu hỏi 7 (dòng 434) `LLM`

- [ ] Đã sửa

Câu hỏi này giao cho bạn trả lời.

**Tìm:**
```text
| 7 | Vì sao chưa dùng LLM? | TV3 | Ưu tiên tái lập và kiểm chứng; chế độ tất định không bịa. LLM có ràng buộc là hướng tiếp theo. |
```
**Thay bằng:**
```text
| 7 | Vì sao không dùng LLM làm mặc định? | TV3 | Mặc định là mẫu cố định vì cần tái lập và không tự viết thêm nội dung. Nhóm đã có chế độ LLM tùy chọn, hệ thống kiểm tra trích dẫn và số liệu của LLM trước khi hiển thị. Chế độ này mới thử trên 34 ca do AI gán nhãn, chưa có bác sĩ duyệt, nên mọi số trong báo cáo đều đo khi tắt LLM. |
```

### E2. Phụ lục A, câu hỏi 6 (dòng 433) `NEO`

- [ ] Đã sửa

Phần chấm thủ công đã xong (17/20).

**Tìm:**
```text
Đảm bảo câu tô sáng có thật trong bệnh án (199/200, 50/50 chuỗi giả bị loại). Không đảm bảo diễn giải đúng ngữ nghĩa – chưa chấm thủ công.
```
**Thay bằng:**
```text
Đảm bảo câu tô sáng có thật trong bệnh án (199/200, 50/50 chuỗi giả bị loại). Không đảm bảo diễn giải đúng ngữ nghĩa: một thành viên chấm tay 20 đoạn thì đạt 17, chưa có bác sĩ chấm.
```

### E3. Slide 21, hướng tiếp theo (dòng 417) `LLM`

- [ ] Đã sửa

LLM có ràng buộc đã làm, còn thiếu bác sĩ đánh giá.

**Tìm:**
```text
(3) chế độ LLM có ràng buộc neo bằng chứng;
```
**Thay bằng:**
```text
(3) đánh giá chế độ LLM với bác sĩ;
```

### E4. Slide 21, giới hạn (dòng 416) `LLM`

- [ ] Đã sửa

Hai ý này đã cũ.

**Tìm:**
```text
chưa LLM; chưa chấm ngữ nghĩa thủ công;
```
**Thay bằng:**
```text
chế độ LLM mới thử sơ bộ; mới chấm tay 20 đoạn, do một người trong nhóm chấm;
```

### E5. Slide 12, phần giải thích sâu (dòng 249) `TRUY XUẤT`

- [ ] Đã sửa

Hệ thống đã dùng bộ mã hóa thật.

**Tìm:**
```text
- Hiện vector dùng hàm băm 768 chiều ngoại tuyến (chưa có encoder all-mpnet trong cache) → nói rõ nếu bị hỏi.
```
**Thay bằng:**
```text
- Vector dùng bộ mã hóa `all-mpnet-base-v2`, thiên về tiếng Anh nên trên truy vấn tiếng Việt kém BM25 (MRR 0,610 so với 0,935).
```

### E6. Slide 12, lời nói (dòng 244) `NEO`

- [ ] Đã sửa

Phần chấm tay đã thực hiện.

**Tìm:**
```text
và phần chấm ngữ nghĩa thủ công 20 đoạn chưa thực hiện.
```
**Thay bằng:**
```text
và khi một thành viên chấm tay 20 đoạn thì có 17 đoạn đạt.
```

### E7. Slide 12, chế độ suy luận (dòng 241) `LLM`

- [ ] Đã sửa

Thêm chế độ LLM.

**Tìm:**
```text
- Chế độ suy luận: **mẫu tất định** (chưa dùng LLM).
```
**Thay bằng:**
```text
- Chế độ suy luận: mặc định là **mẫu tất định**, có thêm chế độ LLM tùy chọn (mới thử sơ bộ).
```

### E8. Slide 12, số truy xuất (dòng 238) `TRUY XUẤT`

- [ ] Đã sửa

Số cũ đo bằng vector băm, không khớp báo cáo.

**Tìm:**
```text
60 truy vấn gán nhãn kép (κ = 0,94): Recall@5 = 1,00, MRR = 0,93.
```
**Thay bằng:**
```text
60 truy vấn gán nhãn kép (κ = 0,94): RRF đạt Recall@5 = 0,967, MRR = 0,791, còn BM25 đơn tốt hơn với MRR = 0,935.
```

## 5. File hỏi đáp của TV3 (`QA_HE_THONG_VA_KIEN_TRUC_MEMBER_3.md`)

### F1. Câu hỏi 5, ý 3 (dòng 61) `TRUY XUẤT`

- [ ] Đã sửa

RQ1, RQ2, RQ4 giờ đều là số thật.

**Tìm:**
```text
Phân tách minh bạch khối `"is_mock": false` (`rag`, `latency`) và khối `"is_mock": true` (RQ1, RQ2, RQ4 chờ TV1/TV2), ghi rõ giới hạn kiểm định chuỗi và để `"pending_human_review"` cho phần chấm ngữ nghĩa thủ công.
```
**Thay bằng:**
```text
Mọi khối kết quả (RQ1 đến RQ5, độ trễ) đều là số đo thật (`"is_mock": false`). Phần chấm ngữ nghĩa thủ công đã xong với 17/20 đoạn đạt.
```

### F2. Câu hỏi 2, ý 3, câu cuối (dòng 27) `LLM`

- [ ] Đã sửa

Thêm chế độ LLM.

**Tìm:**
```text
(đã xóa các nhánh hardcode `PT-0044`/`PT-0254`) và luôn yêu cầu
```
**Thay bằng:**
```text
(đã xóa các nhánh hardcode `PT-0044`/`PT-0254`), có thêm chế độ LLM tùy chọn mới thử sơ bộ, và luôn yêu cầu
```

### F3. Câu hỏi 2, ý 3, câu đầu (dòng 27) `NEO`

- [ ] Đã sửa

Đã đo trên tập strict, không còn là tập cũ N=287.

**Tìm:**
```text
trên split `N=287`; chúng **không** đại diện cho hold-out `strict N=302`, **không** chứng minh
```
**Thay bằng:**
```text
trên 50 ca của tập strict `N=302`; chúng **không** chứng minh
```

### F4. Câu hỏi 2, ý 2, số đoạn khớp (dòng 24) `NEO`

- [ ] Đã sửa

Số mới trong kho kết quả chung là 199/200.

**Tìm:**
```text
**200 / 200 (`1,00`)** đoạn ứng viên thỏa mãn `display_note[start_char:end_char] == span.text`.
```
**Thay bằng:**
```text
**199 / 200** nhận định được neo và mọi đoạn đã neo đều thỏa mãn `display_note[start_char:end_char] == span.text`. Nhận định bị loại là một câu lặp lại trong ghi chú. Chạy lại sau khi sửa lỗi tách câu cho 198/200, cũng do câu lặp lại.
```

### F5. Câu hỏi 2, ý 2, tiêu đề (dòng 23) `NEO`

- [ ] Đã sửa

Đã chuyển sang tập strict.

**Tìm:**
```text
(`50/50` lấy từ `data/processed/test.parquet`, tổng $N=287$, trạng thái `preliminary_non_strict_holdout` — chưa phải tập hold-out chuẩn `strict N=302`, không dùng bản ghi mẫu tổng hợp):**
```
**Thay bằng:**
```text
(lấy từ tập test strict, tổng $N=302$, không dùng bản ghi mẫu tổng hợp):**
```

## 6. Việc bạn cần làm

### Bước 1. Báo cho TV1 và TV2

Gửi tin về giờ khám, kèm ba câu hỏi để họ dễ trả lời:

- [ ] **Cả hai:** có đồng ý giữ bảng gốc và thêm mục phân tích che giờ không? Chỉ các mục ưu tiên 3 chờ câu trả lời này.
- [ ] **TV1:** có đồng ý thêm phần LLM vào bảng phân công (mục C12) không? Nhờ TV1 xem lại các câu mô tả LLM ở C2, C7 và D2.
- [x] **TV2:** không còn giữ dữ liệu gốc.
- [ ] **TV1:** còn thư mục dữ liệu đã xử lý không? Tin nhắn mẫu ở phần 0.

### Bước 2. Gửi file qua Drive

- [ ] `~/Downloads/mcdss_gui_nhom/baselines_cho_demo.zip` (28 MB). Người nhận giải nén **thẳng vào** `data/checkpoints/baselines/`, sao cho `manifest.json` nằm ngay trong thư mục đó. Sau đó khởi động lại backend là hết lỗi 503 ở phần baseline, với điều kiện máy đã cài đủ thư viện và có ClinicalBERT.
- [ ] `~/Downloads/mcdss_che_gio/data_che_gio.zip`, nếu TV1 muốn chạy lại notebook.
- [ ] `~/Downloads/mcdss_data_khoi_phuc/processed_rebuilt_strict.zip`, nếu TV1 cũng không còn bản gốc. Nhớ nói rõ đây là **bản dựng lại**, mã kiểm tra không khớp bản gốc.

Để quyền chia sẻ chỉ cho thành viên nhóm, đừng để công khai.

### Bước 3. Sửa những chỗ không cần chờ

- [x] Mức ưu tiên 1 trong phần 0.
- [x] Mức ưu tiên 2 trong phần 0, bắt đầu từ A17, H1 và B8.
- [ ] Các mục E và F là kịch bản và hỏi đáp, làm sau khi nộp báo cáo và trước buổi thuyết trình.

Nếu sửa trên Overleaf, nhớ tải file `.tex` về chép đè lại vào thư mục dự án để hai bên giống nhau.

### Bước 4. Tối 02/01

- [ ] TV1 đồng ý: sửa hết mức ưu tiên 3.
- [ ] TV1 chưa trả lời: nhắn báo trước, rồi sửa mức 3 trừ C12.
- [ ] TV1 không đồng ý: giữ mức 2 và cả nhóm thống nhất lại phần tóm tắt, kết luận trước khi nộp.

### Bước 5. Biên dịch và kiểm tra

Chạy từ thư mục gốc của dự án:

```bash
(cd "Báo_cáo_nhóm_6" && latexmk -pdf overleaf_main.tex)
(cd "Báo_cáo_dung_hợp" && latexmk -pdfxe main.tex)
```

- [ ] Tìm “??” trong hai file PDF, phải không có.
- [ ] Số trang khi sửa hết: nhóm 6 là 61 trang, dung hợp là 6 trang.
- [ ] Nhóm 6 có mục 6.7 và Bảng 6.9 trong mục lục.

Mình đã áp thử toàn bộ lên bản sao, cả trường hợp chỉ sửa C và D lẫn trường hợp sửa hết. Cả hai đều biên dịch không lỗi.

### Bước 6. Đưa lên GitHub

Chỉ thêm đúng các file cần, đừng dùng `git add .`:

```bash
git switch cuong-baocao
git add extra/README.md extra/buoc1_rq1_che_gio.ipynb extra/buoc2_cv_rq2_che_gio.ipynb
git add "tóm tắt/ket_qua_kiem_tra_va_viec_con_lai.md" "tóm tắt/can_sua_bao_cao.md"
git add "Báo_cáo_nhóm_6/overleaf_main.tex" "Báo_cáo_nhóm_6/overleaf_main.pdf" "Báo_cáo_dung_hợp/main.tex" "docs/thuyết trình"
git status
git commit -m "Cập nhật báo cáo và kịch bản, thêm notebook che giờ khám"
git push
```

- [ ] Trước khi commit, xem `git status` và chắc chắn không có file `.zip`, `.pt` hay `.parquet`.
- [ ] Lên GitHub mở pull request từ `cuong-baocao` vào `main`, nhờ TV1 hoặc TV2 xem rồi mới gộp.

### Bước 7. Chuẩn bị demo

- [ ] Cài thư viện còn thiếu để phần baseline chạy được khi không dùng Docker: `.venv/bin/python -m pip install catboost==1.2.10`
- [ ] Chạy thử demo với LLM **tắt**. Nếu muốn cho xem LLM thì nhờ TV1 demo hoặc quay video.
- [ ] Tập trả lời câu “Vì sao không dùng LLM làm mặc định?” (mục E1).

## 7. Chỉnh lại sau mức 2

Kết quả kiểm tra ngày 01/01/2027: cả 21 mục mức 2 đã có trong hai báo cáo, số liệu khớp `extra/ket_qua_che_gio.json`. Còn 10 chỗ nên chỉnh câu chữ. G1-G6 thuộc báo cáo nhóm 6, G7-G10 thuộc báo cáo dung hợp.

- Làm trước hay sau mức 3 đều được.
- Đã thử trên bản sao, cả khi có và không có mức 3 (trừ C12): nhóm 6 là 61 trang, dung hợp là 6 trang, không lỗi, không có “??”.
- Ít nhất nên sửa G2, G3, G4, G7, G8, G9.

### G1. Mục 6.7, kết quả 1 (dòng 1462)

- [x] Đã sửa

Câu cũ nói AUROC giảm "kéo" tỷ lệ nhận đúng COPD giảm theo. Hai chỉ số cùng giảm, không phải cái này gây ra cái kia.

**Tìm:**
```latex
giảm từ 0.956 xuống 0.924, kéo tỷ lệ nhận đúng lớp COPD của hai mô hình từ 0.85 và 0.89 xuống cùng mức 0.56.
```
**Thay bằng:**
```latex
giảm từ 0.956 xuống 0.924. Tỷ lệ nhận đúng lớp COPD của hai mô hình cũng giảm, từ 0.85 và 0.89 xuống cùng mức 0.56.
```

### G2. Mục 6.7, kết quả 2 (dòng 1463) **NÊN SỬA TRƯỚC**

- [x] Đã sửa

Người đọc lấy bảng trừ ra -0.021 và +0.009, không ra -0.038 và +0.015, vì Δ tính trên seed đại diện. Câu mới nói rõ điều này. Câu cũ cũng thiếu việc cross-attention không còn hơn CatBoost, trong khi đây là một kết luận chính của RQ1 gốc.

**Tìm:**
```latex
Trên tập test, cross-attention thấp hơn có ý nghĩa thống kê so với Logistic Regression ($\Delta=-0.038$, $p_{\text{Holm}}=0.009$) và không còn khác biệt có ý nghĩa so với BERT-FT ($\Delta=+0.015$, $p_{\text{Holm}}=0.264$).
```
**Thay bằng:**
```latex
Trên tập test, cross-attention không còn lợi thế so với CatBoost (AUROC trung bình 0.924 so với 0.925), thấp hơn có ý nghĩa thống kê so với Logistic Regression ($\Delta=-0.038$, $p_{\text{Holm}}=0.009$) và không còn khác biệt có ý nghĩa so với BERT-FT ($\Delta=+0.015$, $p_{\text{Holm}}=0.264$). Các giá trị $\Delta$ này tính trên seed đại diện, còn chênh lệch trung bình qua 5 seed nhỏ hơn, lần lượt là $-0.021$ và $+0.009$.
```

### G3. Mục 6.7, đoạn “Ý nghĩa” (dòng 1469) **NÊN SỬA TRƯỚC**

- [x] Đã sửa

Câu cũ hơi quá: trên tập test, ensemble có dùng ghi chú đạt 0.936, vẫn cao hơn CatBoost chỉ dùng bảng (0.925). Câu mới so với đúng mô hình tốt nhất là Logistic Regression.

**Tìm:**
```latex
Sau khi loại bỏ lối tắt này, chưa có bằng chứng cho thấy ghi chú giúp cải thiện hiệu năng so với chỉ dùng dữ liệu bảng trên bộ dữ liệu hiện tại.
```
**Thay bằng:**
```latex
Sau khi loại bỏ lối tắt này, không mô hình nào có dùng ghi chú đạt AUROC trung bình cao hơn Logistic Regression chỉ dùng dữ liệu bảng. Vì vậy, trên bộ dữ liệu hiện tại chưa có bằng chứng rõ ràng rằng ghi chú giúp cải thiện hiệu năng.
```

### G4. Mục 7.2, giới hạn thứ bảy (dòng 1501) **NÊN SỬA TRƯỚC**

- [x] Đã sửa

RQ4 gồm cả grouped CV và temporal split, mà hai phần này đã chạy lại với ghi chú che giờ. Câu cũ nói cả RQ4 chưa che nên trái với mục 6.7.

**Tìm:**
```latex
tuy nhiên mô hình triển khai và các phân tích ở RQ4 vẫn dùng ghi chú còn giờ khám.
```
**Thay bằng:**
```latex
tuy nhiên mô hình triển khai cùng các phần hiệu chuẩn, DCA, thiếu dữ liệu, phân nhóm và phân tích lỗi vẫn dùng ghi chú còn giờ khám.
```

### G5. Mục 7.4, câu ngay dưới bảng PHI (dòng 1552)

- [x] Đã sửa

Bảng ghi “Ngày tháng” còn sót 0%, trong khi mục 2.3 và 6.7 nói giờ khám chưa được che. Thêm một câu để hai chỗ không trái nhau.

**Tìm:**
```latex
đều được bảo toàn ở cả hai phiên bản.
```
**Thay bằng:**
```latex
đều được bảo toàn ở cả hai phiên bản. Dòng ngày tháng trong bảng không tính phần giờ khám, vốn vẫn còn sót trong ghi chú (Mục~\ref{sec:time_masked}).
```

### G6. Mục 6.7, đoạn “Lý do và cách làm” (dòng 1440)

- [x] Đã sửa

Cùng một đoạn đang dùng cả “nhóm” và “chúng tôi”.

**Tìm:**
```latex
chúng tôi báo cáo song song chứ không thay thế kết quả gốc.
```
**Thay bằng:**
```latex
nhóm báo cáo song song chứ không thay thế kết quả gốc.
```

### G7. Dung hợp, mục “che giờ khám”, đoạn kết quả (dòng 183) **NÊN SỬA TRƯỚC**

- [x] Đã sửa

Giống G2.

**Tìm:**
```latex
Trên tập test, mô hình dung hợp thấp hơn có ý nghĩa so với Logistic Regression ($\Delta=-0.038$, $p_{\mathrm{Holm}}=0.009$) và không còn khác biệt có ý nghĩa so với BERT tinh chỉnh ($\Delta=+0.015$, $p_{\mathrm{Holm}}=0.264$).
```
**Thay bằng:**
```latex
Trên tập test, mô hình dung hợp không còn lợi thế so với CatBoost (0.924 so với 0.925), thấp hơn có ý nghĩa so với Logistic Regression ($\Delta=-0.038$, $p_{\mathrm{Holm}}=0.009$) và không còn khác biệt có ý nghĩa so với BERT tinh chỉnh ($\Delta=+0.015$, $p_{\mathrm{Holm}}=0.264$). Các $\Delta$ này tính trên seed đại diện, còn chênh lệch trung bình qua 5 seed lần lượt là $-0.021$ và $+0.009$.
```

### G8. Dung hợp, cuối đoạn kết quả che giờ (dòng 183) **NÊN SỬA TRƯỚC**

- [x] Đã sửa

Giống G4.

**Tìm:**
```latex
còn RQ4 và phân tích lỗi vẫn dùng mô hình gốc.
```
**Thay bằng:**
```latex
còn hiệu chuẩn, DCA, thiếu dữ liệu và phân tích lỗi vẫn dùng mô hình gốc.
```

### G9. Dung hợp, giới hạn (7) (dòng 217) **NÊN SỬA TRƯỚC**

- [x] Đã sửa

Giống G4.

**Tìm:**
```latex
nhưng mô hình triển khai và RQ4 vẫn dùng ghi chú còn giờ khám.
```
**Thay bằng:**
```latex
nhưng mô hình triển khai cùng các phần hiệu chuẩn, DCA, thiếu dữ liệu và phân tích lỗi vẫn dùng ghi chú còn giờ khám.
```

### G10. Dung hợp, mục “Khử định danh và chống rò rỉ”, câu cuối (dòng 79)

- [x] Đã sửa

Mục này chỉ kể các kết quả kiểm tra tốt, chưa nhắc giờ khám bị sót. Báo cáo nhóm 6 đã có câu tương tự ở mục 2.3.

**Tìm:**
```latex
kiểm tra này đã phát hiện và loại bỏ một bản dữ liệu trung gian bị rò rỉ.
```
**Thay bằng:**
```latex
kiểm tra này đã phát hiện và loại bỏ một bản dữ liệu trung gian bị rò rỉ. Tuy nhiên, phần giờ khám đi kèm ngày chưa được che (Mục~\ref{sec:time_masked}).
```
