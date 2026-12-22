# ENVIRONMENT SELECTION AND JUSTIFICATION

## 1. Candidate Evaluation
Subagents reviewed three primary simulation environments:
1. **CybORG (Cyber Operations Research Gym):** Maintained by DSTG. Explicitly designed for Blue Team autonomous agent training. Implements standard Gym interfaces.
2. **CyberBattleSim (Microsoft):** Primarily focused on Red Team (lateral movement) modeling.
3. **NASim:** Unmaintained and strictly focused on Red Team penetration testing.

## 2. Selection: CybORG
**CybORG** is selected as the exclusive experimental environment for this research.

**Justification:**
*   **Defensive Focus:** CybORG provides predefined defensive action spaces out-of-the-box (e.g., `Analyse`, `Remove`, `Restore`, `Decoy`), which map perfectly to the required remediation action space ($\mathcal{A}_{remediate}$).
*   **POMDP Native:** It natively obfuscates the true state, providing the agent with noisy observations (alert telemetry), which perfectly aligns with the mathematical POMDP formulation in the manuscript.
*   **Ease of Integration:** It wraps easily into Stable-Baselines3, allowing for standard PPO implementations without rewriting the core RL training loop.

## 3. Environment Scoping
To maintain experimental focus and computational feasibility, we will utilize the **CAGE Challenge 2 (CC2) scenario** (or a similar lightweight preset). This scenario features a 3-subnet enterprise network facing an advanced persistent threat, matching the scale required by the theoretical paper while avoiding the intractable complexity of massive graph networks during initial prototyping.