# HANDOFF SESSION — THÀNH VIÊN 3 (M-CDSS Phase 2 & Phase 3)

**Ngày tạo handoff:** 2026-11-28  
**Thư mục workspace trên Linux:** `/mnt/sharedpartition/Project/EHR/multimodal-ehr-cdss`  
**Lý do chuyển session:** Session cũ được khởi tạo trên Windows (`d:\Project\EHR\multimodal-ehr-cdss`), nên công cụ `run_command` trong session cũ vẫn trỏ cố định vào đường dẫn `d:\...` và không chạy được lệnh shell trên Linux (dù `read_file`/`write_file`/`edit_file` vẫn đọc/ghi được `/mnt/sharedpartition/...`). Mở session mới từ thư mục Linux này sẽ khôi phục hoàn toàn `run_command`.

---

## 1. Trạng thái Git hiện tại (Quan trọng)

- **Nhánh đang checkout hiện tại (`HEAD`):** `main` tại commit `3e2f8bfcc4cf95ddd02555953a05066f53fb84de` (vừa `git pull origin main` từ `50b2126eb49f6e044d1e7a7ce1b29a0c04eac2f7`).
- **Nhánh chứa toàn bộ kết quả Phase 2 + Phase 3 + Audit Remediation của Thành viên 3:** **`p3m3`** tại commit **`9ecaf31d58fc80d279f8f8e8a59d430c3aa1d242`**.
  - Chuỗi 3 commit của Thành viên 3 trên `p3m3` (tách từ `main` tại `50b2126`):
    1. `f828460b2f7cd8e44b05a59577d872036deefe3e` — `feat(phase2-member3): complete hybrid retriever, evidence grounder contract, DCA UI constraints, and phase 2 task audit`
    2. `74c4acaad24d0ed224858242e966a77e150e00ab` — `chore(phase3-member3): checkpoint phase 3 hardening and docker v1.20.0 fix before audit remediation`
    3. `9ecaf31d58fc80d279f8f8e8a59d430c3aa1d242` — `fix(phase3-member3): remediate Qdrant sync, grounding audit honesty, HTTP Docker latency, and docs/UI alignment`

> **Lưu ý đầu tiên khi bắt đầu session mới trên Linux:**  
> Kiểm tra `git status`, đối chiếu các commit mới trên `main` (`50b2126..3e2f8bf`) xem Thành viên 1 & Thành viên 2 đã cập nhật những sản phẩm gì, sau đó checkout sang `p3m3` (hoặc merge `main` vào `p3m3`) để tích hợp tiếp mà không làm mất công việc ở `9ecaf31`.

---

## 2. Những gì Thành viên 3 đã hoàn thành & kiểm chứng trên nhánh `p3m3` (`9ecaf31`)

### 2.1. Sửa lỗi Docker & Qdrant + Xác minh đồng bộ đọc-chỉ (`64/64`)
- Ghim phiên bản `qdrant/qdrant:v1.20.0` trong `docker-compose.yml` và `configs/rag_config.yaml`.
- Chuẩn hóa kho tri thức `data/guidelines/*.json` gồm đúng **64 chunk JSON** (16 chunk/bệnh từ GINA 2024, GOLD 2024, ESC 2023, Bộ Y tế VN 2020; bảo toàn `evidence_level = null` cho tài liệu Bộ Y tế VN 2020) đồng bộ giữa đĩa, RAM BM25 và Qdrant (`clinical_guidelines`, vector `768` chiều).
- Cập nhật `src/agent/retriever.py` dùng `query_points`, không âm thầm nuốt lỗi Qdrant (log warning rõ ràng và hỗ trợ `strict_qdrant=True`).
- Cập nhật `scripts/eval_member3_retrieval.py` hỗ trợ `--require-qdrant` và in rõ encoder đang dùng:
  - Kết quả đo trực tiếp qua Qdrant sống (`http://127.0.0.1:6333`):  
    `Recall@3: 0.950 (60 labelled queries) | mode=hybrid_rrf | corpus=64 | qdrant_points=64 | dense_queries=60 | encoder=768d_hashed_fallback_not_mpnet`
