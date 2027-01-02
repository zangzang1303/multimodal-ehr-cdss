/**
 * API Client for Multimodal EHR CDSS Backend
 * Connects to FastAPI backend at http://localhost:8000
 */

export const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

export interface HealthResponse {
  status: string;
  version: string;
  timestamp: string;
}

export interface TabularFeatures {
  age: number;
  systolic_bp: number;
  diastolic_bp: number;
  heart_rate: number;
  respiratory_rate: number;
  spo2: number;
  temperature: number;
  wbc_count: number;
  crp: number;
  gender: "M" | "F" | "OTHER";
  smoking_status: "NEVER" | "FORMER" | "CURRENT";
  history_hypertension: 0 | 1;
  history_diabetes: 0 | 1;
}

export interface ClinicalNoteInput {
  patient_id: string;
  encounter_timestamp: string;
  raw_text: string;
}

export interface PredictionProbabilities {
  ASTHMA: number;
  COPD: number;
  CONGESTIVE_HEART_FAILURE: number;
  COMMUNITY_ACQUIRED_PNEUMONIA: number;
}

export interface BaselinePredictionResult {
  baseline_name: string;
  disease_name: keyof PredictionProbabilities;
  probability: number;
  probabilities?: PredictionProbabilities | null;
  model_version?: string | null;
}

/**
 * Perform a GET request to verify backend health
 */
export async function getHealth(): Promise<HealthResponse> {
  const response = await fetch(`${API_BASE_URL}/health`, {
    method: "GET",
    headers: {
      Accept: "application/json",
    },
    cache: "no-store",
  });

  if (!response.ok) {
    throw new Error(`Health check failed with status: ${response.status}`);
  }

  return response.json();
}

export interface ModelCardMetadata {
  checkpoint_name: string;
  checkpoint_sha256_short: string;
  trained_at: string;
  temperature: number;
  data_manifest_sha: string;
  data_manifest_is_mock?: boolean;
  data_manifest_version?: string;
}

export interface InferenceStatusResponse {
  status: string;
  supported_baselines: string[];
  reasoning_mode?: string;
  model_card?: ModelCardMetadata;
}

/**
 * Fetch inference engine status and model card provenance
 */
export async function getInferenceStatus(): Promise<InferenceStatusResponse> {
  const response = await fetch(`${API_BASE_URL}/api/v1/predict/status`, {
    method: "GET",
    headers: {
      Accept: "application/json",
    },
    cache: "no-store",
  });

  if (!response.ok) {
    throw new Error(`Inference status check failed with status: ${response.status}`);
  }

  return response.json();
}

export interface BaselineModelResult {
  predicted_class: string;
  confidence: number;
}

export interface PatientInferenceRequest {
  patient_id?: string;
  tabular_features: TabularFeatures;
  clinical_notes?: string;
  /** RQ4 demo: the server masks this modality and ignores the values sent for it. */
  missing_modality?: "text" | "tabular";
}

export interface BaselineInferenceResponse {
  patient_id: string;
  baseline_results: {
    classical_tabular: BaselineModelResult;
    tabular_deep: BaselineModelResult;
    text_only: BaselineModelResult;
    [key: string]: BaselineModelResult;
  };
}

/**
 * Call backend to predict across 3 baseline models
 */
export async function predictBaselines(
  payload: PatientInferenceRequest
): Promise<BaselineInferenceResponse> {
  const response = await fetch(`${API_BASE_URL}/api/v1/predict/baseline`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify(payload),
  });

  if (!response.ok) {
    const errorText = await response.text();
    throw new Error(`Inference failed (${response.status}): ${errorText}`);
  }

  return response.json();
}


export interface BaselineBenchmarkMetrics {
  model_type: string;
  data_modality: string;
  macro_auroc: number;
  macro_auprc: number;
  macro_f1: number;
  accuracy: number;
  brier_score: number;
  ece: number;
}

