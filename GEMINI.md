# Neuro-Symbolic Multi-Agent Framework (NS-MAF)
# Project Rules & State

**Lead Research Engineer:** Auto-Edit AI Agent

## 1. Project Context
This is the workspace for the NS-MAF research paper and implementation. The project bridges Large Language Models (LLMs) with Deep Reinforcement Learning (DRL) for autonomous cyber defense using the CybORG simulation environment. 
*   **Original Claim:** The initial paper presented fabricated empirical results.
*   **Current State:** We have implemented the genuine prototype (`src/`) and resolved the Phase 2 LLM endpoint bottleneck.

## 2. Engineering Conventions
*   **Python:** Strict adherence to >=3.9 conventions. Use `stable-baselines3`.
*   **Gymnasium/Gym:** The CybORG 3.1 package expects Gym <= 0.21 (`obs, reward, done, info`). Modern SB3 uses Gymnasium (`obs, reward, terminated, truncated, info`). Our `CybORGTimeLimitWrapper` bridge resolves this mismatch.
*   **LLM API:** We use the official `google-genai` SDK targeting the Vertex AI `gemini-3.1-pro-preview` model on the `global` location.

## 3. Vertex AI API Usage Rules
*   **Caching:** The Boolean constraint mask must be generated ONLY ONCE per episode (during `env.reset()`) and cached to avoid severe training throughput degradation.
*   **Failsafe:** Live inference MUST use explicit timeouts (`types.HttpOptions(timeout=10000)`) and disabled retries (`types.HttpRetryOptions(attempts=1)`).
*   **Telemetry:** Always pass the `TrainingProfiler` to track CPU, memory, tokens, and latency to enforce API budgets.

## 4. Current Phase: Phase 2 (Live LLM Endpoint Integration)
*   **Status:** Pilot experiments (10,000 steps) completed successfully.
*   **Next Action:** Execute the full statistical evaluation runs for Baseline B2 (Unconstrained) and Baseline B6 (Constrained/NS-MAF).
*   **Evaluation Definition:** 1,000,000 timesteps *per seed*, across 5 random seeds (Total: 5,000,000 steps per baseline configuration).

## 5. Standard Commands
*   **Run Baselines:** `python scripts/run_baselines.py`
*   **Run Profiler / Pilot:** `python scripts/pilot_experiment.py`
*   **Run B6 PPO:** `python src/policies/nsmaf_ppo.py`

*Note: Never fabricate empirical evidence. All tests must be verifiably executed and results saved to `results/processed/`.*