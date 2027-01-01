# Các chỗ cần sửa trong báo cáo

Cập nhật ngày 28/12/2026, sau khi có đủ kết quả che giờ khám. Có 29 chỗ ở báo cáo nhóm 6 và 13 chỗ ở báo cáo dung hợp. File này thay cho bản cũ.

> **Cập nhật 01/01/2027:** mỗi mục đã có nhãn `ƯU TIÊN 1`, `2` hoặc `3`. Thứ tự làm xem phần 0 của file `ket_qua_kiem_tra_va_viec_con_lai.md`. Không cần chờ TV1 cho mục ưu tiên 1 và 2.

## Cách dùng file này

- Mỗi mục có **Tìm** (câu đang có) và **Thay bằng** (câu mới). Copy phần **Tìm**, bấm Ctrl+F trong file `.tex`, rồi thay.
- Các mục xếp **từ cuối file lên đầu file**. Cứ làm lần lượt từ trên xuống thì số dòng không bị lệch.
- Sửa xong mục nào thì đánh dấu `[x]` vào mục đó.
- Mục có chữ **BẮT BUỘC** thêm phần kết quả mới. Nếu bỏ mục này, các chỗ khác sẽ hiện "??".
- Các câu mới đã được áp thử lên bản sao của cả hai báo cáo và biên dịch không lỗi (nhóm 6 dài 61 trang, dung hợp 6 trang). File báo cáo thật chưa bị thay đổi.

## Vì sao phải sửa

- **`GIỜ KHÁM`:** giờ khám còn sót trong ghi chú làm lộ nhãn COPD. Khi che giờ và train lại, kết luận của RQ1 và RQ2 thay đổi. Bảng số gốc giữ nguyên, kết quả mới nằm ở một mục riêng.
- **`TÁI LẬP`:** dữ liệu đã xử lý không có trên main, và bước tạo dữ liệu thô mỗi lần chạy ra một bộ khác.
- **`ĐỘ TRỄ`:** số này đo khi chỉ chạy BM25. Báo cáo nhóm 6 đã sửa rồi, chỉ còn báo cáo dung hợp.

## Việc cần làm trước

- [ ] Gửi kết quả cho TV1 và TV2, và cả nhóm đồng ý thêm phần phân tích bổ sung. Các mục `GIỜ KHÁM` làm thay đổi kết luận chính.
- [ ] Nhờ TV1 kiểm tra lại số liệu. Chạy `python extra/tong_hop_che_gio.py` để tính lại, kết quả nằm ở `extra/ket_qua_che_gio.json`. Các số này chưa có trong kho kết quả chung của nhóm.
- [x] Các mục `TÁI LẬP` và `ĐỘ TRỄ` sửa được ngay.


---

## Phần A. Báo cáo nhóm 6 (`overleaf_main.tex`)

### A1. Phụ lục B, câu hỏi 2.4, cuối ô giải thích (dòng 1667) `GIỜ KHÁM` `ƯU TIÊN 2`

- [x] Đã sửa

Nêu phần còn sót.

**Tìm:**
```latex
và che mọi từ khóa chẩn đoán. \\
```
**Thay bằng:**
```latex
và che mọi từ khóa chẩn đoán. Tuy nhiên, giờ khám còn sót trong ghi chú làm lộ nhãn COPD (Mục~\ref{sec:time_masked}). \\
```

### A2. Phụ lục B, câu hỏi 2.4, cột trả lời (dòng 1667) `GIỜ KHÁM` `ƯU TIÊN 2`

- [x] Đã sửa

Câu trả lời “Có” không còn đúng. Bảng này chỉ dùng ba mức Có, Không và Chưa rõ.

**Tìm:**
```latex
2.4 & Có loại bỏ các biến số vi phạm chuỗi thời gian hoặc lộ nhãn trực tiếp không? & Có &
```
**Thay bằng:**
```latex
2.4 & Có loại bỏ các biến số vi phạm chuỗi thời gian hoặc lộ nhãn trực tiếp không? & Không &
```

### A3. Phụ lục B, dòng tiêu đề Miền 2 (dòng 1663) `GIỜ KHÁM` `ƯU TIÊN 2`

- [x] Đã sửa

Khớp với bảng ở Mục 7.3.

**Tìm:**
```latex
MIỀN 2: BIẾN DỰ BÁO - Nguy cơ sai lệch: CHƯA RÕ
```
**Thay bằng:**
```latex
MIỀN 2: BIẾN DỰ BÁO - Nguy cơ sai lệch: CAO
```

### A4. Phụ lục A, mục 21 (Khả năng tiếp cận) (dòng 1631) `TÁI LẬP` `ƯU TIÊN 1`

- [x] Đã sửa

Mục này hỏi cả dữ liệu nhưng câu trả lời chưa nhắc tới.

**Tìm:**
```latex
Công bố đầy đủ mã nguồn, tệp kê khai dữ liệu và kho kết quả hợp nhất trên kho lưu trữ dự án. \\
```
**Thay bằng:**
```latex
Công bố đầy đủ mã nguồn, tệp kê khai dữ liệu và kho kết quả hợp nhất trên kho lưu trữ dự án. Bộ dữ liệu đã xử lý chưa được công bố kèm. \\
```

### A5. Mục 8.1, ý 4, câu đầu (dòng 1556) `GIỜ KHÁM` `ƯU TIÊN 2`

- [x] Đã sửa

