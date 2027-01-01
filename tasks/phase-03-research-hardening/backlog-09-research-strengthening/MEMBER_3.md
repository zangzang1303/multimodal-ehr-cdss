# BACKLOG 09 – THÀNH VIÊN 3 (Full-Stack AI & System Integrator)

> **RÀ SOÁT CỦA THÀNH VIÊN 1 (2026-11-23):** ✅ Chấp nhận phần RAG/latency, cách ghi giới hạn trung thực. Cập nhật:
> - Audit grounding 50 ca đã chạy lại trên **strict N=302** (`canonical_strict_holdout`): 199/200 claim được neo, khớp chuỗi 1.00, 50/50 probe bị từ chối (chế độ Qdrant in-memory).
> - Latency HTTP 200 đo nội tiến trình trên CPU với mô hình thật: `/predict/multimodal` p50 ≈ 782 ms, `/predict/baseline` p50 ≈ 203 ms, `/agent/explain` p50 ≈ 19 ms (`results/latency_report.json`; bản Docker nhẹ lưu ở `results/latency_report_docker_lightweight_2026-11-19.json`).
> - Trang `/evaluation`: nhãn MOCK nay phụ thuộc `is_mock`; thêm bảng RQ1 đọc từ registry.
> - Còn lại (cần con người): chấm thủ công 20 span; encoder `all-mpnet-base-v2` chưa có trong cache.


> **Cập nhật trạng thái thực hiện (Phase 3 — Bản chuẩn hóa sau rà soát):** Đã tách `eval_rag.py` sang chế độ **chỉ đọc** trên Qdrant từ xa (xác minh khớp chiều `768`, `64/64` `chunk_id`, `SHA-256` của `text_content` và 8 trường metadata, *chưa xác nhận chất lượng ngữ nghĩa của vector băm*), đánh dấu rõ audit 50 ca là **sơ bộ** (`preliminary_non_strict_holdout` từ `data/processed/test.parquet` $N=287$, chưa phải `strict N=302`, 0 template fallback), đổi tên trường đo probe sang `out_of_note_probe_rejection_rate`, và giữ giới hạn diễn giải trung thực cạnh các chỉ số Recall.

## Nhiệm vụ 3.1 [CORE] – Đánh giá truy xuất & neo bằng chứng (RQ5)

