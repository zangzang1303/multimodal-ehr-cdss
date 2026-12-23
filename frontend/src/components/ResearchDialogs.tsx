"use client";

import React, { useEffect, useState } from "react";
import Link from "next/link";
import { ArrowRight, Loader2 } from "lucide-react";
import Dialog from "@/components/Dialog";
import {
  AblationStudyResponse,
  BaselineInferenceResponse,
  BenchmarkResultsResponse,
  getAblationBenchmarks,
  getBaselineBenchmarks,
} from "@/lib/api";

const fmt = (value: number | undefined | null) =>
  typeof value === "number" ? value.toFixed(3) : "–";

const pct = (value: number | undefined | null) =>
  typeof value === "number" ? `${(value * 100).toFixed(1)}%` : "–";

const thClass = "py-2 px-2 text-left font-semibold text-slate-500 dark:text-slate-400";
const tdClass = "py-2 px-2 font-mono text-slate-800 dark:text-slate-200";

function DetailLink({ href, label }: { href: string; label: string }) {
  return (
    <Link
      href={href}
      className="inline-flex items-center gap-1.5 px-3.5 py-2 rounded-xl bg-indigo-600 hover:bg-indigo-500 text-white text-xs font-semibold"
    >
      {label}
      <ArrowRight className="w-3.5 h-3.5" />
    </Link>
  );
}

function LoadState({ loading, error }: { loading: boolean; error: string | null }) {
  if (loading) {
    return (
      <div className="flex items-center gap-2 text-sm text-slate-500">
        <Loader2 className="w-4 h-4 animate-spin" /> Đang tải số liệu...
      </div>
    );
  }
  if (error) {
    return (
      <p className="text-sm text-amber-700 dark:text-amber-300">
        Không tải được số liệu từ backend ({error}). Không hiển thị số liệu dự phòng cũ.
      </p>
    );
  }
  return null;
}

/** Fetch once per opening, never falling back to the superseded hard-coded numbers. */
function useStrictFetch<T>(isOpen: boolean, fetcher: () => Promise<T>) {
  const [data, setData] = useState<T | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);
  useEffect(() => {
    if (!isOpen) return;
    let cancelled = false;
    setLoading(true);
    setError(null);
    fetcher()
      .then((value) => !cancelled && setData(value))
      .catch((err: unknown) => !cancelled && setError(err instanceof Error ? err.message : String(err)))
      .finally(() => !cancelled && setLoading(false));
    return () => {
      cancelled = true;
    };
    // fetcher is a stable module-level call wrapper
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [isOpen]);
  return { data, error, loading };
}

interface OpenProps {
  isOpen: boolean;
  onClose: () => void;
}

export function BaselinesDialog({ isOpen, onClose }: OpenProps) {
  const { data, error, loading } = useStrictFetch<BenchmarkResultsResponse>(isOpen, () =>
    getBaselineBenchmarks({ allowFallback: false })
  );
  const rows = data ? Object.values(data.results) : [];
  const eceOver = rows.filter((r) => r.ece > 0.05).map((r) => r.model_type);

  return (
    <Dialog
      isOpen={isOpen}
      onClose={onClose}
      title="So sánh 3 mô hình nền tảng (Baselines)"
      subtitle={
        data
          ? `Tập kiểm thử độc lập N=${data.benchmark_metadata.test_samples}, ${data.benchmark_metadata.num_classes} lớp bệnh`
          : "Mô hình đơn phương thức dùng làm đối chứng"
      }
      footer={<DetailLink href="/baselines" label="Mở trang chi tiết" />}
    >
      <LoadState loading={loading} error={error} />
      {data && (
        <div className="space-y-4">
          <table className="w-full text-xs">
            <thead>
              <tr className="border-b border-slate-200 dark:border-slate-800">
                <th className={thClass}>Mô hình</th>
                <th className={thClass}>Dữ liệu</th>
                <th className={thClass}>AUROC</th>
                <th className={thClass}>AUPRC</th>
                <th className={thClass}>Macro-F1</th>
                <th className={thClass}>ECE</th>
              </tr>
            </thead>
            <tbody>
              {rows.map((r) => (
                <tr key={r.model_type} className="border-b border-slate-100 dark:border-slate-800/60">
                  <td className="py-2 px-2 font-semibold text-slate-900 dark:text-white">{r.model_type}</td>
                  <td className="py-2 px-2 text-slate-500 dark:text-slate-400">{r.data_modality}</td>
                  <td className={tdClass}>{fmt(r.macro_auroc)}</td>
                  <td className={tdClass}>{fmt(r.macro_auprc)}</td>
                  <td className={tdClass}>{fmt(r.macro_f1)}</td>
                  <td className={tdClass}>{fmt(r.ece)}</td>
                </tr>
              ))}
            </tbody>
          </table>
          <ul className="text-xs text-slate-600 dark:text-slate-400 space-y-1 list-disc pl-4">
            <li>
              ECE &gt; 0,05: {eceOver.length ? eceOver.join(", ") : "không có mô hình nào"}.
            </li>
            {data.summary_findings.clinical_blindspot && <li>{data.summary_findings.clinical_blindspot}</li>}
            {data.summary_findings.external_validity_warning && (
              <li>{data.summary_findings.external_validity_warning}</li>
            )}
          </ul>
        </div>
      )}
    </Dialog>
  );
}

