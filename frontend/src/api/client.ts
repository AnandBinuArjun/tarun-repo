export interface ObservationItem {
  observation_id: string;
  snapshot_id: string;
  type: string;
  text: string;
  source: string;
  sha256: string;
  is_synthetic: boolean;
  collection_time: string;
}

export interface ExperimentItem {
  experiment_id: string;
  name: string;
  dataset_id: string;
  protocol: Record<string, unknown>;
  created_at: string;
}

export interface ModelItem {
  model_id: string;
  name: string;
  version: string;
  artifact_hash: string;
  config: Record<string, unknown>;
  created_at: string;
}

export interface FindingItem {
  finding_id: string;
  run_id: string;
  canonical_key: string;
  cwe: string;
  cve: string | null;
  severity: string;
  confidence: number | null;
  rationale: string;
  abstained: boolean;
  evidence_ids: string[];
  model_identity: string;
}

export interface RunMetricsSummary {
  tp: number;
  fp: number;
  fn: number;
  pending_review: number;
  disputed: number;
  unassessable_matched: number;
  unknown_matched: number;
  abstentions: number;
  total_candidates: number;
  precision: number | null;
  candidate_precision_lower_bound: number | null;
  recall: number | null;
  f1: number | null;
  false_discovery_rate: number | null;
  coverage: number | null;
  candidate_output_rate: number | null;
  abstention_rate: number | null;
}

export interface DependencyHealth {
  database: string;
  disk_free_gb: number;
  ollama: string;
  forest_artifact_present: boolean;
  neural_artifact_present: boolean;
  rag_index_present: boolean;
}

export interface LabStatus {
  lab_id: string;
  target_url: string;
  reserved_api_port: number;
  compose_loopback_bound: boolean;
  compose_internal_network: boolean;
  kill_switch_active: boolean;
  containment_ok: boolean;
  snapshot: {
    db_path: string;
    exists: boolean;
    sha256: string | null;
    size_bytes: number;
  };
}

const API_BASE = "http://127.0.0.1:8000";

export class AiptApiClient {
  private token: string;

  constructor(token: string) {
    this.token = token;
  }

  private async request<T>(path: string, init?: RequestInit): Promise<T> {
    const resp = await fetch(`${API_BASE}${path}`, {
      ...init,
      headers: {
        "Content-Type": "application/json",
        ...(this.token ? { Authorization: `Bearer ${this.token}` } : {}),
        ...(init?.headers ?? {}),
      },
    });
    if (!resp.ok) {
      throw new Error(`API ${resp.status}: ${await resp.text()}`);
    }
    return (await resp.json()) as T;
  }

  health(): Promise<{ status: string; service: string }> {
    return fetch(`${API_BASE}/health`).then((r) => r.json());
  }

  healthDependencies(): Promise<DependencyHealth> {
    return fetch(`${API_BASE}/health/dependencies`).then((r) => r.json());
  }

  getLabStatus(): Promise<LabStatus> {
    return this.request("/lab/status");
  }

  listObservations(): Promise<{ items: ObservationItem[] }> {
    return this.request("/observations");
  }

  listExperiments(): Promise<{ items: ExperimentItem[] }> {
    return this.request("/experiments");
  }

  createExperiment(name: string, manifestHash: string): Promise<{ experiment_id: string }> {
    return this.request("/experiments", {
      method: "POST",
      body: JSON.stringify({
        name,
        dataset: { manifest_hash: manifestHash, split_manifest: { source: "ui" } },
        protocol: { seed: 42 },
      }),
    });
  }

  listModels(): Promise<{ items: ModelItem[] }> {
    return this.request("/models");
  }

  createRun(payload: {
    experiment_id: string;
    method: string;
    artifact_dir?: string;
    execute_now?: boolean;
  }): Promise<{ run_id: string; status: string; findings_count: number }> {
    return this.request("/runs", { method: "POST", body: JSON.stringify(payload) });
  }

  cancelRun(runId: string): Promise<{ run_id: string; status: string }> {
    return this.request(`/runs/${encodeURIComponent(runId)}/cancel`, { method: "POST" });
  }

  getRunFindings(runId: string): Promise<{ items: FindingItem[] }> {
    return this.request(`/runs/${encodeURIComponent(runId)}/findings`);
  }

  submitReview(
    findingId: string,
    payload: {
      reviewer_pseudonym: string;
      decision: "confirmed" | "rejected" | "unknown";
      rationale: string;
      evidence_ids: string[];
      active_seconds: number;
    }
  ): Promise<{ review_id: string }> {
    return this.request(`/findings/${encodeURIComponent(findingId)}/reviews`, {
      method: "POST",
      body: JSON.stringify(payload),
    });
  }

  getExperimentMetrics(
    experimentId: string
  ): Promise<{ experiment_id: string; runs: { run_id: string; method: string; summary: RunMetricsSummary }[] }> {
    return this.request(`/experiments/${encodeURIComponent(experimentId)}/metrics`);
  }
}