export interface BenchmarkResultsResponse {
  benchmark_metadata: {
    evaluation_date: string;
    test_samples: number;
    num_classes: number;
    classes: string[];
  };
  results: {
    baseline_1_classical_tabular: BaselineBenchmarkMetrics;
    baseline_2_tabular_deep: BaselineBenchmarkMetrics;
    baseline_3_text_only: BaselineBenchmarkMetrics;
    [key: string]: BaselineBenchmarkMetrics;
  };
  summary_findings: {
    highest_auroc_model: string;
    highest_macro_auroc?: number;
    calibration_finding?: string;
    clinical_blindspot: string;
    external_validity_warning?: string;
  };
}

/** Throws when the backend is unavailable: stale numbers must never be shown as results. */
export async function getBaselineBenchmarks(): Promise<BenchmarkResultsResponse> {
  const response = await fetch(`${API_BASE_URL}/api/v1/benchmarks/baselines`, {
    method: "GET",
    headers: { Accept: "application/json" },
    cache: "no-store",
  });
  if (!response.ok) throw new Error(`Baseline benchmark unavailable (${response.status})`);
  return response.json();
}

export interface TopKPrediction {
  disease: string;
  disease_name: string;
  probability: number;
  percentage: number;
  risk_level: "low" | "moderate" | "high";
}

export interface ModalityStreamResult {
  stream_name: string;
  predicted_disease: string;
  confidence: number;
}

export interface MultimodalMockResponse {
  patient_id: string;
  prediction_source: "mock" | "checkpoint";
  model_version?: string | null;
  predicted_disease: string;
  predicted_disease_name: string;
  confidence: number;
  calibrated: boolean;
  temperature: number | null;
  ece_score: number | null;
  top_k_predictions: TopKPrediction[];
  modality_streams: {
    tabular_stream?: ModalityStreamResult;
    text_stream?: ModalityStreamResult;
    multimodal_fusion?: ModalityStreamResult;
    [key: string]: ModalityStreamResult | undefined;
  };
  fusion_gate_weights?: {
    g_tabular: number;
    g_text: number;
    [key: string]: number;
  };
  timestamp: string;
}

/**
 * Call backend mock endpoint ONLY when NEXT_PUBLIC_DEMO_MOCK=1 is explicitly enabled.
 */
export async function predictMultimodalMock(
  payload: PatientInferenceRequest
): Promise<MultimodalMockResponse> {
  if (process.env.NEXT_PUBLIC_DEMO_MOCK !== "1") {
    throw new Error("Mock endpoint is disabled unless NEXT_PUBLIC_DEMO_MOCK=1.");
  }
  const response = await fetch(`${API_BASE_URL}/api/v1/predict/mock`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify(payload),
  });

  if (!response.ok) {
    const errorText = await response.text();
    throw new Error(`Multimodal mock prediction failed (${response.status}): ${errorText}`);
  }

  return response.json();
}

