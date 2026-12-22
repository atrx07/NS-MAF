# REPRODUCIBILITY PROTOCOL

Because the NS-MAF framework currently exists only as a mathematical and architectural proposal, the following protocol outlines exactly what must be engineered to achieve empirical reproducibility for future publication.

## 1. Required Engineering Artifacts
1. **Environment Sandbox:** A containerized version of the CybORG simulator (`v2.0` or higher) running a localized 3-subnet topology (User, DMZ, Datacenter).
2. **Telemetry Pipeline:** A Python daemon utilizing `networkx` and `torch_geometric` to parse CybORG state dictionaries into GraphSAGE `Data` objects.
3. **Cognitive Engine:** A localized instance of `vLLM` running `Llama-3-70B-Instruct` (or a quantized equivalent) exposed via an OpenAI-compatible API.
4. **Policy Engine:** A `ray.rllib` custom environment wrapper that intercepts the action space, calls the `vLLM` API to get the mask, and applies the custom PyTorch masking distribution before `step()`.

## 2. Statistical Reproducibility Requirements
*   **Seed Control:** All PyTorch, NumPy, and Gym environment seeds must be fixed (e.g., `seed=42`) and published.
*   **Hyperparameters:** PPO clipping ratio ($\epsilon$), learning rate, GNN layer depth, and LLM temperature ($T=0$ for masking) must be documented in an appendix.
*   **Sample Size:** Minimum 1,000 evaluation episodes per baseline to achieve statistical significance on the Win Rate and MTTM metrics.

This protocol must be strictly adhered to before the manuscript is resubmitted.