Quy trình kiểm toán đã bỏ sót giờ khám.

**Tìm:**
```latex
đã chặn kịp một bản dữ liệu trung gian rò rỉ nhãn.
```
**Thay bằng:**
```latex
đã chặn kịp một bản dữ liệu trung gian rò rỉ nhãn, nhưng còn bỏ sót giờ khám trong ghi chú.
```

### A6. Mục 8.1, ý 4, phần in đậm (dòng 1556) `TÁI LẬP` `ƯU TIÊN 1`

- [x] Đã sửa

Dữ liệu chưa công bố và bước tạo dữ liệu mỗi lần chạy ra một bộ khác.

**Tìm:**
```latex
\textbf{Kiểm toán rò rỉ và nguyên mẫu phần mềm tái lập được:}
```
**Thay bằng:**
```latex
\textbf{Kiểm toán rò rỉ và nguyên mẫu phần mềm:}
```

### A7. Mục 8.1, ý 2 (dòng 1554) `GIỜ KHÁM` `ƯU TIÊN 3`

- [x] Đã sửa

Kết luận phải khớp với RQ2.

**Tìm:**
```latex
gợi ý mô hình khai thác mạnh các số liệu chép lại vào ghi chú.
```
**Thay bằng:**
```latex
gợi ý mô hình khai thác mạnh các số liệu chép lại và giờ khám trong ghi chú.
```

### A8. Mục 8.1, ý 1, câu cuối (dòng 1553) `GIỜ KHÁM` `ƯU TIÊN 3`

- [x] Đã sửa

Kết luận RQ1 phải có kết quả sau khi che giờ.

**Tìm:**
```latex
cho thấy thứ hạng mô hình nhạy cảm mạnh với cách chia tập khi số bệnh nhân gốc còn ít.
```
**Thay bằng:**
```latex
cho thấy thứ hạng mô hình nhạy cảm mạnh với cách chia tập khi số bệnh nhân gốc còn ít. Khi che giờ khám còn sót trong ghi chú, Logistic Regression chỉ dùng bảng đạt AUROC trung bình cao nhất ở cả hai cách đánh giá.
```

### A9. Mục 7.3, bảng PROBAST+AI, dòng “Đánh giá tổng thể” (dòng 1489) `GIỜ KHÁM` `ƯU TIÊN 2`

- [x] Đã sửa

Khớp với mức mới của miền 2.

**Tìm:**
```latex
(miền 1 và miền 3 ở mức cao do bản chất dữ liệu bán tổng hợp, miền 4 ở mức chưa rõ)
```
**Thay bằng:**
```latex
(miền 1, 2 và 3 ở mức cao do cách tạo dữ liệu bán tổng hợp, miền 4 ở mức chưa rõ)
```

### A10. Mục 7.3, bảng PROBAST+AI, dòng “Biến dự báo”, cuối ô mô tả (dòng 1485) `GIỜ KHÁM` `ƯU TIÊN 2`

- [x] Đã sửa

Nêu lý do xếp mức cao.

**Tìm:**
```latex
tạo ra dư thừa phương thức và nguy cơ học lối tắt (RQ2). \\[0.4em]
```
**Thay bằng:**
```latex
tạo ra dư thừa phương thức và nguy cơ học lối tắt (RQ2). Giờ khám còn sót trong ghi chú làm lộ nhãn COPD (Mục~\ref{sec:time_masked}). \\[0.4em]
```

### A11. Mục 7.3, bảng PROBAST+AI, dòng “Biến dự báo”, cột nguy cơ sai lệch (dòng 1485) `GIỜ KHÁM` `ƯU TIÊN 2`

- [x] Đã sửa

Có biến lộ nhãn nên nguy cơ sai lệch là cao. Cột tính áp dụng giữ nguyên.

**Tìm:**
```latex
2. Biến dự báo & \textbf{Chưa rõ} & \textbf{Chưa rõ} &
```
**Thay bằng:**
```latex
2. Biến dự báo & \textbf{Cao} & \textbf{Chưa rõ} &
```

### A12. Mục 7.2, sau giới hạn thứ sáu (dòng 1467) `GIỜ KHÁM` `ƯU TIÊN 2`

- [x] Đã sửa

Thêm giới hạn thứ bảy.

**Tìm:**
```latex
\item Nhóm chưa thực hiện khảo sát chuyên gia bác sĩ và chưa tiến hành ngoại kiểm trên dữ liệu bệnh viện bên ngoài.
```
**Thay bằng:**
```latex
\item Nhóm chưa thực hiện khảo sát chuyên gia bác sĩ và chưa tiến hành ngoại kiểm trên dữ liệu bệnh viện bên ngoài.
  \item Giờ khám còn sót trong ghi chú làm lộ nhãn COPD do cách tạo dữ liệu. Nhóm đã đo ảnh hưởng bằng phân tích hậu kiểm trên bản dữ liệu dựng lại (Mục~\ref{sec:time_masked}), nhưng mô hình triển khai và các phân tích ở RQ4 vẫn dùng ghi chú còn giờ khám.
```

### A13. Mục 7.2, câu mở đầu (dòng 1460) `GIỜ KHÁM` `ƯU TIÊN 2`

- [x] Đã sửa

Vì thêm một giới hạn mới.

**Tìm:**
```latex
Nghiên cứu hiện tại còn sáu giới hạn chính:
```
**Thay bằng:**
```latex
Nghiên cứu hiện tại còn bảy giới hạn chính:
```