- Cập nhật `scripts/eval_rag.py` sang **chế độ chỉ đọc (read-only)** khi kết nối Qdrant từ xa (`verify_qdrant_collection_sync()`):
  - Không bao giờ tự gọi `ingest(..., recreate_collection=True)` trên Qdrant từ xa.
  - Kiểm tra khớp `64/64` trên: chiều vector (`768`), tập `chunk_id`, mã băm `SHA-256` của `text_content`, và 8 trường metadata (`source_id`, `version`, `target_disease`, `section_title`, `page_or_section`, `clinical_category`, `evidence_level`, `source_verified`).
  - Ghi rõ `qdrant_vector_semantics_verified: false` và `dense_encoder_is_semantic_model: false` cạnh kết quả Recall/MRR/nDCG vì đang dùng vector băm 768 chiều ngoại tuyến (chưa nạp `all-mpnet-base-v2` thật).
  - Kết quả trên 60 truy vấn gán nhãn kép ($\kappa_{\text{Cohen}} = 0.9449$):
    - `dense_only` (768-D hash fallback): `R@1 = 0.7833`, `R@3 = 0.9167`, `R@5 = 0.9833`, `MRR = 0.8688`, `nDCG@5 = 0.8729`
    - `bm25_only` & `hybrid_rrf`: `R@1 = 0.9000`, `R@3 = 0.9500`, `R@5 = 1.0000`, `MRR = 0.9319`, `nDCG@5 = 0.9354`

### 2.2. Kiểm định Grounding trung thực & Đánh dấu sơ bộ (`preliminary_non_strict_holdout`)
- Gỡ bỏ hoàn toàn phép kiểm tra giả lập `len(sp["text"].split()) >= 3` trước đây.
- Xuất 20 mẫu span thực tế từ `explain_clinical_case()` ra `results/grounding_manual_audit_20_samples.json` với `"human_verified": null` và để `manual_semantic_precision_20_spans = null` (`"pending_human_review"`).
- Không âm thầm chèn ghi chú mẫu `base_template` nếu thiếu dữ liệu (trừ khi bật cờ `--allow-synthetic-note-fallback`).
- Đánh dấu rõ kết quả kiểm tra 50 ca từ `data/processed/test.parquet` (`N=287`) là **sơ bộ** (`audit_status = "preliminary_non_strict_holdout"`, `notes_source_is_canonical_strict_302 = false`), chưa phải đánh giá chính thức trên tập hold-out `strict N=302`.
- Đổi tên trường kết quả probe ngoài ghi chú thành `out_of_note_probe_rejection_rate` (`50/50 = 1.0`), `injected_out_of_note_probes` (`50`), `rejected_out_of_note_probes` (`50`) để không gây hiểu nhầm là đo lường hallucination theo nghĩa ngữ nghĩa.

### 2.3. Loại bỏ nhánh gán cứng, minh bạch hóa API / UI / Smoke test / Latency
- **Backend API (`src/api/routes/agent_chat.py`, `src/api/routes/inference.py`):**
  - Xóa toàn bộ nhánh gán cứng `PT-0044` và `PT-0254` trong `/api/v1/agent/explain`.
  - Mặc định `/api/v1/predict/baseline` trả `HTTP 503 baseline_models_unavailable` khi chưa có checkpoint baseline thật của Thành viên 1 (chỉ bật heuristic fallback khi đặt `MCDSS_ALLOW_HEURISTIC_BASELINE=1`).
  - `/api/v1/predict/status` trả thêm `data_manifest_is_mock` và `data_manifest_version`.
- **Frontend (`frontend/src/components/ResearchBannerAndFooter.tsx`, `DCACurveChart.tsx`, `EvidenceViewer.tsx`, `app/evaluation/page.tsx`, `lib/api.ts`):**
  - Hiển thị badge cảnh báo `MOCK — chờ TV2` cạnh `Manifest SHA` khi `data/DATA_MANIFEST.json` là bản mock.
  - Sửa toàn bộ nhãn biểu đồ `DCACurveChart.tsx` về đúng phép tính **Macro One-vs-Rest trung bình 4 lớp** (tỷ lệ hiện mắc trung bình `25.0%`), không gắn nhầm thành DCA riêng của `HEART_FAILURE` `35.1%`.
  - Sửa câu chữ trên `EvidenceViewer.tsx` và Tab 3 trang `/evaluation` phản ánh đúng phạm vi khớp tọa độ ký tự, phạm vi Qdrant đọc-chỉ + vector băm 768-D, nhãn đánh giá sơ bộ 50 ca (`N=287`, chưa phải `strict 302`) và trạng thái `Chờ chấm tay (20 mẫu)`.
- **Đo độ trễ HTTP Docker đầu-cuối (`scripts/benchmark_latency.py --base-url http://127.0.0.1:8000`):**
  - `measurement_mode = "http_docker_end_to_end"` (200 warm requests, 1 cold request, bệnh án 340 ký tự):
    - `/api/v1/agent/explain` (**HTTP 200**): `cold = 169.03 ms`, `mean = 63.49 ms`, `p50 = 62.92 ms`, `p95 = 84.23 ms`, `p99 = 92.25 ms`
    - `/api/v1/predict/baseline` (**HTTP 503 safeguard**): `cold = 32.76 ms`, `mean = 47.57 ms`, `p50 = 47.77 ms`, `p95 = 51.24 ms`, `p99 = 52.40 ms`
    - `/api/v1/predict/multimodal` (**HTTP 503 safeguard**): `cold = 54.87 ms`, `mean = 48.30 ms`, `p50 = 48.16 ms`, `p95 = 50.55 ms`, `p99 = 52.45 ms`
