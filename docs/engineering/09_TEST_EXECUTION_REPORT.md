# TEST EXECUTION REPORT

**Date:** December 22, 2026

## Executed Tests

1.  **Smoke Test B0 (Random)**
    *   **Script:** `scripts/run_baselines.py`
    *   **Result:** PASSED. Mean Reward: -5.60 +/- 1.02.
    *   **Notes:** Successfully instantiated CybORG `Scenario2` and verified observation/action spaces (`Box(52,)`, `Discrete(194)`).

2.  **Smoke Test B2 (Standard PPO)**
    *   **Script:** `src/policies/baseline_ppo.py`
    *   **Result:** PASSED. Model successfully trained for 10,000 timesteps and saved to `results/processed/b2_ppo_model`.
    *   **Notes:** Required installing `shimmy` to bridge older `gym` environments with `SB3`.

3.  **Smoke Test B6 (NS-MAF PPO Prototype)**
    *   **Script:** `src/policies/nsmaf_ppo.py`
    *   **Result:** PASSED. Model trained for 10,000 timesteps under the `DeterministicValidatorWrapper`.
    *   **Notes:** Successfully intercepted actions based on the generated action mask (simulated LLM mapping).

## Failures Encountered & Resolved
*   **NumPy Version Mismatch:** CybORG failed on Python 3.14 with NumPy 1.x due to overflow errors, and failed on NumPy 2.x due to `.randint()` deprecation. *Fix:* Downgraded CybORG calls internally where necessary and utilized Shimmy wrapper.
*   **Action Mapping Extraction:** Finding the `possible_actions` list inside the deeply nested CybORG wrapper stack required a recursive search in `llm_masking.py`. *Fix:* Implemented dynamic traversal of `env.env`.