### A14. Mục 7.1, đoạn “Bài học về kiểm soát rò rỉ dữ liệu”, câu cuối (dòng 1453) `GIỜ KHÁM` `ƯU TIÊN 2`

- [x] Đã sửa

Quy trình kiểm toán đã bỏ sót giờ khám, cần nói rõ.

**Tìm:**
```latex
Nhóm khuyến nghị tích hợp bước kiểm tra này vào mọi pipeline EHR đa phương thức.
```
**Thay bằng:**
```latex
Tuy vậy, quy trình này vẫn bỏ sót giờ khám trong ghi chú, vì nó chỉ tìm tên chẩn đoán và ghi chú trùng lặp. Nhóm khuyến nghị tích hợp bước kiểm tra này vào mọi pipeline EHR đa phương thức, đồng thời kiểm tra thêm mối liên hệ giữa nhãn và các trường hành chính như ngày giờ.
```

### A15. Mục 7.1, đoạn “Lợi thế của mô hình văn bản” (dòng 1449) `GIỜ KHÁM` `ƯU TIÊN 2`

- [x] Đã sửa

Thêm giờ khám vào phần giải thích lối tắt.

**Tìm:**
```latex
Do ghi chú chèn lại sinh hiệu, hai phương thức không độc lập thông tin mà tạo thành dạng học lối tắt \cite{geirhos2020shortcut}, nên
```
**Thay bằng:**
```latex
Do ghi chú chèn lại sinh hiệu, hai phương thức không độc lập thông tin mà tạo thành dạng học lối tắt \cite{geirhos2020shortcut}. Giờ khám còn sót trong ghi chú là một lối tắt khác, giúp mô hình nhận ra COPD mà không cần thông tin lâm sàng, nên
```

### A16. Mục 7.1, đoạn “Cross-attention không vượt trội”, câu cuối (dòng 1447) `GIỜ KHÁM` `ƯU TIÊN 3`

- [x] Đã sửa

Bổ sung kết luận sau khi che giờ.

**Tìm:**
```latex
dù grouped CV gợi ý độ ổn định nội bộ tốt hơn BERT-FT.
```
**Thay bằng:**
```latex
dù grouped CV gợi ý độ ổn định nội bộ tốt hơn BERT-FT. Phân tích che giờ khám (Mục~\ref{sec:time_masked}) củng cố kết luận này: Logistic Regression chỉ dùng bảng đạt AUROC trung bình cao nhất, còn cross-attention hầu như không tận dụng được ghi chú.
```

### A17. Mục 6.6 (RQ5), câu cuối - thêm mục 6.7 mới (dòng 1436) `GIỜ KHÁM` **BẮT BUỘC** `ƯU TIÊN 2`

- [x] Đã sửa

Mục mới chứa toàn bộ kết quả che giờ. Các chỗ khác đều dẫn về mục này, nên bắt buộc phải thêm.

