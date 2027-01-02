# Kịch bản thuyết trình – Hệ thống chẩn đoán y tế đa phương thức (Nhóm 6)

Đi kèm `Slide_Nhom_6_M-CDSS_v2.pptx` (15 slide).

**Cách đọc:** phần trích dẫn (`>`) là lời nói. **Chỉ vào** là chỗ hướng mắt người nghe. **Nếu bị hỏi** là lưu ý riêng cho người nói, không đọc lên.

**Thông điệp chính:** mô hình dung hợp *không* có điểm cao nhất trên tập kiểm thử. Giá trị của nó là vẫn hoạt động tốt khi ghi chú mất thông tin, và ổn định hơn khi đổi nhóm bệnh nhân. Tất cả đo trên dữ liệu bán tổng hợp.

## Thời gian

| Slide | Nội dung | Thời gian |
| :---: | :--- | :---: |
| 1 | Bài toán và dữ liệu | 50 giây |
| 2 | Nhắc lại giữa kỳ: ba mô hình đơn lẻ | 45 giây |
| 3 | Nhắc lại giữa kỳ: điểm mù của từng nguồn | 35 giây |
| 4 | Ba hướng giải quyết | 35 giây |
| 5 | Kiến trúc dung hợp | 50 giây |
| 6 | Kết quả trên tập kiểm thử | 50 giây |
| 7 | Vì sao vẫn cần dung hợp | 70 giây |
| 8 | Phân tích lỗi | 50 giây |
| 9 | Ba hồ sơ minh họa | 45 giây |
| 10 | Độ tự tin và lợi ích khi dùng | 50 giây |
| 11 | Vì sao chưa dùng thật được | 40 giây |
| 12 | Giải trình có dẫn chứng | 50 giây |
| 13 | So sánh với các nghiên cứu khác | 50 giây |
| 14 | Tổng kết | 45 giây |
| 15 | Cảm ơn | 10 giây |
| | **Tổng** | **khoảng 11 phút 15 giây** |

Chưa tính demo sau slide 12 (khoảng 3 phút 30 giây, xem `KICH_BAN_DEMO.md`). Cả buổi khoảng 14 phút 45 giây.

---

## Slide 1 – Bìa · 50 giây

> Kính chào thầy cô và các bạn. Nhóm 6 xin trình bày đề tài hệ thống chẩn đoán y tế đa phương thức.
>
> Hen phế quản, COPD, suy tim và viêm phổi đều có thể gây khó thở, nhưng cách điều trị rất khác nhau. Để phân biệt, bác sĩ xem cả con số, như SpO2 hay xét nghiệm máu, và cả ghi chú bệnh án. Câu hỏi của nhóm là: một mô hình đọc được cả hai nguồn có tốt hơn mô hình chỉ đọc một nguồn không?
>
> Nhóm dùng 2.000 hồ sơ bán tổng hợp, chia theo bệnh nhân, để cùng một bệnh nhân không nằm ở cả tập huấn luyện lẫn tập kiểm thử. Tập kiểm thử có 302 hồ sơ.

**Chuyển:** "Trước hết, nhóm xin nhắc lại kết quả ở giữa kỳ, khi thử từng nguồn dữ liệu riêng lẻ."

---

## Slide 2 – Nhắc lại giữa kỳ: ba mô hình đơn lẻ · 45 giây

**Chỉ vào:** cột cam ở biểu đồ trái, sau đó đường mục tiêu nét đứt ở biểu đồ phải.

> Đây là kết quả nhóm đã trình bày ở giữa kỳ. Ở biểu đồ bên trái, hai cột xám là mô hình chỉ đọc bảng số, đúng khoảng 66 đến 69%. Cột cam là mô hình chỉ đọc ghi chú, đúng hơn 85%.
>
> Biểu đồ bên phải là sai số hiệu chuẩn. Nói đơn giản, nếu mô hình tự tin 90% nhưng chỉ đúng 80%, thì nó lệch 10 điểm. Càng thấp càng tốt, và mục tiêu là dưới 5%. FT-Transformer lệch hơn 11%, tức là quá tự tin.

