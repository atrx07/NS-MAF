# SYSTEM ARCHITECTURE

## 1. Overview
The current implementation of NS-MAF represents the Minimum Viable Research Architecture outlined in the engineering plan. It focuses on integrating a functional RL loop with a deterministic action validator, avoiding premature complexity.

## 2. Implemented Components
1. **Simulation Environment:** `CybORG` (v3.1) configured with the `Scenario2` (CAGE Challenge 2) setup.
2. **Environment Wrapper:** `ChallengeWrapper` from CybORG flattens the dict-based observation space into a `Box` and the dict-based action space into a `Discrete` space.
3. **Semantic Cognitive Engine (Simulated):** `LLMConstraintGenerator` currently implements a static structural mapping mirroring an LLM's natural language parsing. It creates a Boolean array identifying actions that violate the rule: "Do not Restore Enterprise2".
4. **Independent Symbolic Action Validator:** `DeterministicValidatorWrapper` is a custom OpenAI Gym `ActionWrapper`. It intercepts RL actions, checks the Boolean mask, and overrides invalid actions with a safe fallback (Action 0 / `Sleep`).
5. **Policy Optimizer:** `Stable-Baselines3 PPO`.

## 3. Excluded Components
*   **PyTorch Geometric (GNN):** Excluded for now. The current observation space is a flattened feature vector (`Box(52,)`), which is sufficient for verifying the action masking dynamics before introducing GNN training complexity.
*   **vLLM & Ray RLlib:** Excluded for the local prototype. Real-time LLM inference per RL step on a local machine would cause severe thermal throttling and API cost bloat. The simulated LLM mask proves the structural concept.