export async function predictMultimodal(
  payload: PatientInferenceRequest
): Promise<MultimodalMockResponse> {
  const response = await fetch(`${API_BASE_URL}/api/v1/predict/multimodal`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  if (!response.ok) {
    const detail = await response.text();
    throw new Error(`Multimodal inference unavailable (${response.status}): ${detail}`);
  }
  return response.json();
}

export interface AblationModelMetrics {
  id: string;
  name: string;
  modality: string;
  macro_auroc: number;
  macro_auprc: number;
  macro_f1: number;
  accuracy: number;
  brier_score: number;
  ece: number;
  net_gain_auroc?: number;
  description: string;
}

export interface AblationStudyResponse {
  experiment_metadata: {
    evaluation_date: string;
    test_samples: number;
    num_classes: number;
    split_strategy: string;
    classes: string[];
  };
  models: {
    tabular_only: AblationModelMetrics;
    text_only: AblationModelMetrics;
    concat_fusion: AblationModelMetrics;
    cross_attention_fusion: AblationModelMetrics;
    [key: string]: AblationModelMetrics;
  };
  key_findings: {
    auroc_gain_over_tabular: number;
    ece_reduction: string;
    best_configuration: string;
    conclusion: string;
  };
}

/** Throws when the backend is unavailable: stale numbers must never be shown as results. */
export async function getAblationBenchmarks(): Promise<AblationStudyResponse> {
  const response = await fetch(`${API_BASE_URL}/api/v1/benchmarks/ablation`, {
    method: "GET",
    headers: { Accept: "application/json" },
    cache: "no-store",
  });
  if (!response.ok) throw new Error(`Ablation results unavailable (${response.status})`);
  return response.json();
}

export interface EvidenceSpan {
  start_char: number;
  end_char: number;
  text: string;
  /** supporting: suggests the primary diagnosis; counter: suggests the differential one */
  category: "supporting" | "counter" | "neutral" | "red_flag" | string;
  label: string;
  reason?: string;
  confidence?: number;
  is_exact?: boolean;
}

export interface GuidelineReference {
  chunk_id: string;
  source_id?: string;
  version?: string;
  section_locator?: string;
  source_verified?: boolean;
  guideline_source: string;
  disease_entity: string;
  section_title: string;
  clinical_category: string;
  evidence_level: string;
  text_content: string;
  relevance_score?: number;
}

export interface AgentExplainRequest {
  patient_id?: string;
  clinical_notes: string;
  target_diagnosis?: string;
  differential_diagnosis?: string;
  calibrated_probabilities?: Record<string, number>;
}

/** One executed node of the agent graph (what ran and what it found, not LLM reasoning) */
export interface AgentStep {
  node: "triage" | "retrieve" | "reason" | "ground" | "safety";
  detail: string;
  duration_ms: number;
}

export interface AgentExplainResponse {
  status?: string;
  /** Mode that produced this answer: deterministic_template | llm */
  reasoning_mode?: string;
  llm_model?: string | null;
  agent_trace?: AgentStep[];
  /** hybrid_rrf | bm25_only | bm25_fallback_on_error */
  retrieval_mode?: string | null;
  /** Dense encoder behind Qdrant vectors, e.g. all-mpnet-base-v2 or hashed_fallback */
  embedding_mode?: string | null;
  patient_id: string;
  display_note: string;
  primary_diagnosis: string;
  primary_diagnosis_name: string;
  differential_diagnosis?: string;
  differential_diagnosis_name?: string;
  differential_reasoning: string;
  grounded_spans: EvidenceSpan[];
  guideline_references: GuidelineReference[];
  red_flags: string[];
  recommended_investigations: string[];
  hallucination_filtered_count: number;
  has_insufficient_evidence?: boolean;
  warning?: string | null;
  execution_time_ms: number;
}

/**
 * Call backend to trigger Agentic RAG clinical differential explanation and evidence grounding
 */
export async function explainClinicalCase(
  payload: AgentExplainRequest
): Promise<AgentExplainResponse> {
  const response = await fetch(`${API_BASE_URL}/api/v1/agent/explain`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify(payload),
  });

  if (!response.ok) {
    const errorText = await response.text();
    throw new Error(`Agent explain failed (${response.status}): ${errorText}`);
  }

  return response.json();
}


export interface DCAPoint {
  threshold: number;
  net_benefit_mcdss: number;
  net_benefit_tabular: number;
  net_benefit_text: number;
  net_benefit_treat_all: number;
  net_benefit_treat_none: number;
  net_tp_gained_per_100?: number;
  net_interventions_avoided_per_100?: number;
}

export interface EvaluationBenchmarkResponse {
  evaluation_metadata: {
    evaluation_cohort: string;
    test_samples: number;
    classes: string[];
    prevalence_per_class: Record<string, number>;
    validation_standard: string;
    dca_status?: string;
    dca_prediction_source?: string;
  };
  model_benchmarks: Record<
    string,
    {
      name: string;
      modality: string;
      macro_auroc: number;
      macro_auprc: number;
      macro_f1: number;
      accuracy: number;
      brier_score: number;
      ece: number;
      net_gain_auroc_over_tabular?: number;
    }
  >;
  decision_curve_analysis: {
    threshold_points: DCAPoint[];
    analysis_threshold_range: [number, number];
    dca_conclusion: string;
  };
  probast_compliance_summary: {
    participants_risk: string;
    predictors_risk: string;
    outcome_risk: string;
    analysis_risk: string;
    overall_bias_risk: string;
  };
}

