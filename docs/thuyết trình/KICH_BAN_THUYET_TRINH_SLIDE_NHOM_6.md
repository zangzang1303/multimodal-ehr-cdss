# Kịch bản thuyết trình – Hệ thống chẩn đoán y tế đa phương thức (Nhóm 6)

Đi kèm `Slide_Nhom_6_M-CDSS (1).pdf` (15 trang). Số liệu đã đối chiếu với `results/registry.json` bản 27/11/2026.

**Cách dùng:** phần trích dẫn (`>`) là lời nói. "Chỉ vào" là chỗ cần hướng mắt người nghe. "Lưu ý" chỉ dành cho người nói, không đọc lên.

**Số trang:** kịch bản dùng số trang của file PDF. Số in ở góc slide lớn hơn 1 đơn vị (trang PDF 2 in là "3 / 19").

## Phân công và thời gian

| Trang PDF | Nội dung | Người nói | Thời gian |
| :---: | :--- | :--- | :---: |
| 1–4 | Bài toán, dữ liệu, ba mô hình đơn lẻ | Lê Tuấn Cảnh | 2,5 phút |
| 5–9 | Kiến trúc dung hợp, kết quả, phân tích lỗi | Nguyễn Nho Dương | 4 phút |
| 10–12 | Ca bệnh, hiệu chuẩn, phân nhóm | Lê Tuấn Cảnh | 2 phút |
| 13–15 | Giải trình, tốc độ, so sánh, kết luận | Nguyễn Văn Cường | 2,5 phút |
| | **Tổng** | | **khoảng 11 phút** |

Đây là thời gian đọc liền, ước tính ở tốc độ khoảng 180 tiếng/phút. Tính cả lúc chỉ slide, ngắt nghỉ và chuyển người, nên dự trù 13–14 phút. Nếu chỉ có 8–10 phút, dùng "Bản rút gọn" ở cuối.

**Thông điệp cả nhóm cần nói thống nhất:** mô hình dung hợp *không* có điểm cao nhất trên tập test. Giá trị của nó là ổn định hơn giữa các nhóm bệnh nhân và không sụp khi ghi chú mất thông tin. Tất cả đo trên dữ liệu bán tổng hợp.

---

## Trang 1 – Bìa · Cảnh · 55 giây

> Kính chào thầy cô và các bạn. Nhóm 6 gồm Nguyễn Nho Dương, Lê Tuấn Cảnh và Nguyễn Văn Cường, xin trình bày đề tài hệ thống chẩn đoán y tế đa phương thức.
>
> Hen phế quản, COPD, suy tim và viêm phổi đều có thể khiến bệnh nhân khó thở, nhưng cách điều trị rất khác nhau. Để phân biệt, bác sĩ dựa vào cả con số, như SpO2 hay xét nghiệm máu, và cả ghi chú bệnh án. Câu hỏi của nhóm là: một mô hình đọc được cả hai nguồn có tốt hơn mô hình chỉ đọc một nguồn không?
>
> Nhóm dùng 2.000 hồ sơ bán tổng hợp, với phần bảng số từ Synthea và phần ghi chú có nguồn từ MTSamples. Dữ liệu được chia theo bệnh nhân, để một bệnh nhân không nằm ở cả tập huấn luyện lẫn tập kiểm thử. Tập kiểm thử có 302 hồ sơ.

**Chuyển:** "Đầu tiên, nhóm thử từng nguồn dữ liệu riêng lẻ."

---

## Trang 2 – Kết quả ba mô hình độc lập · Cảnh · 40 giây

**Chỉ vào:** dòng Bio_ClinicalBERT trong bảng, sau đó cột đỏ ở biểu đồ bên phải.

> Ở giai đoạn 1, nhóm huấn luyện ba mô hình. CatBoost và FT-Transformer chỉ đọc bảng số, còn Bio_ClinicalBERT chỉ đọc ghi chú.
>
> Mô hình văn bản dẫn đầu, với độ chính xác khoảng 85%, trong khi hai mô hình bảng số chỉ đạt 66 đến 69%.
>
> Biểu đồ bên phải là ECE, tức độ lệch giữa mức tự tin của mô hình và tỷ lệ đúng thực tế, càng thấp càng tốt. FT-Transformer lệch hơn 11%, vượt xa mục tiêu 5%. Đây là kết quả của một lần chạy; kết quả trung bình năm lần chạy sẽ có ở phần sau.

