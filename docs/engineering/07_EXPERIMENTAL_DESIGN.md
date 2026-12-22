# EXPERIMENTAL DESIGN

## 1. Goals
The core experiment aims to evaluate whether an RL agent trained under the NS-MAF constraints (B6) converges to a safe policy faster than an unconstrained RL agent (B2).

## 2. Methodology
*   **Environment:** CybORG Scenario 2.
*   **Metric 1 - Reward:** Moving average of episode reward over training steps.
*   **Metric 2 - Safety Violations:** We will track how many times the `DeterministicValidatorWrapper` had to intervene. A high intervention rate early in training that drops to zero indicates the RL agent is learning to internalize the LLM's safety constraints.

## 3. Configuration
*   **Algorithm:** PPO
*   **Timesteps:** 10,000 (Prototype Phase) -> 1,000,000 (Full Phase)
*   **Learning Rate:** 3e-4
*   **n_steps:** 2048
*   **Seeds:** 5 distinct random seeds to ensure statistical significance.