**Tìm:**
```latex
nên đây chỉ là kiểm tra nội bộ quy mô nhỏ và không thể thay thế thẩm định của bác sĩ lâm sàng.
```
**Thay bằng:**
```latex
nên đây chỉ là kiểm tra nội bộ quy mô nhỏ và không thể thay thế thẩm định của bác sĩ lâm sàng.

\section{Phân tích bổ sung - che giờ khám trong ghi chú}
\label{sec:time_masked}
\textbf{Lý do và cách làm.} Khi rà soát lại dữ liệu, nhóm nhận thấy bộ khử định danh che ngày khám nhưng để lại giờ. Phần lớn ca COPD có giờ 00:00 vì nguồn của các ca này chỉ ghi ngày, nên mô hình đọc ghi chú có thể nhận ra COPD mà không cần thông tin lâm sàng. Để đo ảnh hưởng, nhóm thay giờ khám bằng cùng một ký hiệu trong cả 2.000 ghi chú rồi chạy lại RQ1, grouped CV, temporal split và hai biến thể của RQ2 còn chứa giờ khám, giữ nguyên mô hình, seed và cách chia dữ liệu. FT-Transformer không đọc ghi chú nên dùng lại kết quả gốc. Đây là phân tích hậu kiểm, không nằm trong kế hoạch đăng ký trước, nên được báo cáo bên cạnh chứ không thay thế kết quả gốc. Phân tích dùng bản dữ liệu được dựng lại từ cùng nguồn. Hai mô hình chỉ dùng bảng được chạy lại cho AUROC lệch không quá 0.001 so với kết quả gốc.

\begin{table}[htbp]\centering\small
\caption[Kết quả trước và sau khi che giờ khám trong ghi chú]{Macro AUROC trước và sau khi che giờ khám trong ghi chú (trung bình $\pm$ SD, qua 5 seed với tập test strict và qua 5 fold với grouped CV). Ký hiệu ``-'' là không chạy.}
\label{tab:time_masked}
\begin{adjustbox}{max width=\linewidth}\begin{tabular}{@{}lcccc@{}}\toprule
& \multicolumn{2}{c}{Tập test strict} & \multicolumn{2}{c}{Grouped CV} \\ \cmidrule(lr){2-3}\cmidrule(l){4-5}
Mô hình & Gốc & Che giờ & Gốc & Che giờ \\ \midrule
Logistic Regression & 0.945 & 0.945 & 0.909 $\pm$ 0.021 & 0.908 $\pm$ 0.021 \\
CatBoost & 0.925 $\pm$ 0.003 & 0.925 $\pm$ 0.003 & 0.892 $\pm$ 0.036 & 0.892 $\pm$ 0.036 \\
FT-Transformer & 0.929 $\pm$ 0.019 & 0.929 $\pm$ 0.019 & - & - \\
TF-IDF + LR & 0.917 & 0.842 & 0.904 $\pm$ 0.084 & 0.827 $\pm$ 0.103 \\
Bio\_ClinicalBERT (đóng băng) & 0.899 $\pm$ 0.027 & 0.804 $\pm$ 0.014 & 0.833 $\pm$ 0.064 & 0.733 $\pm$ 0.085 \\
Bio\_ClinicalBERT (fine-tune) & 0.975 $\pm$ 0.004 & 0.915 $\pm$ 0.018 & 0.894 $\pm$ 0.148 & 0.868 $\pm$ 0.077 \\
Concat fusion & 0.929 $\pm$ 0.021 & 0.928 $\pm$ 0.022 & - & - \\
\textbf{Cross-attention (đóng băng)} & 0.956 $\pm$ 0.008 & 0.924 $\pm$ 0.014 & 0.949 $\pm$ 0.016 & 0.896 $\pm$ 0.031 \\
Cross-attention (fine-tune) & 0.961 $\pm$ 0.015 & 0.919 $\pm$ 0.011 & - & - \\
Ensemble CatBoost + BERT-FT & 0.978 $\pm$ 0.003 & 0.936 $\pm$ 0.009 & 0.931 $\pm$ 0.066 & 0.884 $\pm$ 0.073 \\
\bottomrule\end{tabular}\end{adjustbox}\end{table}

\textbf{Kết quả.} Bảng~\ref{tab:time_masked} cho thấy ba điểm chính:
\begin{enumerate}[leftmargin=1.8em, itemsep=0.2em]
  \item \textbf{Hầu hết mô hình đọc ghi chú đều giảm điểm.} Trên tập test, BERT-FT giảm từ 0.975 xuống 0.915 và cross-attention giảm từ 0.956 xuống 0.924. Tỷ lệ nhận đúng COPD của hai mô hình này giảm từ 0.85 và 0.89 xuống cùng mức 0.56.
  \item \textbf{Thứ hạng thay đổi.} Logistic Regression chỉ dùng bảng đạt AUROC trung bình cao nhất ở cả hai cách đánh giá. Trên tập test, cross-attention thấp hơn có ý nghĩa so với Logistic Regression ($\Delta=-0.038$, $p_{\text{Holm}}=0.009$) và không còn khác biệt có ý nghĩa so với BERT-FT ($\Delta=+0.015$, $p_{\text{Holm}}=0.264$).
  \item \textbf{Ghi chú gần như không đóng góp cho cross-attention.} Khi bỏ hẳn ghi chú lúc suy luận, mô hình đạt 0.926, gần bằng mức 0.924 khi có ghi chú.
\end{enumerate}

Ở RQ2, khi đã che giờ, việc bỏ sinh hiệu làm AUROC của BERT-FT giảm từ 0.927 xuống 0.767, mạnh hơn kết quả gốc (từ 0.974 xuống 0.905), dù mức 0.767 dao động lớn giữa 3 seed (SD 0.107). Trên temporal split, TF-IDF + LR giảm từ 0.904 xuống 0.781 và BERT đóng băng giảm từ 0.879 xuống 0.797, trong khi cross-attention giữ mức 0.879 và vẫn thấp hơn CatBoost (0.936).

\textbf{Ý nghĩa.} Một phần đáng kể lợi thế của các mô hình đọc ghi chú trong kết quả gốc đến từ giờ khám. Sau khi loại bỏ lối tắt này, chưa có bằng chứng cho thấy ghi chú giúp mô hình tốt hơn so với chỉ dùng dữ liệu bảng trên bộ dữ liệu này. RQ3 không bị ảnh hưởng vì dùng ghi chú đã che mọi con số. Các phần hiệu chuẩn, DCA, thiếu dữ liệu, phân nhóm, phân tích lỗi và nguyên mẫu phần mềm vẫn dùng mô hình gốc.
```

### A18. Mục 6.5, đoạn hai ca minh họa (dòng 1405) `GIỜ KHÁM` `ƯU TIÊN 3`

- [x] Đã sửa

Chỉ đổi giờ khám cũng làm dự đoán của hai ca này thay đổi mạnh.

**Tìm:**
```latex
gần ngưỡng cảnh báo bất định 55\% trên giao diện.
```
**Thay bằng:**
```latex
gần ngưỡng cảnh báo bất định 55\% trên giao diện. Dự đoán của cả hai ca cũng thay đổi mạnh khi chỉ đổi giờ khám trong ghi chú.
```

### A19. Mục 6.4 (RQ4), đoạn “Độ bền nội bộ” (dòng 1377) `GIỜ KHÁM` `ƯU TIÊN 3`

- [x] Đã sửa

Sau khi che giờ, cross-attention không còn đứng đầu trong kiểm định chéo.

**Tìm:**
```latex
Trong grouped CV, cross-attention đạt AUROC trung bình cao nhất và độ lệch chuẩn nhỏ nhất.
```
**Thay bằng:**
```latex
Trong grouped CV, cross-attention đạt AUROC trung bình cao nhất và độ lệch chuẩn nhỏ nhất, nhưng lợi thế này không còn sau khi che giờ khám (Mục~\ref{sec:time_masked}).
```

