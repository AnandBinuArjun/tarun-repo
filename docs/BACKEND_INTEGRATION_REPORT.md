# Backend Integration Report (Task 09 & Task 10)

- **API Routers Verified**:
  - `observations`, `experiments`, `models`, `runs`, `reviews`, `ground_truth`, `lab`, and `manual` (`backend/routes/manual.py` for timed manual assessment sessions, pause/resume/finish timer, finding submission, locking, SHA-256 hashing, and export).
- **Integration Tests**:
  - `tests/integration/test_api_workflow.py`
  - `tests/integration/test_manual_workflow.py`
  - `tests/security/test_security_and_reproducibility.py`
