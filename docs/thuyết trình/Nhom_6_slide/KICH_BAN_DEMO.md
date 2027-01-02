# Kịch bản demo – Hệ thống chẩn đoán y tế đa phương thức (Nhóm 6)

Đi kèm `KICH_BAN_THUYET_TRINH.md`. Demo ngay **sau slide 12** (Giải trình có dẫn chứng), xong quay lại slide 13.

Cả demo chỉ dùng **một ca**: Ca 1 (PT-0044), bệnh nhân hen 18 tuổi.

**Cách đọc:** phần trích dẫn (`>`) là lời nói. **Thao tác** là việc làm trên máy. **Chỉ vào** là chỗ hướng mắt người nghe. **Nếu bị hỏi** không đọc lên.

**Thông điệp chính:** hệ thống chạy thật, biết nói "chưa đủ dữ kiện" thay vì đoán bừa, và nhóm hiểu rõ nó còn sai ở đâu. Demo *không* nhằm chứng minh mô hình đoán giỏi.

## Thời gian

| Cảnh | Nội dung | Thời gian |
| :---: | :--- | :---: |
| 1 | Giới thiệu màn hình | 20 giây |
| 2 | Ca 1: mô hình còn phân vân | 50 giây |
| 3 | Ca 1: hệ thống không bịa lý do | 35 giây |
| 4 | Ca 1 thêm dữ kiện: hệ thống chỉ ra câu gợi ý hen | 60 giây |
| 5 | Ca 1 đổi giờ khám: kết quả đổi theo | 45 giây |
| | **Tổng** | **khoảng 3 phút 30 giây** |

Chỉ có 2 phút rưỡi thì làm cảnh 2, 3, 4 và nói điểm yếu ở cảnh 5 bằng lời, không cần thao tác.

---

## Chuẩn bị (trước giờ trình bày 15 phút)

**1. Mở hệ thống.** Mở hai cửa sổ PowerShell tại thư mục gốc của dự án.

Cửa sổ 1:

```powershell
$env:MCDSS_LLM_BASE_URL="off"
$env:HF_HUB_OFFLINE="1"
python -m uvicorn src.api.main:app --port 8000
```

Cửa sổ 2:

```powershell
cd frontend
npm run dev
```

Nếu cửa sổ 2 báo cổng 3000 đang bận và chuyển sang 3001 thì đang có một bản khác chạy. Tắt bớt, chỉ giữ một bản: hai bản chạy cùng lúc có thể làm trang báo lỗi 404.

**2. Mở trình duyệt** tại `http://localhost:3000`. Góc trên phải phải hiện **Backend: Online**.

**3. Chạy thử một lần.** Bấm **Nạp Ca 1**, chạy, đối chiếu với số ở cảnh 2, rồi bấm **Reset**. Lần đầu chậm hơn vì hệ thống phải nạp mô hình.

**4. Chép sẵn hai câu dùng ở cảnh 4** vào Notepad để dán cho nhanh:

```text
Seasonal allergic rhinitis since childhood. Wheezing improved after albuterol.
```

**5. Quay sẵn một video** đủ năm cảnh để dùng khi có sự cố. Phóng to trình duyệt khoảng 125% cho người ngồi xa.

---

## Cảnh 1 – Giới thiệu màn hình · 20 giây

**Thao tác:** mở trang chủ.

**Chỉ vào:** dòng cảnh báo trên cùng, rồi phần bảng số và phần ghi chú.

> Đây là hệ thống đang chạy trực tiếp trên máy của nhóm. Dòng trên cùng nhắc rằng đây là nguyên mẫu nghiên cứu, không dùng để ra quyết định cho bệnh nhân thật. Bác sĩ nhập hai nguồn: bảng số ở trên và ghi chú bệnh án ở dưới.

**Chuyển:** "Nhóm bắt đầu với bệnh nhân hen 18 tuổi đã nhắc ở slide 9."

---

## Cảnh 2 – Ca 1: mô hình còn phân vân · 50 giây

**Thao tác:** bấm **Nạp Ca 1 (PT-0044)**, rồi **Chạy mô hình đa phương thức và đối chứng**.

**Chỉ vào:** số 58,1%, rồi hai thanh đầu tiên trong bảng xác suất.

> Bệnh nhân nữ, 18 tuổi, có ho, khó thở và mệt. Nhóm bấm chạy, và khoảng một giây sau có kết quả.
>
> Hen phế quản đứng đầu với 58%, COPD theo sau với gần 41%. Suy tim và viêm phổi đều dưới 1%. Đáp án đúng là hen, nhưng khoảng cách với COPD không lớn. Vì vậy hệ thống hiện đủ cả bốn xác suất, để bác sĩ thấy mô hình còn phân vân, thay vì chỉ đưa ra một cái tên bệnh.

