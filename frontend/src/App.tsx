import { useEffect, useState } from "react";
import {
  AiptApiClient,
  ExperimentItem,
  FindingItem,
  ObservationItem,
  RunMetricsSummary,
} from "./api/client";

type PageKey =
  | "overview"
  | "lab"
  | "dataset"
  | "models"
  | "manual"
  | "experiments"
  | "findings"
  | "review"
  | "rq1"
  | "rq2"
  | "rq3"
  | "stats"
  | "export";

const NAV_ITEMS: { key: PageKey; label: string }[] = [
  { key: "overview", label: "Overview" },
  { key: "lab", label: "Lab Inventory" },
  { key: "dataset", label: "Dataset Explorer" },
  { key: "models", label: "Model Registry" },
  { key: "manual", label: "Manual Baseline" },
  { key: "experiments", label: "Experiment Builder" },
  { key: "findings", label: "Findings" },
  { key: "review", label: "Human Review" },
  { key: "rq1", label: "RQ1 Comparison" },
  { key: "rq2", label: "RQ2 Additional Findings" },
  { key: "rq3", label: "RQ3 Limitations" },
  { key: "stats", label: "Statistical Analysis" },
  { key: "export", label: "Export & Audit" },
];

export default function App() {
  const [page, setPage] = useState<PageKey>("overview");
  const [token, setToken] = useState<string>("local-reviewer-token-change-me");
  const [observations, setObservations] = useState<ObservationItem[]>([]);
  const [experiments, setExperiments] = useState<ExperimentItem[]>([]);
  const [selectedRunId, setSelectedRunId] = useState<string>("");
  const [findings, setFindings] = useState<FindingItem[]>([]);
  const [metricsRuns, setMetricsRuns] = useState<
    { run_id: string; method: string; summary: RunMetricsSummary }[]
  >([]);
  const [apiStatus, setApiStatus] = useState<string>("checking...");
  const [errorMsg, setErrorMsg] = useState<string | null>(null);

  const client = new AiptApiClient(token);

  useEffect(() => {
    setErrorMsg(null);
    client
      .health()
      .then((h) => setApiStatus(`${h.status} (${h.service})`))
      .catch(() => setApiStatus("offline (start uvicorn backend.main:app --host 127.0.0.1)"));

    client
      .listObservations()
      .then((d) => setObservations(d.items))
      .catch((e) => setErrorMsg(String(e)));

    client
      .listExperiments()
      .then((d) => {
        setExperiments(d.items);
        if (d.items.length > 0) {
          client
            .getExperimentMetrics(d.items[0].experiment_id)
            .then((m) => setMetricsRuns(m.runs))
            .catch(() => setMetricsRuns([]));
        }
      })
      .catch(() => {});
  }, [token]);

  const loadFindings = (runId: string) => {
    setSelectedRunId(runId);
    if (!runId) return;
    client
      .getRunFindings(runId)
      .then((d) => setFindings(d.items))
      .catch((e) => setErrorMsg(String(e)));
  };

  const hasSynthetic = observations.some((o) => o.is_synthetic);

  return (
    <div className="layout">
      <aside className="sidebar" aria-label="Primary navigation">
        <div className="brand">AIPT-RF Research</div>
        <label htmlFor="role-token" style={{ fontSize: "0.75rem", color: "var(--muted)" }}>
          Role Bearer Token
        </label>
        <input
          id="role-token"
          type="password"
          value={token}
          onChange={(e) => setToken(e.target.value)}
          aria-label="Role Bearer Token"
          style={{ marginBottom: "0.75rem" }}
        />
        {NAV_ITEMS.map((item) => (
          <button
            key={item.key}
            type="button"
            className={`nav-btn ${page === item.key ? "active" : ""}`}
            onClick={() => setPage(item.key)}
          >
            {item.label}
          </button>
        ))}
      </aside>

      <main className="main">
        {hasSynthetic && (
          <div className="card" role="status" style={{ borderColor: "var(--warn)" }}>
            <span className="badge badge-synthetic">SYNTHETIC FIXTURE DATA PRESENT</span>{" "}
            <span>Synthetic smoke-test fixtures are loaded; do not report as real experimental evidence.</span>
          </div>
        )}

        {errorMsg && (
          <div className="card" role="alert" style={{ borderColor: "var(--danger)" }}>
            <strong>API Notice:</strong> {errorMsg}
          </div>
        )}

        {page === "overview" && (
          <section aria-labelledby="overview-heading">
            <h1 id="overview-heading">Overview</h1>
            <div className="card">
              <p>
                <strong>Backend API:</strong> {apiStatus}
              </p>
              <p>
                <strong>Imported Observations:</strong> {observations.length}
              </p>
              <p>
                <strong>Registered Experiments:</strong> {experiments.length}
              </p>
              <p>
                <strong>Evaluated Runs:</strong> {metricsRuns.length}
              </p>
            </div>
            {metricsRuns.length === 0 && (
              <div className="empty-state">
                No completed evaluation runs yet. Run experiments via CLI or Experiment Builder to populate metrics.
              </div>
            )}
          </section>
        )}

        {page === "dataset" && (
          <section>
            <h1>Dataset Explorer</h1>
            {observations.length === 0 ? (
              <div className="empty-state">No observations imported yet.</div>
            ) : (
              <div className="card">
                <table>
                  <thead>
                    <tr>
                      <th>ID</th>
                      <th>Type</th>
                      <th>Source</th>
                      <th>Origin</th>
                      <th>SHA-256</th>
                    </tr>
                  </thead>
                  <tbody>
                    {observations.map((o) => (
                      <tr key={o.observation_id}>
                        <td>{o.observation_id.slice(0, 8)}…</td>
                        <td>{o.type}</td>
                        <td>{o.source}</td>
                        <td>
                          {o.is_synthetic ? (
                            <span className="badge badge-synthetic">Synthetic</span>
                          ) : (
                            <span className="badge">Lab</span>
                          )}
                        </td>
                        <td>{o.sha256.slice(0, 12)}…</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}
          </section>
        )}

        {(page === "findings" || page === "review") && (
          <section>
            <h1>{page === "review" ? "Blinded Human Review" : "Findings"}</h1>
            <div className="card">
              <label htmlFor="run-id-input">Run ID: </label>
              <input
                id="run-id-input"
                value={selectedRunId}
                onChange={(e) => setSelectedRunId(e.target.value)}
                placeholder="Paste run UUID"
              />{" "}
              <button type="button" className="primary" onClick={() => loadFindings(selectedRunId)}>
                Load Findings
              </button>
            </div>
            {findings.length === 0 ? (
              <div className="empty-state">No findings loaded for the selected run.</div>
            ) : (
              <div className="card">
                <table>
                  <thead>
                    <tr>
                      <th>Canonical Key</th>
                      <th>CWE</th>
                      <th>Severity</th>
                      <th>Confidence</th>
                      <th>Status</th>
                      <th>Rationale</th>
                    </tr>
                  </thead>
                  <tbody>
                    {findings.map((f) => (
                      <tr key={f.finding_id}>
                        <td>{f.canonical_key}</td>
                        <td>{f.cwe}</td>
                        <td>{f.severity}</td>
                        <td>{f.confidence === null ? "null" : f.confidence.toFixed(3)}</td>
                        <td>{f.abstained ? "Abstained" : "Candidate"}</td>
                        <td>{f.rationale}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}
          </section>
        )}

        {(page === "rq1" || page === "rq2" || page === "rq3" || page === "stats" || page === "export") && (
          <section>
            <h1>{NAV_ITEMS.find((n) => n.key === page)?.label}</h1>
            {metricsRuns.length === 0 ? (
              <div className="empty-state">
                No evaluated runs available. Metrics and confidence intervals appear only after real runs complete.
              </div>
            ) : (
              <div className="card">
                <table>
                  <thead>
                    <tr>
                      <th>Method</th>
                      <th>TP</th>
                      <th>FP</th>
                      <th>FN</th>
                      <th>Unknown</th>
                      <th>Precision (den)</th>
                      <th>Recall (den)</th>
                      <th>F1</th>
                      <th>Abstention Rate</th>
                    </tr>
                  </thead>
                  <tbody>
                    {metricsRuns.map((r) => (
                      <tr key={r.run_id}>
                        <td>{r.method}</td>
                        <td>{r.summary.tp}</td>
                        <td>{r.summary.fp}</td>
                        <td>{r.summary.fn}</td>
                        <td>{r.summary.unknown_matched}</td>
                        <td>
                          {r.summary.precision === null ? "null" : r.summary.precision.toFixed(3)} (n=
                          {r.summary.tp + r.summary.fp})
                        </td>
                        <td>
                          {r.summary.recall === null ? "null" : r.summary.recall.toFixed(3)} (n=
                          {r.summary.tp + r.summary.fn})
                        </td>
                        <td>{r.summary.f1 === null ? "null" : r.summary.f1.toFixed(3)}</td>
                        <td>
                          {r.summary.abstention_rate === null
                            ? "null"
                            : r.summary.abstention_rate.toFixed(3)}
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}
          </section>
        )}

        {(page === "lab" || page === "models" || page === "manual" || page === "experiments") && (
          <section>
            <h1>{NAV_ITEMS.find((n) => n.key === page)?.label}</h1>
            <div className="empty-state">
              Connected to local AIPT-RF API. Use the CLI (`aipt import`, `aipt split`, `aipt train`, `aipt predict`,
              `aipt evaluate`) or API endpoints to register lab snapshots, model artifacts, manual baselines, and
              experiments.
            </div>
          </section>
        )}
      </main>
    </div>
  );
}