**Chuyển:** "Văn bản có điểm cao hơn, nhưng không phải lúc nào cũng đúng."

---

## Trang 3 – Điểm mù qua các ca bệnh · Cảnh · 35 giây

**Chỉ vào:** hai khung Ca 1 và Ca 2.

> Đây là những ca mà hai mô hình cho kết quả trái ngược nhau.
>
> Ca thứ nhất là một bệnh nhân nữ 18 tuổi bị hen. Mô hình bảng đoán nhầm thành COPD với độ tự tin gần 79%. Mô hình văn bản thì đoán đúng, trong ghi chú có nhắc đến ho, khó thở và thuốc hít.
>
> Ca thứ hai thì ngược lại. Bệnh nhân bị COPD, nhưng mô hình văn bản đoán thành suy tim, còn mô hình bảng lại đoán đúng.
>
> Như vậy, mỗi nguồn có những điểm mù riêng, và nguồn này có thể bù cho nguồn kia.

**Lưu ý:** các lý do ghi trong khung ("nhận diện từ khóa", "mỏ neo huyết động") là diễn giải của nhóm, chưa đo bằng SHAP hay attention. Nếu bị hỏi, hãy nói rõ như vậy.

---

## Trang 4 – Tổng kết giai đoạn 1 · Cảnh · 20 giây

**Chỉ vào:** lần lượt từng ý bên trái và hướng giải quyết tương ứng bên phải.

> Từ giai đoạn 1, nhóm rút ra ba điều.
>
> Một, mỗi nguồn đều có điểm mù, nên nhóm xây dựng mô hình dung hợp cả hai. Hai, xác suất thô chưa chắc đáng tin, nên cần hiệu chuẩn và kiểm định thống kê. Ba, bác sĩ cần biết lý do, nên hệ thống phải dẫn được bằng chứng từ bệnh án và phác đồ.

**Chuyển:** "Mời bạn Dương trình bày kiến trúc dung hợp và kết quả."

---

## Trang 5 – Kiến trúc dung hợp · Dương · 50 giây

**Chỉ vào:** đi từ trái sang phải: nhánh xanh dương, nhánh xanh lá, khối cam, khối Temperature Scaling.

> Mô hình có hai nhánh. Nhánh trên đọc 13 biến trong bảng, gồm 9 biến số và 4 biến phân loại, rồi nén thành một vector đại diện cho bệnh nhân. Nhánh dưới dùng Bio_ClinicalBERT để biến ghi chú thành một chuỗi vector, mỗi vector ứng với một token.
>
> Hai nhánh gặp nhau ở khối cross-attention. Có thể hình dung bảng số là người đặt câu hỏi: với tình trạng này, phần nào trong ghi chú đáng chú ý? Sau đó, một cổng học được sẽ quyết định tin vào bảng số bao nhiêu và tin vào ghi chú bao nhiêu.
>
> Cuối cùng, temperature scaling điều chỉnh lại xác suất để mô hình bớt tự tin quá mức. Phiên bản triển khai giữ nguyên trọng số BERT, nên huấn luyện được trên GPU 4 GB.

**Chuyển:** "Kiến trúc này cho kết quả thế nào?"

---

## Trang 6 – Bảng kết quả tổng hợp · Dương · 35 giây

**Chỉ vào:** ba dòng được tô màu: cam, xanh dương, xanh lá. Không đọc hết bảng.

> Bảng này so sánh các mô hình trên cùng 302 hồ sơ kiểm thử, phần lớn là trung bình của năm lần chạy. Xin thầy cô chú ý ba dòng được tô màu.
>
> Cao nhất về AUROC là ensemble giữa CatBoost và BERT, đạt 0,978. BERT fine-tune đạt 0,975. Mô hình cross-attention mà nhóm triển khai đạt 0,958.
>
> Nói thẳng là mô hình của nhóm không đứng đầu bảng. Nhóm đã chọn cấu hình này theo quy tắc đặt ra từ trước khi xem kết quả kiểm thử, và không đổi sang mô hình khác chỉ vì điểm test cao hơn.

**Lưu ý:** slide ghi "Cross-Attention vượt trội mọi mô hình bảng". Đừng đọc câu này. Mô hình chỉ hơn CatBoost có ý nghĩa thống kê (p = 0,010); so với FT-Transformer (p = 0,516) và Logistic Regression (p = 0,456) thì chưa.

---

