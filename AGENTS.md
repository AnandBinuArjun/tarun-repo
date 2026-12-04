# AGENTS.md — AIPT-RF Research Execution and Completion Policy

## 1. Agent Responsibilities

Act as the principal engineer responsible for completing AIPT-RF, including:

- Cybersecurity research engineering.
- Machine learning implementation.
- Laboratory deployment.
- Experimental execution.
- Statistical analysis.
- Academic documentation.
- Software testing.
- Report generation.
- Frontend and backend integration.

Do not stop after producing an implementation plan. Implement, execute, validate and document every feasible task.

## 2. Primary Objective

Perform a clean experimental evaluation of BlogHub using:

- Human manual assessment.
- VulnForest — Random Forest.
- VulnNeural — PyTorch Neural Network.
- VulnReason — Ollama LLM with RAG.

Generate a completely new set of experimental results, architecture diagrams, comparison charts, assessment reports and academic documents.

## 3. Clean Previous Results

Before beginning new experiments:

- Inventory all existing generated results.
- Preserve a recoverable archive outside the active results directory.
- Remove obsolete generated reports from active directories.
- Remove stale charts.
- Remove outdated model checkpoints.
- Remove old experiment summaries.
- Remove obsolete generated PDFs, DOCX, PPTX and XLSX files.
- Clear cached dashboard results.
- Remove stale experiment references.

Inspect:

- results/
- reports/
- artifacts/
- data/processed/
- data/splits/
- frontend cached experiment data.

Never delete application source code, test fixtures, research specifications, genuine raw evidence or evaluator ground truth.

Create a clean experiment directory with a unique experiment ID.

## 4. Resolve Environment Dependencies

Automatically inspect the execution environment.

Validate:

- Python.
- Docker.
- Docker Compose.
- PostgreSQL.
- Ollama.
- Node.js.
- PyTorch.
- Scikit-learn.
- FastAPI.
- Available RAM.
- CPU and GPU resources.
- Available storage.
- Required local ports.

Install missing dependencies where authorised.

If administrative permissions or manual installation are required, provide the exact commands and resume after completion.

Do not substitute simulated execution for unavailable services.

## 5. BlogHub Laboratory

Use BlogHub as the sole authorised target.

Target:

http://127.0.0.1:5001

Requirements:

- Start the isolated laboratory.
- Validate application health.
- Validate container networking.
- Verify outbound network restrictions.
- Generate a clean database snapshot.
- Record snapshot hashes.
- Verify the kill switch.
- Record laboratory configuration.
- Restore the approved snapshot between relevant trials.

Do not test external systems.

Do not modify the intentional vulnerabilities under evaluation.

## 6. Experimental Dataset

Collect genuine observations from the running BlogHub laboratory through authorised, operator-controlled assessment.

Record:

- Observation ID.
- Scenario ID.
- Collection timestamp.
- Target component.
- Sanitised evidence.
- Evidence hash.
- Snapshot ID.
- Collection duration.
- Dataset provenance.

Include normal control observations.

Separate training, validation and held-out testing data.

Prevent answer-key leakage, duplicate leakage and scanner-label leakage.

Freeze the dataset before model evaluation.

## 7. VulnForest Execution

Train and execute the actual Random Forest model.

Perform five repeated trials using seeds:

42, 101, 202, 303, 404.

Record:

- Training duration.
- Inference duration.
- Model loading duration.
- Predictions.
- Confidence scores.
- CPU usage.
- Memory usage.
- Model artifact hashes.
- Classification metrics.

Save every run independently.

## 8. VulnNeural Execution

Train and execute the actual PyTorch neural network.

Perform five repeated trials.

Record:

- Training epochs.
- Training loss.
- Validation loss.
- Learning curves.
- Training duration.
- Inference duration.
- Model predictions.
- CPU and GPU utilisation.
- Memory consumption.
- Checkpoint hashes.
- Classification metrics.

## 9. VulnReason Execution

Resolve the Ollama runtime dependency.

Use:

- Endpoint: http://127.0.0.1:11434
- Preferred model: qwen2.5:7b-instruct

Check installation and model availability.

If Ollama is unavailable, prepare the required installation instructions or install it where authorised.

Validate the actual model response before starting experimental runs.

Execute five real inference trials.

Record:

- Model name and digest.
- RAG retrieval duration.
- Model loading duration.
- Prompt evaluation duration.
- Generation duration.
- Total inference duration.
- Input and output token counts.
- Evidence references.
- Vulnerability candidates.
- Unsupported predictions.
- Abstentions.
- Invalid responses.
- Resource consumption.