**Chuyển:** "Ghi chú có điểm cao hơn, nhưng không phải lúc nào cũng đúng."

**Nếu bị hỏi:** đây là kết quả một lần chạy (seed 42). Kết quả nhiều lần chạy ở slide 6.

---

## Slide 3 – Nhắc lại giữa kỳ: điểm mù của từng nguồn · 35 giây

**Chỉ vào:** ô đỏ của ca 1, rồi ô đỏ của ca 2.

> Giữa kỳ, nhóm cũng đã nêu hai ca mà hai mô hình trả lời trái ngược nhau. Ca thứ nhất là bệnh nhân hen. Mô hình bảng số đoán nhầm thành COPD, còn mô hình ghi chú đoán đúng. Ca thứ hai thì ngược lại: bảng số đoán đúng COPD, còn ghi chú nhầm thành suy tim.
>
> Mỗi nguồn sai ở một chỗ khác nhau, nên có thể bù cho nhau.

**Chuyển:** "Từ những vấn đề này, nhóm chọn ba hướng giải quyết."

**Nếu bị hỏi:** nhóm chưa đo được vì sao từng mô hình sai (chưa có SHAP hay phân tích attention). Đây là ví dụ, không phải thống kê.

---

## Slide 4 – Ba hướng giải quyết · 35 giây

**Chỉ vào:** từng cột, từ ô đỏ xuống ô xanh.

> Giữa kỳ để lại ba vấn đề, và mỗi vấn đề có một hướng giải quyết.
>
> Mỗi nguồn đều có điểm mù, nên nhóm dung hợp cả hai. Mô hình có thể tự tin quá mức, nên nhóm hiệu chuẩn lại xác suất. Và mô hình chỉ đưa ra tên bệnh, nên nhóm bổ sung phần giải trình có dẫn chứng từ bệnh án và phác đồ.

**Chuyển:** "Bắt đầu với hướng thứ nhất: mô hình dung hợp."

**Nếu bị hỏi:** hiệu chuẩn chưa đạt mục tiêu dưới 5%, kết quả ở slide 10.

---

## Slide 5 – Kiến trúc dung hợp · 50 giây

**Chỉ vào:** đi từ trái sang phải theo mũi tên.

> Mô hình có hai nhánh. Nhánh trên đọc 13 biến trong bảng và tóm tắt thành một vector đại diện cho bệnh nhân. Nhánh dưới đọc ghi chú và biến mỗi từ thành một vector.
>
> Hai nhánh gặp nhau ở cross-attention. Có thể hình dung bảng số là người đặt câu hỏi: với tình trạng này, phần nào trong ghi chú đáng chú ý? Sau đó, một cổng quyết định nên tin mỗi nguồn bao nhiêu. Cuối cùng, bước hiệu chuẩn giúp mô hình bớt tự tin quá mức, rồi đưa ra xác suất cho bốn bệnh.
>
> Vì giữ nguyên trọng số BERT, mô hình huấn luyện được trên GPU 4 GB.

**Chuyển:** "Kiến trúc này cho kết quả thế nào?"

**Nếu bị hỏi:** 13 biến gồm 9 biến số và 4 biến phân loại. Hệ số hiệu chuẩn T = 1,21, học trên 273 hồ sơ kiểm định.

---

## Slide 6 – Kết quả trên tập kiểm thử · 50 giây

**Chỉ vào:** hai thanh dưới cùng, thanh xanh đậm, rồi bảng bên phải.