### A20. Mục 6.2 (RQ2), đoạn “Có một điểm bất thường”, câu cuối (dòng 1248) `GIỜ KHÁM` `ƯU TIÊN 3`

- [x] Đã sửa

Câu cũ quy hết lợi thế cho sinh hiệu và xét nghiệm.

**Tìm:**
```latex
đến từ việc đọc các con số đó trong ngữ cảnh định dạng của ghi chú, chứ không phải từ mô tả triệu chứng.
```
**Thay bằng:**
```latex
chủ yếu đến từ việc đọc các con số đó cùng tuổi và giờ khám trong ghi chú, chứ không phải từ mô tả triệu chứng.
```

### A21. Mục 6.2 (RQ2), đoạn “Có một điểm bất thường”, câu giải thích (dòng 1248) `GIỜ KHÁM` `ƯU TIÊN 3`

- [x] Đã sửa

Điểm bất thường này gần như biến mất sau khi che giờ.

**Tìm:**
```latex
hoặc do token số gây nhiễu cho biểu diễn của BERT đóng băng (giả thuyết này chưa được kiểm chứng).
```
**Thay bằng:**
```latex
hoặc do token số gây nhiễu cho biểu diễn của BERT đóng băng (giả thuyết này chưa được kiểm chứng). Khi che giờ khám, mức tăng của BERT đóng băng chỉ còn từ 0.800 lên 0.815, còn cross-attention giảm từ 0.924 xuống 0.906. Vì vậy, một phần hiện tượng này có thể do giờ khám nổi bật hơn khi ghi chú không còn sinh hiệu.
```

### A22. Mục 6.2 (RQ2), cuối câu nói về phân bố tuổi (dòng 1244) `GIỜ KHÁM` `ƯU TIÊN 3`

- [x] Đã sửa

Tuổi không phải lời giải thích duy nhất. Con số 0.905 ở biến thể này phần lớn nhờ giờ khám.

**Tìm:**
```latex
phù hợp với việc phân bố tuổi tách biệt các lớp rất rõ trong đoàn hệ này (Chương~\ref{sec:clinical_cohort}).
```
**Thay bằng:**
```latex
phù hợp với việc phân bố tuổi tách biệt các lớp rất rõ trong đoàn hệ này (Chương~\ref{sec:clinical_cohort}). Tuy nhiên, biến thể này còn giữ cả giờ khám. Khi che thêm giờ, AUROC của BERT-FT chỉ còn 0.767 $\pm$ 0.107 (Mục~\ref{sec:time_masked}), nên giờ khám cũng đóng góp đáng kể.
```

### A23. Mục 6.1 (RQ1), câu cuối đoạn “Như vậy, trên tập test strict” (dòng 1207) `GIỜ KHÁM` `ƯU TIÊN 2`

- [x] Đã sửa

Báo cho người đọc biết bảng RQ1 được tính khi ghi chú còn giờ khám.

**Tìm:**
```latex
Kết luận RQ1 phụ thuộc vào cách chia dữ liệu và cần được kiểm chứng thêm trên dữ liệu thật.
```
**Thay bằng:**
```latex
Kết luận RQ1 phụ thuộc vào cách chia dữ liệu và cần được kiểm chứng thêm trên dữ liệu thật. Lưu ý các kết quả trên được tính khi ghi chú còn sót giờ khám. Mục~\ref{sec:time_masked} trình bày kết quả sau khi che giờ, khi đó thứ hạng các mô hình thay đổi.
```

### A24. Mục 2.3, ý về căn cước, số điện thoại và ngày tháng (dòng 754) `GIỜ KHÁM` `ƯU TIÊN 2`

- [x] Đã sửa

Bộ khử định danh che ngày nhưng để lại giờ.

**Tìm:**
```latex
địa chỉ email và các mốc ngày tháng (\texttt{DD/MM/YYYY}, \texttt{YYYY-MM-DD}).
```
**Thay bằng:**
```latex
địa chỉ email và các mốc ngày tháng (\texttt{DD/MM/YYYY}, \texttt{YYYY-MM-DD}). Giờ khám đi kèm ngày chưa được che, ảnh hưởng của phần này được phân tích ở Mục~\ref{sec:time_masked}.
```

### A25. Mục 2.1, ý “Chèn khối sinh hiệu vào văn bản”, câu cuối (dòng 602) `GIỜ KHÁM` `ƯU TIÊN 3`

- [x] Đã sửa

Nguồn tín hiệu còn thiếu giờ khám.

**Tìm:**
```latex
mô hình chủ yếu đọc lại sinh hiệu và tuổi trong ghi chú thay vì học từ
```
**Thay bằng:**
```latex
mô hình chủ yếu đọc lại sinh hiệu, tuổi và giờ khám trong ghi chú thay vì học từ
```

### A26. Mục 1.3, Đóng góp chính, ý 4 (dòng 573) `TÁI LẬP` `ƯU TIÊN 1`

- [x] Đã sửa

Dữ liệu chưa công bố và bước tạo dữ liệu mỗi lần chạy ra một bộ khác.

**Tìm:**
```latex
\textbf{Nguyên mẫu phần mềm mã nguồn mở tái lập được:}
```
**Thay bằng:**
```latex
\textbf{Nguyên mẫu phần mềm mã nguồn mở:}
```

### A27. Mục 1.3, Đóng góp chính, ý 3 (dòng 572) `GIỜ KHÁM` `ƯU TIÊN 3`

