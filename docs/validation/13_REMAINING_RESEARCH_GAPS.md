# REMAINING RESEARCH GAPS

While the manuscript has been corrected to serve as a robust theoretical position paper, it requires substantial engineering effort before it can be submitted as a completed systems-engineering or machine-learning paper.

## 1. The Missing Implementation
*   **No Codebase:** The entire NS-MAF framework currently exists only as pseudocode and mathematical formulation. A functional Python repository must be engineered.
*   **Integration Challenge:** Integrating `vLLM` (for synchronous action masking) with `ray.rllib` (for asynchronous distributed training) will introduce massive latency bottlenecks. This engineering challenge is completely unaddressed in the paper.

## 2. Unproven Baseline Comparisons
*   The paper claims NS-MAF will outperform Pure-DRL and Pure-LLM architectures. This hypothesis remains untested. Real-world benchmarking against PentestGPT (for the Pure-LLM baseline) is required.

## 3. The Epistemic Uncertainty Filter
*   The paper proposes an "Epistemic Uncertainty Filter" to catch prompt injections, dropping the agent to human-in-the-loop approval if the PPO distribution entropy is high. However, no mathematical formulation for this entropy threshold ($H(a) > \tau$) is provided, nor is it tested whether LLM hallucination actually results in high PPO entropy. This must be formulated and proven.