**Chuyển:** "Vậy trong ghi chú có câu nào giúp phân biệt hai bệnh này không?"

**Nếu bị hỏi:** đây là ca dựng lại theo khung ghi chú của bộ dữ liệu, tên và số giấy tờ là giả.

---

## Cảnh 3 – Ca 1: hệ thống không bịa lý do · 35 giây

**Thao tác:** cuộn xuống phần **Định Vị Chứng Cứ Lâm Sàng**.

**Chỉ vào:** các chỗ `[REDACTED_...]` trong ghi chú, rồi bốn nhãn **Chưa phân loại**.

> Trước khi xử lý, tên, số giấy tờ và số điện thoại đã được che.
>
> Hệ thống trích bốn câu từ bệnh án, và cả bốn đều ghi "Chưa phân loại". Lý do là ho, khó thở, mệt gặp ở cả hen lẫn COPD. Khi ghi chú không có dữ kiện phân biệt, hệ thống nói thẳng như vậy, chứ không cố viết ra một lý do nghe hợp lý.

**Chuyển:** "Còn khi bác sĩ hỏi thêm và ghi chú có dữ kiện thì sao?"

---

## Cảnh 4 – Ca 1 thêm dữ kiện · 60 giây

**Thao tác:**

1. Cuộn lên ô ghi chú. Tìm dòng `Patient 18yo presents on ... with cough, shortness of breath, and fatigue.`
2. Dán hai câu đã chép vào **cuối dòng đó**, sau dấu chấm và một dấu cách. Chạy lại.
3. Cuộn xuống phần **Định Vị Chứng Cứ Lâm Sàng**.
4. Bấm **Xem Phác Đồ (3)**, rồi đóng lại.

**Chỉ vào:** hai câu tô xanh lá với nhãn **Gợi ý Hen phế quản**, rồi dòng "Dấu hiệu: ..." bên dưới mỗi câu.

> Giả sử bác sĩ hỏi thêm và biết bệnh nhân bị viêm mũi dị ứng từ nhỏ, và khò khè đỡ sau khi dùng thuốc giãn phế quản. Hai câu này do nhóm thêm vào để minh họa.
>
> Bây giờ hai câu đó được tô xanh với nhãn "Gợi ý Hen phế quản", kèm dấu hiệu đã dựa vào và lời nhắc cần bác sĩ xác nhận. Các câu chung chung vẫn để "Chưa phân loại". Hệ thống cũng đưa ra ba đoạn phác đồ liên quan, và ghi rõ đoạn nào chưa được đối chiếu với bản gốc.
>
> Tuy nhiên, xác suất hen gần như không đổi, vẫn khoảng 58%. Phần giải trình nhận ra hai dấu hiệu này, còn mô hình dự đoán thì gần như bỏ qua.

**Chuyển:** "Vậy mô hình dự đoán đang dựa vào điều gì? Nhóm xin cho thầy cô xem một điểm yếu."

**Nếu bị hỏi:**

- **Giải trình có phải là lý do của mô hình không:** không. Mô hình dự đoán và phần giải trình chạy tách nhau. Phần giải trình đối chiếu ghi chú với hai bệnh đứng đầu, không cho biết mô hình đã dựa vào đâu.
- **Hai bệnh để so sánh chọn thế nào:** là hai bệnh mô hình xếp cao nhất. Nếu mô hình xếp sai từ đầu, dấu hiệu của bệnh thứ ba sẽ chỉ hiện "Chưa phân loại".

---

## Cảnh 5 – Ca 1 đổi giờ khám: kết quả đổi theo · 45 giây

**Thao tác:** giữ nguyên ca đang mở. Cuộn lên đầu ô ghi chú, ở dòng **Date of Service**, sửa `14:35` thành `00:00`. Không sửa gì khác. Chạy lại.

**Chỉ vào:** tên bệnh và con số lớn: trước là Hen 58,3%, giờ là COPD 92,9%.

> Vẫn bệnh nhân này, nhóm chỉ sửa giờ khám từ 14 giờ 35 thành 0 giờ. Triệu chứng và xét nghiệm giữ nguyên.
>
> Kết quả chuyển từ hen sang COPD, với gần 93%. Mô hình vừa sai, vừa rất tự tin. Giờ khám không nói gì về bệnh, nên mô hình đã học một dấu vết của dữ liệu. Nhiều khả năng khi tạo dữ liệu, hồ sơ COPD chỉ có ngày mà không có giờ.
>
> Việc cần làm tiếp là bỏ ngày giờ khỏi ghi chú, huấn luyện và đo lại.