If hardware cannot support the preferred model, request approval to use a smaller local model and document the methodological change.

Never represent simulated Ollama responses as actual inference.

## 10. Human Manual Assessment

Provide a timed assessment interface for a genuine human participant.

Record:

- Session start.
- Session completion.
- Active assessment duration.
- Findings.
- Supporting evidence.
- Vulnerability classifications.
- Assessor pseudonym.
- Baseline integrity hash.

Lock the completed manual baseline before revealing AI findings.

Do not automatically impersonate a human assessor.

## 11. Independent Human Verification

Provide a blinded review interface.

Record:

- Finding identifier.
- Reviewer pseudonym.
- Verification decision.
- Supporting evidence.
- Review rationale.
- Verification duration.
- Review timestamp.

Classify findings as confirmed, rejected, disputed or pending.

Calculate additional verified vulnerabilities beyond the manual baseline.

## 12. Experimental Timing

Use actual measured durations.

Record separately:

- Laboratory preparation.
- Evidence acquisition.
- Data preprocessing.
- Model training.
- Model loading.
- RAG indexing.
- Inference.
- Human assessment.
- Human verification.
- Report generation.
- End-to-end assessment.

Use monotonic timers for elapsed durations.

Never include failed connection latency as successful inference time.

Compare equivalent assessment phases.

## 13. Evaluation Metrics

Calculate from validated evidence:

- True positives.
- False positives.
- False negatives.
- True negatives where defined.
- Precision.
- Recall.
- F1 score.
- Accuracy where defined.
- Specificity where defined.
- Detection coverage.
- False discovery rate.
- False negative rate.
- Abstention rate.
- Execution success rate.
- Additional verified vulnerabilities.
- Human verification overhead.
- Time savings.

Represent unavailable measurements as unavailable, not zero.

Do not predetermine which model must perform best.

## 14. Research Questions

### RQ1 — Performance and Reliability

Compare human assessment, VulnForest, VulnNeural and VulnReason using equivalent evidence and measured execution times.

### RQ2 — Additional Vulnerability Identification

Identify independently verified vulnerabilities detected by AI models beyond the locked human baseline.

### RQ3 — Limitations and Human Verification

Analyse false positives, missed vulnerabilities, unsupported claims, model failures, abstentions and human verification requirements.

## 15. Statistical Analysis

Calculate:

- Mean.
- Median.
- Standard deviation.
- Minimum.
- Maximum.
- Interquartile range.
- Repeated-run consistency.
- Confidence intervals where justified.

Do not treat repeated model seeds as independent applications.

Only perform significance testing when the experimental design and sample size support it.

Document threats to validity.

## 16. Architecture Documentation

Generate professional architecture diagrams covering:

1. Overall system architecture.
2. Laboratory network topology.
3. Data collection architecture.
4. Dataset preprocessing.
5. VulnForest architecture.
6. VulnNeural architecture.
7. VulnReason architecture.
8. RAG pipeline.
9. Human assessment workflow.
10. Human verification workflow.
11. Experimental execution sequence.
12. Database ER diagram.
13. Backend API architecture.
14. Frontend architecture.
15. Deployment architecture.

Export diagrams in Mermaid, SVG, PNG and PDF where supported.

## 17. Research Charts

Generate charts from actual experiment records:

1. Overall performance comparison.
2. Precision comparison.
3. Recall comparison.
4. F1 comparison.
5. Detection coverage.
6. True positives.
7. False positives.
8. False negatives.
9. Human versus AI assessment duration.
10. Execution-phase timing.
11. Model training time.
12. Model inference time.
13. Human verification time.
14. Time savings.
15. Vulnerability severity distribution.
16. Vulnerability detection heatmap.
17. Additional verified vulnerabilities.
18. CPU utilisation.
19. Memory utilisation.
20. Repeated-run stability.
21. Neural network learning curves.
22. Random Forest feature importance.
23. VulnReason error distribution.
24. Human verification impact.
25. Accuracy versus execution-time trade-off.

Do not populate charts with invented measurements.

## 18. Individual Assessment Reports

Generate:

- HUMAN_PENTEST_REPORT.md
- VULNFOREST_PENTEST_REPORT.md
- VULNNEURAL_PENTEST_REPORT.md
- VULNREASON_PENTEST_REPORT.md

Each report must include:

- Executive summary.
- Assessment scope.
- Methodology.
- Architecture.
- Testing environment.
- Assessment duration.
- Findings.
- Evidence references.
- Severity classification.
- Model performance where applicable.
- Limitations.
- Verification status.
- Remediation recommendations.
- Conclusion.

Export each report as PDF.

## 19. Academic Markdown Deliverables