## Trang 7 – Kiểm định thống kê · Dương · 35 giây

**Chỉ vào:** các thanh sai số ở biểu đồ trái, sau đó khung cảnh báo màu cam.

> Để biết chênh lệch là thật hay do ngẫu nhiên, nhóm dùng bootstrap 2.000 lần và hiệu chỉnh cho việc so sánh nhiều mô hình.
>
> Kết quả là cross-attention tốt hơn CatBoost có ý nghĩa thống kê. So với FT-Transformer thì chưa đủ bằng chứng để kết luận. Còn BERT fine-tune và ensemble thực sự cao hơn mô hình của nhóm trên tập test này.
>
> Tuy nhiên, nhiều hồ sơ kiểm thử có chung một bệnh nhân gốc, nên khoảng tin cậy ở đây hẹp hơn thực tế. Vì vậy nhóm làm thêm kiểm định chéo theo nhóm bệnh nhân.

**Chuyển:** "Kết quả kiểm định chéo này làm thay đổi bức tranh."

---

## Trang 8 – BERT fine-tune và cross-attention · Dương · 65 giây

Đây là trang quan trọng nhất. Nói chậm và dừng một nhịp sau mỗi con số.

**Chỉ vào:** biểu đồ A từ trái sang phải, rồi biểu đồ B.

> Vậy tại sao vẫn cần dung hợp, khi BERT có điểm cao hơn?
>
> Nhóm phát hiện ghi chú có chép lại sinh hiệu, tức là lặp lại chính các con số trong bảng. Khi che hết con số trong ghi chú, BERT rơi từ 0,974 xuống 0,679. Nghĩa là phần lớn điểm cao của BERT đến từ các con số được chép lại, không hẳn từ việc hiểu bệnh sử. Cross-attention vẫn giữ được 0,920 nhờ nhánh bảng.
>
> Khi mất hẳn ghi chú, BERT về mức đoán ngẫu nhiên là 0,5, còn cross-attention vẫn đạt 0,902.
>
> Biểu đồ dưới là kiểm định chéo năm phần trên toàn bộ 2.000 hồ sơ. Cross-attention đạt trung bình 0,949 và rất ổn định. BERT đạt 0,894, trong đó có một phần tụt xuống 0,633.
>
> Tóm lại, dung hợp không cho điểm cao nhất trên một tập test, nhưng ổn định hơn khi đổi nhóm bệnh nhân. Điểm yếu là chiều ngược lại: nếu mất toàn bộ bảng số, mô hình giảm còn khoảng 0,68.

**Lưu ý:** con số 0,678 khi mất bảng không có trên slide, nhưng nên chủ động nói vì đây là câu hội đồng dễ hỏi. Kiểm định chéo được bổ sung sau khi đã xem kết quả test (post-hoc); nếu được hỏi thì xác nhận.

---

## Trang 9 – Ma trận nhầm lẫn · Dương · 50 giây

**Chỉ vào:** ô viền đỏ (35 ca), sau đó hai ô viền cam (9 và 9).

> Mô hình sai 62 trên 302 ca, tập trung ở hai cụm.
>
> Cụm lớn nhất là viêm phổi. Trong 54 ca, mô hình chỉ nhận ra 12 ca, tức 22%, và nhầm 35 ca thành hen. Cả 54 hồ sơ này đến từ một bệnh nhân gốc khoảng 82 tuổi, trong khi viêm phổi ở tập huấn luyện chủ yếu quanh 100 tuổi. Nhiều khả năng mô hình đã học theo tuổi thay vì dấu hiệu bệnh.
>
> Cụm thứ hai là 18 ca nhầm qua lại giữa hen và COPD, hai bệnh vốn khó phân biệt nếu không đo chức năng hô hấp.
>
> Ngược lại, suy tim được nhận ra 100%, nhưng 106 ca đó cũng chỉ từ một bệnh nhân gốc, nên nhóm không coi đây là thành tích.

**Chuyển:** "Mời bạn Cảnh đi vào từng ca cụ thể."

---

## Trang 10 – Ba ca bệnh · Cảnh · 45 giây

**Chỉ vào:** thanh kết quả màu ở đầu mỗi cột.