- **Smoke test (`scripts/smoke_test.ps1` & `scripts/smoke_test.sh`):**
  - Chế độ mặc định (strict) yêu cầu `/predict/multimodal` trả `HTTP 200` (báo `[FAIL]` và phân biệt rõ lỗi thiếu dependency `torch` với lỗi thiếu cache HF khi trả `503`).
  - Cờ `-AllowLightweightNoTorch` / `--allow-lightweight-no-torch` tách riêng kiểm tra fail-safe (`7 PASS + 1 FAIL-SAFE ONLY`).
- **Tài liệu & Checklist của Thành viên 3:**
  - Đã cập nhật đồng bộ không khẳng định quá mức và giữ nguyên các khung `[TODO-TV1/TV2]`, `[TODO-HUMAN-REVIEW]` tại:
    - `docs/paper_latex/sections/04_software_architecture.tex`
    - `docs/paper_latex/sections/05_multi_agent_rag.tex`
    - `docs/paper_latex/sections/06_frontend_dca_ux.tex`
    - `docs/thuyết trình/KICH_BAN_SLIDE_BAO_CAO_NGHIEM_THU_GIAI_DOAN_2.md`
    - `docs/thuyết trình/KICH_BAN_VIDEO_DEMO_LAM_SANG_GIAI_DOAN_2.md`
    - `docs/thuyết trình/QA_HE_THONG_VA_KIEN_TRUC_MEMBER_3.md`
    - `tasks/phase-02-development/backlog-05-agentic-rag-and-software/MEMBER_3.md` (Nhiệm vụ 3.1 để `[ ] PARTIAL` chờ encoder `all-mpnet-base-v2` thật)
    - `tasks/phase-03-research-hardening/backlog-08-integrity-and-reproducibility/MEMBER_3.md`
    - `tasks/phase-03-research-hardening/backlog-09-research-strengthening/MEMBER_3.md`
    - `tasks/phase-03-research-hardening/backlog-10-paper-app-and-defense/MEMBER_3.md`

---

## 3. Các hạng mục còn chờ / Bước tiếp theo trong Session mới trên Linux

1. **Kiểm tra những gì mới được cập nhật trên `main` (`50b2126..3e2f8bf`):**
   ```bash
   git log --stat 50b2126..main
   ```
   Xem Thành viên 1 và Thành viên 2 đã bổ sung những gì trong đợt pull vừa rồi (ví dụ: dữ liệu `strict N=302`, `DATA_MANIFEST.json` thật, checkpoint/dự đoán hold-out, hoặc số liệu `results/registry.json`).
2. **Hợp nhất `main` và `p3m3`:**
   - Checkout sang `p3m3` (hoặc merge `p3m3` với `main`), giữ toàn bộ các bản sửa của Thành viên 3 ở commit `9ecaf31` và tích hợp sản phẩm thật của Thành viên 1 & 2 (nếu đã có trên `main`).
3. **Các đầu việc của Thành viên 3 đang chờ điều kiện để khép kín 100%:**
   - Nạp encoder ngữ nghĩa `sentence-transformers/all-mpnet-base-v2` thật vào Qdrant (khi môi trường Linux có mạng/cache HuggingFace) và chạy lại `knowledge_ingest.py` + `eval_rag.py` + `eval_member3_retrieval.py --require-qdrant`.
   - Cài/đóng gói `torch` + cache `Bio_ClinicalBERT` + checkpoint thật để `/api/v1/predict/multimodal` (và `/api/v1/predict/baseline`) trả `HTTP 200`, qua được `bash scripts/smoke_test.sh` ở chế độ strict và đo được latency `HTTP 200` cho suy luận mô hình.
   - Chạy lại `eval_rag.py` trên tập `data/processed_rebuilt_strict/test.parquet` (`strict N=302`) nếu Thành viên 2 đã bàn giao.
   - Chấm thủ công 20 mẫu trong `results/grounding_manual_audit_20_samples.json` (`human_verified: true/false`) để cập nhật `manual_semantic_precision_20_spans`.
   - Điền các ô `[TODO-TV1/TV2]` còn lại trong LaTeX (`04`, `05`, `06`), kịch bản Slide/Video và chụp lại ảnh giao diện thật sau khi hết nhãn `[MOCK]`.
