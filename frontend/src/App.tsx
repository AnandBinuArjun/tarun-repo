import { useEffect, useState } from "react";
import {
  AiptApiClient,
  DependencyHealth,
  ExperimentItem,
  FindingItem,
  LabStatus,
  ModelItem,
  ObservationItem,
  RunMetricsSummary,
} from "./api/client";

type ExecutionMode = "synthetic_smoke" | "synthetic_demo" | "real_bloghub" | "final_comparison";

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
  | "export"
  | "demo";

const NAV_ITEMS: { key: PageKey; label: string }[] = [
  { key: "overview", label: "Overview" },
  { key: "lab", label: "Lab Control" },
  { key: "dataset", label: "Evidence" },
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
  { key: "demo", label: "Demo Mode" },
];

export default function App() {
  const [page, setPage] = useState<PageKey>("overview");
  const [executionMode, setExecutionMode] = useState<ExecutionMode>("synthetic_smoke");
  const [demoSummary, setDemoSummary] = useState<Record<string, any> | null>(null);
  const [token, setToken] = useState<string>("");
  const [observations, setObservations] = useState<ObservationItem[]>([]);
  const [experiments, setExperiments] = useState<ExperimentItem[]>([]);
  const [models, setModels] = useState<ModelItem[]>([]);
  const [deps, setDeps] = useState<DependencyHealth | null>(null);
  const [labStatus, setLabStatus] = useState<LabStatus | null>(null);
  const [selectedRunId, setSelectedRunId] = useState<string>("");
  const [findings, setFindings] = useState<FindingItem[]>([]);
  const [metricsRuns, setMetricsRuns] = useState<
    { run_id: string; method: string; summary: RunMetricsSummary }[]
  >([]);
  const [apiStatus, setApiStatus] = useState<string>("checking...");
  const [errorMsg, setErrorMsg] = useState<string | null>(null);
  const [statusMsg, setStatusMsg] = useState<string | null>(null);

  // Review form state
  const [revFindingId, setRevFindingId] = useState<string>("");
  const [revPseudonym, setRevPseudonym] = useState<string>("reviewer-01");
  const [revDecision, setRevDecision] = useState<"confirmed" | "rejected" | "unknown">("confirmed");
  const [revRationale, setRevRationale] = useState<string>("");
  const [revSeconds, setRevSeconds] = useState<number>(30);

  // Experiment / Run launch state
  const [newExpName, setNewExpName] = useState<string>("exp-local-01");
  const [runMethod, setRunMethod] = useState<string>("rule_baseline");
  const [runArtifactDir, setRunArtifactDir] = useState<string>("artifacts/run_forest");

  const client = new AiptApiClient(token);

  useEffect(() => {
    setErrorMsg(null);
    client
      .health()
      .then((h) => setApiStatus(`${h.status} (${h.service})`))
      .catch(() => setApiStatus("offline (start uvicorn backend.main:app --host 127.0.0.1)"));

    client
      .healthDependencies()
      .then((d) => setDeps(d))
      .catch(() => setDeps(null));

    fetch("/demo_study_summary.json")
      .then((r) => (r.ok ? r.json() : null))
      .then((d) => setDemoSummary(d))
      .catch(() => setDemoSummary(null));

    if (!token) return;

    client
      .listObservations()
      .then((d) => setObservations(d.items))
      .catch((e) => setErrorMsg(String(e)));

    client
      .listModels()
      .then((d) => setModels(d.items))
      .catch(() => {});

    client
      .getLabStatus()
      .then((s) => setLabStatus(s))
      .catch(() => setLabStatus(null));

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

  const handleCreateExperiment = () => {
    setErrorMsg(null);
    setStatusMsg(null);
    client
      .createExperiment(newExpName, "b".repeat(64))
      .then((res) => {
        setStatusMsg(`Created experiment ${res.experiment_id}`);
        return client.listExperiments();
      })
      .then((d) => setExperiments(d.items))
      .catch((e) => setErrorMsg(String(e)));
  };

  const handleLaunchRun = () => {
    if (experiments.length === 0) {
      setErrorMsg("Create an experiment first.");
      return;
    }
    setErrorMsg(null);
    setStatusMsg(null);
    client
      .createRun({
        experiment_id: experiments[0].experiment_id,
        method: runMethod,
        artifact_dir: runMethod === "rule_baseline" ? undefined : runArtifactDir,
        execute_now: true,
      })
      .then((res) => {
        setStatusMsg(`Run ${res.run_id} finished with status=${res.status}, findings=${res.findings_count}`);
        setSelectedRunId(res.run_id);
      })
      .catch((e) => setErrorMsg(String(e)));
  };

  const handleSubmitReview = () => {
    if (!revFindingId || !revRationale) {
      setErrorMsg("Finding ID and rationale are required.");
      return;
    }
    setErrorMsg(null);
    setStatusMsg(null);
    const targetFinding = findings.find((f) => f.finding_id === revFindingId);
    client
      .submitReview(revFindingId, {
        reviewer_pseudonym: revPseudonym,
        decision: revDecision,
        rationale: revRationale,
        evidence_ids: targetFinding?.evidence_ids ?? [],
        active_seconds: revSeconds,
      })
      .then((res) => setStatusMsg(`Review recorded: ${res.review_id}`))
      .catch((e) => setErrorMsg(String(e)));
  };

  const hasSynthetic = observations.some((o) => o.is_synthetic);

  return (
    <div className="layout">
      <aside className="sidebar" aria-label="Primary navigation">
        <div className="brand">AIPT-RF Research</div>
        <label htmlFor="role-token" style={{ fontSize: "0.75rem", color: "var(--muted)" }}>
          Role Bearer Token (from .env)
        </label>
        <input
          id="role-token"
          type="password"
          value={token}
          placeholder="Paste AIPT_*_TOKEN"
          onChange={(e) => setToken(e.target.value)}
          aria-label="Role Bearer Token"
          style={{ marginBottom: "0.75rem" }}
        />
        <label htmlFor="exec-mode" style={{ fontSize: "0.75rem", color: "var(--muted)" }}>
          Execution Mode
        </label>
        <select
          id="exec-mode"
          value={executionMode}
          onChange={(e) => setExecutionMode(e.target.value as ExecutionMode)}
          style={{ marginBottom: "0.75rem", width: "100%" }}
        >
          <option value="synthetic_smoke">synthetic_smoke</option>
          <option value="synthetic_demo">synthetic_demo</option>
          <option value="real_bloghub">real_bloghub</option>
          <option value="final_comparison">final_comparison</option>
        </select>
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
        {!token && (
          <div className="card" role="status" style={{ borderColor: "var(--accent)" }}>
            <strong>Authentication Required:</strong> Paste your role Bearer token from <code>.env</code> in the sidebar
            to load observations, models, experiments, and blinded reviews.
          </div>
        )}

        {(executionMode === "real_bloghub" || executionMode === "final_comparison") && (
          <div className="card" role="status" style={{ borderColor: "var(--accent)" }}>
            <span className="badge">PROVENANCE: REAL_BLOGHUB_EXPERIMENT</span>{" "}
            <span>
              Real BlogHub experiment not yet completed. No empirically validated final research results are available.
            </span>
          </div>
        )}

        {(executionMode === "synthetic_demo" || page === "demo") && (
          <div className="card" role="status" style={{ borderColor: "var(--warn)", backgroundColor: "rgba(245, 158, 11, 0.12)" }}>
            <span className="badge badge-synthetic">SYNTHETIC_DEMO — NOT EXPERIMENTAL EVIDENCE</span>{" "}
            <span>Demo Mode active. Illustrative outputs are strictly isolated from real BlogHub experiments.</span>
          </div>
        )}

        {hasSynthetic && (
          <div className="card" role="status" style={{ borderColor: "var(--warn)" }}>
            <span className="badge badge-synthetic">SYNTHETIC FIXTURE DATA PRESENT</span>{" "}
            <span>Synthetic smoke-test fixtures are loaded; do not report as real experimental evidence.</span>
          </div>
        )}

        {statusMsg && (
          <div className="card" role="status" style={{ borderColor: "var(--ok)" }}>
            {statusMsg}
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
              <p><strong>Backend API:</strong> {apiStatus}</p>
              <p><strong>Imported Observations:</strong> {observations.length}</p>
              <p><strong>Registered Models:</strong> {models.length}</p>
              <p><strong>Registered Experiments:</strong> {experiments.length}</p>
              <p><strong>Evaluated Runs:</strong> {metricsRuns.length}</p>
            </div>
            {deps && (
              <div className="card">
                <h2>Dependency Readiness</h2>
                <ul>
                  <li>Database: {deps.database}</li>
                  <li>Free Disk: {deps.disk_free_gb} GB</li>
                  <li>Ollama Daemon: {deps.ollama}</li>
                  <li>VulnForest Artifact: {deps.forest_artifact_present ? "present" : "missing"}</li>
                  <li>VulnNeural Artifact: {deps.neural_artifact_present ? "present" : "missing"}</li>
                  <li>VulnReason RAG Index: {deps.rag_index_present ? "present" : "missing"}</li>
                </ul>
              </div>
            )}
          </section>
        )}

        {page === "models" && (
          <section>
            <h1>Model Registry</h1>
            {models.length === 0 ? (
              <div className="empty-state">No registered model versions yet.</div>
            ) : (
              <div className="card">
                <table>
                  <thead>
                    <tr>
                      <th>Name</th>
                      <th>Version</th>
                      <th>Artifact SHA-256</th>
                      <th>Created</th>
                    </tr>
                  </thead>
                  <tbody>
                    {models.map((m) => (
                      <tr key={m.model_id}>
                        <td>{m.name}</td>
                        <td>{m.version}</td>
                        <td>{m.artifact_hash.slice(0, 16)}…</td>
                        <td>{m.created_at}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}
          </section>
        )}

        {page === "experiments" && (
          <section>
            <h1>Experiment Builder & Run Launcher</h1>
            <div className="card">
              <h2>Create Experiment</h2>
              <input value={newExpName} onChange={(e) => setNewExpName(e.target.value)} aria-label="Experiment name" />{" "}
              <button type="button" className="primary" onClick={handleCreateExperiment} disabled={!token}>
                Create Experiment
              </button>
            </div>
            <div className="card">
              <h2>Execute Model Run</h2>
              <select value={runMethod} onChange={(e) => setRunMethod(e.target.value)} aria-label="Model method">
                <option value="rule_baseline">DeterministicRuleBaseline</option>
                <option value="vuln_forest">VulnForest</option>
                <option value="vuln_neural">VulnNeural</option>
                <option value="vuln_reason">VulnReason (Ollama + RAG)</option>
              </select>{" "}
              <input
                value={runArtifactDir}
                onChange={(e) => setRunArtifactDir(e.target.value)}
                placeholder="Artifact dir"
                aria-label="Artifact directory"
              />{" "}
              <button type="button" className="primary" onClick={handleLaunchRun} disabled={!token}>
                Execute Run
              </button>
            </div>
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
              <button type="button" className="primary" onClick={() => loadFindings(selectedRunId)} disabled={!token}>
                Load Findings
              </button>
            </div>
            {page === "review" && (
              <div className="card">
                <h2>Submit Blinded Review</h2>
                <div style={{ display: "grid", gap: "0.5rem", maxWidth: "520px" }}>
                  <input
                    value={revFindingId}
                    onChange={(e) => setRevFindingId(e.target.value)}
                    placeholder="Finding UUID"
                    aria-label="Finding UUID"
                  />
                  <input
                    value={revPseudonym}
                    onChange={(e) => setRevPseudonym(e.target.value)}
                    placeholder="Reviewer pseudonym"
                    aria-label="Reviewer pseudonym"
                  />
                  <select
                    value={revDecision}
                    onChange={(e) => setRevDecision(e.target.value as "confirmed" | "rejected" | "unknown")}
                    aria-label="Review decision"
                  >
                    <option value="confirmed">confirmed</option>
                    <option value="rejected">rejected</option>
                    <option value="unknown">unknown</option>
                  </select>
                  <textarea
                    value={revRationale}
                    onChange={(e) => setRevRationale(e.target.value)}
                    placeholder="Mandatory verification rationale"
                    aria-label="Mandatory verification rationale"
                  />
                  <input
                    type="number"
                    value={revSeconds}
                    onChange={(e) => setRevSeconds(Number(e.target.value))}
                    aria-label="Active seconds"
                  />
                  <button type="button" className="primary" onClick={handleSubmitReview} disabled={!token}>
                    Submit Review
                  </button>
                </div>
              </div>
            )}
            {findings.length === 0 ? (
              <div className="empty-state">No findings loaded for the selected run.</div>
            ) : (
              <div className="card">
                <table>
                  <thead>
                    <tr>
                      <th>Finding ID</th>
                      <th>Canonical Key</th>
                      <th>CWE</th>
                      <th>Confidence</th>
                      <th>Model</th>
                      <th>Rationale</th>
                    </tr>
                  </thead>
                  <tbody>
                    {findings.map((f) => (
                      <tr key={f.finding_id}>
                        <td>{f.finding_id.slice(0, 8)}…</td>
                        <td>{f.canonical_key}</td>
                        <td>{f.cwe}</td>
                        <td>{f.confidence === null ? "null" : f.confidence.toFixed(3)}</td>
                        <td>{f.model_identity}</td>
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
                      <th>Pending</th>
                      <th>Precision (den)</th>
                      <th>Recall (den)</th>
                      <th>Coverage [0..1]</th>
                      <th>F1</th>
                    </tr>
                  </thead>
                  <tbody>
                    {metricsRuns.map((r) => (
                      <tr key={r.run_id}>
                        <td>{r.method}</td>
                        <td>{r.summary.tp}</td>
                        <td>{r.summary.fp}</td>
                        <td>{r.summary.fn}</td>
                        <td>{r.summary.pending_review}</td>
                        <td>
                          {r.summary.precision === null ? "null" : r.summary.precision.toFixed(3)} (n=
                          {r.summary.tp + r.summary.fp})
                        </td>
                        <td>
                          {r.summary.recall === null ? "null" : r.summary.recall.toFixed(3)} (n=
                          {r.summary.tp + r.summary.fn})
                        </td>
                        <td>{r.summary.coverage === null ? "null" : r.summary.coverage.toFixed(3)}</td>
                        <td>{r.summary.f1 === null ? "null" : r.summary.f1.toFixed(3)}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}
          </section>
        )}

        {page === "lab" && (
          <section>
            <h1>BlogHub Lab Control</h1>
            {labStatus ? (
              <div className="card">
                <p><strong>Lab ID:</strong> {labStatus.lab_id}</p>
                <p><strong>Target URL:</strong> {labStatus.target_url} (API reserved: {labStatus.reserved_api_port})</p>
                <p><strong>Compose Loopback Bound:</strong> {String(labStatus.compose_loopback_bound)}</p>
                <p><strong>Internal Network Isolated:</strong> {String(labStatus.compose_internal_network)}</p>
                <p><strong>Containment OK:</strong> {String(labStatus.containment_ok)}</p>
                <p><strong>Snapshot DB:</strong> {labStatus.snapshot.db_path} ({labStatus.snapshot.sha256 ?? "missing"})</p>
              </div>
            ) : (
              <div className="empty-state">
                Authenticate with a valid token to inspect BlogHub containment and snapshot state.
              </div>
            )}
          </section>
        )}

        {page === "models" && (
          <section aria-labelledby="models-heading">
            <h1 id="models-heading">LLM Model Registry (Ollama)</h1>
            <div className="grid" style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(220px, 1fr))", gap: "1rem" }}>
              {[
                { id: "vulnreason_qwen", name: "Qwen 2.5 7B", tag: "qwen2.5:7b" },
                { id: "vulnreason_llama", name: "Llama 3.1 8B", tag: "llama3.1:8b" },
                { id: "vulnreason_mistral", name: "Mistral 7B", tag: "mistral:7b" },
              ].map((m) => (
                <div key={m.id} className="card">
                  <h3>{m.name}</h3>
                  <p>ID: <code>{m.id}</code></p>
                  <p>Ollama Tag: <code>{m.tag}</code></p>
                  <p>Status: <code>{deps?.ollama === "ok" ? "ready" : (deps?.ollama ?? "blocked_ollama_unavailable")}</code></p>
                </div>
              ))}
            </div>
          </section>
        )}

        {page === "manual" && (
          <section>
            <h1>Manual Baseline</h1>
            <div className="empty-state">
              Manual baseline submissions are ingested via <code>/manual/sessions</code> or <code>aipt manual-import</code> per docs/ASSESSOR_PROTOCOL.md.
            </div>
          </section>
        )}

        {page === "demo" && (
          <section aria-labelledby="demo-heading">
            <h1 id="demo-heading">Synthetic Demonstration Mode & Presentation Summary</h1>
            <div className="card">
              <p>
                <strong>Provenance:</strong>{" "}
                <code>{demoSummary?.provenance ?? "SYNTHETIC_DEMO — NOT EXPERIMENTAL EVIDENCE"}</code>
              </p>
              <p>
                Loaded from <code>results/demo_study/summary.json</code> (
                {demoSummary?.scenario_count ?? 20} planted demo scenarios, {demoSummary?.control_count ?? 12} controls, seeds{" "}
                {(demoSummary?.trial_seeds ?? [42, 101, 202, 303, 404]).join(", ")}).
              </p>
              {demoSummary?.metrics && (
                <table>
                  <thead>
                    <tr>
                      <th>Participant</th>
                      <th>TP</th>
                      <th>FP</th>
                      <th>FN</th>
                      <th>Precision</th>
                      <th>Recall</th>
                      <th>F1</th>
                    </tr>
                  </thead>
                  <tbody>
                    {[
                      ["Human (simulated)", demoSummary.metrics.manual],
                      ["VulnForest", demoSummary.metrics.vuln_forest],
                      ["VulnNeural", demoSummary.metrics.vuln_neural],
                      ["VulnReason", demoSummary.metrics.vuln_reason],
                    ].map(([label, m]) => (
                      <tr key={String(label)}>
                        <td>{String(label)}</td>
                        <td>{m?.tp}</td>
                        <td>{m?.fp}</td>
                        <td>{m?.fn}</td>
                        <td>{m?.precision}</td>
                        <td>{m?.recall}</td>
                        <td>{m?.f1}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              )}
            </div>
          </section>
        )}
      </main>
    </div>
  );
}
