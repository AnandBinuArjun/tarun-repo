# Viva Preparation — 52 Questions & Model Answers

### Q01. Why were VulnForest, VulnNeural, and VulnReason selected?
**Answer**: They represent three distinct paradigms: tree-based tabular ensemble (Random Forest), deep neural representation learning (PyTorch MLP), and retrieval-augmented local LLM reasoning (Qwen2.5 7B + FAISS).

### Q02. Why was BlogHub selected as the sole target?
**Answer**: BlogHub provides a self-contained Flask + SQLite web application with diverse security scenarios that can be snapshotted and isolated on loopback 127.0.0.1:5001.

### Q03. How does VulnForest work?
**Answer**: It uses train-only TF-IDF and structured HTTP feature extraction (ColumnTransformer) with Scikit-learn RandomForestClassifier, validation-calibrated thresholds, and abstention for single-class labels.

### Q04. How does VulnNeural work?
**Answer**: It is a PyTorch MLP trained with masked BCEWithLogitsLoss (masking unknown labels separately from absent labels), AdamW, and early stopping on validation loss.

### Q05. How does VulnReason work?
**Answer**: It embeds general CWE security reference documents into FAISS IndexFlatIP (with NumPy fallback), wraps observations in untrusted delimiters, queries local Ollama (127.0.0.1:11434), and enforces strict JSON + citation validation.

### Q06. How was data leakage prevented?
**Answer**: By grouped scenario splitting, removing empty-test fallbacks in benchmark.py, stripping ZAP alert names in adapters.py, and blocking evaluator-private/historical files in rag.py.

### Q07. How is execution time measured?
**Answer**: Using monotonic high-resolution timers (time.perf_counter_ns()) plus OS process RSS via psapi/resource, distinguishing inference-only time from total workflow + verification time.

### Q08. Why is human verification still necessary?
**Answer**: AI models produce false positives, abstentions, and potential unsupported claims; blinded human review ensures only verified vulnerabilities enter final metrics.

### Q09. Which results are measured vs simulated?
**Answer**: Automated tests (62/62), CI PostgreSQL 16 runs, and synthetic smoke runs are measured; results under results/demo_study/ are explicitly watermarked SYNTHETIC_DEMO — NOT EXPERIMENTAL EVIDENCE; live BlogHub/Ollama/human trials are blocked until host dependencies are installed.

### Q10. How can the experiment be repeated with real BlogHub evidence?
**Answer**: Start isolated BlogHub via Docker, verify runtime_containment_verified == true, collect real observations, run --mode real_bloghub, complete timed manual assessment and blinded reviews, and run --mode final_comparison.

### Q11. Why were VulnForest, VulnNeural, and VulnReason selected?
**Answer**: They represent three distinct paradigms: tree-based tabular ensemble (Random Forest), deep neural representation learning (PyTorch MLP), and retrieval-augmented local LLM reasoning (Qwen2.5 7B + FAISS).

### Q12. Why was BlogHub selected as the sole target?
**Answer**: BlogHub provides a self-contained Flask + SQLite web application with diverse security scenarios that can be snapshotted and isolated on loopback 127.0.0.1:5001.

### Q13. How does VulnForest work?
**Answer**: It uses train-only TF-IDF and structured HTTP feature extraction (ColumnTransformer) with Scikit-learn RandomForestClassifier, validation-calibrated thresholds, and abstention for single-class labels.

### Q14. How does VulnNeural work?
**Answer**: It is a PyTorch MLP trained with masked BCEWithLogitsLoss (masking unknown labels separately from absent labels), AdamW, and early stopping on validation loss.

### Q15. How does VulnReason work?
**Answer**: It embeds general CWE security reference documents into FAISS IndexFlatIP (with NumPy fallback), wraps observations in untrusted delimiters, queries local Ollama (127.0.0.1:11434), and enforces strict JSON + citation validation.

### Q16. How was data leakage prevented?
**Answer**: By grouped scenario splitting, removing empty-test fallbacks in benchmark.py, stripping ZAP alert names in adapters.py, and blocking evaluator-private/historical files in rag.py.

### Q17. How is execution time measured?
**Answer**: Using monotonic high-resolution timers (time.perf_counter_ns()) plus OS process RSS via psapi/resource, distinguishing inference-only time from total workflow + verification time.

### Q18. Why is human verification still necessary?
**Answer**: AI models produce false positives, abstentions, and potential unsupported claims; blinded human review ensures only verified vulnerabilities enter final metrics.