> Nhóm quay lại hai ca ở giai đoạn 1 và thêm một ca lỗi mới.
>
> Ca một, bệnh nhân hen 18 tuổi: mô hình bảng từng đoán sai, nay mô hình dung hợp đoán đúng. Xác suất chỉ 58%, với COPD ở mức 41%, tức là mô hình còn phân vân.
>
> Ca hai, bệnh nhân COPD: BERT từng nhầm thành suy tim, nay mô hình dung hợp đoán đúng với xác suất gần 93%.
>
> Ca ba là ca sai. Bệnh nhân 83 tuổi bị viêm phổi, nhưng mô hình đoán hen với độ tự tin 93%. Đây là kiểu lỗi nguy hiểm nhất: sai mà rất tự tin. Vì vậy hệ thống chỉ có thể đóng vai trò hỗ trợ, không thay thế bác sĩ.

**Lưu ý:** tiêu đề slide ghi "ca bệnh thực tế". Khi nói hãy dùng "hồ sơ trong tập kiểm thử", vì dữ liệu là bán tổng hợp.

---

## Trang 11 – Hiệu chuẩn và lợi ích quyết định · Cảnh · 45 giây

**Chỉ vào:** đường nét đứt xanh ở biểu đồ A, sau đó cột ngoài cùng bên phải của biểu đồ B.

> Về độ tin cậy của xác suất, temperature scaling chỉ giảm ECE từ 7,88 xuống 7,73%. Mức cải thiện này rất nhỏ, và nhóm chưa đạt mục tiêu dưới 5%.
>
> Biểu đồ bên phải xét một tình huống giả định: dùng mô hình để quyết định ai cần xét nghiệm và siêu âm tim sớm vì nghi suy tim. Ở ngưỡng 10%, mô hình có lợi ích ròng 0,345, cao hơn mức 0,279 của cách chỉ định cho tất cả. Quy đổi ra là bớt khoảng 60 lượt can thiệp không cần thiết trên 100 bệnh nhân.
>
> Vì các ca suy tim đến từ một bệnh nhân gốc, nhóm chỉ xem đây là minh họa phương pháp, chưa phải bằng chứng lâm sàng.

**Lưu ý:** không nói mô hình "dẫn đầu" về lợi ích ròng. Chênh lệch với CatBoost rất nhỏ (0,345 so với 0,339) và khoảng tin cậy chồng lấn gần hết.

---

## Trang 12 – Phân nhóm và chuẩn báo cáo · Cảnh · 30 giây

**Chỉ vào:** hàng dưới cùng của biểu đồ (tuổi ≥ 65), sau đó khung đỏ.

> Khi tách theo nhóm bệnh nhân, nhóm từ 65 tuổi có kết quả thấp nhất, AUROC 0,814, do cụm lỗi viêm phổi vừa nêu. Một số nhóm không có đủ cả bốn bệnh, nên chưa thể kết luận mô hình có công bằng hay không.
>
> Nhóm cũng đối chiếu báo cáo với 27 mục của TRIPOD+AI và tự đánh giá theo PROBAST+AI. Kết quả tự đánh giá là nguy cơ sai lệch cao, vì dữ liệu bán tổng hợp, ít bệnh nhân gốc và chưa kiểm chứng ở nguồn bên ngoài.

**Chuyển:** "Mời bạn Cường trình bày cách hệ thống giải thích kết quả cho bác sĩ."

---

## Trang 13 – Kiến trúc giải trình · Cường · 50 giây

**Chỉ vào:** bốn khối từ trái sang phải, rồi khung 2 và khung 3 bên dưới.

> Sau khi có dự đoán, hệ thống tạo phần giải trình qua bốn bước.
>
> Bước một, xóa thông tin định danh và kiểm tra dấu hiệu nguy hiểm, ví dụ SpO2 dưới 88%. Bước hai, tìm các đoạn liên quan trong 64 đoạn kiến thức từ GINA, GOLD, ESC và Bộ Y tế. Bước ba, ghép thành lập luận. Hiện bước này dùng luật và mẫu câu có sẵn, chưa dùng mô hình ngôn ngữ lớn. Bước bốn, đối chiếu từng bằng chứng với bệnh án gốc.
>
> Ví dụ, câu về thuốc hít được tìm thấy nguyên văn trong bệnh án, nên giao diện tô sáng đúng vị trí. Còn câu "hút thuốc 40 bao năm" do nhóm cố tình chèn vào để thử, không có trong bệnh án, nên bị đánh dấu là chưa xác minh.

---

## Trang 14 – Truy xuất và tốc độ · Cường · 35 giây