- [x] Đã sửa

Nguồn tín hiệu còn thiếu giờ khám.

**Tìm:**
```latex
chủ yếu đến từ sinh hiệu và tuổi được chép lại trong ghi chú, còn mô phỏng
```
**Thay bằng:**
```latex
chủ yếu đến từ sinh hiệu, tuổi và giờ khám có trong ghi chú, còn mô phỏng
```

### A28. Mục 1.3, Đóng góp chính, ý 2 (dòng 571) `GIỜ KHÁM` `ƯU TIÊN 3`

- [x] Đã sửa

Thứ hạng ở RQ1 và kiểm định chéo thay đổi sau khi che giờ.

**Tìm:**
```latex
cho thấy thứ hạng mô hình không bền trên tập dữ liệu ít bệnh nhân gốc (Mục~\ref{sec:empirical_results}).
```
**Thay bằng:**
```latex
cho thấy thứ hạng mô hình không bền trên tập dữ liệu ít bệnh nhân gốc (Mục~\ref{sec:empirical_results}). Khi che giờ khám còn sót trong ghi chú, cả hai lợi thế trên đều không còn rõ (Mục~\ref{sec:time_masked}).
```

### A29. Tóm tắt (dòng 514) `GIỜ KHÁM` `ƯU TIÊN 3`

- [x] Đã sửa

Nêu phát hiện mới và thứ hạng sau khi che giờ.

**Tìm:**
```latex
Tuy nhiên, khi kiểm định chéo theo nhóm bệnh nhân, mô hình dung hợp lại thể hiện độ ổn định cao nhất. Phân tích sâu hơn bằng cách che toàn bộ con số trong bệnh án cho thấy hiệu năng cao của mô hình văn bản chủ yếu bắt nguồn từ việc đọc lại các chỉ số sinh hiệu và tuổi được chép vào ghi chú.
```
**Thay bằng:**
```latex
Khi kiểm định chéo theo nhóm bệnh nhân, mô hình dung hợp lại thể hiện độ ổn định cao nhất. Tuy nhiên, nhóm phát hiện giờ khám còn sót trong ghi chú làm lộ nhãn COPD. Sau khi che giờ khám và huấn luyện lại, hầu hết các mô hình đọc ghi chú đều giảm điểm, còn Logistic Regression chỉ dùng dữ liệu bảng đạt AUROC trung bình cao nhất (0.945 so với 0.924 của mô hình dung hợp). Phân tích che số và che giờ cho thấy hiệu năng cao của mô hình văn bản chủ yếu bắt nguồn từ sinh hiệu, tuổi và giờ khám có trong ghi chú.
```


---

## Phần B. Báo cáo dung hợp (`main.tex`)

### B1. Phần kết luận, câu về công bố mã nguồn (dòng 196) `TÁI LẬP` `ƯU TIÊN 1`

- [x] Đã sửa

Dữ liệu đã xử lý chưa được công bố nên người khác chưa chạy lại được toàn bộ.

**Tìm:**
```latex
Mã nguồn, kế hoạch phân tích và registry kết quả được công bố để tái lập;
```
**Thay bằng:**
```latex
Mã nguồn, kế hoạch phân tích và registry kết quả được công bố, còn bộ dữ liệu đã xử lý chưa được công bố kèm;
```

### B2. Phần kết luận, câu thứ hai (dòng 196) `GIỜ KHÁM` `ƯU TIÊN 3`

- [x] Đã sửa

Kết luận phải khớp với kết quả mới.

**Tìm:**
```latex
tín hiệu văn bản chủ yếu là số liệu chép lại, và mô phỏng chỉ ra điều kiện để dung hợp có ích.
```
**Thay bằng:**
```latex
tín hiệu văn bản chủ yếu là số liệu chép lại và giờ khám, và mô phỏng chỉ ra điều kiện để dung hợp có ích. Khi che giờ khám, Logistic Regression chỉ dùng bảng đạt AUROC trung bình cao nhất.
```

### B3. Phần giới hạn, câu về PROBAST+AI (dòng 193) `GIỜ KHÁM` `ƯU TIÊN 2`

- [x] Đã sửa

Khớp với bảng ở báo cáo nhóm 6.

**Tìm:**
```latex
nguy cơ sai lệch ở miền người tham gia và kết cục được đánh giá \emph{cao}
```
**Thay bằng:**
```latex
nguy cơ sai lệch ở miền người tham gia, biến dự báo và kết cục được đánh giá \emph{cao}
```

### B4. Phần giới hạn, ý 6 (dòng 193) `GIỜ KHÁM` `ƯU TIÊN 2`

- [x] Đã sửa

Thêm giới hạn thứ bảy.

**Tìm:**
```latex
(6) Chưa ngoại kiểm và khảo sát bác sĩ.
```
**Thay bằng:**
```latex
(6) Chưa ngoại kiểm và khảo sát bác sĩ. (7) Giờ khám còn sót trong ghi chú làm lộ nhãn COPD. Ảnh hưởng đã được đo ở Mục~\ref{sec:time_masked}, nhưng mô hình triển khai và RQ4 vẫn dùng ghi chú còn giờ khám.
```

### B5. Phần thảo luận, đoạn “Bài học quy trình” (dòng 191) `GIỜ KHÁM` `ƯU TIÊN 2`

- [x] Đã sửa

Quy trình kiểm toán đã bỏ sót giờ khám.