Generate:

- ABSTRACT.md
- INTRODUCTION.md
- LITERATURE_REVIEW.md
- RESEARCH_METHODOLOGY.md
- SYSTEM_ARCHITECTURE.md
- IMPLEMENTATION.md
- EXPERIMENTAL_SETUP.md
- DATASET_DESCRIPTION.md
- HUMAN_ASSESSMENT_RESULTS.md
- VULNFOREST_RESULTS.md
- VULNNEURAL_RESULTS.md
- VULNREASON_RESULTS.md
- EXECUTION_TIME_REPORT.md
- MODEL_COMPARISON_REPORT.md
- VULNERABILITY_COMPARISON_REPORT.md
- STATISTICAL_ANALYSIS_REPORT.md
- HUMAN_VERIFICATION_REPORT.md
- RQ1_RESULTS.md
- RQ2_RESULTS.md
- RQ3_RESULTS.md
- LIMITATIONS.md
- DISCUSSION.md
- CONCLUSION.md
- FUTURE_WORK.md
- REFERENCES.md
- REPRODUCIBILITY_REPORT.md
- FINAL_ACADEMIC_REPORT.md
- FINAL_COMPLETION_REPORT.md
- VIVA_PREPARATION.md

Write complete academic chapters rather than chapter outlines.

Use British English.

Do not invent academic references.

## 20. Final Export Package

Generate:

- FINAL_ACADEMIC_REPORT.pdf
- FINAL_ACADEMIC_REPORT.docx
- FINAL_ACADEMIC_REPORT.md
- PROJECT_PRESENTATION.pptx
- EXPERIMENT_RESULTS.xlsx
- VULNERABILITY_COMPARISON.xlsx
- EXECUTION_TIME_REPORT.pdf
- STATISTICAL_ANALYSIS_REPORT.pdf
- SYSTEM_ARCHITECTURE.pdf
- COMPARATIVE_ANALYSIS_REPORT.pdf
- summary.json
- summary.csv
- experiment_manifest.json
- artifact_hashes.json

All exported documents must use the same validated experiment records.

## 21. Frontend Dashboard

Update the dashboard to display:

- Current experiment.
- Laboratory status.
- Model execution status.
- Human assessment status.
- Verification status.
- Vulnerability findings.
- Performance metrics.
- Execution timings.
- Comparison charts.
- Architecture diagrams.
- Research question results.
- Downloadable reports.

Remove references to obsolete experiment IDs.

Do not display previous synthetic results as current experimental measurements.

## 22. Provenance and Report Status

The final experimental report directory must contain genuine experimental data only.

Synthetic fixtures may remain in isolated software-testing directories.

Use REAL_BLOGHUB_EXPERIMENT provenance only when validated laboratory and execution evidence supports it.

Do not transfer demonstration metrics into real experiment reports.

If an experiment remains incomplete, identify the missing components and generate an interim report.

## 23. Testing and Quality Assurance

Execute:

- Unit tests.
- Integration tests.
- Model execution tests.
- PostgreSQL integration tests.
- Laboratory containment tests.
- Dataset integrity tests.
- Leakage regression tests.
- Report consistency tests.
- Frontend production build.
- GitHub Actions validation.

Record actual test results.

Fix failures without disabling meaningful tests.

## 24. Agent Execution Behaviour

Do not stop at identifying a missing dependency if it can be resolved through authorised installation or configuration.

Attempt feasible fixes.

Continue independent implementation tasks while waiting for human actions.

Record all unresolved blockers.

Do not claim completed experiments without execution evidence.

Do not use fabricated data to satisfy completion criteria.

## 25. Final Completion Criteria

The project is empirically complete only when:

- BlogHub has been executed.
- Runtime containment is verified.
- Genuine observations are collected.
- All three AI models have been executed.
- Human assessment is complete.
- Independent verification is complete.
- Research metrics are calculated.
- Academic reports are generated.
- All artifacts pass consistency checks.

## 26. Immediate Execution Order

1. Inspect the repository.
2. Archive and clear obsolete generated outputs.
3. Resolve runtime dependencies.
4. Start the isolated laboratory.
5. Validate laboratory containment.
6. Collect genuine observations.
7. Freeze the dataset.
8. Complete the manual baseline.
9. Execute all three AI models.
10. Complete human verification.
11. Calculate metrics and statistics.
12. Generate architecture diagrams.
13. Generate charts.
14. Generate academic Markdown files.
15. Export PDF, DOCX, PPTX and XLSX documents.
16. Update the dashboard.
17. Execute regression tests.
18. Generate the final completion report.

Begin implementation immediately.