> Biểu đồ xếp các mô hình theo AUROC, tức khả năng xếp đúng thứ tự nguy cơ: 0,5 là đoán ngẫu nhiên, 1 là hoàn hảo.
>
> Cao nhất là ensemble, 0,978, rồi đến BERT-FT, tức BERT được huấn luyện thêm và chỉ đọc ghi chú, 0,975. Mô hình nhóm chọn là thanh xanh đậm, đạt 0,956. Như vậy mô hình của nhóm không đứng đầu trên tập này.
>
> So với các mô hình bảng số, mô hình của nhóm có điểm cao hơn, và hơn rõ rệt so với CatBoost. So với FT-Transformer và Logistic Regression thì chưa đủ bằng chứng.

**Chuyển:** "Vậy tại sao nhóm vẫn chọn mô hình dung hợp?"

**Nếu bị hỏi:** mô hình được chọn theo quy tắc đặt ra trước khi xem kết quả kiểm thử. Nhiều hồ sơ có chung bệnh nhân gốc nên giá trị p lạc quan hơn thực tế. Giá trị p khi so với từng mô hình: Ensemble 0,009; BERT-FT 0,012; CatBoost 0,010; FT-Transformer 0,516; Logistic Regression 0,456. Dưới 0,05 thì bảng ghi là “rõ rệt”.

---

## Slide 7 – Vì sao vẫn cần dung hợp · 70 giây

Slide quan trọng nhất. Nói chậm, dừng một nhịp sau mỗi con số.

**Chỉ vào:** các cột ở biểu đồ trái từ trái sang phải, sau đó Phần 3 ở biểu đồ phải, cuối cùng là khung giới hạn.

> Ghi chú trong dữ liệu có chép lại sinh hiệu, tức là lặp lại các con số trong bảng. Nhóm thử che hết con số trong ghi chú. BERT rơi từ 0,974 xuống 0,679, còn mô hình dung hợp vẫn giữ được 0,920 nhờ còn nhánh bảng số.
>
> Khi mất hẳn ghi chú, BERT về mức đoán ngẫu nhiên, còn mô hình dung hợp vẫn đạt 0,902.
>
> Biểu đồ bên phải chia dữ liệu thành năm phần theo nhóm bệnh nhân và lần lượt kiểm thử. BERT có một phần tụt xuống 0,63. Mô hình dung hợp đều đặn hơn, trung bình năm phần là 0,949.
>
> Tuy vậy, vẫn có lúc mô hình này thua. Khi học trên bệnh nhân đến khám trước và thử trên bệnh nhân đến khám sau, nó chỉ đạt 0,879, còn CatBoost đạt 0,936.

**Nếu bị hỏi:**
- Mất toàn bộ bảng số thì mô hình còn 0,678. Hướng khắc phục là ẩn ngẫu nhiên từng nguồn khi huấn luyện.
- Khi chỉ bỏ phần sinh hiệu và xét nghiệm, BERT vẫn đạt 0,905. Vì vậy hãy nói BERT "phụ thuộc nhiều vào con số", đừng nói "chỉ học thuộc con số".
- Kiểm định chéo được bổ sung sau khi đã xem kết quả kiểm thử.
- Vì sao 0,974 và 0,954 (cột "Ghi chú gốc") khác 0,975 và 0,956 ở slide 6: slide 6 là trung bình 5 lần chạy, còn thí nghiệm che ghi chú là trung bình 3 lần chạy.

---

## Slide 8 – Phân tích lỗi · 50 giây

**Chỉ vào:** ô đỏ 35, số 22% ở cột "Tỷ lệ đúng", rồi hai ô vàng 9 và 9.

> Mỗi hàng là bệnh thật, mỗi cột là bệnh mô hình đoán. Mô hình đoán sai 62 trên 302 ca, nhiều nhất là viêm phổi.
>
> Với viêm phổi, mô hình chỉ nhận ra 12 trên 54 ca, tức 22%, và 35 ca bị nhầm thành hen. Cả 54 ca này đến từ một bệnh nhân gốc khoảng 82 tuổi, trong khi viêm phổi ở tập huấn luyện chủ yếu khoảng 100 tuổi. Nhiều khả năng mô hình đã dựa vào tuổi thay vì dấu hiệu bệnh.
>
> Nhóm lỗi thứ hai là hen và COPD, nhầm qua lại 18 ca. Hai bệnh này vốn khó phân biệt nếu không đo chức năng hô hấp.