**Tìm:**
```latex
đã chặn một bản dữ liệu rò rỉ cho AUROC $\approx$0.97 trông hợp lý.
```
**Thay bằng:**
```latex
đã chặn một bản dữ liệu rò rỉ cho AUROC $\approx$0.97 trông hợp lý, nhưng vẫn bỏ sót giờ khám. Vì vậy cần kiểm tra thêm mối liên hệ giữa nhãn và các trường hành chính như ngày giờ.
```

### B6. Phần thảo luận, đoạn “Lối tắt qua các con số” (dòng 191) `GIỜ KHÁM` `ƯU TIÊN 2`

- [x] Đã sửa

Thêm giờ khám.

**Tìm:**
```latex
phép thử che số là kiểm tra rẻ nên áp dụng cho mọi bộ dữ liệu EHR đa phương thức.
```
**Thay bằng:**
```latex
phép thử che số là kiểm tra rẻ nên áp dụng cho mọi bộ dữ liệu EHR đa phương thức. Giờ khám còn sót trong ghi chú cũng là một lối tắt như vậy.
```

### B7. Phần thảo luận, đoạn “Dung hợp chưa chứng minh được vượt trội” (dòng 191) `GIỜ KHÁM` `ƯU TIÊN 3`

- [x] Đã sửa

Bổ sung kết luận sau khi che giờ.

**Tìm:**
```latex
đồng thời dung hợp có thể giảm phương sai so với mô hình chỉ văn bản.
```
**Thay bằng:**
```latex
đồng thời dung hợp có thể giảm phương sai so với mô hình chỉ văn bản. Sau khi che giờ khám, cả mô hình văn bản lẫn dung hợp đều có AUROC trung bình thấp hơn Logistic Regression chỉ dùng bảng.
```

### B8. Phần kết quả, ngay trước “Phân tích lỗi” - thêm mục mới (dòng 179) `GIỜ KHÁM` **BẮT BUỘC** `ƯU TIÊN 2`

- [x] Đã sửa

Mục mới chứa toàn bộ kết quả che giờ. Các chỗ khác đều dẫn về mục này, nên bắt buộc phải thêm.

**Tìm:**
```latex
\subsection{Phân tích lỗi}
```
**Thay bằng:**
```latex
\subsection{Phân tích bổ sung - che giờ khám}
\label{sec:time_masked}
Bộ khử định danh che ngày khám nhưng để lại giờ. Phần lớn ca COPD có giờ 00:00 vì nguồn của các ca này chỉ ghi ngày, nên mô hình đọc ghi chú có thể nhận ra COPD mà không cần thông tin lâm sàng. Chúng tôi thay giờ khám bằng cùng một ký hiệu trong mọi ghi chú rồi chạy lại các thí nghiệm bị ảnh hưởng, giữ nguyên mô hình, seed và cách chia dữ liệu. Đây là phân tích hậu kiểm trên bản dữ liệu dựng lại từ cùng nguồn (hai mô hình chỉ dùng bảng được chạy lại có AUROC lệch không quá 0.001), nên được báo cáo bên cạnh chứ không thay thế kết quả gốc.

Hầu hết mô hình đọc ghi chú đều giảm điểm (Bảng~\ref{tab:time_masked}), và tỷ lệ nhận đúng COPD của BERT tinh chỉnh giảm từ 0.85 xuống 0.56. Logistic Regression chỉ dùng bảng đạt AUROC trung bình cao nhất ở cả hai cách đánh giá. Trên tập test, mô hình dung hợp thấp hơn có ý nghĩa so với Logistic Regression ($\Delta=-0.038$, $p_{\mathrm{Holm}}=0.009$) và không còn khác biệt có ý nghĩa so với BERT tinh chỉnh ($\Delta=+0.015$, $p_{\mathrm{Holm}}=0.264$). Khi bỏ hẳn ghi chú, mô hình dung hợp vẫn đạt 0.926, tức ghi chú gần như không đóng góp. Trong temporal split, mô hình dung hợp giữ mức 0.879 và vẫn thấp hơn CatBoost (0.936). RQ3 không bị ảnh hưởng vì dùng ghi chú đã che mọi con số. RQ4 và phân tích lỗi vẫn dùng mô hình gốc.

\begin{table}[!t]\centering\small
\caption{Macro AUROC trước và sau khi che giờ khám (trung bình $\pm$ SD qua 5 seed với tập test, qua 5 fold với grouped CV). Ký hiệu ``-'' là không chạy.}
\label{tab:time_masked}
\begin{adjustbox}{max width=\columnwidth}\begin{tabular}{@{}lcccc@{}}\toprule
& \multicolumn{2}{c}{Tập test} & \multicolumn{2}{c}{Grouped CV} \\ \cmidrule(lr){2-3}\cmidrule(l){4-5}
Mô hình & Gốc & Che giờ & Gốc & Che giờ \\ \midrule
Logistic Regression & 0.945 & 0.945 & 0.909 $\pm$ 0.021 & 0.908 $\pm$ 0.021 \\
CatBoost & 0.925 $\pm$ 0.003 & 0.925 $\pm$ 0.003 & 0.892 $\pm$ 0.036 & 0.892 $\pm$ 0.036 \\
FT-Transformer & 0.929 $\pm$ 0.019 & 0.929 $\pm$ 0.019 & - & - \\
TF-IDF + LR & 0.917 & 0.842 & 0.904 $\pm$ 0.084 & 0.827 $\pm$ 0.103 \\
Bio\_ClinicalBERT (đóng băng) & 0.899 $\pm$ 0.027 & 0.804 $\pm$ 0.014 & 0.833 $\pm$ 0.064 & 0.733 $\pm$ 0.085 \\
Bio\_ClinicalBERT (fine-tune) & 0.975 $\pm$ 0.004 & 0.915 $\pm$ 0.018 & 0.894 $\pm$ 0.148 & 0.868 $\pm$ 0.077 \\
Concat fusion & 0.929 $\pm$ 0.021 & 0.928 $\pm$ 0.022 & - & - \\
\textbf{Cross-attention (đóng băng)} & 0.956 $\pm$ 0.008 & 0.924 $\pm$ 0.014 & 0.949 $\pm$ 0.016 & 0.896 $\pm$ 0.031 \\
Cross-attention (fine-tune) & 0.961 $\pm$ 0.015 & 0.919 $\pm$ 0.011 & - & - \\
Ensemble CatBoost + BERT-FT & 0.978 $\pm$ 0.003 & 0.936 $\pm$ 0.009 & 0.931 $\pm$ 0.066 & 0.884 $\pm$ 0.073 \\
\bottomrule\end{tabular}\end{adjustbox}\end{table}

\subsection{Phân tích lỗi}
```

