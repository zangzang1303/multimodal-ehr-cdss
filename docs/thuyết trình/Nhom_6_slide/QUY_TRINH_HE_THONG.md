# Quy trình hoạt động của hệ thống M-CDSS

Tài liệu này giải thích hệ thống làm gì từ lúc nhập bệnh án đến khi bác sĩ đọc kết quả. Số slide trong ngoặc là của bộ slide bảo vệ Nhóm 6.

> M-CDSS là nguyên mẫu nghiên cứu, không dùng để ra quyết định cho bệnh nhân thật.

## Tóm tắt

Hệ thống có hai phần chạy nối tiếp:

- **Phần A, dự đoán (slide 5):** đọc bảng số và ghi chú bệnh án, cho ra xác suất của bốn bệnh: hen phế quản, COPD, suy tim, viêm phổi.
- **Phần B, giải trình (slide 12):** lấy hai bệnh có xác suất cao nhất, rồi tìm dẫn chứng trong bệnh án và phác đồ để so sánh hai bệnh đó.

## Chuẩn bị: che thông tin cá nhân

Tên, số giấy tờ và số điện thoại trong ghi chú được che **trước khi** ghi chú vào phần A hay phần B. Mô hình dự đoán và LLM đều chỉ đọc bản đã che.

## Phần A: Dự đoán (slide 5)

```mermaid
flowchart LR
    T[Bảng số] --> FT[FT-Transformer]
    N[Ghi chú đã che] --> B[Bio_ClinicalBERT]
    FT --> F[Dung hợp]
    B --> F
    F --> H[Hiệu chuẩn]
    H --> P[Xác suất bốn bệnh]
```

| Bước | Hệ thống làm gì |
| :-- | :-- |
| Nhập dữ liệu | Nhận 13 biến bảng số (tuổi, giới tính, sinh hiệu, xét nghiệm, hút thuốc, tiền sử) và ghi chú đã che. |
| Mã hóa | FT-Transformer tóm tắt bảng số. Bio_ClinicalBERT đọc ghi chú. |
| Dung hợp | Cross-attention dùng bảng số để tìm phần đáng chú ý trong ghi chú. Sau đó, một cổng quyết định tin mỗi nguồn bao nhiêu. |
| Hiệu chuẩn | Chỉnh xác suất để mô hình bớt tự tin quá mức. |
| Kết quả | Trả về xác suất của bốn bệnh. |

## Phần B: Giải trình (slide 12)

Phần này bắt đầu từ kết quả của phần A, và gồm đúng bốn bước trên slide 12.

```mermaid
flowchart LR
    P[Xác suất bốn bệnh] --> S1[1. Chọn 2 bệnh]
    S1 --> S2[2. Tìm phác đồ]
    S2 --> S3[3. LLM giải thích]
    S3 --> S4[4. Kiểm chứng]
    S4 -->|Có lỗi: LLM sửa lại| S3
    S4 --> U[Bác sĩ đọc]
```

### 1. Chọn 2 bệnh

*Xác suất cao nhất từ mô hình dung hợp.*

Hai bệnh này là hai giả thuyết cần so sánh. Ví dụ, ca 1 trong demo có hen khoảng 58% và COPD khoảng 41%, nên hệ thống so sánh hen với COPD.

### 2. Tìm phác đồ

*3 đoạn liên quan nhất.*

Hệ thống tìm trong 64 đoạn từ GINA, GOLD, ESC và Bộ Y tế để lấy các đoạn giúp phân biệt hai bệnh đã chọn.

### 3. LLM giải thích

*Câu này ủng hộ bệnh nào?*

LLM đọc ghi chú đã che và các đoạn phác đồ. Nó trích nguyên văn từng câu, giải thích, rồi chọn bệnh được câu đó ủng hộ. Nếu cần, LLM có thể xin tra thêm phác đồ một lần.

**Ví dụ:** LLM trích câu "Viêm mũi dị ứng theo mùa, mẹ bị hen." và xếp là "Gợi ý Hen phế quản". Câu này lấy từ một ca tự soạn, không phải ca 1.

LLM mặc định là Qwen3-4B, chạy bằng Ollama ngay trên máy, nên bệnh án không bị gửi ra ngoài.

