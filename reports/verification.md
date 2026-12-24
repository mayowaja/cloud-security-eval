# Verification record
Executed 24 December 2026 using Python 3.12 and Inspect AI 0.3.298.

- Dataset generation: 60 records (12 clean, 32 single, 16 compound); all eight policy controls covered.
- Offline unit tests: eight of eight passed, including invalid output, duplicate IDs, false positives, missing findings, incorrect remediations and dataset reproducibility.
- Inspect smoke test (default mock): three of three samples completed. The mock's default text was invalid JSON and the strict scorer correctly assigned zero.
- Inspect smoke test (deterministic reference mock): three of three samples completed, valid JSON and exact match were both 100%. The mock was deliberately programmed to reproduce the reference policy, not to simulate language-model capability.
- The Inspect control server could not bind a local port in the restricted test environment; the evaluation CLI nevertheless completed successfully using plain display mode.
- No real model calls, cloud deployment, or provider charges were made. Offline metrics are not model performance.