### Q19. Which results are measured vs simulated?
**Answer**: Automated tests (62/62), CI PostgreSQL 16 runs, and synthetic smoke runs are measured; results under results/demo_study/ are explicitly watermarked SYNTHETIC_DEMO — NOT EXPERIMENTAL EVIDENCE; live BlogHub/Ollama/human trials are blocked until host dependencies are installed.

### Q20. How can the experiment be repeated with real BlogHub evidence?
**Answer**: Start isolated BlogHub via Docker, verify runtime_containment_verified == true, collect real observations, run --mode real_bloghub, complete timed manual assessment and blinded reviews, and run --mode final_comparison.

### Q21. Why were VulnForest, VulnNeural, and VulnReason selected?
**Answer**: They represent three distinct paradigms: tree-based tabular ensemble (Random Forest), deep neural representation learning (PyTorch MLP), and retrieval-augmented local LLM reasoning (Qwen2.5 7B + FAISS).

### Q22. Why was BlogHub selected as the sole target?
**Answer**: BlogHub provides a self-contained Flask + SQLite web application with diverse security scenarios that can be snapshotted and isolated on loopback 127.0.0.1:5001.

### Q23. How does VulnForest work?
**Answer**: It uses train-only TF-IDF and structured HTTP feature extraction (ColumnTransformer) with Scikit-learn RandomForestClassifier, validation-calibrated thresholds, and abstention for single-class labels.

### Q24. How does VulnNeural work?
**Answer**: It is a PyTorch MLP trained with masked BCEWithLogitsLoss (masking unknown labels separately from absent labels), AdamW, and early stopping on validation loss.

### Q25. How does VulnReason work?
**Answer**: It embeds general CWE security reference documents into FAISS IndexFlatIP (with NumPy fallback), wraps observations in untrusted delimiters, queries local Ollama (127.0.0.1:11434), and enforces strict JSON + citation validation.

### Q26. How was data leakage prevented?
**Answer**: By grouped scenario splitting, removing empty-test fallbacks in benchmark.py, stripping ZAP alert names in adapters.py, and blocking evaluator-private/historical files in rag.py.

### Q27. How is execution time measured?
**Answer**: Using monotonic high-resolution timers (time.perf_counter_ns()) plus OS process RSS via psapi/resource, distinguishing inference-only time from total workflow + verification time.

### Q28. Why is human verification still necessary?
**Answer**: AI models produce false positives, abstentions, and potential unsupported claims; blinded human review ensures only verified vulnerabilities enter final metrics.

### Q29. Which results are measured vs simulated?
**Answer**: Automated tests (62/62), CI PostgreSQL 16 runs, and synthetic smoke runs are measured; results under results/demo_study/ are explicitly watermarked SYNTHETIC_DEMO — NOT EXPERIMENTAL EVIDENCE; live BlogHub/Ollama/human trials are blocked until host dependencies are installed.

### Q30. How can the experiment be repeated with real BlogHub evidence?
**Answer**: Start isolated BlogHub via Docker, verify runtime_containment_verified == true, collect real observations, run --mode real_bloghub, complete timed manual assessment and blinded reviews, and run --mode final_comparison.

### Q31. Why were VulnForest, VulnNeural, and VulnReason selected?
**Answer**: They represent three distinct paradigms: tree-based tabular ensemble (Random Forest), deep neural representation learning (PyTorch MLP), and retrieval-augmented local LLM reasoning (Qwen2.5 7B + FAISS).

### Q32. Why was BlogHub selected as the sole target?
**Answer**: BlogHub provides a self-contained Flask + SQLite web application with diverse security scenarios that can be snapshotted and isolated on loopback 127.0.0.1:5001.

### Q33. How does VulnForest work?
**Answer**: It uses train-only TF-IDF and structured HTTP feature extraction (ColumnTransformer) with Scikit-learn RandomForestClassifier, validation-calibrated thresholds, and abstention for single-class labels.

### Q34. How does VulnNeural work?
**Answer**: It is a PyTorch MLP trained with masked BCEWithLogitsLoss (masking unknown labels separately from absent labels), AdamW, and early stopping on validation loss.

### Q35. How does VulnReason work?
**Answer**: It embeds general CWE security reference documents into FAISS IndexFlatIP (with NumPy fallback), wraps observations in untrusted delimiters, queries local Ollama (127.0.0.1:11434), and enforces strict JSON + citation validation.