### 4. Kiểm chứng

*Câu này có trong bệnh án không?*

- **Có:** câu được tô sáng đúng vị trí trong bệnh án để bác sĩ đọc lại.
- **Không:** câu bị loại và LLM phải sửa. Mỗi ca có tối đa 3 lượt gọi LLM.

Số liệu và mã phác đồ LLM đưa ra cũng phải có nguồn.

Cuối bước này, hệ thống tìm các dấu hiệu nguy hiểm theo luật cố định, như oxy máu quá thấp, tụt huyết áp, nhịp thở bất thường. Việc này luôn chạy, nhưng slide 12 không vẽ để cho gọn.

### Khi LLM không dùng được

Nếu LLM lỗi, quá thời gian hoặc không đưa ra được dẫn chứng hợp lệ, hệ thống chuyển sang **luật cố định** và hiện cảnh báo. Ở chế độ này, mỗi câu được xếp theo bảng luật có sẵn:

- Câu có dấu hiệu phân biệt được ghi "Gợi ý" kèm tên bệnh.
- Câu không đủ để phân biệt được ghi "Chưa phân loại".

Kịch bản demo dùng chế độ luật cố định để chạy nhanh và cho kết quả lặp lại được.

## Bác sĩ thấy gì

- Xác suất của cả bốn bệnh.
- Các câu trong bệnh án được tô sáng, kèm nhãn bệnh và lý do.
- Các đoạn phác đồ liên quan, có ghi đoạn nào chưa được đối chiếu với bản gốc.
- Cảnh báo dấu hiệu nguy hiểm, nếu có.

Bác sĩ đọc các thông tin này và tự quyết định.

## Giới hạn cần biết

- **Kiểm chứng chỉ cho biết dẫn chứng có thật.** LLM vẫn có thể suy luận sai về y khoa, và phần này chưa được bác sĩ đánh giá.
- **Giải trình không cho biết vì sao mô hình đoán như vậy.** Phần B chỉ nhận xác suất và ghi chú, không nhận bảng số. LLM tự tìm dẫn chứng trong ghi chú.
- **Giải trình không thay đổi kết quả dự đoán.** Kết nối giữa hai phần chỉ có một chiều, từ A sang B.
- **Phần giải trình chỉ so sánh hai bệnh.** Nếu bệnh đúng không nằm trong hai bệnh cao nhất, giải trình sẽ không xét đến bệnh đó.
- **Luật cố định do nhóm viết**, chưa có bác sĩ duyệt.

## Mã nguồn tương ứng

| Phần việc | Tệp |
| :-- | :-- |
| Che thông tin cá nhân | [src/data_pipeline/deidentifier.py](src/data_pipeline/deidentifier.py) |
| Dung hợp | [src/models/multimodal_fusion.py](src/models/multimodal_fusion.py) |
| Hiệu chuẩn | [src/models/calibration.py](src/models/calibration.py) |
| API dự đoán | [src/api/routes/inference.py](src/api/routes/inference.py) |
| Gửi kết quả phần A sang phần B | [frontend/src/components/DiagnosticCard.tsx](frontend/src/components/DiagnosticCard.tsx) |
| Điều phối phần giải trình | [src/agent/diagnostic_graph.py](src/agent/diagnostic_graph.py) |
| Tìm phác đồ | [src/agent/retriever.py](src/agent/retriever.py) |
| LLM giải thích và kiểm chứng | [src/agent/diagnostic_agent.py](src/agent/diagnostic_agent.py) |
| Dò vị trí câu trong bệnh án | [src/agent/evidence_grounder.py](src/agent/evidence_grounder.py) |
| Luật cố định | [src/agent/evidence_rules.py](src/agent/evidence_rules.py) |
| Cảnh báo nguy hiểm | [src/agent/safety_auditor.py](src/agent/safety_auditor.py) |

Chi tiết kỹ thuật của phần giải trình nằm ở [docs/04_AGENTIC_RAG_AND_EXPLAINABILITY.md](docs/04_AGENTIC_RAG_AND_EXPLAINABILITY.md), mục 6. Số liệu đánh giá mô hình dự đoán nằm ở [MODEL_CARD.md](MODEL_CARD.md).