export function AblationDialog({ isOpen, onClose }: OpenProps) {
  const { data, error, loading } = useStrictFetch<AblationStudyResponse>(isOpen, () =>
    getAblationBenchmarks({ allowFallback: false })
  );
  const rows = data ? Object.values(data.models) : [];

  return (
    <Dialog
      isOpen={isOpen}
      onClose={onClose}
      title="Đánh giá mô hình đa phương thức (Ablation)"
      subtitle={
        data
          ? `${data.experiment_metadata.split_strategy}, N=${data.experiment_metadata.test_samples}`
          : "So sánh Tabular / Text / Concat / Cross-Attention"
      }
      footer={<DetailLink href="/evaluation" label="Mở trang đánh giá đầy đủ" />}
    >
      <LoadState loading={loading} error={error} />
      {data && (
        <div className="space-y-4">
          <table className="w-full text-xs">
            <thead>
              <tr className="border-b border-slate-200 dark:border-slate-800">
                <th className={thClass}>Cấu hình</th>
                <th className={thClass}>AUROC</th>
                <th className={thClass}>AUPRC</th>
                <th className={thClass}>Macro-F1</th>
                <th className={thClass}>ECE</th>
              </tr>
            </thead>
            <tbody>
              {rows.map((r) => (
                <tr
                  key={r.id}
                  className={`border-b border-slate-100 dark:border-slate-800/60 ${
                    r.name === data.key_findings.best_configuration ? "bg-indigo-500/5" : ""
                  }`}
                >
                  <td className="py-2 px-2 font-semibold text-slate-900 dark:text-white">{r.name}</td>
                  <td className={tdClass}>{fmt(r.macro_auroc)}</td>
                  <td className={tdClass}>{fmt(r.macro_auprc)}</td>
                  <td className={tdClass}>{fmt(r.macro_f1)}</td>
                  <td className={tdClass}>{fmt(r.ece)}</td>
                </tr>
              ))}
            </tbody>
          </table>
          <p className="text-xs text-slate-600 dark:text-slate-400">
            {data.key_findings.conclusion} Kết luận đầy đủ (CI 95% đa seed, so sánh với Bio_ClinicalBERT
            fine-tune) nằm ở trang đánh giá.
          </p>
        </div>
      )}
    </Dialog>
  );
}

const BASELINE_LABELS: Record<string, string> = {
  classical_tabular: "CatBoost (bảng số)",
  tabular_deep: "FT-Transformer (bảng số)",
  text_only: "Bio_ClinicalBERT (ghi chú)",
};

interface PatientBaselinesProps extends OpenProps {
  response: BaselineInferenceResponse | null;
  error: string | null;
}

export function PatientBaselinesDialog({ isOpen, onClose, response, error }: PatientBaselinesProps) {
  return (
    <Dialog
      isOpen={isOpen}
      onClose={onClose}
      title="Đối chứng 3 baseline cho bệnh nhân này"
      subtitle="Dự đoán của từng mô hình đơn phương thức trên cùng dữ liệu đầu vào"
    >
      {response ? (
        <table className="w-full text-xs">
          <thead>
            <tr className="border-b border-slate-200 dark:border-slate-800">
              <th className={thClass}>Mô hình</th>
              <th className={thClass}>Chẩn đoán</th>
              <th className={thClass}>Độ tin cậy</th>
            </tr>
          </thead>
          <tbody>
            {Object.entries(response.baseline_results).map(([key, r]) => (
              <tr key={key} className="border-b border-slate-100 dark:border-slate-800/60">
                <td className="py-2 px-2 font-semibold text-slate-900 dark:text-white">
                  {BASELINE_LABELS[key] || key}
                </td>
                <td className={tdClass}>{r.predicted_class}</td>
                <td className={tdClass}>{pct(r.confidence)}</td>
              </tr>
            ))}
          </tbody>
        </table>
      ) : (
        <div className="text-sm text-amber-700 dark:text-amber-300 space-y-2">
          <p>Chưa có kết quả baseline cho bệnh nhân này.</p>
          {error && <p className="text-xs font-mono text-slate-500 dark:text-slate-400">{error}</p>}
          <p className="text-xs text-slate-600 dark:text-slate-400">
            Mô hình baseline chưa được export. Chạy{" "}
            <code className="font-mono">python scripts/export_baseline_artifacts.py</code> (cần bộ dữ
            liệu canonical) rồi khởi động lại API.
          </p>
        </div>
      )}
    </Dialog>
  );
}