export async function getClinicalEvaluationBenchmark(): Promise<EvaluationBenchmarkResponse> {
  const response = await fetch(`${API_BASE_URL}/api/v1/evaluation/benchmark`, {
    method: "GET",
    headers: {
      Accept: "application/json",
    },
    cache: "no-store",
  });

  if (!response.ok) {
    throw new Error(`Failed to fetch evaluation benchmark: ${response.status}`);
  }

  return response.json();
}

export interface ResultsRegistryResponse {
  _mock_notice?: string;
  metadata?: {
    registry_version?: string;
    git_commit?: string;
    data_manifest_sha?: string;
    seeds?: number[];
    is_mock_for_member1_member2?: boolean;
  };
  rq1_multiseed_comparison?: {
    is_mock?: boolean;
    note?: string;
    models?: Array<{
      model: string;
      label?: string;
      auroc_mean: number;
      auroc_sd: number;
      auroc_ci95: [number, number];
      f1_mean: number;
      ece_mean: number;
      delta_auroc_vs_best_unimodal: number;
      holm_adjusted_p: number | null;
    }>;
  };
  rq2_text_signal_decomposition?: {
    is_mock?: boolean;
    note?: string;
    variants?: Array<{
      variant: string;
      label: string;
      tfidf_lr: number;
      clinical_bert: number;
      cross_attention: number;
    }>;
  };
  rq4_calibration?: {
    temperature: number;
    methods: Record<string, { ece_10_equal_width: number }>;
  };
  rq4_missing_modality?: {
    is_mock?: boolean;
    note?: string;
    scenarios?: Array<{
      scenario: string;
      label: string;
      cross_attention_auroc: number;
      tabular_only_auroc: number;
      text_only_auroc: number;
    }>;
  };
  rag?: {
    is_mock?: boolean;
    qdrant_target?: string;
    qdrant_points_count?: number;
    qdrant_vector_dim_verified?: number;
    qdrant_corpus_sync_verified?: boolean;
    qdrant_chunk_id_match_count?: number;
    qdrant_content_sha256_match_count?: number;
    qdrant_metadata_match_count?: number;
    qdrant_checked_metadata_fields?: string[];
    qdrant_vector_semantics_verified?: boolean;
    qdrant_sync_scope_note?: string;
    corpus_size_chunks?: number;
    dense_encoder?: string;
    dense_encoder_is_semantic_model?: boolean;
    retrieval_scope_note?: string;
    query_count?: number;
    cohens_kappa?: number;
    modes?: Record<
      string,
      {
        recall_at_1: number;
        recall_at_3: number;
        recall_at_5: number;
        mrr: number;
        ndcg_at_5: number;
      }
    >;
    grounding_audit_50_cases?: {
      audit_status?: string;
      audit_method?: string;
      audit_scope_limitation?: string;
      notes_source_path?: string;
      notes_source_is_canonical_strict_302?: boolean;
      dataset_total_rows?: number;
      notes_from_dataset_count?: number;
      notes_from_fallback_template_count?: number;
      cases_tested?: number;
      total_claims?: number;
      total_genuine_claims?: number;
      grounded_claims?: number;
      injected_out_of_note_probes?: number;
      rejected_out_of_note_probes?: number;
      out_of_note_probe_rejection_rate?: number;
      span_substring_match_rate?: number;
      manual_semantic_precision_20_spans?: number | null;
      manual_semantic_audit_status?: string;
      manual_audit_sample_file?: string;
      exported_samples_for_review?: number;
    };
  };
  latency?: {
    is_mock?: boolean;
    measurement_mode?: string;
    target_url?: string;
    device_info?: string;
    num_warm_requests?: number;
    endpoints?: Record<
      string,
      {
        status_codes_observed?: number[];
        cold_status_code?: number;
        cold_ms: number;
        mean_ms: number;
        p50_ms: number;
        p95_ms: number;
        p99_ms: number;
        note?: string;
      }
    >;
  };
}

export async function getResultsRegistry(): Promise<ResultsRegistryResponse> {
  const response = await fetch(`${API_BASE_URL}/api/v1/evaluation/registry`, {
    method: "GET",
    headers: { Accept: "application/json" },
    cache: "no-store",
  });
  if (!response.ok) {
    throw new Error(`Failed to fetch evaluation registry: ${response.status}`);
  }
  return response.json();
}