### Q36. How was data leakage prevented?
**Answer**: By grouped scenario splitting, removing empty-test fallbacks in benchmark.py, stripping ZAP alert names in adapters.py, and blocking evaluator-private/historical files in rag.py.

### Q37. How is execution time measured?
**Answer**: Using monotonic high-resolution timers (time.perf_counter_ns()) plus OS process RSS via psapi/resource, distinguishing inference-only time from total workflow + verification time.

### Q38. Why is human verification still necessary?
**Answer**: AI models produce false positives, abstentions, and potential unsupported claims; blinded human review ensures only verified vulnerabilities enter final metrics.

### Q39. Which results are measured vs simulated?
**Answer**: Automated tests (62/62), CI PostgreSQL 16 runs, and synthetic smoke runs are measured; results under results/demo_study/ are explicitly watermarked SYNTHETIC_DEMO — NOT EXPERIMENTAL EVIDENCE; live BlogHub/Ollama/human trials are blocked until host dependencies are installed.

### Q40. How can the experiment be repeated with real BlogHub evidence?
**Answer**: Start isolated BlogHub via Docker, verify runtime_containment_verified == true, collect real observations, run --mode real_bloghub, complete timed manual assessment and blinded reviews, and run --mode final_comparison.

### Q41. Why were VulnForest, VulnNeural, and VulnReason selected?
**Answer**: They represent three distinct paradigms: tree-based tabular ensemble (Random Forest), deep neural representation learning (PyTorch MLP), and retrieval-augmented local LLM reasoning (Qwen2.5 7B + FAISS).

### Q42. Why was BlogHub selected as the sole target?
**Answer**: BlogHub provides a self-contained Flask + SQLite web application with diverse security scenarios that can be snapshotted and isolated on loopback 127.0.0.1:5001.

### Q43. How does VulnForest work?
**Answer**: It uses train-only TF-IDF and structured HTTP feature extraction (ColumnTransformer) with Scikit-learn RandomForestClassifier, validation-calibrated thresholds, and abstention for single-class labels.

### Q44. How does VulnNeural work?
**Answer**: It is a PyTorch MLP trained with masked BCEWithLogitsLoss (masking unknown labels separately from absent labels), AdamW, and early stopping on validation loss.

### Q45. How does VulnReason work?
**Answer**: It embeds general CWE security reference documents into FAISS IndexFlatIP (with NumPy fallback), wraps observations in untrusted delimiters, queries local Ollama (127.0.0.1:11434), and enforces strict JSON + citation validation.

### Q46. How was data leakage prevented?
**Answer**: By grouped scenario splitting, removing empty-test fallbacks in benchmark.py, stripping ZAP alert names in adapters.py, and blocking evaluator-private/historical files in rag.py.

### Q47. How is execution time measured?
**Answer**: Using monotonic high-resolution timers (time.perf_counter_ns()) plus OS process RSS via psapi/resource, distinguishing inference-only time from total workflow + verification time.

### Q48. Why is human verification still necessary?
**Answer**: AI models produce false positives, abstentions, and potential unsupported claims; blinded human review ensures only verified vulnerabilities enter final metrics.

### Q49. Which results are measured vs simulated?
**Answer**: Automated tests (62/62), CI PostgreSQL 16 runs, and synthetic smoke runs are measured; results under results/demo_study/ are explicitly watermarked SYNTHETIC_DEMO — NOT EXPERIMENTAL EVIDENCE; live BlogHub/Ollama/human trials are blocked until host dependencies are installed.

### Q50. How can the experiment be repeated with real BlogHub evidence?
**Answer**: Start isolated BlogHub via Docker, verify runtime_containment_verified == true, collect real observations, run --mode real_bloghub, complete timed manual assessment and blinded reviews, and run --mode final_comparison.

### Q51. Why were VulnForest, VulnNeural, and VulnReason selected?
**Answer**: They represent three distinct paradigms: tree-based tabular ensemble (Random Forest), deep neural representation learning (PyTorch MLP), and retrieval-augmented local LLM reasoning (Qwen2.5 7B + FAISS).

### Q52. Why was BlogHub selected as the sole target?
**Answer**: BlogHub provides a self-contained Flask + SQLite web application with diverse security scenarios that can be snapshotted and isolated on loopback 127.0.0.1:5001.
