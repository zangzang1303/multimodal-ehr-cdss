"use client";

import React, { useCallback, useEffect, useRef, useState } from "react";
import {
  Activity,
  AlertTriangle,
  Database,
  FileSpreadsheet,
  FileText,
  Info,
  Play,
  RotateCcw,
  Sparkles,
} from "lucide-react";
import {
  BaselineInferenceResponse,
  MultimodalMockResponse,
  PatientInferenceRequest,
  predictBaselines,
  predictMultimodal,
  TabularFeatures,
} from "@/lib/api";
import DiagnosticCard from "@/components/DiagnosticCard";
import { PatientBaselinesDialog } from "@/components/ResearchDialogs";

interface FieldMeta {
  key: keyof Pick<
    TabularFeatures,
    | "age"
    | "systolic_bp"
    | "diastolic_bp"
    | "heart_rate"
    | "respiratory_rate"
    | "spo2"
    | "temperature"
    | "wbc_count"
    | "crp"
  >;
  label: string;
  /** Nhãn ngắn hiển thị trên lưới gọn; `label` đầy đủ nằm trong tooltip. */
  short: string;
  unit: string;
  min: number;
  max: number;
  normalMin: number;
  normalMax: number;
  step?: string;
}

const NUMERICAL_FIELDS: FieldMeta[] = [
  {
    key: "age",
    label: "Tuổi (Age)",
    short: "Tuổi",
    unit: "năm",
    min: 18,
    max: 110,
    normalMin: 18,
    normalMax: 65,
    step: "1",
  },
  {
    key: "systolic_bp",
    label: "Huyết áp tâm thu (Systolic BP)",
    short: "HA tâm thu",
    unit: "mmHg",
    min: 60,
    max: 240,
    normalMin: 90,
    normalMax: 130,
    step: "1",
  },
  {
    key: "diastolic_bp",
    label: "Huyết áp tâm trương (Diastolic BP)",
    short: "HA tâm trương",
    unit: "mmHg",
    min: 40,
    max: 140,
    normalMin: 60,
    normalMax: 85,
    step: "1",
  },
  {
    key: "heart_rate",
    label: "Nhịp tim (Heart Rate)",
    short: "Nhịp tim",
    unit: "bpm",
    min: 30,
    max: 220,
    normalMin: 60,
    normalMax: 100,
    step: "1",
  },
  {
    key: "respiratory_rate",
    label: "Nhịp thở (Respiratory Rate)",
    short: "Nhịp thở",
    unit: "lần/phút",
    min: 8,
    max: 50,
    normalMin: 12,
    normalMax: 20,
    step: "1",
  },
  {
    key: "spo2",
    label: "Độ bão hòa oxy (SpO2)",
    short: "SpO2",
    unit: "%",
    min: 60,
    max: 100,
    normalMin: 95,
    normalMax: 100,
    step: "0.5",
  },
  {
    key: "temperature",
    label: "Nhiệt độ (Temperature)",
    short: "Nhiệt độ",
    unit: "°C",
    min: 35.0,
    max: 42.0,
    normalMin: 36.5,
    normalMax: 37.5,
    step: "0.1",
  },
  {
    key: "wbc_count",
    label: "Bạch cầu (WBC Count)",
    short: "Bạch cầu (WBC)",
    unit: "10⁹/L",
    min: 1.0,
    max: 50.0,
    normalMin: 4.0,
    normalMax: 10.0,
    step: "0.1",
  },
  {
    key: "crp",
    label: "Chỉ số viêm (CRP)",
    short: "CRP",
    unit: "mg/L",
    min: 0.0,
    max: 300.0,
    normalMin: 0.0,
    normalMax: 5.0,
    step: "0.1",
  },
];

/**
 * Hai ca mẫu dựng lại theo khung ghi chú của bộ dữ liệu, không phải bản ghi gốc. Họ tên, CCCD,
 * BHYT và số điện thoại là dữ liệu giả.
 *
 * Lưu ý: mô hình hiện tại rất nhạy với giờ khám. Giờ chẵn (00:00, 08:00...) đẩy kết quả về COPD,
 * nhiều khả năng do bản ghi COPD lấy ngày không kèm giờ khi tạo dữ liệu. Đổi giờ ở đây sẽ đổi kết quả.
 */
