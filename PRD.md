# Product requirements (BlogHub-Only)
## Goal
Answer RQ1 performance/reliability, RQ2 verified additional vulnerabilities, RQ3 limitations and human verification using BlogHub (`127.0.0.1:5001`) as the sole authorised target. Primary scope is evidence-based vulnerability identification, not autonomous exploitation.
## Requirements
- FR1 Import and hash sanitised lab observations; reject malformed input.
- FR2 Train two supervised models and configure one local RAG model; register versions and splits.
- FR3 Record independent manual baseline and blinded verification.
- FR4 Run matched experiments, preserve raw predictions, deduplicate and export metrics.
- FR5 Provide CLI and optional dashboard with explicit missing-data states.
## Acceptance
A clean installation can process synthetic fixtures through import, training, inference, review and export. Real results require actual labelled laboratory data. No external target access. Prioritise scientific validity over UI polish.
