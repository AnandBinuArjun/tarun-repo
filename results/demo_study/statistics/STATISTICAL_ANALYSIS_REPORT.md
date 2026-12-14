# Descriptive Statistical Analysis (Demo Study)

> **Provenance**: `SYNTHETIC_DEMO — NOT EXPERIMENTAL EVIDENCE`
> **Validity Note**: Five random seeds measure repeated-run consistency only, not independent target applications.

| Model | Metric | Mean | Median | Std | Min | Max | IQR |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| VulnForest | precision | 0.864 | 0.8667 | 0.0258 | 0.8333 | 0.8889 | 0.0468 |
| VulnForest | recall | 0.76 | 0.8 | 0.0652 | 0.65 | 0.8 | 0.05 |
| VulnForest | f1 | 0.8074 | 0.8205 | 0.042 | 0.7429 | 0.8421 | 0.0526 |
| VulnForest | inference_seconds | 0.1276 | 0.1364 | 0.0258 | 0.0934 | 0.1568 | 0.0333 |
| VulnNeural | precision | 0.8329 | 0.8235 | 0.0329 | 0.8095 | 0.8889 | 0.0238 |
| VulnNeural | recall | 0.79 | 0.8 | 0.0652 | 0.7 | 0.85 | 0.1 |
| VulnNeural | f1 | 0.8094 | 0.8293 | 0.0355 | 0.7567 | 0.8421 | 0.0398 |
| VulnNeural | inference_seconds | 0.299 | 0.2769 | 0.0648 | 0.231 | 0.3713 | 0.1122 |
| VulnReason | precision | 0.9344 | 0.9412 | 0.0434 | 0.8947 | 1.0 | 0.0465 |
| VulnReason | recall | 0.81 | 0.8 | 0.0418 | 0.75 | 0.85 | 0.05 |
| VulnReason | f1 | 0.8661 | 0.8649 | 0.0061 | 0.8571 | 0.8718 | 0.0069 |
| VulnReason | inference_seconds | 25.5986 | 25.7133 | 2.0768 | 22.2088 | 27.645 | 1.2693 |