const CASE_1_NOTE = `CLINICAL ENCOUNTER NOTE - BỆNH VIỆN THỐNG NHẤT
Patient ID: PT-0044 | Encounter ID: ENC-0044
Patient Name: Đặng Thu Mai | Gender: F | Age: 18
SSN: 012345678901 | Insurance: DN412345678901 | Phone: 0912345678
Date of Service: 12/05/1984 14:35 | Physician: BS. Nguyễn Văn An
----------------------------------------------------------------------
CHIEF COMPLAINT:
Patient Đặng Thu Mai presents for evaluation of acute/subacute respiratory condition.

HISTORY OF PRESENT ILLNESS:
Patient 18yo presents on 12/05/1984 with cough, shortness of breath, and fatigue.

PHYSICAL EXAMINATION:
BP: 106.2/78.0 mmHg, HR: 70.6 bpm, SpO2: 97.3%.

MEDICATIONS:
Inhalers and cardiovascular medications as prescribed.

Diagnostic assessment withheld from model input.`;

const CASE_2_NOTE = `ELECTRONIC HEALTH RECORD - CLINICAL ENCOUNTER NOTE
Facility: BỆNH VIỆN CHỢ RẪY | Department of Medicine
Patient ID: PT-0254 | Encounter ID: ENC-0254
Patient Name: Huỳnh Phương Mai | Gender: F | Age: 65
Date of Service: 12/05/2020 00:00 | Attending Physician: BS. Nguyễn Văn An
Citizen ID/SSN: 012345678901 | Insurance ID (BHYT): DN412345678901 | Contact: 0912345678
Residential Address: Hà Nội, Vietnam
======================================================================
VITALS AT ADMISSION:
BP: 116/80 mmHg | HR: 64 bpm | RR: 12 bpm | SpO2: 95.6% | Temp: 37.8 C
WBC: 4.3 x10^9/L | CRP: 7.1 mg/L | Smoking Status: NEVER
Comorbidities: Hypertension (0), Diabetes (0)
----------------------------------------------------------------------
CHIEF COMPLAINT:
Patient referred for evaluation of tracheostomy tube placement and treatment recommendations.

HISTORY OF PRESENT ILLNESS:
Patient is suffering from end-stage [REDACTED_DIAGNOSIS], who required tracheostomy tube placement about three months ago when being treated for acute exacerbation of [REDACTED_DIAGNOSIS] and having difficulty coming off ventilatory support. Patient now resides in an extended care facility with a capped tracheostomy tube.

PHYSICAL EXAMINATION:
Auscultation of lungs reveals bilateral breath sounds with intermittent crackles/wheezes; heart shows regular rhythm.

MEDICATIONS:
Prevacid, folic acid, aspirin, morphine sulfate, Pulmicort, Risperdal, Colace, clonazepam, Lotrisone, Roxanol, Ambien, Zolpidem tartrate, simethicone, Robitussin, and prednisone.
----------------------------------------------------------------------
PRE-DIAGNOSTIC NOTE (ASSESSMENT REMOVED):
[Diagnostic assessment withheld from model input.]`;

const INITIAL_TABULAR: TabularFeatures = {
  age: 45,
  systolic_bp: 120,
  diastolic_bp: 80,
  heart_rate: 75,
  respiratory_rate: 16,
  spo2: 98,
  temperature: 36.8,
  wbc_count: 6.5,
  crp: 1.5,
  gender: "M",
  smoking_status: "NEVER",
  history_hypertension: 0,
  history_diabetes: 0,
};

