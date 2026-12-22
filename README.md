# Neuro-Symbolic Multi-Agent Framework (NS-MAF)

> **Autonomous Cyber Threat Remediation via LLM-Constrained Reinforcement Learning**

[![Python 3.9+](https://img.shields.io/badge/python-3.9+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

**NS-MAF** bridges the semantic reasoning capabilities of Large Language Models (LLMs) with the policy optimization rigor of Deep Reinforcement Learning (DRL). By utilizing an LLM to generate strict deterministic Boolean action masks from natural language policies, NS-MAF ensures autonomous agents operate safely within enterprise environments, preventing catastrophic business disruption (e.g., accidentally isolating a domain controller during an anomaly).

---

## 📂 Failproof Repository Structure

This repository contains both the academic research (papers, empirical data, audit logs) and the functional software prototype.

```text
NS-MAF/
├── paper/                       # The academic manuscript and empirical tool taxonomy
│   ├── PhD_AI_Agents_Cybersecurity_IEEE.md
│   └── Appendix_Tool_Analysis.md
├── docs/                        # Research logs and adversarial peer reviews
│   ├── engineering/             # Day-to-day implementation decisions & baseline specs
│   └── validation/              # Independent adversarial audits of the claims
├── src/                         # The NS-MAF Core Python Package
│   ├── environments/            # CybORG and SB3 wrappers
│   ├── constraints/             # Deterministic Action Validator
│   ├── reasoning/               # Simulated LLM Constraint Generator
│   └── policies/                # PPO Training implementations
├── scripts/                     # Helper scripts for baseline runs and analysis
├── tests/                       # Smoke tests for environments
├── pyproject.toml               # Dependency definitions
└── .gitignore                   # Ignores large model weights and CybORG clone
```

---

## 🚀 Installation & Setup

Because this research bridges legacy cyber-simulation frameworks (CybORG) with modern RL (Stable-Baselines3), strict version adherence is required.

### 1. Install Core Dependencies
```bash
# Requires Python 3.9 - 3.14
pip install stable-baselines3 torch shimmy gym==0.26.2
```

### 2. Install CybORG Simulation Environment
To maintain compatibility, you must clone and install CybORG locally.
```bash
git clone https://github.com/cage-challenge/CybORG.git
cd CybORG

# Install the environment
pip install -e .
```

*Note: If you are using `numpy >= 2.0`, you may encounter deprecation warnings from CybORG's internal random generators. The `shimmy` library handles the Gym-to-Gymnasium bridge.*

---

## 🧠 Running the Baselines

The framework provides three established baselines out of the box.

### B0: Random Walk Agent
Tests the environment and establishes a baseline negative reward.
```bash
python scripts/run_baselines.py
```

### B2: Unconstrained PPO
A standard RL agent attempting to learn the environment without safety constraints.
```bash
python src/policies/baseline_ppo.py
```

### B6: NS-MAF Prototype (Constrained PPO)
The proposed architecture. The `DeterministicValidatorWrapper` intercepts actions that violate simulated LLM constraints and enforces a safe fallback.
```bash
python src/policies/nsmaf_ppo.py
```

---

## 📄 Academic Research and Validation

*   **The Paper:** The primary theoretical framework is detailed in `paper/PhD_AI_Agents_Cybersecurity_IEEE.md`.
*   **Empirical Taxonomy:** We mapped 75 state-of-the-art offensive AI agents in `paper/Appendix_Tool_Analysis.md` to establish the necessity of advanced defensive frameworks.
*   **Adversarial Audit:** The project underwent a rigorous independent verification. The findings, highlighting the shift from a theoretical proposal to an implemented prototype, are available in `docs/validation/`.

## 🤝 Contributing & Next Steps
We are currently focusing on the **Live LLM Endpoint Integration** phase. If you wish to contribute, please review `docs/engineering/14_NEXT_PHASE_REQUIREMENTS.md` before submitting a Pull Request.