# Kịch bản nói nhanh – Nhóm 6

Số trang tính theo file PDF (15 trang).

## Cảnh · trang 1–4

**1. Bìa**
> Kính chào thầy cô và các bạn, nhóm 6 xin trình bày hệ thống chẩn đoán y tế đa phương thức. Bài toán là phân biệt hen, COPD, suy tim và viêm phổi từ hai nguồn: bảng số và ghi chú bệnh án. Nhóm dùng 2.000 hồ sơ bán tổng hợp, trong đó 302 hồ sơ để kiểm thử.

**2. Ba mô hình đơn lẻ**
> Khi đứng riêng, mô hình văn bản đạt độ chính xác 85%, còn hai mô hình bảng số chỉ đạt 66 đến 69%.

**3. Điểm mù**
> Nhưng mỗi nguồn đều có điểm mù. Ca hen này mô hình bảng đoán sai, văn bản đoán đúng. Ca COPD bên cạnh thì ngược lại.

**4. Tổng kết giai đoạn 1**
> Vì vậy nhóm cần ba thứ: dung hợp hai nguồn, hiệu chuẩn xác suất và giải trình có bằng chứng. Mời bạn Dương.

## Dương · trang 5–9

**5. Kiến trúc**
> Mô hình có hai nhánh, một đọc bảng số, một đọc ghi chú. Bảng số "đặt câu hỏi" để tìm phần đáng chú ý trong ghi chú, rồi một cổng quyết định tin mỗi nguồn bao nhiêu.

**6. Bảng kết quả**
> Mô hình của nhóm đạt AUROC 0,958. BERT fine-tune đạt 0,975 và ensemble đạt 0,978, nên nhóm không đứng đầu trên tập test này.

**7. Kiểm định thống kê**
> Mô hình hơn CatBoost có ý nghĩa thống kê, nhưng chưa đủ bằng chứng là hơn FT-Transformer.

**8. Vì sao vẫn cần dung hợp** *(nói chậm)*
> Ghi chú có chép lại số liệu trong bảng. Khi che các con số đó, BERT rơi từ 0,974 xuống 0,679, còn mô hình của nhóm giữ được 0,920. Kiểm định chéo cũng cho thấy mô hình của nhóm ổn định hơn: 0,949 so với 0,894. Đổi lại, nếu mất toàn bộ bảng số, mô hình chỉ còn khoảng 0,68.

**9. Ma trận nhầm lẫn**
> Điểm yếu lớn nhất là viêm phổi: chỉ nhận ra 12 trên 54 ca, và 35 ca bị nhầm thành hen. Nhiều khả năng mô hình đã học theo tuổi thay vì dấu hiệu bệnh. Mời bạn Cảnh.

## Cảnh · trang 10–12

**10. Ba ca bệnh**
> Dung hợp đoán đúng cả hai ca lúc nãy. Nhưng ca thứ ba, viêm phổi bị đoán thành hen với độ tự tin 93%. Vì vậy hệ thống chỉ hỗ trợ, không thay thế bác sĩ.

**11. Hiệu chuẩn và lợi ích quyết định**
> Sai số hiệu chuẩn còn 7,73%, chưa đạt mục tiêu dưới 5%. Trong tình huống giả định sàng lọc suy tim, dùng mô hình có lợi hơn chỉ định cho tất cả, nhưng đây mới là minh họa phương pháp.

**12. Phân nhóm và chuẩn báo cáo**
> Nhóm từ 65 tuổi có kết quả thấp nhất, 0,814. Nhóm tự đánh giá nguy cơ sai lệch là cao, do dữ liệu bán tổng hợp và chưa kiểm chứng bên ngoài. Mời bạn Cường.

## Cường · trang 13–15

**13. Giải trình**
> Hệ thống giải trình qua bốn bước: xóa định danh, tìm phác đồ, lập luận theo luật có sẵn, rồi đối chiếu với bệnh án. Câu có trong bệnh án được tô sáng, câu không có bị đánh dấu chưa xác minh.

**14. Truy xuất và tốc độ**
> 199 trên 200 trích dẫn được định vị đúng, và cả 50 câu chèn thử đều bị loại. Trên CPU, dự đoán mất khoảng 0,76 giây, giải trình khoảng 20 mili giây.

**15. So sánh và kết luận**
> So với các hệ thống khác, điểm khác của nhóm là chạy được trên CPU, chịu được khi thiếu ghi chú và giải trình gắn với phác đồ. Tóm lại, dung hợp chưa cho điểm cao nhất nhưng ổn định hơn. Bước tiếp theo là kiểm chứng trên dữ liệu thật và cải thiện nhận diện viêm phổi. Nhóm em xin cảm ơn và mong nhận được câu hỏi.
