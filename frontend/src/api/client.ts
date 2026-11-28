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
  unknown_matched: number;
  abstentions: number;
  total_candidates: number;
  precision: number | null;
  recall: number | null;
  f1: number | null;
  false_discovery_rate: number | null;
  coverage: number | null;
  abstention_rate: number | null;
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
        Authorization: `Bearer ${this.token}`,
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

  listObservations(): Promise<{ items: ObservationItem[] }> {
    return this.request("/observations");
  }

  listExperiments(): Promise<{ items: ExperimentItem[] }> {
    return this.request("/experiments");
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