- [x] Mở rộng `data/retrieval_queries_member3.json` lên **60 truy vấn** (15/bệnh lý) chuẩn hóa toàn bộ ID tham chiếu về đúng 64 chunk JSON (`data/guidelines/*.json`) có gán nhãn kép độc lập ($\kappa_{\text{Cohen}} = 0,9449$).
- [x] Cập nhật và chạy **chỉ đọc** `scripts/eval_rag.py` với encoder ngữ nghĩa thật `sentence-transformers/all-mpnet-base-v2` trên Qdrant cục bộ (`local_embedded:data/vector_store/qdrant`, xác minh chiều `768`, `64/64` `chunk_id`, `64/64` `SHA-256`, `64/64` trên 8 metadata và đối chiếu vector $\cos \ge 0.999$; `qdrant_vector_semantics_verified=true`, `dense_encoder_is_semantic_model=true`), ghi vào `results/rag_evaluation_report.json` và `results/registry.json["rag"]`: `dense_only` (`R@1=0,5500`, `R@3=0,6333`, `R@5=0,6833`, `MRR=0,6103`, `nDCG@5=0,5878`), `bm25_only` (`R@1=0,9000`, `R@3=0,9833`, `R@5=0,9833`, `MRR=0,9352`, `nDCG@5=0,9367`), `hybrid_rrf` (`R@1=0,7000`, `R@3=0,8833`, `R@5=0,9667`, `MRR=0,7914`, `nDCG@5=0,8016`; phản ánh đúng giới hạn `all-mpnet-base-v2` thiên về tiếng Anh trên corpus tiếng Việt và vai trò bù đắp của BM25).
- [x] Thực hiện **kiểm tra sơ bộ** (`audit_status = "preliminary_non_strict_holdout"`) bất biến tọa độ và từ chối chuỗi ngoài văn bản trên **50 ca từ `data/processed/test.parquet`** ($N=287$, chưa phải tập `strict N=302` chính thức, 0 ca template fallback): `200/200` claim ứng viên của `explain_clinical_case()` thỏa mãn khớp vị trí ký tự `display_note[start:end] == text`, `50/50` đầu dò chuỗi ngoài bệnh án bị loại (`out_of_note_probe_rejection_rate = 1,00`), đồng thời xuất 20 đoạn thực tế sang `results/grounding_manual_audit_20_samples.json`. _(Phạm vi: kết quả sơ bộ chỉ chứng minh khớp chuỗi & lọc probe ngoài văn bản trên split cũ, không đo hallucination ngữ nghĩa và không thay thế kiểm định trên `strict N=302`)._
- [x] **Chấm ngữ nghĩa thủ công 20 mẫu span (`manual_semantic_precision_20_spans`):** **Đã hoàn thành — `17/20` (`0,85` / `85,0%`, `completed`)** theo rubric cân bằng trong `results/grounding_manual_audit_20_samples.json` (loại 3 mẫu thuộc `PT-AUDIT-003`: mẫu 11–12 lỗi tách câu tại từ viết tắt `Mrs.`, mẫu 10–12 nội dung tiêu hóa từ ghi chú MTSamples ghép nhiễu không liên quan `ASTHMA`), và đã đồng bộ vào `results/rag_evaluation_report.json` + `results/registry.json`.
- [x] **Đánh giá lại trên tập ghi chú strict hold-out `N = 302` (`data/processed_rebuilt_strict/test.parquet`) và với encoder ngữ nghĩa `all-mpnet-base-v2`:** **Đã hoàn thành phần core** (`canonical_strict_holdout` `199/200`, `50/50` probe ở rà soát TV1 + chấm tay `17/20`; `all-mpnet-base-v2` ingest & đánh giá xong trên `data/vector_store/qdrant` với `--retrieval-only`). *Lưu ý:* reranker tùy chọn `bge-reranker-v2-m3` không chạy do chưa cài trong `.venv`.

## Nhiệm vụ 3.2 [CORE] – Cơ sở tri thức phác đồ đúng chuẩn trích dẫn

- [x] Sửa `data/guidelines/CATALOG.yaml`: gỡ bỏ câu `"permitted under FAIR guidelines"`, ghi rõ GINA/GOLD/ESC là tài liệu có bản quyền chỉ trích dẫn ngắn & diễn giải phục vụ nghiên cứu, giữ nguyên thông tin văn bản pháp quy Bộ Y tế VN.
- [x] Tạo `data/guidelines/extended_clinical_guidelines_v2.json` (50 chunk mới) kết hợp 14 chunk cũ tạo thành **64 chunk JSON chuẩn hóa** (16 chunk/bệnh) đầy đủ `source_id`, `version`, `page_or_section`, `is_paraphrase`, bảo toàn `evidence_level: null` cho `BYT_VN_CAP_2020`.
- [x] Đã ingest bằng `MCDSS_USE_ST_ENCODER=1 python src/agent/knowledge_ingest.py` và xác minh đọc-chỉ khớp chiều `768`, `64/64` `chunk_id`, `64/64` `SHA-256`, `64/64` trên 8 trường metadata và vector `all-mpnet-base-v2` ($\cos \ge 0.999$) trong Qdrant cục bộ `data/vector_store/qdrant`.
- [ ] **Cập nhật snapshot Qdrant gắn SHA-256 cùng `manifest.json` chính thức của TV2/TV1:** **Chưa hoàn thành** — _Lý do:_ Hiện mới gắn tham chiếu với file **mock** `data/DATA_MANIFEST.json`, chờ TV2 chốt bản dữ liệu đóng băng chính thức.

## Nhiệm vụ 3.3 [OPTIONAL] – Chế độ suy luận LLM có ràng buộc