**Chỉ vào:** ba ô số bên phải, sau đó biểu đồ B.

> Với 60 câu hỏi thử, đoạn phác đồ đúng luôn nằm trong năm kết quả đầu tiên. Ở phần đối chiếu bằng chứng, 199 trên 200 trích dẫn thật được định vị đúng, và cả 50 câu chèn thử đều bị loại.
>
> Những con số này chứng minh trích dẫn có thật trong bệnh án, chưa chứng minh lập luận đúng về y khoa. Phần đó cần người chấm, và nhóm chưa hoàn thành.
>
> Về tốc độ trên CPU, phần giải trình mất khoảng 20 mili giây, còn dự đoán đa phương thức mất khoảng 0,76 giây.

**Lưu ý:** kết quả truy xuất đo bằng vector băm dự phòng, không phải mô hình ngữ nghĩa all-mpnet-base-v2. Hybrid cũng chưa hơn hẳn BM25: MRR 0,932 so với 0,935. Đừng nói hybrid "vượt trội".

---

## Trang 15 – So sánh các hệ thống và kết luận · Cường · 65 giây

**Chỉ vào:** dòng cuối cùng của bảng.

> Bảng này đặt M-CDSS cạnh bốn hệ thống đa phương thức khác. Đây là so sánh về thiết kế, không phải về độ chính xác, vì mỗi hệ thống dùng dữ liệu và bài toán riêng. Điểm khác của nhóm là chạy được trên CPU, vẫn hoạt động khi thiếu ghi chú, và gắn giải trình với phác đồ cùng vị trí cụ thể trong bệnh án.
>
> Để kết luận, nhóm xin nhấn mạnh ba điều. Thứ nhất, mô hình dung hợp chưa có điểm cao nhất, nhưng ổn định nhất trong các mô hình được kiểm định chéo. Thứ hai, điểm số cao của mô hình văn bản có thể đánh lừa, vì ghi chú chép lại số liệu trong bảng. Thứ ba, hệ thống đưa ra được bằng chứng để người dùng tự kiểm tra.
>
> Giới hạn lớn nhất là dữ liệu bán tổng hợp với ít bệnh nhân gốc. Bước tiếp theo là kiểm chứng trên dữ liệu thật, cải thiện khả năng nhận diện viêm phổi và mời bác sĩ đánh giá phần giải trình.
>
> Nhóm em xin cảm ơn thầy cô và các bạn đã lắng nghe, và rất mong nhận được câu hỏi, góp ý.

---

## Câu hỏi có thể gặp

| Câu hỏi | Người trả lời | Gợi ý trả lời |
| :--- | :---: | :--- |
| BERT và ensemble cao hơn, sao không triển khai? | Dương | Cấu hình được chọn theo quy tắc đặt trước khi xem test. BERT phụ thuộc vào con số chép trong ghi chú (che số còn 0,679) và kém ổn định khi kiểm định chéo. Ensemble cũng dao động nhiều hơn: 0,931 ± 0,066 so với 0,949 ± 0,016. |
| Dung hợp có thật sự hơn mô hình bảng không? | Dương | Hơn CatBoost có ý nghĩa thống kê. So với FT-Transformer và Logistic Regression thì chưa đủ bằng chứng trên tập test. Trong kiểm định chéo, trung bình cao hơn: 0,949 so với 0,909 của Logistic Regression. |
| Khi mất ghi chú, sao không dùng luôn CatBoost? | Dương | Đúng là khi mất hẳn ghi chú, CatBoost đạt 0,925, cao hơn 0,902 của mô hình dung hợp. Lợi thế của dung hợp là một mô hình dùng được cho cả hai trường hợp. |
| Mất toàn bộ bảng số thì sao? | Dương | AUROC còn khoảng 0,678. Hướng khắc phục là ẩn ngẫu nhiên từng nguồn khi huấn luyện (modality dropout). |
| AUROC cao mà sao Macro-F1 chỉ 0,72? | Dương | AUROC đo khả năng xếp hạng. F1 đo nhãn cuối cùng và tính đều cho bốn bệnh, nên bị viêm phổi (F1 = 0,358) kéo xuống. |
| Dữ liệu có phải của bệnh nhân thật không? | Cảnh | Là dữ liệu bán tổng hợp từ Synthea và MTSamples. 2.000 hồ sơ sinh từ 478 bệnh nhân gốc, nên kết quả chưa suy rộng được ra bệnh viện. |
| Làm sao tránh rò rỉ dữ liệu? | Cảnh | Chia theo bệnh nhân và nguồn ghi chú, che tên chẩn đoán trong ghi chú, chỉ điền khuyết theo tập huấn luyện, và kiểm tra dữ liệu bằng mã SHA-256. |
| ECE chưa đạt thì có dùng được xác suất không? | Cảnh | Chưa nên dùng để ra quyết định. Ca viêm phổi đoán sai với độ tự tin 93% cho thấy điều đó. |
| Không dùng LLM thì có gọi là agent được không? | Cường | Hiện là quy trình bốn bước với luật cố định. Cách này cho kết quả lặp lại được và không tự sinh thông tin. Gắn LLM là hướng phát triển. |
| Đối chiếu 100% nghĩa là không còn ảo giác? | Cường | Không. Nó chỉ xác nhận câu trích có trong bệnh án. Tính đúng đắn y khoa cần bác sĩ đánh giá. |
| 0,76 giây đo ở đâu? | Cường | Đo trong tiến trình trên máy Windows, CPU 20 luồng, 100 yêu cầu sau khi đã khởi động; không phải đo qua Docker. Lần gọi đầu mất khoảng 2 giây. |