**Nếu bị hỏi:** suy tim đúng 100% nhưng cũng chỉ từ một bệnh nhân gốc, nên nhóm không coi đây là thành tích. Số liệu trong bảng là của mô hình nhóm chọn, lần chạy seed 101, sau hiệu chuẩn.

---

## Slide 9 – Ba hồ sơ minh họa · 45 giây

**Chỉ vào:** ba con số lớn, lần lượt từ trái sang phải.

> Quay lại hai ca lúc đầu. Ca hen 18 tuổi, mô hình dung hợp đoán đúng, nhưng chỉ với 58%, tức là vẫn còn phân vân với COPD. Ca COPD cũng đoán đúng, với gần 93%.
>
> Ca thứ ba là ca mới, nằm trong nhóm 35 ca viêm phổi vừa nói, và là ca sai. Bệnh nhân viêm phổi bị đoán thành hen, với độ tự tin 93%. Đây là kiểu lỗi nguy hiểm nhất: sai mà rất tự tin. Vì vậy hệ thống chỉ hỗ trợ, không thay thế bác sĩ.

**Nếu bị hỏi:** các con số % là xác suất mô hình đưa ra sau hiệu chuẩn.

**Chuyển:** "Câu hỏi tiếp theo là xác suất của mô hình đáng tin đến đâu."

---

## Slide 10 – Độ tự tin và lợi ích khi dùng · 50 giây

**Chỉ vào:** đường mục tiêu nét đứt bên trái, sau đó thanh đầu và thanh cuối bên phải.

> Trang này trả lời hai câu hỏi. Thứ nhất, độ tự tin của mô hình có đáng tin không? Nhóm đo bằng sai số hiệu chuẩn, gọi tắt là ECE, tức là độ tự tin lệch thực tế bao nhiêu. Nhóm đã thử ba cách chỉnh, tốt nhất cũng chỉ xuống 7,73%, chưa đạt mục tiêu dưới 5%. Vậy là chưa đủ tin.
>
> Thứ hai, dùng mô hình có lợi không? Giả sử cần chọn người đi siêu âm tim để tìm suy tim. Nếu siêu âm tất cả thì có 196 hồ sơ siêu âm thừa. Theo mô hình thì chỉ thừa 16, mà vẫn tìm đủ 106 hồ sơ suy tim. Vì vậy điểm lợi ích của mô hình cao hơn, 0,345 so với 0,279.
>
> Tuy nhiên, 106 hồ sơ này đều được sinh ra từ dữ liệu của cùng một bệnh nhân, nên đây chỉ là minh họa, chưa phải bằng chứng lâm sàng.

**Nếu bị hỏi:**

- **Siêu âm thừa là gì:** người không bị suy tim mà vẫn bị đưa đi kiểm tra. "Siêu âm" là nói gọn cho xét nghiệm NT-proBNP và siêu âm tim sớm.
- **Chọn ai đi siêu âm:** người có nguy cơ suy tim từ 10% trở lên theo mô hình.
- **Cách tính điểm lợi ích (net benefit, lợi ích ròng):** mỗi ca tìm đúng cộng 1, mỗi ca siêu âm thừa trừ 1/9 (theo ngưỡng 10%), rồi chia cho 302 hồ sơ. Mô hình: (106 − 16 ÷ 9) ÷ 302 = 0,345. Siêu âm tất cả: (106 − 196 ÷ 9) ÷ 302 = 0,279.
- **Vì sao 106 hồ sơ mà chỉ một bệnh nhân:** 2.000 hồ sơ được sinh từ 478 bệnh nhân mô phỏng, riêng 106 hồ sơ suy tim trong tập kiểm thử đều từ một bệnh nhân.
- **So với CatBoost:** chênh lệch rất nhỏ (0,345 so với 0,339), không nên nói mô hình vượt trội.

