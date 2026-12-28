"use client";

import DCACurveChart from "@/components/DCACurveChart";

import { useEffect, useState } from "react";
import Link from "next/link";
import {
  Activity,
  ArrowLeft,
  BarChart3,
  CheckCircle2,
  Cpu,
  Info,
  Moon,
  RefreshCw,
  Scale,
  ShieldAlert,
  ShieldCheck,
  Sparkles,
  Sun,
  Table2,
  TrendingUp,
} from "lucide-react";
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer,
  ReferenceLine,
  Cell,
} from "recharts";
import {
  AblationStudyResponse,
  DCAPoint,
  getAblationBenchmarks,
  getClinicalEvaluationBenchmark,
  getResultsRegistry,
  ResultsRegistryResponse,
} from "@/lib/api";
import { ModelCardFooter, ResearchDisclaimerBanner } from "@/components/ResearchBannerAndFooter";

export default function AblationEvaluationPage() {
  const [data, setData] = useState<AblationStudyResponse | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [dcaPoints, setDcaPoints] = useState<DCAPoint[]>([]);
  const [dcaStatus, setDcaStatus] = useState<string>("illustrative_simulation_pending_patient_level_predictions");
  const [registry, setRegistry] = useState<ResultsRegistryResponse | null>(null);
  const [loading, setLoading] = useState<boolean>(true);
  const [isDark, setIsDark] = useState<boolean>(true);
  const [mounted, setMounted] = useState<boolean>(false);
  const [lastRefreshed, setLastRefreshed] = useState<Date | null>(null);
  const [activeTab, setActiveTab] = useState<"ablation" | "dca" | "phase3">("ablation");

  useEffect(() => {
    setMounted(true);
    setIsDark(document.documentElement.classList.contains("dark"));
  }, []);

  const toggleTheme = () => {
    if (isDark) {
      document.documentElement.classList.remove("dark");
      localStorage.setItem("theme", "light");
      setIsDark(false);
    } else {
      document.documentElement.classList.add("dark");
      localStorage.setItem("theme", "dark");
      setIsDark(true);
    }
  };

  const loadAblationData = async () => {
    setLoading(true);
    try {
      const [ablationRes, evalRes, regRes] = await Promise.all([
        getAblationBenchmarks(),
        getClinicalEvaluationBenchmark().catch(() => null),
        getResultsRegistry().catch(() => null),
      ]);
      setData(ablationRes);
      setError(null);
      setRegistry(regRes);
      if (evalRes?.decision_curve_analysis?.threshold_points?.length) {
        setDcaPoints(evalRes.decision_curve_analysis.threshold_points);
        setDcaStatus(evalRes.evaluation_metadata.dca_status ?? "illustrative_simulation_pending_patient_level_predictions");
      }
    } catch (err: unknown) {
      setData(null);
      setError(err instanceof Error ? err.message : String(err));
      setDcaPoints([]);
      setDcaStatus("illustrative_simulation_pending_patient_level_predictions");
    } finally {
      setLastRefreshed(new Date());
      setLoading(false);
    }
  };

  useEffect(() => {
    loadAblationData();
  }, []);

  if (!data) {
    return (
      <div className="flex min-h-screen flex-col items-center justify-center gap-4 px-4 text-center text-sm">
        {loading ? (
          <p className="text-slate-500">Đang tải số liệu...</p>
        ) : (
          <>
            <p className="text-amber-700 dark:text-amber-300">
              Không tải được số liệu từ backend{error ? ` (${error})` : ""}.
            </p>
            <button
              type="button"
              onClick={loadAblationData}
              className="rounded-xl bg-indigo-600 px-4 py-2 text-xs font-semibold text-white hover:bg-indigo-500"
            >
              Thử lại
            </button>
          </>
        )}
        <Link href="/" className="text-xs text-sky-600 dark:text-sky-400">
          Về trang chính
        </Link>
      </div>
    );
  }

  const concatGap =
    data.models.concat_fusion.macro_auroc - data.models.cross_attention_fusion.macro_auroc;
  const calibration = registry?.rq4_calibration;

  // Format data for Recharts BarChart comparing AUROC, F1, Accuracy
  const performanceChartData = [
    {
      name: "Tabular-only",
      fullName: "FT-Transformer (Tabular)",
      AUROC: Number((data.models.tabular_only.macro_auroc * 100).toFixed(2)),
      AUPRC: Number((data.models.tabular_only.macro_auprc * 100).toFixed(2)),
      F1: Number((data.models.tabular_only.macro_f1 * 100).toFixed(2)),
      Accuracy: Number((data.models.tabular_only.accuracy * 100).toFixed(2)),
    },
    {
      name: "Text-only",
      fullName: "Bio_ClinicalBERT (Text)",
      AUROC: Number((data.models.text_only.macro_auroc * 100).toFixed(2)),
      AUPRC: Number((data.models.text_only.macro_auprc * 100).toFixed(2)),
      F1: Number((data.models.text_only.macro_f1 * 100).toFixed(2)),
      Accuracy: Number((data.models.text_only.accuracy * 100).toFixed(2)),
    },
    {
      name: "Concat Fusion",
      fullName: "Concat (h_tab || h_text)",
      AUROC: Number((data.models.concat_fusion.macro_auroc * 100).toFixed(2)),
      AUPRC: Number((data.models.concat_fusion.macro_auprc * 100).toFixed(2)),
      F1: Number((data.models.concat_fusion.macro_f1 * 100).toFixed(2)),
      Accuracy: Number((data.models.concat_fusion.accuracy * 100).toFixed(2)),
    },
    {
      name: "Cross-Attention",
      fullName: "Cross-Attention Gated (Ours)",
      AUROC: Number((data.models.cross_attention_fusion.macro_auroc * 100).toFixed(2)),
      AUPRC: Number((data.models.cross_attention_fusion.macro_auprc * 100).toFixed(2)),
      F1: Number((data.models.cross_attention_fusion.macro_f1 * 100).toFixed(2)),
      Accuracy: Number((data.models.cross_attention_fusion.accuracy * 100).toFixed(2)),
    },
  ];

  // Format data for ECE calibration comparison chart
  const calibrationChartData = [
    {
      name: "Tabular-only",
      fullName: "FT-Transformer",
      ECE: Number((data.models.tabular_only.ece * 100).toFixed(2)),
      Brier: Number((data.models.tabular_only.brier_score * 100).toFixed(2)),
      fill: "#38bdf8",
    },
    {
      name: "Text-only",
      fullName: "Bio_ClinicalBERT",
      ECE: Number((data.models.text_only.ece * 100).toFixed(2)),
      Brier: Number((data.models.text_only.brier_score * 100).toFixed(2)),
      fill: "#34d399",
    },
    {
      name: "Concat Fusion",
      fullName: "Concat Fusion",
      ECE: Number((data.models.concat_fusion.ece * 100).toFixed(2)),
      Brier: Number((data.models.concat_fusion.brier_score * 100).toFixed(2)),
      fill: "#f59e0b",
    },
    {
      name: "Cross-Attention",
      fullName: "Cross-Attention (Ours)",
      ECE: Number((data.models.cross_attention_fusion.ece * 100).toFixed(2)),
      Brier: Number((data.models.cross_attention_fusion.brier_score * 100).toFixed(2)),
      fill: "#6366f1",
    },
  ];

  const modelsList = [
    data.models.tabular_only,
    data.models.text_only,
    data.models.concat_fusion,
    data.models.cross_attention_fusion,
  ];

  return (
    <div className="flex flex-col min-h-screen">
      <ResearchDisclaimerBanner />
      {/* Sticky Header */}
      <header className="sticky top-0 z-50 backdrop-blur-md bg-white/80 dark:bg-slate-950/80 border-b border-slate-200 dark:border-slate-800/80 transition-colors">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 h-16 flex items-center justify-between">
          <div className="flex items-center space-x-3">
            <Link
              href="/"
              className="p-2 rounded-xl border border-slate-200 dark:border-slate-800 bg-slate-100 hover:bg-slate-200 dark:bg-slate-900 dark:hover:bg-slate-800 text-slate-700 dark:text-slate-300 transition-all text-xs flex items-center gap-1.5"
            >
              <ArrowLeft className="w-4 h-4" />
              <span className="hidden sm:inline">Trang Chủ</span>
            </Link>

            <div className="h-5 w-[1px] bg-slate-200 dark:bg-slate-800" />

            <div className="flex items-center gap-2">
              <span className="font-heading text-base sm:text-lg font-bold tracking-tight text-slate-900 dark:text-white flex items-center gap-2">
                Ablation Study
                <span className="text-xs px-2 py-0.5 rounded-full bg-indigo-500/10 text-indigo-600 dark:text-indigo-400 border border-indigo-500/30">
                  Backlog 04
                </span>
              </span>
            </div>
          </div>

          <div className="flex items-center space-x-2 sm:space-x-3">
            <Link
              href="/baselines"
              className="px-3 py-1.5 rounded-xl border border-sky-200 dark:border-sky-800/60 bg-sky-50 dark:bg-sky-950/30 text-sky-700 dark:text-sky-300 text-xs font-semibold hover:bg-sky-100 dark:hover:bg-sky-900/40 transition-all flex items-center gap-1.5"
            >
              <BarChart3 className="w-3.5 h-3.5" />
              <span className="hidden sm:inline">Xem 3 Baselines</span>
            </Link>

            <button
              onClick={loadAblationData}
              disabled={loading}
              title={lastRefreshed ? `Làm mới (Lần cuối: ${lastRefreshed.toLocaleTimeString()})` : "Làm mới dữ liệu"}
              className="p-1.5 rounded-xl border border-slate-200 dark:border-slate-800 bg-slate-100 hover:bg-slate-200 dark:bg-slate-900 dark:hover:bg-slate-800 text-slate-600 dark:text-slate-300 transition-colors disabled:opacity-50"
              aria-label="Tải lại dữ liệu ablation"
            >
              <RefreshCw className={`w-4 h-4 ${loading ? "animate-spin" : ""}`} />
            </button>

            <button
              onClick={toggleTheme}
              aria-label="Chuyển chế độ sáng/tối"
              className="p-1.5 rounded-xl border border-slate-200 dark:border-slate-800 bg-slate-100 hover:bg-slate-200 dark:bg-slate-900 dark:hover:bg-slate-800 text-slate-600 dark:text-slate-300 transition-all"
            >
              {isDark ? <Sun className="w-4 h-4 text-amber-400" /> : <Moon className="w-4 h-4 text-sky-500" />}
            </button>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="flex-1 max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8 w-full space-y-8">
        {/* Hero Banner */}
        <div className="relative p-6 sm:p-8 rounded-3xl bg-gradient-to-r from-indigo-900/10 via-sky-900/5 to-emerald-900/10 border border-indigo-500/20 dark:border-indigo-500/30 overflow-hidden shadow-sm">
          <div className="max-w-3xl space-y-2">
            <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full text-xs font-semibold bg-indigo-500/10 text-indigo-700 dark:text-indigo-300 border border-indigo-500/20">
              <Sparkles className="w-3.5 h-3.5 text-indigo-500" />
              Nghiên Cứu Đánh Giá Thành Phần Đa Phương Thức (Ablation Benchmark)
            </div>
            <h1 className="text-2xl sm:text-3xl font-heading font-extrabold text-slate-900 dark:text-white tracking-tight">
              Ablation Study: Tabular vs Text vs Concat vs Cross-Attention
            </h1>
            <p className="text-xs sm:text-sm text-slate-600 dark:text-slate-400 leading-relaxed">
              Khảo sát thực nghiệm đối chứng vai trò của cơ chế chú ý liên phương thức (Cross-Attention)
              và hiệu chuẩn Temperature Scaling trên tập kiểm thử độc lập ({data.experiment_metadata.test_samples} mẫu, phân tách nhóm bệnh nhân theo dữ liệu hiện hành).
            </p>
          </div>
        </div>

        {/* Methodological Context & Scope Callout */}
        <div className="p-4 rounded-2xl bg-sky-500/10 border border-sky-500/20 text-xs text-sky-800 dark:text-sky-300 leading-relaxed flex items-start gap-3">
          <Info className="w-4 h-4 text-sky-600 dark:text-sky-400 flex-shrink-0 mt-0.5" />
          <div>
            <span className="font-semibold">Phạm vi nghiên cứu &amp; Tuyên bố y đức:</span>{" "}
            Các chỉ số đánh giá được ghi nhận trên tập dữ liệu kiểm thử chuẩn hóa nội bộ (N=302 mẫu, nguồn Synthea &amp; MTSamples). Hệ thống đóng vai trò nguyên mẫu hỗ trợ quyết định (CDSS) phục vụ mục đích nghiên cứu học thuật, không thay thế chẩn đoán chuyên môn của bác sĩ và cần tiếp tục kiểm định độc lập trên dữ liệu lâm sàng thực tế tại bệnh viện.
          </div>
        </div>

        {/* Evaluation View Mode Tabs: Ablation Benchmarks vs Clinical DCA & PROBAST */}
        <div className="flex flex-wrap items-center gap-2 border-b border-slate-200 dark:border-slate-800 pb-3">
          <button
            type="button"
            onClick={() => setActiveTab("ablation")}
            className={`flex items-center gap-2 px-4 py-2.5 rounded-xl text-xs font-bold transition-all cursor-pointer ${
              activeTab === "ablation"
                ? "bg-indigo-600 text-white shadow-md shadow-indigo-600/20"
                : "text-slate-600 dark:text-slate-400 hover:bg-slate-100 dark:hover:bg-slate-800 border border-slate-200 dark:border-slate-800"
            }`}
          >
            <BarChart3 className="w-4 h-4" />
            <span>1. Thử Nghiệm Ablation &amp; Hiệu Chuẩn ECE</span>
          </button>

          <button
            type="button"
            onClick={() => setActiveTab("dca")}
            className={`flex items-center gap-2 px-4 py-2.5 rounded-xl text-xs font-bold transition-all cursor-pointer ${
              activeTab === "dca"
                ? "bg-indigo-600 text-white shadow-md shadow-indigo-600/20"
                : "text-slate-600 dark:text-slate-400 hover:bg-slate-100 dark:hover:bg-slate-800 border border-slate-200 dark:border-slate-800"
            }`}
          >
            <Scale className="w-4 h-4" />
            <span>2. Minh họa DCA &amp; khung PROBAST (Backlog 06)</span>
            <span className="text-[10px] px-1.5 py-0.5 rounded-full bg-emerald-500/20 text-emerald-700 dark:text-emerald-300 font-normal">
              Minh họa
            </span>
          </button>

          <button
            type="button"
            onClick={() => setActiveTab("phase3")}
            className={`flex items-center gap-2 px-4 py-2.5 rounded-xl text-xs font-bold transition-all cursor-pointer ${
              activeTab === "phase3"
                ? "bg-indigo-600 text-white shadow-md shadow-indigo-600/20"
                : "text-slate-600 dark:text-slate-400 hover:bg-slate-100 dark:hover:bg-slate-800 border border-slate-200 dark:border-slate-800"
            }`}
          >
            <Activity className="w-4 h-4" />
            <span>3. Củng Cố Nghiên Cứu Phase 3 (RQ1&ndash;RQ5 &amp; Latency)</span>
          </button>
        </div>

        {activeTab === "phase3" ? (
          <div className="space-y-8 animate-in fade-in duration-200">
            {/* Provenance Banner */}
            <div className="p-4 rounded-2xl border border-amber-500/30 bg-amber-500/10 text-xs text-amber-900 dark:text-amber-200 flex items-start gap-3">
              <ShieldAlert className="w-4 h-4 text-amber-600 dark:text-amber-400 flex-shrink-0 mt-0.5" />
              <div className="space-y-1">
                <div className="font-bold">Nguồn dữ liệu: results/registry.json (Phase 3 Registry)</div>
                <p>
                  Mọi khối dưới đây đọc trực tiếp từ <code>results/registry.json</code>; khối nào còn là dữ liệu giả lập sẽ
                  hiện nhãn <strong>MOCK</strong> theo cờ <code>is_mock</code>.
                  {registry?.metadata?.is_mock_for_member1_member2 === false && (
                    <> RQ1/RQ2/RQ4 là kết quả thực nghiệm 5 seed trên tập test strict (N = 302).</>
                  )}{" "}
                  <strong>Lưu ý:</strong> dữ liệu bán tổng hợp; các lớp suy tim và viêm phổi trong tập test mỗi lớp chỉ đến từ
                  một bệnh nhân Synthea gốc – không diễn giải như hiệu năng lâm sàng.
                </p>
              </div>
            </div>

            {/* Real Section: RQ5 RAG & Grounding */}
            <div className="p-6 rounded-2xl border border-emerald-500/30 bg-white dark:bg-slate-900 shadow-sm space-y-4">
              <div className="flex flex-wrap items-center justify-between gap-2 border-b border-slate-100 dark:border-slate-800 pb-3">
                <h3 className="text-base font-bold text-slate-900 dark:text-white flex items-center gap-2">
                  <CheckCircle2 className="w-5 h-5 text-emerald-500" />
                  RQ5: Đánh Giá Truy Xuất Phác Đồ &amp; Neo Bằng Chứng (Số Liệu Thực Đo)
                </h3>
                <span className="text-[11px] px-2.5 py-0.5 rounded-full bg-emerald-500/10 text-emerald-700 dark:text-emerald-300 border border-emerald-500/20 font-semibold">
                  {registry?.rag?.query_count ?? 60} truy vấn · {registry?.rag?.corpus_size_chunks ?? 64} chunks (Qdrant:{" "}
                  {registry?.rag?.qdrant_points_count ?? 64}) · Cohen&apos;s κ = {registry?.rag?.cohens_kappa ?? "—"}
                </span>
              </div>

              <div className="p-3 rounded-xl bg-amber-500/10 border border-amber-500/30 text-[11px] text-amber-900 dark:text-amber-200 leading-relaxed">
                <strong>Phạm vi Qdrant &amp; Encoder:</strong>{" "}
                Đã xác minh đọc-chỉ{" "}
                <span className="font-mono font-semibold">
                  {registry?.rag?.qdrant_chunk_id_match_count ?? 64}/{registry?.rag?.corpus_size_chunks ?? 64}
                </span>{" "}
                (chiều <span className="font-mono">{registry?.rag?.qdrant_vector_dim_verified ?? 768}</span>,{" "}
                <code>chunk_id</code>, <code>SHA-256 text_content</code> và{" "}
                {registry?.rag?.qdrant_checked_metadata_fields?.length ?? 8} trường metadata). Các chỉ số
                Recall/MRR/nDCG dưới đây đo bằng{" "}
                <strong className="font-mono">{registry?.rag?.dense_encoder ?? "—"}</strong>
                {registry?.rag?.dense_encoder_is_semantic_model === false &&
                  " (vector băm, chưa phải encoder ngữ nghĩa)"}
                . Encoder này chủ yếu học trên tiếng Anh, còn kho phác đồ là tiếng Việt.
              </div>

              {registry?.rag?.modes && (
                <div className="overflow-x-auto">
                  <table className="w-full text-left border-collapse text-xs">
                    <thead>
                      <tr className="border-b border-slate-200 dark:border-slate-800 bg-slate-50 dark:bg-slate-800/40">
                        <th className="p-3 font-semibold">Chế độ truy xuất</th>
                        <th className="p-3 font-mono text-right">Recall@1</th>
                        <th className="p-3 font-mono text-right">Recall@3</th>
                        <th className="p-3 font-mono text-right">Recall@5</th>
                        <th className="p-3 font-mono text-right">MRR</th>
                        <th className="p-3 font-mono text-right">nDCG@5</th>
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-slate-100 dark:divide-slate-800/70">
                      {Object.entries(registry.rag.modes).map(([mode, m]) => (
                        <tr key={mode}>
                          <td className="p-3 font-semibold font-mono">{mode}</td>
                          <td className="p-3 font-mono text-right">{(m.recall_at_1 * 100).toFixed(1)}%</td>
                          <td className="p-3 font-mono text-right">{(m.recall_at_3 * 100).toFixed(1)}%</td>
                          <td className="p-3 font-mono text-right">{(m.recall_at_5 * 100).toFixed(1)}%</td>
                          <td className="p-3 font-mono text-right">{m.mrr.toFixed(4)}</td>
                          <td className="p-3 font-mono text-right">{m.ndcg_at_5.toFixed(4)}</td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              )}

              {registry?.rag?.grounding_audit_50_cases && (
                <div className="space-y-2 pt-2">
                  {!registry.rag.grounding_audit_50_cases.notes_source_is_canonical_strict_302 && (
                    <div className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full bg-amber-500/15 text-amber-800 dark:text-amber-300 border border-amber-500/30 text-[11px] font-semibold">
                      Đánh giá sơ bộ (chưa phải tập hold-out strict N=302)
                    </div>
                  )}
                  <div className="grid grid-cols-1 sm:grid-cols-3 gap-3 text-xs">
                    <div className="p-3 rounded-xl bg-slate-50 dark:bg-slate-800/40 border border-slate-200 dark:border-slate-800">
                      <div className="text-slate-500">Khớp tọa độ cắt chuỗi (50 ca — sơ bộ):</div>
                      <div className="text-lg font-bold font-mono text-emerald-600 dark:text-emerald-400">
                        {((registry.rag.grounding_audit_50_cases.span_substring_match_rate ?? 0) * 100).toFixed(1)}%
                      </div>
                      <div className="text-[10px] text-slate-500 mt-1">
                        Nguồn: {registry.rag.grounding_audit_50_cases.notes_from_dataset_count ?? 50}/50 ca từ{" "}
                        <code>{registry.rag.grounding_audit_50_cases.notes_source_path ?? "data/processed/test.parquet"}</code>{" "}
                        ({registry.rag.grounding_audit_50_cases.notes_source_is_canonical_strict_302 ? "strict 302" : `N=${registry.rag.grounding_audit_50_cases.dataset_total_rows ?? 287}, chưa phải strict 302`})
                      </div>
                    </div>
                    <div className="p-3 rounded-xl bg-slate-50 dark:bg-slate-800/40 border border-slate-200 dark:border-slate-800">
                      <div className="text-slate-500">Từ chối chuỗi ngoài văn bản (probe):</div>
                      <div className="text-lg font-bold font-mono text-indigo-600 dark:text-indigo-400">
                        {registry.rag.grounding_audit_50_cases.rejected_out_of_note_probes ?? 0}/
                        {registry.rag.grounding_audit_50_cases.injected_out_of_note_probes ?? 50}
                      </div>
                      <div className="text-[10px] text-slate-500 mt-1">
                        Chỉ kiểm tra từ chối chuỗi không nằm trong ghi chú; chưa chứng minh độ đúng ngữ nghĩa.
                      </div>
                    </div>
                    <div className="p-3 rounded-xl bg-slate-50 dark:bg-slate-800/40 border border-slate-200 dark:border-slate-800">
                      <div className="text-slate-500">Kiểm tra ngữ nghĩa (20 spans):</div>
                      {registry.rag.grounding_audit_50_cases.manual_semantic_precision_20_spans != null ? (
                        <div className="text-lg font-bold font-mono text-sky-600 dark:text-sky-400">
                          {(registry.rag.grounding_audit_50_cases.manual_semantic_precision_20_spans * 100).toFixed(1)}%
                        </div>
                      ) : (
                        <div className="text-sm font-bold text-amber-600 dark:text-amber-400 mt-1">
                          Chờ chấm tay ({registry.rag.grounding_audit_50_cases.exported_samples_for_review ?? 20} mẫu)
                        </div>
                      )}
                      <div className="text-[10px] text-slate-500 mt-1">
                        Cần con người rà soát nghĩa phủ định và sự phù hợp lâm sàng.
                      </div>
                    </div>
                  </div>
                </div>
              )}
            </div>

            {/* Real Section: System Latency */}
            {registry?.latency?.endpoints && (
              <div className="p-6 rounded-2xl border border-sky-500/30 bg-white dark:bg-slate-900 shadow-sm space-y-4">
                <div className="flex flex-wrap items-center justify-between gap-2 border-b border-slate-100 dark:border-slate-800 pb-3">
                  <h3 className="text-base font-bold text-slate-900 dark:text-white flex items-center gap-2">
                    <Cpu className="w-5 h-5 text-sky-500" />
                    Đo Độ Trễ Hệ Thống (Cold &amp; {registry.latency.num_warm_requests ?? "—"} Warm Requests)
                  </h3>
                  <div className="flex flex-wrap items-center gap-2">
                    <span className="text-[11px] px-2 py-0.5 rounded bg-sky-500/10 text-sky-700 dark:text-sky-300 border border-sky-500/20 font-mono">
                      {registry.latency.measurement_mode ?? "in_process_asgi_testclient"}
                    </span>
                    <span className="text-[11px] font-mono text-slate-500">
                      {registry.latency.device_info}
                    </span>
                  </div>
                </div>
                <div className="overflow-x-auto">
                  <table className="w-full text-left border-collapse text-xs">
                    <thead>
                      <tr className="border-b border-slate-200 dark:border-slate-800 bg-slate-50 dark:bg-slate-800/40">
                        <th className="p-3 font-semibold">Endpoint</th>
                        <th className="p-3 font-mono text-center">HTTP</th>
                        <th className="p-3 font-mono text-right">Cold (ms)</th>
                        <th className="p-3 font-mono text-right">p50 (ms)</th>
                        <th className="p-3 font-mono text-right">p95 (ms)</th>
                        <th className="p-3 font-mono text-right">p99 (ms)</th>
                        <th className="p-3 font-mono text-right">Mean (ms)</th>
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-slate-100 dark:divide-slate-800/70">
                      {Object.entries(registry.latency.endpoints).map(([ep, l]) => (
                        <tr key={ep}>
                          <td className="p-3 font-mono font-semibold">{ep}</td>
                          <td className="p-3 font-mono text-center">
                            <span
                              className={`px-2 py-0.5 rounded text-[10px] font-bold ${
                                (l.cold_status_code ?? 200) === 200
                                  ? "bg-emerald-500/15 text-emerald-700 dark:text-emerald-300"
                                  : "bg-amber-500/15 text-amber-800 dark:text-amber-300"
                              }`}
                            >
                              {l.status_codes_observed?.join(",") ?? l.cold_status_code ?? 200}
                            </span>
                          </td>
                          <td className="p-3 font-mono text-right">{l.cold_ms.toFixed(2)}</td>
                          <td className="p-3 font-mono text-right">{l.p50_ms.toFixed(2)}</td>
                          <td className="p-3 font-mono text-right">{l.p95_ms.toFixed(2)}</td>
                          <td className="p-3 font-mono text-right">{l.p99_ms.toFixed(2)}</td>
                          <td className="p-3 font-mono text-right">{l.mean_ms.toFixed(2)}</td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </div>
            )}

            {/* RQ1: fair multi-seed comparison (results/registry.json) */}
            {registry?.rq1_multiseed_comparison?.models && (
              <div className="p-6 rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 shadow-sm space-y-3">
                <div className="flex items-center justify-between gap-2">
                  <h4 className="text-sm font-bold text-slate-900 dark:text-white">
                    RQ1: So Sánh Công Bằng (5 seed, test strict N = 302)
                  </h4>
                  {registry.rq1_multiseed_comparison.is_mock !== false && (
                    <span className="text-[10px] px-2 py-0.5 rounded-full bg-amber-500/15 text-amber-800 dark:text-amber-200 font-mono font-semibold">
                      MOCK
                    </span>
                  )}
                </div>
                <div className="overflow-x-auto">
                  <table className="w-full text-xs">
                    <thead>
                      <tr className="text-left text-slate-500 border-b border-slate-200 dark:border-slate-800">
                        <th className="py-2 pr-3">Mô hình</th>
                        <th className="py-2 pr-3">AUROC (TB ± SD)</th>
                        <th className="py-2 pr-3">CI 95% (seed đại diện)</th>
                        <th className="py-2 pr-3">Macro-F1</th>
                        <th className="py-2 pr-3">ECE</th>
                        <th className="py-2">p Holm vs triển khai</th>
                      </tr>
                    </thead>
                    <tbody>
                      {registry.rq1_multiseed_comparison.models.map((m) => (
                        <tr key={m.model} className="border-b border-slate-100 dark:border-slate-800/60">
                          <td className="py-1.5 pr-3 font-medium">{m.label ?? m.model}</td>
                          <td className="py-1.5 pr-3 font-mono">
                            {m.auroc_mean.toFixed(3)} ± {m.auroc_sd.toFixed(3)}
                          </td>
                          <td className="py-1.5 pr-3 font-mono">
                            [{m.auroc_ci95[0].toFixed(3)}; {m.auroc_ci95[1].toFixed(3)}]
                          </td>
                          <td className="py-1.5 pr-3 font-mono">{m.f1_mean.toFixed(3)}</td>
                          <td className="py-1.5 pr-3 font-mono">{m.ece_mean.toFixed(3)}</td>
                          <td className="py-1.5 font-mono">
                            {m.holm_adjusted_p == null ? "—" : m.holm_adjusted_p.toFixed(3)}
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
                {registry.rq1_multiseed_comparison.note && (
                  <p className="text-[11px] text-slate-500">{registry.rq1_multiseed_comparison.note}</p>
                )}
              </div>
            )}

            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
              {registry?.rq2_text_signal_decomposition?.variants && (
                <div className="p-6 rounded-2xl border border-amber-500/30 bg-white dark:bg-slate-900 shadow-sm space-y-4">
                  <div className="flex items-center justify-between gap-2">
                    <h4 className="text-sm font-bold text-slate-900 dark:text-white">
                      RQ2: Phân Rã Tín Hiệu Văn Bản
                    </h4>
                    {registry.rq2_text_signal_decomposition.is_mock !== false && (
                      <span className="text-[10px] px-2 py-0.5 rounded-full bg-amber-500/15 text-amber-800 dark:text-amber-200 font-mono font-semibold">
                        MOCK
                      </span>
                    )}
                  </div>
                  <div className="w-full h-64">
                    <ResponsiveContainer width="100%" height="100%">
                      <BarChart data={registry.rq2_text_signal_decomposition.variants}>
                        <CartesianGrid strokeDasharray="3 3" opacity={0.4} />
                        <XAxis dataKey="variant" fontSize={11} />
                        <YAxis domain={[0.4, 1.0]} fontSize={11} />
                        <Tooltip />
                        <Legend wrapperStyle={{ fontSize: "11px" }} />
                        <Bar dataKey="tfidf_lr" name="TF-IDF + LR" fill="#38bdf8" radius={[4, 4, 0, 0]} />
                        <Bar dataKey="clinical_bert" name="Bio_ClinicalBERT" fill="#34d399" radius={[4, 4, 0, 0]} />
                        <Bar dataKey="cross_attention" name="Cross-Attention" fill="#6366f1" radius={[4, 4, 0, 0]} />
                      </BarChart>
                    </ResponsiveContainer>
                  </div>
                </div>
              )}

              {registry?.rq4_missing_modality?.scenarios && (
                <div className="p-6 rounded-2xl border border-amber-500/30 bg-white dark:bg-slate-900 shadow-sm space-y-4">
                  <div className="flex items-center justify-between gap-2">
                    <h4 className="text-sm font-bold text-slate-900 dark:text-white">
                      RQ4: Độ Bền Khi Khuyết Phương Thức
                    </h4>
                    {registry.rq4_missing_modality.is_mock !== false && (
                      <span className="text-[10px] px-2 py-0.5 rounded-full bg-amber-500/15 text-amber-800 dark:text-amber-200 font-mono font-semibold">
                        MOCK
                      </span>
                    )}
                  </div>
                  <div className="w-full h-64">
                    <ResponsiveContainer width="100%" height="100%">
                      <BarChart data={registry.rq4_missing_modality.scenarios}>
                        <CartesianGrid strokeDasharray="3 3" opacity={0.4} />
                        <XAxis dataKey="scenario" fontSize={11} />
                        <YAxis domain={[0.4, 1.0]} fontSize={11} />
                        <Tooltip />
                        <Legend wrapperStyle={{ fontSize: "11px" }} />
                        <Bar dataKey="cross_attention_auroc" name="Cross-Attention" fill="#6366f1" radius={[4, 4, 0, 0]} />
                        <Bar dataKey="tabular_only_auroc" name="Tabular-only" fill="#38bdf8" radius={[4, 4, 0, 0]} />
                        <Bar dataKey="text_only_auroc" name="Text-only" fill="#34d399" radius={[4, 4, 0, 0]} />
                      </BarChart>
                    </ResponsiveContainer>
                  </div>
                </div>
              )}
            </div>
          </div>
        ) : activeTab === "dca" ? (
          <div className="space-y-8 animate-in fade-in duration-200">
            {/* Interactive DCA Curve Component */}
            <DCACurveChart points={dcaPoints} isDark={isDark} dcaStatus={dcaStatus} />

            {/* PROBAST 4 Domains Compliance Matrix */}
            <div className="p-6 rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 shadow-sm space-y-4">
              <div className="flex items-center justify-between border-b border-slate-100 dark:border-slate-800 pb-3">
                <div className="flex items-center gap-2">
                  <ShieldCheck className="w-5 h-5 text-emerald-500" />
                  <h3 className="text-base font-bold text-slate-900 dark:text-white">
                    Bảng Thẩm Định 20 Tiêu Chí PROBAST (Prediction Model Risk of Bias Assessment)
                  </h3>
                </div>
                <span className="text-xs px-2.5 py-1 rounded-full bg-emerald-500/10 text-emerald-600 dark:text-emerald-400 font-semibold border border-emerald-500/20">
                  Chưa có đánh giá PROBAST độc lập
                </span>
              </div>

              <div className="grid grid-cols-1 md:grid-cols-2 gap-4 text-xs">
                <div className="p-4 rounded-xl border border-slate-100 dark:border-slate-800 bg-slate-50/50 dark:bg-slate-800/30 space-y-2">
                  <div className="font-bold text-slate-900 dark:text-white flex items-center justify-between">
                    <span>Miền 1: Người Tham Gia (Participants)</span>
                    <span className="text-slate-500 font-bold">Chưa đánh giá</span>
                  </div>
                  <p className="text-slate-600 dark:text-slate-400 text-[11px] leading-relaxed">
                    Cần mô tả nguồn dữ liệu, tiêu chí chọn mẫu và khả năng áp dụng cho quần thể bệnh nhân thực tế.
                  </p>
                </div>

                <div className="p-4 rounded-xl border border-slate-100 dark:border-slate-800 bg-slate-50/50 dark:bg-slate-800/30 space-y-2">
                  <div className="font-bold text-slate-900 dark:text-white flex items-center justify-between">
                    <span>Miền 2: Biến Dự Đoán (Predictors)</span>
                    <span className="text-slate-500 font-bold">Chưa đánh giá</span>
                  </div>
                  <p className="text-slate-600 dark:text-slate-400 text-[11px] leading-relaxed">
                    Cần kiểm tra mốc thời gian của từng biến và chứng minh không có rò rỉ thông tin sau chẩn đoán.
                  </p>
                </div>

                <div className="p-4 rounded-xl border border-slate-100 dark:border-slate-800 bg-slate-50/50 dark:bg-slate-800/30 space-y-2">
                  <div className="font-bold text-slate-900 dark:text-white flex items-center justify-between">
                    <span>Miền 3: Kết Cục Chẩn Đoán (Outcome)</span>
                    <span className="text-slate-500 font-bold">Chưa đánh giá</span>
                  </div>
                  <p className="text-slate-600 dark:text-slate-400 text-[11px] leading-relaxed">
                    Cần kiểm tra quy trình gán nhãn và mức độ độc lập giữa người gán nhãn với dự đoán mô hình.
                  </p>
                </div>

                <div className="p-4 rounded-xl border border-slate-100 dark:border-slate-800 bg-slate-50/50 dark:bg-slate-800/30 space-y-2">
                  <div className="font-bold text-slate-900 dark:text-white flex items-center justify-between">
                    <span>Miền 4: Phân Tích Số Liệu (Analysis)</span>
                    <span className="text-slate-500 font-bold">Chưa đánh giá</span>
                  </div>
                  <p className="text-slate-600 dark:text-slate-400 text-[11px] leading-relaxed">
                    Cần đánh giá sai lệch, hiệu chuẩn, thiếu dữ liệu và kiểm định ngoài trước khi chấm mức nguy cơ.
                  </p>
                </div>
              </div>
            </div>
          </div>
        ) : (
          <div className="space-y-8 animate-in fade-in duration-200">
            {/* 4 Summary Stat Cards */}
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
          <div className="p-5 rounded-2xl border border-indigo-200 dark:border-indigo-900/50 bg-white dark:bg-slate-900 shadow-sm space-y-1.5">
            <div className="flex items-center justify-between text-xs font-semibold text-slate-500">
              <span>Độ Tăng Trưởng AUROC</span>
              <TrendingUp className="w-4 h-4 text-indigo-500" />
            </div>
            <div className="text-2xl sm:text-3xl font-black font-mono text-indigo-600 dark:text-indigo-400">
              {data.key_findings.auroc_gain_over_tabular > 0 ? "+" : ""}
              {(data.key_findings.auroc_gain_over_tabular * 100).toFixed(2)}%
            </div>
            <p className="text-[11px] text-slate-500">
              So với FT-Transformer, trung bình 5 seed trên tập kiểm thử.
            </p>
          </div>

          <div className="p-5 rounded-2xl border border-emerald-200 dark:border-emerald-900/50 bg-white dark:bg-slate-900 shadow-sm space-y-1.5">
            <div className="flex items-center justify-between text-xs font-semibold text-slate-500">
              <span>Macro AUROC</span>
              <Sparkles className="w-4 h-4 text-emerald-500" />
            </div>
            <div className="text-2xl sm:text-3xl font-black font-mono text-emerald-600 dark:text-emerald-400">
              {(data.models.cross_attention_fusion.macro_auroc * 100).toFixed(2)}%
            </div>
            <p className="text-[11px] text-slate-500">
              Cấu hình Cross-Attention Gated Fusion (Ours).
            </p>
          </div>

          <div className="p-5 rounded-2xl border border-sky-200 dark:border-sky-900/50 bg-white dark:bg-slate-900 shadow-sm space-y-1.5">
            <div className="flex items-center justify-between text-xs font-semibold text-slate-500">
              <span>Macro F1-Score Đạt Được</span>
              <Activity className="w-4 h-4 text-sky-500" />
            </div>
            <div className="text-2xl sm:text-3xl font-black font-mono text-sky-600 dark:text-sky-400">
              {(data.models.cross_attention_fusion.macro_f1 * 100).toFixed(2)}%
            </div>
            <p className="text-[11px] text-slate-500">
              So sánh với các cấu hình khác trên cùng tập kiểm thử.
            </p>
          </div>

          <div className="p-5 rounded-2xl border border-teal-200 dark:border-teal-900/50 bg-white dark:bg-slate-900 shadow-sm space-y-1.5">
            <div className="flex items-center justify-between text-xs font-semibold text-slate-500">
              <span>Độ Hiệu Chuẩn ECE</span>
              <ShieldCheck className="w-4 h-4 text-teal-500" />
            </div>
            <div className="text-2xl sm:text-3xl font-black font-mono text-teal-600 dark:text-teal-400">
              {(data.models.cross_attention_fusion.ece * 100).toFixed(2)}%
            </div>
            <p className="text-[11px] text-slate-500">
              ECE của cấu hình này theo tập kiểm thử hiện hành.
            </p>
          </div>
        </div>

        {/* Charts Grid */}
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          {/* Chart 1: Performance Bar Chart */}
          <div className="p-6 rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 shadow-sm space-y-4">
            <div className="flex items-center justify-between border-b border-slate-100 dark:border-slate-800 pb-3">
              <div>
                <h3 className="text-sm font-bold text-slate-900 dark:text-white flex items-center gap-2">
                  <BarChart3 className="w-4 h-4 text-sky-500" />
                  So Sánh Năng Lực Phân Biệt &amp; Độ Chính Xác (%)
                </h3>
                <p className="text-xs text-slate-500 mt-0.5">
                  Đối chứng giữa 4 cấu hình mô hình trên tập kiểm thử độc lập (N=302).
                </p>
              </div>
            </div>

            {mounted && (
              <div className="w-full h-72 sm:h-80">
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart data={performanceChartData} margin={{ top: 10, right: 10, left: -15, bottom: 0 }}>
                    <CartesianGrid strokeDasharray="3 3" opacity={0.15} />
                    <XAxis dataKey="name" tick={{ fontSize: 11 }} />
                    <YAxis domain={[50, 100]} tick={{ fontSize: 11 }} />
                    <Tooltip
                      contentStyle={{
                        backgroundColor: isDark ? "#0f172a" : "#ffffff",
                        borderColor: isDark ? "#334155" : "#e2e8f0",
                        borderRadius: "12px",
                        fontSize: "12px",
                      }}
                    />
                    <Legend wrapperStyle={{ fontSize: "11px", paddingTop: "8px" }} />
                    <Bar dataKey="AUROC" fill="#38bdf8" radius={[4, 4, 0, 0]} name="Macro AUROC" />
                    <Bar dataKey="F1" fill="#34d399" radius={[4, 4, 0, 0]} name="Macro F1" />
                    <Bar dataKey="Accuracy" fill="#818cf8" radius={[4, 4, 0, 0]} name="Accuracy" />
                  </BarChart>
                </ResponsiveContainer>
              </div>
            )}
          </div>

          {/* Chart 2: ECE Calibration Chart */}
          <div className="p-6 rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 shadow-sm space-y-4">
            <div className="flex items-center justify-between border-b border-slate-100 dark:border-slate-800 pb-3">
              <div>
                <h3 className="text-sm font-bold text-slate-900 dark:text-white flex items-center gap-2">
                  <ShieldAlert className="w-4 h-4 text-emerald-500" />
                  Sai Lệch Hiệu Chuẩn ECE (Thấp Hơn Là Tốt Hơn)
                </h3>
                <p className="text-xs text-slate-500 mt-0.5">
                  Đường nét đứt màu đỏ biểu thị ngưỡng khuyến nghị tham khảo (ECE = 5.0%).
                </p>
              </div>
            </div>

            {mounted && (
              <div className="w-full h-72 sm:h-80">
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart data={calibrationChartData} margin={{ top: 10, right: 10, left: -15, bottom: 0 }}>
                    <CartesianGrid strokeDasharray="3 3" opacity={0.15} />
                    <XAxis dataKey="name" tick={{ fontSize: 11 }} />
                    <YAxis domain={[0, 14]} tick={{ fontSize: 11 }} label={{ value: "ECE (%)", angle: -90, position: "insideLeft", fontSize: 11 }} />
                    <Tooltip
                      contentStyle={{
                        backgroundColor: isDark ? "#0f172a" : "#ffffff",
                        borderColor: isDark ? "#334155" : "#e2e8f0",
                        borderRadius: "12px",
                        fontSize: "12px",
                      }}
                    />
                    <ReferenceLine y={5.0} stroke="#ef4444" strokeDasharray="4 4" label={{ value: "Ngưỡng ECE < 5%", fill: "#ef4444", fontSize: 10, position: "top" }} />
                    <Bar dataKey="ECE" radius={[4, 4, 0, 0]} name="ECE (%)">
                      {calibrationChartData.map((entry, index) => (
                        <Cell key={`cell-${index}`} fill={entry.fill} />
                      ))}
                    </Bar>
                  </BarChart>
                </ResponsiveContainer>
              </div>
            )}
          </div>
        </div>

        {/* Detailed Metrics Comparison Table */}
        <div className="p-6 rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 shadow-sm space-y-4">
          <div className="flex items-center justify-between border-b border-slate-100 dark:border-slate-800 pb-3">
            <h3 className="text-sm font-bold text-slate-900 dark:text-white flex items-center gap-2">
              <Table2 className="w-4 h-4 text-indigo-500" />
              Bảng Tổng Hợp Chỉ Số Thực Nghiệm Ablation (Ablation Matrix)
            </h3>
            <span className="text-xs text-slate-500">Hold-out Test Set (N=302)</span>
          </div>

          <div className="overflow-x-auto">
            <table className="w-full text-left text-xs border-collapse">
              <thead>
                <tr className="border-b border-slate-200 dark:border-slate-800 text-slate-500 font-semibold">
                  <th className="py-3 px-3">Cấu Hình Mô Hình</th>
                  <th className="py-3 px-3">Phương Thức Dữ Liệu</th>
                  <th className="py-3 px-3 text-right">Macro AUROC</th>
                  <th className="py-3 px-3 text-right">Macro AUPRC</th>
                  <th className="py-3 px-3 text-right">Macro F1</th>
                  <th className="py-3 px-3 text-right">Accuracy</th>
                  <th className="py-3 px-3 text-right">Brier Score</th>
                  <th className="py-3 px-3 text-right">ECE</th>
                  <th className="py-3 px-3 text-right">Δ AUROC vs Tabular</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100 dark:divide-slate-800/60 font-mono">
                {modelsList.map((m) => {
                  const isBest = m.id === "cross_attention_fusion";
                  return (
                    <tr
                      key={m.id}
                      className={`transition-colors ${
                        isBest
                          ? "bg-indigo-500/5 dark:bg-indigo-950/20 font-semibold text-indigo-900 dark:text-indigo-200"
                          : "hover:bg-slate-50 dark:hover:bg-slate-800/40 text-slate-700 dark:text-slate-300"
                      }`}
                    >
                      <td className="py-3.5 px-3 font-sans font-medium flex items-center gap-2">
                        {isBest && <Sparkles className="w-3.5 h-3.5 text-indigo-500 flex-shrink-0" />}
                        <span>{m.name}</span>
                      </td>
                      <td className="py-3.5 px-3 font-sans text-slate-500 text-[11px]">{m.modality}</td>
                      <td className="py-3.5 px-3 text-right font-bold">
                        {m.macro_auroc.toFixed(4)}
                      </td>
                      <td className="py-3.5 px-3 text-right">{m.macro_auprc.toFixed(4)}</td>
                      <td className="py-3.5 px-3 text-right">{m.macro_f1.toFixed(4)}</td>
                      <td className="py-3.5 px-3 text-right">{m.accuracy.toFixed(4)}</td>
                      <td className="py-3.5 px-3 text-right">{m.brier_score.toFixed(4)}</td>
                      <td className="py-3.5 px-3 text-right">
                        <span
                          className={`px-2 py-0.5 rounded text-[11px] ${
                            m.ece < 0.05
                              ? "bg-emerald-500/10 text-emerald-600 dark:text-emerald-400 font-bold"
                              : "bg-rose-500/10 text-rose-600 dark:text-rose-400"
                          }`}
                        >
                          {m.ece.toFixed(4)}
                        </span>
                      </td>
                      <td className="py-3.5 px-3 text-right">
                        {m.net_gain_auroc && m.net_gain_auroc > 0 ? (
                          <span className="text-emerald-600 dark:text-emerald-400 font-bold">
                            +{(m.net_gain_auroc * 100).toFixed(2)}%
                          </span>
                        ) : (
                          <span className="text-slate-400">-</span>
                        )}
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
        </div>

        {/* Technical Insights & Hypotheses Validated */}
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
          <div className="p-5 rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 shadow-sm space-y-2.5">
            <div className="flex items-center gap-2 text-xs font-bold text-slate-900 dark:text-white">
              <Scale className="w-4 h-4 text-sky-500" />
              <span>Tại sao Concat kém hơn Cross-Attention?</span>
            </div>
            <p className="text-xs text-slate-600 dark:text-slate-400 leading-relaxed">
              Mô hình Concat ghép phẳng hai vector [h_tab || h_text] nhưng chưa khai thác được tương tác ma trận chú ý chéo giữa chỉ số số học và từ vựng lâm sàng, ghi nhận AUROC thấp hơn ({concatGap.toFixed(4)}) so với Cross-Attention trên tập kiểm thử này.
            </p>
          </div>

          <div className="p-5 rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 shadow-sm space-y-2.5">
            <div className="flex items-center gap-2 text-xs font-bold text-slate-900 dark:text-white">
              <Cpu className="w-4 h-4 text-emerald-500" />
              <span>Vai trò &ldquo;Mỏ neo huyết động học&rdquo;</span>
            </div>
            <p className="text-xs text-slate-600 dark:text-slate-400 leading-relaxed">
              Dữ liệu bảng cung cấp các trị số sinh tồn định lượng khách quan, hỗ trợ ổn định dự đoán và giảm thiểu nguy cơ chệch hướng khi văn bản lâm sàng có nhiều từ vựng bệnh cảnh nặng (như trường hợp ca PT-0254).
            </p>
          </div>

          <div className="p-5 rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 shadow-sm space-y-2.5">
            <div className="flex items-center gap-2 text-xs font-bold text-slate-900 dark:text-white">
              <ShieldCheck className="w-4 h-4 text-indigo-500" />
              <span>Hiệu chuẩn Temperature Scaling</span>
            </div>
            <p className="text-xs text-slate-600 dark:text-slate-400 leading-relaxed">
              {calibration
                ? `ECE của mô hình triển khai: ${(calibration.methods.uncalibrated.ece_10_equal_width * 100).toFixed(2)}% trước và ${(calibration.methods.temperature.ece_10_equal_width * 100).toFixed(2)}% sau hiệu chuẩn (T = ${calibration.temperature}). Vẫn cao hơn mốc 5%.`
                : "Chưa có số liệu hiệu chuẩn."}
            </p>
          </div>
        </div>
          </div>
        )}
      </main>

      {/* Footer */}
      <ModelCardFooter />
    </div>
  );
}