- [x] **Tùy chọn tích hợp `reasoning_mode = "llm"` có ràng buộc JSON + `EvidenceGrounder`:** Đã hiện thực 2027-01-01 (xem `docs/04_AGENTIC_RAG_AND_EXPLAINABILITY.md` mục 6). Mặc định vẫn là **`deterministic_template`**; chế độ LLM mới được kiểm tra sơ bộ trên 34 ca do AI gán nhãn (`results/agent_llm/`), chưa có bác sĩ chấm.

## Nhiệm vụ 3.4 [CORE] – Đo độ trễ

- [x] Mở rộng và chạy `scripts/benchmark_latency.py --base-url http://127.0.0.1:8000` đo trực tiếp qua HTTP/TCP Docker (`measurement_mode = "http_docker_end_to_end"`, 200 lượt gọi ấm sau 1 cold request, note 340 ký tự, _Windows 11 AMD64, CPU 16 logical cores_) ghi vào `results/latency_report.json` & `results/registry.json["latency"]`: `/api/v1/agent/explain` (**HTTP 200**: `cold=169,03 ms`, `mean=63,49 ms`, `p50=62,92 ms`, `p95=84,23 ms`, `p99=92,25 ms`).
- [ ] **Đo latency `HTTP 200` của `/api/v1/predict/multimodal`, `/api/v1/predict/baseline` và trên GPU:** **Chưa hoàn thành** — _Lý do:_ Trên stack Docker triển khai nhẹ hiện tại, cả `/predict/baseline` (`p95=51,24 ms`) và `/predict/multimodal` (`p95=50,55 ms`) đều đo phản hồi bảo vệ **`HTTP 503`** (thiếu baseline thật của TV1, thiếu `torch` trong `requirements-deploy.txt`, thiếu cache `Bio_ClinicalBERT` và không có GPU).

## Nhiệm vụ 3.5 [CORE] – UI cho các phát hiện mới

- [x] Tạo `GET /api/v1/evaluation/registry` và cập nhật trang `/evaluation` (Tab 3 hiển thị phạm vi Qdrant đọc-chỉ `768-D/ID/SHA-256/8 metadata` kèm cảnh báo chưa xác nhận chất lượng vector băm ngoại tuyến, nhãn **sơ bộ** cho audit 50 ca từ `data/processed/test.parquet` `N=287`, trường `out_of_note_probe_rejection_rate`, và ô `Chờ chấm tay (20 mẫu)`).
- [x] Sửa nhãn biểu đồ `DCACurveChart.tsx` về đúng mô tả **Macro One-vs-Rest trung bình 4 lớp** (loại bỏ nhãn gán riêng `HEART_FAILURE` / `35.1%` / Doppler echo không khớp công thức).
- [x] Sửa banner `EvidenceViewer.tsx` tránh khẳng định quá mức (`khớp vị trí ký tự... không đồng nghĩa xác nhận ngữ nghĩa hay chẩn đoán lâm sàng`).
- [x] Bổ sung công tắc **RQ4 Missing-Modality Toggle** trong `PatientDataForm.tsx` và cảnh báo bất định Top-1 $< 55\%$ trong `DiagnosticCard.tsx`.
- [ ] **Hiển thị số liệu thực nghiệm chính thức cho RQ1 (CI 95%), RQ2 (phân rã văn bản), DCA hold-out và RQ4 trên `/evaluation`:** **Chưa hoàn thành với dữ liệu thật** — _Lý do:_ TV1 & TV2 chưa bàn giao kết quả đa seed và file dự đoán hold-out từng mẫu; UI hiện hiển thị từ dữ liệu mô phỏng/mock có gắn nhãn cảnh báo rõ ràng.

**Trạng thái nghiệm thu Backlog 09 (TV3):** `[ ] Chưa hoàn thành toàn phần` — Còn chờ chấm tay 20 mẫu grounding, dữ liệu strict `N=302`, cache `all-mpnet-base-v2`/`Bio_ClinicalBERT`, GPU và kết quả RQ1–RQ4 thật từ TV1/TV2.
