# COMPUTE AND COST PLAN

## 1. Local CPU Execution
*   **RL Training:** CybORG and SB3 PPO are CPU-bound. At ~350 FPS, training 5 seeds of 1M steps each (for both B2 and B6) will take approximately `(1,000,000 / 350) * 10 = ~8 hours`.
*   **Cost:** $0.00 (Executed locally).
*   **Thermal Consideration:** Executing 8 hours of sustained CPU load on a Windows workstation requires managing thermal throttling. We will run seeds sequentially overnight or utilize bounded concurrency (`n_envs=2`).

## 2. LLM Inference Costs
*   If we transition the `LLMConstraintGenerator` from a simulation to live API calls for the final paper validation:
    *   Calling Gemini 1.5 Pro / GPT-4o for every RL step (10M total steps) is mathematically unviable (millions of API calls).
    *   **Proposed Architecture:** The LLM generates the mask *once* at the beginning of the episode based on the natural language policy, and the mask is applied statically. This reduces LLM calls from 10,000,000 to approximately 100,000 (one per episode reset).
    *   **Cost:** Utilizing a cheaper, high-speed model (e.g., Gemini 1.5 Flash) via Vertex AI for 100k calls is well within standard promotional credit limits.