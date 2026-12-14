# Model Training Protocol (Superseded — LLM-Only Architecture)

> **Status**: **SUPERSEDED (`070e772`)** — AIPT-RF no longer trains local classical ML or PyTorch MLP models (`VulnForest` and `VulnNeural` were archived to `archive/legacy_ml_20261214/`).

## 1. Current Protocol
The active framework evaluates three pre-trained local Ollama LLMs (**Qwen 2.5 7B**, **Llama 3.1 8B**, **Mistral 7B**) in **zero-shot + defensive RAG** mode across seeds `[42, 101, 202, 303, 404]` (`configs/models.yaml`, `configs/rag.yaml`). No fine-tuning or BlogHub source-code exposure is permitted.

See [MODEL_INFERENCE_PROTOCOL.md](MODEL_INFERENCE_PROTOCOL.md) for the active inference pipeline.