---

## Slide 11 – Vì sao chưa dùng thật được · 40 giây

**Chỉ vào:** thanh đỏ, sau đó hai khung xám và khung kết luận bên phải.

> Mô hình đã dùng cho bệnh nhân thật được chưa? Câu trả lời là chưa, vì ba lý do.
>
> Một, kết quả không đều giữa các nhóm. Người từ 65 tuổi chỉ đạt 0,814, thấp nhất trong các nhóm, vì phần lớn là ca viêm phổi, bệnh mô hình nhầm nhiều nhất. Hai, dữ liệu là bán tổng hợp, 302 hồ sơ kiểm thử chỉ sinh ra từ 62 bệnh nhân. Ba, mô hình chưa được thử trên dữ liệu bên ngoài.
>
> Vì vậy nhóm tự đánh giá nguy cơ sai lệch là cao.

**Nếu bị hỏi:**

- **Dựa vào đâu để nói nguy cơ sai lệch cao:** nhóm tự chấm theo PROBAST+AI, công cụ quốc tế để đánh giá nguy cơ sai lệch của mô hình dự đoán.
- **Báo cáo có theo chuẩn không:** nhóm đã đối chiếu 27 mục cần báo cáo của TRIPOD+AI.
- **Mô hình có công bằng giữa các nhóm không:** chưa kết luận được, vì nhiều nhóm không có đủ cả 4 bệnh và không có hồ sơ nào đang hút thuốc.
- **Số liệu của mô hình nào:** mô hình nhóm chọn, trên 302 hồ sơ kiểm thử.

**Chuyển:** "Phần cuối là cách hệ thống giải thích kết quả cho bác sĩ."

---

## Slide 12 – Giải trình có dẫn chứng · 50 giây

**Chỉ vào:** lần lượt bốn hình từ trái sang phải. Ở hình 3, chỉ câu trích rồi nhãn xanh bên dưới. Ở hình 4, chỉ đúng câu đó được tô xanh trong bệnh án, rồi mũi tên vòng về bước 3.

> Hệ thống không chỉ đưa ra tên bệnh mà còn kèm dẫn chứng. Đầu tiên, hệ thống chọn hai bệnh có xác suất cao nhất từ mô hình dung hợp, rồi tìm ba đoạn phác đồ liên quan.
>
> Tiếp theo, một mô hình ngôn ngữ lớn chạy ngay trên máy sẽ trích từng câu và giải thích. Ví dụ, câu "Viêm mũi dị ứng theo mùa, mẹ bị hen" được xếp là gợi ý hen. Sau đó, hệ thống tìm lại đúng câu này trong bệnh án. Có thì tô sáng, không có thì loại và mô hình phải sửa.
>
> Như vậy dẫn chứng là câu có thật, nhưng suy luận y khoa của mô hình vẫn có thể sai và cần bác sĩ đánh giá.

**Nếu bị hỏi:**