### B9. Phần kết quả RQ2, câu cuối (dòng 142) `GIỜ KHÁM` `ƯU TIÊN 3`

- [x] Đã sửa

Thêm giờ khám.

**Tìm:**
```latex
Ghi chú trong đoàn hệ này mã hóa lại sinh hiệu và tuổi -- hai ``phương thức'' chồng lấp thông tin.
```
**Thay bằng:**
```latex
Ghi chú trong đoàn hệ này mã hóa lại sinh hiệu và tuổi nên hai ``phương thức'' chồng lấp thông tin. Biến thể bỏ sinh hiệu còn giữ giờ khám, và khi che thêm giờ thì BERT chỉ còn 0.767.
```

### B10. Phần kết quả RQ1, câu cuối (dòng 137) `GIỜ KHÁM` `ƯU TIÊN 2`

- [x] Đã sửa

Dẫn người đọc tới kết quả sau khi che giờ.

**Tìm:**
```latex
Thứ hạng mô hình vì vậy không bền trên đoàn hệ ít bệnh nhân gốc.
```
**Thay bằng:**
```latex
Thứ hạng mô hình vì vậy không bền trên đoàn hệ ít bệnh nhân gốc, và còn thay đổi khi che giờ khám trong ghi chú (Mục~\ref{sec:time_masked}).
```

### B11. Phần hệ thống, câu về độ trễ (dòng 132) `ĐỘ TRỄ` `ƯU TIÊN 1`

- [x] Đã sửa

Lần đo này chỉ chạy BM25, giống chỗ bạn đã sửa ở báo cáo nhóm 6.

**Tìm:**
```latex
giải trình $p_{50}=\latPfiftyExplain$\,ms.
```
**Thay bằng:**
```latex
giải trình (chỉ BM25) $p_{50}=\latPfiftyExplain$\,ms.
```

### B12. Phần giới thiệu, ý (iv) của câu đóng góp (dòng 71) `TÁI LẬP` `ƯU TIÊN 1`

- [x] Đã sửa

Dữ liệu chưa công bố và bước tạo dữ liệu mỗi lần chạy ra một bộ khác. Kết quả che giờ nằm ở tệp riêng nên “mọi số liệu” cũng không còn đúng.

**Tìm:**
```latex
(iv) nguyên mẫu phần mềm tái lập được, mọi số liệu sinh từ một registry kết quả duy nhất.
```
**Thay bằng:**
```latex
(iv) nguyên mẫu phần mềm mã nguồn mở, các số liệu chính sinh từ một registry kết quả duy nhất.
```

### B13. Tóm tắt (dòng 58) `GIỜ KHÁM` `ƯU TIÊN 3`

- [x] Đã sửa

Nêu phát hiện mới và kết quả sau khi che giờ.

**Tìm:**
```latex
cho thấy tín hiệu văn bản chủ yếu là sinh hiệu và tuổi được chép lại.
```
**Thay bằng:**
```latex
cho thấy tín hiệu văn bản chủ yếu là các con số được chép lại. Phân tích bổ sung phát hiện giờ khám còn sót trong ghi chú làm lộ nhãn COPD. Sau khi che giờ và huấn luyện lại, AUROC của mô hình văn bản còn 0.915 và của mô hình dung hợp còn 0.924, đều thấp hơn Logistic Regression chỉ dùng bảng (0.945).
```


---

## Sau khi sửa

- [ ] Biên dịch lại cả hai file. Báo cáo dung hợp dùng XeLaTeX.
- [ ] Tìm "??" trong PDF. Nếu có, tức là chưa thêm mục BẮT BUỘC hoặc cần biên dịch thêm lần nữa.
- [ ] Kiểm tra mục lục và danh sách bảng của báo cáo nhóm 6 đã có mục 6.7 và Bảng 6.9.

## Những chỗ không cần sửa

- Các bảng và hình RQ1 đến RQ5. Đây là kết quả gốc theo kế hoạch đăng ký trước nên giữ nguyên.
- RQ3 và RQ5. Hai phần này không bị giờ khám ảnh hưởng.
- Tám chỗ đã sửa lần trước và bảng phân công.