export default function PatientDataForm() {
  const [tabular, setTabular] = useState<TabularFeatures>(INITIAL_TABULAR);
  const [patientId, setPatientId] = useState<string>("PT-001");
  const [clinicalNotes, setClinicalNotes] = useState<string>("");
  /** Ghi chú thực sự đã gửi đi: phần đối chiếu chứng cứ chỉ được dùng văn bản này. */
  const [submittedNotes, setSubmittedNotes] = useState<string>("");
  const [loading, setLoading] = useState<boolean>(false);
  const [error, setError] = useState<string | null>(null);
  const [predictionResponse, setPredictionResponse] =
    useState<BaselineInferenceResponse | null>(null);
  const [baselineError, setBaselineError] = useState<string | null>(null);
  const [showBaselines, setShowBaselines] = useState<boolean>(false);
  const closeBaselines = useCallback(() => setShowBaselines(false), []);
  const [multimodalResponse, setMultimodalResponse] =
    useState<MultimodalMockResponse | null>(null);
  const [modalityMode, setModalityMode] = useState<
    "full" | "drop_text" | "drop_tabular"
  >("full");

  // Tự cuộn xuống phần kết quả mỗi khi có kết quả mới (mỗi lần chạy tạo object mới).
  const resultRef = useRef<HTMLDivElement>(null);
  useEffect(() => {
    if (!multimodalResponse || !resultRef.current) return;
    const reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    resultRef.current.scrollIntoView({
      behavior: reduceMotion ? "auto" : "smooth",
      block: "start",
    });
  }, [multimodalResponse]);

  const handleNumericalChange = (key: keyof TabularFeatures, value: string) => {
    const num = parseFloat(value);
    setTabular((prev) => ({
      ...prev,
      [key]: isNaN(num) ? 0 : num,
    }));
  };

  const isOutOfNormalRange = (meta: FieldMeta): boolean => {
    const val = tabular[meta.key] as number;
    return val < meta.normalMin || val > meta.normalMax;
  };

  const handleLoadCase1 = () => {
    setPatientId("PT-0044");
    setTabular({
      age: 18,
      systolic_bp: 106.2,
      diastolic_bp: 78.0,
      heart_rate: 70.6,
      respiratory_rate: 12.8,
      spo2: 97.3,
      temperature: 37.7,
      wbc_count: 4.78,
      crp: 24.28,
      gender: "F",
      smoking_status: "NEVER",
      history_hypertension: 1,
      history_diabetes: 0,
    });
    setClinicalNotes(CASE_1_NOTE);
    setError(null);
  };

  const handleLoadCase2 = () => {
    setPatientId("PT-0254");
    setTabular({
      age: 65,
      systolic_bp: 115.9,
      diastolic_bp: 80.1,
      heart_rate: 64.3,
      respiratory_rate: 11.5,
      spo2: 95.6,
      temperature: 37.8,
      wbc_count: 4.30,
      crp: 7.14,
      gender: "F",
      smoking_status: "NEVER",
      history_hypertension: 0,
      history_diabetes: 0,
    });
    setClinicalNotes(CASE_2_NOTE);
    setError(null);
  };

  const handleReset = () => {
    setTabular(INITIAL_TABULAR);
    setClinicalNotes("");
    setPredictionResponse(null);
    setBaselineError(null);
    setMultimodalResponse(null);
    setError(null);
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    setError(null);

    // Validate systolic > diastolic
    if (tabular.systolic_bp <= tabular.diastolic_bp) {
      setError("Huyết áp tâm thu phải lớn hơn huyết áp tâm trương!");
      setLoading(false);
      return;
    }

    try {
      // Che phương thức được làm ở backend để khớp với luồng "che" của cùng mô hình.
      const missingModality =
        modalityMode === "drop_text"
          ? "text"
          : modalityMode === "drop_tabular"
            ? "tabular"
            : undefined;
      const payload: PatientInferenceRequest = {
        patient_id: patientId,
        tabular_features: tabular,
        clinical_notes: missingModality === "text" ? "" : clinicalNotes,
        missing_modality: missingModality,
      };
      setSubmittedNotes(payload.clinical_notes ?? "");

      const [baselineRes, multiRes] = await Promise.allSettled([
        missingModality
          ? Promise.reject(new Error("Chỉ so sánh baseline khi chọn Đầy đủ 2 nguồn."))
          : predictBaselines(payload),
        predictMultimodal(payload),
      ]);

      if (baselineRes.status === "fulfilled") {
        setPredictionResponse(baselineRes.value);
        setBaselineError(null);
      } else {
        // Never keep a previous patient's baseline results when this call fails.
        setPredictionResponse(null);
        setBaselineError(
          baselineRes.reason instanceof Error ? baselineRes.reason.message : String(baselineRes.reason)
        );
      }
      if (multiRes.status === "fulfilled") {
        setMultimodalResponse(multiRes.value);
      } else {
        setMultimodalResponse(null);
        setError(multiRes.reason instanceof Error ? multiRes.reason.message : "Không thể chạy mô hình đa phương thức.");
      }
    } catch (err: unknown) {
      if (err instanceof Error) {
        setError(err.message);
      } else {
        setError("Không thể kết nối với Backend API");
      }
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="w-full space-y-4">
      {error && (
        <div className="p-4 rounded-xl bg-rose-500/10 border border-rose-500/20 text-rose-600 dark:text-rose-400 text-xs flex items-center gap-2">
          <AlertTriangle className="w-4 h-4 flex-shrink-0" />
          <span>{error}</span>
        </div>
      )}

      {/* Main Form: bảng số ở trên, ghi chú ở dưới */}
      <form noValidate onSubmit={handleSubmit} className="space-y-4">
        <div className="space-y-4">
          {/* TRÊN: Dữ Liệu Bảng Số (Tabular Features) */}
          <div id="tabular-data-card" className="p-4 rounded-2xl bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 shadow-sm space-y-3">
            <div className="flex flex-wrap items-center justify-between gap-2 border-b border-slate-100 dark:border-slate-800 pb-2">
              <div className="flex items-center gap-2 text-slate-900 dark:text-white font-semibold text-sm">
                <FileSpreadsheet className="w-4 h-4 text-sky-500" />
                <span>Dữ Liệu Bảng Số (9 Chỉ Số & 4 Phân Loại)</span>
              </div>
              {/* Demo controls: nạp ca mẫu, Reset ở ngoài cùng bên phải */}
              <div id="demo-controls" className="flex flex-wrap items-center justify-end gap-2">
                <span className="text-[11px] text-slate-400 font-mono mr-1">
                  ID: {patientId}
                </span>
                <button
                  type="button"
                  id="btn-load-case-1"
                  onClick={handleLoadCase1}
                  className="flex items-center gap-1.5 px-2.5 py-1 rounded-lg border border-amber-200 dark:border-amber-800 bg-amber-50 hover:bg-amber-100 dark:bg-amber-950/40 dark:hover:bg-amber-900/40 text-amber-700 dark:text-amber-300 text-xs font-semibold transition-all shadow-sm"
                >
                  <Sparkles className="w-3.5 h-3.5 text-amber-500" />
                  Nạp Ca 1 (PT-0044)
                </button>
                <button
                  type="button"
                  id="btn-load-case-2"
                  onClick={handleLoadCase2}
                  className="flex items-center gap-1.5 px-2.5 py-1 rounded-lg border border-indigo-200 dark:border-indigo-800 bg-indigo-50 hover:bg-indigo-100 dark:bg-indigo-950/40 dark:hover:bg-indigo-900/40 text-indigo-700 dark:text-indigo-300 text-xs font-semibold transition-all shadow-sm"
                >
                  <Sparkles className="w-3.5 h-3.5 text-indigo-500" />
                  Nạp Ca 2 (PT-0254)
                </button>
                <button
                  type="button"
                  id="btn-reset"
                  onClick={handleReset}
                  className="flex items-center gap-1.5 px-2.5 py-1 rounded-lg border border-slate-200 dark:border-slate-700 bg-white hover:bg-slate-100 dark:bg-slate-800 dark:hover:bg-slate-700 text-slate-700 dark:text-slate-300 text-xs font-medium transition-all shadow-sm"
                >
                  <RotateCcw className="w-3.5 h-3.5" />
                  Reset
                </button>
              </div>
            </div>

            {/* 9 Numerical Inputs with Dynamic Normal-Range Borders */}
            <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-5 gap-x-3 gap-y-2">
              {NUMERICAL_FIELDS.map((field) => {
                const outOfRange = isOutOfNormalRange(field);
                const val = tabular[field.key] as number;
                return (
                  <div key={field.key} className="space-y-1">
                    <div className="flex items-center justify-between gap-1 text-[11px]">
                      <label
                        title={field.label}
                        className="font-medium text-slate-700 dark:text-slate-300 truncate"
                      >
                        {field.short}
                      </label>
                      <span
                        className={`text-[9px] px-1 py-0.5 rounded font-mono whitespace-nowrap transition-colors ${
                          outOfRange
                            ? "bg-rose-500/10 text-rose-600 dark:text-rose-400 font-semibold"
                            : "bg-slate-100 dark:bg-slate-800 text-slate-500 dark:text-slate-400"
                        }`}
                      >
                        {field.normalMin}–{field.normalMax}
                      </span>
                    </div>

                    <div className="relative">
                      <input
                        type="number"
                        min={field.min}
                        max={field.max}
                        step="any"
                        value={val}
                        onChange={(e) =>
                          handleNumericalChange(field.key, e.target.value)
                        }
                        title={outOfRange ? "Ngoài dải bình thường" : undefined}
                        aria-label={field.label}
                        className={`w-full pl-3 pr-14 py-1.5 rounded-lg text-xs font-mono border transition-all outline-none bg-slate-50 dark:bg-slate-950/60 text-slate-900 dark:text-white ${
                          outOfRange
                            ? "border-amber-500 dark:border-rose-500 ring-2 ring-amber-500/20 dark:ring-rose-500/20"
                            : "border-slate-200 dark:border-slate-700 focus:border-sky-500 focus:ring-2 focus:ring-sky-500/20"
                        }`}
                        required
                      />
                      <span className="absolute right-2.5 top-1/2 -translate-y-1/2 text-[10px] text-slate-400 pointer-events-none">
                        {field.unit}
                      </span>
                    </div>
                  </div>
                );
              })}
            </div>

            {/* 4 Categorical Dropdowns */}
            <div className="pt-2 border-t border-slate-100 dark:border-slate-800 space-y-2">
              <h4 className="text-[11px] font-semibold text-slate-500 dark:text-slate-400 uppercase tracking-wider">
                Yếu Tố Dịch Tễ & Tiền Căn
              </h4>

              <div className="grid grid-cols-2 lg:grid-cols-4 gap-3 text-[11px]">
                {/* Gender */}
                <div className="space-y-1">
                  <label className="font-medium text-slate-700 dark:text-slate-300">
                    Giới tính (Gender)
                  </label>
                  <select
                    value={tabular.gender}
                    onChange={(e) =>
                      setTabular((p) => ({
                        ...p,
                        gender: e.target.value as "M" | "F" | "OTHER",
                      }))
                    }
                    className="w-full px-3 py-1.5 rounded-lg text-xs border border-slate-200 dark:border-slate-700 bg-slate-50 dark:bg-slate-950/60 text-slate-900 dark:text-white outline-none focus:border-sky-500"
                  >
                    <option value="M">Nam (Male)</option>
                    <option value="F">Nữ (Female)</option>
                    <option value="OTHER">Khác (Other)</option>
                  </select>
                </div>

                {/* Smoking Status */}
                <div className="space-y-1">
                  <label className="font-medium text-slate-700 dark:text-slate-300">
                    Hút thuốc lá (Smoking)
                  </label>
                  <select
                    value={tabular.smoking_status}
                    onChange={(e) =>
                      setTabular((p) => ({
                        ...p,
                        smoking_status: e.target.value as
                          | "NEVER"
                          | "FORMER"
                          | "CURRENT",
                      }))
                    }
                    className="w-full px-3 py-1.5 rounded-lg text-xs border border-slate-200 dark:border-slate-700 bg-slate-50 dark:bg-slate-950/60 text-slate-900 dark:text-white outline-none focus:border-sky-500"
                  >
                    <option value="NEVER">Chưa từng hút (Never)</option>
                    <option value="FORMER">Đã từng hút / Cai (Former)</option>
                    <option value="CURRENT">Đang hút thuốc (Current)</option>
                  </select>
                </div>

                {/* History of Hypertension */}
                <div className="space-y-1">
                  <label className="font-medium text-slate-700 dark:text-slate-300">
                    Tiền sử tăng huyết áp (HTN)
                  </label>
                  <select
                    value={tabular.history_hypertension}
                    onChange={(e) =>
                      setTabular((p) => ({
                        ...p,
                        history_hypertension: parseInt(e.target.value) as 0 | 1,
                      }))
                    }
                    className="w-full px-3 py-1.5 rounded-lg text-xs border border-slate-200 dark:border-slate-700 bg-slate-50 dark:bg-slate-950/60 text-slate-900 dark:text-white outline-none focus:border-sky-500"
                  >
                    <option value={0}>Không (No)</option>
                    <option value={1}>Có (Yes)</option>
                  </select>
                </div>

                {/* History of Diabetes */}
                <div className="space-y-1">
                  <label className="font-medium text-slate-700 dark:text-slate-300">
                    Tiền sử đái tháo đường (DM)
                  </label>
                  <select
                    value={tabular.history_diabetes}
                    onChange={(e) =>
                      setTabular((p) => ({
                        ...p,
                        history_diabetes: parseInt(e.target.value) as 0 | 1,
                      }))
                    }
                    className="w-full px-3 py-1.5 rounded-lg text-xs border border-slate-200 dark:border-slate-700 bg-slate-50 dark:bg-slate-950/60 text-slate-900 dark:text-white outline-none focus:border-sky-500"
                  >
                    <option value={0}>Không (No)</option>
                    <option value={1}>Có (Yes)</option>
                  </select>
                </div>
              </div>
            </div>
          </div>

          {/* DƯỚI: Ghi Chú Bệnh Án Tự Do (Clinical Notes) */}
          <div id="clinical-notes-card" className="p-4 rounded-2xl bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 shadow-sm flex flex-col justify-between space-y-3">
            <div className="space-y-3 flex-1 flex flex-col">
              <div className="flex items-center justify-between gap-3 border-b border-slate-100 dark:border-slate-800 pb-2">
                <div className="flex items-center gap-2 text-slate-900 dark:text-white font-semibold text-sm">
                  <FileText className="w-4 h-4 text-emerald-500" />
                  <span>Ghi Chú Bệnh Án Tự Do (Clinical Notes)</span>
                </div>
                <div className="flex items-center gap-3 text-[11px] text-slate-400">
                  <span
                    className="hidden sm:flex items-center gap-1 text-sky-700 dark:text-sky-300"
                    title="Bác sĩ có thể dán hoặc gõ nội dung bệnh sử, tiền căn, kết quả khám thực thể. Pipeline De-ID sẽ tự động ẩn danh hóa trước khi đưa vào Text Encoder."
                  >
                    <Info className="w-3.5 h-3.5 flex-shrink-0" />
                    Tự động ẩn danh (De-ID) trước khi mã hóa
                  </span>
                  <span>{clinicalNotes.length} ký tự</span>
                </div>
              </div>

              <div className="flex-1 flex flex-col min-h-[140px]">
                <textarea
                  value={clinicalNotes}
                  onChange={(e) => setClinicalNotes(e.target.value)}
                  placeholder="Gõ hoặc dán bệnh sử, lý do vào viện, diễn biến lâm sàng tại đây..."
                  className="w-full flex-1 px-4 py-3 rounded-xl text-sm leading-relaxed border border-slate-200 dark:border-slate-700 bg-slate-50 dark:bg-slate-950/60 text-slate-900 dark:text-white outline-none focus:border-emerald-500 focus:ring-2 focus:ring-emerald-500/20 resize-y font-sans"
                />
              </div>
            </div>

            {/* Missing-Modality RQ4 Toggle + Action Button */}
            <div className="flex flex-col lg:flex-row lg:items-stretch gap-3">
              <div
                className="flex-1 flex flex-col sm:flex-row sm:items-center gap-2 px-3 py-2 rounded-xl bg-slate-50 dark:bg-slate-950/60 border border-slate-200 dark:border-slate-800"
                title="Kiểm thử khuyết phương thức (RQ4 Missing-Modality)"
              >
                <span className="text-xs font-semibold text-slate-700 dark:text-slate-300 whitespace-nowrap">
                  Khuyết phương thức (RQ4):
                </span>
                <div className="flex-1 grid grid-cols-3 gap-2 text-[11px]">
                  {[
                    { id: "full", label: "Đầy đủ 2 nguồn" },
                    { id: "drop_text", label: "Bỏ Văn bản" },
                    { id: "drop_tabular", label: "Bỏ Bảng số" },
                  ].map((opt) => (
                    <button
                      key={opt.id}
                      type="button"
                      onClick={() =>
                        setModalityMode(
                          opt.id as "full" | "drop_text" | "drop_tabular"
                        )
                      }
                      className={`py-1.5 px-2 rounded-lg font-medium border transition-colors ${
                        modalityMode === opt.id
                          ? "bg-indigo-600 text-white border-indigo-600"
                          : "bg-white dark:bg-slate-900 text-slate-600 dark:text-slate-400 border-slate-200 dark:border-slate-700 hover:bg-slate-100"
                      }`}
                    >
                      {opt.label}
                    </button>
                  ))}
                </div>
              </div>

              <button
                type="submit"
                id="btn-run-inference"
                disabled={loading}
                className="w-full lg:w-auto lg:min-w-[320px] py-2.5 px-4 rounded-xl bg-gradient-to-r from-sky-600 via-indigo-600 to-emerald-600 hover:from-sky-500 hover:to-emerald-500 text-white font-semibold text-sm shadow-lg shadow-sky-600/20 flex items-center justify-center gap-2 transition-all disabled:opacity-50"
              >
                {loading ? (
                  <>
                    <Activity className="w-4 h-4 animate-spin" />
                    <span>Đang chạy mô hình đa phương thức...</span>
                  </>
                ) : (
                  <>
                    <Play className="w-4 h-4 fill-white" />
                    <span>Chạy mô hình đa phương thức và đối chứng</span>
                  </>
                )}
              </button>
            </div>
          </div>
        </div>
      </form>

      {/* Hiển Thị Kết Quả DiagnosticCard (Multimodal Core) */}
      {/* scroll-mt chừa chỗ cho header sticky */}
      <div ref={resultRef} id="diagnostic-result" className="scroll-mt-24 empty:hidden">
        {multimodalResponse && (
          <DiagnosticCard result={multimodalResponse} onReset={handleReset} clinicalNotes={submittedNotes} />
        )}
      </div>

      {/* Baseline comparison lives in a dialog to keep the clinical view focused */}
      {multimodalResponse && (
        <div className="flex justify-end">
          <button
            type="button"
            onClick={() => setShowBaselines(true)}
            className="inline-flex items-center gap-1.5 px-3.5 py-2 rounded-xl border border-slate-200 dark:border-slate-700 bg-white hover:bg-slate-100 dark:bg-slate-900 dark:hover:bg-slate-800 text-slate-700 dark:text-slate-300 text-xs font-semibold shadow-sm transition-all"
          >
            <Database className="w-3.5 h-3.5 text-sky-500" />
            Đối chứng 3 baseline
          </button>
        </div>
      )}
      <PatientBaselinesDialog
        isOpen={showBaselines}
        onClose={closeBaselines}
        response={predictionResponse}
        error={baselineError}
      />
    </div>
  );
}