- **Thông tin cá nhân được che ở đâu:** che trước khi ghi chú vào mô hình dự đoán và LLM, nên cả hai chỉ đọc bản đã che.
- **Hai thanh xanh ở hình 1 là ca nào:** chỉ là hình minh họa, không phải số của một ca cụ thể.
- **Ví dụ trên slide lấy từ đâu:** kết quả thật của LLM trên một ca tự soạn, hen so với COPD. Ca này khác ca 1 trong phần demo.
- **Dùng LLM nào:** Qwen3-4B-Instruct, chạy bằng Ollama trên máy của nhóm, nên bệnh án không bị gửi ra ngoài.
- **LLM có quyết định chẩn đoán không:** không. Hai bệnh để so sánh do mô hình dự đoán chọn, LLM không được đổi.
- **LLM xếp câu đúng bao nhiêu:** trên 14 ca thử không dùng để chỉnh, 52/52 câu được xếp đúng phía, dùng 52/58 dữ kiện. Ca thử ngắn, tự soạn, nhãn do AI gán. Khi dùng AI đọc lại 24 ghi chú dài hơn, ít nhất 7 câu trả lời có một ý sai rõ. Vì vậy đây chưa phải bằng chứng về độ đúng y khoa.
- **Có loại bỏ hoàn toàn ảo giác không:** không. Kiểm chứng chặn được trích dẫn, số liệu và mã phác đồ không có nguồn, nhưng không phát hiện được suy luận y khoa sai.
- **LLM lỗi thì sao:** hệ thống chuyển sang xếp câu theo luật cố định và hiện cảnh báo. Trên cùng 14 ca, chế độ này xếp đúng 34/34 câu nhưng chỉ dùng được 34/58 dữ kiện.
- **Tốc độ:** khoảng 27 giây mỗi ca (trung vị trên 14 ca ngắn), đo trên laptop có GPU 4 GB. Ghi chú dài mất khoảng 63 giây. Riêng phần dự đoán trên CPU mất khoảng 0,76 giây, không gồm LLM.
- **Dò lại có chính xác không:** trên 50 ca kiểm thử, 199/200 dẫn chứng thật được tìm đúng vị trí, và cả 50 câu nhóm cố ý chèn vào đều bị phát hiện. Hai số này đo trên bản cũ, khi chưa dùng LLM, và chưa đo lại.
- **Giải trình có phải là lý do của mô hình dự đoán không:** không. Phần giải trình chạy tách riêng, nên không cho biết mô hình dự đoán đã dựa vào đâu.
- **Ai kiểm tra lập luận y khoa:** phần này cần bác sĩ đánh giá, nhóm chưa làm.
- **Phác đồ lấy từ đâu:** 64 đoạn từ GINA, GOLD, ESC và Bộ Y tế. Phần truy xuất được đo bằng mô hình ngữ nghĩa all-mpnet-base-v2 kết hợp tìm theo từ khóa.

**Chuyển:** "Sau đây, nhóm xin chạy thử hệ thống trên ca 1. Phần demo dùng chế độ luật cố định để chạy nhanh và cho kết quả lặp lại được."

---

## Slide 13 – So sánh với các nghiên cứu khác · 50 giây

**Chỉ vào:** cột "Họ hơn nhóm", cột "Nhóm hơn họ", rồi khung bốn hạn chế bên dưới.

> Đây là bốn nghiên cứu cũng kết hợp bảng số và ghi chú. Nhóm so cách làm, không so độ chính xác.
>
> Họ khai thác dữ liệu kỹ hơn, ví dụ theo dõi chỉ số theo giờ, hoặc cho hai nguồn đối chiếu qua lại. Bù lại, hệ thống của nhóm vẫn dự đoán được khi không có ghi chú, và chỉ ra đúng câu trong bệnh án kèm phác đồ.
>
> Từ đó nhóm thấy bốn hạn chế của mình. Một, chỉ xem chỉ số tại một thời điểm. Hai, chỉ cho bảng số hỏi ghi chú, chưa có chiều ngược lại. Ba, mỗi lần chỉ chọn một trong bốn bệnh, dù người bệnh có thể mắc nhiều bệnh. Bốn, phác đồ mới dùng để giải thích, chưa giúp mô hình dự đoán.

**Nếu bị hỏi:**