## Bản rút gọn (8–10 phút)

Giữ nguyên trang 1, 3, 6, 8, 9, 13 và 15. Các trang còn lại mỗi trang nói một câu:

- **Trang 2:** "Khi đứng riêng, mô hình văn bản đạt 85%, cao hơn hai mô hình bảng số."
- **Trang 4:** "Vì vậy nhóm cần dung hợp, hiệu chuẩn và giải trình."
- **Trang 5:** "Bảng số đặt câu hỏi, ghi chú trả lời, và một cổng quyết định mức tin vào mỗi nguồn."
- **Trang 7:** "Mô hình hơn CatBoost có ý nghĩa thống kê, nhưng BERT và ensemble cao hơn trên tập test này."
- **Trang 10:** "Dung hợp sửa được hai ca sai trước đó, nhưng vẫn có ca sai với độ tự tin 93%."
- **Trang 11:** "Hiệu chuẩn chưa đạt mục tiêu 5%; ECE còn 7,73%."
- **Trang 12:** "Nhóm tự đánh giá nguy cơ sai lệch là cao, do dữ liệu bán tổng hợp."
- **Trang 14:** "199 trên 200 trích dẫn được định vị đúng, và mỗi dự đoán mất khoảng 0,76 giây trên CPU."

## Nên sửa trên slide trước khi trình bày

| Trang PDF | Vấn đề | Đề xuất |
| :---: | :--- | :--- |
| 1 | Chân trang ghi "Hà Nội, 0" | Điền năm |
| 2–14 | Số trang bắt đầu từ 3, mẫu số lúc 19 lúc 18, trong khi file có 15 trang | Đánh số lại; sửa cả chữ "(Slide 9)" ở trang 7 |
| 5 | Công thức ở khối TabularTokenizer bị lỗi ký tự (ô vuông) | Gõ lại chỉ số dưới |
| 6 | "Cross-Attention vượt trội mọi mô hình bảng" | "AUROC cao hơn các mô hình bảng; có ý nghĩa thống kê so với CatBoost" |
| 6 | Khung xanh lá gộp "ECE 11,59%" cho cả hai mô hình | Ghi rõ đó là ECE của ensemble; BERT-FT là 7,23% |
| 8 | Cột "Ghi chú gốc" so BERT-FT trung bình 3 seed (0,9744) với cross-attention 5 seed (0,9556) | Dùng cùng 3 seed: 0,9744 và 0,9544 |
| 10 | "3 Ca bệnh Thực tế" | "3 hồ sơ trong tập kiểm thử" |
| 14 | Độ trễ `/predict/baseline` đo ở chế độ heuristic dự phòng | Ghi chú rõ hoặc bỏ cột này |
| 15 | "Docker CPU cục bộ (~0.75s)", nhưng số đo không thực hiện qua Docker | "CPU cục bộ (~0,76 s)" |
| 15 | Bảng so sánh không ghi nguồn cho các hệ thống khác | Thêm trích dẫn; nhóm cần tự kiểm tra lại các nhận xét trong bảng |
| – | Không có trang bài toán, dữ liệu và kết luận | Nên thêm; hiện nội dung này nằm trong lời nói ở trang 1 và 15 |