**Chuyển:** quay lại slide 13. "Từ những gì vừa thấy, nhóm xin so sánh với các nghiên cứu khác."

**Nếu bị hỏi:**

- **Màu của hai câu ở cảnh 4 đổi từ xanh lá sang tím:** xanh lá là bệnh đứng đầu, tím là bệnh đứng thứ hai. Giờ COPD đứng đầu nên hen chuyển sang tím, còn nhãn vẫn là "Gợi ý Hen phế quản".
- **Ca COPD 93% ở slide 9 có bị ảnh hưởng không:** có. Ca đó có giờ khám 00:00. Đổi thành 14:35 thì COPD còn 51%.

---

## Khi có sự cố

| Hiện tượng | Cách xử lý |
| :--- | :--- |
| Góc phải không hiện **Backend: Online** | Kiểm tra cửa sổ 1 còn chạy không. Không sửa được trong 20 giây thì mở video. |
| Bấm chạy mà đợi lâu | Lần đầu mô hình đang nạp. Trong lúc chờ, nói tiếp phần lời của cảnh 2. |
| Có báo lỗi ở phần đối chứng baseline | Bình thường trên máy chưa có thư mục `data/checkpoints/baselines/`. Không mở phần đó, kết quả chính không bị ảnh hưởng. |
| Mất mạng | Không ảnh hưởng, hệ thống chạy trên máy của nhóm. |
| Số khác kịch bản | Xem ghi chú có bị sửa không. Bấm nạp lại ca rồi chạy. Vẫn khác thì đọc số trên màn hình, không đọc số trong kịch bản. |

**Không nên:**

- Tự gõ ca khác ngoài kịch bản. Nhóm đã thử: ca viêm phổi điển hình bị đoán thành hen với 81%. Nếu hội đồng đề nghị thì vẫn thử, nhưng nói trước rằng mô hình chưa tin cậy ngoài bộ dữ liệu này.
- Nói hệ thống "loại bỏ hoàn toàn ảo giác" hoặc "chẩn đoán chính xác".

---

## Câu hỏi hội đồng có thể hỏi

| Câu hỏi | Trả lời |
| :--- | :--- |
| Giờ khám ảnh hưởng như vậy thì điểm số trên slide còn đúng không? | Điểm số được tính đúng trên tập kiểm thử, nhưng có thể cao hơn năng lực thật với các mô hình đọc ghi chú, vì tập kiểm thử có thể mang cùng dấu vết. Nhóm chưa đo được mức ảnh hưởng. |
| Sao không sửa trước khi bảo vệ? | Phải bỏ ngày giờ, huấn luyện và đo lại toàn bộ. Nhóm chọn nêu rõ hạn chế, không sửa vội riêng một con số. |
| Câu được xếp về từng bệnh dựa vào đâu? | Ở chế độ luật cố định dùng trong demo, hệ thống dựa trên bảng luật do nhóm viết, ví dụ viêm mũi dị ứng gợi ý hen. Chưa có bác sĩ duyệt các luật này. |
| Xếp như vậy đúng bao nhiêu? | Ở chế độ luật cố định dùng trong demo, trên 14 ca thử không dùng khi viết luật: 34/34 câu đã xếp đều đúng phía, nhưng chỉ dùng được 34/58 dữ kiện, phần còn lại để trống. Ca thử tự soạn, nhãn do AI gán, nên đây chưa phải bằng chứng về độ đúng y khoa. |
| Trước đây nói hệ thống trích bốn câu đầu tiên? | Đó là bản cũ. Bản hiện tại đọc cả ghi chú và ưu tiên câu có dấu hiệu phân biệt. Số 199/200 về dò lại dẫn chứng đo trên bản cũ, chưa đo lại. |
| Có dùng mô hình ngôn ngữ lớn không? | Có, và hệ thống bật sẵn chế độ này. Demo tắt đi để chạy nhanh và cho kết quả lặp lại được. Khi đọc lại 24 ghi chú thử nghiệm, ít nhất 7 câu trả lời có ý sai rõ. |
| Chưa phân loại hết thì giải trình có ích gì? | Nó cho bác sĩ biết ghi chú chưa đủ để phân biệt hai bệnh và cần hỏi hoặc xét nghiệm thêm. |