- **Nguồn và tên kỹ thuật của từng cách:**
  - Yang & Wu, EMNLP 2021 (arXiv 2110.15763): cổng chú ý, một nguồn làm chính, các nguồn khác điều chỉnh.
  - Zhang và cộng sự, ICML 2023 (arXiv 2210.12156): chú ý chéo hai chiều xen với tự chú ý.
  - MEDFuse, 2024 (arXiv 2407.12309): LLM 8B đọc ghi chú, transformer tách đặc trưng chung và riêng.
  - EMERGE, 2024 (arXiv 2406.00036): chú ý chéo hai chiều, thêm đồ thị tri thức PrimeKG.
  - Nhóm: chú ý chéo một chiều (bảng số hỏi, ghi chú trả lời), rồi một cổng cân hai nguồn.
- **Từng hạn chế rút ra từ bài nào:** theo dõi theo thời gian từ Yang & Wu và Zhang; đối chiếu hai chiều từ Zhang và EMERGE; nhận nhiều bệnh cùng lúc từ MEDFuse; đưa kiến thức y khoa vào dự đoán từ EMERGE.
- **Khắc phục bốn hạn chế này thì có chắc tốt hơn không:** chưa biết, nhóm chưa thử. Đây là khác biệt về thiết kế, cần thí nghiệm mới kết luận được.
- **Chú ý chéo có chắc tốt hơn cổng của Yang & Wu không:** không. Chính bài đó đã thử chú ý chéo và thấy kém cơ chế cổng của họ trên hai bài toán của họ. Nhóm chỉ hơn ở chỗ bảng số dò được tới từng từ; chưa so trực tiếp với cách của họ.
- **Sao không ghép nối hai nguồn cho đơn giản:** trên tập kiểm thử của nhóm, trung bình 5 lần huấn luyện, chú ý chéo đạt AUROC 0,956, ghép nối đạt 0,929. Nhưng khi mất ghi chú thì ghép nối lại cao hơn (0,931 so với 0,902).
- **Dự đoán khi không có ghi chú tốt đến đâu:** AUROC 0,902, vẫn thấp hơn CatBoost chỉ dùng bảng số (0,925). Zhang, Yang & Wu loại bệnh nhân không có ghi chú khỏi dữ liệu nên không thử trường hợp này. Không nói đây là điểm chỉ nhóm mới có.
- **EMERGE cũng kiểm tra lại với ghi chú mà:** đúng, họ kiểm tra các khái niệm LLM trích ra có trong ghi chú không. Điểm khác là nhóm tô sáng đúng vị trí câu cho bác sĩ đọc lại và dẫn phác đồ. Ngược lại, kiến thức của họ đi vào mô hình dự đoán, còn phần giải trình của nhóm chạy tách riêng.

**Chuyển:** "Cuối cùng, nhóm xin tổng kết."

---

## Slide 14 – Tổng kết · 45 giây

**Chỉ vào:** khung xanh bên trái, sau đó khung hồng bên phải.

> Nhóm đã làm được ba việc. Hệ thống kết hợp được bảng số và ghi chú, và vẫn dự đoán được khi mất ghi chú. Kết quả ổn định nhất khi đổi nhóm bệnh nhân trong kiểm định chéo. Phần giải trình dùng câu có thật trong bệnh án, kèm phác đồ.
>
> Về hạn chế, độ chính xác chưa dẫn đầu và chưa đồng đều giữa các bệnh. Mức tự tin của mô hình cũng chưa phản ánh đúng khả năng đoán đúng.
>
> Trở lại câu hỏi đầu bài: đọc cả hai nguồn có tốt hơn chỉ đọc một nguồn không? Câu trả lời là chưa cho điểm cao nhất, nhưng kết quả ổn định hơn. Hệ thống hiện chỉ phù hợp để nghiên cứu, chưa dùng được cho bệnh nhân thật.

**Nếu bị hỏi:**

