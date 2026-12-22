# RESEARCH QUESTIONS AND HYPOTHESES

To empirically evaluate the NS-MAF architecture, we translate its theoretical components into specific, falsifiable research questions.

## RQ1: Impact of LLM-Assisted Masking on Exploration and Convergence
**Question:** Does dynamically masking the action space using LLM-generated constraints improve the training convergence speed of a PPO defensive agent compared to an unconstrained agent?
*   **Null Hypothesis (H0_1):** The masked PPO agent (B5/B6) will require an equal or greater number of training episodes to reach a mean episode reward of X compared to the unconstrained PPO agent (B2).
*   **Alternative Hypothesis (H1_1):** The masked PPO agent will converge significantly faster than the unconstrained agent due to the forced reduction in the exploration of invalid/unsafe actions.

## RQ2: Impact on Operational Safety (Business Disruption)
**Question:** Does deterministic symbolic validation based on LLM proposals significantly reduce the rate of catastrophic defensive actions (e.g., isolating critical servers)?
*   **Null Hypothesis (H0_2):** The rate of critical service disruptions (BDS) will be equal between the unconstrained PPO (B2) and the LLM-constrained PPO (B5/B6).
*   **Alternative Hypothesis (H1_2):** The LLM-constrained PPO will exhibit a significantly lower rate of critical service disruptions.

## RQ3: Efficacy vs. Heuristic Baselines
**Question:** Does the hybrid reinforcement learning approach achieve a higher threat mitigation rate than static, rule-based heuristic agents?
*   **Null Hypothesis (H0_3):** The final trained NS-MAF agent will achieve an equal or lower threat mitigation success rate compared to the standard CybORG Blue Agent heuristic (B1).
*   **Alternative Hypothesis (H1_3):** The NS-MAF agent will achieve a higher threat mitigation rate due to its ability to adapt to stochastic attacker behavior.

## RQ4: Computational Overhead
**Question:** What is the latency and compute cost penalty incurred by injecting LLM inference into the active RL step loop?
*   *(This is an observational metric rather than a comparative hypothesis. We will log API call duration and token usage to quantify the feasibility of real-time deployment).*