- **Vì sao nói "ổn định nhất":** chỉ đúng với kiểm định chéo 5 phần: 0,949 ± 0,016, dao động ít nhất trong các mô hình. Khi chia dữ liệu theo thời gian, mô hình nhóm chọn đạt 0,879, kém CatBoost (0,936).
- **Khi mất ghi chú còn tốt đến đâu:** AUROC 0,902, thấp hơn CatBoost chỉ dùng bảng số (0,925).
- **Chưa đồng đều giữa các bệnh là bệnh nào:** yếu nhất ở viêm phổi, xem slide 8.
- **Mức tự tin lệch bao nhiêu:** sai số hiệu chuẩn vẫn trên mục tiêu 5%, xem slide 10.
- **Sao không nhắc dữ liệu bán tổng hợp:** đã nêu ở slide 11. Đây vẫn là lý do chính khiến hệ thống chưa dùng được cho bệnh nhân thật.
- **Bước tiếp theo là gì:** kiểm chứng trên dữ liệu thật, mời bác sĩ đánh giá giải trình, rồi thử khắc phục bốn hạn chế ở slide 13.

---

## Slide 15 – Cảm ơn · 10 giây

> Nhóm em xin cảm ơn thầy cô và các bạn đã lắng nghe.

---

## Câu hỏi hội đồng có thể hỏi

| Câu hỏi | Gợi ý trả lời |
| :--- | :--- |
| BERT và ensemble cao hơn, sao không chọn? | Cấu hình được chọn theo quy tắc đặt trước khi xem kết quả kiểm thử. BERT giảm còn 0,679 khi che con số trong ghi chú. Trong kiểm định chéo, ensemble đạt 0,931 ± 0,066, dao động nhiều hơn mô hình nhóm chọn (0,949 ± 0,016). |
| Dung hợp có thật sự hơn mô hình bảng số không? | Hơn CatBoost có ý nghĩa thống kê trên tập kiểm thử. So với FT-Transformer và Logistic Regression thì chưa đủ bằng chứng. Khi chia theo thời gian, CatBoost lại cao hơn (0,936 so với 0,879). |
| Mất ghi chú thì sao không dùng luôn CatBoost? | Khi mất hẳn ghi chú, CatBoost đạt 0,925, cao hơn 0,902 của mô hình dung hợp. Lợi thế của dung hợp là một mô hình dùng được cho cả hai trường hợp. |
| AUROC cao mà sao F1 chỉ khoảng 0,72? | AUROC đo khả năng xếp hạng. Macro-F1 xét nhãn cuối cùng và tính đều cho bốn bệnh, nên bị viêm phổi (F1 = 0,358) kéo xuống. |
| Dữ liệu có phải của bệnh nhân thật không? | Không. Đây là dữ liệu bán tổng hợp từ Synthea và MTSamples; 2.000 hồ sơ sinh từ 478 bệnh nhân gốc. |
| Làm sao tránh rò rỉ dữ liệu? | Chia theo bệnh nhân và nguồn ghi chú, che tên chẩn đoán trong ghi chú, điền giá trị thiếu chỉ dựa trên tập huấn luyện. |
| Sai số hiệu chuẩn chưa đạt thì có dùng được xác suất không? | Chưa nên dùng để ra quyết định. Ca viêm phổi đoán sai với độ tự tin 93% cho thấy điều đó. |
| Không dùng LLM thì giải trình thế nào? | Hệ thống xếp câu theo luật cố định, nhanh và cho kết quả lặp lại được. Đây là chế độ dự phòng khi LLM lỗi, và là chế độ dùng trong demo. |
| Đối chiếu tốt nghĩa là không còn ảo giác? | Không. Phép đo chỉ xác nhận câu trích có trong bệnh án. Tính đúng đắn y khoa cần bác sĩ đánh giá. |
| Dự đoán mất bao lâu, đo ở đâu? | Khoảng 0,76 giây, không gồm LLM. Đo trực tiếp trong tiến trình trên máy Windows, CPU 20 luồng, 100 yêu cầu sau khi đã khởi động. Lần gọi đầu mất khoảng 2 giây. |
